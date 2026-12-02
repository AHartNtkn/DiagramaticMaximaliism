"""Independent mathematical checks of semantic reduction and proof obligations."""

from fractions import Fraction
import unittest

import exact
import geometry as g
import model as m


def param(name):
    return {"param": name}


def coord(index, name="X"):
    return ["coord", name, index]


def relation(operation, left, right=0):
    return {"op": operation, "lhs": left, "rhs": right}


def both(*formulas):
    return {"op": "and", "args": list(formulas)}


def specification(predicate=True, parameters=(), domain=True, premises=None,
                  binders=(("X", "Point"),), constructors=(), depth=0,
                  metric=None, axioms=None, active=None):
    result = {
        "version": "Q104/1", "parameters": list(parameters), "domain": domain,
        "premises": {} if premises is None else premises,
        "policy": {"constructors": list(constructors), "max_depth": depth},
        "claim": {"binders": [{"name": name, "sort": sort} for name, sort in binders],
                  "predicate": predicate},
    }
    if metric is not None:
        result["metric"] = metric
    if axioms is not None:
        result["axioms"] = axioms
    if active is not None:
        result["active_axioms"] = list(active)
    return result


def truth(spec):
    problem = m.Problem(spec)
    return m.claim_truth(problem, problem.active, m.Oracle())


def witness_values(witness):
    return dict(zip(witness["variables"], exact.deserialize_sample(witness["values"])))


class LinearWitnessReview(unittest.TestCase):
    def test_full_rank_elimination_solves_two_coupled_equations(self):
        u, v, t = (g.RF.variable(name) for name in ("u", "v", "t"))
        target = g.AND(g.atom(u + v - t, "="), g.atom(u - v - 1, "="))
        values, guard, unique = m.linear_witness(target, ["u", "v"])
        self.assertTrue(unique)
        for parameter in (Fraction(-3), Fraction(0), Fraction(7, 3)):
            assignment = {"t": parameter}
            self.assertTrue(g.formula_value(guard, assignment))
            self.assertEqual(values["u"].evaluate(assignment), (parameter + 1) / 2)
            self.assertEqual(values["v"].evaluate(assignment), (parameter - 1) / 2)

    def test_rank_drop_with_a_solution_is_not_refuted_by_the_generic_pivot(self):
        decision = truth(specification(
            both(relation("=", ["*", param("t"), coord(0)], param("t")), relation("=", coord(1))),
            parameters=["t"],
        ))
        self.assertTrue(decision["valid"])

    def test_rank_drop_without_a_solution_has_the_exact_zero_counterexample(self):
        decision = truth(specification(
            both(relation("=", ["*", param("t"), coord(0)], 1), relation("=", coord(1))),
            parameters=["t"],
        ))
        self.assertFalse(decision["valid"])
        self.assertEqual(witness_values(decision["counterexample"])["t"], 0)

    def test_explicit_nonzero_premise_validates_a_parameter_dependent_linear_solution(self):
        decision = truth(specification(
            both(relation("=", ["*", param("t"), coord(0)], 1), relation("=", coord(1))),
            parameters=["t"], domain=relation("!=", param("t")),
        ))
        self.assertTrue(decision["valid"])

    def test_true_claim_on_a_rank_zero_parameter_stratum_remains_true(self):
        decision = truth(specification(
            both(relation("=", ["*", param("t"), coord(0)]), relation("=", coord(1))),
            parameters=["t"], domain=relation("=", param("t")),
        ))
        self.assertTrue(decision["valid"])

    def test_underdetermined_zero_free_variable_choice_does_not_exclude_other_solutions(self):
        decision = truth(specification(both(
            relation("=", ["+", coord(0), coord(1)], 1),
            relation(">", coord(0), 1), relation("<", coord(1)),
        )))
        self.assertTrue(decision["valid"])

    def test_overdetermined_inconsistent_linear_equations_remain_false(self):
        decision = truth(specification(both(
            relation("=", coord(0)), relation("=", coord(0), 1), relation("=", coord(1)),
        )))
        self.assertFalse(decision["valid"])
        self.assertEqual(decision["counterexample"], {"variables": [], "values": []})

    def test_disjunctive_equations_are_not_treated_as_simultaneously_required(self):
        alternatives = {"op": "or", "args": [
            both(relation("=", coord(0), 1), relation("=", coord(1))),
            both(relation("=", coord(0), -1), relation("=", coord(1))),
        ]}
        self.assertTrue(truth(specification(alternatives))["valid"])

    def test_irrational_existential_output_is_not_restricted_to_rational_witnesses(self):
        predicate = both(relation("=", ["square", coord(0)], 2),
                         relation(">", coord(0)), relation("=", coord(1)))
        self.assertTrue(truth(specification(predicate))["valid"])

    def test_false_nonlinear_existential_claim_is_rejected(self):
        predicate = both(relation("=", ["+", ["square", coord(0)], 1]), relation("=", coord(1)))
        self.assertFalse(truth(specification(predicate))["valid"])

    def test_existential_line_is_required_to_have_a_nonzero_normal(self):
        impossible = both(
            relation("=", ["line_value", "L", "O"]),
            relation("=", ["line_value", "L", "A"]),
            relation("=", ["line_value", "L", "B"]),
        )
        premises = {"O": {"sort": "Point", "coordinates": [0, 0]},
                    "A": {"sort": "Point", "coordinates": [1, 0]},
                    "B": {"sort": "Point", "coordinates": [0, 1]}}
        self.assertFalse(truth(specification(impossible, premises=premises, binders=[("L", "Line")]))["valid"])


class TotalityAndVacuityReview(unittest.TestCase):
    def test_empty_circle_graph_cannot_make_an_invalid_constructor_prove_true(self):
        problem = m.Problem(specification(
            premises={"L": {"sort": "Line", "coefficients": [0, 1, -2]},
                      "C": {"sort": "Circle", "center": [0, 0], "radius_squared": 1}},
            constructors=["line_circle"], depth=1,
        ))
        candidate = m.Term("line_circle", (m.Term("premise", (), "L"),
                                          m.Term("premise", (), "C")), "+")
        result = m.verify_outputs(problem, {"X": candidate}, [], m.Oracle())
        self.assertFalse(result["valid"])
        self.assertFalse(result["total"])
        self.assertIsNone(result["observation"])
        self.assertTrue(any(row["reason"] == "quadratic-discriminant-nonnegative" and
                            not row["check"]["valid"] for row in result["step_checks"]))

    def test_dependent_negative_radicand_is_checked_before_its_empty_graph(self):
        problem = m.Problem(specification(binders=[]))
        context = g.Context(problem.spec)
        root = context.sqrt(g.RF(2))
        context.sqrt(root - 2)
        result = m.check_context(problem, context, [], m.Oracle())
        self.assertFalse(result["valid"])
        self.assertFalse(result["total"])
        counterexample = witness_values(result["counterexample"])
        self.assertEqual(exact.ra_sgn(counterexample["@root0"] ** 2 - 2), 0)
        self.assertEqual(exact.ra_sgn(counterexample["@root0"] - 2), -1)

    def test_dependent_positive_radicand_has_a_total_ordered_root_tower(self):
        problem = m.Problem(specification(binders=[]))
        context = g.Context(problem.spec)
        root = context.sqrt(g.RF(2))
        context.sqrt(root - 1)
        result = m.check_context(problem, context, [], m.Oracle())
        self.assertTrue(result["valid"])
        self.assertTrue(result["total"])

    def test_denominator_zero_only_at_an_algebraic_root_is_rejected(self):
        problem = m.Problem(specification(binders=[]))
        context = g.Context(problem.spec)
        root = context.sqrt(g.RF(2))
        context.divide(1, root ** 2 - 2, "review-algebraic-denominator")
        result = m.check_context(problem, context, [], m.Oracle())
        self.assertFalse(result["valid"])
        self.assertFalse(result["total"])
        self.assertEqual(result["step_checks"][-1]["reason"], "review-algebraic-denominator")

    def test_cancelled_premise_denominator_still_requires_totality(self):
        premises = {"A": {"sort": "Point", "coordinates": [["/", param("t"), param("t")], 0]}}
        spec = specification(parameters=["t"], premises=premises, binders=[])
        problem = m.Problem(spec)
        # The target True is true at every wellformed premise instance. The
        # requested all-real parametrization is rejected separately as partial.
        self.assertTrue(m.claim_truth(problem, [], m.Oracle())["valid"])
        self.assertFalse(m.verify_outputs(problem, {}, [], m.Oracle())["total"])
        import engine
        self.assertEqual(engine.solve(spec)['status'], 'REJECTED_NON_TOTAL_PREMISES')
        spec["domain"] = relation("!=", param("t"))
        restricted = m.Problem(spec)
        self.assertTrue(m.claim_truth(restricted, [], m.Oracle())["valid"])
        self.assertTrue(m.verify_outputs(restricted, {}, [], m.Oracle())["total"])

    def test_empty_parameter_domain_is_vacuous_and_reported_inconsistent(self):
        problem = m.Problem(specification(predicate=False, domain=False, binders=[]))
        supports = m.truth_supports(problem, m.Oracle())
        self.assertTrue(supports["table"][0]["valid"])
        self.assertFalse(supports["table"][0]["consistent"])
        self.assertEqual(supports["minimal"], [[]])
        self.assertEqual(supports["minimal_consistent"], [])


class AxiomSupportReview(unittest.TestCase):
    def test_all_inclusion_minimal_consistent_semantic_supports_are_returned(self):
        problem = m.Problem(specification(
            predicate=relation(">=", param("s")), parameters=["s"], binders=[],
            axioms={"nonnegative": relation(">=", param("s")),
                    "positive": relation(">", param("s")),
                    "nonpositive": relation("<=", param("s"))}, active=[],
        ))
        result = m.truth_supports(problem, m.Oracle())
        self.assertEqual(len(result["table"]), 8)
        expected = {("nonnegative",), ("positive",)}
        self.assertEqual({tuple(row) for row in result["minimal"]}, expected)
        self.assertEqual({tuple(row) for row in result["minimal_consistent"]}, expected)
        contradictory = next(row for row in result["table"]
                             if set(row["axioms"]) == {"positive", "nonpositive"})
        self.assertFalse(contradictory["consistent"])
        self.assertTrue(contradictory["valid"])

    def test_inconsistent_axioms_are_separated_from_consistent_proofs(self):
        problem = m.Problem(specification(
            predicate=False, parameters=["s"], binders=[],
            axioms={"positive": relation(">", param("s")),
                    "nonpositive": relation("<=", param("s"))}, active=[],
        ))
        result = m.truth_supports(problem, m.Oracle())
        self.assertEqual(result["minimal"], [["positive", "nonpositive"]])
        self.assertEqual(result["minimal_consistent"], [])
        self.assertTrue(all(not row["valid"] for row in result["table"] if row["consistent"]))

    def test_fixed_dag_totality_support_is_distinct_from_semantic_claim_support(self):
        problem = m.Problem(specification(
            parameters=["s"], metric=[1, 0, param("s")],
            premises={"P": {"sort": "Point", "coordinates": [1, 1]},
                      "L": {"sort": "Line", "coefficients": [1, 0, 0]}},
            constructors=["project"], depth=1,
            axioms={"nonzero": relation("!=", param("s")),
                    "positive": relation(">", param("s"))}, active=[],
        ))
        candidate = m.Term("project", (m.Term("premise", (), "P"), m.Term("premise", (), "L")))
        fixed = m.fixed_supports(problem, {"X": candidate}, m.Oracle())
        semantic = m.truth_supports(problem, m.Oracle())
        self.assertEqual({tuple(row) for row in fixed["minimal_consistent"]},
                         {("nonzero",), ("positive",)})
        self.assertEqual(semantic["minimal_consistent"], [[]])
        unrestricted = next(row for row in fixed["table"] if row["axioms"] == [])
        self.assertFalse(unrestricted["total"])
        self.assertEqual(witness_values(unrestricted["counterexample"])["s"], 0)


if __name__ == "__main__":
    unittest.main()
