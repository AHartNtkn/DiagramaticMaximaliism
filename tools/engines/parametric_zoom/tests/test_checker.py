"""Semantic and adversarial tests for the isolated certificate boundary.

Fixtures use literal expected laws and metrics. The producer is never imported.
"""
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECKER_PATH = Path(__file__).resolve().parents[1] / "checker.py"
if CHECKER_PATH.exists():
    SPEC = importlib.util.spec_from_file_location("q68_isolated_checker", CHECKER_PATH)
    checker = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(checker)
else:
    checker = None


def preview(kind, n, counts):
    data = {"kind": kind, "n": n, "counts": counts}
    digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {"n": n, "counts": counts, "digest": digest}


def square():
    return {
        "id": "odd-squares", "kind": "rect_shell", "n0": 1,
        "parameters": {"width": [1, 0], "height": [1, 0]},
        "certificate": {
            "rule": "rect_partition_v1", "shell_order": "unit_l_path",
            "pieces": [
                {"name": "old", "x0": [0, 0], "x1": [1, 0], "y0": [0, 0], "y1": [1, 0]},
                {"name": "right", "x0": [1, 0], "x1": [1, 1], "y0": [0, 0], "y1": [1, 0]},
                {"name": "top", "x0": [0, 0], "x1": [1, 1], "y0": [1, 0], "y1": [1, 1]},
            ],
        },
        "preview": [preview("rect_shell", n, {"width": n, "height": n, "cells": n*n, "next_shell": 2*n+1}) for n in range(1, 13)],
    }


def schematic(kind):
    specs = {
        "cyclic": ({"modulus": [2, 0]}, "residue_successor_v1", "set_injection_replace_wrap"),
        "cyclic_product": ({"p": [1, 1], "q": [1, 2]}, "product_successor_v1", "coordinate_set_injections_replace_wraps"),
        "cube": ({"dimension": [1, 0]}, "cartesian_cube_v1", "append_zero_coordinates"),
        "path_swaps": ({"east": [1, 0], "north": [0, 2]}, "ideal_grid_v1", "order_ideal_extension"),
    }
    parameters, rule, step = specs[kind]
    previews = []
    for n in range(1, 13):
        if kind == "cyclic":
            counts = {"modulus": 2*n, "vertices": 2*n, "arcs": 2*n}
        elif kind == "cyclic_product":
            counts = {"p": n+1, "q": n+2, "vertices": (n+1)*(n+2), "arcs": 2*(n+1)*(n+2)}
        elif kind == "cube":
            counts = {"dimension": n, "vertices": 2**n, "edges": n*2**(n-1)}
        else:
            counts = {"east": n, "north": 2, "vertices": math.comb(n+2, n), "edges": (n+1)*n, "dimension": 2*n}
        previews.append(preview(kind, n, counts))
    return {"id": kind, "kind": kind, "n0": 1, "parameters": parameters,
            "certificate": {"rule": rule, "step_type": step}, "preview": previews}


def law(holds, witness=None):
    return {"holds": holds, "witness": witness}


def ledger(laws):
    return {"scope": "whole_level", "verification_tier": "E", "native_membership_tier": "A", "laws": laws}


def cyclic_level(n, members=None):
    return {"size": n, "labels": [str(i) for i in range(n)],
            "members": [[i] for i in range(n)] if members is None else members,
            "ops": {"mul": {"arity": 2, "table": [(a+b) % n for a in range(n) for b in range(n)]},
                    "inv": {"arity": 1, "table": [(-a) % n for a in range(n)]},
                    "e": {"arity": 0, "table": [0]}}}


def c4_hierarchy():
    return {
        "id": "c4-c2", "kind": "group",
        "levels": [cyclic_level(4), cyclic_level(2, [[0, 2], [1, 3]])],
        "steps": [{"kind": "congruence", "map": [0, 1, 0, 1]}],
        "ledger": [ledger({"commutative": law(True), "exponent_two": law(False, [1]), "nontrivial": law(True)}),
                   ledger({"commutative": law(True), "exponent_two": law(True), "nontrivial": law(True)})],
        "metrics": {"source_size": 4, "level_sizes": [4, 2], "source_table_entries": 21,
                    "level_table_entries": [21, 7], "visible_marks": [20, 6], "zoom_depth": 1,
                    "stored_membership_entries": 8, "block_tree_nodes": 7,
                    "block_tree_edges": 6, "block_tree_depth": 2, "max_fiber_size": 2},
    }


def chain_level(n, members=None):
    return {"size": n, "labels": [str(i) for i in range(n)],
            "members": [[i] for i in range(n)] if members is None else members,
            "leq": [[int(i <= j) for j in range(n)] for i in range(n)]}


def beat_hierarchy():
    laws = ledger({"total": law(True), "connected": law(True), "has_least": law(True), "has_greatest": law(True)})
    return {"id": "chain-beat", "kind": "poset", "levels": [chain_level(3), chain_level(2, [[0, 1], [2]])],
            "steps": [{"kind": "beat", "map": [0, 0, 1], "removed": 1, "witness": 0}],
            "ledger": [laws, copy.deepcopy(laws)],
            "metrics": {"source_size": 3, "level_sizes": [3, 2], "source_table_entries": 9,
                        "level_table_entries": [9, 4], "visible_marks": [5, 3], "zoom_depth": 1,
                        "stored_membership_entries": 6, "block_tree_nodes": 5, "block_tree_edges": 4,
                        "block_tree_depth": 2, "max_fiber_size": 2}}


def lts_level(n, edges, observations=None, initial=None, members=None):
    return {"size": n, "labels": [str(i) for i in range(n)],
            "members": [[i] for i in range(n)] if members is None else members,
            "edges": edges, "observations": [[] for _ in range(n)] if observations is None else observations,
            "initial": [0] if initial is None else initial}


def loop_hierarchy():
    fine = lts_level(2, [[0, "a", 0], [1, "a", 1]])
    coarse = lts_level(1, [[0, "a", 0]], members=[[0, 1]])
    return {"id": "loops", "kind": "lts", "levels": [fine, coarse],
            "steps": [{"kind": "bisimulation", "map": [0, 0]}],
            "ledger": [ledger({"deterministic": law(True), "deadlock_free": law(True),
                               "acyclic": law(False, [0, 0]), "safe": law(True), "all_reachable": law(False, [1])}),
                       ledger({"deterministic": law(True), "deadlock_free": law(True),
                               "acyclic": law(False, [0, 0]), "safe": law(True), "all_reachable": law(True)})],
            "metrics": {"source_size": 2, "level_sizes": [2, 1], "source_table_entries": 7,
                        "level_table_entries": [7, 4], "visible_marks": [4, 2], "zoom_depth": 1,
                        "stored_membership_entries": 4, "block_tree_nodes": 3, "block_tree_edges": 2,
                        "block_tree_depth": 1, "max_fiber_size": 2}}


def product_hierarchy():
    return {"id": "c6-product", "kind": "group", "levels": [cyclic_level(6)], "steps": [],
            "ledger": [ledger({"commutative": law(True), "exponent_two": law(False, [1]), "nontrivial": law(True)})],
            "metrics": {"source_size": 6, "level_sizes": [6], "source_table_entries": 43,
                        "level_table_entries": [43], "visible_marks": [42], "zoom_depth": 0,
                        "stored_membership_entries": 6, "block_tree_nodes": 7,
                        "block_tree_edges": 6, "block_tree_depth": 1, "max_fiber_size": 1},
            "factorization": {"kind": "direct_product", "factors": [
                cyclic_level(2, [[0, 2, 4], [1, 3, 5]]), cyclic_level(3, [[0, 3], [1, 4], [2, 5]])],
                "map": [[i % 2, i % 3] for i in range(6)]}}


def refinement_hierarchy():
    source = lts_level(4, [[0, "a", 1], [2, "a", 3]])
    return {"id": "refinement", "kind": "lts", "levels": [source], "steps": [],
            "ledger": [ledger({"deterministic": law(True), "deadlock_free": law(False, [1]),
                               "acyclic": law(True), "safe": law(True), "all_reachable": law(False, [2])})],
            "metrics": {"source_size": 4, "level_sizes": [4], "source_table_entries": 7,
                        "level_table_entries": [7], "visible_marks": [6], "zoom_depth": 0,
                        "stored_membership_entries": 4, "block_tree_nodes": 5,
                        "block_tree_edges": 4, "block_tree_depth": 1, "max_fiber_size": 1},
            "refinement": {
                "coarse_map": [0, 1, 0, 1],
                "coarse": lts_level(2, [[0, "a", 1]], members=[[0, 2], [1, 3]]),
                "trace": {"states": [0, 1], "actions": ["a"]}, "targets": [3],
                "prefixes": [[0], [1]], "concrete_endpoints": [], "refined_map": [0, 1, 2, 3],
                "refined": copy.deepcopy(source), "split_block": 1, "split_subset": [3],
                "coarse_reachable": True, "fine_reachable": False, "refined_reachable": False}}


def simulation_must_hierarchy():
    common = {"deterministic": law(True), "deadlock_free": law(False, [0]), "acyclic": law(True), "safe": law(True)}
    levels = [lts_level(3, [], [["p"], [], ["p"]]),
              lts_level(2, [], [["p"], ["p"]], members=[[0, 1], [2]]),
              lts_level(1, [], [["p"]], members=[[0, 1, 2]])]
    levels[-1]["must_observations"] = [[]]
    return {"id": "may-must", "kind": "lts", "levels": levels,
            "steps": [{"kind": "simulation", "map": [0, 0, 1]}, {"kind": "simulation", "map": [0, 0]}],
            "ledger": [ledger({**common, "all_reachable": law(False, [1])}),
                       ledger({**common, "all_reachable": law(False, [1])}),
                       ledger({**common, "all_reachable": law(True)})],
            "metrics": {"source_size": 3, "level_sizes": [3, 2, 1], "source_table_entries": 3,
                        "level_table_entries": [3, 3, 2], "visible_marks": [3, 2, 1], "zoom_depth": 2,
                        "stored_membership_entries": 9, "block_tree_nodes": 5,
                        "block_tree_edges": 4, "block_tree_depth": 2, "max_fiber_size": 2}}


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(checker, "The isolated semantic checker has not yet been implemented")

    def test_unit_l_shell_is_certified_for_all_n(self):
        result = checker.check_schematic(square())
        self.assertEqual(result["verdict"], "certified")
        self.assertEqual(result["scope"], "all_n_ge_n0")

    def test_independent_combinatorial_constructors(self):
        for kind in ["cyclic", "cyclic_product", "cube", "path_swaps"]:
            with self.subTest(kind=kind):
                self.assertEqual(checker.check_schematic(schematic(kind))["verdict"], "certified")

    def test_preview_digest_cannot_replace_an_induction_certificate(self):
        record = square()
        record["certificate"] = {"rule": "checked_samples", "through": 12}
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_affine_negative_after_four_is_rejected_symbolically(self):
        record = square()
        record["certificate"]["pieces"].append({"name": "deceptive", "x0": [0, 0], "x1": [-1, 4], "y0": [0, 0], "y1": [0, 0]})
        with self.assertRaisesRegex(ValueError, "all|affine|negative|bounds"):
            checker.check_schematic(record)

    def test_overlapping_shell_pieces_are_rejected(self):
        record = square()
        record["certificate"]["pieces"][2]["y0"] = [1, -1]
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_wrong_old_rectangle_is_rejected(self):
        record = square()
        record["certificate"]["pieces"][0]["x1"] = [1, -1]
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_shell_hole_is_rejected(self):
        record = square()
        record["certificate"]["pieces"].pop()
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_cyclic_set_inclusion_cannot_be_relabelled_as_homomorphism(self):
        record = schematic("cyclic")
        record["certificate"]["step_type"] = "group_embedding"
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_forged_preview_counts_rejected_even_with_new_digest(self):
        record = schematic("cube")
        record["preview"][4] = preview("cube", 5, {"dimension": 5, "vertices": 32, "edges": 79})
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_boolean_is_not_an_integer_parameter(self):
        record = schematic("cube")
        record["parameters"]["dimension"][0] = True
        with self.assertRaises(ValueError):
            checker.check_schematic(record)

    def test_quotient_and_independent_metrics(self):
        record = c4_hierarchy()
        self.assertEqual(checker.compute_metrics(record), record["metrics"])
        result = checker.check_hierarchy(record)
        self.assertEqual(result["verdict"], "certified")
        self.assertEqual(result["steps"][0]["hidden_failures"], [{"law": "exponent_two", "source_witness": [1]}])

    def test_wrong_group_operation_is_rejected(self):
        record = c4_hierarchy()
        record["levels"][0]["ops"]["mul"]["table"][1] = 0
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_surjection_without_homomorphism_is_rejected(self):
        record = c4_hierarchy()
        record["steps"][0]["map"] = [0, 0, 1, 1]
        record["levels"][1]["members"] = [[0, 1], [2, 3]]
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_forged_law_truth_or_tier_is_rejected(self):
        for edit in ["truth", "tier", "witness"]:
            record = c4_hierarchy()
            if edit == "truth":
                record["ledger"][0]["laws"]["exponent_two"] = law(True)
            elif edit == "tier":
                record["ledger"][0]["verification_tier"] = "A"
            else:
                record["ledger"][0]["laws"]["exponent_two"]["witness"] = [2]
            with self.subTest(edit=edit), self.assertRaises(ValueError):
                checker.check_hierarchy(record)

    def test_forged_linear_storage_is_rejected(self):
        record = c4_hierarchy()
        record["metrics"]["source_table_entries"] = 4
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_members_must_be_exact_unions_not_just_same_sizes(self):
        record = c4_hierarchy()
        record["levels"][1]["members"] = [[0, 3], [1, 2]]
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_beat_deletion_preserves_induced_order(self):
        self.assertEqual(checker.check_hierarchy(beat_hierarchy())["verdict"], "certified")

    def test_arbitrary_poset_fiber_is_not_a_beat_retraction(self):
        record = beat_hierarchy()
        record["steps"][0]["witness"] = 2
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_nontransitive_poset_is_rejected(self):
        record = beat_hierarchy()
        record["levels"][0]["leq"][0][2] = 0
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_bisimulation_preserves_visible_self_loops(self):
        self.assertEqual(checker.check_hierarchy(loop_hierarchy())["verdict"], "certified")
        record = loop_hierarchy()
        record["levels"][1]["edges"] = []
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_exact_existential_image_does_not_imply_bisimulation(self):
        record = loop_hierarchy()
        record["levels"][0]["edges"] = [[0, "a", 0]]
        with self.assertRaisesRegex(ValueError, "back|bisimulation"):
            checker.check_hierarchy(record)

    def test_heterogeneous_observations_cannot_be_bisimulation(self):
        record = loop_hierarchy()
        record["levels"][0]["observations"] = [[], ["bad"]]
        record["levels"][1]["observations"] = [["bad"]]
        with self.assertRaisesRegex(ValueError, "homogeneous|observation|bisimulation"):
            checker.check_hierarchy(record)

    def test_lts_cycle_and_safety_witnesses(self):
        level = lts_level(3, [[0, "a", 1], [1, "b", 2], [2, "b", 1]], [[], [], ["bad"]])
        actual = checker.compute_ledger("lts", level)["laws"]
        self.assertEqual(actual["acyclic"], law(False, [1, 2, 1]))
        self.assertEqual(actual["safe"], law(False, [0, 1, 2]))
        self.assertEqual(actual["all_reachable"], law(True))

    def test_ring_zero_divisor_and_nilpotence_witnesses(self):
        n = 4
        level = {"size": n, "labels": list("0123"), "members": [[i] for i in range(n)],
                 "ops": {"add": {"arity": 2, "table": [(a+b)%n for a in range(n) for b in range(n)]},
                         "mul": {"arity": 2, "table": [(a*b)%n for a in range(n) for b in range(n)]},
                         "neg": {"arity": 1, "table": [0, 3, 2, 1]},
                         "zero": {"arity": 0, "table": [0]}, "one": {"arity": 0, "table": [1]}}}
        self.assertEqual(checker.compute_ledger("ring", level), ledger({"mul_commutative": law(True), "no_zero_divisors": law(False, [2, 2]), "reduced": law(False, [2, 2]), "nontrivial": law(True)}))

    def test_exact_deception_failure_thresholds(self):
        bundle = {"schema": "q68-v1", "schematics": [], "hierarchies": [], "deceptions": [
            {"id": "moser", "kind": "moser_power_two", "claimed_first_failure": 6},
            {"id": "planar", "kind": "complete_graph_planarity", "claimed_first_failure": 5},
            {"id": "poly", "kind": "sample_polynomial_identity", "coefficients": [24, -50, 35, -10, 1], "tested": [1, 2, 3, 4], "claimed_first_failure": 5}]}
        result = checker.check_bundle(bundle)
        self.assertEqual([x["first_failure"] for x in result["deceptions"]], [6, 5, 5])
        self.assertTrue(all(x["verdict"] == "rejected" for x in result["deceptions"]))
        bundle["deceptions"][0]["claimed_first_failure"] = 5
        with self.assertRaises(ValueError):
            checker.check_bundle(bundle)

    def test_false_universal_candidates_fail_positive_certification(self):
        for kind, failure in [("moser_power_two", 6), ("complete_graph_planarity", 5)]:
            with self.subTest(kind=kind), self.assertRaises(ValueError) as caught:
                checker.check_schematic({"kind": kind})
            self.assertEqual(caught.exception.first_failure, failure)
            self.assertEqual(caught.exception.step, [failure-1, failure])

    def test_direct_product_operations_and_fibers(self):
        self.assertEqual(checker.check_hierarchy(product_hierarchy())["factorization"]["factor_sizes"], [2, 3])
        record = product_hierarchy()
        record["factorization"]["map"][1], record["factorization"]["map"][2] = record["factorization"]["map"][2], record["factorization"]["map"][1]
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_factor_members_are_exact_coordinate_preimages(self):
        record = product_hierarchy()
        record["factorization"]["factors"][0]["members"] = [[0, 1, 2], [3, 4, 5]]
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_cegar_checks_prefixes_and_final_target_reachability(self):
        self.assertEqual(checker.check_hierarchy(refinement_hierarchy())["refinement"]["fine_reachable"], False)
        for field, value in [("prefixes", [[0], [3]]), ("fine_reachable", True), ("split_subset", [1])]:
            record = refinement_hierarchy()
            record["refinement"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                checker.check_hierarchy(record)

    def test_cegar_refinement_must_independently_satisfy_back_condition(self):
        record = refinement_hierarchy()
        record["refinement"]["refined_map"] = [0, 1, 0, 2]
        record["refinement"]["refined"] = lts_level(3, [[0, "a", 1], [0, "a", 2]], members=[[0, 2], [1], [3]])
        with self.assertRaisesRegex(ValueError, "back"):
            checker.check_hierarchy(record)

    def test_must_labels_remain_intersections_of_original_labels(self):
        self.assertEqual(checker.check_hierarchy(simulation_must_hierarchy())["verdict"], "certified")

    def test_intersection_of_may_unions_is_not_a_must_observation(self):
        record = simulation_must_hierarchy()
        record["levels"][-1]["must_observations"] = [["p"]]
        with self.assertRaises(ValueError):
            checker.check_hierarchy(record)

    def test_warrant_cannot_upgrade_enclosure_to_fine_equality(self):
        record = {"id": "fine", "hierarchy": "c4-c2", "step": 0, "task": "fine_equality", "focus": [0, 0],
                  "claimed": {"scope": "finite_ordered_pair_family", "case_count": 16,
                              "cue_names": ["same_fiber", "same_state"], "focus_cues": [True, True], "focus_answer": True,
                              "classes": ["Incidental", "Discriminative"], "minimal_certificates": [[1]],
                              "layout_eliminable": [False, False], "instance_eliminable": [True, True],
                              "semantic_bridge": [False, True]}}
        bundle = {"schema": "q68-v1", "schematics": [], "hierarchies": [c4_hierarchy()], "deceptions": [], "warrants": [record]}
        self.assertEqual(checker.check_bundle(bundle)["warrants"][0]["semantic_bridge"], [False, True])
        record["claimed"]["semantic_bridge"] = [True, True]
        with self.assertRaises(ValueError):
            checker.check_bundle(bundle)

    def test_malformed_public_api_inputs_raise_value_error(self):
        for function, arguments in [(checker.compute_ledger, ([], cyclic_level(2))),
                                    (checker.compute_metrics, ({"kind": "group", "levels": [None], "steps": []},)),
                                    (checker.check_bundle, ({"schema": "q68-v1", "schematics": [], "hierarchies": [None], "deceptions": []},))]:
            with self.subTest(function=function.__name__), self.assertRaises(ValueError):
                function(*arguments)

    def test_factor_tower_links_must_match_exact_factor_algebra(self):
        parent=product_hierarchy()
        towers=[]
        for n in (2,3):
            total=n*n+n+1
            towers.append({"id":"factor"+str(n),"kind":"group","levels":[cyclic_level(n)],"steps":[],
                           "ledger":[ledger({"commutative":law(True),"exponent_two":law(n==2,None if n==2 else [1]),"nontrivial":law(True)})],
                           "metrics":{"source_size":n,"level_sizes":[n],"source_table_entries":total,
                                      "level_table_entries":[total],"visible_marks":[n+n*n],"zoom_depth":0,
                                      "stored_membership_entries":n,"block_tree_nodes":n+1,
                                      "block_tree_edges":n,"block_tree_depth":1,"max_fiber_size":1}})
        parent["factorization"]["hierarchy_ids"]=["factor2","factor3"]
        bundle={"schema":"q68-v1","schematics":[],"hierarchies":[parent]+towers,"deceptions":[]}
        self.assertEqual(checker.check_bundle(bundle)["status"],"valid")
        parent["factorization"]["hierarchy_ids"]=["factor3","factor2"]
        with self.assertRaises(ValueError):
            checker.check_bundle(bundle)

    def test_isolated_cli_runs_from_unrelated_directory(self):
        bundle = {"schema": "q68-v1", "schematics": [square()], "hierarchies": [c4_hierarchy()], "deceptions": []}
        with tempfile.TemporaryDirectory() as directory:
            data = Path(directory) / "input.json"
            data.write_text(json.dumps(bundle))
            result = subprocess.run([sys.executable, "-I", str(CHECKER_PATH), str(data)], cwd=directory, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["status"], "valid")


if __name__ == "__main__":
    unittest.main()
