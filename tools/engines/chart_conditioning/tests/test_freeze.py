import importlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


class FreezeTests(unittest.TestCase):
    def module(self):
        self.assertTrue((ROOT/'freeze.py').exists(),'source-freeze protocol must be implemented')
        return importlib.import_module('freeze')

    def test_source_mutation_rejected(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n')
            m=f.create(root);self.assertEqual(f.verify(root)['files'],1)
            (root/'engine.py').write_text('VALUE = 2\n')
            with self.assertRaises(ValueError):f.verify(root)

    def test_new_executable_rejected(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n');f.create(root)
            (root/'holdout_special_case.py').write_text('VALUE = 2\n')
            with self.assertRaises(ValueError):f.verify(root)

    def test_refreeze_refused(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n');f.create(root)
            with self.assertRaises(ValueError):f.create(root)

    def test_manifest_cannot_escape_directory(self):
        f=self.module()
        self.assertRaises(ValueError,f.safe_path,ROOT,'../outside.py')
        self.assertRaises(ValueError,f.safe_path,ROOT,'/tmp/outside.py')

    def test_nested_source_and_non_template_html_are_frozen(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'pkg').mkdir();(root/'tests').mkdir()
            for name in ['engine.py','pkg/geometry.py','tests/browser.mjs','auxiliary.html']:
                (root/name).write_text('initial source\n')
            f.create(root)
            for name in ['pkg/geometry.py','tests/browser.mjs','auxiliary.html']:
                old=(root/name).read_text();(root/name).write_text('changed source\n')
                with self.assertRaises(ValueError,msg=name):f.verify(root)
                (root/name).write_text(old)

    def test_new_nested_or_alternative_executable_is_rejected(self):
        f=self.module()
        for name in ['pkg/bypass.py','tests/bypass.js','bypass.mjs','bypass.cjs','bypass.html','bypass.sh']:
            with self.subTest(name=name),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n');f.create(root)
                path=root/name;path.parent.mkdir(exist_ok=True);path.write_text('new source\n')
                with self.assertRaises(ValueError):f.verify(root)

    def test_source_symlink_directory_cannot_hide_unfrozen_modules(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/'project';outside=Path(tmp)/'outside';root.mkdir();outside.mkdir()
            (root/'engine.py').write_text('VALUE = 1\n');(outside/'hidden.py').write_text('VALUE = 2\n')
            (root/'pkg').symlink_to(outside,target_is_directory=True)
            with self.assertRaises(ValueError):f.create(root)

    def test_preexisting_holdout_metadata_anywhere_blocks_freeze_and_begin(self):
        f=self.module()
        for phase in ['freeze','begin']:
            with self.subTest(phase=phase),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n')
                if phase=='begin':f.create(root)
                (root/'staging').mkdir()
                (root/'staging'/'input.json').write_text(json.dumps({'schema':'q75.instance.v1','world':'W4'}))
                with self.assertRaises(ValueError):
                    (f.create if phase=='freeze' else f.begin_holdout)(root)

    def protocol_fixture(self,root):
        # A protocol-only process double; no benchmark holdout is selected here.
        (root/'checker.py').write_text('import json\nprint(json.dumps({"status":"ok","id":"protocol-fixture"}))\n')
        f=self.module();f.create(root);selection=f.begin_holdout(root)
        (root/'instances').mkdir();(root/'reports').mkdir()
        instance={'schema':'q75.instance.v1','id':'protocol-fixture','world':'W4',
                  'provenance':{'selection_nonce':selection['nonce']}}
        (root/'instances'/'protocol-fixture.json').write_text(json.dumps(instance))
        (root/'reports'/'protocol-fixture.json').write_text('{}')
        return f,selection,instance

    def test_invalid_selection_schema_nonce_and_time_cannot_create_receipt(self):
        for field,value in [('schema','invented'),('nonce',''),('begun_utc','2000-01-01T00:00:00+00:00'),
                            ('begun_utc','9999-01-01T00:00:00+00:00')]:
            with self.subTest(field=field,value=value),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp);f,selection,instance=self.protocol_fixture(root)
                selection[field]=value
                (root/'holdout-selection.json').write_text(json.dumps(selection))
                if field=='nonce':
                    instance['provenance']['selection_nonce']=value
                    (root/'instances'/'protocol-fixture.json').write_text(json.dumps(instance))
                with self.assertRaises(ValueError):
                    f.finish_holdout(root,'instances/protocol-fixture.json','reports/protocol-fixture.json','protocol test')
                self.assertFalse((root/'holdout-receipt.json').exists())

    def test_extra_unreceipted_holdout_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);f,_,instance=self.protocol_fixture(root)
            f.finish_holdout(root,'instances/protocol-fixture.json','reports/protocol-fixture.json','protocol test')
            self.assertEqual(f.verify_holdout(root)['status'],'ok')
            instance['id']='unreceipted'
            (root/'instances'/'unreceipted.json').write_text(json.dumps(instance))
            with self.assertRaises(ValueError):f.verify_holdout(root)

    def test_mutable_result_documents_do_not_exempt_new_executable_code(self):
        f=self.module()
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'engine.py').write_text('VALUE = 1\n')
            (root/'PROOFS.md').write_text('frozen theorem\n')
            (root/'Q75-resolution.md').write_text('results pending\n');f.create(root)
            (root/'Q75-resolution.md').write_text('results complete\n')
            (root/'INDEPENDENT-REPRODUCTION.md').write_text('replayed\n')
            (root/'explorer.html').write_text('generated output\n')
            f.verify(root)
            (root/'verification').mkdir();(root/'verification'/'bypass.py').write_text('VALUE = 2\n')
            with self.assertRaises(ValueError):f.verify(root)

    def test_node_success_record_must_cover_all_systems_and_use_checker_queries(self):
        runner=importlib.import_module('run_all')
        valid={'status':'ok','systems':16,'checks':1231,'checker_queries':444}
        runner.validate_node_summary(valid,16)
        for mutation in [{'systems':1},{'checker_queries':0},{'checks':1},
                         {'checker_queries':True},{'status':'skipped'}]:
            candidate=dict(valid);candidate.update(mutation)
            with self.assertRaises(ValueError):runner.validate_node_summary(candidate,16)


if __name__=='__main__':unittest.main()
