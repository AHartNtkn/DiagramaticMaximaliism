#!/usr/bin/env python3
"""Exact finite Q58 reader comparisons; these are not measurements of people."""
import json
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path

def strict_inside(point,polygon):
    x,y=map(F,point); inside=False
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        x1,y1=map(F,a); x2,y2=map(F,b)
        cross=(x-x1)*(y2-y1)-(y-y1)*(x2-x1)
        if cross==0 and min(x1,x2)<=x<=max(x1,x2) and min(y1,y2)<=y<=max(y1,y2):
            return False
        if (y1>y)!=(y2>y):
            at=x1+(y-y1)*(x2-x1)/(y2-y1)
            if at>x:
                inside=not inside
    return inside

def draw(a,b):
    roof=[]
    for j,h in enumerate(b):
        roof.extend([(2*j,h),(2*j+2,h)])
    polygon=[(0,-1),(2*len(b),-1)]+list(reversed(roof))
    return [(2*j+1,v) for j,v in enumerate(a)],polygon

def depth(answers,queries):
    """Bellman optimum for worst-case unit-cost adaptive Boolean queries."""
    @lru_cache(None)
    def cost(state):
        if len({answers[i] for i in state})==1:
            return 0
        best=len(queries)+1
        for values in queries:
            parts={}
            for i in state:
                parts.setdefault(values[i],[]).append(i)
            if len(parts)>1:
                best=min(best,1+max(cost(tuple(part)) for part in parts.values()))
        if best>len(queries):
            raise ValueError('query family cannot determine task')
        return best
    return cost(tuple(range(len(answers))))

def pareto(a,b):
    if all(x<=y for x,y in zip(a,b)) and any(x<y for x,y in zip(a,b)):
        return 'dominates'
    if all(x>=y for x,y in zip(a,b)) and any(x>y for x,y in zip(a,b)):
        return 'dominated'
    return 'equal' if a==b else 'incomparable'

def comparison(n):
    if not isinstance(n,int) or n<1:
        raise ValueError('positive n required')
    states=list(product([0,1],repeat=2*n))
    raw=[]; margins=[]; geometric=[]; answers=[]
    for state in states:
        a=[1+2*x for x in state[:n]]
        b=[2*x for x in state[n:]]
        bits=[a[j]<b[j] for j in range(n)]
        points,polygon=draw(a,b)
        enclosure=all(strict_inside(p,polygon) for p in points)
        answer=all(bits)
        if enclosure!=answer:
            raise AssertionError('geometric semantic bridge failed')
        raw.append(a+b); margins.append(bits); geometric.append(enclosure); answers.append(answer)
    scalar=[tuple(row[j] for row in raw) for j in range(2*n)]
    summary=[tuple(row[j] for row in margins) for j in range(n)]
    seq=depth(answers,scalar); compact=depth(answers,summary)
    spatial=depth(answers,scalar+[tuple(geometric)])
    return {'n':n,'cases_checked':len(states),
        'task':'specified pure strategy is strictly dominated by the other specified pure strategy',
        'primitive':'all selected points belong to the open interior of a selected polygon',
        'raw_matrix':{'sequential':seq,'spatial':seq,'scalar_records':2*n},
        'geometry':{'sequential':seq,'spatial':spatial,'point_and_polygon_vertex_records':3*n+2},
        'margin_summary':{'sequential':compact,'spatial':compact,'derived_boolean_records':n},
        'geometry_vs_summary':pareto([seq,spatial],[compact,compact]),
        'geometry_vs_raw_reading':pareto([seq,spatial],[seq,seq]),
        'geometry_vs_raw_including_records':pareto([seq,spatial,3*n+2],[seq,seq,2*n]),
        'construction':'Both views read 2n source payoffs. The summary computes n comparisons. Geometry stores n points and 2n+2 polygon vertices.',
        'human_performance':'not measured'}

def main():
    root=Path(__file__).resolve().parent
    reports=[comparison(n) for n in range(1,5)]
    dynamic=[]
    for path in sorted((root/'strata').glob('*.json')):
        report=json.loads(path.read_text())
        dynamic.append({'family':report['input']['id'],'sigma':report['sigma'],
           'draggable_matrix_sigma':report['sigma'],'linked_geometry_sigma':report['sigma'],
           'reason':'Both gestures change the same raw payoff coefficients and use the same exact synthesis path.',
           'isolated_continuum_parameters':[p['t'] for p in report['points']
                  if p['signature']['cardinality']=='continuum' and any(
                    v['signature']['cardinality']!='continuum' for v in report['intervals']
                    if v['left']==p['t'] or v['right']==p['t'])]})
    result={'schema':'q66/quality1','reader_comparisons':reports,'gesture_comparisons':dynamic}
    (root/'results').mkdir(exist_ok=True)
    (root/'results'/'quality.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'comparisons':len(reports),'semantic_bridge_cases':sum(r['cases_checked'] for r in reports),
                      'gesture_families':len(dynamic)}))

if __name__=='__main__':
    main()
