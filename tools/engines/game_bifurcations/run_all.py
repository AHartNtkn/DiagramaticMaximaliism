#!/usr/bin/env python3
"""Rebuild all derived artifacts and run every required verification gate."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime,timezone

ROOT=Path(__file__).resolve().parent

def main():
    logs=ROOT/'results'/'logs';logs.mkdir(parents=True,exist_ok=True)
    commands=[['python3','build_reports.py'],['python3','build_ledgers.py'],
              ['python3','quality.py'],['python3','verify_obstructions.py'],
              ['python3','build_explorer.py'],['python3','-m','unittest','discover','-v'],
              ['node','test_explorer.js'],['python3','verify_saved_reports.py'],
              ['python3','test_ui.py']]
    if (ROOT/'freeze-manifest.json').exists():
        commands.insert(0,['python3','freeze.py','verify'])
        commands.append(['python3','freeze.py','verify'])
    records=[]
    for index,command in enumerate(commands):
        process=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=300)
        output=process.stdout+process.stderr
        log=logs/(str(index).zfill(2)+'-'+Path(command[0]).name+'.log')
        log.write_text(output)
        records.append({'command':command,'returncode':process.returncode,
                        'log':str(log.relative_to(ROOT)),
                        'log_sha256':hashlib.sha256(log.read_bytes()).hexdigest()})
        print('PASS' if process.returncode==0 else 'FAIL',' '.join(command),flush=True)
        if process.returncode:
            print(output[-12000:])
            raise SystemExit(process.returncode)
    result={'schema':'q66/verification1','completed_utc':datetime.now(timezone.utc).isoformat(),
            'all_required_commands_passed':True,'commands':records,
            'visual_browser_scope':'Optional test_ui.py records whether a real browser was available. Node tests exercise actual event handlers and offline HTML scripts.'}
    (ROOT/'results'/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'commands_passed':len(records),'report':'results/verification.json'}))

if __name__=='__main__':main()
