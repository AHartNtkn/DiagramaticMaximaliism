#!/usr/bin/env python3
"""Run all exact arithmetic, synthesis, geometry, and independent-checker tests."""
from pathlib import Path
import sys
import unittest


def main():
    directory = Path(__file__).resolve().parent
    if str(directory) not in sys.path:
        sys.path.insert(0,str(directory))
    suite = unittest.defaultTestLoader.discover(str(directory),pattern='test_*.py')
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
