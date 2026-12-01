import importlib.util
import json
import pathlib
import tempfile
import unittest

ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('run_all',ROOT/'run_all.py')
replay=importlib.util.module_from_spec(spec);spec.loader.exec_module(replay)


class ReplayTests(unittest.TestCase):
    def test_saved_report_is_recomputed_and_independently_checked(self):
        d=dict(version=1,kind='continuous',id='replay',world='test',
               candidates=[dict(id='g',geometry=dict(type='circle',center=['0','0'],radius='2'))])
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/'data.json';r=pathlib.Path(td)/'report.json'
            p.write_text(json.dumps(d));r.write_text(json.dumps(replay.analyze(d)))
            self.assertTrue(replay.check_report(p,r)['verified'])
            bad=json.loads(r.read_text());bad['candidates'][0]['reach']='3';r.write_text(json.dumps(bad))
            with self.assertRaises(ValueError):replay.check_report(p,r)

    def test_duplicate_input_keys_are_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p=pathlib.Path(td)/'bad.json';p.write_text('{"a":1,"a":2}')
            with self.assertRaises(ValueError):replay.read_json(p)


if __name__=='__main__':unittest.main()
