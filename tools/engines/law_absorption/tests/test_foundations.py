"""Independent literal and exhaustive controls for foundations_code.py.

Run: python3 -m unittest discover -s work -p test_foundations.py -v
"""

import itertools as f_itertools
import importlib.util as f_importlib_util
import os as f_os
import unittest as f_unittest
from fractions import Fraction as f_Fraction
from pathlib import Path as f_Path

f_test_directory = f_Path(__file__).resolve().parent
f_override_path = f_os.environ.get("Q67_VERIFIER_PATH")
f_module_path = (f_Path(f_override_path) if f_override_path else
                 f_test_directory / "foundations_code.py"
                 if (f_test_directory / "foundations_code.py").is_file() else
                 f_test_directory.parent / "Q67-verifier.py")
f_module_spec = f_importlib_util.spec_from_file_location("q67_foundations_under_test", f_module_path)
if f_module_spec is None or f_module_spec.loader is None:
    raise ImportError("Cannot load the Q67 verifier from " + str(f_module_path))
f_subject = f_importlib_util.module_from_spec(f_module_spec)
f_module_spec.loader.exec_module(f_subject)


class f_FoundationsTests(f_unittest.TestCase):
    def f_test_affine_chain_dimensions_arrows_and_certificates(self):
        spec = f_subject.f_cases()[0]
        result = f_subject.f_analyze(spec)
        self.assertEqual(result["affine_dimensions"], [1, 1, 2])
        self.assertEqual(result["minimum_dimension"], 1)
        self.assertEqual(result["global_initial_dimension"], 2)
        self.assertEqual(result["incomparable_minimum_pairs"], [[0, 1]])
        self.assertEqual(result["affine_arrows"],
                         [[True, False, False], [False, True, False], [True, True, True]])
        for source_index, row in enumerate(result["affine_map_coefficients"]):
            for target_index, coefficients in enumerate(row):
                if coefficients is None:
                    continue
                for source, target in zip(spec["placements"][source_index],
                                          spec["placements"][target_index]):
                    image = [sum(f_Fraction(a) * f_Fraction(b)
                                 for a, b in zip(coordinate, [1] + source))
                             for coordinate in coefficients]
                    self.assertEqual(image, target)

    def f_test_affine_chain_mutation_changes_incomparability(self):
        spec = f_subject.f_cases()[0]
        spec["placements"][1] = [[0], [1], [2]]
        spec["expected"] = {"incomparable_minimum_pairs": [[0, 1]]}
        result = f_subject.f_analyze(spec)
        self.assertEqual(result["incomparable_minimum_pairs"], [])
        self.assertTrue(result["affine_arrows"][0][1])
        self.assertTrue(result["affine_arrows"][1][0])
        self.assertNotEqual(result["incomparable_minimum_pairs"],
                            spec["expected"]["incomparable_minimum_pairs"])

    def f_test_xor_homomorphisms_minima_and_all_native_comparisons(self):
        result = f_subject.f_analyze(f_subject.f_cases()[1])
        self.assertEqual(result["functions_exhausted"], 16)
        self.assertEqual(result["homomorphism_count"], 4)
        self.assertEqual(result["informative_homomorphisms"],
                         [[0, 0, 1, 1], [0, 1, 0, 1], [0, 1, 1, 0]])
        self.assertEqual(result["minimum_coordinates"], 2)
        self.assertEqual(result["minimum_families"], [[0, 1], [0, 2], [1, 2]])
        self.assertEqual(result["initial_coordinates"], 3)
        self.assertEqual(result["initial_presentation_indices"], [3])
        self.assertEqual(result["coordinate_arrow_counts"],
                         [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [1, 1, 1, 1]])
        self.assertEqual(result["coordinate_maps_exhausted"], 114)
        self.assertEqual(result["evaluation_image_size"], 4)
        self.assertEqual(result["full_product_size"], 8)
        self.assertEqual(set(map(tuple, result["evaluation_image"])),
                         {(0, 0, 0), (0, 1, 1), (1, 0, 1), (1, 1, 0)})
        for family in result["minimum_families"]:
            signatures = [tuple(result["informative_homomorphisms"][h][state]
                                for h in family) for state in range(4)]
            self.assertEqual(set(signatures), set(f_itertools.product((0, 1), repeat=2)))

    def f_test_every_three_package_profile_family(self):
        laws = ["a", "b", "c"]
        for family_mask in range(1 << 7):
            profiles_as_masks = [mask for mask in range(1, 8)
                                 if family_mask & (1 << (mask - 1))]
            profiles = [[laws[i] for i in range(3) if mask & (1 << i)]
                        for mask in profiles_as_masks]
            total = 0
            for mask in profiles_as_masks:
                total |= mask
            if total != 7:
                expected = None
            elif 7 in profiles_as_masks:
                expected = 1
            elif any(first | second == 7
                     for first, second in f_itertools.combinations(profiles_as_masks, 2)):
                expected = 2
            else:
                expected = 3
            result = f_subject.f_analyze({"kind": "pane_cover", "laws": laws, "profiles": profiles})
            self.assertEqual(result["minimum_panes"], expected, family_mask)
            self.assertEqual(result["transversal_number"], expected, family_mask)
            self.assertEqual(result["forbidden_hypergraph_chromatic_number"], expected, family_mask)

    def f_test_cycle_cover_and_exact_synchronization(self):
        result = f_subject.f_analyze(f_subject.f_cases()[2])
        self.assertEqual(result["minimum_panes"], 3)
        self.assertEqual(result["synchronization"]["independent_product_states"], 27)
        self.assertEqual(result["synchronization"]["synchronized_states"],
                         [[0, 1, 2], [1, 2, 0], [2, 0, 1]])
        self.assertEqual(result["minimal_forbidden_law_sets"],
                         [["a", "b"], ["a", "e"], ["b", "c"], ["c", "d"], ["d", "e"]])
        spec = f_subject.f_cases()[2]
        spec["profiles"].append(spec["laws"][:])
        self.assertEqual(f_subject.f_analyze(spec)["minimum_panes"], 1)

    def f_test_affine_mean_rigidity_coefficients_and_split(self):
        for dimension in range(1, 5):
            result = f_subject.f_analyze({"kind": "affine_mean_split",
                                          "affine_dimension": dimension,
                                          "states": [1, 4]})
            self.assertEqual(result["coefficient_unknowns"], 2 * dimension * dimension + dimension)
            self.assertEqual(result["coefficient_constraint_rank"], result["coefficient_unknowns"])
            expected = [["1/2" if i == j else "0" for j in range(dimension)]
                        for i in range(dimension)]
            self.assertEqual(result["left_matrix"], expected)
            self.assertEqual(result["right_matrix"], expected)
            self.assertEqual(result["constant"], ["0"] * dimension)
            self.assertEqual(result["arithmetic_mean"], "5/2")
            self.assertEqual(result["geometric_mean"], "2")
            self.assertEqual(result["squared_mean_gap"], "9/4")
            self.assertTrue(result["supplied_pair_is_obstruction"])
            self.assertEqual(result["synchronized_graph_midpoint"], ["1", "5/2"])
            self.assertEqual(result["exp_of_midpoint_log_coordinate"], "2")
            self.assertFalse(result["synchronized_graph_midpoint_is_legal"])
        equal = f_subject.f_analyze({"kind": "affine_mean_split", "states": [4, 4]})
        self.assertFalse(equal["supplied_pair_is_obstruction"])
        self.assertEqual(equal["squared_mean_gap"], "0")

    def f_test_translation_metric_scaling_and_link(self):
        result = f_subject.f_analyze(f_subject.f_cases()[5])
        self.assertEqual(result["states"], ["1", "2", "4"])
        self.assertEqual(result["group_forced_second_displacement_norm"], "2")
        self.assertEqual(result["metric_required_second_displacement_norm"], "3")
        for first, second, decoded in result["exact_power_synchronization_checks"]:
            self.assertEqual(f_Fraction(decoded), f_Fraction(2) ** first * f_Fraction(2) ** second)
        small = f_subject.f_analyze({"kind": "translation_metric_split", "base": "1/2"})
        self.assertEqual(small["group_forced_second_displacement_norm"], "1")
        self.assertEqual(small["metric_required_second_displacement_norm"], "3/4")

    def f_test_order_dimension_standard_example_and_mutation(self):
        spec = f_subject.f_cases()[6]
        result = f_subject.f_analyze(spec)
        self.assertEqual(result["linear_extension_count"], 48)
        self.assertEqual(result["minimum_dimension"], 3)
        self.assertEqual(result["candidate_families_examined_by_size"][:2], [48, 1128])
        for first in range(6):
            for second in range(6):
                intended = first == second or (first < 3 <= second and first != second - 3)
                native = all(left <= right for left, right in
                             zip(result["rank_coordinates"][first], result["rank_coordinates"][second]))
                self.assertEqual(native, intended)
        spec["strict_edges"].extend([[0, 3], [1, 4], [2, 5]])
        self.assertEqual(f_subject.f_analyze(spec)["minimum_dimension"], 2)

    def f_test_order_controls_and_empty_cover(self):
        circle = f_subject.f_analyze({"kind": "order_dimension", "states": 4,
                                     "strict_edges": [[0, 2], [0, 3], [1, 2], [1, 3]]})
        self.assertEqual(circle["linear_extension_count"], 4)
        self.assertEqual(circle["minimum_dimension"], 2)
        chain = f_subject.f_analyze({"kind": "order_dimension", "states": 3,
                                    "strict_edges": [[0, 1], [1, 2]]})
        self.assertEqual(chain["linear_extension_count"], 1)
        self.assertEqual(chain["minimum_dimension"], 1)
        antichain = f_subject.f_analyze({"kind": "order_dimension", "states": 3})
        self.assertEqual(antichain["linear_extension_count"], 6)
        self.assertEqual(antichain["minimum_dimension"], 2)
        empty = f_subject.f_analyze({"kind": "pane_cover", "laws": [], "profiles": []})
        self.assertEqual(empty["minimum_panes"], 0)

    def f_test_singleton_order_uses_zero_geometric_coordinates(self):
        result = f_subject.f_analyze({"kind": "order_dimension", "states": 1})
        self.assertEqual(result["minimum_dimension"], 0)
        self.assertEqual(result["minimum_realizer"], [])
        self.assertEqual(result["rank_coordinates"], [[]])
        self.assertTrue(result["exact_order_reflection"])
        self.assertEqual(result["native_comparisons_checked"], 1)
        self.assertEqual(result["positive_coordinate_order_dimension"], 1)

    def f_test_invalid_native_certificates_are_rejected(self):
        cases = [
            {"kind": "affine_chain", "placements": [[[0], [0], [1]]]},
            {"kind": "affine_chain", "placements": [[[0], [2], [1]]]},
            {"kind": "affine_chain", "placements": [[[0.0], [1], [2]]]},
            {"kind": "xor_coordinates", "rank": 2, "surjective_coordinates": False},
            {"kind": "pane_cover", "laws": ["a"], "profiles": [["b"]]},
            {"kind": "pane_cover", "laws": ["a"], "profiles": [["a"]], "decoders": [[0, 0]]},
            {"kind": "pane_cover", "laws": ["a"], "profiles": [["a"]], "decoders": [[False, True]]},
            {"kind": "order_dimension", "states": 2, "strict_edges": [[0, 1], [1, 0]]},
            {"kind": "translation_metric_split", "base": 1},
            {"kind": "translation_metric_split", "metric_scale": 0},
            {"kind": "affine_mean_split", "states": [0, 4]},
            {"kind": "forged_unrecognized_native_medium"},
        ]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                f_subject.f_analyze(case)


# Standard unittest discovery recognizes these aliases; all source definitions
# retain the f_ namespace used by the independently assembled verifier.
for f_name, f_method in list(vars(f_FoundationsTests).items()):
    if f_name.startswith("f_test_"):
        setattr(f_FoundationsTests, "test_" + f_name[len("f_test_"):], f_method)


if __name__ == "__main__":
    f_unittest.main()
