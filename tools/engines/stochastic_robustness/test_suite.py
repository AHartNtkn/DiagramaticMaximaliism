#!/usr/bin/env python3
"""Mathematical unit, property, probe, and invariance tests.

Run with only the Python standard library: python test_suite.py
Reports are generated directly from each specification.
"""
import ast
import copy
from fractions import Fraction as F
from itertools import combinations, product
import json
from pathlib import Path
import random
import sys
import unittest

import engine
import checker

HERE=Path(__file__).resolve().parent


def load(name):
    return json.loads((HERE/'probes'/name).read_text())


def relation(partition):
    return {frozenset((x,y)) for B in partition for x in B for y in B}


def partitions(n):
    blocks=[]
    def walk(i):
        if i==n:
            yield [B[:] for B in blocks]; return
        for B in blocks:
            B.append(i);yield from walk(i+1);B.pop()
        blocks.append([i]);yield from walk(i+1);blocks.pop()
    yield from walk(0)


def rename_system(s,rng):
    old=s['states'];n=len(old);order=list(range(n));rng.shuffle(order)
    sn={x:'state_'+str(rng.randrange(10**12))+'_'+str(i) for i,x in enumerate(old)}
    an={a:'action_'+str(rng.randrange(10**12))+'_'+str(i) for i,a in enumerate(s['transitions'])}
    vn={a:'view_'+str(rng.randrange(10**12))+'_'+str(i) for i,a in enumerate(s.get('views',{}))}
    def labels(v):
        d={x:'label_'+str(rng.randrange(10**12))+'_'+str(i) for i,x in enumerate(dict.fromkeys(v))}
        return [d[v[i]] for i in order]
    z={'kind':s['kind'],'states':[sn[old[i]] for i in order],'observations':labels(s['observations']),
       'transitions':{},'base_actions':[an[a] for a in s['base_actions']],
       'coupled_actions':[an[a] for a in s.get('coupled_actions',[])],
       'views':{vn[v]:labels(xs) for v,xs in s.get('views',{}).items()}}
    if 'coupled_observations' in s: z['coupled_observations']=labels(s['coupled_observations'])
    for a,T in s['transitions'].items():
        z['transitions'][an[a]]=[[T[i][j] for j in order] for i in order] if s['kind']=='markov' else [[sn[x] for x in T[i]] for i in order]
    if 'tasks' in s: z['tasks']={k:labels(xs) for k,xs in s['tasks'].items()}
    # Invariance exercise uses no coordinate-indexed additional law constraints.
    if s.get('repair_requests'):
        z['repair_requests']=[{'transition':an[q['transition']],'view':vn[q['view']]} for q in s['repair_requests']]
    return z,sn,an,vn


class IntegrationTests(unittest.TestCase):
    def test_all_eleven_probes_and_independent_checker(self):
        for p in sorted((HERE/'probes').glob('*.json')):
            with self.subTest(probe=p.name):
                spec=json.loads(p.read_text());report=engine.audit(spec)
                self.assertEqual(checker.verify(spec,report),[])

    def test_required_probe_conclusions(self):
        r=engine.audit(load('01_lumpability_repair.json'))['system']['repairs'][0]
        self.assertEqual(F(r['l1']),F(1,2))
        self.assertEqual(set(r['pareto_ids']),{'enrich','kernel'})
        r=engine.audit(load('02_support_distribution.json'))['system']['epistemic']
        self.assertIn(frozenset(['x','y']),relation(r['possibilistic']['E3']['partition']))
        self.assertNotIn(frozenset(['x','y']),relation(r['distributional']['E2']['partition']))
        g=engine.audit(load('03_knife_edge.json'))['geometry']
        self.assertTrue(g['cue_warrant']['fragile'])
        self.assertTrue(g['cue_warrant']['sound_zero'])
        self.assertFalse(g['cue_warrant']['epsilon_safe'])
        self.assertTrue(next(c for c in g['repairs']['candidates'] if c['id']=='erosion')['safe'])
        c=engine.audit(load('04_law_absorption.json'))['law_catalogs']
        self.assertFalse(c[0]['laws'][0]['descends'])
        self.assertTrue(c[1]['laws'][0]['descends'])
        self.assertEqual(c[2]['laws'][0]['tier'],'A')
        self.assertFalse(c[3]['laws'][0]['descends'])
        g=engine.audit(load('05_viewport_impossibility.json'))['geometry']
        self.assertFalse(g['binary_decoder']['possible'])
        self.assertIsNotNone(g['binary_decoder']['any_layout_viewport_obstruction'])
        # The distinction between complete binary decoding and a sound
        # one-sided cue is essential, not a cosmetic caveat.
        self.assertTrue(g['cue_warrant']['epsilon_safe'])

    def test_all_strict_epistemic_levels(self):
        r=engine.audit(load('08_strict_hierarchy.json'))['system']['epistemic']
        for protocol in r.values():
            self.assertEqual([len(protocol['E'+str(i)]['partition']) for i in range(4)],[6,7,8,9])
        self.assertEqual(r['possibilistic']['E2']['partition'],r['distributional']['E2']['partition'])

    def test_trace_equivalence_is_not_lumpability(self):
        r=engine.audit(load('07_trace_not_bisimulation.json'))['system']
        for kind in r['epistemic']:
            self.assertIn(frozenset(['x','y']),relation(r['epistemic'][kind]['E2']['partition']))
        self.assertNotIn(frozenset(['x','y']),relation(r['views']['v']['transitions']['a']['refinement']))

    def test_infeasible_linear_obligations(self):
        spec=load('10_infeasible_laws_channel.json');r=engine.audit(spec)
        self.assertEqual(r['system']['repairs'][0]['status'],'infeasible')
        self.assertEqual(r['system']['channels'][0]['status'],'infeasible')
        self.assertEqual(checker.verify(spec,r),[])

    def test_random_renaming_and_state_permutation(self):
        rng=random.Random(114)
        for kind in ['markov','relation']:
            for trial in range(24):
                n=2+trial%4;states=['s'+str(i) for i in range(n)]
                T={}
                for act in ['a','b']:
                    if kind=='markov':
                        T[act]=[]
                        for i in range(n):
                            weights=[rng.randrange(4) for _ in range(n)]
                            if not sum(weights):weights[i]=1
                            T[act].append([str(F(x,sum(weights))) for x in weights])
                    else:T[act]=[[states[j] for j in range(n) if rng.randrange(2)] for i in range(n)]
                s={'kind':kind,'states':states,'observations':[str(rng.randrange(2)) for _ in states],
                   'transitions':T,'base_actions':['a'],'coupled_actions':['b'],
                   'coupled_observations':[str(rng.randrange(2)) for _ in states],
                   'views':{'v':[str(rng.randrange(2)) for _ in states]}}
                if kind=='markov' and n<=3:s['repair_requests']=[{'transition':'a','view':'v'}]
                z,sn,an,vn=rename_system(s,rng)
                p=engine.audit({'version':1,'system':s});q=engine.audit({'version':1,'system':z})
                self.assertEqual(checker.verify({'version':1,'system':s},p),[])
                self.assertEqual(checker.verify({'version':1,'system':z},q),[])
                p=p['system'];q=q['system']
                def renamed(P):return relation([[sn[x] for x in B] for B in P])
                for proto,h in p['epistemic'].items():
                    if h is None:continue
                    prev=None
                    for level in ['E0','E1','E2','E3']:
                        pairs=relation(h[level]['partition'])
                        if prev is not None:self.assertLessEqual(pairs,prev)
                        prev=pairs
                        self.assertEqual(renamed(h[level]['partition']),relation(q['epistemic'][proto][level]['partition']))
                for view,v in p['views'].items():
                    for act,data in v['transitions'].items():
                        self.assertEqual(renamed(data['refinement']),relation(q['views'][vn[view]]['transitions'][an[act]]['refinement']))
                for left,right in zip(p['repairs'],q['repairs']):
                    self.assertEqual(left['status'],right['status'])
                    self.assertEqual(left['l1'],right['l1'])
                    self.assertEqual(set(left['pareto_ids']),set(right['pareto_ids']))

    def test_minimal_refinement_against_all_small_partitions(self):
        rng=random.Random(9114)
        for kind in ['markov','relation']:
            for _ in range(12):
                n=4;labels=[rng.randrange(2) for i in range(n)];P=engine.group(labels)
                if kind=='markov':
                    T=[]
                    for i in range(n):
                        w=[rng.randrange(3) for j in range(n)]
                        if sum(w)==0:w[i]=1
                        T.append([F(v,sum(w)) for v in w])
                else:T=[{j for j in range(n) if rng.randrange(2)} for i in range(n)]
                R,_=engine.stable_refinement(P,[T],kind)
                r=relation(R);p=relation(P)
                self.assertIsNone(engine.failure(T,R,kind,list(range(n))))
                for Q in partitions(n):
                    q=relation(Q)
                    if q<=p and engine.failure(T,Q,kind,list(range(n))) is None:
                        self.assertLessEqual(q,r)

    def test_all_three_state_deterministic_maps(self):
        n=3
        for targets in product(range(n),repeat=n):
            s={'kind':'markov','states':['a','b','c'],'observations':['0','0','1'],
               'transitions':{'g':[[int(j==targets[i]) for j in range(n)] for i in range(n)]},'base_actions':['g']}
            r=engine.audit({'version':1,'system':s})['system']['epistemic']
            for level in ['E0','E1','E2','E3']:
                self.assertEqual(r['possibilistic'][level]['partition'],r['distributional'][level]['partition'])

    def test_random_bounded_lp_against_vertex_enumeration(self):
        rng=random.Random(6114)
        for _ in range(60):
            A=[[1,0],[0,1]]+[[rng.randrange(-3,4),rng.randrange(-3,4)] for _ in range(3)]
            b=[rng.randrange(1,5),rng.randrange(1,5)]+[rng.randrange(-2,7) for _ in range(3)]
            c=[rng.randrange(-3,4),rng.randrange(-3,4)]
            lp={'A':A,'b':b,'E':[],'f':[],'c':c};answer=engine.solve_lp(**lp)
            checker.verify_lp(engine.encode(lp),engine.encode(answer))
            inequalities=A+[[-1,0],[0,-1]];right=b+[0,0];values=[]
            for i,j in combinations(range(len(inequalities)),2):
                a,d=inequalities[i],inequalities[j];det=a[0]*d[1]-a[1]*d[0]
                if not det:continue
                x=F(right[i]*d[1]-a[1]*right[j],det)
                y=F(a[0]*right[j]-right[i]*d[0],det)
                if all(v[0]*x+v[1]*y<=z for v,z in zip(inequalities,right)):
                    values.append(c[0]*x+c[1]*y)
            if values:
                self.assertEqual(answer['status'],'optimal');self.assertEqual(answer['value'],min(values))
            else:self.assertEqual(answer['status'],'infeasible')

    def test_no_producer_imports_in_checker_and_no_float_constants(self):
        for name in ['engine.py','geometry.py','checker.py']:
            tree=ast.parse((HERE/name).read_text())
            self.assertFalse(any(isinstance(x,ast.Constant) and isinstance(x.value,float) for x in ast.walk(tree)))
            for node in ast.walk(tree):
                if isinstance(node,(ast.Import,ast.ImportFrom)):
                    modules=[a.name.split('.')[0] for a in node.names] if isinstance(node,ast.Import) else [node.module.split('.')[0]]
                    if name=='checker.py':self.assertFalse(set(modules)&{'engine','geometry'})
                    self.assertTrue(all(m in sys.stdlib_module_names or (name=='engine.py' and m=='geometry') for m in modules))


def main():
    import test_core,test_geometry,test_checker
    loader=unittest.defaultTestLoader
    suite=unittest.TestSuite(loader.loadTestsFromModule(m) for m in [test_core,test_geometry,test_checker])
    suite.addTests(loader.loadTestsFromTestCase(IntegrationTests))
    result=unittest.TextTestRunner(verbosity=2).run(suite)
    return 0 if result.wasSuccessful() else 1

if __name__=='__main__':
    sys.exit(main())
