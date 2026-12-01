import copy
import importlib.util
import unittest
from fractions import Fraction as F
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def scene():
    return {'schema':'q75.instance.v1','id':'unit','world':'test','title':'Unit',
            'points':[{'id':'a','xy':['0','0']},{'id':'b','xy':['1','0']},{'id':'c','xy':['0','1']}],
            'lines':[{'id':'x','abc':['1','0','0']}],
            'predicates':[{'id':'orient','kind':'orientation','points':['a','b','c'],'sign':1}],
            'charts':[{'id':'raw','kind':'affine','matrix':[['1','0'],['0','1']],'offset':['0','0']}],
            'required_laws':['incidence'], 'structures':[], 'regions':[], 'programs':[], 'grid_resolutions':[1,2,3]}


class AnalyzerTests(unittest.TestCase):
    def test_implementation_exists(self):
        self.assertTrue((ROOT/'analyzer.py').exists(), 'exact analyzer must be implemented')

    def engine(self):
        if not (ROOT/'analyzer.py').exists():
            self.fail('exact analyzer must be implemented')
        import analyzer
        return analyzer

    def test_triangle_exact_all_vertex_radius(self):
        a = self.engine()
        self.assertEqual(a.analyze(scene())['candidates'][0]['mu'], '1/4')

    def test_normal_rescaling_does_not_change_radius(self):
        a=self.engine(); s=scene()
        s['predicates']=[{'id':'s','kind':'line_side','point':'b','line':'x','sign':1}]
        first=a.analyze(s)['candidates'][0]['mu']
        s['lines'][0]['abc']=['37','0','0']
        self.assertEqual(first,a.analyze(s)['candidates'][0]['mu'])

    def test_vertex_edge_exact_half_distance(self):
        a=self.engine(); s=scene()
        s['predicates']=[{'id':'v','kind':'vertex_edge','point':'c','edge':['a','b']}]
        self.assertEqual(a.analyze(s)['candidates'][0]['mu'],'1/2')

    def test_segment_clearance(self):
        a=self.engine(); s=scene()
        s['points'].append({'id':'d','xy':['1','1']})
        s['predicates']=[{'id':'e','kind':'edge_edge','edges':[['a','b'],['c','d']]}]
        self.assertEqual(a.analyze(s)['candidates'][0]['mu'],'1/2')

    def test_d2_fixed_sites_pointer_norm(self):
        a=self.engine(); s=scene()
        s['points'][2]['xy']=['1','1']
        s['predicates']=[{'id':'d','kind':'d2','sites':['a','c']}]
        self.assertEqual(a.analyze(s)['candidates'][0]['mu'],'1/2')

    def test_lp_primal_dual(self):
        a=self.engine(); s=scene()
        s['regions']=[{'id':'square','halfplanes':[]}]
        report=a.analyze(s)
        self.assertEqual(report['optima'][0]['value'],'1/2')
        self.assertEqual(report['optima'][0]['primal'],['1/2','1/2','1/2'])
        self.assertTrue(any(F(x)>0 for x in report['optima'][0]['dual']))

    def test_snap_success_not_monotone(self):
        a=self.engine(); s=scene()
        s['points']=[{'id':'a','xy':['49/100','1/2']},{'id':'b','xy':['51/100','1/2']}]
        s['predicates']=[{'id':'order','kind':'order','left':'a','right':'b','axis':0}]
        c=a.analyze(s)['candidates'][0]
        self.assertEqual(c['snaps'][0]['failed'],[])
        self.assertEqual(c['snaps'][1]['failed'],['order'])
        self.assertEqual(c['grid_safe_N'],51)

    def test_illegal_scale_rejected(self):
        a=self.engine(); s=scene()
        s['charts'].append({'id':'scale','kind':'affine','matrix':[['2','0'],['0','2']],'offset':['0','0']})
        self.assertEqual(a.analyze(s)['candidates'][1],{'id':'scale','valid':False,'reason':'viewport'})

    def test_log_exact_powers_and_law_rejection(self):
        a=self.engine(); s=scene()
        s['points']=[{'id':'a','xy':['1/16','1/2']},{'id':'b','xy':['1/4','1/2']},{'id':'c','xy':['1','1/2']}]
        s['lines']=[]; s['required_laws']=['order_x'];s['predicates']=[{'id':'ab','kind':'order','left':'a','right':'b','axis':0}]
        s['charts'].append({'id':'log','kind':'log_x','base':'2','exponent_min':-4,'exponent_max':0})
        c=a.analyze(s)['candidates'][1]
        self.assertEqual(c['mu'],'1/4')
        s['required_laws']=['affine_combination']
        self.assertEqual(a.analyze(s)['candidates'][1]['reason'],'missing_laws:affine_combination')

    def test_projective_horizon_rejected(self):
        a=self.engine();s=scene()
        s['charts'].append({'id':'pole','kind':'projective','matrix':[['1','0','0'],['0','1','0'],['-1','0','1']]})
        self.assertEqual(a.analyze(s)['candidates'][1]['reason'],'projective_horizon')

    def test_source_metadata_is_typed(self):
        a=self.engine();s=scene();s['world']=1
        with self.assertRaises(ValueError):
            a.analyze(s)

    def test_log_chart_rejects_nonhorizontal_task(self):
        a=self.engine();s=scene();s['lines']=[];s['required_laws']=[]
        s['points']=[{'id':'a','xy':['1/2','0']},{'id':'b','xy':['1','1']}]
        s['predicates']=[{'id':'d','kind':'d2','sites':['a','b']}]
        s['charts']=[{'id':'log','kind':'log_x','base':'2','exponent_min':-1,'exponent_max':0}]
        self.assertEqual(a.analyze(s)['candidates'][0]['reason'],'log_not_1d')

    def test_noninteger_geometric_exponents_rejected(self):
        a=self.engine();s=scene();s['lines']=[];s['predicates']=[]
        s['points']=[{'id':'a','xy':['1/2','1/2']}]
        s['structures']=[{'kind':'geometric_sequence','points':['a'],'base':'4','exponents':[-0.5]}]
        with self.assertRaises(ValueError):
            a.analyze(s)


if __name__=='__main__':
    unittest.main()
