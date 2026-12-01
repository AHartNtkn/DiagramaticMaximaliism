"""Exact scalar-observation regressions, with independent witness checks."""
from fractions import Fraction
import importlib
import importlib.util
from itertools import combinations
import json
import unittest


def dot(a, b):
    return sum((Fraction(x) * Fraction(y) for x, y in zip(a, b)), Fraction(0))


def example(include_differences=True):
    sites = [
        {"id": "a0", "coefficients": [1, 0, 0, 0], "constant": "2/3"},
        {"id": "b0", "coefficients": [0, 1, 0, 0], "constant": 0},
        {"id": "a1", "coefficients": [0, 0, 1, 0], "constant": 0},
        {"id": "b1", "coefficients": [0, 0, 0, 1], "constant": "-7/4"},
    ]
    if include_differences:
        sites.extend([
            {"id": "d0", "coefficients": [1, -1, 0, 0], "constant": 5},
            {"id": "d1", "coefficients": [0, 0, 1, -1], "constant": "1/9"},
        ])
    return {
        "variables": ["a0", "b0", "a1", "b1"],
        "center": [1, 1, 2, 2],
        "radius": ["1/100", "1/50", "1/200", "1/20"],
        "site_forms": sites,
        "query_rows": [[1, -1, 0, 0], [0, 0, 1, -1]],
    }


class LinearTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec("linear"), "linear optimizer is missing")
        self.analyze = importlib.import_module("linear").analyze_linear

    def verify_report(self, spec, report):
        sites = spec["site_forms"]
        center = list(map(Fraction, spec["center"]))
        radius = list(map(Fraction, spec["radius"]))
        rows = spec["query_rows"]
        m = len(sites)
        expected_subsets = {
            subset for k in range(m + 1) for subset in combinations(range(m), k)
        }
        self.assertEqual({tuple(r["indices"]) for r in report["subset_ranks"]}, expected_subsets)
        self.assertEqual(len(report["subset_ranks"]), 2 ** m)
        if report["readable"]:
            selected = report["selected_indices"]
            self.assertEqual(len(selected), report["cost"])
            self.assertEqual(report["selected_sites"], [sites[i]["id"] for i in selected])
            upper = report["upper_bound"]
            self.assertEqual(len(upper["query_combinations"]), len(rows))
            for a, weights in zip(rows, upper["query_combinations"]):
                self.assertEqual(len(weights), len(selected))
                recovered = [sum((Fraction(w) * Fraction(sites[i]["coefficients"][j])
                                  for w, i in zip(weights, selected)), Fraction(0))
                             for j in range(len(center))]
                self.assertEqual(recovered, list(map(Fraction, a)))
            readings = [dot(sites[i]["coefficients"], center) + Fraction(sites[i].get("constant", 0))
                        for i in selected]
            self.assertEqual(list(map(Fraction, upper["center_readings"])), readings)
            lower_subsets = {s for s in expected_subsets if len(s) < report["cost"]}
        else:
            self.assertIsNone(report["cost"])
            self.assertIsNone(report["upper_bound"])
            lower_subsets = expected_subsets
        witnesses = report["lower_bound_witnesses"]
        self.assertEqual({tuple(w["indices"]) for w in witnesses}, lower_subsets)
        self.assertEqual(len(witnesses), len(lower_subsets))
        for witness in witnesses:
            direction = list(map(Fraction, witness["direction"]))
            scale = Fraction(witness["scale"])
            point = list(map(Fraction, witness["point"]))
            self.assertGreater(scale, 0)
            self.assertEqual(point, [a + scale * v for a, v in zip(center, direction)])
            self.assertTrue(all(abs(a - b) < r for a, b, r in zip(point, center, radius)))
            deltas = [a - b for a, b in zip(point, center)]
            values = [dot(row, deltas) for row in rows]
            self.assertEqual(list(map(Fraction, witness["query_values"])), values)
            self.assertTrue(any(values))
            self.assertTrue(any(dot(row, direction) for row in rows))
            observed = []
            for j in witness["indices"]:
                self.assertEqual(dot(sites[j]["coefficients"], direction), 0)
                value = dot(sites[j]["coefficients"], point) + Fraction(sites[j].get("constant", 0))
                self.assertEqual(value, dot(sites[j]["coefficients"], center)
                                 + Fraction(sites[j].get("constant", 0)))
                observed.append(value)
            self.assertEqual(list(map(Fraction, witness["site_values"])), observed)
        json.dumps(report, allow_nan=False)

    def test_difference_sites_cost_two_and_proofs_cover_every_smaller_subset(self):
        spec = example()
        report = self.analyze(spec)
        self.assertTrue(report["readable"])
        self.assertEqual(report["cost"], 2)
        self.assertEqual(report["selected_sites"], ["d0", "d1"])
        self.assertEqual(report["query_rank"], 2)
        self.verify_report(spec, report)

    def test_raw_coordinates_require_four_exact_reads(self):
        spec = example(False)
        report = self.analyze(spec)
        self.assertEqual(report["cost"], 4)
        self.assertEqual(len(report["lower_bound_witnesses"]), 15)
        self.verify_report(spec, report)

    def test_inadequate_sites_have_same_readings_at_opposite_answer_points(self):
        spec = example(False)
        spec["site_forms"] = [spec["site_forms"][0], spec["site_forms"][2]]
        report = self.analyze(spec)
        self.assertFalse(report["readable"])
        self.assertEqual(len(report["lower_bound_witnesses"]), 4)
        self.verify_report(spec, report)

    def test_constant_query_requires_zero_reads(self):
        spec = example(False)
        spec["query_rows"] = [[0, 0, 0, 0], [0, 0, 0, 0]]
        report = self.analyze(spec)
        self.assertEqual(report["cost"], 0)
        self.assertEqual(report["selected_sites"], [])
        self.assertEqual(report["lower_bound_witnesses"], [])
        self.verify_report(spec, report)
        spec["query_rows"] = []
        self.verify_report(spec, self.analyze(spec))

    def test_dependent_query_rows_and_fractional_site_combinations(self):
        spec = example()
        spec["query_rows"] = [["1/2", "-1/2", 0, 0], [0, 0, 3, -3],
                              ["1/2", "-1/2", 3, -3]]
        report = self.analyze(spec)
        self.assertEqual(report["cost"], 2)
        self.assertEqual(report["query_rank"], 2)
        self.verify_report(spec, report)

    def test_zero_dimensional_domain_and_constant_sites(self):
        spec = {"variables": [], "center": [], "radius": [],
                "site_forms": [{"id": "constant", "coefficients": [], "constant": "3/7"}],
                "query_rows": [[]]}
        report = self.analyze(spec)
        self.assertEqual(report["cost"], 0)
        self.verify_report(spec, report)

    def test_rejects_invalid_open_box_and_malformed_linear_forms(self):
        spec = example()
        for changes in ({"radius": [0, 1, 1, 1]}, {"center": [1]},
                        {"query_rows": [[1, 0]]}, {"radius": ["1/0", 1, 1, 1]},
                        {"variables": ["a", "a", "c", "d"]}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                self.analyze({**spec, **changes})


if __name__ == "__main__":
    unittest.main()
