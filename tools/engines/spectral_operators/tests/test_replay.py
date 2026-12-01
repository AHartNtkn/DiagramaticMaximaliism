import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('replay',ROOT/'run_all.py')
r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)

class ReplayGates(unittest.TestCase):
    def test_final_replay_requires_post_freeze_world(self):
        self.assertTrue(hasattr(r,'load_inputs'),'final replay must have an explicit holdout gate')
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);(root/'data').mkdir()
            base={'schema':'q80.input.v1','matrices':[],'families':[]}
            (root/'data/base-input.json').write_text(json.dumps(base))
            with self.assertRaisesRegex(ValueError,'holdout'):r.load_inputs(root,False)
            (root/'data/holdout-input.json').write_text(json.dumps(base))
            with self.assertRaisesRegex(ValueError,'world 4'):r.load_inputs(root,False)
            hold={'schema':'q80.input.v1','matrices':[{'world':4}],'families':[]}
            (root/'data/holdout-input.json').write_text(json.dumps(hold))
            names,data=r.load_inputs(root,False)
            self.assertEqual(names,['base-input.json','holdout-input.json'])
            self.assertEqual(data['matrices'],[{'world':4}])
            names,data=r.load_inputs(root,True)
            self.assertEqual(names,['base-input.json'])
            self.assertEqual(data,base)

if __name__=='__main__':unittest.main()
