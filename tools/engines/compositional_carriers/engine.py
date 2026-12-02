#!/usr/bin/env python3
"""Compositional exact discovery in the declared Q106 structural catalogue."""
import argparse
from itertools import combinations, product
import json

import carriers
import coupling
from input_schema import normalize, read_json
import structure


COST_AXES = ['stored_scalar_coordinates','negative_native_within_laws',
             'negative_native_cross_laws','factor_count','internal_seams']
SCOPE = ('Exact Pareto frontier of the declared finite structural and coupling catalogue; '
         'external laws are transported on the injective joint image, not claimed native. '
         'Enumeration may be exponential; no global geometry optimality claim.')


def dominates(a,b):
    sa,sb=set(a['grammar']),set(b['grammar'])
    return (all(x<=y for x,y in zip(a['cost'],b['cost'])) and sa<=sb
            and (a['cost']!=b['cost'] or sa<sb))


def frontier(candidates):
    # Objective-equivalent witnesses stay distinct; compare each profile once.
    profiles={}
    for i,c in enumerate(candidates):
        key=(tuple(c['cost']),tuple(c['grammar']))
        profiles.setdefault(key,[]).append(i)
    keys=list(profiles)
    summaries=[{'cost':list(c),'grammar':list(g)} for c,g in keys]
    good={keys[i] for i,a in enumerate(summaries)
          if not any(dominates(b,a) for b in summaries)}
    return [i for i,c in enumerate(candidates) if (tuple(c['cost']),tuple(c['grammar'])) in good]


def _layout(selected):
    return [(f['candidate']['domain'],f['candidate']['dimension']) for f in selected]


def _coordinates(selected,a):
    return tuple(v for f in selected for v in coupling.vector(f['candidate']['coordinates'][f['partition'][a]]))


def native_relations(spec,selected,lifts):
    sizes={s['id']:len(s['elements']) for s in spec['sorts']}
    liftmap={r['id']:r for r in lifts}
    result=[]
    for relation in spec['relations']:
        table=relation['table'];inputs=relation['inputs'];arity=len(inputs)
        descriptor=None
        if not any(table):descriptor={'kind':'false'}
        elif all(table):descriptor={'kind':'true'}
        elif len(set(inputs))==1 and liftmap[relation['id']]['lifts']:
            sid=inputs[0];tests=[]
            for j,factor in enumerate(selected[sid]):
                native=next((r for r in factor['candidate'].get('relations',[]) if r['symbol']==relation['id']),None)
                if native is None:break
                tests.append({'factors':[j]*arity,'native':native})
            if len(tests)==len(selected[sid]):
                descriptor={'kind':'factorwise','tests':tests}
        if descriptor is None and len(set(inputs))==1:
            rows=list(product(*(range(sizes[s]) for s in inputs)))
            coordinates=[[_coordinates(selected[s],a) for s,a in zip(inputs,args)] for args in rows]
            for i,j in combinations(range(arity),2):
                if _layout(selected[inputs[i]])!=_layout(selected[inputs[j]]):continue
                if table==[int(v[i]==v[j]) for v in coordinates]:
                    descriptor={'kind':'coordinate_equal','arguments':[i,j]};break
            if (descriptor is None and arity>1 and
                all(_layout(selected[s])==_layout(selected[inputs[0]]) for s in inputs) and
                table==[int(len(set(v))==1) for v in coordinates]):
                descriptor={'kind':'coordinate_all_equal'}
            if (descriptor is None and arity==2 and
                _layout(selected[inputs[0]])==_layout(selected[inputs[1]]) and
                all(f['candidate']['domain']['kind']=='chain_product' for f in selected[inputs[0]])):
                if table==[int(all(a<=b for a,b in zip(v[0],v[1]))) for v in coordinates]:
                    descriptor={'kind':'coordinate_le'}
                elif table==[int(all(a>=b for a,b in zip(v[0],v[1]))) for v in coordinates]:
                    descriptor={'kind':'coordinate_ge'}
        if descriptor is not None:
            result.append({'id':relation['id'],'descriptor':descriptor})
    return result


def compile_spec(raw_spec):
    spec=normalize(raw_spec)
    policy=spec['policy']
    analysis=structure.analyze(spec)
    reports={r['id']:r for r in analysis['sorts']}
    factors=[];factor_map={};cache={}
    for report in analysis['sorts']:
        sid=report['id']
        for q,congruence in enumerate(report['congruences']):
            local=structure.local_spec(spec,sid,congruence['partition'])
            key=json.dumps(local,sort_keys=True,separators=(',',':'))
            if key not in cache:cache[key]=carriers.discover(local,policy)
            discovered=cache[key]
            factor={'sort':sid,'quotient':q,'candidates':discovered['candidates'],
                    'obstructions':discovered['obstructions']}
            factors.append(factor);factor_map[sid,q]=factor
    options=[];empty_sorts=[]
    for sort in spec['sorts']:
        sid=sort['id'];choices=[]
        for d,decomposition in enumerate(reports[sid]['decompositions']):
            pools=[factor_map[sid,q]['candidates'] for q in decomposition['quotients']]
            for selection in product(*(range(len(pool)) for pool in pools)):
                record={'id':sid,'decomposition':d,'carriers':list(selection)}
                selected=[{'partition':reports[sid]['congruences'][q]['partition'],
                           'candidate':pool[c]} for q,pool,c in zip(decomposition['quotients'],pools,selection)]
                choices.append((record,selected))
        options.append(choices)
        if not choices:empty_sorts.append(sid)
    local_ops=[op for op in spec['operations'] if all(s==op['output'] for s in op['inputs'])]
    cross_ops=[op for op in spec['operations'] if not all(s==op['output'] for s in op['inputs'])]
    relation_local={r['id']:len(set(r['inputs']))==1 for r in spec['relations']}
    candidates=[];coupling_obstructions=[]
    for choices in product(*options):
        records=[x[0] for x in choices]
        selected={record['id']:views for record,views in choices}
        maps={sid:[f['partition'] for f in views] for sid,views in selected.items()}
        lifts=[structure.relational_lift(spec,r,maps) for r in spec['relations']]
        native=native_relations(spec,selected,lifts)
        within=len(local_ops)+sum(relation_local[r['id']] for r in native)
        cross_rel=sum(not relation_local[r['id']] for r in native)
        dim=sum(f['candidate']['dimension'] for views in selected.values() for f in views)
        factor_count=sum(len(views) for views in selected.values())
        seams=sum(len(views)-1 for views in selected.values())
        families={'family:'+f['candidate']['family'] for views in selected.values() for f in views}
        crosses=[]
        for op in cross_ops:
            discovered=coupling.discover(spec,op,selected)
            crosses.append([None]+discovered['plans'])
            if discovered['obstructions']:
                coupling_obstructions.append({'sorts':records,'id':op['id'],
                                              'obstructions':discovered['obstructions']})
        seen_profiles=set()
        for plans in product(*crosses):
            grammar=families | {'coupling:'+kind for plan in plans if plan is not None for kind in coupling.support(plan)}
            count=cross_rel+sum(plan is not None for plan in plans)
            # Keep different absorbed-law subsets even when their counts agree.
            # Only formula witnesses with the same support and source behavior
            # are identified; declaration order cannot choose which law survives.
            profile=(tuple(i for i,p in enumerate(plans) if p is not None),tuple(sorted(grammar)))
            if profile in seen_profiles:continue
            seen_profiles.add(profile)
            candidates.append({'sorts':records,
                               'cross':[{'id':op['id'],'plan':plan} for op,plan in zip(cross_ops,plans)],
                               'native_relations':native,'relation_lifting':lifts,
                               'cost':[dim,-within,-count,factor_count,seams],
                               'grammar':sorted(grammar)})
    obstruction=([{'kind':'joint_catalogue_empty','sorts':empty_sorts,
                   'scope':'no carrier assignment to a separating bounded quotient multiset'}] if empty_sorts else [])
    return {'schema':'q106.certificate/1','policy':policy,'scope':SCOPE,'cost_axes':COST_AXES,
            'structure':analysis,'factors':factors,'candidates':candidates,
            'coupling_obstructions':coupling_obstructions,'obstructions':obstruction,
            'frontier':frontier(candidates)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('specification')
    args=parser.parse_args()
    try:
        print(json.dumps(compile_spec(read_json(args.specification)),indent=2,allow_nan=False))
    except (ValueError,KeyError,TypeError) as error:
        parser.exit(2,'Q106 compilation error: '+str(error)+'\n')


if __name__=='__main__':
    main()
