"""End-to-end mathematical regression and property tests (stdlib only)."""
import copy
import importlib
import json
from pathlib import Path
import unittest
import ast
from fractions import Fraction

from generate_probes import probes, affine, basic, ctor, candidate, interval, T, OUT

HERE = Path(__file__).resolve().parent


def midpoint_spec():
    x = ["var", "t"]
    return {
        "schema": "q115-v1", "parameters": ["t"],
        "base_domain": ["and", ["ge", x, 0], ["le", x, 1]],
        "axioms": {}, "claim": ["ge", ["mul", x, x], 0],
        "witness_condition": ["eq", ["var", "out"], 1],
        "terminals": {},
        "constructors": {
            "chart0": {"args": [], "value": ["div", x, x], "requires": True},
            "chart1": {"args": [], "value": ["div", ["sub", 1, x], ["sub", 1, x]], "requires": True},
            "total": {"args": [], "value": 1, "requires": True}},
        "policies": [{"id": "base", "constructors": ["chart0", "chart1"]},
                     {"id": "upgrade", "constructors": ["chart0", "chart1", "total"]}],
        "candidate": {"nodes": [{"op": "chart0", "args": []}]},
        "hypothesis_atoms": {"nz": ["ne", x, 0]},
        "hypotheses": [{"id": "nonzero", "formula": ["atom", "nz"]}],
        "guards": {"zero": ["eq", x, 0]}, "start": "1/2",
        "limits": {"max_nodes": 1, "max_branches": 1}}


class IntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = importlib.import_module("engine")
        cls.checker = importlib.import_module("checker")

    def checked(self, spec):
        certificate = self.engine.solve(spec)
        self.assertEqual(certificate["status"], "CERTIFIED", certificate)
        checked = self.checker.check(spec, certificate)
        self.assertTrue(checked["valid"], checked)
        return certificate

    def test_three_pairwise_incomparable_repairs(self):
        c = self.engine.solve(midpoint_spec())
        self.assertEqual(c["status"], "CERTIFIED", c)
        self.assertEqual({r["family"] for r in c["frontier"]}, {"R1", "R2", "R3"})
        self.assertFalse(c["diagnosis"]["refutation_cells"])
        self.assertTrue(c["diagnosis"]["singularity_cells"])
        self.assertIsNone(c["obstruction"])

    def test_no_false_obstruction_on_budget_exhaustion(self):
        s = midpoint_spec()
        s["limits"]["max_programs"] = 1
        c = self.engine.solve(s)
        self.assertEqual(c["status"], "INCONCLUSIVE")
        self.assertNotIn("obstruction", c)

    def test_unsupported_dimension_is_explicit(self):
        s = midpoint_spec()
        s["parameters"] = ["t", "u"]
        c = self.engine.solve(s)
        self.assertEqual(c["status"], "INCONCLUSIVE")

    def test_float_input_rejected(self):
        s = midpoint_spec()
        s["start"] = 0.5
        self.assertEqual(self.engine.solve(s)["status"], "INVALID_INPUT")

    def test_all_contrasting_probes_independently_checked(self):
        for name, spec in probes().items():
            with self.subTest(probe=name):
                self.checked(spec)

    def test_exact_weakest_hypothesis(self):
        c = self.checked(probes()["03_minimal_hypothesis"])
        self.assertEqual(c["r1_maximal"], ["nonnegative"])
        self.assertEqual({r["hypothesis"] for r in c["frontier"]}, {"nonnegative"})
        weak = next(h for h in c["hypotheses"] if h["id"] == "too_weak")
        self.assertFalse(weak["success"])
        self.assertTrue(weak["counterexample_cells"])

    def test_antivacuity_and_declared_leakage_barrier(self):
        c = self.checked(probes()["04_vacuity_and_leakage"])
        reasons = {h["id"]: h["reason"] for h in c["hypotheses"]}
        self.assertEqual(reasons["empty"], "EMPTY")
        self.assertEqual(reasons["singleton"], "ZERO_DIMENSION")
        self.assertEqual(reasons["finite"], "ZERO_DIMENSION")
        self.assertEqual(reasons["claim_reference"], "UNAPPROVED_SYNTAX")
        self.assertEqual(reasons["unapproved"], "UNAPPROVED_SYNTAX")
        self.assertEqual(reasons["semantic_leak"], "CONCLUSION_EQUIVALENT")

    def test_semantic_obstruction_and_overlapping_failures(self):
        c = self.checked(probes()["01b_semantic_refutation"])
        self.assertEqual(c["obstruction"]["kind"], "SEMANTIC_VOCABULARY")
        self.assertTrue(c["diagnosis"]["overlap_cells"])
        self.assertFalse(c["frontier"])

    def test_true_claim_and_total_constructor_can_have_proof_failure(self):
        c = self.checked(probes()["06_proof_obligation_failure"])
        self.assertFalse(c["diagnosis"]["singularity_cells"])
        self.assertFalse(c["diagnosis"]["refutation_cells"])
        self.assertTrue(c["diagnosis"]["proof_failure_cells"])

    def test_irrational_event_is_interior_of_rational_segment(self):
        c = self.checked(probes()["07_irrational_wall"])
        self.assertEqual(len(c["drags"]), 1)
        drag = c["drags"][0]
        self.assertEqual(drag["kind"], "SEGMENT")
        self.assertEqual(drag["event"]["kind"], "algebraic")
        self.assertFalse(drag["event_at_endpoint"])

    def test_irrational_boundary_and_disconnected_domain_are_distinct(self):
        c = self.checked(probes()["08_irrational_boundary"])
        self.assertEqual({d["kind"] for d in c["drags"]}, {"IRRATIONAL_BOUNDARY"})
        c = self.checked(probes()["09_disconnected_refutation"])
        self.assertEqual({d["kind"] for d in c["drags"]}, {"DISCONNECTED"})

    def test_everywhere_false_cannot_have_valid_start(self):
        c = self.checked(probes()["10_everywhere_false"])
        self.assertEqual({d["kind"] for d in c["drags"]}, {"NO_VALID_GENERIC_START"})
        self.assertFalse(c["diagnosis"]["valid_cells"])
        self.assertEqual(c["obstruction"]["kind"], "SEMANTIC_VOCABULARY")

    def test_incomparable_named_axiom_supports(self):
        c = self.checked(probes()["11_incomparable_axiom_supports"])
        self.assertEqual({tuple(r["axiom_support"]) for r in c["frontier"]},
                         {("nonnegative",), ("at_least_one",)})

    def test_minimal_supports_are_not_minimum_cardinality_only(self):
        s = basic(interval(-2, 2), ["ge", T, 0], {"unit": ctor(1)},
                  candidate("unit"), ["eq", OUT, 1])
        s["axioms"] = {"a": ["ge", T, 0], "b": ["gt", T, -1],
                       "c": ["or", ["le", T, -1], ["ge", T, 0]]}
        c = self.checked(s)
        self.assertEqual({tuple(r["axiom_support"]) for r in c["frontier"]}, {("a",), ("b", "c")})

    def test_weakest_hypotheses_can_be_incomparable(self):
        s = basic(interval(-2, 2), ["ne", T, 0], {"inv": ctor(["div", 1, T])},
                  candidate("inv"), True)
        s["hypothesis_atoms"] = {"positive": ["gt", T, 0], "negative": ["lt", T, 0]}
        s["hypotheses"] = [{"id": k, "formula": ["atom", k]} for k in s["hypothesis_atoms"]]
        s["start"] = 1
        c = self.checked(s)
        self.assertEqual(c["r1_maximal"], ["negative", "positive"])
        self.assertEqual(len(c["frontier"]), 2)

    def test_synthesis_uses_two_nodes_and_repeated_reference(self):
        c = self.checked(probes()["12_dag_synthesis"])
        programs = {p["id"]: p for p in c["programs"]}
        self.assertTrue(c["frontier"])
        for r in c["frontier"]:
            ns = programs[r["programs"][0]]["nodes"]
            self.assertEqual(len(ns), 2)
            self.assertEqual(ns[1]["args"], [{"node": 0}, {"node": 0}])

    def test_affine_chart_transport_property(self):
        original = probes()["02_three_way_pareto"]
        c = self.checked(original)
        def profile(r):
            return (r["family"], r["hypothesis"], r["branches"], r["policy"], tuple(r["axiom_support"]))
        for scale in (-3, -2, -1, 1, 2, 3):
            for shift in (-1, 0, 2):
                with self.subTest(scale=scale, shift=shift):
                    d = self.checked(affine(original, scale, shift, "renamed"))
                    self.assertEqual(len(c["cells"]), len(d["cells"]))
                    converted = {profile(r): r for r in d["frontier"]}
                    self.assertEqual({profile(r) for r in c["frontier"]}, set(converted))
                    for r in c["frontier"]:
                        mapped = sorted(i if scale > 0 else len(c["cells"]) - 1 - i for i in r["loss_cells"])
                        self.assertEqual(mapped, converted[profile(r)]["loss_cells"])

    def test_all_operational_budgets_are_inconclusive(self):
        for field in ("max_steps", "max_programs", "max_cells", "max_repairs"):
            with self.subTest(field=field):
                s = midpoint_spec()
                s["limits"][field] = 1
                c = self.engine.solve(s)
                self.assertEqual(c["status"], "INCONCLUSIVE", c)
                self.assertNotIn("frontier", c)
                self.assertNotIn("obstruction", c)

    def test_cancelled_and_multiplied_zero_division_hole_is_retained(self):
        s = basic(interval(-1, 1), True, {"zero": ctor(["mul", 0, ["div", 1, T]])},
                  candidate("zero"), ["eq", OUT, 0])
        s["start"] = 1
        c = self.checked(s)
        self.assertTrue(c["diagnosis"]["singularity_cells"])
        self.assertFalse(c["frontier"])
        self.assertEqual(c["obstruction"]["kind"], "FINITE_GRAMMAR")

    def test_checker_recomputes_frontier_and_path_mathematics(self):
        s = midpoint_spec()
        c = self.checked(s)
        wrong = copy.deepcopy(c)
        wrong["frontier"] = wrong["frontier"][:-1]
        self.assertFalse(self.checker.check(s, wrong)["valid"])
        wrong = copy.deepcopy(c)
        wrong["drags"][0]["coefficients"][1] = "0"
        self.assertFalse(self.checker.check(s, wrong)["valid"])
        wrong = copy.deepcopy(c)
        wrong["drags"] = []
        self.assertFalse(self.checker.check(s, wrong)["valid"])

    def test_checker_rejects_false_support_minimality(self):
        s = probes()["11_incomparable_axiom_supports"]
        c = self.checked(s)
        c["frontier"][0]["axiom_support"] = []
        self.assertFalse(self.checker.check(s, c)["valid"])

    def test_production_files_have_no_floating_literals_or_dependency_on_engine(self):
        for filename in ("engine.py", "arith.py", "checker.py"):
            tree = ast.parse((HERE / filename).read_text(encoding="utf8"))
            self.assertFalse(any(isinstance(n, ast.Constant) and isinstance(n.value, float) for n in ast.walk(tree)))
        tree = ast.parse((HERE / "checker.py").read_text(encoding="utf8"))
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                imports.append((node.module or "").split(".")[0])
        self.assertNotIn("engine", imports)
        self.assertNotIn("arith", imports)


if __name__ == "__main__":
    unittest.main(verbosity=2)
