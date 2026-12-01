import ast
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parent


class ReproductionTests(unittest.TestCase):
    def test_reproduction_runner_present(self):
        self.assertTrue((ROOT/'run_all.py').is_file(),'complete reproduction runner is missing')

    def test_checker_imports_only_standard_library(self):
        import sys
        tree=ast.parse((ROOT/'checker.py').read_text())
        names=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):names.extend(n.name.split('.')[0] for n in node.names)
            elif isinstance(node,ast.ImportFrom):
                self.assertEqual(node.level,0)
                names.append(node.module.split('.')[0])
        self.assertTrue(set(names)<=sys.stdlib_module_names,set(names)-sys.stdlib_module_names)
        self.assertNotIn('synthesizer',names)


if __name__=='__main__':unittest.main()
