#!/usr/bin/env python3
"""Reproduce exact discovery controls and ablations, checking each in isolation."""
import argparse
import collections
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import synthesizer


ABLATIONS = [
    ("no_sonc","motzkin",["sonc"],"proved_rational_sos"),
    ("single_circuit_only","adjacent_triangles",["multi_circuit","sos","rational_sos"],"unknown"),
    ("no_coefficient_splitting","adjacent_triangles",["coefficient_splitting","sos","rational_sos"],"unknown"),
    ("no_sos_or_rational","sos_not_sonc",["sos","rational_sos"],"unknown"),
    ("no_rational_fallback","translated_motzkin",["rational_sos"],"unknown"),
    ("no_counterexample_search","motzkin_false",["counterexample"],"unknown"),
    ("no_positive_provers","motzkin",["sonc","sos","rational_sos"],"unknown"),
    ("all_rules_disabled","motzkin",["sonc","sos","rational_sos","counterexample"],"unknown")]


def save(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(data,indent=2,sort_keys=True)+"\n")


def isolated_check(checker, document, problem, temp):
    save(temp/"certificate.json",document)
    save(temp/"input.json",problem)
    proc = subprocess.run([sys.executable,"-I",str(checker),str(temp/"certificate.json"),"--problem",str(temp/"input.json")],cwd=temp,text=True,capture_output=True)
    if proc.returncode not in (0,2):
        raise ValueError("isolated checker rejected: "+proc.stdout+proc.stderr)
    result = json.loads(proc.stdout)
    if result["status"] != document["status"] or bool(result["verified"]) != (document["status"] != "unknown"):
        raise ValueError("isolated checker status mismatch")
    return result


def run(root, output, case_ids=None, include_ablations=True):
    root, output = Path(root), Path(output)
    cases = json.loads((root/"benchmark_cases.json").read_text())["cases"]
    indexed = {c["id"]:c for c in cases}
    summary = {"schema":"q70.results.v1","controls":[],"ablations":[],"isolated_checker_replays":0}
    with tempfile.TemporaryDirectory(prefix="q70-isolated-checker-") as td:
        temp = Path(td)
        checker = temp/"checker.py"
        shutil.copyfile(root/"checker.py",checker)
        for c in cases:
            if case_ids is not None and c["id"] not in case_ids:
                continue
            p = c["problem"]
            # Only the raw polynomial and explicitly selected rules cross this interface.
            doc = synthesizer.synthesize(p,disable=set(c["disable"]))
            checked = isolated_check(checker,doc,p,temp)
            if doc["status"] != c["expected"]:
                raise AssertionError(c["id"]+": expected "+c["expected"]+", got "+doc["status"])
            save(output/"inputs"/(c["id"]+".json"),p)
            save(output/"certificates"/(c["id"]+".json"),doc)
            save(output/"checked"/(c["id"]+".json"),checked)
            if max((sum(e) for e,_ in p["terms"]),default=0) <= synthesizer.LIMITS["degree"]:
                g = synthesizer.geometry(p)
                simplices = [sorted(v["exp"] for v in cc["outer"]) for cc in doc["certificate"].get("circuits",[])]
                g["certificate_simplices"] = simplices
                g["selected_triangulation_index"] = next((i for i,tr in enumerate(g["triangulations"]) if sorted(sorted(s) for s in tr) == sorted(simplices)),None)
                save(output/"geometry"/(c["id"]+".json"),g)
            row = {"id":c["id"],"status":doc["status"],"verified":checked["verified"]}
            if "circuit_checks" in checked:
                row["circuits"] = len(checked["circuit_checks"])
                row["power_checks"] = checked["circuit_checks"]
            if "equality" in checked:
                row["zero_locus_proved_empty"] = checked["equality"]["definitely_empty"]
            if "point" in checked:
                row.update(point=checked["point"],value=checked["value"])
            summary["controls"].append(row)
            summary["isolated_checker_replays"] += 1
        if include_ablations:
            for name,case,disabled,expected in ABLATIONS:
                p = indexed[case]["problem"]
                doc = synthesizer.synthesize(p,disable=set(disabled))
                checked = isolated_check(checker,doc,p,temp)
                if doc["status"] != expected:
                    raise AssertionError("ablation "+name+" returned "+doc["status"]+", expected "+expected)
                save(output/"ablations"/(name+".json"),doc)
                summary["ablations"].append({"id":name,"case":case,"disabled":disabled,"status":doc["status"],"verified":checked["verified"]})
                summary["isolated_checker_replays"] += 1
    summary["status_counts"] = dict(sorted(collections.Counter(c["status"] for c in summary["controls"]).items()))
    if include_ablations and (root/"obstruction_checker.py").exists():
        proc = subprocess.run([sys.executable,"-I",str(root/"obstruction_checker.py"),str(root/"obstruction_certificates.json")],cwd=root,text=True,capture_output=True)
        if proc.returncode:
            raise ValueError("independent cone exclusion check failed: "+proc.stdout+proc.stderr)
        exclusion = json.loads(proc.stdout)
        save(output/"obstructions_checked.json",exclusion)
        summary["cone_exclusions"] = len(exclusion["results"])
    save(output/"summary.json",summary)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,default=Path(__file__).resolve().parent/"results")
    args = parser.parse_args()
    result = run(Path(__file__).resolve().parent,args.output)
    print(json.dumps({"controls":len(result["controls"]),"ablations":len(result["ablations"]),"isolated_checker_replays":result["isolated_checker_replays"],"status_counts":result["status_counts"]},sort_keys=True))


if __name__ == "__main__":
    main()
