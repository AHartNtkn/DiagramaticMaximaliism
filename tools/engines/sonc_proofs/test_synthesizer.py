"""Behavioral controls for exact raw-polynomial discovery."""
import json
from fractions import Fraction as Q
from pathlib import Path
import unittest

try:
    import synthesizer as sy
except ModuleNotFoundError:
    sy = None


def problem(n, terms, domain="R"):
    return {"nvars": n, "domain": domain,
            "terms": [[list(e), str(c)] for e, c in terms]}


M = problem(2, [((0, 0), 1), ((4, 2), 1), ((2, 4), 1), ((2, 2), -3)])
CL = problem(3, [((0, 0, 0), 1), ((2, 2, 0), 1), ((0, 2, 2), 1),
                 ((2, 0, 2), 1), ((1, 1, 1), -4)])
MULTI = problem(2, [((0, 0), 1), ((4, 2), 2), ((2, 4), 2),
                    ((6, 6), 1), ((2, 2), -3), ((4, 4), -3)])
SQUARE = problem(3, [((2, 0, 0), 1), ((0, 2, 0), 1), ((0, 0, 2), 1),
                     ((1, 1, 0), 2), ((1, 0, 1), 2), ((0, 1, 1), 2)])


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(sy, "Exact raw-polynomial synthesizer is not implemented")

    def checked(self, p, **kwargs):
        from checker import check_document
        result = sy.synthesize(p, **kwargs)
        checked = check_document(result, p)
        self.assertEqual(checked["status"], result["status"])
        return result

    def test_motzkin_single_circuit(self):
        r = self.checked(M)
        self.assertEqual(r["status"], "proved_sonc")
        self.assertEqual(len(r["certificate"]["circuits"]), 1)
        self.assertEqual({v["weight"] for v in r["certificate"]["circuits"][0]["outer"]}, {"1/3"})

    def test_choi_lam(self):
        r = self.checked(CL)
        self.assertEqual(r["status"], "proved_sonc")
        self.assertEqual(len(r["certificate"]["circuits"][0]["outer"]), 4)

    def test_two_circuits_share_two_vertex_budgets(self):
        r = self.checked(MULTI)
        self.assertEqual(r["status"], "proved_sonc")
        cs = r["certificate"]["circuits"]
        self.assertEqual(len(cs), 2)
        for e in [(4, 2), (2, 4)]:
            allocations = [Q(v["coeff"]) for c in cs for v in c["outer"] if tuple(v["exp"]) == e]
            self.assertEqual(allocations, [Q(1), Q(1)])

    def test_strict_motzkin(self):
        p = problem(2, [((0, 0), 1), ((4, 2), 1), ((2, 4), 1), ((2, 2), -2)])
        self.assertEqual(self.checked(p)["status"], "proved_sonc")

    def test_false_motzkin_exact_witness(self):
        p = problem(2, [((0, 0), 1), ((4, 2), 1), ((2, 4), 1), ((2, 2), "-31/10")])
        r = self.checked(p)
        self.assertEqual(r["status"], "counterexample")
        self.assertLess(Q(r["certificate"]["value"]), 0)

    def test_sos_not_sonc_control(self):
        self.assertEqual(self.checked(SQUARE)["status"], "proved_sos")

    def test_requested_false_separator_is_sonc(self):
        p = problem(2, [((4, 0), 1), ((2, 2), -2), ((0, 4), 1)])
        self.assertEqual(self.checked(p)["status"], "proved_sonc")

    def test_rational_sos_nonconstant_denominator(self):
        r = self.checked(M, disable={"sonc", "sos"})
        self.assertEqual(r["status"], "proved_rational_sos")
        self.assertTrue(any(any(e) for e, _ in r["certificate"]["denominator"]))

    def test_translated_non_sos_uses_rational_fallback_automatically(self):
        p = sy.parse_expression("(x+1)^4*y^2+(x+1)^2*y^4+1-3*(x+1)^2*y^2", ["x", "y"])
        r = self.checked(p)
        self.assertEqual(r["status"], "proved_rational_sos")
        self.assertEqual(r["certificate"]["denominator"], [[[0,0],"1"],[[0,2],"1"]])

    def test_exact_parameter_scaling_without_name_tags(self):
        for a,b in [(Q(2),Q(3)),(Q(2,3),Q(3,2)),(Q(1,5),Q(7))]:
            p = problem(2, [(tuple(e), Q(c)*a**e[0]*b**e[1]) for e,c in M["terms"]])
            self.assertEqual(self.checked(p)["status"], "proved_sonc")

    def test_synthesis_limits_are_honest_unknown(self):
        p = problem(1, [((34,),1)])
        self.assertEqual(self.checked(p)["status"], "unknown")

    def test_parser_rejects_nonpolynomial_or_executable_text(self):
        for expression in ["__import__('os')", "x/y", "x^-1", "0.1*x", "x**100"]:
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                sy.parse_expression(expression,["x","y"])

    def test_rule_ablation_splitting_is_needed_for_adjacent_triangles(self):
        for rule in ["multi_circuit","coefficient_splitting"]:
            self.assertEqual(self.checked(MULTI, disable={"sos","rational_sos",rule})["status"],"unknown")

    def test_nonnegative_domain_odd_outer_exponents(self):
        p = problem(2, [((3, 0), 1), ((0, 3), 1), ((0, 0), 1), ((1, 1), -3)], "nonnegative")
        self.assertEqual(self.checked(p)["status"], "proved_sonc")
        p["domain"] = "R"
        self.assertEqual(self.checked(p)["status"], "counterexample")

    def test_positive_odd_inner_coefficient(self):
        p = problem(2, [((2, 0), 1), ((0, 2), 1), ((1, 1), 2)])
        self.assertEqual(self.checked(p)["status"], "proved_sonc")

    def test_zero_and_positive_constant(self):
        self.assertEqual(self.checked(problem(2, []))["status"], "proved_sonc")
        self.assertEqual(self.checked(problem(2, [((0, 0), 3)]))["status"], "proved_sonc")

    def test_disabled_rules_report_unknown(self):
        r = self.checked(M, disable={"sonc", "sos", "rational_sos", "counterexample"})
        self.assertEqual(r["status"], "unknown")

    def test_raw_expression_parser(self):
        p = sy.parse_expression("x^4*y^2 + x^2*y^4 + 1 - 3*x^2*y^2", ["x", "y"], "R")
        self.assertEqual(sy.poly_from_problem(p), sy.poly_from_problem(M))

    def test_exact_hull_and_triangulation(self):
        g = sy.geometry(MULTI)
        self.assertEqual({tuple(v) for v in g["vertices"]}, {(0,0),(4,2),(2,4),(6,6)})
        self.assertTrue(any({frozenset(tuple(v) for v in t) for t in tr} ==
                            {frozenset([(0,0),(4,2),(2,4)]),frozenset([(4,2),(2,4),(6,6)])}
                            for tr in g["triangulations"]))

    def test_geometry_classifies_adverse_interior_terms(self):
        g = sy.geometry(M)
        beta = next(r for r in g["support_classification"] if r["exp"] == [2,2])
        self.assertEqual(beta["location"], "relative_interior")
        self.assertTrue(beta["requires_circuit"])

    def test_power_comparison_enforces_integer_size_limit(self):
        weights = [Q(1,65537),Q(65536,65537)]
        with self.assertRaises(sy.SearchLimit):
            sy.power_comparison(weights,weights,Q(1))

    def test_unencodable_large_counterexample_returns_unknown(self):
        c = 2**4094
        p = problem(1,[((0,),2*c),((32,),-c)])
        self.assertEqual(sy.synthesize(p)["status"],"unknown")
        self.checked(p)

    def test_large_gram_serialization_returns_unknown(self):
        c = 2**4000
        ts = []
        for i in range(4):
            e=[0]*4;e[i]=2;ts.append((tuple(e),c+i+1))
        for i in range(4):
            for j in range(i+1,4):
                e=[0]*4;e[i]=e[j]=1;ts.append((tuple(e),2))
        self.assertEqual(self.checked(problem(4,ts),disable={"sonc","rational_sos","counterexample"})["status"],"unknown")

    def test_power_does_not_compute_an_unused_final_square(self):
        calls=[]
        def product(a,b):
            calls.append((len(a),len(b)))
            return sy.multiply(a,b)
        import inspect
        self.assertIn("product",inspect.signature(sy.power).parameters)
        sy.power({(1,):Q(1),(0,):Q(1)},1,1,product=product)
        self.assertEqual(calls,[(1,2)])

    def test_parser_has_a_pre_expansion_budget(self):
        with self.assertRaisesRegex(ValueError,"expansion"):
            sy.parse_expression("(x+y+z+u+v+w)^16",["x","y","z","u","v","w"])


if __name__ == "__main__":
    unittest.main()
