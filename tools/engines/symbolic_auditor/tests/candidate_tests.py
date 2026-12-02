import copy
import pathlib
import unittest

BASE=pathlib.Path(__file__).resolve().parent.parent
NS={'__name__':'test_embedded'}
exec(compile((BASE/'checker.py').read_text(),str(BASE/'checker.py'),'exec'),NS)

def p(*terms):
    return sorted([list(t) for t in terms],key=lambda t:t[1:])

def atom(poly,op='>='):
    return {'op':op,'poly':poly}

def both(*fs):
    return {'op':'and','args':list(fs)}

X=p(('1',1,0));Y=p(('1',0,1));ONE=p(('1',0,0));ZERO=[]
BOX=both(atom(p(('1',0,0),('1',1,0))),atom(p(('1',0,0),('-1',1,0))),
         atom(p(('1',0,0),('1',0,1))),atom(p(('1',0,0),('-1',0,1))))

def candidate():
    return {'schema':'symbolic_candidate/1','id':'sample','contract':'same_task',
            'variables':['x','y'],'ambient':BOX,'legal':True,'semantics':[ZERO],
            'repair':[{'when':True,'value':[X,Y]}],'gestures':['segment','repair_segment'],
            'search_height':1,'cues':[{'id':'alignment','predicate':atom(Y,'='),'meaning':True}],
            'views':[],'margins':[]}

class CandidateBehavior(unittest.TestCase):
    def run_audit(self,s):
        return NS['audit_candidate'](s,NS['Evidence']())

    def test_accidental_line_and_exact_legal_drag(self):
        r=self.run_audit(candidate())
        self.assertFalse(r['cues'][0]['universal_on_legal']['holds'])
        self.assertEqual(r['cues'][0]['drag']['start'],['0','0'])
        self.assertEqual(r['cues'][0]['drag']['end'],['0','1'])
        self.assertTrue(r['cues'][0]['drag']['legality']['holds'])

    def test_invariant_exactly_on_parabola(self):
        s=candidate();s['legal']=atom(p(('-1',2,0),('1',0,1)),'=')
        s['repair']=[{'when':True,'value':[X,p(('1',2,0))]}]
        s['cues']=[{'id':'locus','predicate':s['legal'],'meaning':True}]
        r=self.run_audit(s)
        self.assertTrue(r['repair']['valid'])
        self.assertTrue(r['cues'][0]['universal_on_legal']['holds'])

    def test_curved_repair_noncommutation(self):
        s=candidate();s['legal']=atom(p(('-1',2,0),('1',0,1)),'=')
        s['repair']=[{'when':True,'value':[X,p(('1',2,0))]}]
        s['views']=[{'id':'second','coordinates':[1],'domain':True,
                     'repair':[{'when':True,'value':[p(('1',1))]}]}]
        r=self.run_audit(s)
        v=r['views'][0]
        self.assertFalse(v['commutes'])
        self.assertNotEqual(v['witness']['left'],v['witness']['right'])

    def test_clearance_collapse_and_quantization(self):
        s=candidate();s['margins']=[{'id':'edge','poly':p(('1',0,0),('-1',1,0)),
                 'lower_bound':'0','gradient_bound_squared':'1','perturbation':'1/10'}]
        r=self.run_audit(s)
        m=r['margins'][0]
        self.assertTrue(m['zero_infimum_certified'])
        self.assertFalse(m['quantization_safe'])

    def test_denominator_pole_invalidates_repair(self):
        s=candidate();s['repair']=[{'when':True,'value':[X,{'numerator':ONE,'denominator':Y}]}]
        r=self.run_audit(s)
        self.assertFalse(r['repair']['valid'])
        self.assertFalse(r['repair']['continuous_map']['holds'])

    def test_rational_curved_drag(self):
        s=candidate();s['legal']=atom(p(('-1',2,0),('1',0,1)),'=')
        s['repair']=[{'when':True,'value':[X,p(('1',2,0))]}]
        s['gestures']=['repair_segment']
        r=self.run_audit(s)
        self.assertEqual(r['cues'][0]['drag']['kind'],'repair_segment')
        self.assertTrue(r['cues'][0]['drag']['legality']['holds'])

    def test_global_boundary_on_curve_uses_graph_homeomorphism(self):
        s=candidate();s['legal']=atom(p(('-1',2,0),('1',0,1)),'=')
        s['repair']=[{'when':True,'value':[X,p(('1',2,0))]}]
        s['cues']=[{'id':'positive_parameter','predicate':atom(X,'>'),'meaning':True}]
        r=self.run_audit(s)
        boundary=r['cues'][0]['relative_boundary']
        self.assertEqual(boundary['method'],'graph_homeomorphism')
        self.assertEqual(len(boundary['strata']),1)
        self.assertEqual(boundary['strata'][0]['sample'],['0'])

    def test_full_plane_curved_boundary_is_certified(self):
        s=candidate();s['ambient']=True;s['repair']=None
        s['cues']=[{'id':'curve_side','predicate':atom(p(('-1',2,0),('1',0,1)),'>'),'meaning':True}]
        r=self.run_audit(s)
        boundary=r['cues'][0]['relative_boundary']
        self.assertEqual(boundary['method'],'regular_zero_level')
        self.assertEqual(sorted(c['dimension'] for c in boundary['strata']),[0,1,1])

    def test_repair_jacobian_bound(self):
        s=candidate();s['legal']=atom(p(('-1',2,0),('1',0,1)),'=')
        s['repair']=[{'when':True,'value':[X,p(('1',2,0))]}]
        s['repair_frobenius_bound_squared']='5'
        r=self.run_audit(s)
        self.assertEqual(r['conditioning']['status'],'CERTIFIED')
        s['repair_frobenius_bound_squared']='4'
        self.assertEqual(self.run_audit(s)['conditioning']['status'],'FROBENIUS_BOUND_REFUTED')

if __name__=='__main__':
    unittest.main()
