#!/usr/bin/env python3
"""Run all unit, mathematical property, synthesis, and independent-checker tests."""
import ast
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))


class RuntimeContractTests(unittest.TestCase):
    def test_production_modules_use_only_stdlib_and_local_mathematics(self):
        local = {'engine', 'checker', 'model', 'geometry', 'exact', 'probes'}
        allowed = set(sys.stdlib_module_names) | local
        for filename in ('engine.py', 'checker.py', 'model.py', 'geometry.py', 'exact.py'):
            tree = ast.parse((ROOT / filename).read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [a.name.split('.')[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [(node.module or '').split('.')[0]]
                else:
                    continue
                for name in names:
                    self.assertIn(name, allowed, (filename, name))

    def test_production_has_no_floating_point_literals(self):
        for filename in ('engine.py', 'checker.py', 'model.py', 'geometry.py', 'exact.py'):
            tree = ast.parse((ROOT / filename).read_text(encoding='utf-8'))
            self.assertFalse(any(isinstance(n, ast.Constant) and type(n.value) is float for n in ast.walk(tree)), filename)

    def test_checker_does_not_import_the_producer(self):
        tree = ast.parse((ROOT / 'checker.py').read_text(encoding='utf-8'))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.assertNotIn('engine', [a.name for a in node.names])
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual(node.module, 'engine')


def main():
    suite = unittest.defaultTestLoader.discover(str(ROOT), pattern='test_*.py')
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1


if __name__ == '__main__':
    raise SystemExit(main())
