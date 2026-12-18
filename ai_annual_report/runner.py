"""Worker-side helpers: network lockout and running one adapter in a child process."""

from __future__ import annotations

import socket
import time

from .adapters import load_adapters
from .util import cleanup_snapshots


def block_network() -> None:
    def refuse(*_a, **_k):
        raise RuntimeError("ai-annual-report is offline by design: network access is disabled")

    socket.socket.connect = refuse
    socket.socket.connect_ex = refuse
    socket.create_connection = refuse
    socket.getaddrinfo = refuse


def run_adapter(name: str):
    """Run one adapter in a worker process and return only metadata, never message text."""
    t0 = time.time()
    mod = next(a for a in load_adapters() if a.NAME == name)
    try:
        if not mod.detect():
            return ("absent", [], "", 0.0)
    except Exception as e:
        return ("error", [], type(e).__name__, 0.0)
    got = []
    err = ""
    try:
        for s in mod.collect():
            if not s.title and s.user_texts:
                s.title = s.user_texts[0]
            s.user_texts = []
            got.append(s)
    except Exception as e:
        err = f"{type(e).__name__}: {e}"
    finally:
        cleanup_snapshots()
    return ("ok", got, err, time.time() - t0)
