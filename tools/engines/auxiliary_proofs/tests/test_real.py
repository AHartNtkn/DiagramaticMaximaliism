import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

def real_claim(left, right, variables=None):
    return {'kind':'real','variables':variables or {'a':'nonnegative','b':'nonnegative'},
            'hypotheses':[], 'conclusion':{'rel':'ge','left':left,'right':right}}

class RealDiscoveryTests(unittest.TestCase):
    def run_claim(self, claim, disabled=frozenset()):
        self.assertIsNotNone(importlib.util.find_spec('real'), 'real discovery module must exist')
        import real
        return real.discover(claim, disabled)

    def test_circle_emerges_from_product_root(self):
        c=real_claim(['mul','1/2',['add','a','b']],['pow',['mul','a','b'],'1/2'])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['geometry']['kind'],'conic')
        self.assertEqual(r['certificate']['geometry']['family'],'circle')

    def test_hyperbola_emerges_from_square_average(self):
        c=real_claim(['pow',['mul','1/2',['add',['pow','a',2],['pow','b',2]]],'1/2'], ['mul','1/2',['add','a','b']])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['geometry']['family'],'hyperbola')

    def test_weighted_shear_with_closed_weight_interval(self):
        c=real_claim(['pow',['add',['mul','w',['pow','a',2]],['mul',['add',1,['mul',-1,'w']],['pow','b',2]]],'1/2'],
                     ['add',['mul','w','a'],['mul',['add',1,['mul',-1,'w']],'b']],
                     {'a':'nonnegative','b':'nonnegative','w':['interval',0,1]})
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['geometry']['family'],'weighted_hyperbola')

    def test_conjugate_rational_powers(self):
        c=real_claim(['add',['mul','2/3',['pow','a','3/2']],['mul','1/3',['pow','b',3]]],['mul','a','b'])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['type'],'power_partition')

    def test_weighted_geometric_mean_discovers_power_coordinates(self):
        c=real_claim(['add',['mul','1/3','a'],['mul','2/3','b']],
                     ['mul',['pow','a','1/3'],['pow','b','2/3']])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['type'],'power_partition')
        self.assertEqual(r['certificate']['coordinate_exponents'],['1/3','2/3'])

    def test_cauchy_three_coordinates(self):
        xs=['x0','x1','x2']; ys=['y0','y1','y2']
        c=real_claim(['mul',['add',*[['pow',x,2] for x in xs]],['add',*[['pow',y,2] for y in ys]]],
          ['pow',['add',*[['mul',x,y] for x,y in zip(xs,ys)]],2],{x:'real' for x in xs+ys})
        r=self.run_claim(c)
        self.assertEqual(r['status'],'proved')
        self.assertEqual(len(r['certificate']['pieces']),3)

    def test_false_mutation_produces_rational_witness(self):
        c=real_claim(['pow',['mul','a','b'],'1/2'],['mul','1/2',['add','a','b']])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'counterexample')
        self.assertEqual(r['certificate']['type'],'real_counterexample')

    def test_false_root_comparison_has_exact_algebraic_witness(self):
        c=real_claim(['add',['mul','1/5','a'],['mul','4/5','b']],
                     ['pow',['add',['mul','1/5',['pow','a',2]],['mul','4/5',['pow','b',2]]],'1/2'])
        r=self.run_claim(c)
        self.assertEqual(r['status'],'counterexample')
        self.assertEqual(r['certificate']['type'],'real_square_counterexample')

    def test_names_are_irrelevant_and_symmetry_ablation_changes_geometry(self):
        c=real_claim(['mul','1/2',['add','a','b']],['pow',['mul','a','b'],'1/2'])
        c['title']='not a theorem name'
        r=self.run_claim(c,{'R_SYMMETRY'})
        self.assertEqual(r['status'],'proved')
        self.assertEqual(r['certificate']['geometry']['kind'],'pythagorean')

if __name__=='__main__': unittest.main()
