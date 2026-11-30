"""Independent behavioral oracles and exact certificate regression cases."""
import copy
import itertools
import random
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from fractions import Fraction as F

import generator as gen


def determinant(a):
    if len(a) == 0:
        return F(1)
    return sum(((-1)**j*a[0][j]*determinant([r[:j]+r[j+1:] for r in a[1:]])
                for j in range(len(a))), F(0))


def principal_minor_oracle(a):
    n=len(a)
    for mask in range(1,1<<n):
        ix=[i for i in range(n) if mask>>i&1]
        if determinant([[F(a[i][j]) for j in ix] for i in ix]) < 0:
            return False
    return True


def checked(data):
    from checker import check
    bundle=gen.compile_input(data)
    report=check(data,bundle,gen.observations(bundle))
    return bundle,report


class ScopeTests(unittest.TestCase):
    def test_exhaustive_finite_two_states_three_predicates(self):
        # 64 tables x 24 queries. Independent direct semantics is only a test oracle.
        names=['P','Q','R']
        qs=[{'premises':[names[j] for j in range(3) if mask>>j&1],
             'conclusion':conclusion} for mask in range(8) for conclusion in names]
        for bits in itertools.product([0,1], repeat=6):
            pred={p:list(bits[2*j:2*j+2]) for j,p in enumerate(names)}
            data={'kind':'finite','objects':['a','b'],'predicates':pred,'queries':qs}
            bundle,report=checked(data)
            for q,cert in zip(qs,bundle['algebra']['queries']):
                bad=[i for i in range(2) if all(pred[p][i] for p in q['premises']) and not pred[q['conclusion']][i]]
                self.assertEqual(cert['witness'], bad[0] if bad else None)

    def test_exhaustive_quadratic_order_two(self):
        for a,b,c in itertools.product(range(-2,3),repeat=3):
            data={'kind':'quadratic','A':[[a,b],[b,c]]}
            bundle,_=checked(data)
            self.assertEqual(bundle['algebra']['negative_index'] is None,
                             a>=0 and c>=0 and a*c-b*b>=0)

    def test_exhaustive_quadratic_order_three(self):
        for a,b,c,d,e,f in itertools.product([-1,0,1],repeat=6):
            matrix=[[a,b,c],[b,d,e],[c,e,f]]
            bundle,_=checked({'kind':'quadratic','A':matrix})
            self.assertEqual(bundle['algebra']['negative_index'] is None,
                             principal_minor_oracle(matrix))

    def test_rational_congruence_orders_one_through_seven(self):
        rng=random.Random(54)
        for n in range(1,8):
            for trial in range(6):
                c=[[F(i==j) if i>=j else F(rng.randint(-3,3),rng.randint(1,4))
                    for j in range(n)] for i in range(n)]
                d=[F(rng.choice([-2,-1,0,0,1,2]),rng.randint(1,3)) for _ in range(n)]
                a=[[sum(d[k]*c[k][i]*c[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
                change=[[F(i==j) if i<=j else F(rng.randint(-2,2),rng.randint(1,3))
                         for j in range(n)] for i in range(n)]
                data={'kind':'quadratic','A':gen.encode(a),'change':gen.encode(change)}
                bundle,_=checked(data)
                cert=bundle['algebra']
                self.assertEqual(cert['negative_index'] is None, all(x>=0 for x in d))
                if all(x>=0 for x in d):
                    self.assertEqual(len(cert['kernel_basis']),sum(x==0 for x in d))

    def test_same_source_view_multiple_queries(self):
        data={'kind':'finite','objects':['a','b','c'],
              'predicates':{'P':[1,0,0],'Q':[1,1,0]},
              'queries':[{'premises':['P'],'conclusion':'Q'}]}
        a,_=checked(data)
        data['queries']=[{'premises':['Q'],'conclusion':'P'},
                         {'premises':[],'conclusion':'Q'}]
        b,_=checked(data)
        self.assertEqual(a['views'],b['views'])

    def test_two_constructions_and_changed_reading(self):
        data={'kind':'finite','objects':['a','b','c'],
              'predicates':{'P':[1,0,0],'R':[1,0,1],'Q':[1,0,1]},
              'queries':[{'premises':['P','R'],'conclusion':'Q'}]}
        out,_=checked(data)
        self.assertEqual([p['scale'] for p in out['algebra']['queries'][0]['plans']],['1','1/2'])
        data['predicates']['P'][1]=1
        out,_=checked(data)
        self.assertIsNone(out['algebra']['queries'][0]['witness'])
        self.assertEqual([p['scale'] for p in out['algebra']['queries'][0]['plans']],['1'])

    def test_six_observations_independent_of_number_of_states(self):
        for k in [1,3,100]:
            data={'kind':'finite','objects':['s'+str(i) for i in range(3*k)],
                  'predicates':{'P':[1,0,0]*k,'Q':[1,1,0]*k},
                  'queries':[{'premises':['P'],'conclusion':'Q'}]}
            bundle,_=checked(data)
            self.assertEqual(len(gen.observations(bundle)),6)
            self.assertEqual(len(bundle['plots'][0]['marks']),3)

    def test_answer_labels_are_irrelevant(self):
        from checker import check
        data={'kind':'quadratic','A':[[1,1],[1,1]]}
        bundle,_=checked(data)
        obs=gen.observations(bundle)
        a=check(data,bundle,obs)
        bundle['answer_labels']=['The exact opposite of the certified result']
        self.assertEqual(a,check(data,bundle,obs))
        del bundle['answer_labels']
        self.assertEqual(a,check(data,bundle,obs))

    def test_standalone_checker_without_generator_or_renderer(self):
        data={'kind':'quadratic','A':[[1,1],[1,1]]}
        bundle,_=checked(data)
        obs=gen.observations(bundle)
        bundle['equations']=[]
        bundle['title']='Unlabelled exact geometry'
        for plot in bundle['plots']:
            plot['title']=''
            plot['explanation']=''
        with tempfile.TemporaryDirectory() as path:
            folder=Path(path)
            shutil.copy(Path(__file__).with_name('checker.py'),folder/'checker.py')
            for name,value in [('input',data),('construction',bundle),('observations',obs)]:
                (folder/(name+'.json')).write_text(json.dumps(value))
            process=subprocess.run([sys.executable,'-I',str(folder/'checker.py'),
                str(folder/'input.json'),str(folder/'construction.json'),str(folder/'observations.json')],
                cwd=folder,text=True,capture_output=True)
            self.assertEqual(process.returncode,0,process.stdout+process.stderr)
            self.assertTrue(json.loads(process.stdout)['valid'])

    def test_predicate_key_order_does_not_change_the_source_view(self):
        data={'kind':'finite','objects':['a','b'],
              'predicates':{'Q':[1,1],'P':[1,0]},
              'queries':[{'premises':['P'],'conclusion':'Q'}]}
        before=gen.compile_input(data)
        data['predicates']={'P':[1,0],'Q':[1,1]}
        after=gen.compile_input(data)
        self.assertEqual(before['views'],after['views'])

    def test_both_common_rule_ablations(self):
        fixtures=[{'kind':'finite','objects':['a','b'],
                   'predicates':{'P':[1,0],'Q':[1,1]},
                   'queries':[{'premises':['P'],'conclusion':'Q'}]},
                  {'kind':'quadratic','A':[[2,1],[1,2]]}]
        from checker import check
        for data in fixtures:
            bundle,_=checked(data)
            for rule in ['REFINE','ZERO_FACE']:
                with self.assertRaises(gen.SearchExhausted):
                    gen.compile_input(data,disabled=[rule])
                self.assertTrue(check(data,bundle,gen.observations(bundle))['valid'])

    def test_invalid_inputs(self):
        inputs=[{'kind':'quadratic','A':[]},
                {'kind':'quadratic','A':[[1,2],[0,1]]},
                {'kind':'quadratic','A':[[1]],'change':[[0]]},
                {'kind':'quadratic','A':[[0.5]]},
                {'kind':'finite','objects':[],'predicates':{},'queries':[]},
                {'kind':'system','S':['x'],'T':['a','b'],'pi':['a'],'edits':{'e':{}}}]
        for data in inputs:
            with self.assertRaises(ValueError):
                gen.compile_input(data)

    def test_empty_system_and_label_collision(self):
        checked({'kind':'system','S':[],'T':[],'pi':[],'edits':{'e':{}}})
        b,_=checked({'kind':'system','S':['x','y'],'T':['disabled'],'pi':['disabled']*2,
                     'edits':{'e':{'x':'y'}}})
        self.assertEqual([g['code'] for g in b['algebra']['operations'][0]['fibers'][0]['groups']], [0,1])

    def test_bundled_examples_compile_and_verify(self):
        example_dir = Path(__file__).resolve().parent / 'examples'
        files = sorted(example_dir.glob('*.json'))
        self.assertGreaterEqual(len(files), 7)
        for path in files:
            with self.subTest(example=path.name):
                data = json.loads(path.read_text(encoding='utf-8'))
                _, report = checked(data)
                self.assertTrue(report['valid'])


if __name__ == '__main__':
    unittest.main()
