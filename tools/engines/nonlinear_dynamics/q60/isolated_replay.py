#!/usr/bin/env python3
"""Replay complete certificates through a standalone checker in an empty directory."""
import argparse
import hashlib
import json
from pathlib import Path
import runpy


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()


def replay(checker_path,cases_path,out_path):
    verifier=runpy.run_path(str(checker_path),run_name='q60_isolated_verifier')['verify']
    suite=json.loads(cases_path.read_text())
    records=[]
    for index,case in enumerate(suite['cases']):
        spec=suite['inputs'][case['input']]
        try:
            verifier(spec,case['certificate'])
            accepted=True;error=None
        except (ValueError,TypeError,KeyError,AssertionError) as exception:
            accepted=False;error=str(exception)
        if accepted!=case['expect_acceptance']:
            raise AssertionError('isolated public verification disagreed with case '+case['id'])
        records.append({'id':case['id'],'input':case['input'],'accepted':accepted,'error':error,
                        'input_sha256':digest(spec),'certificate_sha256':digest(case['certificate'])})
        if (index+1)%50==0:print('isolated mathematical cases',index+1,flush=True)
    result={'status':'passed','flags':['-I'],'entrypoint':'checker.py public verify',
            'loaded_checker_sha256':hashlib.sha256(checker_path.read_bytes()).hexdigest(),
            'sibling_generator_files':[],'cases':records,
            'baselines_accepted':sum(record['accepted'] for record in records),
            'mutations_rejected':sum(not record['accepted'] for record in records)}
    out_path.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({key:result[key] for key in ['status','baselines_accepted','mutations_rejected']},sort_keys=True))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checker',type=Path);parser.add_argument('cases',type=Path);parser.add_argument('out',type=Path)
    args=parser.parse_args();replay(args.checker,args.cases,args.out)
