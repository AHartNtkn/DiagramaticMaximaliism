import copy
import json
import unittest
from fractions import Fraction as F
try:
    import synthesizer as s
except ImportError:
    s = None


def fixture():
    return {'schema':'q72-1', 'id':'unit', 'title':'unit',
            'variables':['x','y'], 'bounds':[[-2,2],[-2,2]], 'eta':'1/4',
            'walls':[{'id':'vertical','expr':'x','scale':1}],
            'facts':[{'id':'positive','guard':{'wall':'vertical','in':[1]}}],
            'samples':[{'id':'p','point':[1,0]}],
            'paths':[{'id':'cross','vertices':[[-1,0],[1,0]],'invariants':[]}],
            'homotopies':[{'id':'avoid_origin','candidates':[
                {'vertices':[[-1,0],[1,0]]},
                {'vertices':[[-1,0],[-1,1],[1,1],[1,0]]}],
                'invariants':[{'id':'separation','expr':['add',['pow','x',2],['pow','y',2]],'relation':'>'}]}],
            'traces':[{'id':'jitter','points':[[-1,0],['1/8',0],['-1/8',0],[1,0]]}],
            'corners':[{'id':'swap_square','kind':'finite_action','degree':2,
                        'generators':{'s':[1,0]},'lhs':['s','s'],'rhs':[],
                        'expect':'equal','inverses':[['s','s']]}],
            'scene':{},'notes':[]}


class SynthesisTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(s, 'The synthesizer must be implemented')

    def test_complete_interval_collision_rejected_and_detour_selected(self):
        c=s.compile_spec(fixture())
        self.assertEqual(c['homotopies'][0]['selected'],1)
        self.assertFalse(c['homotopies'][0]['candidates'][0]['legal'])
        self.assertEqual(c['homotopies'][0]['candidates'][0]['edges'][0]['invariants'][0]['analysis']['signs'],[0,1])

    def test_exact_wall_and_positive_clearance(self):
        c=s.compile_spec(fixture())
        self.assertEqual(c['samples'][0]['patch_radius'],'1/2')
        self.assertEqual(c['paths'][0]['edges'][0]['walls'][0]['analysis']['roots'],
                         [{'exact':'1/2','interval':['1/2','1/2'],'multiplicity':1,'event':'crossing'}])

    def test_hysteresis_no_fixed_jitter_toggle(self):
        states=s.compile_spec(fixture())['traces'][0]['states']
        self.assertEqual([q['retained_signs'] for q in states],[[-1],[-1],[-1],[1]])

    def test_tangent_endpoint_and_wall_following(self):
        self.assertEqual(s.analyze([F(1,4),F(-1),F(1)])['roots'][0]['multiplicity'],2)
        self.assertEqual(s.analyze([F(0),F(1),F(-1)])['signs'],[0,1])
        self.assertEqual(s.analyze([])['kind'],'identically_zero')

    def test_irrational_events_and_multiple_roots(self):
        roots=s.analyze([F(-1,2),F(0),F(1)])['roots']
        self.assertEqual(roots,[{'exact':None,'interval':['0','1'],'multiplicity':1,'event':'crossing'}])
        # (t-1/4)^2(t-3/4)
        result=s.analyze([F(-3,64),F(7,16),F(-5,4),F(1)])
        self.assertEqual([r['exact'] for r in result['roots']],['1/4','3/4'])
        self.assertEqual([r['multiplicity'] for r in result['roots']],[2,1])

    def test_finite_corner_checks_all_states(self):
        record=s.compile_spec(fixture())['corners'][0]
        self.assertTrue(record['holds'])
        self.assertEqual(record['lhs'],[0,1])

    def test_domain_name_does_not_affect_math(self):
        spec=fixture(); x=s.compile_spec(spec)
        spec['id']='renamed_without_semantic_meaning'; spec['title']='different'
        y=s.compile_spec(spec)
        x.pop('spec_sha256');y.pop('spec_sha256')
        self.assertEqual(x,y)

    def test_candidate_paths_must_implement_the_same_endpoint_transition(self):
        spec=fixture()
        spec['homotopies'][0]['candidates'][1]['vertices'][-1]=[0,1]
        with self.assertRaises(ValueError):
            s.compile_spec(spec)

    def test_exact_root_isolation_does_not_depend_on_python_recursion_limit(self):
        tiny=F(1,2**1100)
        result=s.analyze([F(0),-tiny,F(1)])
        self.assertEqual([r['exact'] for r in result['roots']],['0',str(tiny)])

    def test_geometric_corner_requires_legal_bound_paths(self):
        spec=fixture()
        spec['paths'][0]['invariants']=[{'id':'false','expr':-1,'relation':'>'}]
        spec['event_rules']=[{'wall':'vertical','action':'s'}]
        spec['corners']=[{'id':'illegal_geometric_claim','kind':'finite_action','degree':2,
                         'generators':{'s':[1,0]},'lhs':['s'],'rhs':['s'],'expect':'equal',
                         'lhs_path':'cross','rhs_path':'cross'}]
        corner=s.compile_spec(spec)['corners'][0]
        self.assertFalse(corner['path_binding']['holds'])
        self.assertFalse(corner['holds'])


if __name__=='__main__':
    unittest.main()
