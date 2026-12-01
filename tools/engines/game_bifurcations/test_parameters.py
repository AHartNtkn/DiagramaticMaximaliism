import unittest
from fractions import Fraction as F
from pathlib import Path
import json

class AlgebraTests(unittest.TestCase):
    def test_sqrt_two_field_and_order(self):
        from algebra import RealField
        K = RealField([-2,0,1],F(7,5),F(3,2))
        a = K.generator()
        self.assertEqual(a*a,2)
        self.assertTrue(a > F(7,5))
        self.assertTrue(a < F(3,2))
        self.assertEqual(1/a,a/2)
        self.assertEqual((1+a)/(1+a),1)
        self.assertEqual((a*a-2).to_json(),'0')

    def test_invalid_interval_rejected(self):
        from algebra import RealField
        with self.assertRaises(ValueError):
            RealField([-2,0,1],F(-2),F(2))
        with self.assertRaises(ValueError):
            RealField([-2,0,1],F(2),F(3))

    def test_root_sign_near_cancellation(self):
        from algebra import RealField
        K=RealField([-2,0,1],F(7,5),F(3,2))
        a=K.generator()
        self.assertTrue(a-F(665857,470832)<0)
        self.assertTrue(a-F(47321,33461)>0)
        with self.assertRaises(ZeroDivisionError):
            _=1/(a*a-2)

    def test_polynomial_roots_and_repeated_roots(self):
        from algebra import root_count
        self.assertEqual(root_count([4,0,-4,0,1],F(1),F(2)),1)
        self.assertEqual(root_count([-2,0,1],F(-2),F(2)),2)

class ParameterTests(unittest.TestCase):
    def test_family_labels_follow_the_normal_input_contract(self):
        from parameters import validate_family
        import copy
        spec=json.loads((Path(__file__).parent/'controls/atlas.json').read_text())
        bad=copy.deepcopy(spec);bad['players'][0]=17
        with self.assertRaises(ValueError):validate_family(bad)
        bad=copy.deepcopy(spec);bad['strategies'][0][0]=17
        with self.assertRaises(ValueError):validate_family(bad)
        good=copy.deepcopy(spec);good['players']=['',''];good['id']=''
        self.assertEqual(validate_family(good),(2,2))

    def test_overlapping_isolators_do_not_identify_distinct_roots(self):
        from algebra import RealField
        from parameters import compare_roots
        a=RealField([-2,0,1],F(-2),F(1)).generator()
        b=RealField([-2,0,1],F(-1),F(2)).generator()
        self.assertEqual(compare_roots(a,b),-1)

    def test_atlas_exact_jump_set(self):
        from parameters import analyze_family
        spec=json.loads((Path(__file__).parent/'controls/atlas.json').read_text())
        r=analyze_family(spec)
        self.assertEqual(r['sigma'],['2/3','3/2','5/3','7/3'])
        self.assertNotIn('1',r['sigma'])
        self.assertNotIn('2',r['sigma'])

    def test_degenerate_segment_threshold(self):
        from parameters import analyze_family
        spec=json.loads((Path(__file__).parent/'controls/domination_drag.json').read_text())
        r=analyze_family(spec)
        self.assertEqual(r['sigma'],['0'])
        center=next(x for x in r['points'] if x['t']=='0')
        self.assertEqual(center['signature']['cardinality'],'continuum')

    def test_algebraic_threshold_preserved(self):
        from parameters import analyze_family
        spec=json.loads((Path(__file__).parent/'controls/irrational_drag.json').read_text())
        r=analyze_family(spec)
        self.assertEqual(len(r['sigma']),1)
        self.assertEqual(r['sigma'][0]['field']['polynomial'],['-2','0','1'])
        center=next(x for x in r['points'] if isinstance(x['t'],dict))
        self.assertEqual(center['signature']['cardinality'],'continuum')

if __name__=='__main__':
    unittest.main()
