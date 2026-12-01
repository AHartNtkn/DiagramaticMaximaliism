import copy
import importlib.util
from pathlib import Path
import tempfile
import unittest
from datetime import datetime, timezone
import json

import checker
import engine
import worlds
import run_all

HERE=Path(__file__).resolve().parent
freeze=None;forgeries=None
if (HERE/'freeze.py').exists():import freeze
if (HERE/'forgeries.py').exists():import forgeries


class ReplayTests(unittest.TestCase):
    def test_manifest_detects_changed_and_added_sources(self):
        self.assertIsNotNone(freeze,'source freeze implementation required')
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/'a.py').write_text('print(1)\n')
            m=freeze.build_manifest(root)
            self.assertTrue(freeze.verify_manifest(root,m))
            (root/'a.py').write_text('print(2)\n')
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)
            (root/'a.py').write_text('print(1)\n');(root/'new.js').write_text('true;')
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)

    def test_manifest_cannot_be_replaced_or_escape_root(self):
        self.assertIsNotNone(freeze,'source freeze implementation required')
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/'a.py').write_text('print(1)\n');freeze.create_manifest(root)
            with self.assertRaises(ValueError):freeze.create_manifest(root)
            m=freeze.build_manifest(root);m['files'][0]['path']='../outside.py'
            with self.assertRaises(ValueError):freeze.verify_manifest(root,m)

    def test_every_forgery_is_rejected_independently(self):
        self.assertIsNotNone(forgeries,'forgery suite implementation required')
        records=[(s,engine.certificate(s)) for s in worlds.all_worlds()]
        attacks=forgeries.make_forgeries(records)
        self.assertGreaterEqual(len(attacks),16)
        self.assertEqual(len(attacks),len({a['name'] for a in attacks}))
        for attack in attacks:
            with self.subTest(attack=attack['name']):
                self.assertFalse(checker.verify(attack['spec'],attack['certificate']))
        for s,c in records:self.assertTrue(checker.verify(s,c))

    def test_holdout_cannot_be_a_renamed_disclosed_declaration(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);(root/'inputs').mkdir();(root/'holdout').mkdir();(root/'a.py').write_text('print(1)')
            s=worlds.world1();(root/'inputs/disclosed.json').write_text(json.dumps(s));freeze.create_manifest(root)
            s['id']='renamed';s['title']='renamed too';path=root/'holdout/repeated.json';path.write_text(json.dumps(s))
            receipt={'schema':'q81-holdout-1','selected_utc':datetime.now(timezone.utc).isoformat(),
                     'freeze_sha256':freeze.sha(root/freeze.NAME),'input_path':'holdout/repeated.json','input_sha256':freeze.sha(path)}
            (root/'holdout/selection-receipt.json').write_text(json.dumps(receipt))
            with self.assertRaises(ValueError):freeze.verify_holdout(root)

    def test_holonomy_forgeries_use_valid_atlases(self):
        records=[(s,engine.certificate(s)) for s in sorted(worlds.all_worlds(),key=lambda x:x['id'])]
        for attack in forgeries.make_forgeries(records):
            if attack['name'] in ('global_chart_on_holonomy','false_minimum_atlas','forged_block_transition'):
                self.assertTrue(engine.analyze(attack['spec'])['atlas']['admissible'])

    def test_published_outputs_checked_before_replacement(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'certificate.json';path.write_bytes(b'forged')
            with self.assertRaises(ValueError):run_all.install_or_compare(path,b'correct',False)
            self.assertEqual(path.read_bytes(),b'forged')
            run_all.install_or_compare(path,b'correct',True)
            self.assertEqual(path.read_bytes(),b'correct')
            run_all.install_or_compare(path,b'correct',False)


if __name__=='__main__':unittest.main()
