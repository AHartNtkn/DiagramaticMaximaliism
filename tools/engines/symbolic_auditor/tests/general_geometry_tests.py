import json
from pathlib import Path
import unittest

HERE=Path(__file__).resolve().parent
API={'__name__':'test_embedded'}
if (HERE.parent/'checker.py').exists():
    exec((HERE.parent/'checker.py').read_text(),API)
else:
    for name in ('kernel.py','common.py','candidate.py','synthesis.py'):
        exec((HERE/name).read_text(),API)

def p(*terms):
    return sorted([list(t) for t in terms],key=lambda t:t[1:])

def candidate(n):
    return {'schema':'symbolic_candidate/1','id':'generic','contract':'generic',
            'variables':['x'+str(i) for i in range(n)],'ambient':True,'legal':True,
            'semantics':[],'repair':[{'when':True,'value':[p(('1',*[int(i==j) for j in range(n)]))
                                                            for i in range(n)]}],
            'gestures':[],'search_height':1,'cues':[],'views':[],'margins':[]}

class GeneralGeometry(unittest.TestCase):
    def test_three_dimensional_retraction_and_oblique_projection(self):
        spec=candidate(3)
        z=p(('1',0,0,1))
        spec['legal']={'op':'=','poly':z}
        spec['repair'][0]['value'][2]=[]
        spec['cues']=[{'id':'plane','predicate':spec['legal'],'meaning':True}]
        spec['views']=[{'id':'sum','dimension':1,'projection':[{'when':True,'value':[p(('1',1,0,0),('1',0,1,0))]}],
                        'domain':True,'repair':[{'when':True,'value':[p(('1',1))]}]}]
        report=API['audit_candidate'](spec,API['Evidence']())
        self.assertTrue(report['repair']['valid'])
        self.assertTrue(report['cues'][0]['universal_on_legal']['holds'])
        self.assertTrue(report['views'][0]['commutes'])

    def test_noncoordinate_projection_has_exact_noncommutation_witness(self):
        spec=candidate(2)
        spec['legal']={'op':'=','poly':p(('1',0,1))}
        spec['repair'][0]['value'][1]=[]
        spec['views']=[{'id':'sum','dimension':1,'projection':[{'when':True,'value':[p(('1',1,0),('1',0,1))]}],
                        'domain':True,'repair':[{'when':True,'value':[p(('1',1))]}]}]
        report=API['audit_candidate'](spec,API['Evidence']())['views'][0]
        self.assertFalse(report['commutes'])
        self.assertEqual(report['witness']['state'],['0','1'])
        self.assertEqual(report['witness']['left'],['0'])
        self.assertEqual(report['witness']['right'],['1'])
        self.assertTrue(report['projected_legal_retraction']['holds'])

    def test_noncommutation_does_not_certify_the_view_repair(self):
        spec=candidate(1)
        spec['legal']={'op':'=','poly':p(('1',1))}
        spec['repair'][0]['value'][0]=[]
        spec['views']=[{'id':'identity','coordinates':[0],'domain':True,
                       'repair':[{'when':True,'value':[p(('1',1))]}]}]
        report=API['audit_candidate'](spec,API['Evidence']())['views'][0]
        self.assertFalse(report['commutes'])
        self.assertFalse(report['projected_legal_retraction']['holds'])
        self.assertFalse(report['projected_legal_retraction']['image_range']['holds'])

    def test_projection_original_denominator_is_not_cancelled_away(self):
        spec=candidate(1)
        spec['views']=[{'id':'pole','dimension':1,'projection':[{'when':True,'value':[
                         {'numerator':p(('1',1)),'denominator':p(('1',1))}]}],
                       'domain':True,'repair':[{'when':True,'value':[p(('1',1))]}]}]
        report=API['audit_candidate'](spec,API['Evidence']())['views'][0]
        self.assertEqual(report['status'],'INVALID_REPAIR_OR_VIEW')
        self.assertFalse(report['projection_map']['holds'])

    def test_rational_projection_inactive_composition_pole_is_skipped(self):
        spec=candidate(1)
        spec['ambient']={'op':'=','poly':p(('1',1))}
        spec['views']=[{'id':'inactive','dimension':1,'projection':[
            {'when':{'op':'<=','poly':p(('1',1))},'value':[[]]},
            {'when':{'op':'>=','poly':p(('-1',0),('1',1))},'value':[
                {'numerator':p(('1',0)),'denominator':p(('1',1))}]}],
            'domain':True,'repair':[{'when':True,'value':[p(('1',1))]}]}]
        report=API['audit_candidate'](spec,API['Evidence']())['views'][0]
        self.assertTrue(report['commutes'])

    def test_three_variable_free_proof(self):
        n=3
        zero=[];one=p(('1',0,0,0))
        spec={'schema':'free_proof_synthesis/1','id':'three_parameters',
              'parameters':['a','b','c'],'layout':[],
              'claim':{'domain':True,'target':{'op':'>=','poly':p(('1',2,0,0))}},
              'policy':{'coordinate_grammar':{'constants':['0','1'],'coefficients':['0','1'],'max_terms':1},
                        'observations':['coord'],'wrappers':{'operations':['square'],'max_depth':1},
                        'gram':[[one,zero],[zero,one]],'axioms':[],'active_axioms':[]}}
        report=API['synthesize_claim'](spec,API['Evidence']())
        self.assertEqual(report['status'],'CERTIFIED_FREE_THEOREM')
        self.assertEqual(report['minimal_supports'],[[]])

    def test_quantifier_suffix_is_not_reordered(self):
        n=2
        f=API['atom'](API['poly'](p(('-1',1,0),('1',0,1)),n),'>')
        evidence=API['Evidence']()
        _,first,_=evidence.quantified(f,n,['forall','exists'])
        _,second,_=evidence.quantified(f,n,['exists','forall'])
        self.assertTrue(first[0]['truth'])
        self.assertFalse(second[0]['truth'])

if __name__=='__main__':
    unittest.main()
