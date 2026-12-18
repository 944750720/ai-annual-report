#!/usr/bin/env python3
"""Agent entry point: generate the full share kit and print a five-line summary.

Pass --html-only to skip PNG rendering and --verbose for the per-harness scan log;
every other argument goes straight to `python3 -m ai_annual_report`.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ai_annual_report._pyfind import ensure

ensure([str(Path(__file__).resolve())] + sys.argv[1:])

from ai_annual_report.__main__ import main

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--html-only" in args:
        args.remove("--html-only")
        args.append("--strict")
    elif "--share" not in args:
        args.append("--share")
    if "--verbose" in args:
        args.remove("--verbose")
    elif "--brief" not in args:
        args.append("--brief")
    sys.exit(main(args))
