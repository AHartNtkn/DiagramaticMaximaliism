#!/usr/bin/env python3
"""Verify released source construction, completed seals and a bounded correction.

Runs only after rationale release. No evaluator calls, source regeneration,
historical edits, or writes outside review/PROVENANCE-AUDIT.json occur.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT/path).read_text())


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def check_manifest(manifest,base=''):
    for path,expected in manifest.items():
        actual=sha(base+path)
        assert actual==expected,(base+path,expected,actual)
    return len(manifest)


def main():
    release=read('evidence/rationale-release.json')
    assert 'v3_audit' in release['authorized_readers']
    assert 'custodian/private/*' in release['authorized_files']
    private=read('custodian/private/private_hashes.json')
    result={'audit_utc':datetime.now(timezone.utc).isoformat(),
            'rationale_release_utc':release['released_utc'],
            'native_evaluator_requests':0,
            'source_regenerations':0,
            'private_original_hashes_checked':check_manifest(private['private_sha256']),
            'public_original_hashes_checked':check_manifest(private['public_sha256'])}
    for path,expected in release['completed_investigation_seals'].items():
        effective=path
        if path=='designer-b/DELIVERABLES.sha256.json':
            effective='designer-b/post_seal_corrections/2026-12-05_control_after_caption/prior_DELIVERABLES.sha256.json'
        assert sha(effective)==expected
    result['A_final_seal_files_checked']=check_manifest(read('designer-a/final_manifest.json')['sha256'],'designer-a/')
    result['B_current_seal_files_checked']=check_manifest(read('designer-b/DELIVERABLES.sha256.json'),'designer-b/')
    result['original_completed_seals_match_rationale_release']=True
    assert datetime.fromisoformat(read('designer-a/final_manifest.json')['time_utc'])<datetime.fromisoformat(release['released_utc'])
    assert datetime.fromisoformat(read('evidence/method-freeze.json')['frozen_utc'])<datetime.fromisoformat(private['recorded_at_utc'])

    metadata=read('custodian/private/construction_metadata.json')
    a=read('custodian/private/A.table.json')
    b=read('custodian/private/B.table.json')
    amap={x:tuple(p) for x,p in metadata['A']['native_identifiers'].items()}
    even=[]
    for p in itertools.permutations(range(4)):
        inversions=sum(p[i]>p[j] for i in range(4) for j in range(i+1,4))
        if inversions%2==0:
            even.append(p)
    assert [amap[x] for x in a['elements']]==even
    areverse={p:x for x,p in amap.items()}
    checks=0
    for i,x in enumerate(a['elements']):
        p=amap[x]
        for j,y in enumerate(a['elements']):
            q=amap[y]
            assert a['operations']['compose']['table'][i][j]==areverse[tuple(p[q[k]] for k in range(4))]
            checks+=1
        assert a['operations']['inverse']['table'][i]==areverse[tuple(p.index(k) for k in range(4))]
        checks+=1
    result['A_construction_cell_comparisons']=checks
    bmap=metadata['B']['native_identifiers']
    subspaces=[]
    for mask in range(1,256,2):
        vectors=[v for v in range(8) if mask&(1<<v)]
        if all(mask&(1<<(u^v)) for u in vectors for v in vectors):
            subspaces.append(mask)
    assert [bmap[x] for x in b['elements']]==subspaces
    breverse={mask:x for x,mask in bmap.items()}
    checks=xor_evaluations=0
    for i,x in enumerate(b['elements']):
        u=[v for v in range(8) if bmap[x]&(1<<v)]
        for j,y in enumerate(b['elements']):
            v=[w for w in range(8) if bmap[y]&(1<<w)]
            assert b['operations']['meet']['table'][i][j]==breverse[bmap[x]&bmap[y]]
            sums={r^s for r in u for s in v}
            xor_evaluations+=len(u)*len(v)
            mask=sum(1<<w for w in sums)
            assert b['operations']['join']['table'][i][j]==breverse[mask]
            checks+=2
    result['B_construction_cell_comparisons']=checks
    result['B_sum_subspace_xor_evaluations_this_audit']=xor_evaluations
    result['source_cardinalities']={'A':len(even),'B':len(subspaces)}
    result['original_generation_counts']=read('custodian/private/generation_costs.json')

    correction=read('designer-b/POST_SEAL_CORRECTION_2026-12-05.json')
    folder='designer-b/post_seal_corrections/2026-12-05_control_after_caption/'
    for name,hashes in correction['changed_existing_artifacts'].items():
        assert sha(folder+'prior_'+name)==hashes['before_sha256']
        assert sha('designer-b/'+name)==hashes['after_sha256']
    old=(ROOT/folder/'prior_control_after.svg').read_text()
    new=(ROOT/'designer-b/control_after.svg').read_text()
    assert old.count(correction['caption_before'])==1
    assert new==old.replace(correction['caption_before'],correction['caption_after'])
    old_manifest=read(folder+'prior_DELIVERABLES.sha256.json')
    changed=set(correction['changed_existing_artifacts'])
    for name,expected in old_manifest.items():
        target=folder+'prior_'+name if name in changed else 'designer-b/'+name
        assert sha(target)==expected,(name,target)
    assert datetime.fromisoformat(correction['started_utc'])>datetime.fromisoformat(release['released_utc'])
    result['B_post_seal_correction']={
        'old_seal_preserved_and_verified':True,
        'changed_existing_files':sorted(changed),
        'svg_change_exactly_one_caption':True,
        'all_other_preceding_sealed_files_unchanged':True,
        'native_requests':0,
        'completed_utc':correction['completed_utc']}
    result['direct_committed_table_comparisons_this_audit']=668
    (ROOT/'review/PROVENANCE-AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
