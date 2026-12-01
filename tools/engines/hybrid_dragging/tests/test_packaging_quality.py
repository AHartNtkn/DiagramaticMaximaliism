import json
from pathlib import Path
import tempfile
import unittest
try:
    import quality
    import freeze
except ImportError:
    quality=freeze=None


class PackagingQualityTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(quality,'Exact finite-menu quality analyzer is required')
        self.assertIsNotNone(freeze,'Source-freeze verifier is required')

    def test_pareto_keeps_margin_lag_incomparability(self):
        rows=[{'id':'exact','margin':'0','repaint':2,'lag':'0'},
              {'id':'buffered','margin':'1/8','repaint':2,'lag':'1/8'},
              {'id':'wasteful','margin':'1/8','repaint':9,'lag':'1/8'}]
        self.assertEqual(quality.pareto(rows),['exact','buffered'])

    def test_canonical_freeze_detects_mutation_and_new_executable(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            (root/'a.py').write_text('value = 1\n')
            manifest=freeze.create(root,root/'freeze-manifest.json')
            self.assertTrue(freeze.verify(root,root/'freeze-manifest.json')['verified'])
            (root/'a.py').write_text('value = 2\n')
            with self.assertRaises(ValueError):freeze.verify(root,root/'freeze-manifest.json')
            (root/'a.py').write_text('value = 1\n')
            (root/'b.js').write_text('const x = 0;\n')
            with self.assertRaises(ValueError):freeze.verify(root,root/'freeze-manifest.json')

    def test_freeze_cannot_silently_be_replaced(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);(root/'a.py').write_text('pass\n')
            freeze.create(root,root/'freeze-manifest.json')
            with self.assertRaises(FileExistsError):freeze.create(root,root/'freeze-manifest.json')


if __name__=='__main__':unittest.main()
