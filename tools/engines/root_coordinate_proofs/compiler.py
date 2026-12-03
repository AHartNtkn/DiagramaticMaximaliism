"""Consume a checked producer atlas and compile edits through its actual views."""
import argparse
import copy
from fractions import Fraction
import json

import exact
from cad_producer import construct_cad
from contract import (load_json, pread, pjson, const, variable, add, scale, substitute,
                      assignment_slice, formula_value)


def compile_program(request, atlas):
    from checker import check_atlas
    check_atlas(request, atlas)
    problem = atlas["problem"]
    names, n = problem["variables"], len(problem["variables"])
    legal = [c for c in atlas["cad"]["cells"] if c["level"] == n and c.get("truth")]
    edits = []
    for source_edit in problem["edits"]:
        entry = copy.deepcopy(source_edit)
        if entry["kind"] == "map":
            view_updates = {}
            for name, view in atlas["views"].items():
                axes = view["axes"]
                inverse = [scale(add(variable(i, n), const(-Fraction(a["offset"]), n)),
                                 1/Fraction(a["scale"])) for i, a in enumerate(axes)]
                updates = []
                for image, a in zip(entry["images"], axes):
                    transformed = add(scale(substitute(pread(image, n), inverse), Fraction(a["scale"])),
                                      const(Fraction(a["offset"]), n))
                    updates.append(pjson(transformed))
                view_updates[name] = updates
            domain = [c for c in legal if formula_value(entry["domain"], c["signs"])]
            guarded = [c for c in legal if formula_value(entry["guard"], c["signs"])]
            bad_h = [c for c in domain if formula_value(problem["hypotheses"], c["signs"]) and
                     not formula_value(entry["target_hypotheses"], c["signs"])]
            bad_window = [c for c in guarded if not formula_value(entry["target_source"], c["signs"])]
            entry["display_updates"] = view_updates
            entry["checks"] = {"preserves_hypotheses": not bool(bad_h),
                               "guard_implies_legal_target": not bool(bad_window),
                               "hypothesis_counterexample": dict(zip(names, bad_h[0]["sample"])) if bad_h else None,
                               "guard_counterexample": dict(zip(names, bad_window[0]["sample"])) if bad_window else None}
        else:
            sliced = assignment_slice(problem, entry["values"])
            m = len(sliced["variables"])
            cad = exact.decide(sliced["polynomials"], sliced["source"], 0) if m == 0 else construct_cad({
                "kind": "cad", "variables": sliced["variables"], "polynomials": sliced["polynomials"],
                "formula": sliced["source"]})
            targets = [c for c in cad["cells"] if c["level"] == m and c.get("truth")]
            entry["completion"] = {"slice": sliced, "cad": cad,
                                   "target_cells": [c["id"] for c in targets],
                                   "cardinality": "continuum" if any(c["dimension"] for c in targets) else len(targets)}
        edits.append(entry)
    return {"format": "root-program/1", "atlas": copy.deepcopy(atlas), "edits": edits,
            "transition_rule": "decode_actual_chart_then_edit_then_locate_actual_target",
            "witness": "chart_id_and_all_open_unit_parameters"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request")
    parser.add_argument("atlas")
    parser.add_argument("-o", "--output", required=True)
    args = parser.parse_args()
    request = load_json(args.request)
    atlas = load_json(args.atlas)
    program = compile_program(request, atlas)
    from checker import check_program
    check_program(request, program)
    with open(args.output, "w") as stream:
        json.dump(program, stream, indent=2, allow_nan=False)
    print(json.dumps({"status": "COMPILED", "edits": len(program["edits"]), "output": args.output}))


if __name__ == "__main__":
    main()
