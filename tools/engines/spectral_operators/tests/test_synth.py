import importlib.util
import pathlib
import unittest
import json
import re
import tempfile
from fractions import Fraction as F

ROOT = pathlib.Path(__file__).resolve().parents[1]

def load_synth():
    spec = importlib.util.spec_from_file_location('q80_synth', ROOT / 'synth.py')
    s = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(s)
    return s

def matrix_input(a, epsilon='1/4'):
    return {'id':'test','world':0,'label':'test','A':a, 'epsilon':epsilon,'v0':['1']+['0']*(len(a)-1),'steps':4}

def ep_family(bottom, vertices):
    return {'id':'f','world':0,'label':'f','matrix':[[[],[[0,0,'1','0']]],[bottom,[]]],'vertices':vertices,'samples':[['0','0'],['1/2','-1/3']]}

class SynthTests(unittest.TestCase):
    def test_complete_analysis_contract(self):
        self.assertTrue((ROOT / 'synth.py').exists(), 'exact synthesizer is required')
        spec = importlib.util.spec_from_file_location('q80_synth', ROOT / 'synth.py')
        s = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(s)
        r = s.analyze_matrix({'id':'j','world':1,'label':'Jordan','A':[['1/2','8'],['0','1/2']], 'epsilon':'1/4','v0':['0','1'],'steps':6,'probes':[['3/2','0']]})
        self.assertEqual(r['charpoly'], ['1/4','-1','1'])
        self.assertEqual(r['minpoly'], r['charpoly'])
        self.assertFalse(r['diagonalizable'])
        self.assertTrue(r['stable'])
        self.assertFalse(r['contractive'])
        self.assertEqual(r['orbit']['norm2'][1], '257/4')
        self.assertEqual(r['orbit']['peak_index'], 1)
        self.assertEqual(r['numerical_range']['ellipse']['minor2'], '64')
        self.assertEqual(len(r['perturbations']), 1)

    def test_zero_matrix_repeated_zero_axis(self):
        s=load_synth(); r=s.analyze_matrix(matrix_input([['0','0'],['0','0']]))
        self.assertEqual(r['rank'],0)
        self.assertEqual(r['minpoly'],['0','1'])
        self.assertEqual(r['gram']['axes']['polynomial'],['0','1'])
        self.assertEqual(r['gram']['axes']['numerator'],[[['1'],['0']],[['0'],['1']]])
        self.assertTrue(r['stable'])

    def test_length_three_nilpotent_and_global_orbit_peak(self):
        s=load_synth(); i=matrix_input([['0','2','0'],['0','0','3'],['0','0','0']]); i['v0']=['0','0','1']
        r=s.analyze_matrix(i)
        self.assertEqual(r['minpoly'],['0','0','0','1'])
        self.assertEqual([len(x) for x in r['flags'][0]['bases']],[1,2,3])
        self.assertEqual(r['orbit']['norm2'],['1','9','36','0','0'])
        self.assertEqual(r['gram']['charpoly'],['0','36','-13','1'])

    def test_cubic_without_rational_eigenvalues(self):
        s=load_synth(); r=s.analyze_matrix(matrix_input([['0','0','1/8'],['1/2','0','0'],['0','1/2','0']]))
        self.assertEqual(r['charpoly'],['-1/32','0','0','1'])
        self.assertEqual(r['flags'],[])
        self.assertEqual(r['invariant_factors'],[['1'],['1'],r['charpoly']])
        self.assertTrue(r['diagonalizable'])
        self.assertTrue(r['stable'])

    def test_small_nonnormal_ellipse_need_not_exit_unit_disk(self):
        s=load_synth(); r=s.analyze_matrix(matrix_input([['1/2','1/4'],['0','1/2']]))
        self.assertGreater(F(r['normal_defect2']),0)
        self.assertEqual(r['numerical_range']['ellipse']['minor2'],'1/16')
        self.assertTrue(r['contractive'])

    def test_real_rotation_uses_complex_numerical_range(self):
        s=load_synth(); r=s.analyze_matrix(matrix_input([['0','-1/2'],['1/2','0']]))
        self.assertEqual(r['numerical_range']['ellipse'],{'center':'0','discriminant':'-1','minor2':'0','major2':'1','axis':'imag'})
        self.assertEqual(r['normal_defect2'],'0')

    def test_image_ellipse_does_not_determine_orientation(self):
        s=load_synth(); a=s.analyze_matrix(matrix_input([['1','0'],['0','1']])); b=s.analyze_matrix(matrix_input([['1','0'],['0','-1']]))
        self.assertEqual(a['gram']['left'],b['gram']['left'])
        self.assertEqual((a['orientation'],b['orientation']),(1,-1))
        self.assertNotEqual(a['charpoly'],b['charpoly'])

    def test_boundary_complex_rational_perturbation(self):
        s=load_synth(); a=s.matrix([['0','0'],['0','10']]); w=s.perturbation(a,s.C(0,1),F(1))
        self.assertEqual(w['norm2'],1)
        self.assertEqual(w['E'][0][0],s.C(0,1))
        self.assertEqual(s.det(s.sub(s.shifted(a,s.C(0,1)),w['E'])),0)

    def test_nonpositive_direction_survives_zero_pivot(self):
        s=load_synth(); h=[[s.C(0),s.C(1)],[s.C(1),s.C(0)]]
        x=s.nonpositive(h)
        self.assertEqual(x,[s.C(1),s.C(0)])
        self.assertFalse(s.psd(h))
        self.assertFalse(s.pd(h))

    def test_stability_boundary_strictness(self):
        s=load_synth()
        for p in ([F(-1),F(1)],[F(1),F(0),F(1)],[F(1),F(-2),F(1)]): self.assertFalse(s.schur_stable(p))
        self.assertTrue(s.schur_stable([F(-1,8),F(3,4),F(-3,2),F(1)]))

    def test_sturm_roots_at_rational_bisection_points(self):
        s=load_synth(); p=[F(0),F(-1),F(0),F(1)]; roots=s.isolate(p)
        self.assertEqual(len(roots),3)
        for expected,(lo,hi) in zip([-1,0,1],roots): self.assertLess(lo,expected); self.assertLess(expected,hi)

    def test_complex_loop_orientation_and_double_winding(self):
        s=load_synth(); loop=[['1','1'],['-1','1'],['-1','-1'],['1','-1'],['1','1']]; p=[[1,0,'1','0'],[0,1,'0','1']]
        a=s.analyze_family(ep_family(p,loop)); b=s.analyze_family(ep_family(p,list(reversed(loop)))); c=s.analyze_family(ep_family(p,loop+loop[1:]))
        self.assertEqual((a['winding'],b['winding'],c['winding']),(1,-1,2))
        self.assertEqual((a['swap'],b['swap'],c['swap']),(True,True,False))

    def test_hidden_real_wall_crossing(self):
        s=load_synth(); loop=[['-1','-1/4'],['1','-1/4'],['1','1'],['-1','1'],['-1','-1/4']]
        r=s.analyze_family(ep_family([[2,0,'1','0'],[0,1,'1','0']],loop))
        self.assertFalse(r['valid']); self.assertIsNone(r['swap'])
        self.assertEqual(len(r['segments'][0]['zero_intervals']),2)

    def test_tangent_zero_and_vertex_zero_are_invalid(self):
        s=load_synth(); loop=[['-1','0'],['1','0'],['1','1'],['-1','0']]
        r=s.analyze_family(ep_family([[2,0,'1','0'],[0,2,'1','0']],loop))
        self.assertFalse(r['valid']); self.assertEqual(len(r['segments'][0]['zero_intervals']),1)
        r=s.analyze_family(ep_family([[1,0,'1','0'],[0,1,'0','1']],[['0','0'],['1','0'],['0','1'],['0','0']]))
        self.assertEqual(r['vertex_zeros'],[0]); self.assertFalse(r['valid'])

    def test_quadratic_discriminant_winding_is_not_vertex_chord_winding(self):
        s=load_synth(); loop=[['1','1'],['-1','1'],['-1','-1'],['1','-1'],['1','1']]
        # (u+iv)^2 has winding two; its discriminant-vertex polygon passes through zero.
        r=s.analyze_family(ep_family([[2,0,'1','0'],[0,2,'-1','0'],[1,1,'0','2']],loop))
        self.assertTrue(r['valid']); self.assertEqual(r['winding'],2); self.assertFalse(r['swap'])

    def test_grid_has_genuine_unknown_cells(self):
        s=load_synth(); i=matrix_input([['0','0'],['0','0']],'1')
        i['grid']={'xmin':'-2','xmax':'2','ymin':'-2','ymax':'2','nx':16,'ny':16}
        r=s.analyze_matrix(i); statuses=[x['status'] for x in r['grid']['cells']]
        self.assertEqual(set(statuses),{'inside','outside','boundary'})

    def test_input_rejections(self):
        s=load_synth()
        for key,value in [('epsilon','-1'),('steps',-1),('v0',['0','0'])]:
            inp=matrix_input([['1','0'],['0','1']]); inp[key]=value
            with self.assertRaises(ValueError): s.analyze_matrix(inp)

    def test_family_samples_are_optional(self):
        s=load_synth(); f=ep_family([[1,0,'1','0'],[0,1,'0','1']],[['1','1'],['-1','1'],['-1','-1'],['1','1']]); del f['samples']
        self.assertEqual(s.analyze_family(f)['samples'],[])

    def test_degenerate_closed_polygon_has_defined_contract(self):
        s=load_synth(); f=ep_family([[1,0,'1','0'],[0,1,'0','1']],[['1','1'],['1','1']])
        r=s.analyze_family(f)
        self.assertTrue(r['valid']); self.assertEqual(r['winding'],0)

    def test_large_bit_rational_roots_without_integer_factoring(self):
        s=load_synth(); x=F(100000000000000000000000000003,100000000000000000000000000019)
        p=s.pmul([-x,F(1)],[F(2),F(0),F(1)])
        self.assertEqual(s.rational_roots(p),[x])

    def test_html_compilation_preserves_marker_literals_in_data(self):
        s=load_synth(); payload={'schema':'q80.certificate.v1','records':[], 'families':[], 'label':'__Q80_JS__ </script> __Q80_DATA__'}
        with tempfile.TemporaryDirectory() as tmp:
            out=pathlib.Path(tmp)/'workbench.html'; s.compile_html(payload,out)
            html=out.read_text()
            data=re.search(r'<script[^>]*id="certificate"[^>]*>(.*?)</script>',html,re.S).group(1)
            self.assertEqual(json.loads(data),payload)

if __name__ == '__main__':
    unittest.main()
