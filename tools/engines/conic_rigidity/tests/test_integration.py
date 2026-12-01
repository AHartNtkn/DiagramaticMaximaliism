import ast
import copy
import importlib.util
import json
import pathlib
import random
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('synth', ROOT/'synth.py')
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)


class IntegratedTests(unittest.TestCase):
    def check(self, bundle, want=True):
        self.assertTrue((ROOT/'checker.py').exists(), 'independent checker has not been implemented')
        with tempfile.TemporaryDirectory() as tmp:
            tmp = pathlib.Path(tmp)
            shutil.copy2(ROOT/'checker.py', tmp/'checker.py')
            (tmp/'proof.json').write_text(json.dumps(s.encode(bundle)))
            p = subprocess.run([sys.executable,'-I',str(tmp/'checker.py'),str(tmp/'proof.json')],
                               cwd=tmp, text=True, capture_output=True)
            self.assertEqual(p.returncode == 0, want, p.stdout+p.stderr)
            out = json.loads(p.stdout)
            self.assertEqual(out['ok'], want)
            return out

    def fixture(self, name):
        data = json.loads((ROOT/'data/worlds.json').read_text())
        c = next(c for c in data['cases'] if c['id'] == name)
        return {'schema':'q86-v1','cases':[c]}

    def test_replay_worlds_in_actual_isolation(self):
        out = self.check(json.loads((ROOT/'data/worlds.json').read_text()))
        self.assertEqual(len(out['cases']),14)

    def test_interactive_state_oracles(self):
        out = self.check(json.loads((ROOT/'data/interactive.json').read_text()))
        self.assertEqual(len(out['cases']),17)

    def test_forged_edm_factor(self):
        b = self.fixture('claw')
        b['cases'][0]['certificate']['factor']['blocks'][0][0][0]='1'
        self.check(b,False)

    def test_fake_single_step_weak_dual(self):
        b = self.fixture('weak2')
        c = b['cases'][0]['certificate']
        c['status']='strong'
        c.pop('curve')
        c['final'] = copy.deepcopy(c['steps'][0])
        c['final'].pop('V')
        c['steps']=[]
        self.check(b,False)

    def test_fake_face_drops_equation(self):
        b=self.fixture('weak3')
        c=b['cases'][0]['certificate']
        c['steps'][0]['y'][-1]='1'
        self.check(b,False)

    def test_wrong_face_kernel(self):
        b=self.fixture('weak2')
        b['cases'][0]['certificate']['steps'][0]['V']=[['1'],['0']]
        self.check(b,False)

    def test_negative_connelly_stress_claim(self):
        b=self.fixture('k4')
        c=b['cases'][0]
        c['input']['stress_weights']=[-x for x in c['input']['stress_weights']]
        c['certificate']=s.encode(s.rigidity(c['input']))
        c['certificate']['stress']['universal']=True
        self.check(b,False)

    def test_wrong_connelly_corank(self):
        b=self.fixture('k4')
        c=b['cases'][0]
        c['input']['stress_weights']=[0]*6
        c['certificate']=s.encode(s.rigidity(c['input']))
        c['certificate']['stress']['universal']=True
        self.check(b,False)

    def test_missing_conic_condition(self):
        b=self.fixture('missing_conic_condition')
        b['cases'][0]['certificate']['stress']['universal']=True
        self.check(b,False)

    def test_fake_singular_rigidity_claim(self):
        b=self.fixture('singular_k33')
        b['cases'][0]['certificate']['rank']=9
        self.check(b,False)

    def test_incomplete_flex_basis(self):
        b=self.fixture('square')
        b['cases'][0]['certificate']['flexes']=[]
        self.check(b,False)

    def test_fake_zero_distance_curve(self):
        b=self.fixture('weak2')
        b['cases'][0]['input']['curve']['factor'][0][0]={'0':'1'}
        b['cases'][0]['certificate']['curve']=b['cases'][0]['input']['curve']
        self.check(b,False)

    def test_fake_flip(self):
        b=self.fixture('two_triangles')
        b['cases'][0]['certificate']['alternate']=b['cases'][0]['input']['points']
        b['cases'][0]['input']['alternate']=b['cases'][0]['input']['points']
        self.check(b,False)

    def test_checker_has_no_float_literals_or_sibling_imports(self):
        self.assertTrue((ROOT/'checker.py').exists(), 'checker missing')
        tree=ast.parse((ROOT/'checker.py').read_text())
        allowed={'argparse','collections','fractions','functools','itertools','json','math','pathlib','re','sys','typing'}
        for n in ast.walk(tree):
            if isinstance(n,ast.Constant):
                self.assertNotIsInstance(n.value,float)
            if isinstance(n,ast.Import):
                for alias in n.names:
                    self.assertIn(alias.name.split('.')[0],allowed)
            if isinstance(n,ast.ImportFrom):
                self.assertEqual(n.level,0)
                self.assertIn(n.module.split('.')[0],allowed)


class AlgebraTests(unittest.TestCase):
    def test_100_constructed_congruences_with_known_inertia(self):
        rng=random.Random(861201)
        for _ in range(100):
            n=rng.randrange(1,8)
            T=s.eye(n)
            for _ in range(3*n):
                if n>1:
                    i,j=rng.sample(range(n),2)
                    a=F(rng.randrange(-3,4),rng.randrange(1,5))
                    T[i]=[x+a*y for x,y in zip(T[i],T[j])]
            diag=[F(rng.randrange(-2,3)) for _ in range(n)]
            D=[[diag[i] if i==j else F(0) for j in range(n)] for i in range(n)]
            A=s.mm(s.mm(T,D),s.tr(T))
            f=s.ldl(A)
            self.assertEqual(f['inertia'],[sum(x>0 for x in diag),sum(x<0 for x in diag),sum(x==0 for x in diag)])
            block=s.zeros(n,n)
            k=0
            for b in f['blocks']:
                for i in range(len(b)):
                    for j in range(len(b)):
                        block[k+i][k+j]=b[i][j]
                k+=len(b)
            self.assertEqual(s.mm(s.mm(f['L'],block),s.tr(f['L'])),[[A[i][j] for j in f['perm']] for i in f['perm']])
            if any(x<0 for x in diag):
                self.assertLess(s.quad(A,s.negative_vector(f)),0)

    def test_edm_zero_and_one_dimensional_boundaries(self):
        for points,wanted in [([[0]],0),([[0],[0]],0),([[0],[2],[5]],1)]:
            c=s.edm({'D':s.squared_distances(points)})
            self.assertEqual(c['min_dimension'],wanted)

    def test_no_conic_counterexample(self):
        b=json.loads((ROOT/'data/worlds.json').read_text())
        c=next(c for c in b['cases'] if c['id']=='missing_conic_condition')['certificate']
        self.assertEqual(c['stress']['factor']['inertia'],[2,0,3])
        self.assertEqual(c['conic_rank'],2)
        self.assertFalse(c['stress']['universal'])


if __name__ == '__main__':
    unittest.main()
