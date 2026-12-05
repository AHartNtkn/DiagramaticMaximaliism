#!/usr/bin/env python3
"""Regenerate all native derivations, check them, and build the comparative figures."""
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path
import checker
import check_figures
import engine
import make_inputs
import render

ROOT=Path(__file__).resolve().parent


def main():
    make_inputs.main()
    checks=[]
    totals={"producer_seconds":0.0,"checker_seconds":0.0}
    for path in sorted((ROOT/"inputs").glob("*.json")):
        data=json.loads(path.read_text())
        started=time.perf_counter()
        result=engine.solve(data)
        totals["producer_seconds"]+=time.perf_counter()-started
        expected=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
        assert result["input_sha256"]==expected
        assert all(result[s]["source"]==data[s] for s in ["left","right"])
        (ROOT/"results"/path.name).write_text(json.dumps(result,indent=2)+"\n")
        started=time.perf_counter()
        verified=checker.check(result,ROOT/"PROTOCOL.md")
        totals["checker_seconds"]+=time.perf_counter()-started
        checks.append({"file":path.name,**verified})
    started=time.perf_counter()
    reader=render.render([ROOT/"results"/(x+".json") for x in
                          ["knowledge","groups","heldout","polarity","lift_choices"]],ROOT/"figures")
    edge_reader=render.render([ROOT/"results"/(x+".json") for x in
                               ["inconsistent","knowledge_dissolved"]],ROOT/"render-edge-check")
    totals["render_seconds"]=time.perf_counter()-started
    figure_check=check_figures.check(reader,ROOT/"results")
    edge_check=check_figures.check(edge_reader,ROOT/"results")
    subprocess.run([sys.executable,str(ROOT/"heldout-independent-check.py")],check=True,cwd=ROOT)
    report={"python":platform.python_version(),"platform":platform.platform(),
            "cases":checks,"figure_check":figure_check,"edge_figure_check":edge_check,"timings":totals,
            "input_provenance":"Every saved result source and canonical input hash matched its separate input file.",
            "scope":"Timings describe this run only; no human reading-time measurement."}
    (ROOT/"verification.json").write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps({"verified_cases":len(checks),"figure_check":figure_check,"timings":totals}))


if __name__=="__main__":
    main()
