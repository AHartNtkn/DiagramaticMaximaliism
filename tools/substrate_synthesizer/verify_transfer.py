#!/usr/bin/env python3
"""Compare frozen-pipeline transfer answers against the independent permutation oracle.

This validation script was written after selection. It is not imported by the
synthesizer, checker, structural detector, reader, renderer or quality evaluator.
"""
import hashlib
import itertools
import json
from pathlib import Path

from transfer_encoder import build_expected_answers, compose, inverse, verify_freeze


def main():
    root=Path(__file__).resolve().parent
    before=verify_freeze()
    bundle=json.loads((root/'results/transfer_04/certificate.json').read_text())
    expected=build_expected_answers()
    comparisons=0
    details=[]
    for scene,quality in zip(bundle['scenes'],bundle['quality']):
        for task,result in zip(bundle['tasks'],quality['tasks']):
            oracle=expected[task['id']]
            names=[decl['id'] for decl in task['variables']]
            assert names==oracle['free_variables']
            assert not result['unsupported']
            truth={tuple(row[name] for name in names) for row in oracle['true_assignments']}
            domains=[bundle['maps']['elements'][decl['sort']] for decl in task['variables']]
            assignments=list(itertools.product(*domains))
            assert len(assignments)==result['cases']==oracle['total_assignments']
            for assignment,answer in zip(assignments,result['answers']):
                assert type(answer) is bool
                assert answer==(assignment in truth),(scene['id'],task['id'],assignment,answer)
                comparisons+=1
            details.append({'scene':scene['id'],'substrate':scene['substrate'],'task':task['id'],'cases':len(assignments),'true':sum(result['answers']),'total_probes':sum(result['costs']),'all_assignments_match':True})
    # Independently establish one true structure the frozen vocabulary misses.
    e=(0,1,2);a=(1,2,0);b=(1,0,2)
    assert compose(compose(a,a),a)==e and compose(b,b)==e
    assert compose(compose(b,a),b)==inverse(a)
    powers=[e,a,compose(a,a)]
    normal_forms={compose(x,y) for x in powers for y in (e,b)}
    assert len(normal_forms)==6
    after=verify_freeze()
    result={'status':'passed','independent_oracle':'direct permutation functions in transfer_encoder.py; no task-AST evaluation','all_assignment_comparisons':comparisons,'scene_count':len(bundle['scenes']),'task_count':len(bundle['tasks']),'details':details,'input_sha256':hashlib.sha256((root/'inputs/transfer_04.json').read_bytes()).hexdigest(),'freeze_before':before,'freeze_after':after,'missed_structure_witness':{'structure':'S3 = C3 semidirect C2','a_images':[2,3,1],'b_images':[2,1,3],'a_order':3,'b_order':2,'b_a_b_equals_a_inverse':True,'unique_a_i_b_j_normal_forms':6,'discovered_by_frozen_pipeline':False}}
    (root/'results/transfer_validation.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':result['status'],'all_assignment_comparisons':comparisons,'frozen_files_unchanged':after['all_match']}))


if __name__=='__main__':
    main()
