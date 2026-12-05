"""Can marks derived for native lattice operations also support an exact score cut?"""
import argparse
from fractions import Fraction
import json
from pathlib import Path
import sys

from adapters import analyze_lattice, json_ready, synthesize_lattice

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "lattice_mark_design"))
from organizer import compile_source


def transfer(source):
    if source["kind"] != "lattice":
        raise ValueError("This workflow takes a native scored lattice")
    states = source["states"]
    ids = {name: i for i, name in enumerate(states)}
    native = {"labels": states, "retained": "meet", "arity_budget": 2}
    for op in ("meet", "join"):
        native[op] = [[ids[source[op][s][t]] for t in states] for s in states]
    organized = compile_source(native)
    marks = organized["base_encoding"]
    codes = dict(zip(states, marks["state_codes"]))
    thresholds = [states[i] for i in marks["predicate_native_elements"]]
    report = {"native_mark_thresholds": thresholds, "native_mark_codes": codes,
              "mark_contact_arity": organized["arity_analysis"]["minimum_closure_arity"]}
    # A contact rule can make a join operate correctly even when plain union cannot.
    report["joint_operation_failure"] = None
    for x in states:
        for y in states:
            native_join = source["join"][x][y]
            raw_union = ''.join('1' if '1' in pair else '0' for pair in zip(codes[x], codes[y]))
            if raw_union != codes[native_join]:
                report["joint_operation_failure"] = {"inputs": [x, y], "raw_union": raw_union,
                                                    "native_join": native_join, "native_code": codes[native_join]}
                break
        if report["joint_operation_failure"] is not None:
            break
    structure = analyze_lattice(source)
    if structure["status"] == "law_failure":
        report["cut_outcome"] = structure
        return report

    # The solvers can order their coordinates differently. Identify thresholds by
    # their original elements and check every native state, before fitting scores.
    coordinate = {p: i for i, p in enumerate(structure["primes"])}
    if set(thresholds) != set(coordinate):
        raise ValueError("The engines derive different native threshold sets")
    for s in states:
        if [int(b) for b in codes[s]] != [structure["features"][s][coordinate[p]] for p in thresholds]:
            raise ValueError(f"Cut and drawing interpretations disagree on {s}")
    report["target_vertices_by_mark"] = [structure["target_nodes"][p] for p in thresholds]
    cut = synthesize_lattice(source, source.get("lower"), source.get("upper"))
    report["cut_outcome"] = {"status": cut["status"]}
    if cut["status"] == "score_rejected":
        report["cut_outcome"]["native_separating_row"] = cut["fit"]["dual"]
    elif cut["status"] == "derived":
        side = set(cut["result"]["source_side"])
        returned = ''.join('1' if vertex in side else '0' for vertex in report["target_vertices_by_mark"])
        if returned != codes[cut["native"]]:
            raise ValueError("The cut decodes to different marks")
        report["cut_outcome"].update({"native": cut["native"], "score": Fraction(cut["native_score"]),
                                      "decoded_marks": returned})
    return json_ready(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(transfer(json.loads(args.source.read_text())), indent=2))
    except (ValueError, OSError, TypeError, KeyError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
