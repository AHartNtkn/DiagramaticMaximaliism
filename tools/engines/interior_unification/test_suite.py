#!/usr/bin/env python3
"""Behavioral specification, deliberately written before either executable."""
import ast
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    "algebra": {"section": (9, 1), "raw_section": (9, 0)},
    "order": {"two": (2304, 0), "three": (1, 1), "partial": (2304, 32)},
    "convex": {"inconsistent": (5, 0), "interval": (5, 2), "relaxed": (5, 1)},
    "topology": {"twisted": (8, 0), "untwisted": (8, 2), "open": (8, 2),
                 "parity_one": (2, 0), "parity_zero": (2, 2), "rational_one": (1, 1), "rational_zero": (1, 1)}}


def run(script, *args, optimized=False):
    return subprocess.run([sys.executable, "-I"] + (["-O"] if optimized else []) +
                          [str(script), *map(str, args)], text=True, capture_output=True)


class KernelBehavior(unittest.TestCase):
    def require_executables(self):
        self.assertTrue((ROOT / "engine.py").is_file(), "missing executable engine.py")
        self.assertTrue((ROOT / "checker.py").is_file(), "missing standalone checker.py")

    def generate(self, source, destination):
        self.require_executables()
        p = run(ROOT / "engine.py", "--input", source, "--output", destination)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return json.loads(destination.read_text(encoding="utf-8"))

    def test_development_exact_counts_and_independent_replay(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            for name, tasks in EXPECTED.items():
                with self.subTest(probe=name):
                    receipt = Path(temp) / (name + ".receipt.json")
                    r = self.generate(ROOT / "development" / (name + ".json"), receipt)
                    for task, (candidates, solutions) in tasks.items():
                        self.assertEqual(r["tasks"][task]["candidate_count"], candidates)
                        self.assertEqual(r["tasks"][task]["solution_count"], solutions)
                    p = run(ROOT / "checker.py", "--input", ROOT / "development" / (name + ".json"), "--receipt", receipt)
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_image_and_active_normalization_are_distinguished(self):
        with tempfile.TemporaryDirectory() as temp:
            r = self.generate(ROOT / "development/algebra.json", Path(temp) / "r.json")
            self.assertEqual(r["tasks"]["section"]["image"], {"s": [0, 2]})
            self.assertEqual(r["tasks"]["section"]["raw_closed"], 1)
            self.assertEqual(r["normalizers"]["closed"]["raw_closed"], 1)
            self.assertEqual(r["normalizers"]["active"]["raw_closed"], 0)
            self.assertEqual(r["normalizers"]["active"]["fixed"], {"s": [0, 2]})
            self.assertEqual(r["normalizers"]["active"]["max_distance"], 1)

    def test_galois_closures_and_transport_defect(self):
        with tempfile.TemporaryDirectory() as temp:
            a = self.generate(ROOT / "development/algebra.json", Path(temp) / "a.json")
            self.assertEqual(a["polarities"]["C"]["row_closure"], [0, 1])
            self.assertEqual(a["polarities"]["C"]["column_closure"], [0, 1])
            b = self.generate(ROOT / "development/convex.json", Path(temp) / "b.json")
            self.assertEqual(b["transports"]["inclusion"]["exact_image"], 0)
            self.assertEqual(b["transports"]["inclusion"]["defect"], 1)
            self.assertEqual(b["transports"]["forget"]["requirements_match"], 0)

    def test_noncollapse_is_computed(self):
        with tempfile.TemporaryDirectory() as temp:
            r = self.generate(ROOT / "development/topology.json", Path(temp) / "r.json")
            for q in r["quotients"].values():
                self.assertEqual(q["descends"], 0)
                self.assertEqual(q["witness"], [0, 1])

    def test_minimal_declared_absorption_profile_uses_one_whole_law_bundle(self):
        with tempfile.TemporaryDirectory() as temp:
            r = self.generate(ROOT / "development/algebra.json", Path(temp) / "r.json")
            self.assertEqual({k: v["tier"] for k, v in r["profiles"].items()},
                             {"native": "A", "local": "L", "global_catalogue": "E", "unattainable_catalogue": "U"})
            self.assertEqual(r["profiles"]["local"]["candidates"][0]["absorbs"], 0)
            self.assertEqual(r["profiles"]["local"]["candidates"][1]["absorbs"], 1)
            self.assertEqual(r["profiles"]["local"]["candidates"][1]["law_truths"], {"fixed": 1, "idempotence": 1})

    def test_declared_extension_catalogue_is_complete_and_three_maps_reflect(self):
        data = json.loads((ROOT / "development/order.json").read_text(encoding="utf-8"))
        models = {x["id"]: x for x in data["structures"]}
        relation = {tuple(row) for row in models["P"]["rels"][0]["tuples"]}
        size = models["P"]["sorts"]["p"]
        declared = [[None] * size for _ in range(models["L"]["sorts"]["e"])]
        for e, point, rank in models["L"]["ops"][0]["table"]:
            declared[e][point] = rank
        complete = {tuple(permutation.index(i) for i in range(size)) for permutation in itertools.permutations(range(size))
                    if all(a == b or permutation.index(a) < permutation.index(b) for a, b in relation)}
        self.assertEqual(len(complete), 48)
        self.assertEqual(set(map(tuple, declared)), complete)
        three = next(t for t in data["tasks"] if t["id"] == "three")
        maps = [declared[var["domain"][0]] for var in three["vars"]]
        for a in range(size):
            for b in range(size):
                self.assertEqual(all(rank[a] <= rank[b] for rank in maps), (a, b) in relation)

    def test_long_singleton_variable_family_is_not_truncated(self):
        with tempfile.TemporaryDirectory() as temp:
            source, receipt = Path(temp) / "i.json", Path(temp) / "r.json"
            source.write_text(json.dumps({"version": "q98-finite-1", "tasks": [{"id": "one",
                "vars": [{"name": "v"+str(i), "domain": [0]} for i in range(1500)]}]}), encoding="utf-8")
            r = self.generate(source, receipt)
            self.assertEqual(len(r["tasks"]["one"]["witness"]), 1500)
            p = run(ROOT / "checker.py", "--input", source, "--receipt", receipt)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_computed_receipt_number_overflow_is_rejected_before_emission(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            source, receipt = Path(temp) / "i.json", Path(temp) / "r.json"
            source.write_text(json.dumps({"version": "q98-finite-1", "tasks": [{"id": "one"}],
                "quotients": [{"id": "q", "states": [{"task": "one", "observation": ["mul", 2**1023, 2**1023]}]}]}), encoding="utf-8")
            p = run(ROOT / "engine.py", "--input", source, "--output", receipt)
            self.assertNotEqual(p.returncode, 0, "generator emitted a receipt forbidden by its numeric schema")
            self.assertFalse(receipt.exists())

    def test_null_reading_arrow_is_not_silently_omitted(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            source, receipt = Path(temp) / "i.json", Path(temp) / "r.json"
            source.write_text(json.dumps({"version": "q98-finite-1",
                "structures": [{"id": "S", "sorts": {"s": 1}, "ops": [], "rels": []}],
                "tasks": [{"id": "t", "source": "S", "target": "S", "over": None}]}), encoding="utf-8")
            p = run(ROOT / "engine.py", "--input", source, "--output", receipt)
            self.assertNotEqual(p.returncode, 0, "explicit null reading was treated as absent")

    def test_profile_domain_bound_cannot_hide_behind_empty_candidates(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            source, receipt = Path(temp) / "i.json", Path(temp) / "r.json"
            data = {"version": "q98-finite-1", "structures": [{"id": "S", "sorts": {"s": 2}, "ops": [], "rels": []}],
                "profiles": [{"id": "P", "structure": "S", "candidates": [], "laws": [{"id": "l", "sort": "s",
                    "vars": [{"name": "x"+str(i), "structure": "S", "sort": "s"} for i in range(18)],
                    "left": ["var", "x0"], "right": ["var", "x0"]}]}]}
            canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
            proof = {"version": "q98-receipt-1", "input_sha256": hashlib.sha256(canonical).hexdigest(),
                "axioms": {}, "normalizers": {}, "profiles": {"P": {"candidates": [], "level": None, "tier": "U"}},
                "tasks": {}, "polarities": {}, "transports": {}, "quotients": {},
                "validated": {"structures": ["S"], "arrows": [], "identities": [], "compositions": [], "transport_compositions": []}}
            source.write_text(json.dumps(data), encoding="utf-8")
            receipt.write_text(json.dumps(proof), encoding="utf-8")
            p = run(ROOT / "checker.py", "--input", source, "--receipt", receipt)
            self.assertNotEqual(p.returncode, 0, "checker admitted an oversized law domain without evaluating a candidate")

    def test_empty_assignment_and_empty_test_family(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.json"
            receipt = Path(temp) / "receipt.json"
            source.write_text(json.dumps({"version": "q98-finite-1", "tasks": [
                {"id": "unit", "vars": [], "constraints": []},
                {"id": "zero", "vars": [], "constraints": [{"id": "false", "predicate": ["eq", 0, 1]}]}],
                "polarities": [{"id": "P", "task": "unit"}]}), encoding="utf-8")
            r = self.generate(source, receipt)
            self.assertEqual(r["tasks"]["unit"]["solution_count"], 1)
            self.assertEqual(r["tasks"]["zero"]["solution_count"], 0)
            self.assertEqual(r["tasks"]["zero"]["dual"], [0])
            p = run(ROOT / "checker.py", "--input", source, "--receipt", receipt)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_checker_has_no_sibling_dependency_and_works_optimized(self):
        self.require_executables()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp)
            shutil.copyfile(ROOT / "checker.py", folder / "checker.py")
            source = ROOT / "development/convex.json"
            receipt = folder / "r.json"
            self.generate(source, receipt)
            p = run(folder / "checker.py", "--input", source, "--receipt", receipt, optimized=True)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_executable_syntax_uses_no_asserts_floats_or_domain_dispatch(self):
        self.require_executables()
        for filename in ("engine.py", "checker.py"):
            text = (ROOT / filename).read_text(encoding="utf-8")
            tree = ast.parse(text)
            self.assertFalse(any(isinstance(n, ast.Assert) for n in ast.walk(tree)))
            self.assertFalse(any(isinstance(n, ast.Constant) and type(n.value) is float for n in ast.walk(tree)))
            for word in ("algebra", "convex", "topology", "Farkas", "crown", "holonomy"):
                self.assertNotIn(word, text)
        imports = []
        for node in ast.walk(ast.parse((ROOT / "checker.py").read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                imports.extend(x.name.split(".")[0] for x in node.names)
            if isinstance(node, ast.ImportFrom):
                imports.append((node.module or "").split(".")[0])
        self.assertTrue(set(imports) <= set(sys.stdlib_module_names), imports)


if __name__ == "__main__":
    unittest.main(verbosity=2)
