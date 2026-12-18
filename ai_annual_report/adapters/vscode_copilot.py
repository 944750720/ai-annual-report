"""VS Code Copilot Chat: chatSessions JSON / JSONL mutation logs in workspaceStorage and globalStorage."""

from __future__ import annotations

import os
from collections.abc import Iterator
from datetime import timedelta
from pathlib import Path
from urllib.parse import unquote, urlparse

from ..model import Event, Session
from ..util import APP_SUPPORT, HOME, clip, parse_ts, read_json, read_jsonl, safe_files, text_of

NAME = "vscode-copilot"
LABEL = "VS Code Copilot Chat"
PATHS = [
    "~/Library/Application Support/Code/User/workspaceStorage/*/chatSessions/*.json(l)",
    "~/Library/Application Support/Code/User/globalStorage/emptyWindowChatSessions/*.json(l)",
    "(also Code - Insiders, VSCodium, and ~/.config/<variant> on Linux)",
]

_VARIANTS = ("Code", "Code - Insiders", "VSCodium", "VSCodium - Insiders", "Code - OSS")


def _user_dirs() -> list[Path]:
    """Return every existing VS Code-family User directory."""
    bases = [APP_SUPPORT, HOME / ".config"]
    appdata = os.environ.get("APPDATA")
    if appdata:
        bases.append(Path(appdata))
    out = []
    for base in bases:
        for v in _VARIANTS:
            d = base / v / "User"
            if d.is_dir():
                out.append(d)
    return out


def _session_files() -> Iterator[tuple[Path, Path | None]]:
    """Yield (chat session file, workspace storage dir or None)."""
    for user in _user_dirs():
        for pat in ("*.jsonl", "*.json"):
            for p in safe_files(user / "workspaceStorage", f"*/chatSessions/{pat}"):
                yield p, p.parent.parent
            for p in safe_files(user / "globalStorage" / "emptyWindowChatSessions", pat):
                yield p, None
            for p in safe_files(user / "profiles", f"*/globalStorage/emptyWindowChatSessions/{pat}"):
                yield p, None


def detect() -> bool:
    """Return True when any VS Code chat session file exists."""
    for _ in _session_files():
        return True
    return False


def _project(ws_dir: Path | None, cache: dict) -> str:
    """Resolve the folder or workspace path behind a workspaceStorage hash dir."""
    if ws_dir is None:
        return ""
    if ws_dir in cache:
        return cache[ws_dir]
    val = ""
    data = read_json(ws_dir / "workspace.json")
    if isinstance(data, dict):
        uri = data.get("folder") or data.get("workspace") or ""
        if isinstance(uri, str) and uri:
            parsed = urlparse(uri)
            val = unquote(parsed.path) if parsed.scheme in ("file", "vscode-remote", "") else uri
    cache[ws_dir] = val
    return val


def _apply(state, path, value, kind: int, index=None):
    """Apply one mutation-log entry (set, push, delete) to the reconstructed state."""
    if not isinstance(path, list) or not path:
        return value if kind == 1 else state
    node = state
    for key in path[:-1]:
        if isinstance(node, dict):
            if key not in node or not isinstance(node[key], (dict, list)):
                node[key] = {}
            node = node[key]
        elif isinstance(node, list) and isinstance(key, int) and -len(node) <= key < len(node):
            node = node[key]
        else:
            return state
    last = path[-1]
    if kind == 1:
        if isinstance(node, dict):
            node[last] = value
        elif isinstance(node, list) and isinstance(last, int):
            if 0 <= last < len(node):
                node[last] = value
            elif last == len(node):
                node.append(value)
    elif kind == 2:
        if isinstance(node, dict):
            arr = node.get(last)
            if not isinstance(arr, list):
                arr = []
                node[last] = arr
        elif isinstance(node, list) and isinstance(last, int) and 0 <= last < len(node) and isinstance(node[last], list):
            arr = node[last]
        else:
            return state
        if isinstance(index, int) and 0 <= index <= len(arr):
            del arr[index:]
        if isinstance(value, list):
            arr.extend(value)
        elif value is not None:
            arr.append(value)
    elif kind == 3:
        if isinstance(node, dict):
            node.pop(last, None)
        elif isinstance(node, list) and isinstance(last, int) and 0 <= last < len(node):
            node.pop(last)
    return state


def _load_jsonl(path: Path) -> dict | None:
    """Replay a chatSessions .jsonl mutation log into the final session object."""
    state = None
    for obj in read_jsonl(path):
        kind = obj.get("kind")
        if kind == 0:
            state = obj.get("v")
            continue
        if state is None:
            state = {}
        if kind in (1, 2, 3):
            try:
                state = _apply(state, obj.get("k"), obj.get("v"), kind, obj.get("i"))
            except (TypeError, KeyError, IndexError):
                continue
    return state if isinstance(state, dict) else None


def _model_of(req: dict, session: dict) -> str:
    """Pick the raw model id used for one request."""
    meta = ((req.get("result") or {}).get("metadata") or {}) if isinstance(req.get("result"), dict) else {}
    for cand in (req.get("modelId"), meta.get("modelId"), meta.get("model"), meta.get("resolvedModel")):
        if isinstance(cand, str) and cand:
            return cand.split("/", 1)[1] if cand.startswith("copilot/") else cand
    sel = ((session.get("inputState") or {}).get("selectedModel") or {}) if isinstance(session.get("inputState"), dict) else {}
    ident = sel.get("identifier") if isinstance(sel, dict) else None
    if isinstance(ident, str) and ident:
        return ident.split("/", 1)[1] if ident.startswith("copilot/") else ident
    return ""


def _int(v) -> int:
    """Coerce a token count to a non-negative int."""
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def _usage(result: dict) -> dict:
    """Extract prompt/completion/cached token counts from a request result, if recorded."""
    cands = []
    if isinstance(result.get("usage"), dict):
        cands.append(result["usage"])
    meta = result.get("metadata")
    if isinstance(meta, dict):
        if isinstance(meta.get("usage"), dict):
            cands.append(meta["usage"])
        cands.append(meta)
    for u in cands:
        prompt = u.get("promptTokens", u.get("prompt_tokens", u.get("inputTokens")))
        out = u.get("completionTokens", u.get("completion_tokens", u.get("outputTokens")))
        if prompt is None and out is None:
            continue
        details = u.get("promptTokenDetails") or u.get("prompt_tokens_details") or {}
        cached = 0
        if isinstance(details, dict):
            cached = _int(details.get("cachedTokens") or details.get("cached_tokens"))
        cached = cached or _int(u.get("cachedTokens") or u.get("cacheReadTokens"))
        prompt = _int(prompt)
        if cached <= prompt:
            prompt -= cached
        odet = u.get("completionTokenDetails") or u.get("completion_tokens_details") or {}
        reasoning = _int(odet.get("reasoningTokens") or odet.get("reasoning_tokens")) if isinstance(odet, dict) else 0
        return {"input": prompt, "output": _int(out), "cache": cached, "reasoning": reasoning}
    return {}


def _tool_names(req: dict) -> tuple[list[str], int]:
    """Return tool names invoked by a request and the number of model rounds."""
    result = req.get("result") if isinstance(req.get("result"), dict) else {}
    meta = result.get("metadata") if isinstance(result.get("metadata"), dict) else {}
    rounds = meta.get("toolCallRounds")
    names: list[str] = []
    if isinstance(rounds, list) and rounds:
        for r in rounds:
            if not isinstance(r, dict):
                continue
            for call in r.get("toolCalls") or []:
                if isinstance(call, dict) and call.get("name"):
                    names.append(str(call["name"]))
        return names, len(rounds)
    for part in req.get("response") or []:
        if isinstance(part, dict) and part.get("kind") in ("toolInvocation", "toolInvocationSerialized"):
            name = part.get("toolId") or part.get("toolName") or ""
            if name:
                names.append(str(name))
    return names, 1


def _build(data: dict, path: Path, project: str) -> Session | None:
    """Convert one chat session object into a Session."""
    sid = str(data.get("sessionId") or path.stem)
    s = Session(harness=NAME, session_id=sid, project=project)
    custom = data.get("customTitle")
    if isinstance(custom, str):
        s.title = clip(custom)
    for req in data.get("requests") or []:
        if not isinstance(req, dict):
            continue
        ts = parse_ts(req.get("timestamp"))
        if ts is None:
            continue
        msg = req.get("message")
        text = msg.get("text") if isinstance(msg, dict) else text_of(msg)
        text = text if isinstance(text, str) else ""
        if text.strip():
            s.events.append(Event(ts=ts, role="user"))
            s.user_texts.append(clip(text))
            if not s.title:
                s.title = clip(text)
        result = req.get("result") if isinstance(req.get("result"), dict) else {}
        timings = result.get("timings") if isinstance(result.get("timings"), dict) else {}
        elapsed = _int(timings.get("totalElapsed") or timings.get("firstProgress"))
        end = ts + timedelta(milliseconds=elapsed)
        names, rounds = _tool_names(req)
        has_reply = bool(req.get("response")) or bool(result)
        model = _model_of(req, data)
        if has_reply:
            usage = _usage(result)
            for i in range(max(1, rounds)):
                ev = Event(ts=end, role="assistant", model=model)
                if i == 0 and usage:
                    ev.input_tokens = usage["input"]
                    ev.output_tokens = usage["output"]
                    ev.cache_read_tokens = usage["cache"]
                    ev.reasoning_tokens = usage["reasoning"]
                s.events.append(ev)
        for name in names:
            s.events.append(Event(ts=end, role="tool", tool=name))
    if not s.events:
        return None
    s.events.sort(key=lambda e: e.ts)
    return s


def collect() -> Iterator[Session]:
    """Yield every VS Code Copilot Chat session found on this machine."""
    cache: dict = {}
    seen: set[str] = set()
    for path, ws_dir in _session_files():
        try:
            data = _load_jsonl(path) if path.suffix == ".jsonl" else read_json(path)
            if not isinstance(data, dict):
                continue
            s = _build(data, path, _project(ws_dir, cache))
        except Exception:
            continue
        if s is None:
            continue
        key = f"{path.parent}:{s.session_id}"
        if key in seen:
            continue
        seen.add(key)
        yield s
