#!/usr/bin/env python3
"""Reproduce the two first-committed sources using only Python's standard library.

The construction and this script are private until predictions are sealed.
This program writes exact native tables; it does not search for target results.
"""
from __future__ import annotations

import argparse
import itertools
import json
from pathlib import Path
import time
from datetime import datetime, timezone


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def generate(output_root: Path) -> dict:
    started = datetime.now(timezone.utc).isoformat(timespec="microseconds")
    wall_start, cpu_start = time.perf_counter(), time.process_time()
    costs = {"permutation_candidates": 0, "parity_pair_comparisons": 0,
             "composition_cells": 0, "inverse_cells": 0,
             "vector_subset_candidates": 0, "closure_pair_checks": 0,
             "meet_cells": 0, "join_cells": 0, "span_xor_evaluations": 0,
             "additional_derived_property_evaluations": 0}

    permutations = []
    for permutation in itertools.permutations(range(4)):
        costs["permutation_candidates"] += 1
        inversions = 0
        for i in range(4):
            for j in range(i + 1, 4):
                inversions += permutation[i] > permutation[j]
                costs["parity_pair_comparisons"] += 1
        if inversions % 2 == 0:
            permutations.append(permutation)
    a_ids = [f"a{i:02d}" for i in range(len(permutations))]
    a_index = dict(zip(permutations, a_ids))
    composition = []
    inverse = []
    for p in permutations:
        row = []
        for q in permutations:
            row.append(a_index[tuple(p[q[i]] for i in range(4))])
            costs["composition_cells"] += 1
        composition.append(row)
        inv = [0] * 4
        for i in range(4):
            inv[p[i]] = i
        inverse.append(a_index[tuple(inv)])
        costs["inverse_cells"] += 1

    subspaces = []
    for mask in range(1, 256, 2):
        costs["vector_subset_candidates"] += 1
        vectors = [v for v in range(8) if mask & (1 << v)]
        closed = True
        for u in vectors:
            for v in vectors:
                costs["closure_pair_checks"] += 1
                if not mask & (1 << (u ^ v)):
                    closed = False
                    break
            if not closed:
                break
        if closed:
            subspaces.append(mask)
    b_ids = [f"b{i:02d}" for i in range(len(subspaces))]
    b_index = dict(zip(subspaces, b_ids))
    meet, join = [], []
    for first in subspaces:
        meet_row, join_row = [], []
        for second in subspaces:
            meet_row.append(b_index[first & second])
            costs["meet_cells"] += 1
            span = {0}
            for v in range(8):
                if (first | second) & (1 << v):
                    old = tuple(sorted(span))
                    span.update(u ^ v for u in old)
                    costs["span_xor_evaluations"] += len(old)
            span_mask = sum(1 << v for v in span)
            join_row.append(b_index[span_mask])
            costs["join_cells"] += 1
        meet.append(meet_row)
        join.append(join_row)

    private = output_root / "custodian" / "private"
    public = output_root / "sources"
    table_a = {"source": "A", "elements": a_ids, "operations": {
        "compose": {"arity": 2, "kind": "operation", "table": composition},
        "inverse": {"arity": 1, "kind": "operation", "table": inverse}}}
    table_b = {"source": "B", "elements": b_ids, "operations": {
        "meet": {"arity": 2, "kind": "operation", "table": meet},
        "join": {"arity": 2, "kind": "operation", "table": join}}}
    write_json(private / "A.table.json", table_a)
    write_json(private / "B.table.json", table_b)
    write_json(private / "construction_metadata.json", {
        "A": {"construction": "Even permutations of (0,1,2,3); compose(p,q)[i] = p[q[i]].",
              "native_identifiers": dict(zip(a_ids, permutations))},
        "B": {"construction": "XOR-closed subsets of {0,...,7} that include 0; vectors are three-bit coordinates over F2. Meet is intersection; join is linear span of union.",
              "native_identifiers": dict(zip(b_ids, subspaces))}})
    schema = {
        "schema_version": 1,
        "access": {
            "definition": "The exact native definition is the committed operation table for each source. The tables are held privately by the custodian. During initial investigation, investigators may access entries only through query.py. Full native tables and their construction are withheld until predictions are fixed under the governing procedure.",
            "request_unit": "One named operation evaluated at one fully specified tuple of native identifiers.",
            "budget": "At most 128 requested cells per (role, source) investigation. Every submitted request, including an invalid request, counts. Distinct roles have independent budgets.",
            "privacy": "Access restrictions are procedural; filesystem permissions are not a security boundary.",
            "no_derived_endpoint": True},
        "sources": {
            "A": {"elements": a_ids,
                  "operations": {"compose": {"arity": 2, "kind": "operation", "domain": "A x A", "codomain": "A"},
                                 "inverse": {"arity": 1, "kind": "operation", "domain": "A", "codomain": "A"}},
                  "declared_laws": [
                      "For every x,y,z in A: compose(compose(x,y),z) = compose(x,compose(y,z)).",
                      "For every x in A: compose(a00,x) = x = compose(x,a00).",
                      "For every x in A: compose(inverse(x),x) = a00 = compose(x,inverse(x))."]},
            "B": {"elements": b_ids,
                  "operations": {"meet": {"arity": 2, "kind": "operation", "domain": "B x B", "codomain": "B"},
                                 "join": {"arity": 2, "kind": "operation", "domain": "B x B", "codomain": "B"}},
                  "declared_laws": [
                      "For every x,y in B: meet(x,y) = meet(y,x), and join(x,y) = join(y,x).",
                      "For every x,y,z in B: meet(meet(x,y),z) = meet(x,meet(y,z)), and join(join(x,y),z) = join(x,join(y,z)).",
                      "For every x in B: meet(x,x) = x = join(x,x).",
                      "For every x,y in B: meet(x,join(x,y)) = x = join(x,meet(x,y))."]}}}
    write_json(public / "schema.json", schema)
    costs.update({"started_at_utc": started,
                  "finished_at_utc": datetime.now(timezone.utc).isoformat(timespec="microseconds"),
                  "generation_wall_seconds": time.perf_counter() - wall_start,
                  "generation_cpu_seconds": time.process_time() - cpu_start,
                  "native_table_cells_written": len(a_ids) ** 2 + len(a_ids) + 2 * len(b_ids) ** 2,
                  "source_pair_generations": 1,
                  "candidate_rejections_after_table_generation": 0,
                  "scope": "Construction and exact-table materialization only; no law sweep, target search, or derived-property validation."})
    write_json(private / "generation_costs.json", costs)
    return {"sources": ["A", "B"], "public_schema_written": True,
            "private_tables_written": True, "wall_seconds": costs["generation_wall_seconds"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-root", type=Path, required=True)
    args = parser.parse_args()
    protected = [args.output_root / "sources/schema.json",
                 args.output_root / "custodian/private/A.table.json",
                 args.output_root / "custodian/private/B.table.json"]
    if any(path.exists() for path in protected):
        parser.error("Refusing to overwrite an existing source definition; use a fresh output root.")
    print(json.dumps(generate(args.output_root.resolve()), sort_keys=True))


if __name__ == "__main__":
    main()
