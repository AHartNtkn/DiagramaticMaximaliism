#!/usr/bin/env python3
"""Portable semantic and tampering tests for the independent family verifier."""
from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import unittest

from family_synthesis import compile_source, plan_edits, read_family, transport_selection
from reference_model import filter_rows, native_model, pin_contexts
from verify_family import expected_reader_work, read_display, verify_edit_argument, verify_family


ROOT = Path(__file__).resolve().parent


class FamilyVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = {path.stem: json.loads(path.read_text(encoding="utf-8"))
                       for path in sorted((ROOT / "controls").glob("*.json"))}
        cls.certificates = {name: compile_source(source) for name, source in cls.sources.items()}

    def reject(self, case, mutate):
        value = deepcopy(self.certificates[case])
        mutate(value)
        with self.assertRaises((ValueError, TypeError, KeyError, IndexError)):
            verify_family(self.sources[case], value)

    def test_every_control_and_every_minimum_portfolio(self):
        for name, source in self.sources.items():
            with self.subTest(case=name):
                result = verify_family(source, self.certificates[name])
                self.assertTrue(result["verified"])

    def test_contracts_and_false_stop_are_rejected(self):
        mutations = [
            ("schema", "unrestricted/all-graphics"),
            ("method_freeze_sha256", "0" * 64),
            ("compiler_sha256", "0" * 64),
            ("source_sha256", "0" * 64),
            ("coverage", "Every worthwhile diagram is optimal."),
            ("display_tie_rule", "Pick any unverified drawing."),
        ]
        for field, value in mutations:
            with self.subTest(field=field):
                self.reject("independent", lambda c, f=field, v=value: c.__setitem__(f, v))
        for field, value in (("composition", "Each occurrence uses its own independent native value."),
                             ("membership", "Marked if a hidden solver prefers this tuple."),
                             ("keys", "Tuple decoding is free and implicit.")):
            with self.subTest(contract=field):
                self.reject("independent", lambda c, f=field, v=value: c["physical_contract"].__setitem__(f, v))
        self.reject("parity-blocked", lambda c: c["stopping"].update(status="STOP_NATIVE", complete=True))
        self.reject("parity-lifted", lambda c: c["stopping"].__setitem__("pin_context_count", 1))
        self.reject("route-a", lambda c: c["stopping"].__setitem__("no_actual_history_claim", False))

    def test_source_alternatives_and_product_factors_are_checked(self):
        self.reject("coupled-pairs", lambda c: c["legal_rows"].pop())
        self.reject("parity-lifted", lambda c: c["alternative_rows"].append(c["ghost_rows"][0]))
        self.reject("parity-lifted", lambda c: c["factorization"].__setitem__("finest_partition", [[name] for name in c["variable_order"]]))
        self.reject("independent", lambda c: c["factorization"]["valid_partitions"].pop())
        self.reject("independent", lambda c: c["factorization"].__setitem__("criterion", "Pairwise independence suffices."))

    def test_actual_marks_keys_prices_and_all_chart_scopes_are_checked(self):
        self.reject("coupled-pairs", lambda c: c["charts"].pop())
        self.reject("coupled-pairs", lambda c: c["charts"][0]["marks"].__setitem__(0, 1 - c["charts"][0]["marks"][0]))
        self.reject("coupled-pairs", lambda c: c["charts"][0]["tuples"][0].__setitem__(0, "not a native value"))
        self.reject("coupled-pairs", lambda c: c["charts"][0].__setitem__("primary_cost", 0))
        self.reject("coupled-pairs", lambda c: c["charts"][0].__setitem__("mark_meaning", "All legal assignments, irrespective of variation."))
        self.reject("independent", lambda c: c["charts"][0]["marks"].__setitem__(0, True))

    def test_complete_minimum_families_links_and_ablations_are_checked(self):
        self.assertGreater(len(self.certificates["coupled-pairs"]["families"]), 1)
        self.reject("coupled-pairs", lambda c: c["families"].pop())
        self.reject("coupled-pairs", lambda c: c["families"].append(deepcopy(c["families"][0])))
        self.reject("coupled-pairs", lambda c: c["families"][0]["chart_ids"].pop())
        self.reject("coupled-pairs", lambda c: c["families"][0]["ablation_witnesses"].pop())
        self.reject("coupled-pairs", lambda c: c["families"][0]["cost_vector"].__setitem__("sites", 0))
        self.reject("coupled-pairs", lambda c: c.__setitem__("minimum_native_primary_cost", 0))

        def drop_link(c):
            family = next(f for f in c["families"] if f["equality_links"])
            family["equality_links"].pop()
        self.reject("coupled-pairs", drop_link)

        def false_ablation(c):
            for family in c["families"]:
                for witness in family["ablation_witnesses"]:
                    if "native_pair" in witness:
                        witness["native_pair"][1] = deepcopy(witness["native_pair"][0])
                        return
            raise AssertionError("No visibility ablation in control")
        self.reject("independent", false_ablation)

    def test_obstruction_and_common_witness_binding_are_checked(self):
        self.reject("parity-blocked", lambda c: c["obstruction"]["all_surviving_ghosts"].pop())
        self.reject("parity-blocked", lambda c: c["obstruction"].__setitem__("surviving_ghost", c["focus_row"]))
        self.reject("parity-blocked", lambda c: c["obstruction"]["least_width_exclusions"].pop())
        self.reject("parity-lifted", lambda c: c["witness_lift"].__setitem__("binding", "Use an independently chosen witness at every coordinate."))
        self.reject("parity-lifted", lambda c: c["witness_lift"]["witness_ids"].pop())
        self.reject("parity-lifted", lambda c: c["witness_lift"]["incidences"][0]["marks"].__setitem__(0, 1 - c["witness_lift"]["incidences"][0]["marks"][0]))
        self.reject("parity-lifted", lambda c: c["witness_lift"]["decoded_key_audit"][0]["native_tuple"].__setitem__(0, "wrong"))
        self.reject("parity-lifted", lambda c: c.__setitem__("witness_lift", None))

    def test_route_permissions_and_evidence_are_checked(self):
        self.reject("route-a", lambda c: c["variation_paths"].pop())
        self.reject("route-a", lambda c: c["native_step_edges"].pop())
        self.reject("route-a", lambda c: c["route_evidence"].__setitem__("retained_step_records", 0))

        def corrupt_edge(c):
            route = next(path for path in c["variation_paths"] if path["step_indices"])
            route["step_indices"][0] = len(c["native_step_edges"])
        self.reject("route-a", corrupt_edge)
        for name in ("route-a", "route-b"):
            source, certificate = self.sources[name], self.certificates[name]
            model = native_model(source)
            for a in model["alternatives"]:
                for b in model["alternatives"]:
                    left, right = dict(zip(model["names"], a)), dict(zip(model["names"], b))
                    plan = plan_edits(certificate, left, right)
                    self.assertTrue(verify_edit_argument(source, certificate, left, right, plan)["verified"])

    def test_reader_uses_marks_and_pin_deletion_restores_rows(self):
        for name in ("coupled-pairs", "parity-lifted", "nullary", "singleton"):
            source, certificate = self.sources[name], self.certificates[name]
            model = native_model(source)
            family_ids = [f["id"] for f in certificate["families"]] or ["common-witness"]
            for pins in pin_contexts(model):
                for family_id in family_ids:
                    result = read_family(certificate, pins, family_id)
                    self.assertEqual({tuple(row) for row in result["rows"]}, filter_rows(model, model["alternatives"], pins))
                    self.assertEqual(result["work"], expected_reader_work(certificate, pins, family_id))
            # Cached source answers are audit data; neither actual-marks reader
            # may use them as a shortcut to answer a displayed query.
            stripped = deepcopy(certificate)
            stripped["alternative_rows"] = []
            stripped["legal_rows"] = []
            stripped["source"]["constraints"] = []
            for family_id in family_ids:
                self.assertEqual(read_display(stripped, family_id=family_id), model["alternatives"])
                self.assertEqual({tuple(row) for row in read_family(stripped, family_id=family_id)["rows"]}, model["alternatives"])
            if model["names"]:
                field = model["names"][0]
                pin = {field: model["domains"][0][0]}
                pinned = read_family(certificate, pin)
                unpinned = read_family(certificate, {})
                self.assertLessEqual(len(pinned["rows"]), len(unpinned["rows"]))
                self.assertEqual({tuple(row) for row in unpinned["rows"]}, model["alternatives"])

    def test_selections_keep_joint_native_bindings(self):
        source, certificate = self.sources["coupled-pairs"], self.certificates["coupled-pairs"]
        model = native_model(source)
        for family in certificate["families"]:
            for row in model["alternatives"]:
                chosen = dict(zip(model["names"], row))
                result = transport_selection(certificate, selected_assignments=[chosen], family_id=family["id"])
                self.assertEqual(result["rows"], [list(row)])
                by_id = {c["id"]: c for c in certificate["charts"]}
                for chart_id, tuples in result["destination_chart_tuples"].items():
                    scope = by_id[chart_id]["scope_indices"]
                    self.assertEqual(tuples, [[row[i] for i in scope]])

    def test_discovery_work_and_accounting_scope_are_checked(self):
        self.reject("coupled-pairs", lambda c: c["work"].__setitem__("cover_subproblems", -1))
        self.reject("coupled-pairs", lambda c: c["work"].__setitem__("cover_branches", -1))
        self.reject("coupled-pairs", lambda c: c["work"].__setitem__("projection_coordinate_reads", 0))
        self.reject("independent", lambda c: c["work"].__setitem__("accounting", "Exact universal human time."))

    def test_atomic_arguments_and_tampering(self):
        source, certificate = self.sources["parity-lifted"], self.certificates["parity-lifted"]
        model = native_model(source)
        for a in model["alternatives"]:
            for b in model["alternatives"]:
                left, right = dict(zip(model["names"], a)), dict(zip(model["names"], b))
                plan = plan_edits(certificate, left, right)
                self.assertTrue(verify_edit_argument(source, certificate, left, right, plan)["verified"])
        a, b = list(model["alternatives"])[:2]
        left, right = dict(zip(model["names"], a)), dict(zip(model["names"], b))
        plan = plan_edits(certificate, left, right)
        plan["patches"][0]["changed_coordinates"] = []
        with self.assertRaises(ValueError):
            verify_edit_argument(source, certificate, left, right, plan)

    def test_native_strings_nullary_and_duplicate_relation_rows(self):
        source = deepcopy(self.sources["independent"])
        old = [v["name"] for v in source["variables"]]
        new = ["", "unfamiliar native coordinate"]
        rename = dict(zip(old, new))
        source["name"] = "No subject-name dispatch is permitted"
        for variable in source["variables"]:
            variable["name"] = rename[variable["name"]]
        for constraint in source["constraints"]:
            constraint["name"] = ""
            constraint["scope"] = [rename[x] for x in constraint["scope"]]
            constraint["allowed"] += deepcopy(constraint["allowed"][:1])
        source["focus"] = {rename[key]: value for key, value in source["focus"].items()}
        source["variation"]["editable"] = [rename[key] for key in source["variation"]["editable"]]
        self.assertTrue(verify_family(source, compile_source(source))["verified"])
        self.assertEqual(verify_family(self.sources["nullary"], self.certificates["nullary"])["native_pin_contexts_checked"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
