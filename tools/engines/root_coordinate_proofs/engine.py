"""Task-driven CAD/root-chart producer. No user-supplied charts or proof figures."""
import argparse
from fractions import Fraction
import json

import exact
from cad_producer import construct_cad
from reductions import discover_reductions
from contract import (normalize, load_json, formula_value, make_views, path_for,
                      task_evidence_indices, sample_record)


def fiber_rows(problem, cad):
    if problem["task"]["kind"] != "fiber_count":
        return []
    cells = {c["id"]: c for c in cad["cells"]}
    lo, hi = map(Fraction, problem["window"][problem["variables"][0]])
    rows = []
    for base in cad["cells"]:
        if base["level"] != 1:
            continue
        point = exact.deserialize_sample(base["sample"])[0]
        if exact.ra_sgn(point - lo) < 0 or exact.ra_sgn(point - hi) > 0:
            continue
        admitted = [cells[c] for c in base["children"]
                    if formula_value(problem["source"], cells[c]["signs"]) and
                    formula_value(problem["hypotheses"], cells[c]["signs"])]
        total = "continuum" if any(c["kind"] == "sector" for c in admitted) else len(admitted)
        counts = {}
        for name, f in problem["classifiers"].items():
            selected = [c for c in admitted if formula_value(f, c["signs"])]
            counts[name] = "continuum" if any(c["kind"] == "sector" for c in selected) else len(selected)
        selection = problem["task"].get("select")
        rows.append({"parameter_cell": base["id"], "path": path_for(cad, base["id"]),
                     "sample": base["sample"][0], "total": total, "class_counts": counts,
                     "admitted_sections": [c["id"] for c in admitted if c["kind"] == "section"],
                     "selected": counts[selection["class"]] == selection["count"] if selection else None})
    return rows


def synthesize(request):
    problem = normalize(request)
    names = problem["variables"]
    cad = construct_cad({"kind": "cad", "variables": names,
                        "polynomials": problem["polynomials"], "formula": problem["source"]})
    legal = [c for c in cad["cells"] if c["level"] == len(names) and c["truth"]]
    charts, inference = [], []
    cells = {c["id"]: c for c in cad["cells"]}
    for leaf in legal:
        path = path_for(cad, leaf["id"])
        for step in path:
            if step["kind"] == "sector":
                parent = cells[cells[step["cell"]]["parent"]]
                root_count = (len(parent["children"]) - 1) // 2
                if not 0 < step["sector_index"] < root_count:
                    raise ValueError("legal bounded source has an unexpectedly unbounded CAD sector")
        charts.append({"id": leaf["id"], "path": path,
                       "parameters": [{"name": "lambda_" + names[s["level"] - 1], "level": s["level"]}
                                      for s in path if s["kind"] == "sector"],
                       "parameter_domain": "open_unit_cube", "meaning": "individual_source_state"})
        inference.append({"chart_id": leaf["id"], "signs": leaf["signs"],
                          "hypotheses": formula_value(problem["hypotheses"], leaf["signs"]),
                          "claim": formula_value(problem["claim"], leaf["signs"]) if problem["claim"] else None,
                          "evidence_polynomials": task_evidence_indices(problem),
                          "rule": "all_real_roots_sign_parity"})
    legal_h = [c for c in legal if formula_value(problem["hypotheses"], c["signs"])]
    kind = problem["task"]["kind"]
    if kind == "prove":
        bad = [c for c in legal_h if not formula_value(problem["claim"], c["signs"])]
        verdict = {"status": "DISPROVED" if bad else "PROVED", "nonvacuous": bool(legal_h),
                   "counterexample": dict(zip(names, bad[0]["sample"])) if bad else None}
    elif kind == "witness":
        good = [c for c in legal_h if formula_value(problem["condition"], c["signs"])]
        verdict = {"status": "WITNESS_FOUND" if good else "NO_WITNESS",
                   "witness": dict(zip(names, good[0]["sample"])) if good else None}
    elif kind == "value":
        verdict = {"status": "VALUE_RULE"}
    else:
        verdict = {"status": "FIBER_COUNTS"}
    return {"format": "root-atlas/1", "source": request,
            "problem": problem, "cad": cad, "views": make_views(problem), "charts": charts,
            "inference": inference, "verdict": verdict, "fiber_rows": fiber_rows(problem, cad),
            "reductions": discover_reductions(problem, legal),
            "generation": {"grammar": "root-line-atlas/1", "supplied_geometry": False,
                           "variable_order": names, "chart_coordinates": "recursive_root_interpolation",
                           "proof_rule": "Sturm_complete_roots_then_leading_sign_and_multiplicity_parity"}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()
    with open(args.request) as stream:
        result = synthesize(json.load(stream))
    with open(args.output, "w") as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
    print(json.dumps({"status": result["verdict"]["status"], "charts": len(result["charts"]),
                      "output": args.output}))


if __name__ == "__main__":
    main()
