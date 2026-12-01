"""Behavioral tests for the exact finite Q61 backend."""

import copy
import importlib
import unittest


ALGEBRA = {
    "id": "small-algebra",
    "title": "Three element operations",
    "kind": "algebra",
    "tables": [
        {"name": "addition", "cells": [[0, 1, 2], [1, 2, 0], [2, 0, 1]]},
        {"name": "left projection", "cells": [[0, 0, 0], [1, 1, 1], [2, 2, 2]]},
    ],
    "layout_enabled": True,
}

CIRCLE = {
    "id": "four-point-order",
    "title": "Four point circle",
    "kind": "order",
    "n": 4,
    "relations": [[0, 2], [0, 3], [1, 2], [1, 3]],
    "editable_pairs": [[0, 2], [0, 3], [1, 2], [1, 3]],
    "layout_enabled": True,
}


class FiniteTests(unittest.TestCase):
    def setUp(self):
        try:
            self.fb = importlib.import_module("finite_backend")
        except ModuleNotFoundError:
            self.fail("The finite backend has not been implemented.")

    def test_algebra_diagnostics_give_first_exact_witnesses(self):
        state = self.fb.step(ALGEBRA, self.fb.initial(ALGEBRA),
                             {"type": "edit", "row": 1, "col": 1, "value": 0})
        obs = self.fb.observe(ALGEBRA, state)
        self.assertEqual(obs["identity"], 0)
        self.assertFalse(obs["left_cancel"])
        self.assertFalse(obs["right_cancel"])
        self.assertFalse(obs["associative"])
        self.assertEqual(obs["assoc_witness"], [1, 1, 2, 2, 1])
        self.assertEqual(obs["left_collision"], [1, 1, 2, 0])
        self.assertEqual(obs["right_collision"], [1, 1, 2, 0])
        self.assertEqual(obs["translations"], [[0, 1, 2], [1, 0, 0], [2, 0, 1]])

    def test_edit_replaces_previous_edit_without_mutation(self):
        initial = self.fb.initial(ALGEBRA)
        spec_before = copy.deepcopy(ALGEBRA)
        first = self.fb.step(ALGEBRA, initial,
                             {"type": "edit", "row": 1, "col": 1, "value": 0})
        snapshot = copy.deepcopy(first)
        second = self.fb.step(ALGEBRA, first,
                              {"type": "edit", "row": 2, "col": 2, "value": 0})
        self.assertEqual(first, snapshot)
        self.assertEqual(ALGEBRA, spec_before)
        self.assertIsNone(initial["edit"])
        self.assertEqual(self.fb.observe(ALGEBRA, second)["table"],
                         [[0, 1, 2], [1, 2, 0], [2, 0, 0]])
        reset_cell = self.fb.step(ALGEBRA, second,
                                 {"type": "edit", "row": 0, "col": 1, "value": 1})
        self.assertIsNone(reset_cell["edit"])

    def test_display_swap_is_a_gauge_action_and_choose_retains_layout(self):
        state = self.fb.initial(ALGEBRA)
        moved = self.fb.step(ALGEBRA, state, {"type": "swap", "a": 0, "b": 2})
        moved = self.fb.step(ALGEBRA, moved, {"type": "layout", "value": "2/4"})
        self.assertEqual(moved["order"], [2, 1, 0])
        self.assertEqual(moved["layout"], "1/2")
        self.assertEqual(self.fb.observe(ALGEBRA, moved)["table"], ALGEBRA["tables"][0]["cells"])
        selected = self.fb.step(ALGEBRA, moved, {"type": "choose", "index": 1})
        self.assertEqual(selected["order"], [2, 1, 0])
        self.assertEqual(selected["layout"], "1/2")
        self.assertIsNone(self.fb.observe(ALGEBRA, selected)["identity"])
        self.assertEqual(self.fb.step(ALGEBRA, selected, {"type": "reset"}), state)

    def test_circle_has_correct_downsets_and_rational_homology(self):
        obs = self.fb.observe(CIRCLE, self.fb.initial(CIRCLE))
        self.assertEqual(obs["opens"], [[], [0], [1], [0, 1], [0, 1, 2],
                                        [0, 1, 3], [0, 1, 2, 3]])
        self.assertEqual(obs["closure"], [[0, 0], [0, 2], [0, 3], [1, 1],
                                         [1, 2], [1, 3], [2, 2], [3, 3]])
        self.assertEqual(obs["covers"], CIRCLE["relations"])
        self.assertEqual(obs["beats"], [])
        self.assertEqual(obs["betti"], [1, 1])
        with self.assertRaises(ValueError):
            self.fb.step(CIRCLE, self.fb.initial(CIRCLE), {"type": "collapse", "point": 0})

    def test_edge_removal_is_contractible_by_certified_beat_steps(self):
        state = self.fb.step(CIRCLE, self.fb.initial(CIRCLE), {"type": "toggle", "a": 0, "b": 2})
        self.assertEqual(self.fb.observe(CIRCLE, state)["beats"],
                         [{"point": 0, "kind": "up", "target": 3},
                          {"point": 2, "kind": "down", "target": 1}])
        self.assertEqual(self.fb.observe(CIRCLE, state)["betti"], [1])
        for point in [0, 2, 1]:
            state = self.fb.step(CIRCLE, state, {"type": "collapse", "point": point})
            self.assertEqual(self.fb.observe(CIRCLE, state)["betti"], [1])
        self.assertEqual(state["active"], [3])
        with self.assertRaises(ValueError):
            self.fb.step(CIRCLE, state, {"type": "collapse", "point": 3})

    def test_middle_beat_deletion_preserves_induced_comparability(self):
        chain = {**CIRCLE, "n": 3, "relations": [[0, 1], [1, 2]], "editable_pairs": []}
        state = self.fb.step(chain, self.fb.initial(chain), {"type": "collapse", "point": 1})
        self.assertEqual(state["edges"], [[0, 2]])
        obs = self.fb.observe(chain, state)
        self.assertEqual(obs["closure"], [[0, 0], [0, 2], [2, 2]])
        self.assertEqual(obs["betti"], [1])
        self.assertEqual(obs["opens"], [[], [0], [0, 2]])

    def test_order_complex_uses_higher_dimensional_boundaries(self):
        chain = {**CIRCLE, "n": 3, "relations": [[0, 1], [1, 2]], "editable_pairs": []}
        analysis = self.fb.analyze(chain)
        complex_data = analysis["finite"]["states"][0]["complex"]
        self.assertEqual(complex_data["simplices"],
                         [[[0], [1], [2]], [[0, 1], [0, 2], [1, 2]], [[0, 1, 2]]])
        self.assertEqual(complex_data["boundary_ranks"], [0, 2, 1, 0])
        self.assertEqual(analysis["finite"]["states"][0]["observation"]["betti"], [1])

    def test_toggle_changes_generators_not_the_transitive_closure(self):
        chain = {**CIRCLE, "n": 3, "relations": [[0, 1], [1, 2]],
                 "editable_pairs": [[0, 2]]}
        old = self.fb.initial(chain)
        added = self.fb.step(chain, old, {"type": "toggle", "a": 0, "b": 2})
        self.assertEqual(added["edges"], [[0, 1], [0, 2], [1, 2]])
        self.assertEqual(self.fb.observe(chain, old), self.fb.observe(chain, added))
        removed = self.fb.step(chain, added, {"type": "toggle", "a": 0, "b": 2})
        self.assertEqual(removed, old)

    def test_finite_algebra_analysis_enumerates_entire_declared_edit_family(self):
        analysis = self.fb.analyze(ALGEBRA)
        self.assertEqual(analysis["finite"]["reachable_state_count"], 38)
        self.assertEqual(analysis["finite"]["gesture_counts"]["edit"], 1026)
        laws = {entry["id"]: entry for entry in analysis["laws"]}
        self.assertEqual(laws["associative"]["gestures"]["edit"]["classification"], "crosses")
        self.assertEqual(laws["associative"]["gestures"]["swap"]["classification"], "preserves")
        self.assertIn("preserves_when_true", laws["associative"]["gestures"]["edit"])
        self.assertFalse(laws["associative"]["gestures"]["edit"]["preserves_when_true"])
        self.assertTrue(laws["associative"]["gestures"]["reset"]["preserves_when_true"])
        witness = laws["associative"]["gestures"]["edit"]["counterexample"]
        before = analysis["finite"]["states"][witness["source"]]["state"]
        after = self.fb.step(ALGEBRA, before, witness["action"])
        self.assertEqual(after, analysis["finite"]["states"][witness["target"]]["state"])
        self.assertNotEqual(self.fb.observe(ALGEBRA, before)["associative"],
                            self.fb.observe(ALGEBRA, after)["associative"])
        covered = sorted(index for part in analysis["strata"]["classes"] for index in part["states"])
        self.assertEqual(covered, list(range(38)))

    def test_retract_data_are_monotone_and_pointwise_comparable(self):
        analysis = self.fb.analyze(CIRCLE)
        self.assertGreater(len(analysis["finite"]["beat_retracts"]), 0)
        for retract in analysis["finite"]["beat_retracts"]:
            before = analysis["finite"]["states"][retract["source"]]["observation"]
            after = analysis["finite"]["states"][retract["target"]]["observation"]
            mapping = dict(retract["map"])
            source_order = {tuple(pair) for pair in before["closure"]}
            target_order = {tuple(pair) for pair in after["closure"]}
            self.assertEqual(before["betti"], after["betti"])
            self.assertTrue(all((mapping[a], mapping[b]) in target_order for a, b in source_order))
            self.assertTrue(all(mapping[x] == x for x in after["active"]))
            if retract["comparison"] == "id<=ir":
                self.assertTrue(all((x, mapping[x]) in source_order for x in before["active"]))
            else:
                self.assertTrue(all((mapping[x], x) in source_order for x in before["active"]))

    def test_disabled_layout_remains_incidental_but_is_unexposed(self):
        disabled = {**CIRCLE, "layout_enabled": False}
        analysis = self.fb.analyze(disabled)
        cue = next(item for item in analysis["exposure"]["catalogue"]
                   if item["id"] == "anchor_collinearity")
        self.assertEqual(cue["warrant"], "Incidental")
        self.assertFalse(cue["exposed"])
        self.assertEqual(cue["missing_gesture"], {"type": "layout", "value": "1"})
        self.assertFalse(analysis["exposure"]["complete"])
        boundary = analysis["strata"]["layout_cue_boundary"]
        self.assertEqual(boundary["locus"], [])
        self.assertEqual(boundary["dimension"], -1)
        self.assertEqual(boundary["leaf_dimension"], 0)
        self.assertEqual(cue["primitive"], "collinearity")
        semantic = next(item for item in analysis["exposure"]["catalogue"] if item["id"] == "connected")
        self.assertEqual(semantic["primitive"], "raw_semantic")
        with self.assertRaises(ValueError):
            self.fb.step(disabled, self.fb.initial(disabled), {"type": "layout", "value": "1"})
        enabled = self.fb.analyze(CIRCLE)
        cue = next(item for item in enabled["exposure"]["catalogue"]
                   if item["id"] == "anchor_collinearity")
        self.assertTrue(cue["exposed"])
        self.assertEqual(cue["witness"], [{"type": "layout", "value": "1"}])
        self.assertEqual(enabled["strata"]["layout_cue_boundary"]["locus"], ["0"])

    def test_crown_enumeration_reaches_every_generator_state(self):
        # 16 four-point states; 4*4 three-point states; 4*2+2
        # two-point states; four singleton states.  Toggles and beats follow
        # by counting the active editable pairs and endpoint degrees.
        graph = self.fb.analyze(CIRCLE)["finite"]
        self.assertEqual(graph["reachable_state_count"], 46)
        self.assertEqual(graph["gesture_counts"]["toggle"], 104)
        self.assertEqual(graph["gesture_counts"]["collapse"], 64)

    def test_exposure_catalogue_distinguishes_geometric_and_raw_semantic_cues(self):
        cues = {cue["id"]: cue for cue in self.fb.analyze(CIRCLE)["exposure"]["catalogue"]}
        self.assertEqual(cues["anchor_collinearity"].get("primitive"), "collinearity")
        self.assertEqual(cues["connected"].get("primitive"), "raw_semantic")

    def test_truth_classifier_uses_false_as_well_as_true_observations(self):
        rows = [
            {"predicates": {"a": True, "b": False}, "task": 0},
            {"predicates": {"a": True, "b": True}, "task": 1},
            {"predicates": {"a": False, "b": False}, "task": 0},
        ]
        result = self.fb.classify_truth_table(rows, 0)
        self.assertEqual(result["minimal_certificates"], [["b"]])
        self.assertEqual(result["classes"], {"a": "Incidental", "b": None})

    def test_truth_classifier_finds_joint_certificates_and_universal_cues(self):
        rows = [
            {"predicates": {"a": True, "b": True, "c": True}, "task": 1},
            {"predicates": {"a": False, "b": True, "c": True}, "task": 0},
            {"predicates": {"a": True, "b": False, "c": True}, "task": 0},
            {"predicates": {"a": False, "b": False, "c": True}, "task": 0},
        ]
        result = self.fb.classify_truth_table(rows, 0)
        self.assertEqual(result["minimal_certificates"], [["a", "b"]])
        self.assertEqual(result["classes"], {"a": "Discriminative", "b": "Discriminative", "c": "Universal"})

    def test_validation_refuses_malformed_or_unsupported_inputs(self):
        bad_table = copy.deepcopy(ALGEBRA)
        bad_table["tables"][0]["cells"][0][0] = True
        bad_order = {**CIRCLE, "relations": [[2, 0]]}
        for spec in [bad_table, bad_order, {**CIRCLE, "kind": "unknown"},
                     {**CIRCLE, "n": 2}, {**CIRCLE, "editable_pairs": [[0, 0]]}]:
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    self.fb.validate(spec)
        with self.assertRaises(ValueError):
            self.fb.step(ALGEBRA, self.fb.initial(ALGEBRA), {"type": "layout", "value": "1.1"})
        with self.assertRaises(ValueError):
            self.fb.step(ALGEBRA, self.fb.initial(ALGEBRA), {"type": "edit", "row": -1, "col": 0, "value": 0})
        with self.assertRaises(ValueError):
            self.fb.step(CIRCLE, self.fb.initial(CIRCLE), {"type": "toggle", "a": 0, "b": 1})

    def test_rational_actions_reject_non_ascii_digits_consistently_with_runtime(self):
        with self.assertRaises(ValueError):
            self.fb.step(ALGEBRA, self.fb.initial(ALGEBRA), {"type": "layout", "value": "١"})

    def test_replays_contain_legal_exposure_and_diagnostic_actions(self):
        for spec in [ALGEBRA, CIRCLE, {**CIRCLE, "layout_enabled": False}]:
            state = self.fb.initial(spec)
            actions = self.fb.replay_actions(spec)
            self.assertGreater(len(actions), 0)
            for action in actions:
                state = self.fb.step(spec, state, action)
                self.fb.observe(spec, state)
            self.assertEqual(state, self.fb.initial(spec))


if __name__ == "__main__":
    unittest.main()
