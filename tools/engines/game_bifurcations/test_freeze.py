import json
from pathlib import Path
import tempfile
import unittest

class FreezeTests(unittest.TestCase):
    def test_html_program_and_holdout_receipt_are_verified(self):
        from freeze import create,verify
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_root(tmp)
            page='<style>__STYLE__</style><script id="q66-data" type="application/json">__DATA__</script><script>__JAVASCRIPT__</script>'
            (root/'build_explorer.py').write_text('STYLE=""\nPAGE='+repr(page)+'\n')
            (root/'explorer.js').write_text('console.log(1);')
            html=page.replace('__STYLE__','').replace('__DATA__','{}').replace('__JAVASCRIPT__','console.log(1);')
            (root/'explorer.html').write_text(html)
            create(root)
            (root/'explorer.html').write_text(html.replace('console.log(1)','console.log(2)'))
            with self.assertRaises(ValueError):verify(root)
            (root/'explorer.html').write_text(html)
            (root/'controls'/'holdout.json').write_text('{}')
            with self.assertRaises(ValueError):verify(root)

    def make_root(self,path):
        root=Path(path)
        (root/'solver.py').write_text('print(1)\n')
        (root/'controls').mkdir()
        (root/'controls'/'control.json').write_text('{}\n')
        return root

    def test_code_and_inventory_tampering_rejected(self):
        from freeze import create,verify
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_root(tmp); create(root)
            self.assertTrue(verify(root)['verified'])
            (root/'solver.py').write_text('print(2)\n')
            with self.assertRaises(ValueError):verify(root)
            (root/'solver.py').write_text('print(1)\n')
            (root/'extra.js').write_text('1;\n')
            with self.assertRaises(ValueError):verify(root)
            (root/'extra.js').unlink()
            (root/'extra.html').write_text('<script>1;</script>')
            with self.assertRaises(ValueError):verify(root)

    def test_holdout_requires_preceding_immutable_freeze(self):
        from freeze import create,generate_holdout,verify
        with tempfile.TemporaryDirectory() as tmp:
            root=self.make_root(tmp)
            with self.assertRaises(FileNotFoundError):generate_holdout(root)
            create(root)
            receipt=generate_holdout(root,bytes(range(32)))
            game=json.loads((root/'controls'/'holdout.json').read_text())
            self.assertEqual(game['kind'],'normal')
            self.assertEqual(len(game['A']),3)
            self.assertTrue(verify(root)['verified'])
            self.assertEqual(receipt['manifest_sha256'],verify(root)['manifest_sha256'])
            with self.assertRaises(ValueError):generate_holdout(root)
            with self.assertRaises(ValueError):create(root)

if __name__=='__main__':unittest.main()
