#!/usr/bin/env python3
"""Write the three preregistered Q79 worlds. The holdout is deliberately absent."""
from pathlib import Path
import argparse
import json


def worlds():
    w1 = {"schema": "q79.request.v1", "id": "world1", "title": "Planar interchange, scalars, and associator coherence", "jobs": [
        {"id": "interchange", "kind": "planar", "types": ["A", "B", "C", "X", "Y", "Z"],
         "generators": {"f": {"in": ["A"], "out": ["B"]}, "f2": {"in": ["B"], "out": ["C"]},
                        "g": {"in": ["X"], "out": ["Y"]}, "g2": {"in": ["Y"], "out": ["Z"]}},
         "lanes": ["A", "X"], "events": [{"id": "f1", "gen": "f", "lane": 0}, {"id": "f2", "gen": "f2", "lane": 0},
                                                  {"id": "g1", "gen": "g", "lane": 1}, {"id": "g2", "gen": "g2", "lane": 1}]},
        {"id": "eckmann_hilton", "kind": "scalars", "labels": ["alpha", "beta"]},
        {"id": "K4", "kind": "associahedron", "leaves": ["a", "b", "c", "d"]},
        {"id": "K5", "kind": "associahedron", "leaves": ["a", "b", "c", "d", "e"]},
        {"id": "invertible_incoherent_cochain", "kind": "cochain", "table": [[0, 1], [1, 0]], "omega": ["1"] * 7 + ["2"], "probe": [1, 1, 1, 1]},
        {"id": "nontrivial_coherent_cocycle", "kind": "cochain", "table": [[0, 1], [1, 0]], "omega": ["1"] * 7 + ["-1"], "probe": [1, 1, 1, 1]}
    ]}
    w2 = {"schema": "q79.request.v1", "id": "world2", "title": "Planar, braided, framed, and symmetric dimensions", "jobs": [
        {"id": "planar_crossing_obstruction", "kind": "braid", "strands": ["A"] * 3, "mode": 2, "start": [1], "goal": [-1], "max_steps": 2},
        {"id": "braid_R2", "kind": "braid", "strands": ["A", "B", "C"], "mode": 3, "start": [1, -1, 2], "goal": [2], "max_steps": 2},
        {"id": "braid_R3", "kind": "braid", "strands": ["A", "B", "C"], "mode": 3, "start": [1, 2, 1], "goal": [2, 1, 2], "max_steps": 2},
        {"id": "braid_square_separated", "kind": "braid", "strands": ["A"] * 3, "mode": 3, "start": [1, 1], "goal": [], "max_steps": 2},
        {"id": "braid_crossing_flip_separated", "kind": "braid", "strands": ["A"] * 3, "mode": 3, "start": [1], "goal": [-1], "max_steps": 2},
        {"id": "symmetric_square", "kind": "braid", "strands": ["A"] * 3, "mode": 4, "start": [1, 1], "goal": [], "max_steps": 2},
        {"id": "symmetric_crossing_flip", "kind": "braid", "strands": ["A"] * 3, "mode": 4, "start": [1], "goal": [-1], "max_steps": 2},
        {"id": "far_commutation", "kind": "braid", "strands": ["A"] * 4, "mode": 3, "start": [1, 3], "goal": [3, 1], "max_steps": 2},
        {"id": "ribbon_twist", "kind": "ribbon", "delta": 1, "twist": 0},
        {"id": "yang_baxter_hexagon", "kind": "permutohedron", "n": 3},
        {"id": "four_strand_coherence_sphere", "kind": "permutohedron", "n": 4, "higher_coherence": "adjoin_rank3_cell"}
    ]}
    w3 = {"schema": "q79.request.v1", "id": "world3", "title": "Directed rewriting and critical-pair certificates", "jobs": [
        {"id": "confluent_critical_pair", "kind": "rewrite", "coherence": "adjoin_joining_faces", "alphabet": ["a", "b", "c", "x", "y", "z"],
         "rules": [{"id": "ab", "lhs": ["a", "b"], "rhs": ["x"]}, {"id": "bc", "lhs": ["b", "c"], "rhs": ["y"]},
                   {"id": "xc", "lhs": ["x", "c"], "rhs": ["z"]}, {"id": "ay", "lhs": ["a", "y"], "rhs": ["z"]}], "start": ["a", "b", "c"]},
        {"id": "nonconfluent_control", "kind": "rewrite", "coherence": "adjoin_joining_faces", "alphabet": ["a", "b"],
         "rules": [{"id": "choose_a", "lhs": ["a", "b"], "rhs": ["a"]}, {"id": "choose_b", "lhs": ["a", "b"], "rhs": ["b"]}], "start": ["a", "b"]},
        {"id": "disjoint_rewrite_square", "kind": "rewrite", "coherence": "adjoin_joining_faces", "alphabet": ["a", "b"],
         "rules": [{"id": "contract_a", "lhs": ["a", "a"], "rhs": ["a"]}, {"id": "contract_b", "lhs": ["b", "b"], "rhs": ["b"]}], "start": ["a", "a", "b", "b"]}
    ]}
    return [w1, w2, w3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=Path(__file__).resolve().parent / "worlds")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for w in worlds():
        (args.output / (w["id"] + ".json")).write_text(json.dumps(w, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "worlds": 3, "output": str(args.output)}))


if __name__ == "__main__":
    main()
