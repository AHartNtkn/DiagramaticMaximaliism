"""Exact deterministic property checks, independent of the six probe themes."""
from fractions import Fraction
from random import Random
import unittest

import geometry as g
from model import semantic_key


class ExactProperties(unittest.TestCase):
    def test_projection_reflection_and_pythagoras_in_32_positive_metrics(self):
        random = Random(104)
        for trial in range(32):
            a, b, d = random.randrange(1, 5), random.randrange(-3, 4), random.randrange(1, 5)
            metric = [a * a, a * b, b * b + d * d]
            points = [[random.randrange(-4, 5), random.randrange(-4, 5)] for unused in range(3)]
            if points[0] == points[1]:
                points[1][0] += 1
            ctx = g.Context({'parameters': [], 'metric': metric, 'premises': {
                name: {'sort': 'Point', 'coordinates': coordinates}
                for name, coordinates in zip(('A', 'B', 'P'), points)}})
            p, q, source = (ctx.premises[name] for name in ('A', 'B', 'P'))
            line = ctx.construct('join', [p, q])
            foot = ctx.construct('project', [source, line])
            reflected = ctx.construct('reflect', [source, line])
            restored = ctx.construct('reflect', [reflected, line])
            direction = tuple(x - y for x, y in zip(q.data, p.data))
            residual = tuple(x - y for x, y in zip(source.data, foot.data))
            with self.subTest(trial=trial):
                self.assertTrue(all(g.formula_value(o['formula'], {}) for o in ctx.obligations))
                self.assertEqual(ctx.line_value(line, foot).evaluate({}), 0)
                self.assertEqual(ctx.dot(residual, direction).evaluate({}), 0)
                self.assertEqual((ctx.quadrance(source, p) - ctx.quadrance(source, foot) - ctx.quadrance(foot, p)).evaluate({}), 0)
                self.assertEqual([x.evaluate({}) for x in restored.data], [x.evaluate({}) for x in source.data])

    def test_affine_barycentric_parallel_and_polar_relations(self):
        ctx = g.Context({'parameters': [], 'premises': {
            'A': {'sort': 'Point', 'coordinates': [1, 2]},
            'B': {'sort': 'Point', 'coordinates': [3, -2]},
            'C': {'sort': 'Point', 'coordinates': [-4, 5]},
            'Q': {'sort': 'Conic', 'coefficients': [1, 0, 1, 0, 0, -5]}}})
        a, b, c = (ctx.premises[name] for name in ('A', 'B', 'C'))
        midpoint = ctx.construct('midpoint', [a, b])
        affine = ctx.construct('affine', [a, b], '1/2')
        barycenter = ctx.construct('barycenter', [a, b, c], ('1/3', '1/3', '1/3'))
        self.assertEqual(midpoint.key(), affine.key())
        self.assertEqual([v.evaluate({}) for v in barycenter.data], [Fraction(0), Fraction(5, 3)])
        line = ctx.construct('join', [a, b])
        parallel = ctx.construct('parallel', [c, line])
        self.assertEqual(ctx.line_value(parallel, c).evaluate({}), 0)
        self.assertEqual((line.data[0] * parallel.data[1] - line.data[1] * parallel.data[0]).evaluate({}), 0)
        polar = ctx.construct('polar', [a, ctx.premises['Q']])
        self.assertEqual(ctx.line_value(polar, a).evaluate({}), 0)

    def test_rational_function_identities_at_49_exact_assignments(self):
        x, y = g.RF.variable('x'), g.RF.variable('y')
        f = ((x + y) * (x - y)) / (1 + x ** 2)
        for a in range(-3, 4):
            for b in range(-3, 4):
                values = {'x': Fraction(a), 'y': Fraction(b)}
                self.assertEqual(f.evaluate(values), Fraction(a * a - b * b, 1 + a * a))

    def test_congruence_key_distinguishes_root_fields_and_canceled_poles(self):
        one = g.Context({'parameters': ['t'], 'premises': {}})
        two = g.Context({'parameters': ['t'], 'premises': {}})
        a, b = one.sqrt(g.RF(2)), two.sqrt(g.RF(3))
        pa, pb = g.Geometric('Point', (a, g.RF(0))), g.Geometric('Point', (b, g.RF(0)))
        self.assertEqual(pa.key(), pb.key())
        self.assertNotEqual(semantic_key(one, pa), semantic_key(two, pb))
        plain = g.Context({'parameters': ['t'], 'premises': {}})
        pole = g.Context({'parameters': ['t'], 'premises': {}})
        zero = g.Geometric('Point', (g.RF(0), g.RF(0)))
        canceled = pole.divide(g.RF(0), g.RF.variable('t'), 'original-pole')
        self.assertEqual(zero.key(), g.Geometric('Point', (canceled, g.RF(0))).key())
        self.assertNotEqual(semantic_key(plain, zero), semantic_key(pole, zero))


if __name__ == '__main__':
    unittest.main()
