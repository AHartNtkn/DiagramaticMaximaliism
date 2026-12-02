import ast
from fractions import Fraction as Q
from pathlib import Path
import random
import unittest

import algebra
import checker_math


class IndependentArithmeticTests(unittest.TestCase):
    def test_sqrt_two_signs_by_squaring(self):
        rng = random.Random(116)
        solver_field = algebra.RealField([-2, 0, 1], 1, 2)
        checking_field = checker_math.RootField({'polynomial': [-2, 0, 1], 'interval': [1, 2]})
        for unused in range(120):
            u, v = Q(rng.randrange(-20, 21), rng.randrange(1, 12)), Q(rng.randrange(-20, 21), rng.randrange(1, 12))
            if not v:
                expected = (u > 0)-(u < 0)
            elif not u or (u > 0) == (v > 0):
                expected = (v > 0)-(v < 0)
            else:
                comparison = u*u-2*v*v
                expected = ((comparison > 0)-(comparison < 0)) * ((u > 0)-(u < 0))
            self.assertEqual(solver_field.sign([u, v]), expected)
            self.assertEqual(checking_field.sign([u, v]), expected)

    def test_resultants_on_factored_polynomials(self):
        rng = random.Random(4116)
        for unused in range(30):
            left = [Q(rng.randrange(-6, 7)) for k in range(rng.randrange(1, 5))]
            right = [Q(rng.randrange(-6, 7)) for k in range(rng.randrange(1, 5))]
            p, r, expected = algebra.poly([1]), algebra.poly([1]), Q(1)
            for x in left:
                p = algebra.mul(p, [-x, 1])
            for y in right:
                r = algebra.mul(r, [-y, 1])
            for x in left:
                for y in right:
                    expected *= x-y
            self.assertEqual(algebra.resultant(p, r), expected)

    def test_checker_imports_no_solver(self):
        root = Path(__file__).resolve().parent
        forbidden = {'engine', 'proof_engine', 'repair_engine', 'topology_engine',
                     'chart_engine', 'algebra', 'proof_probes', 'repair_probes',
                     'topology_chart_probes', 'extra_probes'}
        for path in root.glob('checker*.py'):
            tree = ast.parse(path.read_text())
            imported = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported.update(x.name.split('.')[0] for x in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imported.add(node.module.split('.')[0])
            self.assertFalse(imported & forbidden, str(path))

    def test_production_has_no_float_literals_or_nonstdlib_imports(self):
        root = Path(__file__).resolve().parent
        import sys
        local = {p.stem for p in root.glob('*.py')}
        for path in root.glob('*.py'):
            if path.name.startswith('test_'):
                continue
            tree = ast.parse(path.read_text())
            self.assertFalse(any(isinstance(n, ast.Constant) and isinstance(n.value, float)
                                 for n in ast.walk(tree)), str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    modules = [v.name.split('.')[0] for v in node.names]
                elif isinstance(node, ast.ImportFrom):
                    modules = [node.module.split('.')[0]] if node.module else []
                else:
                    continue
                self.assertTrue(all(m in sys.stdlib_module_names or m in local for m in modules), str(path))


if __name__ == '__main__':
    unittest.main()
