import importlib.util
import unittest


def rational(rows):
    return [[[x,1] for x in row] for row in rows]


class CouplingTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('coupling'),'coupling implementation is required')
        import coupling
        self.m=coupling

    def action(self, simplex):
        spec={'sorts':[{'id':'g','elements':['a','b','c']},{'id':'x','elements':['u','v','w']}],
              'policy':{'coupling':['affine','lattice','permute','simplex','matrix_action','projective']}}
        op={'id':'act','inputs':['g','x'],'output':'x','table':[(g+x)%3 for g in range(3) for x in range(3)]}
        group={'family':'permutation','dimension':3,'domain':{'kind':'permutation','degree':3},
               'coordinates':[[(i+g)%3 for i in range(3)] for g in range(3)]}
        target={'family':'affine','dimension':2 if simplex else 1,'domain':{'kind':'Q'},
                'coordinates':rational([[0,0],[1,0],[0,1]] if simplex else [[0],[1],[2]])}
        selected={'g':[{'partition':[0,1,2],'candidate':group}],
                  'x':[{'partition':[0,1,2],'candidate':target}]}
        return spec,op,selected

    def test_three_cycle_line_obstruction(self):
        report=self.m.discover(*self.action(False))
        self.assertEqual(report['plans'],[])
        self.assertTrue(any(x['kind']=='rational_line_cycle' for x in report['obstructions']))

    def test_three_cycle_simplex_coupling(self):
        spec,op,selected=self.action(True)
        report=self.m.discover(spec,op,selected)
        self.assertTrue(any('simplex' in self.m.support(p) for p in report['plans']))
        for p in report['plans']:
            self.assertTrue(self.m.plan_matches(spec,op,selected,p))

    def test_exact_affine_morphism_and_nonaffine_control(self):
        spec={'sorts':[{'id':'a','elements':['0','1','2']},{'id':'b','elements':['z','o','t']}],
              'policy':{'coupling':['affine']}}
        a={'family':'affine','dimension':1,'domain':{'kind':'Q'},'coordinates':rational([[0],[1],[2]])}
        b={'family':'affine','dimension':1,'domain':{'kind':'Q'},'coordinates':rational([[2],[5],[8]])}
        selected={s:[{'partition':[0,1,2],'candidate':c}] for s,c in [('a',a),('b',b)]}
        op={'id':'f','inputs':['a'],'output':'b','table':[0,1,2]}
        self.assertTrue(self.m.discover(spec,op,selected)['plans'])
        op['table']=[0,2,1]
        self.assertEqual(self.m.discover(spec,op,selected)['plans'],[])

    def test_constant_and_projection_need_no_extra_grammar(self):
        spec,op,selected=self.action(False)
        op['table']=[x for g in range(3) for x in range(3)]
        report=self.m.discover(spec,op,selected)
        self.assertEqual(len(report['plans']),1)
        self.assertEqual(self.m.support(report['plans'][0]),set())

    def test_monotone_selector_rejects_reversal(self):
        spec={'sorts':[{'id':'a','elements':['0','1','2']},{'id':'b','elements':['z','o','t']}],
              'policy':{'coupling':['lattice']}}
        c={'family':'chain','dimension':1,'domain':{'kind':'chain_product','lengths':[3]},
           'coordinates':[[0],[1],[2]]}
        selected={s:[{'partition':[0,1,2],'candidate':c}] for s in ['a','b']}
        op={'id':'f','inputs':['a'],'output':'b','table':[2,1,0]}
        self.assertEqual(self.m.discover(spec,op,selected)['plans'],[])

    def test_unsigned_coordinate_action_on_boolean_geometry(self):
        spec={'sorts':[{'id':'g','elements':['e','s']},{'id':'x','elements':['a','b','c','d']}],
              'policy':{'coupling':['permute']}}
        g={'family':'permutation','dimension':2,'domain':{'kind':'permutation','degree':2},
           'coordinates':[[0,1],[1,0]]}
        x={'family':'boolean','dimension':2,'domain':{'kind':'chain_product','lengths':[2,2]},
           'coordinates':[[0,0],[1,0],[0,1],[1,1]]}
        selected={'g':[{'partition':[0,1],'candidate':g}],
                  'x':[{'partition':[0,1,2,3],'candidate':x}]}
        op={'id':'a','inputs':['g','x'],'output':'x','table':[0,1,2,3,0,2,1,3]}
        result=self.m.discover(spec,op,selected)
        self.assertEqual([self.m.support(p) for p in result['plans']],[{'permute'}])
        self.assertTrue(self.m.plan_matches(spec,op,selected,result['plans'][0]))

    def test_orthogonal_reflection_uses_rational_center(self):
        spec={'sorts':[{'id':'g','elements':['e','s']},{'id':'x','elements':['a','b']}],
              'policy':{'coupling':['matrix_action']}}
        g={'family':'orthogonal','dimension':1,
           'domain':{'kind':'orthogonal_blocks','field':'Q','blocks':[{'size':1,'gram':[[[2,1]]]}]},
           'coordinates':rational([[1],[-1]])}
        x={'family':'affine','dimension':1,'domain':{'kind':'Q'},'coordinates':rational([[0],[2]])}
        selected={'g':[{'partition':[0,1],'candidate':g}],
                  'x':[{'partition':[0,1],'candidate':x}]}
        op={'id':'a','inputs':['g','x'],'output':'x','table':[0,1,1,0]}
        result=self.m.discover(spec,op,selected)
        self.assertEqual([self.m.support(p) for p in result['plans']],[{'matrix_action'}])
        self.assertEqual(result['plans'][0]['components'][0]['offset'],[[1,1]])
        self.assertTrue(self.m.plan_matches(spec,op,selected,result['plans'][0]))

    def test_projective_morphism_is_derived_from_a_frame(self):
        from itertools import product
        points=[list(p) for p in product(range(2),repeat=3) if any(p)]
        changed=[[v[0]^v[1],v[1],v[2]] for v in points]
        domain={'kind':'projective','field':'Fp','characteristic':2,'vector_dimension':3,
                'projective_dimension':2,'normalization':'first_nonzero_one'}
        a={'family':'projective','dimension':3,'domain':domain,'coordinates':points}
        b={'family':'projective','dimension':3,'domain':domain,'coordinates':changed}
        spec={'sorts':[{'id':s,'elements':[str(i) for i in range(7)]} for s in ['a','b']],
              'policy':{'coupling':['projective']}}
        selected={s:[{'partition':list(range(7)),'candidate':c}] for s,c in [('a',a),('b',b)]}
        op={'id':'f','inputs':['a'],'output':'b','table':list(range(7))}
        result=self.m.discover(spec,op,selected)
        self.assertEqual([self.m.support(p) for p in result['plans']],[{'projective'}])
        self.assertTrue(self.m.plan_matches(spec,op,selected,result['plans'][0]))
        op['table']=[0]*6+[1]
        self.assertEqual(self.m.discover(spec,op,selected)['plans'],[])


if __name__=='__main__':
    unittest.main()
