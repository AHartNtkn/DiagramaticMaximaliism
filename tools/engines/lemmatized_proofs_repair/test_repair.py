"""Exact behavioral and coordinate-invariance tests for repair synthesis."""
import copy
from fractions import Fraction as Q
import unittest

try:
    from . import repair_engine as engine
    from . import repair_probes as probes
    from .algebra import field_from_data, from_data
    from .checker_repair import check_convex, check_curve
except ImportError:
    import repair_engine as engine
    import repair_probes as probes
    from algebra import field_from_data, from_data
    from checker_repair import check_convex, check_curve


class RepairTests(unittest.TestCase):
    def certified(self, spec):
        result = engine.solve(copy.deepcopy(spec))
        self.assertEqual(result["status"], "CERTIFIED", result)
        (check_convex if spec["kind"] == "convex_repair" else check_curve)(spec, result)
        return result["certificate"]

    def test_every_positive_probe(self):
        for name, spec in probes.PROBES.items():
            if name == "degree_five_control":
                continue
            with self.subTest(name=name):
                self.certified(spec)

    def test_convex_exact_factors_and_margins(self):
        for spec in (probes.LENS, probes.CLIPPED_OBLIQUE, probes.ALGEBRAIC_INTERSECTION):
            cert = self.certified(spec)
            field = field_from_data(cert["field"]) if "field" in cert else None
            read = (lambda x: from_data(field, x)) if field else Q
            c = list(map(read, cert["center"]))
            radius = Q(cert["inradius"]["radius"])
            self.assertGreater(radius, 0)
            for item, residual in zip(cert["constraints"], cert["inradius"]["residuals"]):
                a = [list(map(read, row)) for row in item["quadratic"]]
                b = list(map(read, item["linear"]))
                l = [list(map(read, row)) for row in item["ldl"]["lower"]]
                d = list(map(read, item["ldl"]["diagonal"]))
                n = len(c)
                for i in range(n):
                    self.assertGreaterEqual(d[i], 0)
                    for j in range(n):
                        self.assertEqual(a[i][j], sum(l[i][k] * d[k] * l[j][k] for k in range(n)))
                slack = -(sum(c[i] * a[i][j] * c[j] for i in range(n) for j in range(n))
                          + sum(b[i] * c[i] for i in range(n)) + read(item["constant"]))
                self.assertEqual(slack, read(item["slack"]))
                self.assertGreater(slack, 0)
                self.assertGreaterEqual(read(residual), slack / 2)
            self.assertEqual(cert["reach"]["closed_convex_set"], "infinite")
            self.assertEqual(cert["reach"]["boundary"], "not_claimed")

    def test_convex_renaming_and_coordinate_permutation(self):
        original = self.certified(probes.CLIPPED_OBLIQUE)
        renamed = copy.deepcopy(probes.CLIPPED_OBLIQUE)
        renamed["coordinates"] = ["violet", "amber"]
        got = self.certified(renamed)
        got["coordinates"] = original["coordinates"]
        self.assertEqual(got, original)
        permuted = copy.deepcopy(probes.CLIPPED_OBLIQUE)
        permuted["coordinates"].reverse()
        permuted["center"].reverse()
        for constraint in permuted["constraints"]:
            constraint["linear"].reverse()
            constraint["quadratic"] = [list(reversed(row)) for row in reversed(constraint["quadratic"])]
        p = self.certified(permuted)
        self.assertEqual(p["inradius"]["radius"], original["inradius"]["radius"])

    def test_unbounded_intersection(self):
        spec = {"kind": "convex_repair", "coordinates": ["x", "y"], "center": [0, 0],
                "constraints": [{"quadratic": [[0, 0], [0, 0]], "linear": [1, 0], "constant": -1}]}
        cert = self.certified(spec)
        self.assertEqual(cert["retraction"]["root_choice"], "largest_nonnegative")

    def test_nonconvex_and_non_strict_center_controls(self):
        for matrix in ([[1, 0], [0, -1]], [[0, 1], [1, 0]]):
            bad = copy.deepcopy(probes.LENS)
            bad["constraints"][0]["quadratic"] = matrix
            answer = engine.solve(bad)
            self.assertEqual(answer["status"], "INCONCLUSIVE")
            self.assertEqual(answer["code"], "uncertified_convexity")
        bad = copy.deepcopy(probes.LENS)
        bad["center"] = [100, 0]
        self.assertEqual(engine.solve(bad)["code"], "no_common_strict_center")

    def test_smooth_folds_and_quartic(self):
        for spec, parameters in ((probes.SMOOTH_CUBIC, ["-1", "1"]),
                                 (probes.QUARTIC, ["-1", "0", "1"])):
            cert = self.certified(spec)
            self.assertEqual(cert["singularities"], [])
            points = cert["projection"]["critical_points"]
            self.assertEqual([p["parameter"] for p in points], parameters)
            self.assertTrue(all(p["classification"] == "smooth_fold" for p in points))
            self.assertEqual(len(cert["projection"]["sheets"]), len(parameters) + 1)

    def test_cusp_inverse_and_node_obstruction(self):
        cusp = self.certified(probes.CUSP)
        self.assertEqual(cusp["singularities"][0]["classification"], "ordinary_cusp")
        self.assertEqual(cusp["normalization"]["inverse_continuity"], "continuous")
        self.assertEqual(cusp["normalization"]["regular_immersion"], False)
        node = self.certified(probes.NODE)
        singular = node["singularities"][0]
        self.assertEqual(singular["classification"], "transverse_node")
        self.assertEqual(singular["parameters"], ["-1", "1"])
        self.assertEqual(node["normalization"]["inverse_continuity"], "no_continuous_inverse_at_node")
        self.assertEqual(node["coverage"], "entire_real_affine_curve")

    def test_true_rational_curve_domain(self):
        cert = self.certified(probes.RATIONAL_CUBIC)
        self.assertEqual(cert["parameterization"]["poles"]["rational_roots"], ["0"])
        self.assertEqual([p["parameter"] for p in cert["projection"]["critical_points"]], ["1"])
        self.assertEqual(len(cert["projection"]["sheets"]), 3)

    def test_curve_coordinate_renaming_and_swap(self):
        for spec in (probes.SMOOTH_CUBIC, probes.CUSP, probes.NODE, probes.QUARTIC):
            base = self.certified(spec)
            renamed = copy.deepcopy(spec)
            renamed["coordinates"] = ["temperature", "velocity"]
            got = self.certified(renamed)
            got["coordinates"] = base["coordinates"]
            self.assertEqual(got, base)
            swapped = copy.deepcopy(spec)
            for item in swapped["implicit"]:
                item["powers"].reverse()
            swapped["parameterization"]["numerators"].reverse()
            swapped["parameterization"]["denominators"].reverse()
            swapped["projection"]["linear"].reverse()
            got = self.certified(swapped)
            self.assertEqual([s["classification"] for s in got["singularities"]],
                             [s["classification"] for s in base["singularities"]])

    def test_well_formed_scope_controls(self):
        self.assertEqual(engine.solve(probes.UNSUPPORTED_DEGREE)["status"], "INCONCLUSIVE")
        multiple_cover = {"kind": "curve", "coordinates": ["x", "y"],
                          "implicit": [probes.term(0, 1, 1), probes.term(2, 0, -1)],
                          "parameterization": {"numerators": [[0, 0, 1], [0, 0, 0, 0, 1]],
                                               "denominators": [[1], [1]]},
                          "projection": {"linear": [1, 0], "constant": 0}}
        self.assertEqual(engine.solve(multiple_cover)["code"], "no_birational_inverse")
        acnode = copy.deepcopy(probes.NODE)
        acnode["implicit"] = [probes.term(0, 2, 1), probes.term(3, 0, -1),
                               probes.term(2, 0, -2), probes.term(1, 0, -1)]
        acnode["parameterization"]["numerators"] = [[0, 0, 1], [0, 1, 0, 1]]
        self.assertEqual(engine.solve(acnode)["code"], "uncovered_real_point")
        irrational = copy.deepcopy(probes.SMOOTH_CUBIC)
        irrational["implicit"][-1]["coefficient"] = 1
        irrational["parameterization"]["numerators"][1] = [0, -1, 0, 1]
        self.assertEqual(engine.solve(irrational)["code"], "nonrational_curve_event")

    def test_zero_floats_and_exact_identity_rejection(self):
        bad = copy.deepcopy(probes.LENS)
        bad["constraints"][0]["constant"] = -2.0
        self.assertEqual(engine.solve(bad)["status"], "INVALID")
        bad = copy.deepcopy(probes.CUSP)
        bad["implicit"][0]["coefficient"] = 2
        self.assertEqual(engine.solve(bad)["code"], "parameterization_identity_failed")


if __name__ == "__main__":
    unittest.main()
