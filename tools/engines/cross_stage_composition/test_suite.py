"""Behavioral and finite property tests for the finite composition contract."""

import ast
from copy import deepcopy
from fractions import Fraction
import importlib
import itertools
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

import make_probes as examples


ROOT = Path(__file__).resolve().parent


def scalar(value):
    return None if value is None else Fraction(value)


def renamed(spec, seed):
    """Bijectively rename identifiers, preserving every index and numeric value."""
    identifiers = set(spec["subject"]["atoms"])

    def gather(value):
        if isinstance(value, dict):
            if "id" in value:
                identifiers.add(value["id"])
            for item in value.values():
                gather(item)
        elif isinstance(value, list):
            for item in value:
                gather(item)

    gather(spec)
    rng = random.Random(seed)
    tokens = ["renamed_" + str(i) + "_" + str(rng.randrange(10 ** 12))
              for i in range(len(identifiers))]
    rng.shuffle(tokens)
    translation = dict(zip(sorted(identifiers), tokens))

    def walk(value):
        if isinstance(value, str):
            return translation.get(value, value)
        if isinstance(value, dict):
            return {translation.get(key, key): walk(item) for key, item in value.items()}
        if isinstance(value, list):
            return [walk(item) for item in value]
        return value

    result = walk(spec)
    result["name"] = "Arbitrary informational name " + str(seed)
    return result, translation


def numeric_signature(report):
    """Ignore identifier spellings; retain every substantive scalar and partition."""
    signature = []
    for item in report["candidates"]:
        proofs = item["proof"]["targets"]
        signature.append((item["dimension"], item["carrier"]["valid"],
                          tuple(item["law_tiers"].values()), item["table_free"],
                          item["reader"]["cost"],
                          tuple((p["min_size"], p["min_depth"],
                                 tuple(sorted(map(len, p["supports"]))))
                                for p in proofs.values()),
                          item["interaction"]["defect_count"],
                          tuple(item["interaction"]["class_counts"]),
                          item["interaction"]["grid_margin"], item["feasible"]))
    return signature


def assert_no_floats(test, value):
    test.assertNotIsInstance(value, float)
    if isinstance(value, dict):
        for item in value.values():
            assert_no_floats(test, item)
    if isinstance(value, (list, tuple)):
        for item in value:
            assert_no_floats(test, item)


class UnifiedSemanticsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.engine = importlib.import_module("engine")
            cls.checker = importlib.import_module("checker")
        except ModuleNotFoundError:
            cls.engine = cls.checker = None

    def solve(self, spec):
        self.assertIsNotNone(self.engine, "The complete engine.py implementation is required.")
        self.assertIsNotNone(self.checker, "The independent checker.py implementation is required.")
        report = self.engine.synthesize(deepcopy(spec))
        self.checker.check(deepcopy(spec), deepcopy(report))
        assert_no_floats(self, report)
        return report

    def test_all_probes_are_independently_checked(self):
        for name, spec in examples.all_probes().items():
            with self.subTest(probe=name):
                self.assertTrue(self.solve(spec)["candidates"])

    def test_clean_repair_preserves_cost_tiers_and_supports(self):
        report = self.solve(examples.clean())
        rows = report["candidates"]
        self.assertEqual(len(rows), 2)
        self.assertEqual([row["feasible"] for row in rows], [False, True])
        self.assertEqual(rows[0]["law_tiers"], rows[1]["law_tiers"])
        self.assertEqual(rows[0]["proof"]["targets"]["goal"]["supports"],
                         rows[1]["proof"]["targets"]["goal"]["supports"])
        self.assertEqual(scalar(rows[0]["reader"]["cost"]), Fraction(1))
        self.assertEqual(rows[0]["reader"]["cost"], rows[1]["reader"]["cost"])
        self.assertTrue(all(row["table_free"] for row in rows))
        self.assertEqual(rows[1]["interaction"]["defect_count"], 0)
        self.assertTrue(report["ledger"])

    def test_stage_one_dominated_carrier_is_required_for_repair(self):
        report = self.solve(examples.carrier_repair())
        small, large = report["candidates"]
        self.assertEqual((small["dimension"], large["dimension"]), (1, 2))
        self.assertEqual((scalar(small["reader"]["cost"]), scalar(large["reader"]["cost"])),
                         (Fraction(1), Fraction(2)))
        self.assertFalse(small["feasible"])
        self.assertTrue(large["feasible"])
        self.assertGreater(small["interaction"]["defect_count"], 0)
        self.assertEqual(large["interaction"]["defect_count"], 0)

    def test_retraction_fixes_view_but_loses_proof_execution(self):
        report = self.solve(examples.repair_proof())
        rows = report["candidates"]
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(row["feasible"] for row in rows), 1)
        self.assertEqual(len({json.dumps(row["proof"]["targets"]["goal"]["supports"])
                              for row in rows}), 1)
        self.assertEqual(len({json.dumps(row["law_tiers"], sort_keys=True) for row in rows}), 1)
        self.assertTrue(any(row["interaction"]["defect_count"] == 0 for row in rows))

    def test_minimal_support_antichain_keeps_larger_incomparable_support(self):
        report = self.solve(examples.proof_read())
        scalar_row, bits = report["candidates"]
        self.assertEqual(scalar(scalar_row["reader"]["cost"]), 1)
        self.assertEqual(scalar(bits["reader"]["cost"]), 2)
        self.assertEqual({frozenset(s) for s in scalar_row["proof"]["targets"]["goal"]["supports"]},
                         {frozenset(["first_step", "second_step"])})
        self.assertEqual({frozenset(s) for s in bits["proof"]["targets"]["goal"]["supports"]},
                         {frozenset(["first_step", "second_step"]), frozenset(["ambient_goal"])})
        self.assertEqual(scalar_row["proof"]["targets"]["goal"]["min_depth"], 2)
        self.assertEqual(bits["proof"]["targets"]["goal"]["min_depth"], 1)
        self.assertTrue(all(row["feasible"] for row in report["candidates"]))

    def test_threeway_conflict_has_each_pair_satisfiable(self):
        report = self.solve(examples.joint_impossible())
        rows = report["candidates"]
        self.assertEqual(len(rows), 3)
        self.assertFalse(any(row["feasible"] for row in rows))
        core = ["law:legal_law", "proof:goal", "interaction"]
        for removed in core:
            self.assertTrue(any(all(row["requirements"][key] for key in core if key != removed)
                                for row in rows))
        self.assertFalse(any(all(row["requirements"][key] for key in core) for row in rows))

    def test_quotient_preserves_task_and_native_involution(self):
        report = self.solve(examples.quotient_control())
        full, quotient = report["candidates"]
        self.assertTrue(full["carrier"]["valid"])
        self.assertTrue(quotient["carrier"]["valid"])
        self.assertEqual(full["law_tiers"]["involution"], "A")
        self.assertEqual(quotient["law_tiers"]["involution"], "A")
        self.assertEqual(full["reader"]["cost"], quotient["reader"]["cost"])
        self.assertEqual(quotient["images"][0], quotient["images"][3])
        self.assertEqual(quotient["images"][1], quotient["images"][2])
        self.assertNotEqual(quotient["images"][0], quotient["images"][1])
        self.assertEqual(len(report["ledger"]), 3)

    def test_external_reference_table_does_not_count_as_local_native_repair(self):
        report = self.solve(examples.external_enforcement())
        local, external = report["candidates"]
        self.assertEqual(local["law_tiers"]["legal_law"], "L")
        self.assertEqual(external["law_tiers"]["legal_law"], "E")
        self.assertTrue(local["table_free"])
        self.assertFalse(external["table_free"])
        self.assertTrue(local["feasible"] and external["feasible"])

    def test_ambient_repair_really_downgrades_A_to_E_and_loses_the_free_theorem(self):
        report = self.solve(examples.ambient_repair())
        plain, enriched, relocated = report["candidates"]
        self.assertTrue(all(row["carrier"]["valid"] for row in report["candidates"]))
        self.assertEqual(plain["law_tiers"]["legal_law"], "A")
        self.assertEqual(enriched["law_tiers"]["legal_law"], "A")
        self.assertEqual(relocated["law_tiers"]["legal_law"], "E")
        self.assertGreater(plain["interaction"]["defect_count"], 0)
        self.assertEqual(relocated["interaction"]["defect_count"], 0)
        self.assertTrue(plain["proof"]["targets"]["goal"]["supports"])
        self.assertEqual(relocated["proof"]["targets"]["goal"]["supports"], [])
        self.assertEqual(report["joint"]["feasible"], [enriched["id"]])
        self.assertEqual(plain["reader"]["cost"], relocated["reader"]["cost"])
        changed = [entry for entry in report["ledger"] if entry["to"] == relocated["id"]]
        self.assertTrue(all(entry["law_tiers"]["legal_law"]["status"] == "loss" for entry in changed))
        self.assertTrue(all(not entry["checks"]["atoms"]["ok"] for entry in changed))

    def test_identifier_renaming_changes_no_mathematical_verdict(self):
        for name, original in examples.all_probes().items():
            baseline = numeric_signature(self.solve(original))
            for seed in range(3):
                with self.subTest(probe=name, seed=seed):
                    alternative, _ = renamed(original, seed)
                    self.assertEqual(baseline, numeric_signature(self.solve(alternative)))

    def test_combined_kernel_equality_does_not_imply_equal_read_cost(self):
        spec = examples.proof_read()
        spec["media"] = [spec["media"][1]]
        spec["transforms"] = []
        individual = self.solve(spec)["candidates"][0]
        spec["media"][0]["queries"] = [
            {"id": "read_pair", "exprs": [examples.v(0), examples.v(1)],
             "cost": 1, "view": "@global", "source": "raw"}]
        together = self.solve(spec)["candidates"][0]
        self.assertEqual(scalar(individual["reader"]["cost"]), 2)
        self.assertEqual(scalar(together["reader"]["cost"]), 1)
        self.assertEqual(individual["images"], together["images"])

    def test_weighted_view_switching_enters_the_adaptive_optimum(self):
        spec = examples.proof_read()
        medium = spec["media"][1]
        spec["media"], spec["transforms"] = [medium], []
        medium["views"] = []
        for index, reader_query in enumerate(medium["queries"]):
            identifier = "pane_" + str(index)
            reader_query["view"] = identifier
            medium["views"].append({"id": identifier, "base": [examples.v(index)],
                                    "visible": False, "enrichments": [
                                        {"id": "fixed_" + str(index), "extra": [], "queries": []}]})
        spec["reader"]["switch_cost"] = 1
        spec["reader"]["switches"] = [
            {"from": "@start", "to": "pane_0", "cost": 0},
            {"from": "@start", "to": "pane_1", "cost": 0}]
        row = self.solve(spec)["candidates"][0]
        self.assertEqual(scalar(row["reader"]["cost"]), 3)

    def test_unseeded_horn_cycles_prove_nothing(self):
        spec = examples.proof_read()
        spec["media"], spec["transforms"] = [spec["media"][1]], []
        spec["proof"]["axioms"] = [
            {"id": "cycle_a", "body": ["bridge"], "head": "goal"},
            {"id": "cycle_b", "body": ["goal"], "head": "bridge"}]
        row = self.solve(spec)["candidates"][0]
        self.assertEqual(row["proof"]["targets"]["goal"]["supports"], [])
        self.assertIsNone(row["proof"]["targets"]["goal"]["min_size"])
        self.assertFalse(row["requirements"]["proof:goal"])

    def test_empty_premise_locus_does_not_certify_a_realized_visual_proof(self):
        spec = examples.carrier_repair()
        spec["media"], spec["transforms"] = [spec["media"][1]], []
        spec["subject"]["atoms"]["premise"] = [False] * 3
        spec["media"][0]["atoms"]["premise"] = examples.c(False)
        row = self.solve(spec)["candidates"][0]
        self.assertFalse(row["requirements"]["proof:goal"])
        self.assertFalse(row["feasible"])

    def test_visible_bad_prefix_is_not_hidden_by_endpoint_repair(self):
        spec = examples.repair_proof()
        medium = spec["media"][0]
        medium["retractions"] = [medium["retractions"][0]]
        medium["views"][0]["enrichments"] = [medium["views"][0]["enrichments"][1]]
        hidden = self.solve(spec)["candidates"][0]
        self.assertTrue(hidden["feasible"])
        spec["interaction"]["gestures"][0]["visible"] = [0]
        visible = self.solve(spec)["candidates"][0]
        self.assertGreater(visible["interaction"]["defect_count"], 0)
        self.assertFalse(visible["feasible"])
        self.assertEqual(hidden["proof"]["targets"]["goal"]["supports"],
                         visible["proof"]["targets"]["goal"]["supports"])

    def test_cue_strengthening_repairs_warrant_without_changing_the_proof(self):
        spec = examples.repair_proof()
        medium = spec["media"][0]
        medium["retractions"] = [medium["retractions"][0]]
        medium["views"][0]["enrichments"] = [medium["views"][0]["enrichments"][1]]
        medium["cues"][0]["variants"] = [
            {"id": "overclaim", "expr": examples.c(True)},
            {"id": "strengthened", "expr": examples.eq(examples.v(), examples.c(0))}]
        original, repaired = self.solve(spec)["candidates"]
        self.assertFalse(original["feasible"])
        self.assertTrue(repaired["feasible"])
        self.assertEqual(original["law_tiers"], repaired["law_tiers"])
        self.assertEqual(original["reader"]["cost"], repaired["reader"]["cost"])

    def test_singular_display_change_is_audited_without_changing_raw_laws(self):
        spec = examples.carrier_repair()
        medium = spec["media"][1]
        spec["media"], spec["transforms"] = [medium], []
        medium["charts"].append(examples.affine(2, 0, "1/2", "collapsed"))
        first, collapsed = self.solve(spec)["candidates"]
        self.assertTrue(first["feasible"])
        self.assertFalse(collapsed["feasible"])
        self.assertEqual(first["law_tiers"], collapsed["law_tiers"])
        self.assertEqual(first["reader"]["cost"], collapsed["reader"]["cost"])
        self.assertEqual(scalar(collapsed["interaction"]["grid_margin"]), 0)

    def test_task_quotient_can_break_a_secondary_modality(self):
        spec = examples.quotient_control()
        spec["reader"]["modalities"] = [
            {"id": "source_identity", "task": [0, 1, 2, 3], "queries": ["read_scalar"]}]
        full, quotient = self.solve(spec)["candidates"]
        self.assertTrue(full["requirements"]["modality:source_identity"])
        self.assertFalse(quotient["requirements"]["modality:source_identity"])
        self.assertTrue(full["feasible"])
        self.assertFalse(quotient["feasible"])

    def test_quotient_cannot_erase_a_declared_initial_source_instance(self):
        spec = examples.quotient_control()
        spec["interaction"]["initial"] = [3]
        spec["subject"]["atoms"]["premise"] = [False, True, True, False]
        quotient_value = examples.op("div", examples.mul(examples.v(), examples.sub(
            examples.c(3), examples.v())), examples.c(2))
        spec["media"][0]["atoms"]["premise"] = examples.eq(quotient_value, examples.c(1))
        spec["media"][1]["atoms"]["premise"] = examples.eq(examples.v(), examples.c(1))
        rows = self.solve(spec)["candidates"]
        self.assertTrue(all(not row["interaction"]["checks"]["initial_premises"]["ok"] for row in rows))

    def test_undefined_singleton_embedding_has_no_quotient_kernel_certificate(self):
        spec = examples.base("Undefined singleton embedding", 1)
        medium = examples.line("failed_embedding", 1)
        medium["embedding_choices"] = [[examples.op("div", examples.c(1), examples.c(0))]]
        spec["media"] = [medium]
        row = self.solve(spec)["candidates"][0]
        self.assertFalse(row["carrier"]["valid"])
        self.assertFalse(row["carrier"]["checks"]["quotient_image"]["ok"])

    def test_failed_carrier_alternatives_still_have_checkable_ledgers(self):
        specifications = []
        inadmissible = examples.clean()
        inadmissible["grammar"]["native_ops"].remove("le")
        specifications.append(inadmissible)
        false_bridge = examples.clean()
        false_bridge["media"][0]["atoms"]["goal"] = examples.c(False)
        specifications.append(false_bridge)
        invalid_decoder = examples.base("Invalid singleton decoder", 1)
        invalid_decoder["media"] = [examples.line("bad_decoder", 1)]
        invalid_decoder["media"][0]["decode"] = [examples.c(1)]
        specifications.append(invalid_decoder)
        for index, spec in enumerate(specifications):
            with self.subTest(failure=index):
                report = self.solve(spec)
                self.assertTrue(all(not row["carrier"]["valid"] for row in report["candidates"]))
                self.assertEqual(report["joint"]["feasible"], [])
        self.assertEqual(self.solve(inadmissible)["candidates"][0]["law_tiers"]["legal_law"], "E")

    def test_failed_transaction_keeps_visible_prefix_and_rolls_back(self):
        for steps in [[[examples.op("div", examples.c(1), examples.c(0))]],
                      [[examples.c(3)]], [[examples.c(0), examples.c(0)]]]:
            spec = examples.clean()
            spec["interaction"]["gestures"][0]["steps"] = steps
            row = self.solve(spec)["candidates"][0]
            transactions = row["interaction"]["transactions"]
            self.assertTrue(all(tr["status"] == "error" for tr in transactions))
            self.assertTrue(all(tr["path"][-1] == tr["source"] for tr in transactions))
            self.assertTrue(all(tr["visible"][-1] == tr["source"] for tr in transactions))

    def test_map_into_illegal_target_state_fails_the_task_square(self):
        spec = examples.base("Illegal transform target", 1)
        source = examples.line("source_medium", 1)
        target = examples.line("target_medium", 1)
        target["axes"] = [[0, 1]]
        target["legal"] = examples.eq(examples.v(), examples.c(0))
        target["decode"] = [examples.c(0)]
        target["retractions"] = [{"id": "legal_projection", "exprs": [examples.c(0)]}]
        spec["media"] = [source, target]
        spec["transforms"] = [{"id": "bad_target", "from": "source_medium", "to": "target_medium",
                               "exprs": [examples.c(1)]}]
        report = self.solve(spec)
        self.assertTrue(all(row["carrier"]["valid"] for row in report["candidates"]))
        self.assertFalse(report["ledger"][0]["checks"]["task"]["ok"])
        self.assertFalse(report["ledger"][0]["morphism"])

    def test_each_epistemic_inclusion_can_be_strict(self):
        for level, expected in [(1, [2, 3, 3, 3]), (2, [2, 2, 3, 3]),
                                (3, [2, 2, 2, 3])]:
            spec = examples.base("Trace distinctions", 3)
            medium = examples.line("finite_machine", 3)
            medium["charts"] = [examples.affine(1, "1/4", "1/8")]
            medium["views"] = [{"id": "observed_bit", "base": [examples.eq(examples.v(), examples.c(2))],
                                "visible": True, "enrichments": [
                                    {"id": "unchanged", "extra": [], "queries": []}]}]
            spec["media"] = [medium]
            spec["interaction"]["viewport"]["observe"] = False
            spec["interaction"]["viewport"]["require_task_separation"] = False
            left = {"id": "left_command", "steps": [[examples.op(
                "if", examples.eq(examples.v(), examples.c(0)), examples.c(2), examples.v())]],
                    "visible": []}
            right = {"id": "right_command", "steps": [[examples.op(
                "if", examples.eq(examples.v(), examples.c(1)), examples.c(2), examples.v())]],
                     "visible": []}
            if level == 1:
                spec["interaction"]["gestures"] = [left]
            elif level == 2:
                spec["interaction"]["gestures"] = [left, right]
            else:
                spec["interaction"]["coupled_gestures"] = [left]
            row = self.solve(spec)["candidates"][0]
            self.assertEqual(row["interaction"]["class_counts"], expected)

    def test_future_command_can_reveal_an_unauthorized_distinction(self):
        spec = examples.base("Trace noninterference", 3, [0, 0, 1])
        medium = examples.line("finite_machine", 3)
        medium["charts"] = [examples.affine(1, "1/4", "1/8")]
        medium["views"] = [{"id": "observed_bit", "base": [examples.eq(examples.v(), examples.c(2))],
                            "visible": True, "enrichments": [
                                {"id": "unchanged", "extra": [], "queries": []}]}]
        spec["media"] = [medium]
        spec["interaction"]["viewport"]["observe"] = False
        spec["interaction"]["viewport"]["require_task_separation"] = False
        spec["interaction"]["authorized"] = "task"
        spec["interaction"]["gestures"] = [{"id": "reveal", "steps": [[examples.op(
            "if", examples.eq(examples.v(), examples.c(0)), examples.c(2), examples.v())]],
            "visible": []}]
        row = self.solve(spec)["candidates"][0]
        self.assertEqual(row["interaction"]["class_counts"], [2, 3, 3, 3])
        self.assertFalse(row["interaction"]["checks"]["no_leakage"]["ok"])
        self.assertFalse(row["feasible"])

    def test_invalid_retraction_does_not_change_raw_ambient_absorption(self):
        spec = examples.clean()
        spec["media"][0]["retractions"] = [{"id": "not_a_retraction", "exprs": [examples.c(0)]}]
        rows = self.solve(spec)["candidates"]
        self.assertTrue(all(row["law_tiers"]["legal_law"] == "A" for row in rows))
        self.assertTrue(all(not row["feasible"] for row in rows))

    def test_normalization_can_break_an_equation_without_changing_raw_tier(self):
        spec = examples.base("Raw join and normalized join", 1, [0])
        spec["subject"]["operations"] = [{"id": "join", "arity": 2, "table": [0]}]
        x, y, z = ["x", 0], ["x", 1], ["x", 2]
        spec["laws"] = [{"id": "associativity", "kind": "equation", "variables": 3,
                          "left": ["op", "join", ["op", "join", x, y], z],
                          "right": ["op", "join", x, ["op", "join", y, z]]}]
        spec["requirements"]["law_tiers"] = {"associativity": "A"}
        spec["interaction"]["viewport"]["observe"] = False
        medium = examples.triangle("normalized_join", include_corner=True)
        medium["decode"] = [examples.c(0)]
        medium["embedding_choices"] = [[examples.c(0)], [examples.c(0)]]
        medium["operations"] = {"join": [
            ["max", ["arg", 0, 0], ["arg", 1, 0]],
            ["max", ["arg", 0, 1], ["arg", 1, 1]]]}
        spec["media"] = [medium]
        row = self.solve(spec)["candidates"][0]
        self.assertTrue(row["carrier"]["valid"])
        self.assertEqual(row["law_tiers"]["associativity"], "A")
        self.assertFalse(row["feasible"])
        self.assertGreater(row["interaction"]["defect_count"], 0)

    def test_small_reader_instances_match_exhaustive_decision_trees(self):
        rng = random.Random(112)
        points = [(0, 0), (1, 0), (0, 1), (1, 1)]

        def brute(indices, labels, costs, remaining):
            if len({labels[i] for i in indices}) <= 1:
                return 0
            candidates = []
            for query_index in remaining:
                fibres = [[i for i in indices if points[i][query_index] == bit]
                          for bit in [0, 1]]
                if not all(fibres):
                    continue
                tails = [brute(group, labels, costs, remaining - {query_index}) for group in fibres]
                if all(tail is not None for tail in tails):
                    candidates.append(costs[query_index] + max(tails))
            return min(candidates) if candidates else None

        for _ in range(16):
            spec = examples.proof_read()
            spec["media"], spec["transforms"] = [spec["media"][1]], []
            labels = [rng.randrange(3) for _ in range(4)]
            costs = [rng.randrange(1, 5) for _ in range(2)]
            spec["subject"]["task"] = labels
            for query_record, cost in zip(spec["media"][0]["queries"], costs):
                query_record["cost"] = cost
            row = self.solve(spec)["candidates"][0]
            self.assertEqual(scalar(row["reader"]["cost"]),
                             brute(list(range(4)), labels, costs, {0, 1}))

    def test_float_input_and_negative_price_are_rejected(self):
        self.assertIsNotNone(self.engine)
        spec = examples.clean()
        spec["reader"]["switch_cost"] = float("0.5")
        with self.assertRaises(ValueError):
            self.engine.synthesize(spec)
        spec = examples.clean()
        spec["media"][0]["queries"][0]["cost"] = -1
        with self.assertRaises(ValueError):
            self.engine.synthesize(spec)

    def test_zero_query_prices_and_constant_task_coupling_fee(self):
        spec = examples.clean()
        spec["media"][0]["queries"][0]["cost"] = 0
        self.assertEqual(scalar(self.solve(spec)["candidates"][0]["reader"]["cost"]), 0)
        spec["subject"]["task"] = ["same", "same"]
        spec["reader"]["coupling_cost"] = "3/7"
        self.assertEqual(scalar(self.solve(spec)["candidates"][0]["reader"]["cost"]),
                         Fraction(3, 7))

    def test_checker_rejects_false_optimal_cost_and_missing_support(self):
        spec = examples.proof_read()
        report = self.solve(spec)
        false_cost = deepcopy(report)
        false_cost["candidates"][0]["reader"]["cost"] = "0"
        with self.assertRaises(ValueError):
            self.checker.check(spec, false_cost)
        incomplete_supports = deepcopy(report)
        incomplete_supports["candidates"][1]["proof"]["targets"]["goal"]["supports"].pop()
        with self.assertRaises(ValueError):
            self.checker.check(spec, incomplete_supports)

    def test_checker_rejects_omitted_synthesis_alternative(self):
        spec = examples.carrier_repair()
        report = self.solve(spec)
        report["candidates"].pop()
        with self.assertRaises(ValueError):
            self.checker.check(spec, report)

    def test_checker_requires_declared_constraints_and_well_typed_queries(self):
        spec = examples.carrier_repair()
        certificate = self.engine.synthesize(spec)
        bad_budget = deepcopy(spec)
        bad_budget["requirements"]["maximum_read_cost"] = 0
        bad_branch = deepcopy(spec)
        query = bad_branch["media"][0]["queries"][0]["exprs"]
        query[0] = ["if", ["const", True], query[0], ["neg", ["const", False]]]
        for invalid in (bad_budget, bad_branch):
            with self.assertRaises(ValueError):
                self.checker.check(invalid, certificate)
            with self.assertRaises(ValueError):
                self.engine.synthesize(invalid)

    def test_repeating_an_invariant_does_not_change_its_obligation(self):
        spec = examples.clean()
        spec["interaction"]["invariants"] *= 2
        self.solve(spec)

    def test_exact_arithmetic_and_checker_independence(self):
        for filename in ["engine.py", "checker.py"]:
            path = ROOT / filename
            self.assertTrue(path.exists(), filename + " must be complete")
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant):
                    self.assertNotIsInstance(node.value, float, filename)
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    imports = ([alias.name for alias in node.names] if isinstance(node, ast.Import)
                               else [node.module or ""])
                    if filename == "checker.py":
                        self.assertFalse(any(name.split(".")[0] in ["engine", "make_probes"]
                                             for name in imports))
                    self.assertTrue(all(name.split(".")[0] in sys.stdlib_module_names
                                        or name == "__future__" for name in imports))


if __name__ == "__main__":
    unittest.main(verbosity=2)
