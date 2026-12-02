"""Exact algebraic regression tests for the Q114 producer."""
import importlib.util
import itertools
from fractions import Fraction as F
from pathlib import Path
import unittest


def producer():
    path = Path(__file__).with_name('engine.py')
    if not path.exists():
        raise AssertionError('engine.py must implement the exact auditor')
    spec = importlib.util.spec_from_file_location('q114_producer', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sample():
    return {'kind':'markov','states':['x','y','t','f'],
            'observations':['S','S','T','F'],
            'transitions':{'a':[[0,0,'1/3','2/3'],[0,0,'2/3','1/3'],[0,0,1,0],[0,0,0,1]]},
            'base_actions':['a'],'views':{'v':['S','S','T','F']},
            'repair_requests':[{'transition':'a','view':'v'}]}

class CoreTests(unittest.TestCase):
    def test_signed_denominator_rationals(self):
        e=producer()
        for text,value in [('1/+2',F(1,2)),('1/-2',F(-1,2)),('+1/-2',F(-1,2))]:
            self.assertEqual(e.rational(text),value)
        with self.assertRaises(ValueError): e.rational('1/-0')

    def test_lp_optimum_dual_and_redundancy(self):
        e=producer()
        z=e.solve_lp([[1,1]], [3], [[1,-1],[2,-2]], [0,0], [-1,-1])
        self.assertEqual(z['status'],'optimal')
        self.assertEqual(z['value'],F(-3))
        self.assertEqual(z['x'],[F(3,2),F(3,2)])
        self.assertEqual(-sum(a*b for a,b in zip([3],z['lambda']))-sum(a*b for a,b in zip([0,0],z['eta'])),F(-3))

    def test_lp_infeasible_and_unbounded(self):
        e=producer()
        z=e.solve_lp([[1],[-1]],[0,-1],[],[],[0])
        self.assertEqual(z['status'],'infeasible')
        self.assertLess(sum(a*b for a,b in zip([0,-1],z['lambda'])),0)
        z=e.solve_lp([],[],[],[],[-1])
        self.assertEqual(z['status'],'unbounded')
        self.assertGreater(z['ray'][0],0)

    def test_support_distribution_separation_and_minimal_enrichment(self):
        r=producer().audit({'version':1,'system':sample()})['system']
        self.assertIn(['x','y'],r['epistemic']['possibilistic']['E2']['partition'])
        self.assertNotIn(['x','y'],r['epistemic']['distributional']['E2']['partition'])
        a=r['views']['v']['transitions']['a']
        self.assertFalse(a['commutes'])
        self.assertEqual(len(a['refinement']),4)
        k=r['repairs'][0]
        self.assertEqual(k['status'],'optimal')
        self.assertEqual(F(k['l1']),F(2,3))
        self.assertEqual(set(k['pareto_ids']),{'enrich','kernel'})

    def test_infeasible_kernel_laws(self):
        s=sample(); n=4
        c=[0]*(n*n);c[2]=1;c[6]=-1
        s['repair_requests'][0]['laws']=[{'coefficients':c,'sense':'ge','rhs':'1/2'}]
        z=producer().audit({'version':1,'system':s})['system']['repairs'][0]
        self.assertEqual(z['status'],'infeasible')

    def test_relations_deadends_and_coupled_strictness(self):
        s={'kind':'relation','states':['x','y','z'],'observations':['0','0','1'],
           'transitions':{'a':[['x'],['y'],['z']],'b':[['z'],[],['z']]},
           'base_actions':['a'],'coupled_actions':['b'],'views':{'v':['0','0','1']}}
        r=producer().audit({'version':1,'system':s})['system']
        self.assertIsNone(r['epistemic']['distributional'])
        self.assertIn(['x','y'],r['epistemic']['possibilistic']['E2']['partition'])
        self.assertNotIn(['x','y'],r['epistemic']['possibilistic']['E3']['partition'])
        self.assertFalse(r['views']['v']['transitions']['b']['commutes'])

    def test_channel_commutation(self):
        s={'kind':'markov','states':['u','v'],'observations':['u','v'],
           'transitions':{'a':[[0,1],[1,0]]},'base_actions':['a'],
           'channel_requests':[{'transition':'a','channel':[[1,0],[0,1]]}]}
        z=producer().audit({'version':1,'system':s})['system']['channels'][0]
        self.assertEqual(z['status'],'optimal')
        self.assertEqual(z['quotient'],[['0','1'],['1','0']])

    def test_law_summary_descent_and_local_tier(self):
        c={'name':'coupling','distributions':[['1/2',0,0,'1/2'],[0,'1/2','1/2',0]],
           'summary':[[1,1,0,0],[0,0,1,1],[1,0,1,0],[0,1,0,1]],
           'laws':[{'name':'diagonal','coefficients':[1,0,0,1],'sense':'eq','rhs':1},
                   {'name':'mass','coefficients':[1,1,1,1],'sense':'eq','rhs':1}],
           'local_repairs':{'diagonal':[[1,0],[1,0]]}}
        r=producer().audit({'version':1,'law_catalogs':[c]})['law_catalogs'][0]
        self.assertFalse(r['laws'][0]['descends'])
        self.assertEqual(r['laws'][0]['tier'],'L')
        self.assertEqual(r['laws'][1]['tier'],'A')

    def test_summary_must_be_an_array(self):
        for bad in [{},'']:
            with self.assertRaises(ValueError):
                producer().audit({'version':1,'law_catalogs':[{'name':'x','distributions':[[1]],'summary':bad,'laws':[]}]})

    def test_float_and_false_rational_rejected(self):
        e=producer()
        for value in [0.25,True]:
            s=sample();s['transitions']['a'][0][2]=value
            with self.assertRaises((ValueError,TypeError)):
                e.audit({'version':1,'system':s})

if __name__=='__main__':
    unittest.main()
