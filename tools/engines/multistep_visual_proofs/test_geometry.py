import importlib.util
import unittest
from fractions import Fraction


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('geometry'), 'typed geometric interpreter must exist')
        import geometry
        self.g = geometry

    def test_projection_is_exact_and_multistep(self):
        g = self.g
        spec = {'parameters': ['t'], 'premises': {
            'A': {'sort': 'Point', 'coordinates': [0, 0]},
            'B': {'sort': 'Point', 'coordinates': [1, {'param': 't'}]},
            'P': {'sort': 'Point', 'coordinates': [0, 1]}}}
        c = g.Context(spec)
        a, b, p = (c.premises[x] for x in ('A', 'B', 'P'))
        line = c.construct('join', [a, b])
        foot = c.construct('project', [p, line])
        self.assertEqual([v.evaluate({'t': Fraction(2)}) for v in foot.data], [Fraction(2, 5), Fraction(4, 5)])
        self.assertTrue(c.obligations)

    def test_reflection_and_perpendicular(self):
        g = self.g
        c = g.Context({'parameters': [], 'premises': {
            'P': {'sort': 'Point', 'coordinates': [2, 3]},
            'L': {'sort': 'Line', 'coefficients': [0, 1, -1]}}})
        p, line = c.premises['P'], c.premises['L']
        reflected = c.construct('reflect', [p, line])
        self.assertEqual([v.evaluate({}) for v in reflected.data], [Fraction(2), Fraction(-1)])
        perp = c.construct('perpendicular', [p, line])
        self.assertEqual(c.line_value(perp, p).evaluate({}), 0)

    def test_cancelled_denominator_guard_survives(self):
        g = self.g
        c = g.Context({'parameters': ['t'], 'premises': {}})
        value = c.scalar(['/', {'param': 't'}, {'param': 't'}])
        self.assertEqual(value.evaluate({'t': Fraction(2)}), 1)
        self.assertTrue(any(not g.formula_value(o['formula'], {'t': Fraction(0)}) for o in c.obligations))

    def test_circle_intersection_keeps_algebraic_branch(self):
        g = self.g
        c = g.Context({'parameters': [], 'premises': {
            'A': {'sort': 'Point', 'coordinates': [0, 0]},
            'B': {'sort': 'Point', 'coordinates': [1, 0]}}})
        a, b = c.premises['A'], c.premises['B']
        left, right = c.construct('circle', [a, b]), c.construct('circle', [b, a])
        w = c.construct('circle_circle', [left, right], '+')
        self.assertEqual(w.sort, 'Point')
        self.assertEqual(len(c.roots), 1)
        self.assertEqual(c.roots[0]['radicand'].evaluate({}), Fraction(12))

    def test_tangent_branch_is_defined(self):
        g = self.g
        c = g.Context({'parameters': [], 'premises': {
            'L': {'sort': 'Line', 'coefficients': [0, 1, -1]},
            'C': {'sort': 'Circle', 'center': [0, 0], 'radius_squared': 1}}})
        w = c.construct('line_circle', [c.premises['L'], c.premises['C']], '+')
        self.assertEqual([v.evaluate({}) for v in w.data], [0, 1])
        self.assertTrue(all(g.formula_value(o['formula'], {}) for o in c.obligations))

    def test_empty_circle_intersection_has_failed_guard(self):
        g = self.g
        c = g.Context({'parameters': [], 'premises': {
            'L': {'sort': 'Line', 'coefficients': [0, 1, -2]},
            'C': {'sort': 'Circle', 'center': [0, 0], 'radius_squared': 1}}})
        c.construct('line_circle', [c.premises['L'], c.premises['C']], '+')
        self.assertTrue(any(not g.formula_value(o['formula'], {}) for o in c.obligations))

    def test_float_rejected(self):
        g = self.g
        from model import read_json
        with self.assertRaises(ValueError):
            read_json('{"parameters": [], "premises": {"A": {"sort": "Point", "coordinates": [0.1, 0]}}}')


if __name__ == '__main__':
    unittest.main()
