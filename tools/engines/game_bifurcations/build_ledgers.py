#!/usr/bin/env python3
"""Bind Q56 law ledgers to independently checkable primary certificates."""
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

ROOT=Path(__file__).resolve().parent

LAWS=[
 {'law':'probability_normalization','view':'strategy simplices','tier':'A',
  'native_protocol':'choose a point of the standard simplex; take convex combinations',
  'statement':'Every coordinate is nonnegative and the coordinate sum is one.'},
 {'law':'information_set_action_equality','view':'extensive tree and complete plans','tier':'A',
  'native_protocol':'one action-label selection per information-set identifier',
  'statement':'Two decision nodes with the same information-set identifier use the same pure-plan action.'},
 {'law':'history_order','view':'rooted tree','tier':'A',
  'native_protocol':'finite rooted-tree constructors and ancestry',
  'statement':'Strict ancestry is irreflexive and transitive; each nonroot node has exactly one parent.'},
 {'law':'upper_envelope_convexity','view':'best-response envelope','tier':'A',
  'native_protocol':'maximum of attached affine payoff functions over the opponent simplex',
  'statement':'The envelope is convex; each named best-response region is a convex halfspace intersection.'},
 {'law':'strict_mixed_domination_equivalence','view':'best-response subdivision','tier':'A',
  'native_protocol':'exact convex intersection and finite minimax separation',
  'statement':'A pure strategy has an empty best-response region iff a mixed strategy strictly dominates it.'},
 {'law':'correlated_convexity','view':'correlated-equilibrium polytope','tier':'A',
  'native_protocol':'intersect the joint simplex with linear obedience halfspaces',
  'statement':'Every convex combination of feasible joint laws satisfies all obedience inequalities.'},
 {'law':'nash_independence','view':'product of strategy simplices','tier':'A',
  'native_protocol':'map (x,y) to the joint law with entries x_i*y_j',
  'statement':'The two marginals are independent; marginalization recovers x and y.'},
 {'law':'nash_best_response_conditions','view':'union of support-polytope products','tier':'A',
  'native_protocol':'choose a stored support pair and points in its two certified convex hulls',
  'statement':'Every strategy with positive probability is a best response; closure vertices do not replace the full hull.'},
 {'law':'source_payoff_binding','view':'all linked views','tier':'E',
  'native_protocol':'independent reconstruction from raw payoffs and exact tree evaluation',
  'statement':'Geometry coefficients and terminal laws must agree with the specified game.'},
 {'law':'bifurcation_completeness','view':'parameter stratification','tier':'E',
  'native_protocol':'enumerate projection minors; isolate every real root; test point and interval signatures',
  'statement':'Only changes in declared predicates enter Sigma; incidental determinant roots are removed.'},
 {'law':'subgame_perfection','view':'tree with full continuation plans','tier':'E',
  'native_protocol':'test every complete pure-plan restriction in every information-closed subgame',
  'statement':'Off-path subgames are checked; reduction to realized terminal probabilities alone is insufficient.'},
 {'law':'inverse_tree_recovery','view':'raw normal-form input','tier':'U',
  'native_protocol':'none',
  'statement':'The historical extensive tree is not determined by a normal payoff tensor; any displayed tree is declared as a chosen realization.'}
]

def regrets(A,B,x,y):
    rows=[sum(a*q for a,q in zip(row,y)) for row in A]
    columns=[sum(x[i]*B[i][j] for i in range(len(x))) for j in range(len(y))]
    return [max(rows)-sum(p*u for p,u in zip(x,rows)),
            max(columns)-sum(q*u for q,u in zip(y,columns))]

def nonconvexity(certificate):
    nash=certificate['nash'];count=nash['cardinality']
    if not isinstance(count,int) or count<2:
        return None
    a,b=nash['isolated'][:2]
    A=[[F(q) for q in row] for row in certificate['normal']['A']]
    B=[[F(q) for q in row] for row in certificate['normal']['B']]
    for k in range(1,count+2):
        t=F(k,count+2)
        x=[(1-t)*F(p)+t*F(q) for p,q in zip(a['x'],b['x'])]
        y=[(1-t)*F(p)+t*F(q) for p,q in zip(a['y'],b['y'])]
        gain=regrets(A,B,x,y)
        if max(gain)>0:
            return {'space':'product of marginal simplices','first':a,'second':b,
                    'second_weight':str(t),'x':list(map(str,x)),'y':list(map(str,y)),
                    'unilateral_regrets':list(map(str,gain))}
    raise AssertionError('finite non-singleton Nash set unexpectedly contained an entire segment')

def ledger(certificate,source,sha):
    tree=certificate['input']['kind']=='tree'
    laws=[dict(x) for x in LAWS if tree or x['law'] not in
          ['information_set_action_equality','history_order','subgame_perfection']]
    if tree:
        laws=[x for x in laws if x['law']!='inverse_tree_recovery']
    for entry in laws:
        entry['proof']='PROOFS.md'
        entry['preparation']='E: the independently checked source-to-view construction fixes every payoff-dependent coefficient.'
    empty=[]
    for player,key in enumerate(['row','column']):
        empty.extend([player,v['strategy']] for v in certificate['envelopes'][key] if not v['vertices'])
    dominated=[[d['player'],d['strategy']] for d in certificate['domination']]
    if sorted(empty)!=sorted(dominated):
        raise AssertionError('domination/envelope equivalence violated')
    return {'schema':'q66/ledger1','primary_certificate':source,'primary_sha256':sha,
      'laws':laws,'local_rewrite_laws':[],
      'tier_scope':'A refers to the declared native mathematical construction after E preparation, not arbitrary pixels or unaudited JSON.',
      'evidence':{'empty_best_response_regions':empty,'strictly_dominated_strategies':dominated,
                  'ce_dimension':certificate['ce']['dimension'],
                  'nash_cardinality':certificate['nash']['cardinality'],
                  'welfare_separation':certificate['welfare'],
                  'nash_nonconvexity_witness':nonconvexity(certificate)},
      'synchronization':{'nash_to_joint':'injective product map (x,y)->(x_i*y_j); inverse on its image is marginalization',
        'joint_to_terminal':'linear stochastic pushforward along stored terminal_distributions' if tree else 'joint entries label leaves of the declared simultaneous realization',
        'tree_to_reduced':'quotient of full plans by identical own-reachable information/action pairs' if tree else None,
        'information_merge':'restriction to plans equal at the merged information sets; not a quotient of arbitrary contingent plans' if tree else None}}

def main():
    (ROOT/'ledgers').mkdir(exist_ok=True)
    index=[]
    for path in sorted((ROOT/'certificates').glob('*.json')):
        cert=json.loads(path.read_text())
        result=ledger(cert,str(path.relative_to(ROOT)),hashlib.sha256(path.read_bytes()).hexdigest())
        out=ROOT/'ledgers'/path.name
        out.write_text(json.dumps(result,indent=2)+'\n')
        index.append(str(out.relative_to(ROOT)))
    (ROOT/'results'/'ledger-index.json').write_text(json.dumps(index,indent=2)+'\n')
    print(json.dumps({'law_ledgers':len(index)}))

if __name__=='__main__':main()
