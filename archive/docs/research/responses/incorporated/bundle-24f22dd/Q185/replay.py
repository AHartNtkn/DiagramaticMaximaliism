#!/usr/bin/env python3
"""Recheck the committed experiment without invoking a learned model.

Written after the blind trials; not an input or extension of the frozen
proposer. Python standard library suffices. Existing submitted SVGs are
never rewritten: verifier replay runs on temporary scene copies.
"""
from __future__ import annotations
from copy import deepcopy
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

from native import load as load_native
from verify import digest, frozen_check, verify
from visual import read_bool
from source import source_check, interval_scene, native_interval_answer
from independent_svg_check import check as independent_check


ROOT=Path(__file__).resolve().parent
MODES=('donor','direct','changed_donor','changed_target')
SOURCES={'donor':'closed','direct':'none','changed_donor':'strict','changed_target':'closed'}


def load_json(path):return json.loads(Path(path).read_text())


def differences(scene,model,reader=None):
    return [{'query':list(q),'native':model.answer(q),'visual':read_bool(scene,q,reader)}
            for q in model.queries if model.answer(q)!=read_bool(scene,q,reader)]


def run():
    method=frozen_check(ROOT);assert method['frozen'] and method['unchanged']
    target=load_json(ROOT/'target/commitment.json');payload=target['payload']
    canonical=json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
    assert hashlib.sha256(canonical).hexdigest()==target['commitment_sha256']
    assert payload['method_commitment_sha256']==method['manifest_sha256']
    assert payload['method_freeze_at_utc']<payload['committed_at_utc']
    for name,meta in payload['files'].items():assert digest(ROOT/'target'/name)==meta['sha256']
    spec=importlib.util.spec_from_file_location('independent_native',ROOT/'target/private/check_native.py')
    independent_native=importlib.util.module_from_spec(spec);spec.loader.exec_module(independent_native)
    native_result=independent_native.run(ROOT/'target/public')
    assert native_result==load_json(ROOT/'target/private/native_checks.json')
    models={name:load_native(ROOT/'target/public'/filename) for name,filename in [('primary','primary.json'),('changed','changed.json')]}
    for index,name in enumerate(('primary','changed')):
        for fact in native_result['public_packets'][index]['facts']:
            assert fact['answer']==models[name].answer(fact['query'])
            assert fact['witnesses']==list(models[name].witnesses(fact['query']))
    summaries={};independent={};scenes={};all_receipts=[]
    with tempfile.TemporaryDirectory(prefix='q185-replay-') as temporary:
        temporary=Path(temporary)
        for mode in MODES:
            directory=ROOT/'runs'/mode;selection=load_json(directory/'selection.json');invocation=load_json(directory/'invocation.json')
            assert invocation['method_manifest_sha256']==method['manifest_sha256']
            filename='changed.json' if mode=='changed_target' else 'primary.json'
            native_path=ROOT/'target/public'/filename
            assert digest(native_path)==invocation['native_sha256']
            model=models['changed' if mode=='changed_target' else 'primary']
            receipts=[]
            for receipt_path in sorted((directory/'submissions').glob('candidate*_v*-receipt.json')):
                receipt=load_json(receipt_path);candidate=directory/'submissions'/Path(receipt['archived_candidate']).name
                assert receipt['invocation_sha256']==digest(directory/'invocation.json')
                assert receipt['native_sha256']==digest(native_path)
                assert receipt['method_manifest_sha256']==method['manifest_sha256']
                assert receipt['candidate_sha256']==receipt['archived_sha256']==digest(candidate)
                assert receipt['mode']==mode and receipt['source_mode']==SOURCES[mode]
                assert payload['committed_at_utc']<receipt['submitted_utc']
                copy=temporary/(mode+'-'+candidate.name);copy.write_bytes(candidate.read_bytes())
                checked=verify(native_path,copy,SOURCES[mode])
                assert checked['accepted']==receipt['accepted'],(mode,candidate.name,checked)
                if receipt['accepted']:
                    assert digest(candidate.with_suffix('.svg'))==receipt['svg_sha256']
                    assert checked['svg_sha256']==receipt['svg_sha256']
                receipts.append(receipt);all_receipts.append(receipt)
            accepted=[r for r in receipts if r['accepted']]
            score=lambda r:(r['budget']['primitive_pieces'],r['budget']['vertices'],r['budget']['reader_nodes'],f"candidate{r['candidate_id']}_v{r['revision']}-receipt.json")
            chosen=min(accepted,key=score)
            chosen_name=Path(chosen['archived_candidate']).name
            assert chosen_name==Path(selection['selected_candidate']).name
            assert list(score(chosen))==selection['selection_score']
            assert len(receipts)==selection['submitted_scenes']
            selected=directory/'submissions'/chosen_name;scenes[mode]=load_json(selected)
            facts=native_result['public_packets'][int(mode=='changed_target')]['facts']
            original=independent_check(selected.with_suffix('.svg'),facts)
            altered=independent_check(selected.with_name(selected.stem+'-rearranged.svg'),facts)
            assert original['all_queries_agree'] and not altered['all_queries_agree']
            independent[mode]={'original':original,'rearranged':altered}
            summaries[mode]={'submitted':len(receipts),'accepted':len(accepted),'rejected':len(receipts)-len(accepted),
                'revisions':sum(r['revision']>0 for r in receipts),'selection_score':selection['selection_score'],
                'selected_scene':str(selected.relative_to(ROOT)),'native_subsets':chosen['native_subsets_checked'],
                'ordered_scene_checks':len(chosen['query_checks']),'ordered_svg_checks':chosen['svg_ordered_queries_checked'],
                'donor_observations':chosen.get('donor_check',{}).get('tested',0),'geometry_ablation':chosen['geometry_ablation'],
                'independent_svg_queries':original['query_count'],'independent_rearrangement_mismatches':sum(not a['agrees'] for a in altered['answers'])}
    primary=models['primary'];changed=models['changed']
    boundary=((0,1),(1,2));boundary_scene=interval_scene(boundary)
    cross_readers={
        'closed_scene_with_strict_reader':differences(scenes['donor'],primary,scenes['changed_donor']['reader']),
        'strict_scene_with_closed_reader':differences(scenes['changed_donor'],primary,scenes['donor']['reader']),
        'direct_scene_with_strict_reader':differences(scenes['direct'],primary,scenes['changed_donor']['reader']),
        'closed_reader_on_strict_source':source_check(scenes['donor']['reader'],True),
        'strict_reader_on_closed_source':source_check(scenes['changed_donor']['reader'],False),
        'boundary_observation':{'intervals':boundary,'closed_native':native_interval_answer(boundary,False),
            'strict_native':native_interval_answer(boundary,True),
            'closed_reading':read_bool(boundary_scene,['D0','D1'],scenes['donor']['reader']),
            'strict_reading':read_bool(boundary_scene,['D0','D1'],scenes['changed_donor']['reader'])}}
    assert len(cross_readers['closed_scene_with_strict_reader'])==4
    assert len(cross_readers['strict_scene_with_closed_reader'])==1
    assert cross_readers['direct_scene_with_strict_reader']==[]
    changed_law={'primary_figure_on_changed_native':differences(scenes['donor'],changed),
        'changed_figure_on_primary_native':differences(scenes['changed_target'],primary),
        'native_answers_changed':native_result['query_answers_changed_by_constant_change']}
    assert len(changed_law['primary_figure_on_changed_native'])==1
    assert len(changed_law['changed_figure_on_primary_native'])==1
    filled=deepcopy(scenes['donor'])
    for mark in filled['marks']:
        if mark['owner']=='C3':mark['pieces']=[{'kind':'polygon','vertices':[[0,0],[4,0],[2,4]]}]
    fill_counterexample=differences(filled,primary)
    assert fill_counterexample==[{'query':['C0','C1','C2','C3'],'native':False,'visual':True}]
    report={'status':'all assertions passed','verification_only_written_after_trial':True,'method':method,
        'target_commitment_sha256':target['commitment_sha256'],'native_checker':'target/private/check_native.py',
        'native_assignments_checked':native_result['total_assignments_checked'],
        'native_answers_checked':native_result['total_native_query_answers_checked'],
        'modes':summaries,'all_submissions_replayed':len(all_receipts),
        'donor_change':cross_readers,'native_law_change':changed_law,
        'post_trial_filled_perimeter_counterexample':fill_counterexample,
        'independent_svg_checks':independent}
    (ROOT/'checks.json').write_text(json.dumps(report,indent=2,default=str)+'\n')
    return report


if __name__=='__main__':
    result=run()
    print(json.dumps({'status':result['status'],'method_unchanged':result['method']['unchanged'],
                     'submissions_replayed':result['all_submissions_replayed'],'modes':result['modes']},indent=2))
