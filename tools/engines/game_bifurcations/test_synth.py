"""Exact fixed-game behavioral tests; expected values are hand-derived."""
import copy
import importlib
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path


def implementation(name):
    try:
        return importlib.import_module(name)
    except ModuleNotFoundError:
        raise AssertionError(f"Missing exact implementation: {name}") from None


def game(A, B, identity="opaque"):
    return {"kind": "normal", "id": identity, "players": ["χ", "ψ"],
            "strategies": [[f"r{i}" for i in range(len(A))],
                           [f"c{j}" for j in range(len(A[0]))]],
            "A": [[str(x) for x in row] for row in A],
            "B": [[str(x) for x in row] for row in B]}


def sequential(merged=False):
    return {"kind": "tree", "id": "one-merge", "players": ["a", "b"],
            "root": "root", "nodes": [
                {"id": "root", "player": 0, "info": "i0", "edges": [
                    {"action": "r0", "to": "n0"}, {"action": "r1", "to": "n1"}]},
                {"id": "n0", "player": 1, "info": "j0", "edges": [
                    {"action": "c0", "to": "t00"}, {"action": "c1", "to": "t01"}]},
                {"id": "n1", "player": 1, "info": "j0" if merged else "j1", "edges": [
                    {"action": "c0", "to": "t10"}, {"action": "c1", "to": "t11"}]},
                {"id": "t00", "payoffs": ["2", "0"]},
                {"id": "t01", "payoffs": ["0", "2"]},
                {"id": "t10", "payoffs": ["1", "1"]},
                {"id": "t11", "payoffs": ["3", "0"]}]}


class LinearGeometryTests(unittest.TestCase):
    def test_exact_intersection_and_inconsistent_system(self):
        e = implementation("exact")
        self.assertEqual(e.solve_linear([[2, 1], [1, -1]], [1, 0]), [F(1, 3), F(1, 3)])
        self.assertIsNone(e.solve_linear([[1, 1], [2, 2]], [0, 1]))
        self.assertEqual(e.rank([[1, 2, 3], [2, 4, 6], [0, 1, 0]]), 2)

    def test_slice_of_simplex_retains_exact_vertices(self):
        e = implementation("exact")
        pts = e.vertices(3, [([1, 1, 1], 1), ([1, -1, 0], 0)],
                         [([1, 0, 0], 0), ([0, 1, 0], 0), ([0, 0, 1], 0)])
        self.assertEqual(pts, [[F(0), F(0), F(1)], [F(1, 2), F(1, 2), F(0)]])

    def test_generic_bounded_polytope(self):
        e = implementation("exact")
        pts = e.vertices(2, [], [([1, 0], 0), ([0, 1], 0), ([-1, 0], -2),
                                ([0, -1], -2), ([1, 1], 1)])
        self.assertEqual(pts, [[F(0), F(1)], [F(0), F(2)], [F(1), F(0)],
                              [F(2), F(0)], [F(2), F(2)]])


class NashAndPolytopeTests(unittest.TestCase):
    def solve(self, A, B):
        return implementation("synth").synthesize(game(A, B))

    def test_matching_pennies_unique_mixed(self):
        r = self.solve([[1, -1], [-1, 1]], [[-1, 1], [1, -1]])
        self.assertEqual(r["nash"]["cardinality"], 1)
        self.assertEqual(r["nash"]["pure"], [])
        self.assertEqual(r["nash"]["isolated"][0]["x"], ["1/2", "1/2"])
        self.assertEqual(r["ce"]["vertices"], [["1/4"] * 4])

    def test_coordination_three_equilibria_nonconvex(self):
        r = self.solve([[2, 0], [0, 1]], [[2, 0], [0, 1]])
        self.assertEqual(r["nash"]["cardinality"], 3)
        self.assertEqual(r["nash"]["pure"], [[0, 0], [1, 1]])
        self.assertIn(["1/3", "2/3"], [v["x"] for v in r["nash"]["isolated"]])
        self.assertEqual(r["ce"]["dimension"], 3)

    def test_chicken_strict_correlated_welfare_separation(self):
        r = self.solve([[3, 1], [4, 0]], [[3, 4], [1, 0]])
        self.assertEqual(r["welfare"], {"nash_max": "5", "ce_max": "16/3",
                                      "gap": "1/3", "witness": ["1/3", "1/3", "1/3", "0"]})

    def test_zero_game_has_continuum_and_no_isolated_boundary(self):
        r = self.solve([[0, 0], [0, 0]], [[0, 0], [0, 0]])
        self.assertEqual(r["nash"]["cardinality"], "continuum")
        self.assertEqual(r["nash"]["isolated"], [])
        self.assertEqual(max(c["dimension"] for c in r["nash"]["cells"]), 2)
        self.assertEqual(len(r["nash"]["cells"]), 9)
        self.assertEqual(len(r["ce"]["vertices"]), 4)

    def test_segment_collapses_under_nonzero_drag(self):
        zero = self.solve([[0, 0], [0, 0]], [[1, 0], [1, 0]])
        perturbed = self.solve([[F(1, 101), F(1, 101)], [0, 0]], [[1, 0], [1, 0]])
        self.assertEqual(zero["nash"]["cardinality"], "continuum")
        self.assertEqual(max(c["dimension"] for c in zero["nash"]["cells"]), 1)
        self.assertEqual(perturbed["nash"]["pure"], [[0, 0]])
        self.assertEqual(perturbed["nash"]["cardinality"], 1)

    def test_mixed_only_strict_dominance_and_empty_envelope(self):
        r = self.solve([[3, 0], [0, 3], [1, 1]], [[0, 0], [0, 0], [0, 0]])
        self.assertEqual(r["domination"], [{"player": 0, "strategy": 2,
            "weights": ["1/2", "1/2", "0"], "margin": "1/2"}])
        self.assertEqual(r["envelopes"]["row"][2]["vertices"], [])

    def test_three_by_three_zero_sum_uniform(self):
        A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]
        B = [[-x for x in row] for row in A]
        r = self.solve(A, B)
        self.assertEqual(r["nash"]["cardinality"], 1)
        self.assertEqual(r["nash"]["isolated"][0]["x"], ["1/3"] * 3)
        self.assertEqual(r["ce"]["vertices"], [["1/9"] * 9])

    def test_labels_have_no_semantic_effect(self):
        s = implementation("synth")
        original = game([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        renamed = copy.deepcopy(original)
        renamed["id"] = "prisoners_dilemma"
        renamed["players"] = ["\" unmatched", "λ"]
        renamed["strategies"] = [["t", "Σ"], ["null", "<svg>"]]
        a, b = s.synthesize(original), s.synthesize(renamed)
        for field in ("nash", "ce", "envelopes", "domination", "welfare"):
            self.assertEqual(a[field], b[field])

    def test_rational_parser_rejects_float_and_bad_shapes(self):
        s = implementation("synth")
        malformed = game([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        malformed["A"][0][0] = 0.1
        with self.assertRaisesRegex(ValueError, "rational"):
            s.synthesize(malformed)
        malformed = game([[1, 0], [0, 1]], [[1, 0], [0, 1]])
        malformed["B"].pop()
        with self.assertRaises(ValueError):
            s.synthesize(malformed)


class TreeTests(unittest.TestCase):
    def test_one_information_merge_changes_mixed_equilibrium(self):
        s = implementation("synth")
        perfect, merged = s.synthesize(sequential()), s.synthesize(sequential(True))
        self.assertEqual(perfect["spe"]["pure_full"], [[1, 2]])
        self.assertEqual(perfect["spe"]["backward_induction"]["pure_full"], [[1, 2]])
        self.assertEqual(merged["nash"]["cardinality"], 1)
        self.assertEqual(merged["nash"]["isolated"][0]["x"], ["1/3", "2/3"])
        self.assertEqual(merged["nash"]["isolated"][0]["y"], ["3/4", "1/4"])
        self.assertEqual(merged["reduction"]["subgame_roots"], ["root"])
        self.assertTrue(merged["spe"]["all_nash_certified_spe"])

    def test_realization_quotient_retains_unreachable_continuations(self):
        tree = {"kind": "tree", "id": "unreachable", "players": ["p", "q"], "root": "r", "nodes": [
            {"id": "r", "player": 0, "info": "i", "edges": [
                {"action": "out", "to": "a"}, {"action": "in", "to": "s"}]},
            {"id": "s", "player": 0, "info": "j", "edges": [
                {"action": "left", "to": "b"}, {"action": "right", "to": "c"}]},
            {"id": "a", "payoffs": ["1", "0"]}, {"id": "b", "payoffs": ["0", "0"]},
            {"id": "c", "payoffs": ["2", "0"]}]}
        r = implementation("synth").synthesize(tree)
        self.assertEqual(r["reduction"]["classes"], [[[0, 1], [2], [3]], [[0]]])
        self.assertEqual(r["reduction"]["full_to_reduced"], [[0, 0, 1, 2], [0]])
        self.assertEqual(r["normal"]["A"], [["1"], ["0"], ["2"]])
        self.assertEqual(r["spe"]["pure_full"], [[3, 0]])

    def test_equal_payoffs_do_not_merge_distinct_realization_plans(self):
        tree = sequential(True)
        for node in tree["nodes"]:
            if "payoffs" in node:
                node["payoffs"] = ["0", "0"]
        r = implementation("synth").synthesize(tree)
        self.assertEqual(r["reduction"]["classes"], [[[0], [1]], [[0], [1]]])

    def test_chance_payoffs_and_terminal_distributions_are_exact(self):
        tree = {"kind": "tree", "id": "chance", "players": ["p", "q"], "root": "r", "nodes": [
            {"id": "r", "chance": [{"prob": "1/3", "to": "a"}, {"prob": "2/3", "to": "b"}]},
            {"id": "a", "payoffs": ["1", "-1"]}, {"id": "b", "payoffs": ["4", "2"]}]}
        r = implementation("synth").synthesize(tree)
        self.assertEqual(r["normal"]["A"], [["3"]])
        self.assertEqual(r["normal"]["B"], [["1"]])
        self.assertEqual(r["reduction"]["terminal_distributions"], [[["1/3", "2/3"]]])

    def test_backward_induction_keeps_every_tied_continuation(self):
        tree = sequential()
        for node in tree["nodes"]:
            if "payoffs" in node:
                node["payoffs"] = ["0", "0"]
        r = implementation("synth").synthesize(tree)
        self.assertEqual(len(r["spe"]["pure_full"]), 8)
        self.assertEqual(r["spe"]["backward_induction"]["pure_full"], r["spe"]["pure_full"])

    def test_invalid_graph_and_information_partitions_rejected(self):
        s = implementation("synth")
        cases = []
        t = sequential(); t["nodes"][0]["edges"][0]["to"] = "root"; cases.append(t)
        t = sequential(True); t["nodes"][2]["edges"][0]["action"] = "different"; cases.append(t)
        t = sequential(); t["nodes"][1]["info"] = "i0"; t["nodes"][1]["player"] = 0; cases.append(t)
        t = sequential(True); t["nodes"][0]["player"] = 1; cases.append(t)
        for t in cases:
            with self.subTest(tree=t), self.assertRaises(ValueError):
                s.synthesize(t)


if __name__ == "__main__":
    unittest.main()
