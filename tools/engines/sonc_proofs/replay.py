#!/usr/bin/env python3
"""Independent reproducibility entry point; Python and Node are the only runtimes."""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import holdout_runner
import manifest_tool
import run_all


def command(args, root):
    proc = subprocess.run(args,cwd=root,text=True,capture_output=True)
    if proc.returncode:
        raise RuntimeError("command failed: "+" ".join(map(str,args))+"\n"+proc.stdout+proc.stderr)
    return proc.stdout+proc.stderr


def compare_holdout_artifacts(saved, fresh):
    for name in ["certificate.json","checked.json","geometry.json","result.json"]:
        if json.loads((saved/name).read_text()) != json.loads((fresh/name).read_text()):
            raise ValueError("archived holdout artifact differs from fresh execution: "+name)


def concise_exclusion(result):
    fields = ("kind","verified","basis_size","problem_sha256","functional_value")
    summary = {k:result[k] for k in fields if k in result}
    if "obstruction" in result:
        summary["obstruction"] = {k:v for k,v in result["obstruction"].items() if k != "linear_witness"}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pre-freeze",action="store_true",help="development verification only, no blind-holdout claim")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    report = {"schema":"q70.replay.v1"}
    if not args.pre_freeze:
        report["freeze"] = manifest_tool.verify(root)
    tests = command([sys.executable,"-m","unittest","discover","-v"],root)
    match = re.search(r"Ran (\d+) tests",tests)
    report["python_tests"] = int(match.group(1)) if match else None
    node = command(["node","test_explorer.js"],root)
    report["node_state_groups"] = int(re.search(r"(\d+) exact explorer checks passed",node).group(1))
    if (root/"test_dom.js").exists():
        report["node_dom"] = command(["node","test_dom.js"],root).strip()
    with tempfile.TemporaryDirectory(prefix="q70-reproduce-") as td:
        output = Path(td)
        results = run_all.run(root,output)
        compared = 0
        for generated in sorted(output.rglob("*.json")):
            relative = generated.relative_to(output)
            saved = root/"results"/relative
            if not saved.exists() or json.loads(saved.read_text()) != json.loads(generated.read_text()):
                raise ValueError("saved report does not reproduce: "+str(relative))
            compared += 1
        report["reproduced_json_files"] = compared
        report["isolated_checker_replays"] = results["isolated_checker_replays"]
        report["controls"] = len(results["controls"])
        report["ablations"] = len(results["ablations"])
    if (root/"obstruction_checker.py").exists():
        exclusions = json.loads(command([sys.executable,"-I","obstruction_checker.py","obstruction_certificates.json"],root))
        report["obstructions"] = [concise_exclusion(r) for r in exclusions["results"]]
    if not args.pre_freeze:
        if not (root/"holdout"/"input.json").exists():
            raise ValueError("no post-freeze holdout exists")
        with tempfile.TemporaryDirectory(prefix="q70-holdout-reproduce-") as td:
            fresh_directory = Path(td)
            fresh = holdout_runner.run(root,output=fresh_directory)
            compare_holdout_artifacts(root/"holdout",fresh_directory)
        report["holdout"] = fresh
        if (root/"holdout"/"non_sos_certificate.json").exists():
            report["holdout_non_sos"] = concise_exclusion(json.loads(command([sys.executable,"-I","obstruction_checker.py","holdout/non_sos_certificate.json","--problem","holdout/input.json"],root)))
        report["freeze_after_replay"] = manifest_tool.verify(root)
    report["status"] = "ok"
    print(json.dumps(report,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
