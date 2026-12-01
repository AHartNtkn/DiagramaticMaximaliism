#!/usr/bin/env python3
"""Run the complete disclosed and holdout verification gates."""
import argparse
import datetime
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--skip-browser",action="store_true",help="Run mathematical/checker gates only; this is explicitly a partial verification.")
    args=parser.parse_args()
    commands=[[sys.executable,"-m","unittest","discover","-s","tests","-p","test_*.py","-v"],["node","tests/engine_test.js"],["node","tests/analyzer_test.js"],["node","tests/review_regressions.js"],["node","tests/integration.js"],[sys.executable,"generate.py"]]
    if not args.skip_browser:commands.append(["node","tests/browser_replay.js"])
    if (ROOT/"freeze-manifest.json").exists():commands.append([sys.executable,"-I","verify_freeze.py"])
    if (ROOT/"verify_holdout.py").exists():commands.append([sys.executable,"-I","verify_holdout.py"])
    reports=[]
    for command in commands:
        print("Running "+" ".join(command),flush=True)
        start=time.monotonic()
        result=subprocess.run(command,cwd=ROOT,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        print(result.stdout,end="",flush=True)
        reports.append(dict(command=command,exit_code=result.returncode,seconds=round(time.monotonic()-start,3),output=result.stdout))
        if result.returncode:break
    success=len(reports)==len(commands) and all(r["exit_code"]==0 for r in reports)
    report=dict(status="ok" if success else "failed",scope="partial: browser omitted" if args.skip_browser else "complete",completed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),commands=reports)
    (ROOT/"reports").mkdir(exist_ok=True)
    (ROOT/"reports"/"verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="commands"},sort_keys=True))
    if not success:sys.exit(1)

if __name__=="__main__":main()
