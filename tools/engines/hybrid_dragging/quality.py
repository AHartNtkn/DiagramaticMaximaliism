#!/usr/bin/env python3
"""Exact finite-menu Pareto comparison; no empirical visual-quality claims."""
import copy
import json
from fractions import Fraction as F
from pathlib import Path
import synthesizer
import algebra


def pareto(rows):
    """Maximize certified jitter margin; minimize charged repaint and observed lag."""
    def dominates(a,b):
        av=(-F(a['margin']),a['repaint'],F(a['lag']))
        bv=(-F(b['margin']),b['repaint'],F(b['lag']))
        return all(x<=y for x,y in zip(av,bv)) and any(x<y for x,y in zip(av,bv))
    return [row['id'] for row in rows if not any(dominates(other,row) for other in rows)]


def analyze_world(spec):
    base=synthesizer.Compiler(spec)
    largest_lipschitz=max((F(w['lipschitz']) for w in base.wall_certificates()),default=F(0))
    records=[]
    for eta in [F(0),F(1,16),F(1,8),F(1,4)]:
        variant=copy.deepcopy(spec);variant['eta']=str(eta or F(1,16))
        compiler=synthesizer.Compiler(variant)
        all_rows=[]
        for trace in spec.get('traces',[]):
            rows=compiler.trace(trace['points'])
            if eta==0:
                for row in rows:
                    row['retained_signs']=row['actual_signs'][:]
                    row['retained_state']=row['actual_state'][:]
            all_rows.append(rows)
        maxlag=F(0);local_cost=0;state_changes=0
        for rows in all_rows:
            for row in rows:
                values=compiler.values(compiler.point(row['point']))
                maxlag=max([maxlag]+[abs(v) for v,a,b in zip(values,row['actual_signs'],row['retained_signs']) if a!=b])
            for before,after in zip(rows,rows[1:]):
                delta=set(before['retained_state'])^set(after['retained_state'])
                local_cost=max(local_cost,len(delta))
                state_changes+=bool(delta)
        margin=eta/largest_lipschitz if largest_lipschitz else F(0)
        for strategy in ['changed_fact_records','all_fact_records']:
            repaint=local_cost if strategy=='changed_fact_records' else len(spec.get('facts',[])) if state_changes else 0
            records.append({'id':f"eta={eta};paint={strategy}",'threshold':str(eta),'margin':str(margin),
                            'repaint':repaint,'lag':str(maxlag),'state_changes':state_changes,
                            'paint_strategy':strategy,'policy':'exact' if not eta else 'atomic_sign_vector'})
    return {'id':spec['id'],'max_normalized_lipschitz':str(largest_lipschitz),
            'designs':records,'nondominated':pareto(records),'uniform_geometric_lag_bound':None}


def main():
    base=Path(__file__).resolve().parent
    worlds=[analyze_world(json.loads(p.read_text())) for p in sorted((base/'worlds').glob('*.json'))]
    local=[{'id':'exact_local','margin':'0','repaint':2,'lag':'0'},
           {'id':'buffer_1_16_local','margin':'1/16','repaint':2,'lag':'1/16'},
           {'id':'buffer_1_8_local','margin':'1/8','repaint':2,'lag':'1/8'},
           {'id':'buffer_1_8_whole_scene','margin':'1/8','repaint':8,'lag':'1/8'}]
    report={'schema':'q72-quality-1',
      'metrics':{'margin':'A sufficient fixed-base L-infinity jitter radius eta/max_i L_i; strict inequality required.',
                 'repaint':'Maximum number of discrete fact-readout records charged per update on supplied traces; continuous drawing is excluded.',
                 'lag':'Maximum sampled absolute normalized wall score on channels whose exact and retained signs differ; not a global geometric lag bound.'},
      'regular_single_wall':{'hypotheses':'Score is signed distance x, pointer crosses monotonically with speed one; update occurs at +eta. Two fact records change; whole-scene design redraws eight.',
                            'designs':local,'nondominated':pareto(local)},
      'worlds':worlds,'scalarization':None}
    (base/'reports').mkdir(exist_ok=True)
    (base/'reports'/'pareto.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'worlds':len(worlds),'regular_single_wall_nondominated':pareto(local),
                      'retained_designs':sum(len(w['nondominated']) for w in worlds)}))


if __name__=='__main__':main()
