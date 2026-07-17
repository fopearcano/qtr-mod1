#!/usr/bin/env python3
"""Dependency-free test runner.

Runs every ``test_*`` function in the ``tests/`` package without requiring
pytest, so the suite works in a bare Python environment.  If pytest *is*
installed, ``pytest`` also discovers and runs these files normally.

Usage::

    python -m tests.run_tests        # from the repository root
    python tests/run_tests.py
"""

from __future__ import annotations

import importlib
import os
import sys
import traceback

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)


def _discover():
    modules = []
    for fn in sorted(os.listdir(_HERE)):
        if fn.startswith("test_") and fn.endswith(".py"):
            modules.append("tests." + fn[:-3])
    return modules


def main() -> int:
    if _ROOT not in sys.path:
        sys.path.insert(0, _ROOT)

    passed = failed = 0
    failures = []
    for modname in _discover():
        mod = importlib.import_module(modname)
        tests = sorted(n for n in dir(mod) if n.startswith("test_"))
        for name in tests:
            fn = getattr(mod, name)
            if not callable(fn):
                continue
            try:
                fn()
                passed += 1
                print(f"  ok   {modname}.{name}")
            except Exception:  # noqa: BLE001 - report every failure
                failed += 1
                failures.append((f"{modname}.{name}", traceback.format_exc()))
                print(f"  FAIL {modname}.{name}")

    print(f"\n{passed} passed, {failed} failed")
    for name, tb in failures:
        print(f"\n===== {name} =====\n{tb}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
