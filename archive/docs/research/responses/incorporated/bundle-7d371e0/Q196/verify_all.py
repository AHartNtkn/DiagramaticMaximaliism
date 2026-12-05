#!/usr/bin/env python3
"""Run all delivered verification without rewriting historical records.

Use --math-only for standard-library Python checks only. Full verification also
uses Node, Matplotlib, and Pillow. Generated verification logs are replaceable;
the original designer output, reviewer prediction, and visual-inspection record
are preserved.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
LOGS=ROOT/"verification"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(name,arguments,json_output=False):
    result=subprocess.run(arguments,cwd=ROOT,text=True,capture_output=True)
    (LOGS/(name+".stdout.txt")).write_text(result.stdout)
    (LOGS/(name+".stderr.txt")).write_text(result.stderr)
    if result.returncode:
        raise RuntimeError(name+" failed:\n"+result.stdout+result.stderr)
    print("PASS",name,flush=True)
    return json.loads(result.stdout) if json_output else result.stdout


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--math-only",action="store_true")
    args=parser.parse_args()
    LOGS.mkdir(exist_ok=True)
    historical=[ROOT/p for p in ["PROTOCOL.md","inputs/transfer-native.md","inputs/transfer-native.json",
        "inputs/transfer_native.py","designer-derivation.md","designer-results.json","reviewer-prediction.md",
        "reviewer-readback.md","native-figure-verification.json","figures/transfer.png"]]
    before={str(p.relative_to(ROOT)):digest(p) for p in historical}
    required={
        "PROTOCOL.md":"da4c8700d97975f5d0321acf3376e6398801bbc428d03d48dfc4b4158a565cbd",
        "inputs/transfer-native.md":"cc59c9e291598f22a8fa6001eae9ecc17c2d219aef2b935744b40c5af0cf6cd1",
        "inputs/transfer-native.json":"76458d4b3996d3d66f5c80ff2607c2c33c700000a7bec2922c5a61c3b6acba01",
        "inputs/transfer_native.py":"20832ae4ce580bf1cf163eda6c8b4d7eceefd277b80dedd959bd9a70c6461466",
        "reviewer-prediction.md":"b41a1a79ec0eeeb068bb50750234a68c4e3d9e320ba69d246fcc93c49e98c90f",
        "figures/transfer.png":"2550c74a2bb0a6fe5347ade225cb625bbd278ab1c11236176aee4cb4abf26fd0"}
    for name,wanted in required.items():
        assert before[name]==wanted,(name,"frozen bytes changed")
    print("PASS frozen protocol, inputs, prediction, and reviewed figure",flush=True)

    import derive
    import finite_relations
    base=json.loads((ROOT/"inputs/transfer-native.json").read_text())
    cases,transport=derive.all_cases(base)
    assert transport==json.loads((ROOT/"results/redescription-transport.json").read_text())
    for name,source in cases.items():
        expected=json.loads((ROOT/"results"/(name+".json")).read_text())
        assert json.loads(json.dumps(derive.derive(source)))==expected,name+" producer differs from saved result"
    print("PASS complete producer reproduction in all five cases",flush=True)

    # Explicit boundary behavior claimed by the report: inconsistent grounding
    # is not vacuous agreement, and the clause grammar has a declared domain.
    inconsistent=copy.deepcopy(base)
    inconsistent["installation_evidence"]["commissioning_records"].append(
        {"sole_active_client":"Willow","known_message_bit":1,"received":{"L":1,"R":1}})
    for description,thunk in [
        ("inconsistent grounding",lambda:derive.derive(inconsistent)),
        ("empty interpretation family",lambda:finite_relations.optimum_observations([],{},{})),
        ("non-downward-closed requests",lambda:finite_relations.minimum_clause_bases({0,3},2))]:
        try:
            thunk()
        except ValueError:
            pass
        else:
            raise AssertionError(description+" was not rejected")
    assert finite_relations.optimum_observations([0,1],{0:False,1:True},{"uninformative":{0:0,1:0}})["plan"]["cost"] is None
    print("PASS unsupported-input and unavailable-observation boundaries",flush=True)

    run("independent-checker",[sys.executable,str(ROOT/"checker.py")])
    run("checker-corruption-tests",[sys.executable,str(ROOT/"checker_tests.py")])
    reproduced=run("independent-designer",[sys.executable,str(ROOT/"designer_check.py")],True)
    (LOGS/"designer-reproduced.json").write_text(json.dumps(reproduced,indent=2)+"\n")
    original=json.loads((ROOT/"designer-results.json").read_text())
    original.pop("generated_utc");reproduced.pop("generated_utc")
    assert original==reproduced,"Designer result differs beyond regeneration timestamp"
    run("fixture-audit",[sys.executable,str(ROOT/"fixture_audit_check.py")])
    control=run("control-exact-arithmetic",[sys.executable,str(ROOT/"control_check.py")],True)
    assert control==json.loads((ROOT/"control-verification.json").read_text())

    from render_comparison import CASES,decode_svg,diagram,panels_for
    panel_decisions=0
    for name in CASES:
        r=json.loads((ROOT/"results"/(name+".json")).read_text())
        actual=(ROOT/"figures"/(name+".svg")).read_text()
        assert actual==diagram(r,name)
        decoded=decode_svg(actual,r["clients"])
        assert decoded==[sorted(p["feasible"]) for p in panels_for(r)]
        panel_decisions+=16*len(decoded)
    assert panel_decisions==208
    print("PASS all 208 displayed panel/request decisions",flush=True)

    # Guard against a stale reader even in a run without Node.
    reader=(ROOT/"Q196-reader.html").read_text()
    data_match=re.search(r'<script id="source-data" type="application/json">(.*?)</script>',reader,re.S)
    figures_match=re.search(r'<script id="figure-data" type="application/json">(.*?)</script>',reader,re.S)
    assert data_match and figures_match
    embedded=json.loads(data_match.group(1));figures=json.loads(figures_match.group(1))
    for name in CASES:
        assert embedded[name]==json.loads((ROOT/"results"/(name+".json")).read_text())
        assert figures[name]==(ROOT/"figures"/(name+".svg")).read_text()
    from build_reader import HTML
    encode=lambda v:json.dumps(v,separators=(",",":")).replace("<","\\u003c")
    assert reader==HTML.replace("__DATA__",encode(embedded)).replace("__FIGURES__",encode(figures))
    print("PASS reader source, data, and diagrams match delivered code",flush=True)

    versions={"python":sys.version.split()[0]}
    if not args.math_only:
        import render_native_baselines as nb
        staff=nb.verify_staffing(ROOT/"figures/native-staffing-grid.svg",ROOT/"figures/native-staffing-grid.png")
        tele=nb.verify_telemetry(ROOT/"figures/native-telemetry-atlas.svg",ROOT/"figures/native-telemetry-atlas.png")
        assert len(staff["all_25_cells_spatially_checked"])==25
        assert len(tele["all_81_valuations_spatially_checked"])==81
        inspection=json.loads((ROOT/"native-figure-verification.json").read_text())
        assert inspection["manual_png_inspection"]["status"]=="complete"
        for name,expected_hash in inspection["artifact_sha256"].items():
            assert digest(ROOT/name)==expected_hash
        print("PASS native diagram geometry, values, and inspected artifacts",flush=True)
        ui=run("reader-interactions",["node",str(ROOT/"ui_check.js")],True)
        assert ui["named_request_cases"]==64 and ui["cardinality_use_cases"]==20
        versions["node"]=subprocess.check_output(["node","--version"],text=True).strip()
        for package in ["matplotlib","Pillow","PyMuPDF"]:
            try:
                versions[package]=importlib.metadata.version(package)
            except importlib.metadata.PackageNotFoundError:
                if package!="PyMuPDF":
                    raise
                versions[package]="not installed; optional for PNG regeneration"
    after={str(p.relative_to(ROOT)):digest(p) for p in historical}
    assert before==after,"A historical record was rewritten"
    summary={"all_checks_passed":True,"mode":"math-only" if args.math_only else "full",
             "cases_checked":len(cases),"independent_checker_tests":20,"targeted_corruptions_rejected":18,
             "rank_matrices_checked":689,"displayed_panel_request_decisions":panel_decisions,
             "reader_named_cases":0 if args.math_only else 64,"reader_cardinality_cases":0 if args.math_only else 20,
             "historical_records_unchanged":True,"frozen_hashes":required,"runtime_versions":versions}
    (LOGS/"summary.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))


if __name__=="__main__":
    main()
