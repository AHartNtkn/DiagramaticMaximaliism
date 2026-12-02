#!/usr/bin/env python3
"""Run all unit and property tests using only Python's standard library."""
import importlib
from pathlib import Path
import unittest


def suite():
    tests = unittest.TestSuite()
    for path in sorted(Path(__file__).resolve().parent.glob('test_*.py')):
        if path.name != 'test_suite.py':
            module = importlib.import_module(path.stem)
            tests.addTests(unittest.defaultTestLoader.loadTestsFromModule(module))
    return tests


if __name__ == '__main__':
    outcome = unittest.TextTestRunner(verbosity=2).run(suite())
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
