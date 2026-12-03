"""Tests for the independent checker; expectations use hand-derived traces."""

import copy
import importlib.util
import pathlib
import random
import unittest


HERE = pathlib.Path(__file__).resolve().parent


def finite_brief(repaired=False):
    return {
        "kind": "finite", "name": "five-state-control",
        "W": ["a0", "a1", "b0", "b1", "c"], "V": ["A", "B", "C"],
        "p": {"a0": "A", "a1": "A", "b0": "B", "b1": "B", "c": "C"},
        "edits": {"e": {"a0": "b0"}, "f": {"b1": "c", **({"b0": "c"} if repaired else {})}},
        "source_readings": {
            "id": {"a0": "a0", "a1": "a1", "b0": "b0", "b1": "b1", "c": "c"},
            "bit": {"a0": 0, "a1": 1, "b0": 0, "b1": 1, "c": 0},
        },
        "target_readings": {"name": {"A": "A", "B": "B", "C": "C"}},
        "tasks": {"source": ["id", "bit"], "target": ["bit"], "retain": ["id", "bit"], "exact": True},
        "lifts": {"choose": [["a0", "b0"], ["a0", "b1"], ["a1", "c"]]},
        "relabellings": [],
    }


def binary_seed():
    return {
        "A": ["0", "1"], "B": ["0", "1"], "q": {"0": "0", "1": "1"},
        "edits": {"raise": {"0": "1"}, "hold_one": {"1": "1"}, "flip": {"0": "1", "1": "0"}},
        "readings": {"bit": {"0": 0, "1": 1}},
    }


def finite_artifact():
    """Hand-checked atlas, with one ambiguous and one unique authorized update."""
    return {
        "kind": "finite",
        "brief": {
            "kind": "finite", "name": "non-product-fixture",
            "W": ["u", "v", "w"], "V": ["X", "Y"],
            "p": {"u": "X", "v": "Y", "w": "Y"},
            "edits": {"next": {"u": "v"}},
            "source_readings": {"id": {"u": "u", "v": "v", "w": "w"}, "tone": {"u": 0, "v": 0, "w": 1}},
            "target_readings": {"name": {"X": "X", "Y": "Y"}},
            "tasks": {"source": ["tone"], "target": ["tone"], "retain": ["tone"], "exact": False},
            "lifts": {"raise": [["u", "v"], ["u", "w"]], "unique": [["v", "u"]]},
            "relabellings": [],
        },
        "view": {
            "source_rows": [
                {"w": "u", "target": "X", "readings": {"id": "u", "tone": 0}, "ports": {"next": "v"}},
                {"w": "v", "target": "Y", "readings": {"id": "v", "tone": 0}, "ports": {"next": None}},
                {"w": "w", "target": "Y", "readings": {"id": "w", "tone": 1}, "ports": {"next": None}},
            ],
            "target_rows": [
                {"v": "X", "readings": {"name": "X"}, "fibre": ["u"],
                 "possible": {"id": ["u"], "tone": [0]},
                 "inference": {"id": {"descends": True, "value": "u", "counterexample": None}, "tone": {"descends": True, "value": 0, "counterexample": None}}},
                {"v": "Y", "readings": {"name": "Y"}, "fibre": ["v", "w"],
                 "possible": {"id": ["v", "w"], "tone": [0, 1]},
                 "inference": {"id": {"descends": False, "value": None, "counterexample": ["v", "w"]}, "tone": {"descends": False, "value": None, "counterexample": ["v", "w"]}}},
            ],
            "quotient": [["u"], ["v"], ["w"]],
            "conventions": {"source": "addressed rows", "target": "projection groups"},
        },
        "previews": [],
        "requests": [
            {"source": "u", "lift": "raise", "target": "Y", "choice": None,
             "result": {"eligible": ["v", "w"], "status": "ambiguous", "selected": None, "forced_loss": [], "joint_preservable": True}},
            {"source": "v", "lift": "unique", "target": "X", "choice": None,
             "result": {"eligible": ["u"], "status": "unique", "selected": "u", "forced_loss": [], "joint_preservable": True}},
        ],
    }


def uniform_artifact():
    """One hand-counted successful word and one first-step failure word."""
    successful = {
        "origin": ["0", "1"],
        "states": [["0", "1"], ["1", "1"], ["1", "0"]],
        "targets": [[1, 1], [0, 2], [1, 1]], "failure": None, "mismatch": None,
    }
    failed = {
        "origin": ["1", "0"], "states": [["1", "0"]], "targets": [[1, 1]],
        "failure": {"step": 1, "edit": "raise", "state": "1", "position": 0}, "mismatch": None,
    }
    return {
        "kind": "uniform", "seed": binary_seed(), "n": 2, "start_hist": [1, 1],
        "script": [[0, "raise"], [1, "flip"]], "requested": [[1, 1], [0, 2], [1, 1]],
        "selected": ["1", "0"],
        "result": {
            "success": {"allowed": [["0"], ["1"]],
                        "layers": [[[[0, 0], 1]], [[[1, 0], 1]], [[[1, 1], 1]]],
                        "count": 1, "sample": successful},
            "failures": [
                {"step": 1, "allowed": [["1"], ["0", "1"]],
                 "layers": [[[[0, 0], 1]], [[[0, 1], 1]], [[[1, 1], 1]]], "count": 1, "sample": failed},
                {"step": 2, "allowed": [["0"], []],
                 "layers": [[[[0, 0], 1]], [[[1, 0], 1]], []], "count": 0, "sample": None},
            ],
            "selected_trace": copy.deepcopy(failed),
        },
        "view": {
            "positions": [
                {"position": 0, "state": "1", "readings": {"bit": 1}, "ports": {"raise": None, "hold_one": "1", "flip": "0"}},
                {"position": 1, "state": "0", "readings": {"bit": 0}, "ports": {"raise": "1", "hold_one": None, "flip": "1"}},
            ],
            "bins": [{"label": "0", "count": 1}, {"label": "1", "count": 1}],
            "local_legend": [
                {"state": "0", "projected": "0", "readings": {"bit": 0}, "ports": {"raise": "1", "hold_one": None, "flip": "1"}},
                {"state": "1", "projected": "1", "readings": {"bit": 1}, "ports": {"raise": None, "hold_one": "1", "flip": "0"}},
            ],
        },
        "conventions": {"failure_counts": "unconditional first-disabled events"},
    }


def symmetric_artifact():
    artifact = finite_artifact()
    brief = artifact["brief"]
    brief["edits"] = {}
    brief["source_readings"] = {}
    brief["tasks"] = {"source": [], "target": [], "retain": [], "exact": False}
    brief["lifts"]["unique"].append(["w", "u"])
    brief["relabellings"] = [{"W": {"u": "u", "v": "w", "w": "v"}}]
    for row in artifact["view"]["source_rows"]:
        row["readings"] = {}
        row["ports"] = {}
    for row in artifact["view"]["target_rows"]:
        row["possible"] = {}
        row["inference"] = {}
    artifact["view"]["quotient"] = [["u"], ["v", "w"]]
    identity = {"W": {"u": "u", "v": "v", "w": "w"}, "V": {"X": "X", "Y": "Y"}, "lifts": {"raise": "raise", "unique": "unique"}}
    swap = {"W": {"u": "u", "v": "w", "w": "v"}, "V": {"X": "X", "Y": "Y"}, "lifts": {"raise": "raise", "unique": "unique"}}
    artifact["requests"][0]["result"]["symmetry_obstruction"] = {
        "kind": "no-equivariant-selector", "stabilizer": [identity, swap], "eligible": ["v", "w"], "fixed": [],
    }
    artifact["requests"][1]["result"]["symmetry_obstruction"] = None
    return artifact


class CheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = HERE / "semantic_checker.py"

    def checker(self):
        self.assertTrue(self.path.exists(), "Independent semantic checker has not been implemented")
        spec = importlib.util.spec_from_file_location("independent_linked_view_checker", self.path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_whole_execution_rejects_stitched_edges(self):
        # Break caught: resampling a witness after each projected edge.
        c = self.checker()
        runs = c.finite_oracle(finite_brief(), {"target": "A"}, ["e", "f"], ["A", "B", "C"])
        self.assertEqual([r["origin"] for r in runs], ["a0", "a1"])
        self.assertEqual(runs[0]["states"], ["a0", "b0"])
        self.assertEqual(runs[0]["targets"], ["A", "B"])
        self.assertEqual(runs[0]["failure"], {"step": 2, "edit": "f", "state": "b0"})
        self.assertEqual(runs[1]["failure"], {"step": 1, "edit": "e", "state": "a1"})
        self.assertFalse(any(r["failure"] is None and r["mismatch"] is None for r in runs))

    def test_repair_admits_original_a0(self):
        # Break caught: failing to use the added f(b0)=c transition.
        c = self.checker()
        runs = c.finite_oracle(finite_brief(True), {"target": "A"}, ["e", "f"], ["A", "B", "C"])
        successful = [r for r in runs if r["failure"] is None and r["mismatch"] is None]
        self.assertEqual([r["origin"] for r in successful], ["a0"])
        self.assertEqual(successful[0]["states"], ["a0", "b0", "c"])

    def test_mismatch_does_not_replace_actual_disabled_result(self):
        # Break caught: truncating the actual execution at a requested mismatch.
        c = self.checker()
        runs = c.finite_oracle(finite_brief(), {"selected": "a0"}, ["e", "f"], ["C", "C", "C"])
        self.assertEqual(runs[0]["mismatch"], {"step": 0, "expected": "C", "actual": "A"})
        self.assertEqual(runs[0]["states"], ["a0", "b0"])
        self.assertEqual(runs[0]["failure"]["step"], 2)

    def test_distinct_origins_survive_noninjective_edit(self):
        # Break caught: deduplicating histories by their equal current state.
        c = self.checker()
        brief = finite_brief(True)
        brief["edits"]["e"]["a1"] = "b0"
        runs = c.finite_oracle(brief, {"target": "A"}, ["e", "f"], None)
        self.assertEqual([r["origin"] for r in runs], ["a0", "a1"])
        self.assertEqual([r["states"][-1] for r in runs], ["c", "c"])

    def test_empty_script_retains_both_origins(self):
        # Break caught: selecting a representative of the initial fibre.
        c = self.checker()
        runs = c.finite_oracle(finite_brief(), {"target": "A"}, [], None)
        self.assertEqual([r["states"] for r in runs], [["a0"], ["a1"]])
        self.assertTrue(all(r["failure"] is None for r in runs))

    def test_word_quota_conflict_is_not_positionwise_feasibility(self):
        # Break caught: dropping the initial histogram assignment constraint.
        c = self.checker()
        runs = c.uniform_oracle(binary_seed(), 2, [1, 1], [[0, "hold_one"], [1, "hold_one"]], [[1, 1]] * 3)
        self.assertEqual(len(runs), 2)
        self.assertFalse(any(r["failure"] is None for r in runs))
        self.assertEqual(sorted(r["failure"]["step"] for r in runs), [1, 2])

    def test_word_repeated_position_keeps_local_initial_state(self):
        # Break caught: choosing a fresh local state at repeated position 0.
        c = self.checker()
        brief = finite_brief()
        seed = {"A": brief["W"], "B": brief["V"], "q": brief["p"], "edits": brief["edits"], "readings": brief["source_readings"]}
        runs = c.uniform_oracle(seed, 1, [1, 0, 0], [[0, "e"], [0, "f"]], [[1, 0, 0], [0, 1, 0], [0, 0, 1]])
        self.assertFalse(any(r["failure"] is None for r in runs))
        self.assertEqual([r["states"] for r in runs], [[["a0"], ["b0"]], [["a1"]]])

    def test_word_reconstruction_matches_every_requested_histogram(self):
        # Break caught: checking only the final histogram.
        c = self.checker()
        requested = [[1, 1], [0, 2], [1, 1]]
        runs = c.uniform_oracle(binary_seed(), 2, [1, 1], [[0, "raise"], [1, "flip"]], requested)
        successful = [r for r in runs if r["failure"] is None and r["mismatch"] is None]
        self.assertEqual([r["origin"] for r in successful], [["0", "1"]])
        self.assertEqual(successful[0]["states"], [["0", "1"], ["1", "1"], ["1", "0"]])
        self.assertEqual(successful[0]["targets"], requested)

    def test_word_requested_mismatch_preserves_unconditional_failures(self):
        # Break caught: misclassifying a requested mismatch as a disabled edit.
        c = self.checker()
        runs = c.uniform_oracle(binary_seed(), 2, [1, 1], [[0, "raise"]], [[1, 1], [2, 0]])
        self.assertEqual([r["failure"] is not None for r in runs], [False, True])
        self.assertEqual(runs[0]["mismatch"], {"step": 1, "expected": [2, 0], "actual": [0, 2]})
        self.assertIsNone(runs[1]["mismatch"])

    def artefact_checker(self):
        c = self.checker()
        self.assertTrue(callable(getattr(c, "check_artifact", None)), "Artefact validation has not been implemented")
        return c

    def test_hand_checked_finite_atlas_is_accepted(self):
        # Break caught: rejecting a valid ambiguous set or unique lift.
        c = self.artefact_checker()
        report = c.check_artifact(finite_artifact())
        self.assertTrue(report["ok"], report)

    def test_incorrect_reading_mark_is_rejected(self):
        # Break caught: trusting display values without checking their denotation.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["view"]["source_rows"][1]["readings"]["tone"] = 1
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_false_descent_certificate_is_rejected(self):
        # Break caught: asserting one possible value is determined by the target.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["view"]["target_rows"][1]["inference"]["tone"] = {"descends": True, "value": 0, "counterexample": None}
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_nonconflicting_refusal_pair_is_rejected(self):
        # Break caught: displaying a refusal pair that proves no distinction.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["view"]["target_rows"][1]["inference"]["tone"]["counterexample"] = ["v", "v"]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_observationally_invalid_quotient_is_rejected(self):
        # Break caught: merging states distinguished by a required reading.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["view"]["quotient"] = [["u"], ["v", "w"]]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_spurious_authorized_lift_is_rejected(self):
        # Break caught: allowing a projected change outside the declared relation.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["requests"][1]["result"]["eligible"] = ["u", "w"]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_silent_representative_selection_is_rejected(self):
        # Break caught: selecting one ambiguous lift without an input choice.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["requests"][0]["result"]["selected"] = "v"
        artifact["requests"][0]["result"]["status"] = "chosen"
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_false_retention_loss_is_rejected(self):
        # Break caught: claiming unavoidable loss despite an authorized preserving lift.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["requests"][0]["result"]["forced_loss"] = ["tone"]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def uniform_checker(self):
        c = self.artefact_checker()
        report = c.check_artifact(uniform_artifact())
        self.assertTrue(report["ok"], report)
        return c

    def test_hand_counted_uniform_certificate_is_accepted(self):
        # Break caught: inconsistent treatment of initial quotas and failure classes.
        self.uniform_checker()

    def test_incorrect_uniform_candidate_is_rejected(self):
        # Break caught: accepting a local candidate that does not realize its delta.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["success"]["allowed"][0].append("1")
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_incorrect_uniform_count_is_rejected(self):
        # Break caught: treating independently feasible local choices as extra words.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["success"]["count"] = 2
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_incorrect_uniform_reachable_layer_is_rejected(self):
        # Break caught: trusting an impossible intermediate quota in a certificate.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["success"]["layers"][1].append([[0, 1], 1])
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_sample_must_have_its_declared_origin(self):
        # Break caught: giving a feasible path with a different claimed original word.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["success"]["sample"]["origin"] = ["1", "0"]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_failure_partition_is_complete(self):
        # Break caught: omitting a disabled outcome from target-only semantics.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["failures"] = []
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_selected_word_is_not_replaced_by_possible_sample(self):
        # Break caught: presenting a convenient successful word as the selected word.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["selected_trace"] = copy.deepcopy(artifact["result"]["success"]["sample"])
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_bin_and_local_port_marks_are_checked(self):
        # Break caught: incorrect visual counts or enabledness on a valid certificate.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["view"]["bins"][0]["count"] = 2
        self.assertFalse(c.check_artifact(artifact)["ok"])
        artifact = uniform_artifact()
        artifact["view"]["local_legend"][1]["ports"]["raise"] = "1"
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_permitted_symmetry_with_identity_defaults_is_verified(self):
        # Break caught: ignoring, or incorrectly requiring expanded, permitted renamings.
        c = self.artefact_checker()
        report = c.check_artifact(symmetric_artifact())
        self.assertTrue(report["ok"], report)

    def test_symmetry_certificate_requires_complete_stabilizer(self):
        # Break caught: accepting a claimed obstruction with no exchanging action.
        c = self.artefact_checker()
        artifact = symmetric_artifact()
        self.assertTrue(c.check_artifact(artifact)["ok"])
        artifact["requests"][0]["result"]["symmetry_obstruction"]["stabilizer"] = []
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_unique_lift_cannot_have_no_fixed_point_certificate(self):
        # Break caught: reusing an ambiguity certificate where a lift is forced.
        c = self.artefact_checker()
        artifact = symmetric_artifact()
        self.assertTrue(c.check_artifact(artifact)["ok"])
        artifact["requests"][1]["result"]["symmetry_obstruction"] = copy.deepcopy(artifact["requests"][0]["result"]["symmetry_obstruction"])
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_declared_lift_specific_policy_is_honored(self):
        # Break caught: ignoring an explicitly supplied choice policy or its lift key.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["brief"]["policies"] = {"prefer_v": {"raise": {"u": {"Y": "v"}}}}
        artifact["requests"][0]["policy"] = "prefer_v"
        artifact["requests"][0]["result"]["status"] = "chosen"
        artifact["requests"][0]["result"]["selected"] = "v"
        report = c.check_artifact(artifact)
        self.assertTrue(report["ok"], report)
        artifact["requests"][0]["result"]["selected"] = "w"
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_local_history_metadata_is_verified(self):
        # Break caught: falsifying a local trace while leaving one global sample valid.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["local_histories"] = [
            [{"initial": "0", "changes": [[0, "0"], [1, "1"]], "failure": None},
             {"initial": "1", "changes": [[0, "1"]], "failure": 1}],
            [{"initial": "0", "changes": [[0, "0"], [2, "1"]], "failure": None},
             {"initial": "1", "changes": [[0, "1"], [2, "0"]], "failure": None}],
        ]
        self.assertTrue(c.check_artifact(artifact)["ok"])
        artifact["result"]["local_histories"][0][0]["changes"][1][1] = "0"
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_fibre_cardinality_metadata_is_verified(self):
        # Break caught: reporting a cardinality inconsistent with the initial histogram.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["result"]["fibre_count"] = 3
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_uniform_marginal_possibilities_metadata_is_verified(self):
        # Break caught: dropping a possible local state from an initially unknown word.
        c = self.uniform_checker()
        artifact = uniform_artifact()
        artifact["view"]["positions"][0]["possible_states"] = ["1"]
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_policy_is_extra_input_that_must_be_fixed_by_a_symmetry(self):
        # Break caught: claiming a policy-asymmetric input still has the old automorphism.
        c = self.artefact_checker()
        artifact = symmetric_artifact()
        artifact["brief"]["policies"] = {"prefer_v": {"raise": {"u": {"Y": "v"}}}}
        artifact["requests"][0]["policy"] = "prefer_v"
        artifact["requests"][0]["result"]["status"] = "chosen"
        artifact["requests"][0]["result"]["selected"] = "v"
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_choice_and_policy_cannot_both_control_the_same_request(self):
        # Break caught: silently ignoring one of two supplied selection instructions.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["brief"]["policies"] = {"prefer_v": {"raise": {"u": {"Y": "v"}}}}
        artifact["requests"][0].update({"policy": "prefer_v", "choice": "v"})
        artifact["requests"][0]["result"].update({"status": "chosen", "selected": "v"})
        self.assertFalse(c.check_artifact(artifact)["ok"])

    def test_partial_policy_must_be_defined_at_the_actual_request(self):
        # Break caught: replacing an undefined requested policy by automatic selection.
        c = self.artefact_checker()
        artifact = finite_artifact()
        artifact["brief"]["policies"] = {"prefer_v": {"raise": {"u": {"Y": "v"}}}}
        artifact["requests"][1]["policy"] = "prefer_v"
        self.assertFalse(c.check_artifact(artifact)["ok"])


class LiftPreviewTests(unittest.TestCase):
    """A target-only lift request transports the entire initial fibre."""

    def artifact(self):
        artifact = finite_artifact()
        artifact["lift_previews"] = [{
            "start_target": "Y", "lift": "unique", "target": "X",
            "result": {
                "pairs": [["v", "u"]],
                "source_results": [
                    {"source": "v", "result": {"eligible": ["u"], "status": "unique", "selected": "u", "forced_loss": [], "joint_preservable": True}},
                    {"source": "w", "result": {"eligible": [], "status": "empty", "selected": None, "forced_loss": [], "joint_preservable": False}},
                ],
            },
        }]
        return artifact

    def check(self, artifact):
        import semantic_checker
        return semantic_checker.check_artifact(artifact)

    def test_target_lift_preview_with_an_empty_source_result_is_accepted(self):
        report = self.check(self.artifact())
        self.assertTrue(report["ok"], report)

    def test_target_lift_preview_cannot_omit_a_source_with_no_successor(self):
        # Break caught: retaining only the convenient source with an available lift.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["source_results"].pop()
        self.assertFalse(self.check(artifact)["ok"])

    def test_target_lift_preview_cannot_drop_an_authorized_pair(self):
        # Break caught: omitting possible source/successor provenance from the family.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["pairs"] = []
        self.assertFalse(self.check(artifact)["ok"])

    def test_target_lift_preview_cannot_invent_an_authorized_pair(self):
        # Break caught: extending a lift from one source to another source in its fibre.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["pairs"].append(["w", "u"])
        self.assertFalse(self.check(artifact)["ok"])

    def test_target_lift_preview_checks_each_source_result(self):
        # Break caught: falsely claiming a disabled source has the other source's lift.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["source_results"][1]["result"] = {
            "eligible": ["u"], "status": "unique", "selected": "u", "forced_loss": ["tone"], "joint_preservable": False,
        }
        self.assertFalse(self.check(artifact)["ok"])

    def test_target_lift_preview_does_not_adopt_a_convenient_successor(self):
        # Break caught: turning a possible outcome into an actual selected state.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["selected"] = "u"
        self.assertFalse(self.check(artifact)["ok"])

    def test_target_lift_preview_does_not_use_a_retained_original_as_its_fibre(self):
        # Break caught: treating a retained original as the target-only starting condition.
        artifact = self.artifact()
        artifact["lift_previews"][0]["result"]["source_results"] = [{
            "source": "w", "result": {"eligible": [], "status": "empty", "selected": None, "forced_loss": [], "joint_preservable": False},
        }]
        artifact["lift_previews"][0]["result"]["pairs"] = []
        self.assertFalse(self.check(artifact)["ok"])


class GeneratorIntegrationTests(unittest.TestCase):
    """Import the generator only here; semantic_checker.py remains independent."""

    def test_forty_random_finite_systems_against_direct_execution(self):
        import synth
        import semantic_checker as checker
        rng = random.Random(11801)
        for case in range(40):
            W = [f"w{i}" for i in range(rng.randint(1, 7))]
            V = [f"v{i}" for i in range(rng.randint(1, min(3, len(W))))]
            projected = V + [rng.choice(V) for _ in range(len(W) - len(V))]
            rng.shuffle(projected)
            readings = {"colour": {w: rng.randrange(3) for w in W},
                        "choice": {w: rng.choice([None, True, "chosen"]) for w in W}}
            brief = {
                "kind": "finite", "name": f"random-finite-{case}", "W": W, "V": V,
                "p": dict(zip(W, projected)),
                "edits": {f"e{i}": {w: rng.choice(W) for w in W if rng.random() < 0.65} for i in range(3)},
                "source_readings": readings, "target_readings": {"target_name": {v: v for v in V}},
                "tasks": {**{field: [r for r in readings if rng.random() < 0.6] for field in ("source", "target", "retain")}, "exact": rng.choice([False, True])},
                "lifts": {"L": [[w, u] for w in W for u in W if rng.random() < 0.4]},
                "relabellings": [],
            }
            artifact = synth.compile_finite(brief)
            artifact["previews"] = []
            for start in [{"target": v} for v in V] + [{"selected": rng.choice(W)}]:
                script = [rng.choice(list(brief["edits"])) for _ in range(rng.randrange(9))]
                requested = None if rng.randrange(2) else [rng.choice(V) for _ in range(len(script) + 1)]
                artifact["previews"].append({"start": start, "script": script, "requested": requested,
                                             "result": synth.preview_finite(brief, start, script, requested)})
            artifact["requests"] = []
            for source in W:
                for target in V:
                    eligible = [u for u in W if [source, u] in brief["lifts"]["L"] and brief["p"][u] == target]
                    choice = rng.choice(eligible) if eligible and rng.random() < 0.3 else None
                    request = {"source": source, "lift": "L", "target": target, "choice": choice}
                    artifact["requests"].append({**request, "result": synth.lift_finite(brief, **request)})
            report = checker.check_artifact(artifact)
            self.assertTrue(report["ok"], (case, report, brief))

    def test_forty_random_uniform_seeds_against_word_enumeration(self):
        import synth
        import semantic_checker as checker
        rng = random.Random(11802)
        for case in range(40):
            size = 4 if case % 2 == 0 else rng.randint(1, 4)
            A = [f"a{i}" for i in range(size)]
            B = [f"b{i}" for i in range(2 if case % 2 == 0 else rng.randint(1, min(3, size)))]
            projected = B + [rng.choice(B) for _ in range(size - len(B))]
            rng.shuffle(projected)
            seed = {"A": A, "B": B, "q": dict(zip(A, projected)),
                    "edits": {f"e{i}": {a: rng.choice(A) for a in A if rng.random() < 0.7} for i in range(2)},
                    "readings": {"identity": {a: a for a in A}, "parity": {a: i % 2 for i, a in enumerate(A)}}}
            seed["edits"]["cycle"] = {a: A[(i + 1) % size] for i, a in enumerate(A)}
            n = rng.randint(1, 5)
            selected = [rng.choice(A) for _ in range(n)]
            hist = checker.histogram(seed, selected)
            script = [[rng.randrange(n), rng.choice(list(seed["edits"]))] for _ in range(rng.randrange(8))]
            if len(script) >= 2:
                script[-1][0] = script[0][0]
            actual = checker.run_word(seed, selected, script)
            if actual["failure"] is None and case % 3 == 0:
                requested = actual["targets"]
            else:
                requested = [checker.histogram(seed, [rng.choice(A) for _ in range(n)]) for _ in range(len(script) + 1)]
            for request in (None, requested):
                artifact = synth.preview_uniform(seed, n, hist, script, request, selected if case % 2 else None)
                report = checker.check_artifact(artifact)
                self.assertTrue(report["ok"], (case, report, seed, script, request))
                if request is None:
                    fibre = checker.uniform_oracle(seed, n, hist, script)
                    total = artifact["result"]["success"]["count"] + sum(x["count"] for x in artifact["result"]["failures"])
                    self.assertEqual(total, len(fibre), (case, seed, script))

    def test_failure_sample_keeps_projection_mismatch_as_separate_annotation(self):
        import synth
        import semantic_checker as checker
        artifact = synth.preview_uniform(binary_seed(), 1, [0, 1], [[0, "raise"]], [[1, 0], [0, 1]])
        sample = artifact["result"]["failures"][0]["sample"]
        self.assertEqual(sample["failure"]["step"], 1)
        self.assertEqual(sample["mismatch"], {"step": 0, "expected": [1, 0], "actual": [0, 1]})
        self.assertTrue(checker.check_artifact(artifact)["ok"])

    def test_optional_empty_brief_fields_have_the_same_semantics_in_checker(self):
        import synth
        import semantic_checker as checker
        finite = synth.compile_finite({"W": ["w"], "V": ["v"], "p": {"w": "v"}})
        report = checker.check_artifact(finite)
        self.assertTrue(report["ok"], report)
        uniform = synth.preview_uniform({"A": ["a"], "B": ["b"], "q": {"a": "b"}}, 2, [2], [])
        report = checker.check_artifact(uniform)
        self.assertTrue(report["ok"], report)

    def test_generated_edit_descent_claim_is_verified(self):
        import synth
        import semantic_checker as checker
        valid = synth.compile_finite(finite_brief())
        self.assertTrue(checker.check_artifact(valid)["ok"])
        valid["view"]["target_rows"][0]["edit_inference"]["e"]["descends"] = True
        self.assertFalse(checker.check_artifact(valid)["ok"])

    def test_generated_task_information_bound_is_verified(self):
        import synth
        import semantic_checker as checker
        valid = synth.compile_finite(finite_brief())
        self.assertTrue(checker.check_artifact(valid)["ok"])
        valid["view"]["minimum_fixed_task_bits"] = 0
        self.assertFalse(checker.check_artifact(valid)["ok"])
        valid = synth.compile_finite(finite_brief())
        valid["view"]["task_class_counts"]["A"] = 1
        self.assertFalse(checker.check_artifact(valid)["ok"])

    def test_generated_per_lift_retention_marks_are_verified(self):
        import synth
        import semantic_checker as checker
        brief = finite_artifact()["brief"]
        valid = synth.compile_finite(brief)
        request = {"source": "u", "lift": "raise", "target": "Y", "choice": None}
        valid["requests"] = [{**request, "result": synth.lift_finite(brief, **request)}]
        self.assertTrue(checker.check_artifact(valid)["ok"])
        valid["requests"][0]["result"]["retention"][1]["preserved"] = ["tone"]
        self.assertFalse(checker.check_artifact(valid)["ok"])


if __name__ == "__main__":
    unittest.main()
