import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parent


class FreezeTests(unittest.TestCase):
    def test_detects_source_mutation_and_added_source(self):
        path=ROOT/'freeze.py'
        self.assertTrue(path.is_file(),'freeze tool is not implemented')
        spec=importlib.util.spec_from_file_location('freeze_under_test',path)
        module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            (base/'x.py').write_text('print(1)\n')
            manifest=module.create(base)
            self.assertTrue(module.verify(base,manifest))
            (base/'x.py').write_text('print(2)\n')
            with self.assertRaises(ValueError): module.verify(base,manifest)
            (base/'x.py').write_text('print(1)\n')
            (base/'new.js').write_text('0;\n')
            with self.assertRaises(ValueError): module.verify(base,manifest)


if __name__=='__main__': unittest.main()
