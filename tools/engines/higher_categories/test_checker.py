"""Independent exact regression tests; run with Python's standard unittest."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent


class CheckerCoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / 'checker.py'

    def core(self):
        self.assertTrue(self.path.is_file(), 'standalone checker is not implemented')
        spec = importlib.util.spec_from_file_location('isolated_core', self.path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    def test_artin_yang_baxter_and_nontrivial_square(self):
        c = self.core()
        self.assertEqual(c.artin([1, 2, 1], 3), c.artin([2, 1, 2], 3))
        self.assertNotEqual(c.artin([1, 1], 3), c.artin([], 3))
        self.assertEqual(c.artin([1, -1], 3), c.artin([], 3))
        self.assertNotEqual(c.artin([1], 3), c.artin([-1], 3))

    def test_finite_cochain_exact_defect(self):
        c = self.core()
        table = [[0, 1], [1, 0]]
        omega = ['1'] * 8
        omega[-1] = '2'
        self.assertEqual(c.defect(table, omega, [1, 1, 1, 1]), c.Fraction(4))
        omega[-1] = '-1'
        from itertools import product
        self.assertTrue(all(c.defect(table, omega, p) == 1 for p in product(range(2), repeat=4)))

    def test_loday_coordinates(self):
        c = self.core()
        self.assertEqual(c.loday([['a', 'b'], ['c', 'd']]), [1, 4, 1])
        self.assertEqual(c.loday([[[['a','b'],'c'],'d'],'e']), [1, 2, 3, 4])

    def test_scalar_quadratic_minimum(self):
        c = self.core()
        self.assertEqual(c.motion_distance2([0,-120], [120,0]), c.Fraction(7200))
        self.assertEqual(c.motion_distance2([-1,0], [1,0]), 0)

    def test_internal_fraction_coordinates(self):
        c = self.core()
        self.assertEqual(c.motion_distance2([c.Fraction(1,2),0], [c.Fraction(1,2),1]), c.Fraction(1,4))

    def test_full_initial_world_certificates(self):
        c=self.core()
        paths=sorted((ROOT/'certificates').glob('world[123].json'))
        self.assertEqual(len(paths),3)
        for path in paths:
            with self.subTest(world=path.name):
                cert=json.loads(path.read_text())
                req=json.loads((ROOT/'worlds'/path.name).read_text())
                self.assertEqual(c.verify(cert,req)['status'],'ok')

    def test_pointer_isolated_exact_tie(self):
        self.assertTrue(self.path.is_file(), 'standalone checker is not implemented')
        targets = [{'move':'m0','target':'s1','anchor':[0,0]}, {'move':'m1','target':'s2','anchor':[2,0]}]
        q={'queries':[{'targets':targets,'point':['1','0']},{'targets':targets,'point':['3/4','0']}]}
        p=subprocess.run([sys.executable,'-I',str(self.path),'--pointer'],input=json.dumps(q),text=True,capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout),{'answers':[None,{'move':'m0','target':'s1','distance2':'9/16'}]})


if __name__ == '__main__':
    unittest.main()
