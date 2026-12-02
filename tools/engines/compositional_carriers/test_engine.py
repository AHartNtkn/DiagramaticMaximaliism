import importlib.util
import unittest


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('engine'),'engine implementation is required')
        import engine
        self.e=engine

    def test_singleton_has_faithful_zero_dimension(self):
        s={'schema':'q106.spec/1','sorts':[{'id':'s','elements':['x']}],
           'operations':[{'id':'u','inputs':['s'],'output':'s','table':[0]}],
           'relations':[],'policy':{'families':[]}}
        c=self.e.compile_spec(s)
        self.assertEqual(len(c['frontier']),1)
        self.assertEqual(c['candidates'][c['frontier'][0]]['cost'],[0,-1,0,1,0])

    def test_exact_frontier_compares_all_axes_and_grammar_inclusion(self):
        a={'cost':[1,-2,0,1,0],'grammar':['family:affine']}
        b={'cost':[2,-2,0,1,0],'grammar':['family:affine']}
        d={'cost':[1,-2,-1,1,0],'grammar':['family:affine','coupling:affine']}
        self.assertTrue(self.e.dominates(a,b))
        self.assertFalse(self.e.dominates(a,d))
        self.assertFalse(self.e.dominates(d,a))
        self.assertEqual(self.e.frontier([a,b,d]),[0,2])

    def test_unsupported_catalogue_is_explicit_empty(self):
        s={'schema':'q106.spec/1','sorts':[{'id':'s','elements':['x','y']}],
           'operations':[],'relations':[],'policy':{'families':[]}}
        c=self.e.compile_spec(s)
        self.assertEqual(c['candidates'],[])
        self.assertEqual(c['frontier'],[])
        self.assertEqual(c['obstructions'][0]['kind'],'joint_catalogue_empty')

    def test_relational_failure_never_claimed_factorwise_native(self):
        from test_structure import StructuralTests
        s=StructuralTests().chain()
        s['policy'].update(families=['birkhoff','boolean','chain'],max_factors=2)
        c=self.e.compile_spec(s)
        structure=c['structure']['sorts'][0]
        for candidate in c['candidates']:
            d=structure['decompositions'][candidate['sorts'][0]['decomposition']]
            if not d['relations'][0]['lifts']:
                self.assertFalse(any(r['id']=='r' and r['descriptor']['kind']=='factorwise'
                                     for r in candidate['native_relations']))


if __name__=='__main__':
    unittest.main()
