"""Find a Python 3.10+ interpreter and re-run under it when started from an older one.

Kept free of 3.10-only syntax so that an old system python3 can import it.
"""

import glob
import os
import shutil
import subprocess
import sys

MIN = (3, 10)


def _candidates():
    for minor in range(20, MIN[1] - 1, -1):
        p = shutil.which("python3.%d" % minor)
        if p:
            yield p
    for p in ("/opt/homebrew/bin/python3", "/usr/local/bin/python3", os.path.expanduser("~/.pyenv/shims/python3")):
        yield p
    for p in sorted(glob.glob("/Library/Frameworks/Python.framework/Versions/3.*/bin/python3"), reverse=True):
        yield p
    uv = shutil.which("uv")
    if uv:
        try:
            out = subprocess.run([uv, "python", "find", ">=%d.%d" % MIN], capture_output=True, text=True, timeout=10)
            if out.returncode == 0 and out.stdout.strip():
                yield out.stdout.strip().splitlines()[-1]
        except (OSError, subprocess.SubprocessError):
            pass
    for name in ("python3", "python"):
        p = shutil.which(name)
        if p:
            yield p


def _ok(path):
    if not path or not os.path.isfile(path) or not os.access(path, os.X_OK):
        return False
    code = "import sys; sys.exit(0 if sys.version_info >= %r else 1)" % (MIN,)
    try:
        return subprocess.run([path, "-c", code], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10).returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def find_python():
    """Return the path of an installed Python 3.10+ interpreter, or None."""
    seen = set()
    for p in _candidates():
        real = os.path.realpath(p)
        if real in seen:
            continue
        seen.add(real)
        if _ok(p):
            return p
    return None


def ensure(argv):
    """Re-exec argv under a Python 3.10+ interpreter if the current one is older; exit with advice if none exists."""
    if sys.version_info >= MIN:
        return
    py = find_python()
    if py:
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        os.environ["PYTHONPATH"] = os.pathsep.join([root] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p])
        os.execv(py, [py] + list(argv))
    sys.stderr.write(
        "ai-annual-report needs Python 3.10+, but %s is %d.%d and no newer Python was found.\n"
        "Install one with `brew install python` or from https://www.python.org/downloads/ , then run again.\n"
        % (sys.executable, sys.version_info[0], sys.version_info[1])
    )
    sys.exit(1)
