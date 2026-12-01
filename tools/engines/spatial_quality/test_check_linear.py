"""Independent linear proof-checker regressions and tamper controls."""
from copy import deepcopy
import importlib
import importlib.util
import unittest


def handwritten_example():
    model = {"variables": ["x", "y"], "center": [2, 2], "radius": [1, 1],
             "site_forms": [{"id": "x", "coefficients": [1, 0], "constant": 1},
                            {"id": "y", "coefficients": [0, 1], "constant": -2}],
             "query_rows": [[1, -1]]}
    proof = {
        "schema": "q58-linear-cost/1", "model": "exact_scalar_observations_on_open_box",
        "readable": True, "cost": 2, "selected_indices": [0, 1], "selected_sites": ["x", "y"],
        "query_rank": 1,
        "upper_bound": {"center_readings": ["3", "0"], "query_combinations": [["1", "-1"]],
                        "decision_rule": "Subtract center_readings from the selected exact scalar readings; "
                                         "multiply by query_combinations; answer true exactly when every result is zero."},
        "subset_ranks": [
            {"indices": [], "rank_sites": 0, "rank_augmented": 1, "spans_query": False},
            {"indices": [0], "rank_sites": 1, "rank_augmented": 2, "spans_query": False},
            {"indices": [1], "rank_sites": 1, "rank_augmented": 2, "spans_query": False},
            {"indices": [0, 1], "rank_sites": 2, "rank_augmented": 2, "spans_query": True},
        ],
        "lower_bound_witnesses": [
            {"indices": [], "direction": ["1", "0"], "scale": "1/2", "point": ["5/2", "2"],
             "query_values": ["1/2"], "site_values": []},
            {"indices": [0], "direction": ["0", "1"], "scale": "1/2", "point": ["2", "5/2"],
             "query_values": ["-1/2"], "site_values": ["3"]},
            {"indices": [1], "direction": ["1", "0"], "scale": "1/2", "point": ["5/2", "2"],
             "query_values": ["1/2"], "site_values": ["0"]},
        ],
    }
    return model, proof


class LinearCheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec("check_linear"), "independent linear checker is missing")
        self.check = importlib.import_module("check_linear").check_linear_cost

    def test_accepts_hand_calculated_proof_without_using_optimizer(self):
        model, proof = handwritten_example()
        checked = self.check(model, proof)
        self.assertEqual(checked["linear_subsets"], 4)
        self.assertEqual(checked["linear_lower_witnesses"], 3)

    def test_rejects_fabricated_rank_and_missing_or_duplicate_subsets(self):
        model, original = handwritten_example()
        altered = deepcopy(original)
        altered["subset_ranks"][1]["rank_augmented"] = 1
        with self.assertRaises(ValueError):
            self.check(model, altered)
        altered = deepcopy(original)
        altered["subset_ranks"].pop()
        with self.assertRaises(ValueError):
            self.check(model, altered)
        altered = deepcopy(original)
        altered["subset_ranks"][1] = deepcopy(altered["subset_ranks"][0])
        with self.assertRaises(ValueError):
            self.check(model, altered)

    def test_rejects_wrong_reconstruction_coefficient_or_center_reading(self):
        model, original = handwritten_example()
        for field, value in (("query_combinations", [["1", "1"]]), ("center_readings", ["2", "0"])):
            altered = deepcopy(original)
            altered["upper_bound"][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.check(model, altered)

    def test_rejects_lower_witness_that_changes_a_queried_scalar(self):
        model, altered = handwritten_example()
        altered["lower_bound_witnesses"][1] = {
            "indices": [0], "direction": ["1", "0"], "scale": "1/2", "point": ["5/2", "2"],
            "query_values": ["1/2"], "site_values": ["7/2"],
        }
        with self.assertRaises(ValueError):
            self.check(model, altered)

    def test_rejects_boundary_point_and_same_answer_and_missing_witness(self):
        model, original = handwritten_example()
        altered = deepcopy(original)
        altered["lower_bound_witnesses"][0].update(scale="1", point=["3", "2"], query_values=["1"])
        with self.assertRaises(ValueError):
            self.check(model, altered)
        altered = deepcopy(original)
        altered["lower_bound_witnesses"][0].update(direction=["1", "1"], point=["5/2", "5/2"], query_values=["0"])
        with self.assertRaises(ValueError):
            self.check(model, altered)
        altered = deepcopy(original)
        altered["lower_bound_witnesses"].pop()
        with self.assertRaises(ValueError):
            self.check(model, altered)

    def test_rejects_false_cost_or_malformed_exact_values(self):
        model, original = handwritten_example()
        for field, value in (("cost", 1), ("cost", True), ("query_rank", 2), ("readable", False)):
            altered = deepcopy(original)
            altered[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                self.check(model, altered)
        altered = deepcopy(original)
        altered["lower_bound_witnesses"][0]["scale"] = "__import__('os').getcwd()"
        with self.assertRaises(ValueError):
            self.check(model, altered)

    def test_accepts_optimizer_constant_and_unreadable_edge_cases(self):
        from linear import analyze_linear
        model, _ = handwritten_example()
        model["query_rows"] = []
        self.check(model, analyze_linear(model))
        model, _ = handwritten_example()
        model["site_forms"] = model["site_forms"][:1]
        checked = self.check(model, analyze_linear(model))
        self.assertEqual(checked["linear_subsets"], 2)
        self.assertEqual(checked["linear_lower_witnesses"], 2)
        model = {"variables": [], "center": [], "radius": [],
                 "site_forms": [], "query_rows": [[]]}
        self.check(model, analyze_linear(model))

    def test_scene_wrapper_verifies_geometric_cost_and_affine_singularity(self):
        from linear_scene import analyze_linear_scene
        checker = importlib.import_module("check_linear").check_linear
        spec = {
            "mode": "linear", "name": "two heights", "variables": ["a", "b"],
            "center": [0, 0], "radius": ["1/4", "1/4"], "query_rows": [[1, -1]],
            "points": {"left": [[-1, 0, 0], [0, 1, 0]],
                       "right": [[1, 0, 0], [0, 0, 1]]},
            "site_selectors": [{"id": "a", "kind": "coordinate", "point": "left", "axis": 1},
                               {"id": "b", "kind": "coordinate", "point": "right", "axis": 1}],
            "reflection": {"id": "symmetry", "matrix": [[-1, 0], [0, 1]],
                           "points": ["left", "right"], "permutation": {"left": "right", "right": "left"}},
        }
        report = analyze_linear_scene(spec)
        checker(spec, report)
        self.assertEqual(report["parallel_cost"], 1)
        self.assertEqual(report["sequential"]["cost"], 2)
        for change in ("parallel", "universal", "codimension", "counterexample"):
            altered = deepcopy(report)
            if change == "parallel":
                altered["parallel_cost"] = 0
            elif change == "universal":
                altered["cue_report"][0]["universal"] = True
            elif change == "codimension":
                altered["gesture_report"]["singularity_strata"][0]["codimension"] = 0
            else:
                altered["cue_report"][0]["false_instance"] = [0, 0]
            with self.subTest(change=change), self.assertRaises(ValueError):
                checker(spec, altered)


if __name__ == "__main__":
    unittest.main()
