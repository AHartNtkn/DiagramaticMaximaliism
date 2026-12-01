"""Behavioral tests for the independently implemented combinator checker."""

import copy
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def load_independent_checker():
    namespace = {"__name__": "q59_independent_test", "__file__": str(ROOT / "checker.py")}
    baseline = (ROOT / "baseline" / "checker.py") if (ROOT / "baseline" / "checker.py").exists() else (ROOT.parent.parent / "substrate_synthesizer" / "checker.py")
    exec(compile(baseline.read_text(), str(baseline), "exec"), namespace)
    extension = ROOT / "checker_extension.py"
    if extension.exists():
        exec(compile(extension.read_text(), str(extension), "exec"), namespace)
    return namespace


def endpoint_term(digits, marked=False, erase=False, count=2):
    child = {"op": "pullback", "child": {"op": "quiver", "vertices": 1,
                                              "source": [0] * count, "target": [0] * count}}
    if marked:
        child = {"op": "mark_units", "child": child, "arrows": [0]}
    if erase:
        child = {"op": "erase_units", "child": child}
    return {"op": "choose", "child": child, "digits": digits}


def endpoint_ledger(marked=False):
    schema = "endpoint_choices" if marked else "endpoint_choices_unmarked"
    entries = [
        {"law": "associative", "status": "E", "holds": True,
         "rule": "finite_countercode", "countercode": endpoint_term([0, 0, 1, 0], marked)},
        {"law": "composable_domain", "status": "A", "holds": True, "rule": schema},
        {"law": "endpoint_output", "status": "A", "holds": True, "rule": schema},
    ]
    if marked:
        entries.append({"law": "identities", "status": "E", "holds": False,
                        "rule": "finite_countercode", "countercode": endpoint_term([0, 0, 0, 0], True)})
    return {"schema": schema, "parameter_scope": "all finite sizes admitted by this parametric type",
            "entries": entries, "L": [], "qualifies": True}


class IndependentCheckerCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ns = load_independent_checker()

    def api(self, name):
        self.assertTrue(name in self.ns, "the standalone extension must supply " + name)
        return self.ns[name]


class IndependentDecoderTests(IndependentCheckerCase):
    def test_independent_choices_preserve_isolated_vertices(self):
        term = self.api("_x_encode_choices")([0], [0], [[0]], vertices=2)
        self.assertEqual(self.api("x_decode")(term)["vertices"], 2)

    def test_independent_regular_action_rejects_empty_incoming_fibre(self):
        with self.assertRaises(ValueError):
            self.api("_x_encode_regular")([0], [0], [[0]], vertices=2)

    def test_overlay_unions_only_the_proofs_of_equal_decoded_operations(self):
        family = {"op": "family", "children": [{"op": "matching", "digits": [0, 0]},
                                                    {"op": "matching", "digits": [1, 0]}]}
        overlay = {"op": "overlay", "children": [family, {"op": "transpose", "child": copy.deepcopy(family)}]}
        self.assertEqual(self.api("x_decode")(overlay)["table"], [[0, 1], [1, 0]])
        self.assertEqual(self.api("x_profile")(overlay)["A"], ["column_bijective", "row_bijective"])
        overlay["children"][1]["child"]["children"][1]["digits"] = [0, 0]
        with self.assertRaises(ValueError):
            self.api("x_decode")(overlay)

    def test_matching_and_fixed_insertion_decode_actual_bijections(self):
        decode = self.api("x_decode")
        self.assertEqual(decode({"op": "matching", "digits": [2, 0, 0]}),
                         {"type": "map", "domain": 3, "codomain": 3, "values": [2, 0, 1]})
        self.assertEqual(decode({"op": "fix", "point": 1,
                                 "child": {"op": "matching", "digits": [1, 0]}})["values"],
                         [2, 1, 0])

    def test_matching_rejects_boolean_negative_and_out_of_radix_digits(self):
        decode = self.api("x_decode")
        for digits in ([True], [-1], [1], [0, 1], [0.0]):
            with self.subTest(digits=digits), self.assertRaises(ValueError):
                decode({"op": "matching", "digits": digits})

    def test_rectangular_family_and_transpose_keep_declared_codomain(self):
        decode = self.api("x_decode")
        term = {"op": "family", "children": [{"op": "matching", "digits": [0, 0, 0]},
                                                  {"op": "matching", "digits": [1, 1, 0]}]}
        value = decode(term)
        self.assertEqual(value, {"type": "operation", "inputs": [2, 3], "output": 3,
                                 "table": [[0, 1, 2], [1, 2, 0]]})
        opposite = decode({"op": "transpose", "child": term})
        self.assertEqual(opposite, {"type": "operation", "inputs": [3, 2], "output": 3,
                                    "table": [[0, 1], [1, 2], [2, 0]]})

    def test_fixed_family_must_match_each_row_to_its_own_diagonal(self):
        decode = self.api("x_decode")
        term = {"op": "family", "children": [
            {"op": "fix", "point": 0, "child": {"op": "matching", "digits": [0]}},
            {"op": "fix", "point": 1, "child": {"op": "matching", "digits": [0]}},
        ]}
        self.assertEqual(decode(term)["table"], [[0, 1], [0, 1]])
        term["children"][1]["point"] = 0
        with self.assertRaises(ValueError):
            decode(term)

    def test_pullback_restricts_composition_to_matching_endpoints(self):
        decode = self.api("x_decode")
        quiver = {"op": "quiver", "vertices": 2, "source": [0, 1, 0], "target": [0, 1, 1]}
        domain = {"op": "pullback", "child": quiver}
        self.assertEqual(decode(domain)["pairs"], [[0, 0], [0, 2], [1, 1], [2, 1]])
        selected = {"op": "choose", "child": domain, "digits": [0, 0, 0, 0]}
        self.assertEqual(decode(selected)["table"], [[0, None, 2], [None, 1, None], [None, 2, None]])
        selected["digits"].append(0)
        with self.assertRaises(ValueError):
            decode(selected)

    def test_unit_erasure_forces_identity_outputs_without_stored_choices(self):
        decode = self.api("x_decode")
        term = endpoint_term([1, 0, 0, 0], marked=True, erase=True, count=3)
        self.assertEqual(decode(term)["table"], [[0, 1, 2], [1, 1, 0], [2, 0, 0]])
        self.assertEqual(self.api("x_profile")(term),
                         {"schema": "unit_endpoint_choices", "A": ["composable_domain", "endpoint_output", "identities"],
                          "L": [], "E": ["associative"]})

    def test_units_must_be_loops_at_their_designated_vertex(self):
        decode = self.api("x_decode")
        term = {"op": "mark_units", "arrows": [0, 1], "child": {"op": "pullback", "child":
                {"op": "quiver", "vertices": 2, "source": [0, 0], "target": [0, 1]}}}
        with self.assertRaises(ValueError):
            decode(term)

    def test_function_closure_derives_split_retraction_table(self):
        decode = self.api("x_decode")
        term = {"op": "closure", "child": {"op": "functions", "sizes": [1, 2], "generators": [
            {"source": 0, "target": 1, "values": [1]},
            {"source": 1, "target": 0, "values": [0, 0]},
        ]}}
        value = decode(term)
        self.assertEqual(value["source"], [0, 0, 1, 1, 1])
        self.assertEqual(value["target"], [0, 1, 0, 1, 1])
        self.assertEqual(value["units"], [0, 3])
        self.assertEqual(value["table"], [[0, 1, None, None, None],
                                          [None, None, 0, 1, 1],
                                          [2, 4, None, None, None],
                                          [None, None, 2, 3, 4],
                                          [None, None, 2, 4, 4]])
        changed = decode({"op": "reindex", "child": term, "order": [3, 0, 1, 2, 4]})
        self.assertEqual(changed["units"], [1, 0])
        self.assertEqual(changed["table"][2][3], 1)
        self.assertEqual(changed["table"][3][2], 4)

    def test_conjugation_closure_uses_actual_function_composition(self):
        decode = self.api("x_decode")
        saturation = {"op": "saturate", "children": [{"op": "matching", "digits": [1, 0, 0]},
                                                        {"op": "matching", "digits": [0, 1, 0]}]}
        self.assertEqual(decode(saturation)["permutations"], [[0, 2, 1], [1, 0, 2], [2, 1, 0]])
        term = {"op": "conjugate", "child": saturation, "order": [0, 1, 2]}
        self.assertEqual(decode(term)["table"], [[0, 2, 1], [2, 1, 0], [1, 0, 2]])
        self.assertEqual(self.api("x_profile")(term)["A"], ["idempotent", "left_self_distributive", "row_bijective"])

    def test_invalid_fields_types_and_unbounded_nesting_are_rejected(self):
        decode = self.api("x_decode")
        bad = [None, [], {"op": "unknown"}, {"op": "matching", "digits": [], "law": "associative"},
               {"op": "fix", "point": False, "child": {"op": "matching", "digits": []}},
               {"op": "family", "children": []},
               {"op": "functions", "sizes": [True], "generators": []},
               {"op": "quiver", "vertices": 1, "source": [True], "target": [0]},
               {"op": "saturate", "children": [{"op": "matching", "digits": [0]},
                                                   {"op": "matching", "digits": [0]}]}]
        for term in bad:
            with self.subTest(term=term), self.assertRaises(ValueError):
                decode(term)
        term = {"op": "family", "children": [{"op": "matching", "digits": [0]}]}
        for _ in range(34):
            term = {"op": "transpose", "child": term}
        with self.assertRaises(ValueError):
            decode(term)


class IndependentLedgerTests(IndependentCheckerCase):
    def test_every_external_law_is_recomputed_and_witnessed(self):
        check = self.api("x_check_ledger")
        for marked in (False, True):
            term = endpoint_term([0, 0, 0, 0], marked)
            check(term, endpoint_ledger(marked))

    def test_a_different_valid_countercode_of_the_same_schema_is_accepted(self):
        ledger = endpoint_ledger()
        ledger["entries"][0]["countercode"] = endpoint_term([0, 1, 0, 0])
        self.api("x_check_ledger")(endpoint_term([0, 0, 0, 0]), ledger)

    def test_missing_external_entries_witnesses_and_false_refutations_are_rejected(self):
        check = self.api("x_check_ledger")
        term = endpoint_term([0, 0, 0, 0])
        mutations = []
        absent = endpoint_ledger()
        absent["entries"].pop(0)
        mutations.append(absent)
        missing = endpoint_ledger()
        del missing["entries"][0]["countercode"]
        mutations.append(missing)
        true_witness = endpoint_ledger()
        true_witness["entries"][0]["countercode"] = copy.deepcopy(term)
        mutations.append(true_witness)
        wrong_type = endpoint_ledger()
        wrong_type["entries"][0]["countercode"] = endpoint_term([0, 0, 1, 0], True)
        mutations.append(wrong_type)
        for ledger in mutations:
            with self.subTest(ledger=ledger), self.assertRaises(ValueError):
                check(term, ledger)

    def test_forged_absorption_rules_truths_and_boolean_coercions_are_rejected(self):
        check = self.api("x_check_ledger")
        term = endpoint_term([0, 0, 0, 0])
        variants = []
        for field, replacement in (("status", "A"), ("holds", False), ("holds", 1), ("rule", "trusted_input")):
            variant = endpoint_ledger()
            variant["entries"][0][field] = replacement
            variants.append(variant)
        variant = endpoint_ledger()
        variant["qualifies"] = 1
        variants.append(variant)
        variant = endpoint_ledger()
        variant["L"] = ["associative"]
        variants.append(variant)
        variant = endpoint_ledger()
        variant["entries"].append(copy.deepcopy(variant["entries"][0]))
        variants.append(variant)
        for ledger in variants:
            with self.subTest(ledger=ledger), self.assertRaises(ValueError):
                check(term, ledger)

    def test_rectangular_opposite_ledger_exposes_column_bijectivity(self):
        family = {"op": "family", "children": [{"op": "matching", "digits": [0, 0, 0]},
                                                    {"op": "matching", "digits": [1, 1, 0]}]}
        term = {"op": "transpose", "child": family}
        ledger = {"schema": "opposite:matching_family",
                  "parameter_scope": "all finite sizes admitted by this parametric type",
                  "entries": [{"law": "column_bijective", "status": "A", "holds": True,
                               "rule": "opposite:matching_family"},
                              {"law": "row_bijective", "status": "E", "holds": False,
                               "rule": "finite_countercode", "countercode": {
                                   "op": "transpose", "child": {"op": "family", "children": [
                                       {"op": "matching", "digits": [0, 0]},
                                       {"op": "matching", "digits": [0, 0]}]}}}],
                  "L": [], "qualifies": True}
        self.api("x_check_ledger")(term, ledger, homogeneous=False)


def tiny_bound_category():
    normalized = {"sizes": [1, 2], "relations": [], "operations": [
        {"inputs": [1], "output": 0, "table": [{"args": [0], "value": 0}, {"args": [1], "value": 0}]},
        {"inputs": [1], "output": 0, "table": [{"args": [0], "value": 0}, {"args": [1], "value": 0}]},
        {"inputs": [1, 1], "output": 1, "table": [{"args": [a, b], "value": 0} for a in range(2) for b in range(2)]},
    ]}
    quiver_nodes = [{"key": ["vertex", 0], "x": 100, "y": 60},
                   {"key": ["arrow", 0], "x": 80, "y": 190},
                   {"key": ["arrow", 1], "x": 165, "y": 190}]
    application_nodes = [{"key": ["application", a, b], "x": 70 + 85 * b, "y": 360 + 65 * a}
                         for a in range(2) for b in range(2)]
    edges = []
    for a in range(2):
        edges.extend([{"a": ["vertex", 0], "b": ["arrow", a], "directed": True},
                      {"a": ["arrow", a], "b": ["vertex", 0], "directed": True}])
    edges.extend({"a": ["application", a, b], "b": ["arrow", 0], "directed": True}
                 for a in range(2) for b in range(2))
    scene = {"id": 1, "term": endpoint_term([0, 0, 0, 0]),
             "binding": {"mode": "category", "objects": 0, "arrows": 1,
                         "source": 0, "target": 1, "composition": 2, "identity": None},
             "focus": {"sorts": [0, 1], "operations": [0, 1, 2], "relations": []},
             "geometry": {"nodes": quiver_nodes + application_nodes, "cells": [], "edges": edges, "regions": [],
                          "panes": [{"key": ["quiver"], "nodes": [p["key"] for p in quiver_nodes], "cells": []},
                                    {"key": ["applications"], "nodes": [p["key"] for p in application_nodes], "cells": []}]},
             "ledger": endpoint_ledger()}
    return normalized, scene


class IndependentBindingTests(IndependentCheckerCase):
    def test_bound_category_reader_uses_the_checked_display_and_declared_costs(self):
        normalized, scene = tiny_bound_category()
        reader, statistics = self.api("x_check_bound")(normalized, scene)
        self.assertEqual(reader["operations"][2]([1, 1]), (0, 15))
        self.assertEqual(reader["operations"][0]([1]), (0, 2))
        self.assertEqual(statistics["marks"], 15)
        self.assertEqual(statistics["forced_crossings"], 0)
        self.assertEqual(reader["relations"], {})

    def test_wrong_role_signature_alias_or_omitted_focus_is_rejected(self):
        check = self.api("x_check_bound")
        normalized, scene = tiny_bound_category()
        bad = copy.deepcopy(scene)
        bad["binding"]["target"] = 0
        with self.assertRaises(ValueError):
            check(normalized, bad)
        bad = copy.deepcopy(scene)
        bad["binding"]["objects"] = 1
        with self.assertRaises(ValueError):
            check(normalized, bad)
        bad = copy.deepcopy(scene)
        bad["focus"]["operations"].pop()
        with self.assertRaises(ValueError):
            check(normalized, bad)

    def test_forged_geometry_and_unfaithful_input_binding_are_rejected(self):
        check = self.api("x_check_bound")
        normalized, scene = tiny_bound_category()
        bad = copy.deepcopy(scene)
        bad["geometry"]["edges"][-1]["b"] = ["arrow", 1]
        with self.assertRaises(ValueError):
            check(normalized, bad)
        bad = copy.deepcopy(scene)
        bad["geometry"]["nodes"][0]["x"] = True
        with self.assertRaises(ValueError):
            check(normalized, bad)
        changed = copy.deepcopy(normalized)
        changed["operations"][2]["table"][-1]["value"] = 1
        with self.assertRaises(ValueError):
            check(changed, scene)

    def test_candidate_roster_is_complete_and_ablation_removes_compositions(self):
        normalized = {"sizes": [2], "relations": [], "operations": [
            {"inputs": [0, 0], "output": 0,
             "table": [{"args": [0, 0], "value": 0}, {"args": [0, 1], "value": 1},
                       {"args": [1, 0], "value": 1}, {"args": [1, 1], "value": 0}]}]}
        roster, productions = self.api("x_expected_candidates")(normalized)
        self.assertEqual(len(roster), 3)
        self.assertEqual({row["term"]["op"] for row in roster}, {"family", "transpose", "overlay"})
        self.assertEqual(productions, [{"production": "operation_compositions", "symbol": 0, "constructed": 3}])
        reduced, _ = self.api("x_expected_candidates")(normalized, ["overlay"])
        self.assertEqual(len(reduced), 2)
        empty, _ = self.api("x_expected_candidates")(normalized, ["matching"])
        self.assertEqual(empty, [])


if __name__ == "__main__":
    unittest.main()
