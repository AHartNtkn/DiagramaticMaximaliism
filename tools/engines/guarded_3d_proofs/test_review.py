"""Regression checks from independent mathematical and interface review."""
import json
import unittest
from copy import deepcopy

import engine
import checker
from model import Problem
from test_guarded import inverse_request


class ReviewTests(unittest.TestCase):
    def test_json_object_order_does_not_select_a_different_guard(self):
        spec = inverse_request()
        spec['guard_vocabulary']['always'] = True
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'],'PROVED')
        self.assertTrue(checker.verify(json.loads(json.dumps(certificate,sort_keys=True))))

    def test_json_object_order_does_not_change_support_tables(self):
        t = {'param':'t'}
        spec = {'version':'Q107/1','parameters':['t'],'domain':True,'premises':{},
                'axioms':{'Z':{'op':'>=','lhs':t,'rhs':0},'A':{'op':'<=','lhs':t,'rhs':0}},
                'policy':{'constructors':[],'max_depth':0},
                'claim':{'binders':[],'predicate':{'op':'=','lhs':t,'rhs':0}}}
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'],'PROVED')
        self.assertTrue(checker.verify(json.loads(json.dumps(certificate,sort_keys=True))))

    def test_premise_coordinate_declarations_do_not_depend_on_map_order(self):
        spec = inverse_request()
        spec['premises']['dependent'] = {'sort':'Point','coordinates':[['coord','O',0],0]}
        with self.assertRaises(ValueError):
            Problem(spec)

    def test_guard_rejection_is_itself_independently_verified(self):
        spec = inverse_request()
        spec['guard_vocabulary']['answer'] = deepcopy(spec['claim']['predicate'])
        certificate = engine.solve(spec)
        self.assertEqual(certificate['status'],'REJECTED_GUARD_LEAKAGE')
        self.assertTrue(checker.verify(certificate))

    def test_false_guard_leakage_allegation_is_rejected(self):
        certificate = {'version':'Q107-certificate/1','input':inverse_request(),
                       'status':'REJECTED_GUARD_LEAKAGE','reason':'not trusted evidence'}
        with self.assertRaises(ValueError):
            checker.verify(certificate)


if __name__ == '__main__':
    unittest.main()
