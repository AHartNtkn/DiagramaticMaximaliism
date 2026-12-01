#!/usr/bin/env python3
"""Unit tests and adversarial rejection tests for the exact incidence kernel."""
import ast
import copy
import json
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parent
SOURCE = (BASE / "incidence_verify_fragment.py").read_text(encoding="utf-8")
NAMESPACE = {}
exec(compile(SOURCE, "incidence_verify_fragment.py", "exec"), NAMESPACE)
VERIFY = NAMESPACE["verify_incidence"]
DATA = json.loads((BASE / "incidence_data.json").read_text(encoding="utf-8"))


class IncidenceTests(unittest.TestCase):
    def fresh(self, index=0):
        return copy.deepcopy(DATA[index])

    def rejects(self, mutate, index=0):
        c = self.fresh(index)
        mutate(c)
        with self.assertRaises((ValueError, TypeError, KeyError)):
            VERIFY(c)

    def test_01_all_valid_certificates(self):
        result = [VERIFY(c) for c in DATA]
        self.assertEqual([c["automorphism_order"] for c in result], [168, 432, 108, 120])
        self.assertEqual([r["intersection_counts"]["unmarked_pair_crossings"] for r in result[0]["realizations"]],
                         [5, 3, 3, 2])
        self.assertEqual([r["euclidean_order"] for r in result[0]["realizations"]], [2, 2, 6, 2])
        self.assertEqual([r["curve_minimum"] for r in result[0]["realizations"]], [1, 1, 1, 1])

    def test_02_incomplete_sg_cover(self):
        self.rejects(lambda c: c["sg_obstruction"]["pair_cover"].pop())

    def test_03_duplicate_sg_pair(self):
        self.rejects(lambda c: c["sg_obstruction"]["pair_cover"].append(c["sg_obstruction"]["pair_cover"][0]))

    def test_04_false_sg_pair_membership(self):
        self.rejects(lambda c: c["sg_obstruction"]["pair_cover"][0].__setitem__(2, "DEF"))

    def test_05_false_noncollinearity(self):
        self.rejects(lambda c: c["sg_obstruction"]["noncollinear"].__setitem__("off", "A"))

    def test_06_coincident_points(self):
        self.rejects(lambda c: c["realizations"][0]["points"].__setitem__("O", ["0", "0"]))

    def test_07_missing_coordinate(self):
        self.rejects(lambda c: c["realizations"][0]["points"].pop("A"))

    def test_08_false_circle_incidence(self):
        self.rejects(lambda c: c["realizations"][0]["primitives"]["DEF"]["equation"].__setitem__(2, "1"))

    def test_09_forged_curved_count(self):
        self.rejects(lambda c: c["realizations"][0].__setitem__("curved_count", 0))

    def test_10_forged_curve_minimum(self):
        self.rejects(lambda c: c["realizations"][0]["curve_minimum"].__setitem__("value", 0))

    def test_11_wrong_finite_field_point(self):
        self.rejects(lambda c: c["finite_model"]["point_coordinates"][0].__setitem__(0, 0))

    def test_12_composite_modulus(self):
        self.rejects(lambda c: c["finite_model"].__setitem__("modulus", 4))

    def test_13_incomplete_automorphism_group(self):
        def mutate(c):
            c["automorphisms"]["permutations"].pop()
            c["automorphisms"]["order"] -= 1
        self.rejects(mutate)

    def test_14_forged_metric_symmetry(self):
        self.rejects(lambda c: c["realizations"][0]["symmetry"].__setitem__("euclidean", c["automorphisms"]))

    def test_15_false_pseudoline_arithmetic(self):
        self.rejects(lambda c: c["pseudoline_obstruction"].__setitem__("edge_count", 22))

    def test_16_unsupported_pseudoline_premise(self):
        def mutate(c):
            c["pseudoline_obstruction"] = {"point_count": 9, "edge_count": 36,
                                           "euler_characteristic": 1, "simple_edge_bound": 24}
        self.rejects(mutate, 1)

    def test_17_wrong_crossing_count(self):
        self.rejects(lambda c: c["realizations"][0]["intersection_counts"].__setitem__("unmarked_pair_crossings", 4))

    def test_18_wrong_quadratic_crossing_count(self):
        self.rejects(lambda c: c["realizations"][2]["intersection_counts"].__setitem__("segment_circle_crossings", 2))

    def test_19_float_coordinate_rejected(self):
        self.rejects(lambda c: c["realizations"][0]["points"]["A"].__setitem__(0, 0.0))

    def test_20_noncanonical_rational_rejected(self):
        self.rejects(lambda c: c["realizations"][0]["points"]["A"].__setitem__(0, "0/2"))

    def test_21_rational_quadratic_radicand_rejected(self):
        self.rejects(lambda c: c["realizations"][2].__setitem__("quadratic_field", 4))

    def test_22_false_quadratic_coordinate(self):
        self.rejects(lambda c: c["realizations"][2]["points"]["B"][0].__setitem__(1, "-2"))

    def test_23_unproved_topological_group_rejected(self):
        def mutate(c):
            r = c["realizations"][1]
            r["symmetry"]["topological"] = {**r["symmetry"]["euclidean"],
                                               "proof": "local_invariants_equal_isometries"}
        self.rejects(mutate)

    def test_24_unknown_keys_rejected(self):
        self.rejects(lambda c: c.__setitem__("trust_me", True))

    def test_25_certificate_with_no_mathematical_claim_rejected(self):
        def mutate(c):
            c["realizations"] = []
        self.rejects(mutate, 2)

    def test_26_segment_that_omits_a_member_rejected(self):
        self.rejects(lambda c: c["realizations"][0]["primitives"]["ABF"].__setitem__("endpoints", ["A", "F"]))

    def test_27_duplicate_block_point_pair_rejected(self):
        self.rejects(lambda c: c["blocks"].append({"id": "extra", "points": ["A", "B"]}))

    def test_28_boolean_count_rejected(self):
        self.rejects(lambda c: c["realizations"][0].__setitem__("curved_count", True))

    def test_29_names_are_not_special_cased(self):
        c = self.fresh()
        points = {p: "renamed_point_" + str(i) for i, p in enumerate(c["points"])}
        blocks = {b["id"]: "renamed_block_" + str(i) for i, b in enumerate(c["blocks"])}
        c["id"] = "arbitrary_subject_identifier"
        c["points"] = [points[p] for p in c["points"]]
        for b in c["blocks"]:
            b["id"], b["points"] = blocks[b["id"]], [points[p] for p in b["points"]]
        for row in c["sg_obstruction"]["pair_cover"]:
            row[:] = [points[row[0]], points[row[1]], blocks[row[2]]]
        w = c["sg_obstruction"]["noncollinear"]
        w["block"], w["on"], w["off"] = blocks[w["block"]], [points[p] for p in w["on"]], points[w["off"]]
        for r in c["realizations"]:
            r["id"] = "renamed_" + r["id"]
            r["points"] = {points[p]: xy for p, xy in r["points"].items()}
            r["noncollinear"] = [points[p] for p in r["noncollinear"]]
            r["primitives"] = {blocks[b]: p for b, p in r["primitives"].items()}
            for primitive in r["primitives"].values():
                if primitive["kind"] == "segment":
                    primitive["endpoints"] = [points[p] for p in primitive["endpoints"]]
        self.assertEqual(VERIFY(c)["automorphism_order"], 168)

    def test_30_quadratic_field_arithmetic_and_order(self):
        E = NAMESPACE["inc_Quadratic"]
        a = E(0, 1, 3)
        self.assertTrue(1 < a < 2)
        self.assertEqual(a * a, 3)
        self.assertEqual((1 + a) / (1 + a), 1)
        self.assertEqual((1 + a) * (1 - a), -2)
        self.assertEqual(hash(E(2, 0, 3)), hash(2))
        self.assertTrue(E(-2, 1, 3) < 0)

    def test_31_quadratic_roots_include_endpoints_once(self):
        F = NAMESPACE["inc_Fraction"]
        roots = NAMESPACE["inc_roots_in_unit_interval"]
        self.assertEqual(roots(F(1), F(-1), F(0)), (2, 0))
        self.assertEqual(roots(F(1), F(-1), F(1, 4)), (0, 1))
        self.assertEqual(roots(F(1), F(-1), F(1, 8)), (2, 0))
        self.assertEqual(roots(F(1), F(1), F(-1, 2)), (1, 0))
        self.assertEqual(roots(F(1), F(-4), F(1)), (1, 0))
        self.assertEqual(roots(F(1), F(0), F(1)), (0, 0))
        self.assertEqual(roots(F(1), F(0), F(0)), (0, 1))

    def test_32_circle_circle_crossing_tangency_and_disjointness(self):
        F = NAMESPACE["inc_Fraction"]
        count = NAMESPACE["inc_intersections"]
        def circles(second):
            return count([], [("circle", tuple(map(F, (0, 0, -1)))),
                              ("circle", tuple(map(F, second)))], [frozenset(), frozenset()])
        self.assertEqual(circles((-2, 0, 0))["circle_circle_crossings"], 2)
        self.assertEqual(circles((-4, 0, 3))["circle_circle_tangencies"], 1)
        self.assertEqual(circles((0, 0, -4))["unmarked_pair_crossings"], 0)

    def test_33_checker_has_no_float_literals(self):
        self.assertFalse(any(isinstance(node, ast.Constant) and type(node.value) is float
                             for node in ast.walk(ast.parse(SOURCE))))

    def test_34_isolated_checker_has_no_sibling_dependencies(self):
        tail = '\nimport json, sys\ndata=json.load(open(sys.argv[1], encoding="utf-8"))\nprint(json.dumps([verify_incidence(c) for c in data], sort_keys=True))\n'
        with tempfile.TemporaryDirectory(prefix="q63_incidence_isolated_") as directory:
            path = Path(directory)
            (path / "checker.py").write_text(SOURCE + tail, encoding="utf-8")
            (path / "data.json").write_text(json.dumps(DATA), encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(path / "checker.py"), str(path / "data.json")],
                                    cwd=path, text=True, capture_output=True, check=True)
            self.assertEqual(len(json.loads(result.stdout)), 4)


    def test_35_no_accidental_collinear_triples(self):
        for c in DATA:
            for r in c["realizations"]:
                coords = {p: tuple(NAMESPACE["inc_coordinate"](value, r.get("quadratic_field")) for value in xy)
                          for p, xy in r["points"].items()}
                actual = {frozenset(t) for t in itertools.combinations(c["points"], 3)
                          if NAMESPACE["inc_det"](*(coords[p] for p in t)) == 0}
                expected = {frozenset(b["points"]) for b in c["blocks"]
                            if r["primitives"][b["id"]]["kind"] == "segment"}
                self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)
