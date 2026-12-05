#!/usr/bin/env python3
"""Prepare an ordinary new application of the already frozen procedure.

This path-binding utility was written after the experiment. It changes no
semantic resource and is not evidence of another blind construction trial.
"""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import json
from pathlib import Path
from native import load as load_native
from verify import digest,frozen_check


BASE=Path(__file__).resolve().parent


def setup(native_path,mode,directory,brief_path=None):
    native_path=Path(native_path).resolve();directory=Path(directory).resolve()
    model=load_native(native_path)
    state=frozen_check(BASE)
    if not state.get('frozen') or not state.get('unchanged'):raise ValueError('Frozen resources are missing or changed')
    directory.mkdir(parents=True,exist_ok=False)
    allowed=[BASE/name for name in ('planner_prompt.txt','interface.md','protocol.md','native.py','geometry.py','visual.py','rasterize.py','submit.py','method_manifest.json')]
    allowed.append(native_path)
    donor=None
    if mode!='direct':
        donor=BASE/'donor'/('strict.json' if mode=='changed_donor' else 'closed.json')
        allowed += [BASE/'source.py',BASE/'verify.py',donor,BASE/'donor/original_scene.json',BASE/'donor/original.svg',BASE/'donor/original.png']
    if brief_path is not None:
        brief_path=Path(brief_path).resolve();brief_path.read_text();allowed.append(brief_path)
    invocation={'mode':mode,'created_utc':datetime.now(timezone.utc).isoformat(),
        'method_manifest_sha256':state['manifest_sha256'],'native_path':str(native_path),
        'native_sha256':digest(native_path),'donor_path':str(donor) if donor else None,
        'native_explanation':str(brief_path) if brief_path else None,'output_directory':str(directory),
        'allowed_readable_files':list(map(str,allowed)),'feedback_service':str(BASE/'submit.py'),
        'ordinary_application_not_new_blind_trial':True,'native_eligibility':model.eligibility()}
    invocation_path=directory/'invocation.json'
    invocation_path.write_text(json.dumps(invocation,indent=2)+'\n')
    brief=(f"Execute the frozen learned procedure in mode {mode}.\n\n"
        f"Read {BASE/'planner_prompt.txt'} and {invocation_path}. Read only the allowed_readable_files listed there, "
        f"that invocation itself, and your own files under {directory}. Do not read another runtime, a prepared control, "
        "private target material, this setup utility, or the post-trial derived-family constructor. No external retrieval or other agents.\n\n"
        "Use the native packet and permitted donor to construct finished scene proposals and their native meanings. "
        "Do not modify the invocation or any frozen resource. Submit every candidate through the fixed service. "
        "One complete command, after writing the indicated scene, is:\n\n"
        f"python3 {BASE/'submit.py'} {invocation_path} {directory/'proposal1.json'} --candidate 1 --revision 0\n\n"
        "Candidate IDs are 1–3 and revisions are 0–3. Use actual files you create; preserve all receipts. "
        "After the last submission run:\n\n"
        f"python3 {BASE/'submit.py'} {invocation_path} --select\n\n"
        "Write interpretation.md and effort.json. Distinguish actual submissions from internal reasoning. "
        "Record failures within the fixed budget; do not claim universal discovery or a speed advantage.\n")
    if mode=='direct':brief+='\nNo donor artifact or observations are supplied. Do not read source.py or verify.py.\n'
    (directory/'invocation_brief.txt').write_text(brief)
    return {'invocation':str(invocation_path),'brief':str(directory/'invocation_brief.txt'),
            'native_eligibility':model.eligibility(),'learned_model_invoked':False}


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('native',type=Path)
    parser.add_argument('--mode',choices=('donor','direct','changed_donor','changed_target'),default='donor')
    parser.add_argument('--out',type=Path,required=True);parser.add_argument('--brief',type=Path)
    args=parser.parse_args()
    print(json.dumps(setup(args.native,args.mode,args.out,args.brief),indent=2))
