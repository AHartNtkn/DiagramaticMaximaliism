#!/usr/bin/env python3
"""Query a checked native witness, comparison, or continuous source point."""
import argparse
import json
from pathlib import Path

import sympy as S
import affine
import discrete
import surface


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source');p.add_argument('certificate')
    p.add_argument('--witness',type=int)
    p.add_argument('--comparison',type=int,default=0)
    p.add_argument('--repair',type=int,help='Choose a recorded minimum repair by zero-based index')
    p.add_argument('--face',type=int,default=0)
    p.add_argument('--barycentric',nargs=3,default=['1/7','2/7','4/7'])
    p.add_argument('--edge');p.add_argument('--parameter',default='2/5')
    p.add_argument('--local',action='store_true')
    p.add_argument('--digits',type=int,default=30)
    args=p.parse_args()
    source=json.loads(Path(args.source).read_text())
    packet=json.loads(Path(args.certificate).read_text())
    compiled,cert=packet['compiled'],packet['linear_certificate']
    family=packet.get('family') or ('discrete' if compiled.get('format')=='q149-native-renaming-1'
                                   else 'surface' if compiled.get('format')=='q149-native-surface-2' else None)
    repair=packet.get('repair')
    if args.repair is not None:
        search=packet.get('repair_search')
        if not search or not 0<=args.repair<len(search['repairs']):
            raise ValueError('No recorded repair has that index')
        affine.check_repairs(compiled['matrix'],compiled['rhs'],compiled['row_blocks'],search,compiled['nvars'])
        repair=search['repairs'][args.repair]
    if family=='discrete':
        discrete.check_decision(source,compiled,cert)
        selected=repair['integer_certificate'] if args.repair is not None else cert
        if args.witness is None:
            index=discrete.decode_solution(source,compiled,selected['solution'])['canonical_witness_index'] if selected['verdict']=='YES' else 0
        else: index=args.witness
        if not 0<=index<len(compiled['witnesses']): raise ValueError('Witness index outside the derived legal list')
        if not 0<=args.comparison<len(compiled['comparisons']): raise ValueError('Comparison index outside the derived renaming list')
        transformed=compiled['comparisons'][args.comparison]['witness_images'][index]
        removed=[b for b in compiled['row_blocks'] if b['id'] in repair['removed']] if args.repair is not None else []
        released_indices={b['comparison'] for b in removed}
        failed_original=[i for i,c in enumerate(compiled['comparisons']) if c['witness_images'][index]!=index]
        failed_retained=[i for i in failed_original if i not in released_indices]
        result={'verdict':cert['verdict'],'obstruction_order':cert['obstruction_order'],
                'mode':'released_comparison_law' if args.repair is not None else 'original_law',
                'witness_index':index,'original_native_tuple':discrete.native_tuple(source,compiled,compiled['witnesses'][index]),
                'witness_role':'legal_candidate_failing_selected_law' if failed_retained else 'compatible_singleton_under_selected_law',
                'satisfies_selected_law':not failed_retained,
                'failed_retained_comparisons':failed_retained,
                'comparison_index':args.comparison,'native_renaming':discrete.native_comparison(source,compiled,args.comparison),
                'renamed_native_tuple':discrete.native_tuple(source,compiled,compiled['witnesses'][transformed]),
                'same_tuple_after_comparison':index==transformed,
                'failed_original_comparisons':failed_original,
                'plural_alternatives':discrete.minimum_invariant_plural_sets(source,compiled)}
        if selected['verdict']=='YES':
            result['all_native_tuples_under_selected_law']=discrete.decode_solution_family(source,compiled,selected)
        if args.repair is not None:
            result['released_native_comparisons']=[discrete.native_comparison(source,compiled,b['comparison']) for b in removed]
            result['removed_blocks']=repair['removed']
            result['minimum_released_blocks']=packet['repair_search']['minimum_deleted']
        if cert['verdict']=='NO':
            result['obstruction_check']=affine.check_obstruction(compiled['matrix'],compiled['rhs'],cert['obstruction'],compiled['nvars'])
            result['obstruction_native_equations']=[{
                'coefficient':z,'native_renaming':discrete.native_comparison(source,compiled,p['comparison']),
                'affine_coordinate':p['coordinate'],'integer_equation':{'coefficients':compiled['matrix'][i],'rhs':compiled['rhs'][i]}}
                for i,(z,p) in enumerate(zip(cert['obstruction']['row_combination'],compiled['row_provenance'])) if z]
    elif family=='surface':
        checked=surface.check_decision(source,compiled,cert,repair)
        reader=surface.make_reader(source,compiled,cert,repair,verify=False)
        if not 0<=args.face<len(reader.faces): raise ValueError('Face index outside the native surface')
        if args.digits<2: raise ValueError('At least two display digits are required')
        evaluator=reader.local_arrow_expression if args.local else reader.arrow_expression if cert['verdict']=='YES' else reader.repaired_arrow_expression
        expr=evaluator(args.face,args.barycentric)
        lam=[S.Rational(x) for x in args.barycentric]
        ids=reader.faces[args.face]
        normal=[sum(lam[j]*reader.normals[ids[j]][i] for j in range(3)) for i in range(3)]
        result={'verdict':cert['verdict'],'obstruction_order':cert['obstruction_order'],
                'face':args.face,'barycentric':args.barycentric,
                'mode':'frame_local' if args.local else 'global' if cert['verdict']=='YES' else 'punctured_repair',
                'normal_original_coordinates':list(map(str,normal)),
                'arrow_exact_original_coordinates':list(map(str,expr)),
                'arrow_decimal_original_coordinates':[str(S.N(x,args.digits)) for x in expr],
                'punctured_faces':reader.certificate['punctured_faces']}
        if cert['verdict']=='NO':
            result['native_obstruction']=checked['native_obstruction']
            result['native_repair']=checked.get('native_repair')
        if args.edge:
            import plane_engine as E
            key=args.edge;t=S.Rational(args.parameter)
            if not 0<=t<=1: raise ValueError('Edge parameter must be in [0,1]')
            inc=E.incidence(reader.faces)
            if key not in inc: raise ValueError('Unknown native edge')
            i,j=E.edge(key);answers=[]
            for f,_ in inc[key]:
                bary=[1-t if k==i else t if k==j else 0 for k in reader.faces[f]]
                ex=(reader.arrow_expression if cert['verdict']=='YES' else reader.repaired_arrow_expression)(f,bary)
                answers.append({'face':f,'arrow':[str(S.N(x,args.digits)) for x in ex]})
            result['join']={'edge':key,'parameter':args.parameter,'native_answers':answers}
    else: raise ValueError('Unknown native family')
    print(json.dumps(result,indent=2))


if __name__=='__main__': main()
