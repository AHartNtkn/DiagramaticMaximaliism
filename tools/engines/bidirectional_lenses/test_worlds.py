"""Mathematical world regressions; pure stdlib and explicit small domains."""

import importlib.util
import itertools
import json
from pathlib import Path
import unittest


WORLD_FILE = Path(__file__).with_name("worlds.py")


class WorldTests(unittest.TestCase):
    def module(self):
        self.assertTrue(WORLD_FILE.exists(), "the declarative world encoder must exist")
        spec = importlib.util.spec_from_file_location("q73_worlds", WORLD_FILE)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module

    def test_permutation_views_are_bijections_for_s3_and_s4(self):
        w = self.module()
        for n, count in ((3, 6), (4, 24)):
            world = w.build_permutation_world(n)
            self.assertEqual(len(world["states"]), count)
            for pane in range(3):
                semantic = [json.dumps(s["views"][pane], sort_keys=True) for s in world["states"]]
                self.assertEqual(len(set(semantic)), count)
            for state in world["states"]:
                matrix, wiring, cycles = state["views"]
                p = tuple(wiring["permutation"])
                self.assertEqual(w.matrix_to_permutation(matrix["matrix"]), p)
                self.assertEqual(w.cycles_to_permutation(cycles["cycles"], n), p)

    def test_permutation_interventions_are_all_single_transpositions(self):
        w = self.module()
        world = w.build_permutation_world(4)
        states = {s["id"]: s for s in world["states"]}
        self.assertEqual(len(world["interventions"]), 24 * 6 * 3)
        for edit in world["interventions"]:
            a, b = states[edit["from"]], states[edit["to"]]
            changed = {m for m in a["features"][edit["pane"]]
                       if a["features"][edit["pane"]][m] != b["features"][edit["pane"]][m]}
            self.assertEqual(len(changed), 4 if edit["pane"] == 0 else 2)
        group = world["group"]
        self.assertEqual(len(group), 24)
        transitions = {(e["pane"], e["from"], e["to"]) for e in world["interventions"]}
        for action in group:
            for pane, source, target in transitions:
                self.assertIn((pane, action["stateAction"][source], action["stateAction"][target]), transitions)

    def test_reduced_histories_have_unequal_fibers_and_exact_lengths(self):
        w = self.module()
        for n in (3, 4):
            world = w.build_history_world(n)
            fibers = {}
            for state in world["states"]:
                word = state["views"][0]["word"]
                p = tuple(state["views"][1]["permutation"])
                self.assertEqual(w.evaluate_word(word, n), p)
                self.assertEqual(len(word), sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n)))
                fibers.setdefault(p, []).append(state)
            self.assertEqual(len(fibers[tuple(range(n))]), 1)
            self.assertGreater(len(fibers[tuple(reversed(range(n)))]), 1)
        self.assertEqual(len(w.build_history_world(3)["states"]), 7)

    def test_s3_empty_to_longest_has_stabilizer_obstruction(self):
        w = self.module()
        world = w.build_history_world(3)
        empty = next(s for s in world["states"] if s["views"][0]["word"] == [])
        fiber = [s for s in world["states"] if s["views"][1]["permutation"] == [2, 1, 0]]
        involution = next(g for g in world["group"] if g["id"] == "diagram_reversal")
        self.assertEqual(involution["stateAction"][empty["id"]], empty["id"])
        self.assertEqual({tuple(s["views"][0]["word"]) for s in fiber}, {(1, 2, 1), (2, 1, 2)})
        self.assertTrue(all(involution["stateAction"][s["id"]] != s["id"] for s in fiber))

    def test_planar_rotation_dual_and_double_dual_have_equal_matroids(self):
        w = self.module()
        graph = w.example_plane_graph()
        embedding = w.find_planar_embedding(graph)
        self.assertTrue(w.check_embedding(graph, embedding))
        self.assertEqual(len(graph["vertices"]) - len(graph["edges"]) + len(embedding["faces"]), 2)
        dual = w.geometric_dual(graph, embedding)
        dual_embedding = w.find_planar_embedding(dual)
        self.assertTrue(w.check_embedding(dual, dual_embedding))
        edge_ids = [e[0] for e in graph["edges"]]
        for subset in w.subsets(edge_ids):
            expected = len(subset) + w.graph_rank(graph, set(edge_ids) - set(subset)) - w.graph_rank(graph)
            self.assertEqual(w.graph_rank(dual, subset), expected)

    def test_minor_rank_duality_includes_bridge_and_loop(self):
        w = self.module()
        graph = w.example_plane_graph()
        dual = w.geometric_dual(graph, w.find_planar_embedding(graph))
        ground = {e[0] for e in graph["edges"]}
        for edge in sorted(ground):
            for operation in ("delete", "contract"):
                deleted, contracted = ([edge], []) if operation == "delete" else ([], [edge])
                primal_minor = w.graph_minor(graph, deleted, contracted)
                dual_minor = w.graph_minor(dual, contracted, deleted)
                active = ground - {edge}
                for subset in w.subsets(active):
                    expected = len(subset) + w.graph_rank(primal_minor, active - set(subset)) - w.graph_rank(primal_minor)
                    self.assertEqual(w.graph_rank(dual_minor, subset), expected, (edge, operation, subset))
        self.assertEqual(w.fundamental_data(graph)["cuts"]["bridge"], ["bridge"])
        self.assertEqual(w.fundamental_data(graph)["cycles"]["loop"], ["loop"])

    def test_fundamental_cut_cycle_duality_is_exact(self):
        w = self.module()
        graph = w.example_plane_graph()
        dual = w.geometric_dual(graph, w.find_planar_embedding(graph))
        data = w.fundamental_data(graph)
        complement = sorted({e[0] for e in graph["edges"]} - set(data["forest"]))
        dual_data = w.fundamental_data(dual, complement)
        self.assertEqual(data["cycles"], dual_data["cuts"])
        self.assertEqual(data["cuts"], dual_data["cycles"])
        for cycle in data["cycles"].values():
            for cut in data["cuts"].values():
                self.assertEqual(len(set(cycle) & set(cut)) % 2, 0)

    def test_forbidden_completions_have_checked_minor_witnesses(self):
        w = self.module()
        for name in ("K5", "K33"):
            graph = w.forbidden_graph(name)
            removed = graph["edges"][-1][0]
            planar = w.graph_minor(graph, [removed], [])
            self.assertTrue(w.check_embedding(planar, w.find_planar_embedding(planar)))
            result = w.validate_planarity(graph)
            self.assertEqual(result["status"], "nonplanar")
            self.assertTrue(w.check_nonplanarity_witness(graph, result["witness"]))
            self.assertIsNone(w.find_planar_embedding(graph))
            forged = json.loads(json.dumps(result["witness"]))
            forged["connectingEdges"].pop()
            self.assertFalse(w.check_nonplanarity_witness(graph, forged))

    def test_subdivision_is_certified_by_connected_branch_sets(self):
        w = self.module()
        graph = w.forbidden_graph("K33")
        edge, u, v = graph["edges"].pop()
        graph["vertices"].append("s")
        graph["edges"].extend([[edge + "a", u, "s"], [edge + "b", "s", v]])
        result = w.validate_planarity(graph)
        self.assertEqual(result["status"], "nonplanar")
        self.assertTrue(w.check_nonplanarity_witness(graph, result["witness"]))
        self.assertTrue(any(len(branch) > 1 for branch in result["witness"]["branchSets"]))

    def test_disconnected_embedding_and_isolated_vertex_are_validated(self):
        w = self.module()
        graph = {"vertices": ["a", "b", "c"], "edges": [["x", "a", "b"]]}
        result = w.validate_planarity(graph)
        self.assertEqual(result["status"], "planar")
        self.assertTrue(w.check_embedding(graph, result["embedding"]))
        dual = w.geometric_dual(graph, result["embedding"])
        self.assertEqual(len(dual["vertices"]), 1)
        self.assertEqual(dual["edges"][0][1], dual["edges"][0][2])

    def test_graph_world_declares_exact_finite_domain_and_semantic_features(self):
        w = self.module()
        world = w.build_graph_world()
        self.assertEqual(len(world["states"]), 15)
        for state in world["states"]:
            primal, dual, witnesses = state["views"]
            active = {e[0] for e in primal["edges"]}
            self.assertEqual(active, {e[0] for e in dual["edges"]})
            self.assertEqual(witnesses["cycles"], w.fundamental_data(primal)["cycles"])
            for pane in range(len(world["panes"])):
                self.assertEqual(set(state["features"][pane]), set(world["panes"][pane]["marks"]))
        self.assertNotIn("dependencies", world)

    def test_ambient_nonplanar_target_is_absent_from_coupled_states(self):
        w = self.module()
        for kind in ("K5", "K33"):
            world = w.build_nonplanar_boundary_world(kind)
            self.assertEqual(len(world["states"]), 1)
            self.assertEqual(len(world["panes"][0]["targets"]), 2)
            bad = world["diagnostics"][0]
            self.assertNotEqual(bad["target"], world["states"][0]["views"][0])
            self.assertTrue(w.check_nonplanarity_witness(bad["target"], bad["witness"]))

    def test_graph_scenes_have_checked_nonintersecting_rational_routes(self):
        w = self.module()
        self.assertTrue(hasattr(w, "check_drawing_geometry"), "exact plane-drawing verifier must exist")
        for world in [w.build_graph_world(), w.build_nonplanar_boundary_world("K5"), w.build_nonplanar_boundary_world("K33")]:
            for pane in world["panes"][:2]:
                self.assertEqual(len(pane["scenes"]), len(pane["targets"]))
                for target, scene in zip(pane["targets"], pane["scenes"]):
                    if scene is not None:
                        self.assertTrue(w.check_drawing_geometry(target, scene["geometry"]))
                        self.assertTrue(all(node["tag"] in {"line", "rect", "circle", "path", "text", "polygon", "polyline"}
                                            for node in scene["nodes"]))
                        self.assertTrue({node["mark"] for node in scene["nodes"] if "mark" in node} <= set(pane["marks"]))

    def test_plane_drawing_verifier_rejects_a_crossing(self):
        w = self.module()
        self.assertTrue(hasattr(w, "check_drawing_geometry"), "exact plane-drawing verifier must exist")
        graph = {"vertices": ["a", "b", "c", "d"], "edges": [["x", "a", "b"], ["y", "c", "d"]]}
        geometry = {"vertices": {"a": ["0", "0"], "b": ["2", "2"], "c": ["0", "2"], "d": ["2", "0"]},
                    "edges": {"x": [["0", "0"], ["2", "2"]], "y": [["0", "2"], ["2", "0"]]}}
        self.assertFalse(w.check_drawing_geometry(graph, geometry))

    def test_edge_observations_use_quotient_vertex_identity_not_display_renumbering(self):
        w = self.module()
        world = w.build_graph_world()
        states = {s["id"]: s for s in world["states"]}
        expected = {"endpoints": [["2"], ["4"]], "status": "present"}
        self.assertEqual(states["base"]["features"][0]["edge:bridge"], expected)
        self.assertEqual(states["contract_a"]["features"][0]["edge:bridge"], expected)

    def test_named_laws_separate_native_grammars_and_coupling_guards(self):
        w = self.module()
        import engine
        boundary = {law["id"]: law for law in engine.compile_world(w.build_nonplanar_boundary_world("K5"))["law_ledger"]}
        self.assertIn("planarity_for_geometric_dual", boundary)
        self.assertEqual([p["raw_tier"] for p in boundary["planarity_for_geometric_dual"]["panes"]], ["E", "A", "A"])
        self.assertEqual([p["raw_tier"] for p in boundary["abstract_graph_grammar"]["panes"]], ["A", "A", "A"])
        permutation = {law["id"]: law for law in engine.compile_world(w.build_permutation_world(3))["law_ledger"]}
        self.assertEqual([p["violations"] for p in permutation["matrix_wire_consistency"]["panes"]], [30, 30, 0])
        self.assertEqual([p["violations"] for p in permutation["wire_cycle_consistency"]["panes"]], [0, 30, 30])


if __name__ == "__main__":
    unittest.main()
