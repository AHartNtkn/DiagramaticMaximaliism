"""Exact geometric identities and singular-domain regressions for ambient lifts."""
from fractions import Fraction
from itertools import product
import unittest

from exact import decide
from geometry import AND, Context, atom, compile_formula, implies


def point(*coordinates):
    return {'sort': 'Point' if len(coordinates) == 2 else 'Point3',
            'coordinates': list(coordinates)}


def plane(*coefficients):
    return {'sort': 'Plane', 'coefficients': list(coefficients)}


def line3(point, direction):
    return {'sort': 'Line3', 'point': list(point), 'direction': list(direction)}


def construct(ctx, name, op, *args, option=None):
    result = ctx.construct(op, [ctx.ref(arg) for arg in args], option)
    ctx.bindings[name] = result
    return result


def coordinates(value):
    return tuple(x.evaluate({}) for x in value.data)


def domain(ctx):
    return AND(*(ob['formula'] for ob in ctx.obligations))


def valid(formula):
    variables, polynomials, expression = compile_formula(formula)
    return decide(polynomials, expression, len(variables))['universal']


class SpatialTests(unittest.TestCase):
    def test_lift_project_midpoint_quadrance(self):
        ctx = Context({'premises': {'A': point('1/3', -1), 'B': point(-1, 1, 8)}})
        construct(ctx, 'T', 'lift', 'A')
        m = construct(ctx, 'M', 'midpoint3', 'T', 'B')
        self.assertEqual(coordinates(m), (Fraction(-1, 3), 0, 4))
        self.assertEqual(coordinates(construct(ctx, 'N', 'project_xz', 'M')),
                         (Fraction(-1, 3), 4))
        self.assertEqual(coordinates(construct(ctx, 'A2', 'project_base', 'T')),
                         (Fraction(1, 3), -1))
        self.assertEqual(ctx.scalar(['coord3', 'T', 2]).evaluate({}), 0)
        self.assertEqual(ctx.scalar(['entry', 'M', 0]).evaluate({}), Fraction(-1, 3))
        self.assertEqual(ctx.scalar(['quadrance3', 'T', 'B']).evaluate({}),
                         Fraction(628, 9))
        self.assertIs(domain(ctx), True)

    def test_symbolic_power_identity_with_cross_metric(self):
        u, v = {'param': 'u'}, {'param': 'v'}
        ctx = Context({'parameters': ['u', 'v'], 'metric': [2, '1/2', 3],
                       'premises': {'A': point(u, v),
                                    'C': {'sort': 'Circle', 'center': ['3/2', -2],
                                          'radius_squared': '2/5'}}})
        construct(ctx, 'L', 'paraboloid', 'A')
        construct(ctx, 'H', 'power_plane', 'C')
        self.assertIs(atom(ctx.scalar(['plane_value', 'H', 'L'])
                           - ctx.scalar(['circle_value', 'C', 'A']), '='), True)
        self.assertIs(domain(ctx), True)

    def test_plane_intersection_has_no_coordinate_pivot(self):
        # Include every coordinate axis as the direction of intersection and
        # oblique normals; verify both a point and the direction of the line.
        normals = [(1, 0, 0), (0, 2, 0), (0, 0, -3), (1, 2, -3), (-2, 0, 1)]
        for a, b in product(normals, repeat=2):
            ctx = Context({'premises': {'H': plane(*a, -3), 'K': plane(*b, 2)}})
            line = construct(ctx, 'L', 'meet_plane_plane', 'H', 'K')
            base, direction = coordinates(line)[:3], coordinates(line)[3:]
            minors = [a[i]*b[j] - a[j]*b[i] for i, j in ((1, 2), (2, 0), (0, 1))]
            if not any(minors):
                self.assertIs(domain(ctx), False)
                continue
            self.assertIs(domain(ctx), True)
            self.assertEqual(direction, tuple(minors))
            self.assertEqual(sum(x*y for x, y in zip(a, base)), 3)
            self.assertEqual(sum(x*y for x, y in zip(b, base)), -2)
            self.assertEqual(sum(x*y for x, y in zip(base, direction)), 0)

    def test_plane_join_line_join_restriction_projection(self):
        ctx = Context({'premises': {'A': point(2, 0, 0), 'B': point(0, 2, 0),
                                    'C': point(0, 0, 2), 'P': point(0, 0),
                                    'S': point(1, 0, 0)}})
        construct(ctx, 'H', 'join_plane', 'A', 'B', 'C')
        construct(ctx, 'L', 'join3', 'A', 'B')
        for name in ('A', 'B', 'C'):
            self.assertEqual(ctx.scalar(['plane_value', 'H', name]).evaluate({}), 0)
        self.assertTrue(all(ctx.scalar(['line3_residual', 'L', 'B', i]).evaluate({}) == 0
                            for i in range(3)))
        self.assertEqual(ctx.scalar(['line3_residual', 'L', 'S', 2]).evaluate({}), -2)
        for name, op, argument in [('U', 'project_line_base', 'L'), ('V', 'restrict_plane', 'H')]:
            construct(ctx, name, op, argument)
            construct(ctx, 'A2', 'project_base', 'A')
            self.assertEqual(ctx.scalar(['line_value', name, 'A2']).evaluate({}), 0)
            self.assertNotEqual(ctx.scalar(['line_value', name, 'P']).evaluate({}), 0)
        self.assertIs(domain(ctx), True)

    def test_perpendicular_and_foot_agree_with_meet(self):
        ctx = Context({'metric': [7, 2, 9],
                       'premises': {'P': point(2, 2, 3), 'H': plane(2, -1, 1, -1)}})
        l = construct(ctx, 'L', 'perpendicular3', 'P', 'H')
        self.assertEqual(coordinates(l)[3:], (2, -1, 1))
        m = construct(ctx, 'M', 'meet_line_plane', 'L', 'H')
        n = construct(ctx, 'N', 'project3', 'P', 'H')
        self.assertEqual(coordinates(m), (Fraction(2, 3), Fraction(8, 3), Fraction(7, 3)))
        self.assertEqual(coordinates(m), coordinates(n))
        self.assertIs(domain(ctx), True)

    def test_two_spatial_lines_meet_only_at_a_unique_finite_point(self):
        lines = {'L': line3((1, 2, -1), (1, -1, 2)),
                 'M': line3((3, 2, 7), (0, 1, 2)),
                 'skew': line3((3, 2, 8), (0, 1, 2)),
                 'parallel': line3((3, 2, 8), (2, -2, 4))}
        for name in ['M', 'skew', 'parallel', 'L']:
            with self.subTest(name=name):
                ctx = Context({'premises': lines})
                meet = construct(ctx, 'X', 'meet_line_line3', 'L', name)
                if name == 'M':
                    self.assertIs(domain(ctx), True)
                    self.assertEqual(coordinates(meet), (3, 0, 3))
                else:
                    self.assertIs(domain(ctx), False)

    def test_singular_premises_and_constructions(self):
        records = {'A': point(0, 0, 0), 'B': point(0, 0, 1), 'C': point(0, 0, 2),
                   'H': plane(0, 0, 1, -1), 'K': plane(0, 0, 1, 0),
                   'L': line3((0, 0, 0), (1, 0, 0)),
                   'V': line3((0, 0, 0), (0, 0, 1))}
        for op, args in [('join3', ('A', 'A')), ('join_plane', ('A', 'B', 'C')),
                         ('meet_plane_plane', ('H', 'H')), ('meet_plane_plane', ('H', 'K')),
                         ('meet_line_plane', ('L', 'H')), ('meet_line_plane', ('L', 'K')),
                         ('restrict_plane', ('H',)), ('restrict_plane', ('K',)),
                         ('project_line_base', ('V',))]:
            with self.subTest(op=op, args=args):
                ctx = Context({'premises': records})
                construct(ctx, 'out', op, *args)
                self.assertIs(domain(ctx), False)
        for record in [plane(0, 0, 0, 1), line3((0, 0, 1), (0, 0, 0))]:
            self.assertIs(domain(Context({'premises': {'X': record}})), False)

    def test_cancelled_meet_parameter_preserves_singular_wall(self):
        t = {'param': 't'}
        ctx = Context({'parameters': ['t'],
                       'premises': {'L': line3((0, 0, 0), (1, 0, t)),
                                    'H': plane(0, 0, 1, ['neg', t])}})
        m = construct(ctx, 'M', 'meet_line_plane', 'L', 'H')
        self.assertEqual(tuple(x.evaluate({}) for x in m.data[:2]), (1, 0))
        nz = atom(ctx.scalar(t), '!=')
        self.assertTrue(valid(implies(nz, domain(ctx))))
        self.assertTrue(valid(implies(domain(ctx), nz)))

    def test_quadratic_root_survives_ambient_lift(self):
        ctx = Context({'premises': {'L': {'sort': 'Line', 'coefficients': [0, 1, 0]},
                                    'C': {'sort': 'Circle', 'center': [0, 0], 'radius_squared': 2}}})
        construct(ctx, 'B', 'line_circle', 'L', 'C', option='+')
        construct(ctx, 'P', 'paraboloid', 'B')
        self.assertEqual(len(ctx.roots), 1)
        self.assertTrue(valid(implies(ctx.graph(), atom(ctx.scalar(['coord3', 'P', 2]) - 2, '='))))
        self.assertIs(domain(ctx), True)

    def test_sort_and_observation_validation(self):
        ctx = Context({'premises': {'A': point(0, 0), 'B': point(0, 0, 0)}})
        for expr in [['coord3', 'B', 3], ['coord3', 'B', True], ['coord3', 'A', 1],
                     ['line3_residual', 'B', 'B', 0], ['plane_value', 'B', 'A'],
                     ['quadrance3', 'A', 'B'], ['entry', 'B', -1], ['entry', 'B', False],
                     ['entry', 'B', 3], ['entry', 'unknown', 0]]:
            with self.assertRaises(ValueError):
                ctx.scalar(expr)
        with self.assertRaises(ValueError):
            construct(ctx, 'P', 'join3', 'A', 'B')
        for record in [point(1, 2, 3, 4), plane(1, 2, 3), line3((1, 2), (3, 4, 5))]:
            with self.assertRaises(ValueError):
                Context({'premises': {'X': record}})


if __name__ == '__main__':
    unittest.main()
