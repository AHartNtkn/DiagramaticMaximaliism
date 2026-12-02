"""Independent exact checks of the native geometry and formula interpreter."""

from fractions import Fraction
import importlib
import unittest


try:
    g = importlib.import_module("geometry")
    exact = importlib.import_module("exact")
except ModuleNotFoundError:
    g = importlib.import_module("q104.geometry")
    exact = importlib.import_module("q104.exact")


def parameter(name):
    return {"param": name}


def point(x, y):
    return {"sort": "Point", "coordinates": [x, y]}


def line(a, b, c):
    return {"sort": "Line", "coefficients": [a, b, c]}


def circle(x, y, radius_squared):
    return {"sort": "Circle", "center": [x, y], "radius_squared": radius_squared}


def coordinates(value, assignment=None):
    return [entry.evaluate({} if assignment is None else assignment) for entry in value.data]


def admissible(context, assignment=None):
    assignment = {} if assignment is None else assignment
    return all(g.formula_value(obligation["formula"], assignment) for obligation in context.obligations)


class GeometryFormulaReview(unittest.TestCase):
    def test_compiled_variable_order_requires_a_list_of_distinct_strings(self):
        predicate = g.atom(g.RF.variable("x") - 1, "=")
        for order in (["x", "x"], "x", ("x",), ["x", 1], ["x", []]):
            with self.subTest(order=order):
                with self.assertRaises(ValueError):
                    g.compile_formula(predicate, order)

    def test_compiled_variable_order_accepts_internal_algebraic_names(self):
        predicate = g.atom(g.RF.variable("@root0") - 1, ">=")
        order, polynomials, formula = g.compile_formula(predicate, ["@root0"])
        self.assertEqual(order, ["@root0"])
        self.assertEqual(polynomials, [[["-1", 0], ["1", 1]]])
        self.assertEqual(formula, {"op": ">=", "poly": 0})

    def test_irrational_assignment_uses_exact_algebraic_signs(self):
        sqrt_two = exact.deserialize_sample([{
            "type": "real_algebraic", "defining_polynomial": ["-2", "0", "1"],
            "isolating_interval": ["1", "2"], "expression": ["0", "1"], "squarefree": True,
        }])[0]
        x = g.RF.variable("x")
        self.assertTrue(g.formula_value(g.atom(x - 1, ">"), {"x": sqrt_two}))
        self.assertFalse(g.formula_value(g.atom(x, "<"), {"x": sqrt_two}))
        self.assertTrue(g.formula_value(g.atom(x ** 2 - 2, "="), {"x": sqrt_two}))

    def test_predicate_retains_a_guard_already_recorded_by_an_earlier_expression(self):
        context = g.Context({"parameters": ["t"], "premises": {}})
        quotient = ["/", parameter("t"), parameter("t")]
        context.scalar(quotient)
        prior = list(context.obligations)
        predicate = context.predicate({"op": "=", "lhs": quotient, "rhs": 1})
        self.assertFalse(g.formula_value(predicate, {"t": Fraction(0)}))
        self.assertTrue(g.formula_value(predicate, {"t": Fraction(2)}))
        self.assertEqual(context.obligations, prior)

    def test_rational_order_relations_change_correctly_with_denominator_sign(self):
        for operation in g.RELATIONS:
            context = g.Context({"parameters": ["t"], "premises": {}})
            predicate = context.predicate({
                "op": operation, "lhs": ["/", 1, parameter("t")], "rhs": 0,
            })
            for value in (Fraction(-2), Fraction(-1, 3), Fraction(1, 3), Fraction(2)):
                reciprocal = 1 / value
                expected = {
                    "=": reciprocal == 0, "!=": reciprocal != 0,
                    "<": reciprocal < 0, "<=": reciprocal <= 0,
                    ">": reciprocal > 0, ">=": reciprocal >= 0,
                }[operation]
                with self.subTest(operation=operation, value=value):
                    self.assertEqual(g.formula_value(predicate, {"t": value}), expected)
            self.assertFalse(g.formula_value(predicate, {"t": Fraction(0)}))

    def test_strict_definedness_applies_to_all_boolean_subexpressions(self):
        divided_atom = {"op": "=", "lhs": ["/", 1, parameter("t")], "rhs": 0}
        formulas = [
            {"op": "or", "args": [True, divided_atom]},
            {"op": "implies", "args": [False, divided_atom]},
            {"op": "not", "args": [divided_atom]},
        ]
        for raw in formulas:
            with self.subTest(raw=raw):
                context = g.Context({"parameters": ["t"], "premises": {}})
                predicate = context.predicate(raw)
                self.assertFalse(g.formula_value(predicate, {"t": Fraction(0)}))
                self.assertTrue(g.formula_value(predicate, {"t": Fraction(2)}))

    def test_polynomial_quotient_cancellation_preserves_its_original_domain(self):
        context = g.Context({"parameters": ["t"], "premises": {}})
        quotient = context.scalar([
            "/", ["-", ["square", parameter("t")], 1], ["-", parameter("t"), 1],
        ])
        for value in (Fraction(-3), Fraction(-1), Fraction(0), Fraction(2), Fraction(7, 3)):
            self.assertEqual(quotient.evaluate({"t": value}), value + 1)
            self.assertTrue(admissible(context, {"t": value}))
        self.assertFalse(admissible(context, {"t": Fraction(1)}))
        self.assertEqual(quotient.q, g.pc(1))

    def test_multivariate_monomial_cancellation_keeps_both_excluded_hyperplanes(self):
        context = g.Context({"parameters": ["s", "t"], "premises": {}})
        value = context.scalar([
            "/", ["*", parameter("s"), ["+", parameter("t"), 1]],
            ["*", parameter("s"), parameter("t")],
        ])
        self.assertEqual(value.evaluate({"s": Fraction(-3), "t": Fraction(2)}), Fraction(3, 2))
        self.assertFalse(admissible(context, {"s": Fraction(0), "t": Fraction(2)}))
        self.assertFalse(admissible(context, {"s": Fraction(3), "t": Fraction(0)}))


class GeometryMetricReview(unittest.TestCase):
    def context(self, metric, supplied_line=None):
        return g.Context({
            "parameters": [], "metric": metric,
            "premises": {"P": point(3, 4), "Q": point(-1, 2),
                         "L": line(1, 2, -1) if supplied_line is None else supplied_line},
        })

    def test_projection_and_reflection_with_off_diagonal_metric(self):
        context = self.context([2, 1, 3])
        p, original = context.premises["P"], context.premises["L"]
        foot = context.construct("project", [p, original])
        reflected = context.construct("reflect", [p, original])
        perpendicular = context.construct("perpendicular", [p, original])
        self.assertEqual(coordinates(foot), [Fraction(11, 7), Fraction(-2, 7)])
        self.assertEqual(coordinates(reflected), [Fraction(1, 7), Fraction(-32, 7)])
        self.assertEqual(coordinates(perpendicular), [Fraction(-3), Fraction(1), Fraction(5)])
        self.assertEqual(context.line_value(original, foot).evaluate({}), 0)
        self.assertEqual(context.line_value(perpendicular, foot).evaluate({}), 0)
        self.assertTrue(admissible(context))

    def test_reflection_is_an_involution_and_an_isometry_for_nonisotropic_lines(self):
        metrics = ([2, 1, 3], [1, 0, -1], [1, 0, 0])
        for metric in metrics:
            with self.subTest(metric=metric):
                context = self.context(metric)
                p, q, original = (context.premises[name] for name in ("P", "Q", "L"))
                rp = context.construct("reflect", [p, original])
                rq = context.construct("reflect", [q, original])
                rr = context.construct("reflect", [rp, original])
                self.assertEqual(coordinates(rr), coordinates(p))
                self.assertEqual(context.quadrance(rp, rq).evaluate({}),
                                 context.quadrance(p, q).evaluate({}))
                self.assertTrue(admissible(context))

    def test_projection_residual_is_orthogonal_and_satisfies_pythagorean_identity(self):
        for metric in ([2, 1, 3], [1, 0, -1], [1, 0, 0]):
            with self.subTest(metric=metric):
                context = self.context(metric)
                p, original = context.premises["P"], context.premises["L"]
                on_line = g.Geometric("Point", (g.RF(1), g.RF(0)))
                foot = context.construct("project", [p, original])
                displacement = tuple(a - b for a, b in zip(p.data, foot.data))
                tangent = (g.RF(-2), g.RF(1))
                self.assertEqual(context.dot(displacement, tangent).evaluate({}), 0)
                self.assertEqual(context.quadrance(p, on_line).evaluate({}),
                                 (context.quadrance(p, foot) + context.quadrance(foot, on_line)).evaluate({}))
                self.assertTrue(admissible(context))

    def test_rank_one_metric_has_a_defined_projection_onto_a_nonisotropic_line(self):
        context = self.context([1, 0, 0], line(0, 1, -2))
        p, original = context.premises["P"], context.premises["L"]
        foot = context.construct("project", [p, original])
        self.assertEqual(coordinates(foot), [Fraction(3), Fraction(2)])
        self.assertTrue(admissible(context))

    def test_zero_metric_rejects_projection_and_perpendicular_line(self):
        for operation in ("project", "reflect", "perpendicular"):
            with self.subTest(operation=operation):
                context = self.context([0, 0, 0])
                context.construct(operation, [context.premises["P"], context.premises["L"]])
                self.assertFalse(admissible(context))

    def test_isotropic_line_rejects_projection_but_allows_its_parallel_perpendicular(self):
        context = self.context([1, 0, -1], line(1, -1, 0))
        p, original = context.premises["P"], context.premises["L"]
        perpendicular = context.construct("perpendicular", [p, original])
        self.assertTrue(admissible(context))
        a, b, unused = original.data
        d, e, unused = perpendicular.data
        self.assertEqual((a * e - b * d).evaluate({}), 0)
        context.construct("project", [p, original])
        self.assertFalse(admissible(context))

    def test_symbolic_metric_sign_change_preserves_guards_and_formula(self):
        context = g.Context({
            "parameters": ["t"], "metric": [1, 0, parameter("t")],
            "premises": {"P": point(2, 3), "L": line(1, 1, -1)},
        })
        foot = context.construct("project", [context.premises["P"], context.premises["L"]])
        for t in (Fraction(-3), Fraction(-2), Fraction(0), Fraction(2)):
            values = {"t": t}
            self.assertTrue(admissible(context, values))
            self.assertEqual(coordinates(foot, values), [2 - 4 * t / (t + 1), 3 - 4 / (t + 1)])
        self.assertFalse(admissible(context, {"t": Fraction(-1)}))

    def test_parameter_renaming_preserves_constructor_denotations(self):
        outputs = []
        for tname, sname in (("t", "s"), ("alpha", "omega")):
            context = g.Context({
                "parameters": [tname, sname], "metric": [2, 1, 3],
                "premises": {"P": point(parameter(tname), 1),
                             "L": line(parameter(sname), 1, -1)},
            })
            constructed = [context.construct(operation, [context.premises["P"], context.premises["L"]])
                           for operation in ("project", "reflect", "perpendicular")]
            output = []
            for t, s in ((Fraction(-2, 3), Fraction(-2)), (Fraction(0), Fraction(0)),
                         (Fraction(3, 5), Fraction(2))):
                values = {tname: t, sname: s}
                self.assertTrue(admissible(context, values))
                output.append([coordinates(value, values) for value in constructed])
            outputs.append(output)
        self.assertEqual(outputs[0], outputs[1])


class GeometryIncidenceAndQuadraticReview(unittest.TestCase):
    def root_assignment(self, context):
        order = [root["name"] for root in context.roots]
        relation = g.AND(context.graph(), *(o["formula"] for o in context.obligations))
        order, polynomials, formula = g.compile_formula(relation, order)
        witness = exact.sat(polynomials, formula, len(order))
        self.assertTrue(witness["satisfiable"])
        return dict(zip(order, exact.deserialize_sample(witness["sample"])))

    def test_coincident_join_and_parallel_meet_fail_at_the_degenerate_parameter(self):
        context = g.Context({"parameters": ["t"], "premises": {
            "A": point(0, 0), "B": point(parameter("t"), 0),
            "L": line(0, 1, 0), "M": line(parameter("t"), 1, -1),
        }})
        context.construct("join", [context.premises["A"], context.premises["B"]])
        intersection = context.construct("meet", [context.premises["L"], context.premises["M"]])
        for t in (Fraction(-2), Fraction(2)):
            self.assertEqual(coordinates(intersection, {"t": t}), [1 / t, Fraction(0)])
            self.assertTrue(admissible(context, {"t": t}))
        self.assertFalse(admissible(context, {"t": Fraction(0)}))

    def test_circle_branches_satisfy_both_circles_with_opposite_exact_heights(self):
        context = g.Context({"parameters": [], "premises": {
            "C": circle(0, 0, 1), "D": circle(1, 0, 1),
        }})
        first, second = context.premises["C"], context.premises["D"]
        upper = context.construct("circle_circle", [first, second], "+")
        lower = context.construct("circle_circle", [first, second], "-")
        values = self.root_assignment(context)
        a, b = coordinates(upper, values), coordinates(lower, values)
        self.assertEqual(a[0], Fraction(1, 2))
        self.assertEqual(b[0], Fraction(1, 2))
        self.assertEqual(exact.ra_sgn(a[1]), 1)
        self.assertEqual(exact.ra_sgn(b[1]), -1)
        self.assertEqual(exact.ra_sgn(a[1] + b[1]), 0)
        for candidate in (upper, lower):
            for original in (first, second):
                self.assertEqual(exact.ra_sgn(context.conic_value(context.circle_conic(original), candidate).evaluate(values)), 0)

    def test_circle_tangency_identifies_the_two_branches_and_empty_intersection_is_guarded(self):
        for height, expected in ((1, True), (2, False)):
            context = g.Context({"parameters": [], "premises": {
                "L": line(0, 1, -height), "C": circle(0, 0, 1),
            }})
            plus = context.construct("line_circle", [context.premises["L"], context.premises["C"]], "+")
            minus = context.construct("line_circle", [context.premises["L"], context.premises["C"]], "-")
            self.assertEqual(admissible(context), expected)
            if expected:
                self.assertEqual(coordinates(plus), [Fraction(0), Fraction(1)])
                self.assertEqual(coordinates(minus), [Fraction(0), Fraction(1)])

    def test_line_conic_linear_fiber_uses_the_linear_constructor(self):
        context = g.Context({"parameters": [], "premises": {
            "L": line(0, 1, -1),
            "C": {"sort": "Conic", "coefficients": [0, 1, 0, 0, 0, -2]},
        }})
        result = context.construct("line_conic_linear", [context.premises["L"], context.premises["C"]])
        self.assertEqual(coordinates(result), [Fraction(2), Fraction(1)])
        self.assertTrue(admissible(context))
        context.construct("line_conic", [context.premises["L"], context.premises["C"]], "+")
        self.assertFalse(admissible(context))

    def test_identically_zero_restriction_does_not_yield_a_unique_intersection(self):
        context = g.Context({"parameters": [], "premises": {
            "L": line(0, 1, 0),
            "C": {"sort": "Conic", "coefficients": [0, 1, 0, 0, 0, 0]},
        }})
        context.construct("line_conic_linear", [context.premises["L"], context.premises["C"]])
        self.assertFalse(admissible(context))

    def test_symbolic_circle_discriminant_and_incidences_hold_on_all_admissible_strata(self):
        context = g.Context({"parameters": ["t"], "premises": {
            "L": line(0, 1, ["neg", parameter("t")]), "C": circle(0, 0, 1),
        }})
        original_line, original_circle = context.premises["L"], context.premises["C"]
        result = context.construct("line_circle", [original_line, original_circle], "+")
        self.assertEqual(len(context.roots), 1)
        conditions = g.AND(context.graph(), *(o["formula"] for o in context.obligations))
        conclusion = g.AND(g.atom(context.line_value(original_line, result), "="),
                           g.atom(context.conic_value(context.circle_conic(original_circle), result), "="))
        order = ["t", context.roots[0]["name"]]
        order, polynomials, formula = g.compile_formula(g.implies(conditions, conclusion), order)
        self.assertTrue(exact.decide(polynomials, formula, len(order))["universal"])
        guard = next(o["formula"] for o in context.obligations
                     if o["reason"] == "quadratic-discriminant-nonnegative")
        for t, expected in ((-2, False), (-1, True), (0, True), (1, True), (2, False)):
            self.assertEqual(g.formula_value(guard, {"t": Fraction(t)}), expected)

    def test_polar_on_a_conic_is_its_tangent_line(self):
        context = g.Context({"parameters": [], "premises": {
            "P": point(1, 2),
            "C": {"sort": "Conic", "coefficients": [2, 3, 4, 5, 6, -41]},
        }})
        p, conic = context.premises["P"], context.premises["C"]
        self.assertEqual(context.conic_value(conic, p).evaluate({}), 0)
        tangent = context.construct("polar", [p, conic])
        self.assertEqual(coordinates(tangent), [Fraction(15), Fraction(25), Fraction(-65)])
        self.assertEqual(context.line_value(tangent, p).evaluate({}), 0)
        self.assertTrue(admissible(context))


if __name__ == "__main__":
    unittest.main()
