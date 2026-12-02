#!/usr/bin/env python3
"""Adversarial receipt/input mutations, each checked in an isolated process."""
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent


def invoke(script, *args):
    return subprocess.run([sys.executable, "-I", str(ROOT / script), *map(str, args)],
                          text=True, capture_output=True)


class ForgeryRejection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.folder = Path(cls.temp.name)
        cls.inputs = {}
        cls.receipts = {}
        if not (ROOT / "engine.py").is_file() or not (ROOT / "checker.py").is_file():
            return
        for name in ("algebra", "order", "convex", "topology"):
            source = ROOT / "development" / (name + ".json")
            dest = cls.folder / (name + ".receipt.json")
            p = invoke("engine.py", "--input", source, "--output", dest)
            if p.returncode:
                raise RuntimeError(p.stdout + p.stderr)
            cls.inputs[name] = json.loads(source.read_text(encoding="utf-8"))
            cls.receipts[name] = json.loads(dest.read_text(encoding="utf-8"))

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def reject(self, name="algebra", input_change=None, receipt_change=None, raw=None):
        self.assertIn(name, self.inputs, "missing executable engine.py/checker.py")
        data = copy.deepcopy(self.inputs[name])
        receipt = copy.deepcopy(self.receipts[name])
        if input_change:
            input_change(data)
        if receipt_change:
            receipt_change(receipt)
        if input_change:
            canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            receipt["input_sha256"] = hashlib.sha256(canonical).hexdigest()
        source = self.folder / "forged-input.json"
        proof = self.folder / "forged-receipt.json"
        source.write_text(raw if raw is not None else json.dumps(data), encoding="utf-8")
        proof.write_text(json.dumps(receipt), encoding="utf-8")
        p = invoke("checker.py", "--input", source, "--receipt", proof)
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("REJECT", p.stdout + p.stderr)

    def test_forged_dual_empty_cover(self):
        self.reject("topology", receipt_change=lambda r: r["tasks"]["twisted"].__setitem__("dual", []))

    def test_forged_dual_out_of_range(self):
        self.reject("convex", receipt_change=lambda r: r["tasks"]["inconsistent"].__setitem__("dual", [100]))

    def test_false_solution_count(self):
        self.reject(receipt_change=lambda r: r["tasks"]["raw_section"].__setitem__("solution_count", 1))

    def test_forged_section(self):
        self.reject(receipt_change=lambda r: r["tasks"]["section"]["witness"].__setitem__("s:1", 0))

    def test_false_raw_closure(self):
        self.reject(receipt_change=lambda r: r["normalizers"]["active"].__setitem__("raw_closed", 1))

    def test_false_observation_factorization(self):
        self.reject("topology", receipt_change=lambda r: r["quotients"]["rational_feasibility"].__setitem__("descends", 1))

    def test_tampered_transport_receipt(self):
        self.reject("convex", receipt_change=lambda r: r["transports"]["inclusion"].__setitem__("exact_image", 1))

    def test_false_polarity_closure_receipt(self):
        self.reject(receipt_change=lambda r: r["polarities"]["C"].__setitem__("row_closure", [1]))

    def test_wrong_input_digest(self):
        self.reject(receipt_change=lambda r: r.__setitem__("input_sha256", "0" * 64))

    def test_broken_universal_axiom(self):
        self.reject(input_change=lambda d: d["axioms"][0].__setitem__("predicate", ["eq", 0, 1]))

    def test_non_total_native_operation(self):
        self.reject(input_change=lambda d: d["structures"][0]["ops"][0]["table"].pop())

    def test_duplicate_native_operation_row(self):
        self.reject(input_change=lambda d: d["structures"][0]["ops"][0]["table"].append(d["structures"][0]["ops"][0]["table"][0]))

    def test_nonhomomorphic_arrow(self):
        self.reject(input_change=lambda d: d["arrows"][0].__setitem__("map", {"s": [0, 1, 0]}))

    def test_broken_functorial_equation(self):
        self.reject(input_change=lambda d: d["compositions"][0].__setitem__("first", "i"))

    def test_noncongruent_normalizer(self):
        self.reject(input_change=lambda d: d["normalizers"][3].__setitem__("map", {"s": [0, 2, 2]}))

    def test_nonterminating_repair_rank(self):
        self.reject(input_change=lambda d: d["normalizers"][3].__setitem__("rank", {"s": [0, 0, 0]}))

    def test_unreachable_normal_form(self):
        self.reject(input_change=lambda d: d["normalizers"][3].__setitem__("steps", {"s": []}))

    def test_broken_polarity_concept_axiom(self):
        self.reject(input_change=lambda d: d["polarities"][2].__setitem__("concepts", [{"rows": [], "columns": []}]))

    def test_broken_chu_equation(self):
        self.reject("convex", input_change=lambda d: d["transports"][0].__setitem__("columns", [1, 0, 2]))

    def test_broken_transport_composition(self):
        self.reject(input_change=lambda d: d["transport_compositions"][0].__setitem__("composite", "missing"))

    def test_unknown_field(self):
        self.reject(input_change=lambda d: d.__setitem__("trusted_result", 1))

    def test_unknown_receipt_field(self):
        self.reject(receipt_change=lambda r: r.__setitem__("trusted_result", 1))

    def test_json_float(self):
        self.reject(raw='{"version":"q98-finite-1","axioms":[{"id":"f","vars":[],"predicate":["eq",0.0,0]}]}')

    def test_boolean_as_integer(self):
        self.reject(raw='{"version":"q98-finite-1","structures":[{"id":"B","sorts":{"s":true},"ops":[],"rels":[]}]}')

    def test_duplicate_json_key(self):
        self.reject(raw='{"version":"q98-finite-1","version":"q98-finite-1"}')

    def test_nonfinite_json_number(self):
        self.reject(raw='{"version":"q98-finite-1","title":NaN}')

    def test_rational_zero_denominator(self):
        self.reject("convex", input_change=lambda d: d["axioms"][3].__setitem__("predicate", ["eq", {"q": [1, 0]}, 1]))

    def test_invalid_term_cannot_hide_in_boolean_shortcut(self):
        self.reject("convex", input_change=lambda d: d["axioms"][0].__setitem__("predicate", ["or", ["eq", 1, 1], ["eq", ["div", 1, 0], 0]]))

    def test_false_minimal_absorption_tier(self):
        self.reject(receipt_change=lambda r: r["profiles"]["local"].__setitem__("tier", "A"))

    def test_nonidentity_normalizer_cannot_claim_level_zero(self):
        self.reject(input_change=lambda d: d["profiles"][1]["candidates"][1].__setitem__("level", 0))

    def test_normalizer_cannot_be_laundered_between_structures(self):
        self.reject(input_change=lambda d: d["profiles"][1]["candidates"][1].__setitem__("normalizer", "closed"))

    def test_sorted_native_law_term_rejects_arithmetic_substitution(self):
        self.reject(input_change=lambda d: d["profiles"][1]["laws"][0].__setitem__("left", ["add", ["var", "x"], 0]))

    def test_duplicate_numerically_equal_rational_domain_values(self):
        self.reject("convex", input_change=lambda d: d["tasks"][0]["vars"][0].__setitem__("domain", [1, {"q": [2, 2]}]))

    def test_malicious_rational_dictionary_fields(self):
        self.reject("convex", input_change=lambda d: d["axioms"][3].__setitem__("predicate", ["eq", {"q": [1, 1], "extra": 0}, 1]))

    def test_predicates_cannot_be_used_as_numeric_arguments(self):
        self.reject("convex", input_change=lambda d: d["axioms"][3].__setitem__("predicate", ["eq", ["add", ["eq", 1, 1], 0], 1]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
