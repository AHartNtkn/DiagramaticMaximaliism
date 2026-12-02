"""Mathematical regression and integration tests; run python -m unittest -v."""
import copy
import json
import pathlib
import unittest
from fractions import Fraction

ROOT = pathlib.Path(__file__).parent


class FiniteTests(unittest.TestCase):
    @staticmethod
    def probe(name):
        return json.loads((ROOT / 'probes' / name).read_text())

    def solve_checked(self, spec):
        from engine import solve
        from checker import check
        result = solve(spec)
        self.assertTrue(check(spec, result))
        return result

    def test_minimal_coupled_obstruction(self):
        spec = {
            'schema': 'q103.finite/1', 'id': 'three',
            'states': ['a', 'b', 'x'], 'legal': ['a', 'b'],
            'task': {'a': 'a', 'b': 'b'},
            'observation': {'a': 'a', 'b': 'b'},
            'geometry': {'a': ['0'], 'b': ['1']},
            'grid': '1', 'viewport': ['0', '1'],
            'views': [
                {'id': 'p', 'projection': {'a': '0', 'b': '1', 'x': '0'}},
                {'id': 'q', 'projection': {'a': '0', 'b': '1', 'x': '1'}}],
            'design': {'gestures': 'fixed'}}
        result = self.solve_checked(spec)
        self.assertEqual(result['status'], 'infeasible')
        self.assertEqual(result['counts']['generated'], 2)
        self.assertIn('finite_exhaustion', [x['kind'] for x in result['obstructions']])
        self.assertIn({'kind':'coupled_view_conflict','state':'x','requirements':[
            {'view':'p','value':'0','targets':['a']},
            {'view':'q','value':'1','targets':['b']}]}, result['obstructions'])

    def test_every_shipped_finite_probe(self):
        paths = list((ROOT / 'probes').glob('finite_*.json'))
        self.assertGreaterEqual(len(paths), 5)
        for path in paths:
            with self.subTest(probe=path.name):
                self.solve_checked(json.loads(path.read_text()))

    def test_required_probe_verdicts_and_hull_coordinates(self):
        from engine import solve
        hull = solve(self.probe('finite_01_hull.json'))
        self.assertEqual(hull['status'], 'strict_repair')
        self.assertEqual(hull['counts']['frontier'], 2)
        self.assertTrue(all(row['comparison']['relation']=='dominates' for row in hull['frontier']))
        conditioned = next(row for row in hull['frontier'] if row['audit']['quality']['grid_margin']=='1')
        self.assertEqual(conditioned['audit']['quality']['task_radius'], '1')
        self.assertEqual(conditioned['comparison']['changes']['grid_margin']['improvement'], '1')
        self.assertEqual(conditioned['comparison']['changes']['task_radius']['improvement'], '1/2')
        self.assertEqual(conditioned['audit']['quality']['unwarranted'], [])
        fiber = solve(self.probe('finite_02_fiber.json'))
        self.assertEqual(fiber['status'], 'tradeoff_only')
        self.assertEqual(len(fiber['frontier']), 2)
        self.assertTrue(all(row['comparison']['relation']=='incomparable' for row in fiber['frontier']))

    def test_arbitrary_identifier_renaming(self):
        from engine import solve
        spec = self.probe('finite_02_fiber.json')
        renaming = {'a':'ζ', 'b':'A-new', 'x':'diamond', 'pane':'other-view',
                    spec['id']:'arbitrary-new-id'}
        inverse = {v:k for k,v in renaming.items()}
        def change(value, mapping):
            if isinstance(value,str):
                return mapping.get(value,value)
            if isinstance(value,list):
                return [change(x,mapping) for x in value]
            if isinstance(value,dict):
                return {mapping.get(k,k):change(v,mapping) for k,v in value.items()}
            return value
        left = solve(spec)
        right = change(solve(change(spec,renaming)),inverse)
        self.assertEqual(left['counts'],right['counts'])
        self.assertEqual(left['status'],right['status'])
        # State-pair orientation is fixed by input order. Sort set-valued
        # coordinate lists after translating identifiers back.
        def profiles(report):
            rows = []
            for item in report['frontier']:
                q = item['audit']['quality']
                q = {k:sorted(v,key=lambda x:json.dumps(x,sort_keys=True)) if isinstance(v,list) else v
                     for k,v in q.items()}
                rows.append(json.dumps(q,sort_keys=True))
            return sorted(rows)
        self.assertEqual(profiles(left),profiles(right))

    def test_coordinate_permutation_invariance(self):
        from engine import solve
        # Two dimensions with asymmetric values rule out accidentally testing
        # an unchanged square or a one-dimensional chart.
        spec = self.probe('finite_02_fiber.json')
        spec['geometry'] = {'a':['0','1'],'b':['2','0']}
        spec['points'] = {'a':['0','1'],'b':['2','0'],'x':['1/2','1']}
        other = copy.deepcopy(spec)
        for field in ['geometry','points']:
            other[field] = {k:list(reversed(v)) for k,v in other[field].items()}
        def profiles(s):
            return sorted(json.dumps(row['audit']['quality'],sort_keys=True)
                          for row in solve(s)['frontier'])
        self.assertEqual(profiles(spec),profiles(other))

    def test_required_false_legal_law_is_unrepairable(self):
        spec = self.probe('finite_08_blank.json')
        spec['laws'] = [{'id':'false-at-fixed-state','truth':['a'],'required':True}]
        result = self.solve_checked(spec)
        self.assertEqual(result['status'],'infeasible')
        self.assertIn({'kind':'legal_law_counterexample','law':'false-at-fixed-state','state':'b'},
                      result['obstructions'])

    def test_exact_affine_feature_collision_cannot_be_scaled_away(self):
        spec = self.probe('finite_05_packing.json')
        spec['viewport']=['0','2']
        spec['geometry']={c:['0'] for c in spec['legal']}
        spec['design']['charts']='grid_extrema'
        result=self.solve_checked(spec)
        self.assertEqual(result['status'],'infeasible')
        self.assertEqual(sum(x['kind']=='affine_kernel' for x in result['obstructions']),3)

    def test_dimension_lift_is_certified_and_minimal(self):
        result=self.solve_checked(self.probe('finite_09_dimension.json'))
        self.assertEqual({row['audit']['quality']['dimension'] for row in result['frontier']},{2})
        self.assertIn({'kind':'packing','dimension':1,'task_classes':3,'cells':2},result['obstructions'])

    def test_half_open_quantizer_tie(self):
        from finite_engine import snap
        self.assertEqual(snap(Fraction(-1, 2), Fraction(1)), 0)
        self.assertEqual(snap(Fraction(1, 2), Fraction(1)), 1)
        self.assertEqual(snap(Fraction(-3, 2), Fraction(1)), -1)

    def test_float_rejected(self):
        from finite_input import loads
        for txt in ['{"x":0.5}', '{"x":NaN}', '{"x":Infinity}', '{"a":1,"a":2}']:
            with self.assertRaises(ValueError):
                loads(txt)

    def test_rational_output_is_reduced(self):
        from finite_input import normalize
        spec = {'schema':'q103.finite/1','id':'r','states':['s'],'legal':['s'],
                'task':{'s':'t'},'observation':{'s':'o'},'grid':'2/2',
                'viewport':['0','4/2'],'geometry':{'s':['2/2']},
                'baseline':{'repair':{'s':'s'}},'design':{'gestures':'fixed'}}
        self.assertEqual(normalize(spec)['geometry']['s'], ['1'])

    def test_blank_synthesis_derives_task_observation(self):
        spec = {'schema':'q103.finite/1','id':'blank','states':['a','b'],
                'legal':['a','b'],'task':{'a':'low','b':'high'},
                'grid':'1','viewport':['0','1']}
        result = self.solve_checked(spec)
        self.assertEqual(result['status'], 'synthesized')
        for row in result['frontier']:
            self.assertTrue(row['audit']['quality']['observation_adequate'])


if __name__ == '__main__':
    suite = unittest.defaultTestLoader.discover(str(ROOT), pattern='test_*.py')
    outcome = unittest.TextTestRunner(verbosity=2).run(suite)
    raise SystemExit(0 if outcome.wasSuccessful() else 1)
