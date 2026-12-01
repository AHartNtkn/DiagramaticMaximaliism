"""Integrity, isolation and mathematical counterexample checks."""
import ast
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ReplayTests(unittest.TestCase):
    def test_checker_has_only_stdlib_imports_and_no_asserts(self):
        tree = ast.parse((ROOT / "checker.py").read_text())
        imports = set()
        for node in ast.walk(tree):
            self.assertNotIsInstance(node, ast.Assert)
            if isinstance(node, ast.Import):
                imports.update(a.name.split(".")[0] for a in node.names)
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                imports.add(node.module.split(".")[0])
        self.assertLessEqual(imports, sys.stdlib_module_names)

    def test_manifest_detects_code_edit_and_extra_source(self):
        self.assertTrue((ROOT / "freeze.py").exists(), "freeze tool must exist")
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "engine.py").write_text("print(1)\n")
            cmd = [sys.executable, "-I", str(ROOT / "freeze.py")]
            def run(op):
                return subprocess.run(cmd + [op, "--root", str(p)], capture_output=True, text=True)
            self.assertEqual(run("create").returncode, 0)
            self.assertEqual(run("verify").returncode, 0)
            (p / "engine.py").write_text("print(2)\n")
            self.assertNotEqual(run("verify").returncode, 0)
            (p / "engine.py").write_text("print(1)\n")
            (p / "unfrozen.py").write_text("print(3)\n")
            self.assertNotEqual(run("verify").returncode, 0)
            self.assertNotEqual(run("create").returncode, 0, "freeze may not be silently replaced")

    def test_false_c4_coefficient(self):
        x, y = 2, 1
        a, b, c = x*x+y*y, x**4+y**4, x**3*y-x*y**3
        rhs = (a*a-b)*(2*b-a*a)
        self.assertEqual((a, b, c, rhs), (5, 17, 6, 72))
        self.assertEqual(2*c*c, rhs)
        self.assertNotEqual(4*c*c, rhs)

    def test_selection_record_blocks_a_new_freeze(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "engine.py").write_text("print(1)\n")
            (p / "holdout-selection.json").write_text("{}\n")
            result = subprocess.run([sys.executable, "-I", str(ROOT / "freeze.py"), "create", "--root", str(p)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse((p / "freeze-manifest.json").exists())

    def test_real_separation_does_not_imply_complex_separation(self):
        f = lambda x, y: (x*x-y*y, 2*x*y)
        self.assertEqual(f(1, 0), f(0, 1j))
        self.assertNotIn((0, 1j), ((1, 0), (-1, 0)))
        points = [(x, y) for x in range(-4, 5) for y in range(-4, 5)]
        fibers = {}
        for p in points:
            fibers.setdefault(f(*p), []).append(p)
        for fiber in fibers.values():
            p = fiber[0]
            self.assertTrue(all(q == p or q == (-p[0], -p[1]) for q in fiber))

    def test_same_chamber_has_distinct_reduced_words(self):
        s, t = ((-1, 0), (1, 1)), ((1, 1), (0, -1))
        def mul(a, b):
            return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)) for i in range(2))
        self.assertEqual(mul(mul(s, t), s), mul(mul(t, s), t))
        self.assertEqual(mul(mul(s, t), s), ((0, -1), (-1, 0)))


if __name__ == "__main__":
    unittest.main()
