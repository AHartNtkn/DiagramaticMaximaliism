#!/usr/bin/env python3
"""Complete Nash qualitative strata for piecewise rational-polynomial bimatrices.

Projection and factorization use exact SymPy QQ polynomials. All root tests,
root evaluations, game calculations and comparisons use rational arithmetic.
"""
import argparse
import json
from fractions import Fraction as F
from functools import cmp_to_key
from itertools import combinations
from pathlib import Path
import sympy as sp

from algebra import Element, RealField, evaluate, root_count
from exact import encode
from synth import solve_game

T=sp.Symbol('t')

def rational(x):
    if isinstance(x,(float,bool)):
        raise ValueError('family coefficients must be exact rationals')
    return F(x)

def validate_family(spec):
    if (not isinstance(spec,dict) or spec.get('kind')!='family' or
        not isinstance(spec.get('players'),list) or len(spec['players'])!=2):
        raise ValueError('a two-player polynomial family is required')
    if not isinstance(spec.get('id'),str) or any(not isinstance(p,str) for p in spec['players']):
        raise ValueError('game and player labels must be opaque strings')
    if not isinstance(spec.get('strategies'),list) or len(spec['strategies'])!=2:
        raise ValueError('two strategy lists required')
    if any(not isinstance(side,list) or any(not isinstance(a,str) for a in side)
           for side in spec['strategies']):
        raise ValueError('strategy labels must be opaque strings')
    m,n=map(len,spec['strategies'])
    if not m or not n or any(len(set(s))!=len(s) for s in spec['strategies']):
        raise ValueError('nonempty distinct strategy labels required')
    if not spec.get('segments'):
        raise ValueError('at least one parameter segment required')
    previous=None
    for segment in spec['segments']:
        lo,hi=map(rational,(segment['lo'],segment['hi']))
        if not lo<hi:
            raise ValueError('positive-length segment required')
        if previous is not None and rational(previous['hi'])!=lo:
            raise ValueError('segments must be contiguous and ordered')
        for key in ['A','B']:
            M=segment[key]
            if len(M)!=m or any(len(row)!=n for row in M):
                raise ValueError('payoff polynomial matrix shape mismatch')
            for row in M:
                for polynomial in row:
                    if not polynomial:
                        raise ValueError('empty coefficient list')
                    for c in polynomial:
                        rational(c)
            if previous is not None:
                if [[evaluate(list(map(rational,p)),lo) for p in row] for row in M] != [
                    [evaluate(list(map(rational,p)),lo) for p in row] for row in previous[key]]:
                    raise ValueError('payoff family must be continuous at every knot')
        previous=segment
    return m,n

def evaluate_family(spec,t,segment_index=None):
    if segment_index is None:
        segment_index=next((i for i,s in enumerate(spec['segments'])
             if rational(s['lo'])<=t<=rational(s['hi'])),None)
    if segment_index is None:
        raise ValueError('parameter outside family domain')
    segment=spec['segments'][segment_index]
    matrices={key:[[evaluate(list(map(rational,p)),t) for p in row]
                   for row in segment[key]] for key in ['A','B']}
    return {'players':spec['players'],'strategies':spec['strategies'],**matrices}

def _sympoly(coeff):
    return sum((sp.Rational(rational(c).numerator,rational(c).denominator)*T**k
                for k,c in enumerate(coeff)),sp.Integer(0))

def _canon(expr):
    p=sp.Poly(expr,T,domain=sp.QQ)
    if p.is_zero or p.degree()==0:
        return None
    p=p.sqf_part().monic()
    return tuple(F(str(p.nth(i))) for i in range(p.degree()+1))

def projection_polynomials(segment):
    """Full-size minors of normalization, coordinate and payoff rows.

    For each restricted player support and opponent pivot, this pool includes
    every basis determinant and every bordered slack determinant needed by
    that support polytope. Coordinate rows supply all positivity tests.
    """
    A=[[_sympoly(p) for p in row] for row in segment['A']]
    B=[[_sympoly(p) for p in row] for row in segment['B']]
    m,n=len(A),len(A[0]); found=set()
    # X constraints use columns of B. Y constraints use rows of A.
    for own_count,opponent_count,payoff in [
        (m,n,lambda i,j:B[i][j]),(n,m,lambda j,i:A[i][j])]:
        for d in range(1,own_count+1):
            for support in combinations(range(own_count),d):
                for pivot in range(opponent_count):
                    rows=[[sp.Integer(1)]*d]
                    rows.extend([[sp.Integer(i==j) for j in range(d)] for i in range(d)])
                    rows.extend([[payoff(i,pivot)-payoff(i,k) for i in support]
                                 for k in range(opponent_count) if k!=pivot])
                    for indices in combinations(range(len(rows)),d):
                        p=_canon(sp.Matrix([rows[i] for i in indices]).det())
                        if p is not None:
                            found.add(p)
    return sorted(found)

def _roots(polynomials):
    factors={}
    for coeff in polynomials:
        p=sp.Poly(_sympoly(coeff),T,domain=sp.QQ)
        for factor,_ in sp.factor_list(p)[1]:
            canonical=tuple(F(str(factor.monic().nth(i))) for i in range(factor.degree()+1))
            factors[canonical]=factor.monic()
    values=[]
    for canonical,p in sorted(factors.items()):
        for (lo,hi),_ in p.intervals(eps=sp.Rational(1,65536)):
            lo,hi=F(str(lo)),F(str(hi))
            if lo==hi:
                values.append(lo)
            else:
                values.append(RealField(canonical,lo,hi).generator())
    return values

def _bounds(t):
    return (t.field.lo,t.field.hi) if isinstance(t,Element) else (t,t)

def compare_roots(a,b):
    if not isinstance(a,Element) and not isinstance(b,Element):
        return (a>b)-(a<b)
    if not isinstance(a,Element):
        return -compare_roots(b,a)
    if not isinstance(b,Element):
        return (a>b)-(a<b)
    if a.field.p==b.field.p:
        lo=max(a.field.lo,b.field.lo); hi=min(a.field.hi,b.field.hi)
        if lo<hi and root_count(a.field.p,lo,hi)==1:
            return 0
    while True:
        al,ah=_bounds(a); bl,bh=_bounds(b)
        if ah<bl:
            return -1
        if bh<al:
            return 1
        a.field.refine(); b.field.refine()

def between(a,b):
    while True:
        al,ah=_bounds(a); bl,bh=_bounds(b)
        if ah<bl:
            return (ah+bl)/2
        if isinstance(a,Element):
            a.field.refine()
        if isinstance(b,Element):
            b.field.refine()

def signature(solution):
    nash=solution['nash']
    return {'support_pairs':nash['support_pairs'],'cardinality':nash['cardinality'],
            'pure':nash['pure'],'dimensions':[c['dimension'] for c in nash['cells']]}

def analyze_family(spec):
    validate_family(spec)
    projection=[{'segment':i,'polynomials':[list(map(str,p)) for p in projection_polynomials(s)]}
                for i,s in enumerate(spec['segments'])]
    points=[rational(spec['segments'][0]['lo'])]
    points.extend(rational(s['hi']) for s in spec['segments'])
    all_polynomials={tuple(map(F,p)) for rec in projection for p in rec['polynomials']}
    for t in _roots(all_polynomials):
        for rec,s in zip(projection,spec['segments']):
            if rational(s['lo'])<t<rational(s['hi']) and any(
                   evaluate(list(map(F,p)),t)==0 for p in rec['polynomials']):
                points.append(t); break
    points.sort(key=cmp_to_key(compare_roots))
    unique=[]
    for t in points:
        if not unique or compare_roots(unique[-1],t)!=0:
            unique.append(t)
    point_records=[]
    for t in unique:
        normal=evaluate_family(spec,t)
        solution=solve_game(normal)
        point_records.append({'t':encode(t),'signature':signature(solution),
                              'normal':encode(normal),'solution':encode(solution)})
    intervals=[]
    for a,b in zip(unique,unique[1:]):
        sample=between(a,b)
        normal=evaluate_family(spec,sample)
        solution=solve_game(normal)
        intervals.append({'left':encode(a),'right':encode(b),'sample':str(sample),
             'signature':signature(solution),'normal':encode(normal),'solution':encode(solution)})
    sigma=[]
    for i,point in enumerate(point_records):
        neighbors=[]
        if i:
            neighbors.append(intervals[i-1]['signature'])
        if i<len(intervals):
            neighbors.append(intervals[i]['signature'])
        if any(s!=point['signature'] for s in neighbors):
            sigma.append(point['t'])
    return {'schema':'q66/strata1','input':spec,'projection':projection,
            'observables':['positive_support_pairs','cardinality','pure_equilibria','support_cell_dimensions'],
            'points':point_records,'intervals':intervals,'sigma':sigma}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('output')
    args=parser.parse_args()
    result=analyze_family(json.loads(Path(args.input).read_text()))
    Path(args.output).write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    main()
