"""End-to-end build, source-freeze, and generic subject contracts."""
import copy
import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def module(name):
    spec=importlib.util.spec_from_file_location("pipeline_"+name,ROOT/(name+".py"))
    result=importlib.util.module_from_spec(spec); spec.loader.exec_module(result); return result


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ready=(ROOT/"freeze.py").exists()
        if cls.ready: cls.freeze=module("freeze")
        cls.builder=module("build_explorer")

    def temporary_core(self):
        self.assertTrue(self.ready,"The freeze verifier has not yet been implemented")
        temp=tempfile.TemporaryDirectory(prefix="q88-freeze-test-"); self.addCleanup(temp.cleanup)
        dst=Path(temp.name)
        for rel in self.freeze.source_paths(ROOT):
            target=dst/rel; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/rel,target)
        return dst

    def test_generic_repaired_warrant_and_bridge_contract(self):
        for path in sorted((ROOT/"certificates").glob("*.json")):
            c=json.loads(path.read_text())
            self.assertEqual(c["scope"]["empirical_claims"],[])
            for l in c["layouts"]:
                for case in ("full/repaired","seq/repaired","both/repaired"):
                    self.assertTrue(l["audits"][case]["adequate"],(path.name,l["id"],case))
                for law in ("inverse","getput","putget","putput","actions_commute"):
                    self.assertTrue(l["lens"][law])

    def test_freeze_roundtrip(self):
        dst=self.temporary_core(); manifest=self.freeze.create(dst)
        self.assertEqual(self.freeze.verify(dst)["manifest_id"],manifest["manifest_id"])

    def test_freeze_rejects_changed_source(self):
        dst=self.temporary_core(); self.freeze.create(dst)
        p=dst/"compiler.py"; p.write_bytes(p.read_bytes()+b"\n# altered\n")
        with self.assertRaises(ValueError): self.freeze.verify(dst)

    def test_freeze_rejects_missing_source(self):
        dst=self.temporary_core(); self.freeze.create(dst); (dst/"checker.py").unlink()
        with self.assertRaises(ValueError): self.freeze.verify(dst)

    def test_freeze_rejects_extra_core_source(self):
        dst=self.temporary_core(); self.freeze.create(dst); (dst/"special_case.py").write_text("print('fork')\n")
        with self.assertRaises(ValueError): self.freeze.verify(dst)

    def test_freeze_cannot_silently_overwrite(self):
        dst=self.temporary_core(); self.freeze.create(dst)
        with self.assertRaises(ValueError): self.freeze.create(dst)

    def test_forged_manifest_identifier_rejected(self):
        dst=self.temporary_core(); self.freeze.create(dst)
        p=dst/"freeze-manifest.json"; m=json.loads(p.read_text()); m["manifest_id"]="0"*64; p.write_text(json.dumps(m))
        with self.assertRaises(ValueError): self.freeze.verify(dst)

    def test_holdout_is_required_when_requested(self):
        dst=self.temporary_core(); self.freeze.create(dst)
        with self.assertRaises(ValueError): self.freeze.verify(dst,require_holdout=True)

    def test_prefreeze_generator_is_rejected(self):
        dst=self.temporary_core(); (dst/"holdout").mkdir()
        (dst/"holdout"/"generate.py").write_text("# preselected data generator\n")
        with self.assertRaises(ValueError): self.freeze.create(dst)

    def test_baseline_alias_is_not_a_fresh_subject(self):
        dst=self.temporary_core(); manifest=self.freeze.create(dst)
        s=json.loads((dst/"worlds"/"world1_boolean_lattice.json").read_text())
        s["id"]="world4_forged_baseline"; s["title"]="Forged renamed baseline"
        subject_path="worlds/world4_forged_baseline.json"
        (dst/subject_path).write_text(json.dumps(s)); (dst/"holdout").mkdir()
        generator_path="holdout/generate.py"; (dst/generator_path).write_text("# forgery fixture, not a fresh subject\n")
        r=dict(schema="q88-holdout-1",manifest_id=manifest["manifest_id"],
            manifest_file_sha256=self.freeze.sha(dst/"freeze-manifest.json"),selected_utc=datetime.now(timezone.utc).isoformat(),
            subject_id=s["id"],subject_path=subject_path,subject_sha256=self.freeze.sha(dst/subject_path),
            generator_path=generator_path,generator_sha256=self.freeze.sha(dst/generator_path),selection_statement="Forgery test")
        (dst/"holdout"/"receipt.json").write_text(json.dumps(r))
        with self.assertRaises(ValueError): self.freeze.verify(dst,require_holdout=True)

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

    def test_holdout_receipt_tampering_when_present(self):
        receipt=ROOT/"holdout"/"receipt.json"
        if not receipt.exists(): self.skipTest("No blind subject has yet been selected")
        dst=self.temporary_core()
        shutil.copyfile(ROOT/"freeze-manifest.json",dst/"freeze-manifest.json")
        r=json.loads(receipt.read_text())
        for key in ("subject_path","generator_path"):
            target=dst/r[key]; target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(ROOT/r[key],target)
        (dst/"holdout").mkdir(exist_ok=True)
        r["manifest_id"]="0"*64; (dst/"holdout"/"receipt.json").write_text(json.dumps(r))
        with self.assertRaises(ValueError): self.freeze.verify(dst,require_holdout=True)


if __name__=="__main__":
    unittest.main()
