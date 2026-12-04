#!/usr/bin/env python3
"""Construct both native families with one integer solver and record readers."""
from pathlib import Path
import argparse
import copy
import json
import time

import affine
import discrete
import surface
import fixtures_discrete
import fixtures_surface


def fresh_discrete():
    three={'name':'unordered_three','tokens':['cobalt','ochre','ivory'],
           'relations':{},'scores':{},
           'witness':{'variables':['mark'],'formula':True},
           'compatibility':{'mode':'all_renamings'}}
    tied={'name':'fresh_minimum_tied','tokens':['gamma','alpha','beta'],
          'relations':{},'scores':{'value':{'alpha':'7/3','beta':'1/2','gamma':'1/2'}},
          'witness':{'variables':['mark'],'formula':{'forall':{
              'variable':'other','formula':{'score_le':['value','mark','other']}}}},
          'compatibility':{'mode':'all_renamings'}}
    changed=copy.deepcopy(tied)
    changed['name']='fresh_minimum_unique'
    changed['scores']['value']['gamma']='2/3'
    return {s['name']:s for s in (three,tied,changed)}


def inspect_discrete(source,compiled,certificate):
    plural=discrete.minimum_invariant_plural_sets(source,compiled)
    result={'native_name':source['name'],'obstruction_order':certificate['obstruction_order'],
            'plural_alternative':plural,'comparison_queries':[]}
    if certificate['verdict']=='YES':
        result['chosen_native_tuple']=discrete.decode_solution(source,compiled,certificate['solution'])
        result['all_native_tuples']=discrete.decode_solution_family(source,compiled,certificate)
    # Query all computed generator comparisons separately, without confusing
    # their individual feasibility with feasibility of the full source law.
    combined=[]
    for index in compiled['generator_comparisons']:
        rows=[i for i,p in enumerate(compiled['row_provenance']) if p['comparison']==index]
        combined.extend(rows)
        a=[compiled['matrix'][i] for i in rows]
        b=[compiled['rhs'][i] for i in rows]
        cert=affine.solve_integer(a,b,compiled['nvars'])
        affine.check_integer(a,b,cert,compiled['nvars'])
        record={'comparison_index':index,'native_renaming':discrete.native_comparison(source,compiled,index),
                'rows':rows,'integer_certificate':cert}
        if cert['verdict']=='YES':
            record['legal_fixed_tuple_for_this_comparison']=discrete.decode_solution(source,compiled,cert['solution'])
        result['comparison_queries'].append(record)
    rows=sorted(set(combined))
    cert=affine.solve_integer([compiled['matrix'][i] for i in rows],
                             [compiled['rhs'][i] for i in rows],compiled['nvars'])
    affine.check_integer([compiled['matrix'][i] for i in rows],
                         [compiled['rhs'][i] for i in rows],cert,compiled['nvars'])
    result['combined_generator_comparisons']={'rows':rows,'integer_certificate':cert}
    # A source-derived order of available score readings, not a temporary-name
    # order. All actual tuple selections remain checked by the common solver.
    if len(compiled['witness_variables'])==1:
        score_readings={}
        from fractions import Fraction
        for attribute,values in source.get('scores',{}).items():
            ranks=sorted({Fraction(v) for v in values.values()})
            score_readings[attribute]=[
                {'score':str(value),'tokens':[token for token in source['tokens']
                                             if Fraction(values[token])==value]}
                for value in ranks]
        result['native_score_levels']=score_readings
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('destination',nargs='?',default=str(Path(__file__).parent/'generated'))
    p.add_argument('--only',nargs='*')
    args=p.parse_args()
    root=Path(args.destination);root.mkdir(parents=True,exist_ok=True)
    summary=[]
    sources=fixtures_discrete.make_all();sources.update(fresh_discrete())
    graph=fixtures_discrete.single_edge_graph();sources[graph['name']]=graph
    for family,collection,frontend in [('discrete',sources,discrete),
                                       ('surface',fixtures_surface.make_all(),surface)]:
        for name,source in collection.items():
            if args.only and name not in args.only: continue
            start=time.perf_counter()
            compiled=frontend.compile_source(source)
            certificate=affine.solve_integer(compiled['matrix'],compiled['rhs'],compiled['nvars'])
            result={'family':family,'compiled':compiled,'linear_certificate':certificate}
            repair=None
            if certificate['verdict']=='NO' and (family=='surface' or len(compiled['row_blocks'])<=4):
                repairs=affine.minimum_block_repairs(compiled['matrix'],compiled['rhs'],compiled['row_blocks'],compiled['nvars'])
                affine.check_repairs(compiled['matrix'],compiled['rhs'],compiled['row_blocks'],repairs,compiled['nvars'])
                result['repair_search']=repairs
                repair=repairs['repairs'][0]
                result['repair']=repair
            if family=='discrete':
                result['checked']=frontend.check_decision(source,compiled,certificate)
                transcript=inspect_discrete(source,compiled,certificate)
                if 'repair_search' in result:
                    transcript['all_minimum_law_repairs']=[{
                        'removed_comparisons':[discrete.native_comparison(source,compiled,block['comparison'])
                                               for block in compiled['row_blocks'] if block['id'] in item['removed']],
                        'removed_blocks':item['removed'],
                        'native_solution_family':discrete.decode_solution_family(source,compiled,item['integer_certificate'])}
                        for item in result['repair_search']['repairs']]
            else:
                result['checked']=frontend.check_decision(source,compiled,certificate,repair)
                transcript=frontend.reader_transcript(source,compiled,certificate,repair)
                result['reader_certificate']=frontend.reader_certificate(source,compiled,certificate,repair,verify=False)
            seconds=time.perf_counter()-start
            for suffix,data in [('source',source),('certificate',result),('transcript',transcript)]:
                (root/f'{name}.{suffix}.json').write_text(json.dumps(data,indent=2)+'\n')
            row={'name':name,'family':family,'verdict':certificate['verdict'],
                 'obstruction_order':certificate['obstruction_order'],
                 'rows':len(compiled['rhs']),'columns':compiled['nvars'],
                 'seconds':round(seconds,4),'native_costs':compiled['costs'],
                 'certificate_bytes':(root/f'{name}.certificate.json').stat().st_size}
            if family=='discrete': row['minimum_invariant_plural_size']=transcript['plural_alternative']['minimum_cardinality']
            if 'repair_search' in result:
                row['minimum_released_obligations']=result['repair_search']['minimum_deleted']
                row['number_of_minimum_repairs']=len(result['repair_search']['repairs'])
            summary.append(row)
            print(json.dumps(row),flush=True)
    if args.only and (root/'summary.json').exists():
        old=json.loads((root/'summary.json').read_text())
        replaced={row['name'] for row in summary}
        summary=[row for row in old if row['name'] not in replaced]+summary
    (root/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')


if __name__=='__main__': main()
