"""Independent behavioral checks at repair theorem boundary cases."""
import copy
from fractions import Fraction
import unittest

if __package__:
    from . import repair_engine as repair
    from . import checker_repair as verify
    from .repair_probes import CUSP, NODE, term
else:
    import repair_engine as repair
    import checker_repair as verify
    from repair_probes import CUSP, NODE, term


class CrossReviewTests(unittest.TestCase):
    def test_resultant_degree_drop_and_extraneous_eliminant_root(self):
        # At x=0, F=1 and G=0: the Sylvester eliminant vanishes but no
        # simultaneous point exists in that fiber.
        f = {(1, 1): Fraction(1), (0, 0): Fraction(1)}
        g = {(1, 1): Fraction(1)}
        points, certificate = repair._common_points([f, g], "degree-drop review")
        self.assertEqual(points, [])
        self.assertEqual(verify._points([f, g], certificate), [])
        self.assertEqual(certificate["roots"]["rational_roots"], ["0"])
        self.assertEqual(certificate["fibers"][0]["gcd"], ["1"])

    def test_resultant_degree_drop_with_real_exceptional_points(self):
        # (x+1)y=0 and x(y+1)=0 have precisely (0,0), (-1,-1).
        f = {(1, 1): Fraction(1), (0, 1): Fraction(1)}
        g = {(1, 1): Fraction(1), (1, 0): Fraction(1)}
        points, certificate = repair._common_points([f, g], "exceptional-fiber review")
        expected = [(Fraction(-1), Fraction(-1)), (Fraction(0), Fraction(0))]
        self.assertEqual(points, expected)
        self.assertEqual(verify._points([f, g], certificate), expected)

    def test_resultant_identity_at_both_leading_degree_drops(self):
        f = {(2, 2): Fraction(1), (1, 1): Fraction(1),
             (0, 1): Fraction(1), (0, 0): Fraction(1)}
        g = {(1, 1): Fraction(1), (0, 1): Fraction(-1), (0, 0): Fraction(2)}
        result = repair._resultant(f, g, 1)
        self.assertEqual(result, (Fraction(3), Fraction(-2), Fraction(3)))
        verify._resultant_identity(f, g, 1, result)
        points, certificate = repair._common_points([f, g], "nonreal-eliminant review")
        self.assertEqual(points, [])
        self.assertEqual(verify._points([f, g], certificate), [])

    def test_cusp_projection_of_order_three_is_not_a_fold(self):
        spec = copy.deepcopy(CUSP)
        spec["projection"]["linear"] = [0, 1]
        result = repair.solve(spec)
        self.assertEqual(result["status"], "CERTIFIED", result)
        verify.check_curve(spec, result)
        point = result["certificate"]["projection"]["critical_points"][0]
        self.assertEqual(point["classification"], "singular_nonimmersion")
        self.assertEqual(point["projection_second_derivative"], "0")

    def test_branch_fold_at_node_is_distinguished_from_smooth_fold(self):
        spec = copy.deepcopy(NODE)
        spec["projection"]["linear"] = [1, -1]
        result = repair.solve(spec)
        self.assertEqual(result["status"], "CERTIFIED", result)
        verify.check_curve(spec, result)
        classes = {item["parameter"]: item["classification"]
                   for item in result["certificate"]["projection"]["critical_points"]}
        self.assertEqual(classes, {"-1/3": "smooth_fold", "1": "branch_fold_at_singularity"})

    def test_higher_cusp_is_an_explicit_scope_boundary(self):
        spec = {"kind": "curve", "coordinates": ["x", "y"],
                "implicit": [term(0, 3, 1), term(4, 0, -1)],
                "parameterization": {"numerators": [[0, 0, 0, 1], [0, 0, 0, 0, 1]],
                                     "denominators": [[1], [1]]},
                "projection": {"linear": [1, 0], "constant": 0}}
        result = repair.solve(spec)
        self.assertEqual(result["status"], "INCONCLUSIVE")
        self.assertEqual(result["code"], "unclassified_curve_singularity")

    def test_selected_algebraic_root_and_zero_ldl_pivot(self):
        # The defining polynomial is (T^2-2)(T-3).  A denominator vanishing
        # at the unselected root 3 must remain invertible at alpha=sqrt(2).
        coefficient = {"numerator": [1], "denominator": [3, -1]}
        spec = {"kind": "convex_repair", "coordinates": ["x", "y"], "center": [0, 0],
                "field": {"polynomial": [6, -2, -3, 1], "interval": [1, 2]},
                "constraints": [
                    {"quadratic": [[coefficient, coefficient], [coefficient, coefficient]],
                     "linear": [0, 0], "constant": -1},
                    {"quadratic": [[0, 0], [0, 0]], "linear": [1, -1], "constant": -1},
                ]}
        result = repair.solve(spec)
        self.assertEqual(result["status"], "CERTIFIED", result)
        verify.check_convex(spec, result)
        self.assertGreater(Fraction(result["certificate"]["inradius"]["radius"]), 0)


if __name__ == "__main__":
    unittest.main()
