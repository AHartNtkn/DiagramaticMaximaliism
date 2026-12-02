"""Exact endpoint, witness, repair, and viewport regression tests."""

from fractions import Fraction as F
import importlib
import itertools
import json
import random
import unittest


def box(lo, hi, lc=None, hc=None):
    result = {"lo": list(map(str, lo)), "hi": list(map(str, hi))}
    if lc is not None:
        result["lo_closed"] = lc
    if hc is not None:
        result["hi_closed"] = hc
    return result


def point(*coordinates):
    return box(coordinates, coordinates)


def member(point_value, raw):
    lc = raw.get("lo_closed", [True] * len(raw["lo"]))
    hc = raw.get("hi_closed", [True] * len(raw["hi"]))
    return all((F(a) < F(x) < F(b)) or
               (F(x) == F(a) and left and (F(a) < F(b) or right)) or
               (F(x) == F(b) and right and (F(a) < F(b) or left))
               for x, a, b, left, right in
               zip(point_value, raw["lo"], raw["hi"], lc, hc))


class GeometryTests(unittest.TestCase):
    def setUp(self):
        try:
            self.geometry = importlib.import_module("geometry")
        except ModuleNotFoundError:
            self.geometry = None
        self.assertIsNotNone(self.geometry, "geometry implementation is required")

    def audit(self, positive=None, negative=None, cue=None, epsilon="0", metric="linf", **extra):
        return self.geometry.audit_geometry({
            "positive": positive or [], "negative": negative or [],
            "cue": cue or [], "epsilon": epsilon, "metric": metric, **extra,
        })

    def candidate(self, result, name):
        return next(c for c in result["repairs"]["candidates"] if c["id"] == name)

    def test_zero_distance_open_boundary_is_sound_and_fragile(self):
        result = self.audit([point(0)], [box([0], [1], [False])], [point(0)], "0")
        warrant = result["cue_warrant"]
        self.assertTrue(warrant["sound_zero"])
        self.assertTrue(warrant["epsilon_safe"])
        self.assertTrue(warrant["fragile"])
        self.assertEqual(warrant["threshold"], {"value": "0", "attained": False, "endpoint_safe": True})
        cert = warrant["fragility_certificate"]
        self.assertEqual(cert["limit"], ["0"])
        self.assertEqual(cert["power"], 1)
        self.assertGreater(F(cert["anchor_distance"]), 0)

    def test_arbitrarily_small_positive_tolerance_has_member_witness(self):
        raw_neg = box([0], [1], [False])
        result = self.audit([point(0)], [raw_neg], [point(0)], "1/1000000")
        witness = result["cue_warrant"]["violation"]
        self.assertFalse(result["cue_warrant"]["epsilon_safe"])
        self.assertTrue(member(witness["negative_point"], raw_neg))
        self.assertEqual(witness["cue_point"], ["0"])
        self.assertLessEqual(F(witness["distance"]), F(1, 1000000))

    def test_closed_gap_endpoint_is_unsafe(self):
        result = self.audit([point(0)], [box([1], [2])], [point(0)], "1")
        self.assertEqual(result["cue_warrant"]["threshold"], {"value": "1", "attained": True, "endpoint_safe": False})
        self.assertFalse(result["cue_warrant"]["epsilon_safe"])
        self.assertEqual(result["cue_warrant"]["violation"]["negative_point"], ["1"])

    def test_open_gap_endpoint_is_safe(self):
        result = self.audit([point(0)], [box([1], [2], [False])], [point(0)], "1")
        self.assertEqual(result["cue_warrant"]["threshold"], {"value": "1", "attained": False, "endpoint_safe": True})
        self.assertTrue(result["cue_warrant"]["epsilon_safe"])

    def test_linf_only_maximal_gap_axes_control_attainment(self):
        negative = box([2, 0], [3, 1], [True, False])
        result = self.audit([point(0, 0)], [negative], [point(0, 0)], "2")
        self.assertTrue(result["cue_warrant"]["threshold"]["attained"])
        witness = result["cue_warrant"]["violation"]
        self.assertEqual(witness["distance"], "2")
        self.assertTrue(member(witness["negative_point"], negative))

    def test_squared_l2_requires_every_coordinate_minimum(self):
        negative = box([2, 0], [3, 1], [True, False])
        result = self.audit([point(0, 0)], [negative], [point(0, 0)], "4", "l2_squared")
        self.assertEqual(result["cue_warrant"]["threshold"], {"value": "4", "attained": False, "endpoint_safe": True})
        self.assertTrue(result["cue_warrant"]["epsilon_safe"])

    def test_multidimensional_squared_l2_uses_squared_radius(self):
        result = self.audit([point(0, 0)], [point(3, 4)], [point(0, 0)], "25", "l2_squared")
        self.assertEqual(result["cue_warrant"]["threshold"]["value"], "25")
        self.assertEqual(result["cue_warrant"]["violation"]["distance"], "25")
        self.assertFalse(result["cue_warrant"]["epsilon_safe"])

    def test_union_attainment_is_existential_across_minimizers(self):
        result = self.audit([point(0)], [box([1], [2], [False]), point(-1)], [point(0)], "1")
        self.assertTrue(result["cue_warrant"]["threshold"]["attained"])
        self.assertEqual(result["cue_warrant"]["violation"]["negative_index"], 1)

    def test_empty_sets_have_unbounded_safe_tolerance(self):
        result = self.audit(negative=[point(0)], epsilon="100")
        self.assertEqual(result["cue_warrant"]["threshold"], {"value": "infinity", "attained": False, "endpoint_safe": True})
        self.assertTrue(result["cue_warrant"]["epsilon_safe"])
        self.assertFalse(result["cue_warrant"]["fragile"])
        self.assertTrue(result["binary_decoder"]["possible"])
        self.assertEqual(self.audit()["dimension"], 0)

    def test_opposite_truth_labels_report_actual_intersection(self):
        result = self.audit([box([0], [2])], [box([1], [3])], [point(1)], "0")
        ambiguity = result["semantic_ambiguity"]
        self.assertIsNotNone(ambiguity)
        self.assertTrue(member(ambiguity["point"], box([0], [2])))
        self.assertTrue(member(ambiguity["point"], box([1], [3])))
        self.assertFalse(result["binary_decoder"]["possible"])
        self.assertFalse(result["cue_warrant"]["sound_zero"])

    def test_binary_closed_neighborhood_touching_has_midpoint_obstruction(self):
        result = self.audit([point(0)], [point(2)], [point(0)], "1")
        self.assertFalse(result["binary_decoder"]["possible"])
        obstruction = result["binary_decoder"]["obstruction"]
        self.assertEqual(obstruction["observation"], ["1"])
        self.assertEqual(obstruction["positive_noise"], "1")
        self.assertEqual(obstruction["negative_noise"], "1")

    def test_binary_unattained_neighborhood_contact_is_separable(self):
        result = self.audit([point(0)], [box([2], [3], [False])], [point(0)], "1")
        self.assertTrue(result["binary_decoder"]["possible"])
        self.assertIsNone(result["binary_decoder"]["obstruction"])

    def test_squared_l2_binary_uses_fourfold_squared_radius(self):
        result = self.audit([point(0, 0)], [point(3, 4)], [point(0, 0)], "25/4", "l2_squared")
        self.assertFalse(result["binary_decoder"]["possible"])
        obstruction = result["binary_decoder"]["obstruction"]
        self.assertEqual(obstruction["observation"], ["3/2", "2"])
        self.assertEqual(obstruction["positive_noise"], "25/4")

    def test_erosion_removes_closed_forbidden_endpoint(self):
        result = self.audit([box([0], [1])], [point(2)], [box([0], [2])], "1")
        erosion = self.candidate(result, "erosion")
        self.assertTrue(erosion["safe"])
        self.assertEqual(erosion["region"], [box([0], [1], [True], [False])])
        self.assertEqual(erosion["objectives"]["information_coverage"], 0)

    def test_erosion_preserves_open_forbidden_endpoint(self):
        result = self.audit([box([0], [1])], [box([2], [3], [False])], [box([0], [2])], "1")
        erosion = self.candidate(result, "erosion")
        self.assertEqual(erosion["region"], [box([0], [1], [True], [True])])
        self.assertTrue(erosion["safe"])
        self.assertEqual(erosion["objectives"]["information_coverage"], 1)

    def test_union_difference_retains_lower_dimensional_faces(self):
        source = box([0, 0], [1, 1])
        removed = box([0, 0], [1, 1], [False, False], [False, False])
        result = self.audit([source], [removed], [source], "0")
        region = self.candidate(result, "erosion")["region"]
        self.assertTrue(any(member([0, F(1, 2)], b) for b in region))
        self.assertTrue(any(member([1, F(1, 2)], b) for b in region))
        self.assertFalse(any(member([F(1, 2), F(1, 2)], b) for b in region))

    def test_uncertainty_counts_entire_nominal_records(self):
        result = self.audit([point(0), point(10)], [point(1), point(20)], [point(0), point(10)], "2")
        band = self.candidate(result, "uncertainty")
        self.assertTrue(band["safe"])
        self.assertEqual(band["certified_records"], {"positive": [1], "negative": [1]})
        self.assertEqual(band["objectives"]["information_coverage"], 2)

    def test_fixed_closed_viewport_has_attained_exact_scale_bound(self):
        result = self.audit([point(0)], [point(2)], [point(0)], "1", viewport=box([0], [6]))
        bound = result["repairs"]["scale_bound"]
        self.assertEqual(bound["value"], "3")
        self.assertTrue(bound["attained"])
        self.assertEqual(bound["translation_at_bound"], ["0"])
        transformed = [c for c in result["repairs"]["candidates"]
                       if c["transform"]["scale"] == "3" and c["kind"] == "cue"]
        self.assertEqual(len(transformed), 1)
        self.assertTrue(transformed[0]["safe"])
        self.assertEqual(transformed[0]["margin"]["value"], "6")

    def test_open_viewport_reports_supremum_without_false_maximum(self):
        result = self.audit([point(0)], [point(2)], [point(0)], "0", viewport=box([0], [6], [False], [False]))
        bound = result["repairs"]["scale_bound"]
        self.assertEqual(bound["value"], "3")
        self.assertFalse(bound["attained"])
        self.assertIsNone(bound["translation_at_bound"])
        self.assertIn("3/2", result["repairs"]["candidate_scales"])

    def test_open_source_can_attain_open_viewport_bound(self):
        source = box([0], [2], [False], [False])
        result = self.audit([source], [], [source], "0", viewport=box([0], [6], [False], [False]))
        self.assertEqual(result["repairs"]["scale_bound"]["value"], "3")
        self.assertTrue(result["repairs"]["scale_bound"]["attained"])

    def test_degenerate_viewport_can_forbid_every_positive_scale(self):
        result = self.audit([point(0)], [point(2)], [point(0)], "0", viewport=point(1))
        bound = result["repairs"]["scale_bound"]
        self.assertEqual(bound["value"], "0")
        self.assertFalse(bound["attained"])
        self.assertTrue(bound["family_empty"])
        self.assertEqual(result["repairs"]["pareto_ids"], [])

    def test_rescaling_preserves_zero_separation_fragility(self):
        result = self.audit([point(0)], [box([0], [1], [False])], [point(0)], "1/100", viewport=box([0], [100]), scales=["2", "17"])
        for candidate in result["repairs"]["candidates"]:
            if candidate["kind"] == "cue":
                self.assertEqual(candidate["margin"]["value"], "0")
                self.assertFalse(candidate["safe"])

    def test_pareto_frontier_uses_feasibility_and_declared_objectives(self):
        result = self.audit([point(0)], [point(4)], [point(0)], "1", scales=["1", "2"])
        candidates = result["repairs"]["candidates"]
        eligible = [c for c in candidates if c["feasible"]]
        expected = []
        for c in eligible:
            x = c["objectives"]
            dominated = any(
                d["objectives"]["information_coverage"] >= x["information_coverage"] and
                d["objectives"]["complexity"] <= x["complexity"] and
                (d["objectives"]["information_coverage"] > x["information_coverage"] or
                 d["objectives"]["complexity"] < x["complexity"])
                for d in eligible)
            if not dominated:
                expected.append(c["id"])
        self.assertEqual(result["repairs"]["pareto_ids"], expected)

    def test_rejects_floating_input_and_malformed_intervals(self):
        for raw in [
            {"metric": "linf", "epsilon": 0.1},
            {"metric": "linf", "epsilon": "-1"},
            {"metric": "linf", "cue": [box([0], [0], [False])]},
            {"metric": "linf", "cue": [point(0)], "negative": [point(1, 2)]},
            {"metric": "l2", "epsilon": "1"},
        ]:
            with self.subTest(raw=raw):
                with self.assertRaises((ValueError, TypeError)):
                    self.geometry.audit_geometry(raw)

    def test_unknown_keys_do_not_silently_drop_geometric_constraints(self):
        for raw in [
            {"epsilon": "1", "preserve_cue": True},
            {"cue": [{"lo": ["0"], "hi": ["1"], "open": True}]},
        ]:
            with self.subTest(raw=raw):
                with self.assertRaises(ValueError):
                    self.geometry.audit_geometry(raw)

    def test_rational_grammar_excludes_decimal_and_scientific_strings(self):
        for value in ["0.5", "1e-2", " 1/2 "]:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    self.audit(epsilon=value)
        self.assertEqual(self.geometry.rational("-1/-2"), F(1, 2))

    def test_viewport_diameter_certifies_impossibility_for_every_layout(self):
        result = self.audit([point(0)], [point(2)], [point(0)], "1", viewport=box([0], [2]))
        obstruction = result["binary_decoder"]["any_layout_viewport_obstruction"]
        self.assertEqual(obstruction["diameter_bound"], "2")
        self.assertEqual(obstruction["radius_factor"], "2")
        self.assertEqual(obstruction["resolution_bound"], "2")

    def test_squared_viewport_bound_uses_sum_of_squared_widths(self):
        result = self.audit([point(0, 0)], [point(1, 1)], [point(0, 0)], "25/4", "l2_squared", viewport=box([0, 0], [3, 4], [False, False], [False, False]))
        obstruction = result["binary_decoder"]["any_layout_viewport_obstruction"]
        self.assertEqual(obstruction["diameter_bound"], "25")
        self.assertEqual(obstruction["radius_factor"], "4")
        self.assertEqual(obstruction["resolution_bound"], "25")

    def test_viewport_obstruction_requires_both_labels_and_small_diameter(self):
        one_label = self.audit([point(0)], [], [point(0)], "1", viewport=box([0], [2]))
        wide = self.audit([point(0)], [point(2)], [point(0)], "1", viewport=box([0], [3]))
        self.assertIsNone(one_label["binary_decoder"]["any_layout_viewport_obstruction"])
        self.assertIsNone(wide["binary_decoder"]["any_layout_viewport_obstruction"])

    def test_json_output_has_no_floats_and_witnesses_survive_serialization(self):
        result = self.audit([point(0, 0)], [box([0, 0], [1, 1], [False, False])], [point(0, 0)], "1/10", "l2_squared")
        self.assertEqual(json.loads(json.dumps(result)), result)
        def check(value):
            self.assertNotIsInstance(value, float)
            if isinstance(value, dict):
                for item in value.values():
                    check(item)
            elif isinstance(value, list):
                for item in value:
                    check(item)
        check(result)

    def test_exact_erosion_agrees_with_independent_grid_membership(self):
        rng = random.Random(114)
        coordinates = [F(n, 2) for n in range(-4, 9)]
        source = box([-2, -2], [4, 4])
        for _ in range(12):
            a, b = sorted(rng.sample(range(-2, 5), 2))
            c, d = sorted(rng.sample(range(-2, 5), 2))
            lc = [bool(rng.randrange(2)), bool(rng.randrange(2))]
            hc = [bool(rng.randrange(2)), bool(rng.randrange(2))]
            neg = box([a, c], [b, d], lc, hc)
            result = self.audit([], [neg], [source], "1/2")
            region = self.candidate(result, "erosion")["region"]
            expanded = box([F(a) - F(1, 2), F(c) - F(1, 2)],
                           [F(b) + F(1, 2), F(d) + F(1, 2)], lc, hc)
            for p in itertools.product(coordinates, repeat=2):
                expected = member(p, source) and not member(p, expanded)
                self.assertEqual(any(member(p, item) for item in region), expected)


if __name__ == "__main__":
    unittest.main()
