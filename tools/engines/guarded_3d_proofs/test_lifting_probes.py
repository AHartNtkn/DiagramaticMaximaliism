"""Requested synthesis, lifting, semantic-support and invariance probes."""
from copy import deepcopy
from fractions import Fraction
from itertools import product
import random
import unittest

import checker
import engine
from model import Problem, evaluate_outputs, read_dag

try:
    import probes
except ModuleNotFoundError:
    probes = None


class LiftingProbeTests(unittest.TestCase):
    def require_probes(self):
        self.assertIsNotNone(probes, "probes implementation is required")

    def verified(self, spec, expected="PROVED"):
        certificate = engine.solve(spec)
        self.assertEqual(certificate["status"], expected, certificate)
        self.assertTrue(checker.verify(certificate))
        return certificate

    def test_guarded_and_unguarded_reciprocal(self):
        self.require_probes()
        cover = self.verified(probes.reciprocal_request())
        self.assertEqual(len(cover["cover"]), 2)
        single = self.verified(probes.reciprocal_request(branches=1), "OBSTRUCTED")
        self.assertEqual(single["obstruction"]["scope"], "single-DAG-any-depth")
        guards = self.verified(probes.reciprocal_request(guards=False), "OBSTRUCTED")
        self.assertEqual(guards["obstruction"]["scope"], "all-finite-covers")

    def test_conclusion_guard_is_independently_rejected(self):
        self.require_probes()
        spec, cover = probes.leakage_control()
        produced = engine.audit(spec, cover)
        self.assertEqual(produced["status"], "REJECTED_GUARD_LEAKAGE")
        self.assertTrue(checker.verify(produced))
        candidate = {"version": "Q107-certificate/1", "status": "PROVED",
                     "input": spec, "cover": cover, "supports": {}}
        with self.assertRaises(ValueError):
            checker.verify(candidate)

    def test_spatial_desargues_audits_all_auxiliary_steps(self):
        self.require_probes()
        spec, cover = probes.desargues_request()
        certificate = engine.audit(spec, cover)
        self.assertEqual(certificate["status"], "PROVED", certificate)
        self.assertTrue(checker.verify(certificate))
        self.assertEqual(certificate["search"]["mode"], "supplied-DAG-audit")
        operations = {n.get("op") for n in certificate["cover"][0]["dag"]["nodes"]}
        self.assertTrue({"lift", "join3", "perpendicular3", "meet_line_line3",
                         "join_plane", "restrict_plane"} <= operations)
        problem = Problem(spec)
        terms = read_dag(problem, cover[0]["dag"])
        context, _ = evaluate_outputs(problem, terms)
        for t in [Fraction(-6), Fraction(1), Fraction(2), Fraction(3),
                  Fraction(7, 2), Fraction(4), Fraction(9), Fraction(101, 7)]:
            a, b, c = [v.evaluate({"t": t}) for v in context.bindings["axis"].data]
            intersections = [(4, -3, 1), (2-t, t, 2-t), (2*t, 3-t, 3-t)]
            for x, y, w in intersections:
                self.assertEqual(a*x+b*y+c*w, 0)

    def test_paraboloid_synthesis_and_affine_impossibility(self):
        self.require_probes()
        lifted = self.verified(probes.paraboloid_request())
        operations = {n.get("op") for n in lifted["cover"][0]["dag"]["nodes"]}
        self.assertEqual(operations - {None}, {"paraboloid", "project_xz"})
        affine = self.verified(probes.paraboloid_request(lifted=False), "OBSTRUCTED")
        self.assertEqual(affine["obstruction"]["kind"], "affine_degree")

    def test_power_axis_depth_three_and_depth_two_exhaustion(self):
        self.require_probes()
        self.verified(probes.power_axis_request())
        self.verified(probes.power_axis_request(depth=2), "NO_COVER_WITHIN_BUDGET")

    def test_semantic_support_antichain_and_zero_stratum(self):
        self.require_probes()
        certificate = self.verified(probes.support_request(m=2))
        expected = {frozenset(row) for row in product(("A0", "B0"), ("A1", "B1"))}
        self.assertEqual({frozenset(s) for s in certificate["supports"]["global"]["minimal"]}, expected)
        zero = next(i for i, b in enumerate(certificate["cover"])
                    if b["guard"]["cells"] == [[True]])
        self.assertEqual(certificate["supports"]["branches"][zero]["minimal"], [[]])

    def test_every_branch_uses_fewer_assumptions(self):
        self.require_probes()
        certificate = self.verified(probes.support_request(m=2, split=True))
        self.assertEqual(len(certificate["supports"]["global"]["minimal"]), 4)
        self.assertTrue(all(len(s) == 2 for s in certificate["supports"]["global"]["minimal"]))
        for branch in certificate["supports"]["branches"]:
            self.assertEqual(len(branch["minimal"]), 2)
            self.assertTrue(all(len(s) == 1 for s in branch["minimal"]))

    def test_cubic_survives_quadratic_and_spatial_policy(self):
        self.require_probes()
        certificate = self.verified(probes.cubic_request(), "OBSTRUCTED")
        self.assertEqual(certificate["obstruction"]["polynomial"], [-2, 0, 0, 1])
        self.assertEqual(certificate["obstruction"]["scope"], "all-finite-covers")

    def test_finite_incidence_countermodel(self):
        self.require_probes()
        spec, model, assignment = probes.incidence_countermodel()
        certificate = engine.countermodel(spec, model, assignment)
        self.assertEqual(certificate["status"], "COUNTERMODEL")
        self.assertTrue(checker.verify(certificate))

    def test_variable_renaming(self):
        self.require_probes()
        rng = random.Random(107)
        for factory in (probes.reciprocal_request, probes.paraboloid_request, probes.power_axis_request):
            spec = factory()
            names = spec["parameters"] + list(spec["premises"]) + [b["name"] for b in spec["claim"]["binders"]]
            for _ in range(2):
                numbers = list(range(len(names)))
                rng.shuffle(numbers)
                mapping = {name: "renamed_" + str(k) for name, k in zip(names, numbers)}
                self.verified(probes.rename_request(spec, mapping))

    def test_affine_chart_transport_preserves_power_metric(self):
        self.require_probes()
        rng = random.Random(107)
        charts = [(((1, 2), (0, 1)), (3, -2)), (((0, 1), (-1, 0)), (0, 0))]
        while len(charts) < 4:
            a, b, c, d = [rng.randint(-3, 3) for _ in range(4)]
            if a*d-b*c:
                charts.append((((a, b), (c, d)), (rng.randint(-2, 2), rng.randint(-2, 2))))
        for matrix, offset in charts:
            self.verified(probes.power_axis_request(chart=(matrix, offset)))

    def test_affine_chart_transport_preserves_spatial_incidence(self):
        self.require_probes()
        for chart in [(((1, 2), (0, 1)), (3, -2)), (((2, 1), (-1, 3)), (-2, 1))]:
            spec, cover = probes.desargues_request(chart=chart)
            certificate = engine.audit(spec, cover)
            self.assertEqual(certificate["status"], "PROVED", certificate)
            self.assertTrue(checker.verify(certificate))

    def test_curved_guard_wall_and_quadratic_root(self):
        self.require_probes()
        certificate = self.verified(probes.curved_guard_request())
        self.assertEqual(len(certificate["cover"]), 2)
        radical = self.verified(probes.quadratic_request())
        self.assertIn("line_circle", {n.get("op") for n in radical["cover"][0]["dag"]["nodes"]})


if __name__ == "__main__":
    unittest.main()
