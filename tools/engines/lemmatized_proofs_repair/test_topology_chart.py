"""Mathematical examples and exact-arithmetic properties for two engine slices."""
import copy
from fractions import Fraction
import unittest

if __package__:
    from .topology_engine import solve_topology
    from .chart_engine import solve_chart
    from .checker_topology_chart import check_topology, check_chart
    from .topology_chart_probes import PROBES, periodic_triangle_complex
else:
    from topology_engine import solve_topology
    from chart_engine import solve_chart
    from checker_topology_chart import check_topology, check_chart
    from topology_chart_probes import PROBES, periodic_triangle_complex


class TopologyTests(unittest.TestCase):
    def test_disk_boundary_chain_ranks(self):
        spec = PROBES["08_homology_inclusion_obstruction"]
        result = solve_topology(spec)
        check_topology(spec, result)
        certificate = result["certificates"][0]
        self.assertEqual(certificate["boundary_ranks_X"], [0, 2, 1, 0])
        self.assertEqual(certificate["boundary_ranks_K"], [0, 2, 0, 0])
        self.assertEqual(certificate["inclusion_ranks"], [1, 0, 0])
        self.assertEqual(certificate["obstructed_degrees"], [1])

    def test_cup_obstruction_survives_homology_injection(self):
        for period in (3, 4):
            triangles, loops = periodic_triangle_complex(period)
            spec = {"kind": "topology", "simplices": triangles, "subcomplex": loops}
            result = solve_topology(spec)
            check_topology(spec, result)
            homology = result["certificates"][0]
            self.assertEqual(homology["betti_X"], [1, 2, 1])
            self.assertEqual(homology["betti_K"], [1, 2, 0])
            self.assertEqual(homology["inclusion_ranks"], [1, 2, 0])
            self.assertEqual(homology["obstructed_degrees"], [])
            self.assertEqual(result["certificates"][1]["rule"], "unique_lift_cup_obstruction")
            self.assertEqual(result["conclusion"], "NO_CONTINUOUS_RETRACTION")

    def test_block_products_and_optimal_dimensions(self):
        for dimensions, betti in (([2, 2], [1, 2, 1]), ([2, 3], [1, 1, 1, 1]),
                                  ([3, 3], [1, 0, 2, 0, 1]), ([2, 2, 2], [1, 3, 3, 1])):
            spec = {"kind": "topology", "blocks": dimensions}
            result = solve_topology(spec)
            check_topology(spec, result)
            certificate = result["certificates"][0]
            self.assertEqual(certificate["target_betti"], betti)
            self.assertEqual(certificate["minimum_cut_dimension"], sum(dimensions) - min(dimensions))
            self.assertEqual(certificate["maximum_cut_codimension"], min(dimensions))
            self.assertEqual(len(certificate["cut_strata"]), 3 ** len(dimensions) - 2 ** len(dimensions))
            self.assertEqual(max(s["dimension"] for s in certificate["cut_strata"]),
                             certificate["minimum_cut_dimension"])

    def test_absence_of_obstruction_is_not_existence_claim(self):
        spec = PROBES["09_topology_inconclusive_control"]
        result = solve_topology(spec)
        check_topology(spec, result)
        self.assertEqual(result["status"], "INCONCLUSIVE")

    def test_coordinate_names_do_not_select_a_topology(self):
        spec = copy.deepcopy(PROBES["06_block_product_topology"])
        before = solve_topology(spec)
        spec["variables"] = ["alpha", "beta", "gamma", "delta"]
        self.assertEqual(before, solve_topology(spec))

    def test_topology_budget_and_invalid_dimensions(self):
        self.assertEqual(solve_topology({"blocks": [2, 2, 2], "budget": 8})["status"], "INCONCLUSIVE")
        self.assertEqual(solve_topology({"blocks": [2, True]})["status"], "INVALID_INPUT")
        self.assertEqual(solve_topology({"simplices": [[0, 1]], "subcomplex": [[1, 2]]})["status"],
                         "INVALID_INPUT")


class ChartTests(unittest.TestCase):
    def test_oblique_wall_side_separation(self):
        spec = PROBES["05_oblique_affine_grid"]
        result = solve_chart(spec)
        check_chart(spec, result)
        self.assertEqual(result["conclusion"], "STRICT_AFFINE_SEPARATION")
        self.assertEqual(result["point_quadratic_values"], ["1/8", "5/4"])
        chart = result["candidates"][0]
        self.assertEqual(chart["matrix"], [["1/2", "-1/2"], ["0", "1/2"]])
        self.assertEqual(chart["cells"], [[1, 1], [0, 1]])
        self.assertEqual(chart["grid_margin"], "1/8")
        self.assertEqual(chart["viewport_margin"], "1/2")
        self.assertEqual(chart["conorm_inf"], "1/4")
        self.assertEqual(result["frontier_indices"], [0])

    def test_generic_rational_shears_and_translations(self):
        for shear in map(Fraction, ("1", "3/2", "2", "5")):
            center = [Fraction(3), Fraction(-2)]
            offsets = [[(shear + 1) / 4, Fraction(1, 4)], [shear - Fraction(1, 2), Fraction(1)]]
            spec = {"kind": "chart", "variables": ["renamed_a", "renamed_b"],
                    "matrix": [["1", str(-shear)], [str(-shear), str(1 + shear * shear)]],
                    "center": list(map(str, center)), "half_widths": [1, 1], "steps": [1, 1],
                    "points": [[str(value + origin) for value, origin in zip(point, center)]
                               for point in offsets], "labels": [0, 1]}
            result = solve_chart(spec)
            check_chart(spec, result)
            self.assertEqual(result["conclusion"], "STRICT_AFFINE_SEPARATION")
            self.assertEqual(result["point_quadratic_values"], ["1/8", "5/4"])
            self.assertTrue(any(candidate["grid_margin"] == "1/8" for candidate in result["candidates"]))

    def test_coordinate_renaming_invariance(self):
        spec = copy.deepcopy(PROBES["05_oblique_affine_grid"])
        before = solve_chart(spec)
        spec["variables"] = ["first_new_coordinate", "second_new_coordinate"]
        self.assertEqual(before, solve_chart(spec))

    def test_positive_diagonal_family_can_also_succeed(self):
        spec = copy.deepcopy(PROBES["05_oblique_affine_grid"])
        spec["points"] = [["-1/4", "1/4"], ["1/4", "1/4"]]
        result = solve_chart(spec)
        check_chart(spec, result)
        self.assertEqual(result["diagonal_status"], "CERTIFIED")
        self.assertEqual(result["conclusion"], "AFFINE_GRID_CHART_FOUND")

    def test_no_chart_search_result_is_called_a_universal_obstruction(self):
        spec = copy.deepcopy(PROBES["05_oblique_affine_grid"])
        spec["points"] = [["1/4", "1/4"], ["1/2", "1/2"]]
        result = solve_chart(spec)
        check_chart(spec, result)
        self.assertEqual(result["diagonal_status"], "OBSTRUCTED")
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["candidates"], [])

    def test_noncentral_grid_family_is_not_overclaimed(self):
        spec = copy.deepcopy(PROBES["05_oblique_affine_grid"])
        spec["steps"] = ["2/3", "2/3"]
        result = solve_chart(spec)
        check_chart(spec, result)
        self.assertEqual(result["diagonal_status"], "INCONCLUSIVE")

    def test_float_input_is_rejected(self):
        spec = copy.deepcopy(PROBES["05_oblique_affine_grid"])
        spec["matrix"][0][0] = 1.0
        self.assertEqual(solve_chart(spec)["status"], "INVALID_INPUT")


if __name__ == "__main__":
    unittest.main()
