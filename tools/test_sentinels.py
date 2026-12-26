#!/usr/bin/env python3
"""Run the Sentinels: the plain tests in tools/fixtures/sentinels/, each of which pins something a person found
while using a delivered version, so that no later change brings it back unnoticed.

It finds every tools/fixtures/sentinels/test_*.py from this file's own place (the same from any working
directory), runs them with unittest, and counts each test it runs as one Sentinel. When all pass it prints
"OK (<n> sentinels)" and exits 0; when any fails it prints the failures, then "FAILED (<k> of <n> sentinels)", and
exits 1. A Sentinel's own output is shown only when it fails.

With no Sentinel yet, or no directory at all (the first Sentinel creates it), nothing has been found in use that
could come back, so there is nothing to fail: it prints "OK (0 sentinels)" and exits 0.

Usage:
  python3 tools/test_sentinels.py
"""
import contextlib
import io
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
SENTINELS = ROOT / "tools" / "fixtures" / "sentinels"


def load_tests(loader, tests, pattern):
    """Every Sentinel, as unittest asks a file for its tests: `validate --on` runs them in parts this way."""
    return loader.discover(str(SENTINELS), pattern="test_*.py", top_level_dir=str(SENTINELS)) \
        if SENTINELS.is_dir() else unittest.TestSuite()


def main():
    if not SENTINELS.is_dir():
        print("OK (0 sentinels)")
        return 0
    suite = load_tests(unittest.defaultTestLoader, None, None)
    report = io.StringIO()
    # the report already holds a failing Sentinel's output; the copy unittest also prints as it goes is dropped
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        result = unittest.TextTestRunner(stream=report, buffer=True).run(suite)
    if result.wasSuccessful():
        print(f"OK ({result.testsRun} sentinels)")
        return 0
    failed = len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)
    print(report.getvalue().rstrip())
    print(f"FAILED ({failed} of {result.testsRun} sentinels)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
