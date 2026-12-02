"""End-to-end build and generic subject contracts."""
import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def module(name):
    spec=importlib.util.spec_from_file_location("pipeline_"+name,ROOT/(name+".py"))
    result=importlib.util.module_from_spec(spec); spec.loader.exec_module(result); return result


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.builder=module("build_explorer")

    def test_generic_repaired_warrant_and_bridge_contract(self):
        for path in sorted((ROOT/"certificates").glob("*.json")):
            c=json.loads(path.read_text())
            self.assertEqual(c["scope"]["empirical_claims"],[])
            for l in c["layouts"]:
                for case in ("full/repaired","seq/repaired","both/repaired"):
                    self.assertTrue(l["audits"][case]["adequate"],(path.name,l["id"],case))
                for law in ("inverse","getput","putget","putput","actions_commute"):
                    self.assertTrue(l["lens"][law])

    def test_degradation_requires_originally_sound_cue(self):
        s=json.loads((ROOT/"worlds"/"world1_boolean_lattice.json").read_text())
        for c in s["layouts"][0]["claims"]: c["answer"]=False
        cert=module("compiler").compile_subject(s)
        with self.assertRaises(RuntimeError): module("run_all").check_holdout_contract(cert)

    def test_joint_optimum_cannot_hide_behind_one_inversion(self):
        cert=json.loads((ROOT/"certificates"/"world1_boolean_lattice.json").read_text())
        cert["pareto"]["minimizers"]["seq"].append("height_grid")
        with self.assertRaises(RuntimeError): module("run_all").check_holdout_contract(cert)

    def test_duplicate_subject_ids_in_explorer_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            dst=Path(td); (dst/"worlds").mkdir(); (dst/"certificates").mkdir()
            for name in ("explorer.js","explorer.html.in"): shutil.copyfile(ROOT/name,dst/name)
            subject=ROOT/"worlds"/"world1_boolean_lattice.json"
            cert=ROOT/"certificates"/subject.name
            for name in ("one.json","two.json"):
                shutil.copyfile(subject,dst/"worlds"/name); shutil.copyfile(cert,dst/"certificates"/name)
            with self.assertRaises(ValueError): self.builder.build(dst)

    def test_offline_html_determinism(self):
        a=self.builder.build(); b=self.builder.build()
        self.assertEqual(a,b)
        self.assertNotIn('__Q88_DATA__',a)

    def test_html_safely_embeds_script_like_labels(self):
        with tempfile.TemporaryDirectory() as td:
            dst=Path(td); (dst/"worlds").mkdir(); (dst/"certificates").mkdir()
            for name in ("explorer.js","explorer.html.in"): shutil.copyfile(ROOT/name,dst/name)
            p=next((ROOT/"worlds").glob("world1*.json")); s=json.loads(p.read_text())
            s["title"]="</script><script>globalThis.injected=true</script>"
            c=json.loads((ROOT/"certificates"/p.name).read_text()); c["subject_hash"]=hashlib.sha256(self.builder.canonical(s).encode()).hexdigest()
            (dst/"worlds"/p.name).write_text(json.dumps(s)); (dst/"certificates"/p.name).write_text(json.dumps(c))
            html=self.builder.build(dst)
            self.assertNotIn(s["title"],html)
            self.assertIn('\\u003c/script>',html)

if __name__=="__main__":
    unittest.main()
