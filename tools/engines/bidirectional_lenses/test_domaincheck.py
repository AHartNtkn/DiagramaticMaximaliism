"""Negative controls for independent mathematical input validation."""

import copy
from fractions import Fraction
import importlib.util
from pathlib import Path
import unittest

import worlds


class DomainCheckTests(unittest.TestCase):
    def validator(self):
        path = Path(__file__).with_name("domain_check.py")
        self.assertTrue(path.exists(), "independent domain validator must exist")
        spec = importlib.util.spec_from_file_location("q73_domain_check", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module.validate_mathematics

    def test_all_seven_declared_worlds_are_verified(self):
        verify = self.validator()
        for world in worlds.build_worlds():
            self.assertTrue(verify(world)["verified"], world["id"])

    def test_forged_permutation_cell_is_rejected(self):
        verify = self.validator()
        world = worlds.build_permutation_world(3)
        world["states"][0]["views"][0]["matrix"][0][0] = 0
        with self.assertRaises(ValueError):
            verify(world)

    def test_missing_reduced_word_is_rejected(self):
        verify = self.validator()
        world = worlds.build_history_world(3)
        world["states"].pop()
        with self.assertRaises(ValueError):
            verify(world)

    def test_forged_feature_observation_is_rejected(self):
        verify = self.validator()
        world = worlds.build_history_world(3)
        world["states"][0]["features"][1]["wire:0"] = 2
        with self.assertRaises(ValueError):
            verify(world)

    def test_wrong_rank_certificate_is_rejected(self):
        verify = self.validator()
        world = worlds.build_graph_world()
        world["mathematics"]["minorOperations"]["base"]["primalRanks"][0][1] = 1
        with self.assertRaises(ValueError):
            verify(world)

    def test_wrong_contraction_is_rejected(self):
        verify = self.validator()
        world = worlds.build_graph_world()
        state = next(s for s in world["states"] if s["id"] == "contract_bridge")
        state["views"][0]["edges"][0][1] = "forged"
        with self.assertRaises(ValueError):
            verify(world)

    def test_wrong_cycle_witness_is_rejected(self):
        verify = self.validator()
        world = worlds.build_graph_world()
        world["states"][0]["views"][2]["cycles"]["loop"] = []
        with self.assertRaises(ValueError):
            verify(world)

    def test_forged_face_or_forbidden_minor_is_rejected(self):
        verify = self.validator()
        world = worlds.build_nonplanar_boundary_world("K5")
        world["mathematics"]["embedding"]["faces"][0].pop()
        with self.assertRaises(ValueError):
            verify(world)
        world = worlds.build_nonplanar_boundary_world("K33")
        world["mathematics"]["witness"]["connectingEdges"].pop()
        with self.assertRaises(ValueError):
            verify(world)

    def test_unknown_kind_does_not_claim_mathematical_validation(self):
        verify = self.validator()
        result = verify({"mathematics": {"kind": "an_unseen_future_system"}})
        self.assertFalse(result["verified"])
        self.assertEqual(result["scope"], "declared-relation-only")

    def test_false_drawing_geometry_is_rejected(self):
        verify = self.validator()
        world = worlds.build_graph_world()
        scene = world["panes"][0]["scenes"][0]
        scene["geometry"] = copy.deepcopy(scene["geometry"])
        vertex = next(iter(scene["geometry"]["vertices"]))
        scene["geometry"]["vertices"][vertex] = ["99", "99"]
        with self.assertRaises(ValueError):
            verify(world)

    def test_svg_path_must_agree_with_checked_rational_route(self):
        verify = self.validator()
        world = worlds.build_graph_world()
        scene = world["panes"][0]["scenes"][0]
        node = next(n for n in scene["nodes"] if n["tag"] == "polyline")
        node["attrs"]["points"] = "0,0 359,279"
        with self.assertRaises(ValueError):
            verify(world)

    def test_svg_rounding_cannot_collapse_a_valid_rational_drawing(self):
        verify = self.validator()
        world = worlds.build_nonplanar_boundary_world("K5")
        scene = copy.deepcopy(world["panes"][0]["scenes"][0])
        world["panes"][0]["scenes"][0] = scene
        geometry = scene["geometry"]
        geometry["vertices"] = {v: [str(Fraction(x) / 1000000000) for x in point]
                                for v, point in geometry["vertices"].items()}
        geometry["edges"] = {e: [[str(Fraction(x) / 1000000000) for x in point] for point in path]
                             for e, path in geometry["edges"].items()}
        scene["projection"] = {"scale": "1", "offset": ["100", "100"]}
        for node in scene["nodes"]:
            if node["tag"] == "polyline":
                count = len(geometry["edges"][node["mark"][5:]])
                node["attrs"]["points"] = " ".join(["100,100"] * count)
            elif node["tag"] == "circle":
                node["attrs"]["cx"] = 100
                node["attrs"]["cy"] = 100
        with self.assertRaises(ValueError):
            verify(world)

    def test_unreduced_native_history_target_is_rejected(self):
        verify = self.validator()
        world = worlds.build_history_world(3)
        world["panes"][0]["targets"].append({"word": [1, 1], "n": 3})
        with self.assertRaises(ValueError):
            verify(world)

    def test_planarity_law_cannot_be_rebound_to_native_graph_grammar(self):
        verify = self.validator()
        world = worlds.build_nonplanar_boundary_world("K5")
        law = next(law for law in world["laws"] if law["id"] == "planarity_for_geometric_dual")
        law["kind"] = "pane_grammar"
        law["pane"] = 0
        del law["panes"]
        with self.assertRaises(ValueError):
            verify(world)

    def test_known_domains_reject_missing_extra_and_wrong_scope_laws(self):
        verify = self.validator()
        declarations = [worlds.build_permutation_world(3), worlds.build_history_world(3),
                        worlds.build_graph_world(), worlds.build_nonplanar_boundary_world("K33")]
        for declaration in declarations:
            missing = copy.deepcopy(declaration)
            missing["laws"].pop()
            with self.subTest(kind=declaration["mathematics"]["kind"], forgery="missing"):
                with self.assertRaises(ValueError):
                    verify(missing)
            extra = copy.deepcopy(declaration)
            extra["laws"].append({"id": "invented_known_domain_law", "kind": "pane_grammar", "pane": 0})
            with self.subTest(kind=declaration["mathematics"]["kind"], forgery="extra"):
                with self.assertRaises(ValueError):
                    verify(extra)
            rebound = copy.deepcopy(declaration)
            law = next(law for law in rebound["laws"] if law["kind"] == "projection_membership")
            law["panes"] = [2] if len(rebound["panes"]) > 2 else [0]
            with self.subTest(kind=declaration["mathematics"]["kind"], forgery="scope"):
                with self.assertRaises(ValueError):
                    verify(rebound)


if __name__ == "__main__":
    unittest.main()
