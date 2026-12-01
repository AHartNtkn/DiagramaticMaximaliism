"""Exact feasibility, geometric binding, and degeneracy checks for linear search."""

import itertools
import copy
import unittest
from fractions import Fraction

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from linear import discover, discover_faces
from check_linear_part import verify_linear, verify_faces


def claim(a, b, desired="feasible"):
    return {"kind": "linear", "A": a, "b": b,
            "conclusion": {"rel": desired}}


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


class LinearDiscoveryTests(unittest.TestCase):
    def assert_certificate(self, source, result):
        a = [[Fraction(v) for v in row] for row in source["A"]]
        b = list(map(Fraction, source["b"]))
        cert = result["certificate"]
        self.assertEqual(cert["kind"], "linear")
        n = len(a[0]) if a else 0
        columns = [[row[j] for row in a] for j in range(n)]
        geometry = cert["geometry"]
        self.assertEqual([[Fraction(v) for v in row] for row in geometry["rays"]], columns)
        self.assertEqual(list(map(Fraction, geometry["target"])), b)
        if cert["mode"] == "primal":
            x = list(map(Fraction, cert["weights"]))
            self.assertEqual(len(x), n)
            self.assertTrue(all(v >= 0 for v in x))
            self.assertEqual([dot(row, x) for row in a], b)
            actual = "feasible"
        else:
            self.assertEqual(cert["mode"], "dual")
            y = list(map(Fraction, cert["normal"]))
            self.assertEqual(len(y), len(a))
            self.assertTrue(all(dot(y, col) >= 0 for col in columns))
            self.assertLess(dot(y, b), 0)
            actual = "infeasible"
        expected = "proved" if source["conclusion"]["rel"] == actual else "counterexample"
        self.assertEqual(result["status"], expected)
        projection = geometry["projection"]
        matrix = [[Fraction(v) for v in row] for row in projection["map"]]
        self.assertEqual(len(matrix), 2)
        self.assertTrue(all(len(row) == len(a) for row in matrix))
        projected_rays = [[dot(row, ray) for row in matrix] for ray in columns]
        projected_b = [dot(row, b) for row in matrix]
        self.assertEqual(projected_rays, [[Fraction(v) for v in row] for row in projection["rays"]])
        self.assertEqual(projected_b, list(map(Fraction, projection["target"])))
        if cert["mode"] == "dual":
            self.assertEqual(matrix[1], y)
            self.assertTrue(all(ray[1] >= 0 for ray in projected_rays))
            self.assertLess(projected_b[1], 0)
        else:
            strips = geometry["coordinate_sums"]
            self.assertEqual(len(strips), len(a))
            for i, strip in enumerate(strips):
                increments = list(map(Fraction, strip["increments"]))
                endpoints = list(map(Fraction, strip["endpoints"]))
                self.assertEqual(increments, [x[j] * a[i][j] for j in range(n)])
                self.assertEqual(endpoints[0], 0)
                self.assertEqual(len(endpoints), n + 1)
                self.assertEqual([endpoints[j + 1] - endpoints[j] for j in range(n)], increments)
                self.assertEqual(endpoints[-1], b[i])
                self.assertEqual(Fraction(strip["target"]), b[i])
        verify_linear(source, cert, result["status"])

    def test_positive_cone_and_sign_flipped_goal(self):
        for goal in ("feasible", "infeasible"):
            source = claim([[1, 0, 1], [0, 1, 1]], [3, 2], goal)
            self.assert_certificate(source, discover(source))

    def test_separating_line_and_sign_flipped_goal(self):
        for goal in ("feasible", "infeasible"):
            source = claim([[1, 0, 1], [0, 1, 1]], [2, -1], goal)
            self.assert_certificate(source, discover(source))

    def test_xor_nonnegative_venn_measure_is_impossible(self):
        subsets = [1, 2, 4, 3, 5, 6, 7]
        incidence = [[int(bool(s & t)) for t in subsets] for s in subsets]
        source = claim(incidence, [1, 1, 1, 2, 2, 2, 2], "infeasible")
        result = discover(source)
        self.assert_certificate(source, result)
        self.assertEqual(result["certificate"]["mode"], "dual")

    def test_independent_bit_measure_has_nonnegative_atoms(self):
        subsets = [1, 2, 4, 3, 5, 6, 7]
        incidence = [[int(bool(s & t)) for t in subsets] for s in subsets]
        source = claim(incidence, [1, 1, 1, 2, 2, 2, 3])
        result = discover(source)
        self.assert_certificate(source, result)
        self.assertEqual(result["certificate"]["weights"], ["1", "1", "1", "0", "0", "0", "0"])

    def test_redundant_and_inconsistent_equalities(self):
        for a, b in [([[1, 2], [2, 4]], [3, 6]),
                     ([[1, 2], [2, 4]], [3, 7]),
                     ([[0, 0], [0, 0]], [0, 0]),
                     ([[0, 0], [0, 0]], [0, -1]),
                     ([[1, -1], [-1, 1]], [0, 0])]:
            source = claim(a, b)
            self.assert_certificate(source, discover(source))

    def test_negative_rows_and_rational_entries(self):
        source = claim([["-2/3", "1/5"], ["4/3", "-2/5"]], ["-7/15", "14/15"])
        self.assert_certificate(source, discover(source))

    def test_empty_and_no_variable_systems(self):
        for a, b in [([], []), ([[]], [0]), ([[], []], [0, 1])]:
            source = claim(a, b)
            self.assert_certificate(source, discover(source))

    def test_every_small_two_by_two_signed_system_has_checked_alternative(self):
        for entries in itertools.product((-1, 0, 1), repeat=4):
            a = [list(entries[:2]), list(entries[2:])]
            for b in itertools.product((-1, 0, 1), repeat=2):
                source = claim(a, list(b))
                self.assert_certificate(source, discover(source))

    def test_rules_are_necessary_and_search_is_deterministic(self):
        source = claim([[1, 0], [0, 1]], [2, -1], "infeasible")
        self.assertEqual(discover(source), discover(source))
        for rule in ("R_NORMALIZE", "R_DUAL"):
            result = discover(source, disabled=frozenset([rule]))
            self.assertEqual(result["status"], "unknown")
            self.assertIsNone(result["certificate"])
            self.assertIn(rule, result["reason"])

    def test_malformed_claims_do_not_become_certificates(self):
        for source in [claim([[1, 2], [3]], [1, 2]),
                       claim([[1]], []), claim([[True]], [1]),
                       claim([[0.5]], [1]), claim([["1/-2"]], [1]),
                       claim([["١"]], [1]), claim([[1]], [1], "maybe")]:
            with self.assertRaises((ValueError, TypeError)):
                discover(source)

    def test_independent_checker_rejects_forged_geometry_and_outcomes(self):
        positive = claim([[1, 0], [0, 1]], [2, 3])
        negative = claim([[1, 0], [0, 1]], [2, -1], "infeasible")
        for source, edit in [
            (positive, lambda c: c["geometry"]["target"].__setitem__(0, "99")),
            (positive, lambda c: c["geometry"]["rays"][0].__setitem__(0, "99")),
            (positive, lambda c: c["weights"].__setitem__(0, "-2")),
            (positive, lambda c: c["geometry"]["projection"]["target"].__setitem__(0, "99")),
            (negative, lambda c: c.__setitem__("normal", [str(-Fraction(v)) for v in c["normal"]])),
        ]:
            outcome = discover(source)
            forged = copy.deepcopy(outcome["certificate"])
            edit(forged)
            with self.assertRaises(ValueError):
                verify_linear(source, forged, outcome["status"])
        outcome = discover(positive)
        with self.assertRaises(ValueError):
            verify_linear(positive, outcome["certificate"], "counterexample")
        changed = copy.deepcopy(positive)
        changed["b"][0] += 1
        with self.assertRaises(ValueError):
            verify_linear(changed, outcome["certificate"], "proved")

    def test_grid_domino_incidence_fractional_covers(self):
        for removed, expected in [(set(), "feasible"), ({(0, 0), (3, 3)}, "infeasible")]:
            cells = [(x, y) for x in range(4) for y in range(4) if (x, y) not in removed]
            edges = [(a, b) for a, b in itertools.combinations(cells, 2)
                     if abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1]
            incidence = [[int(cell in edge) for edge in edges] for cell in cells]
            source = claim(incidence, [1] * len(cells), expected)
            result = discover(source)
            self.assert_certificate(source, result)
            self.assertEqual(result["status"], "proved")

    def test_every_source_coordinate_has_a_bound_addition_strip(self):
        source = claim([[1, -1], [2, 1], [0, 3]], [1, 5, 3])
        result = discover(source)
        self.assert_certificate(source, result)
        self.assertEqual(result["certificate"]["weights"], ["2", "1"])
        self.assertEqual(result["certificate"]["geometry"]["coordinate_sums"], [
            {"increments": ["2", "-1"], "endpoints": ["0", "2", "1"], "target": "1"},
            {"increments": ["4", "1"], "endpoints": ["0", "4", "5"], "target": "5"},
            {"increments": ["0", "3"], "endpoints": ["0", "0", "3"], "target": "3"},
        ])

    def test_missing_or_forged_addition_strips_are_rejected(self):
        source = claim([[1, -1], [2, 1], [0, 3]], [1, 5, 3])
        result = discover(source)
        edits = [lambda c: c["geometry"].pop("coordinate_sums"),
                 lambda c: c["geometry"]["coordinate_sums"].pop(),
                 lambda c: c["geometry"]["coordinate_sums"][0]["increments"].__setitem__(0, "99"),
                 lambda c: c["geometry"]["coordinate_sums"][0]["endpoints"].__setitem__(0, "1"),
                 lambda c: c["geometry"]["coordinate_sums"][0]["endpoints"].__setitem__(1, "3"),
                 lambda c: c["geometry"]["coordinate_sums"][2].__setitem__("target", "4")]
        for index, edit in enumerate(edits):
            with self.subTest(mutation=index):
                forged = copy.deepcopy(result["certificate"])
                edit(forged)
                with self.assertRaises(ValueError):
                    verify_linear(source, forged, "proved")

    def test_zero_projection_and_changed_display_coordinate_are_rejected(self):
        for source in [claim([[1, 0], [0, 1]], [2, 3]),
                       claim([[1, 0], [0, 1]], [2, -1], "infeasible")]:
            result = discover(source)
            forged = copy.deepcopy(result["certificate"])
            projection = forged["geometry"]["projection"]
            projection["map"][0] = ["0", "0"]
            for point in projection["rays"]:
                point[0] = "0"
            projection["target"][0] = "0"
            if forged["mode"] == "primal":
                projection["map"][1] = ["0", "0"]
                for point in projection["rays"]:
                    point[1] = "0"
                projection["target"][1] = "0"
            with self.assertRaises(ValueError):
                verify_linear(source, forged, "proved")

    def test_equal_planar_images_do_not_erase_a_third_source_equation(self):
        source = claim([[1], [0], [0]], [1, 0, 0])
        result = discover(source)
        self.assert_certificate(source, result)
        geometry = result["certificate"]["geometry"]
        plane_map = [[Fraction(v) for v in row] for row in geometry["projection"]["map"]]
        changed = copy.deepcopy(source)
        changed["b"] = [1, 0, 1]
        self.assertEqual([dot(row, changed["b"]) for row in plane_map],
                         list(map(Fraction, geometry["projection"]["target"])))
        self.assertEqual(geometry["coordinate_sums"][2],
                         {"increments": ["0"], "endpoints": ["0", "0"], "target": "0"})
        forged = copy.deepcopy(result["certificate"])
        forged["geometry"]["target"][2] = "1"
        forged["geometry"]["coordinate_sums"][2]["target"] = "1"
        with self.assertRaises(ValueError):
            verify_linear(changed, forged, "proved")


def face_claim(table, desired="feasible", dimension=2):
    return {"kind": "exposed_faces", "table": table, "dimension": dimension,
            "conclusion": {"rel": desired}}


class ExposedFaceDiscoveryTests(unittest.TestCase):
    def test_singletons_have_rational_exposed_faces(self):
        table = [[int(i == j) for j in range(4)] for i in range(4)]
        for desired in ("feasible", "infeasible"):
            source = face_claim(table, desired)
            result = discover_faces(source)
            self.assertEqual(result["status"], "proved" if desired == "feasible" else "counterexample")
            verify_faces(source, result["certificate"], result["status"])

    def test_constants_and_duplicate_rows_are_bound(self):
        table = [[1, 0, 0, 1], [0, 1, 0, 1], [1, 0, 0, 1]]
        source = face_claim(table)
        result = discover_faces(source)
        verify_faces(source, result["certificate"], result["status"])
        points = result["certificate"]["points"]
        self.assertEqual(points[0], points[2])
        self.assertNotEqual(points[0], points[1])
        for constant_table in ([[0, 1], [0, 1]], [[], []]):
            source = face_claim(constant_table)
            outcome = discover_faces(source)
            verify_faces(source, outcome["certificate"], outcome["status"])

    def test_complement_minor_excludes_every_two_dimensional_layout(self):
        table = [[int(i != j) for j in range(4)] for i in range(4)]
        source = face_claim(table, "infeasible")
        result = discover_faces(source)
        self.assertEqual(result["status"], "proved")
        self.assertEqual(result["certificate"]["dimension_lower_bound"], 3)
        verify_faces(source, result["certificate"], "proved")

    def test_unsearched_face_patterns_and_lower_dimension_remain_unknown(self):
        source = face_claim([[1, 1, 0], [1, 0, 1], [0, 1, 1]])
        self.assertEqual(discover_faces(source)["status"], "unknown")
        source = face_claim([[1, 0, 0], [0, 1, 0], [0, 0, 1]], dimension=1)
        self.assertEqual(discover_faces(source)["status"], "unknown")

    def test_face_rules_are_genuine_dependencies(self):
        singleton = face_claim([[int(i == j) for j in range(4)] for i in range(4)])
        complement = face_claim([[int(i != j) for j in range(4)] for i in range(4)], "infeasible")
        for source, rule in [(singleton, "R_NORMALIZE"), (singleton, "R_LIFT"),
                             (complement, "R_NORMALIZE"), (complement, "R_DUAL")]:
            result = discover_faces(source, disabled=frozenset([rule]))
            self.assertEqual(result["status"], "unknown")
            self.assertIsNone(result["certificate"])

    def test_face_checker_rejects_unbound_slacks_and_false_rank_minors(self):
        source = face_claim([[int(i == j) for j in range(4)] for i in range(4)])
        result = discover_faces(source)
        for edit in [lambda c: c["points"][1].__setitem__(0, "100"),
                     lambda c: c["slacks"][0].__setitem__(0, "1"),
                     lambda c: c["functionals"][0].__setitem__(0, "1")]:
            forged = copy.deepcopy(result["certificate"])
            edit(forged)
            with self.assertRaises(ValueError):
                verify_faces(source, forged, "proved")
        negative = face_claim([[int(i != j) for j in range(4)] for i in range(4)], "infeasible")
        obstruction = discover_faces(negative)["certificate"]
        forged = copy.deepcopy(obstruction)
        forged["columns"][0] = forged["columns"][1]
        with self.assertRaises(ValueError):
            verify_faces(negative, forged, "proved")
        with self.assertRaises(ValueError):
            verify_faces(source, obstruction, "counterexample")


if __name__ == "__main__":
    unittest.main()
