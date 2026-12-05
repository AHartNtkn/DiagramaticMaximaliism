#!/usr/bin/env python3
"""Check the complete encounter using acquired records and derived models only.

This script performs no network access and never calls the native query CLI.
"""

from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path

from classify_initial import (
    ELEMENTS, ROOT, ZERO, agrees, candidates, check_laws,
    initial_analysis, read_records, table_rows, write_derived,
)


def partial_bijections(size):
    states = tuple(range(size))
    maps = set()
    for rank in range(size + 1):
        for domain in combinations(states, rank):
            for values in permutations(states, rank):
                maps.add(tuple(zip(domain, values)))
    return maps


def compose_partial(first, second):
    f = dict(first)
    return tuple(sorted((domain, f[value])
                        for domain, value in second if value in f))


def write_text_derived(path, text):
    if path.exists():
        assert path.read_text() == text, f"Refusing to replace {path.name}"
    else:
        with path.open("x") as stream:
            stream.write(text)


def main():
    initial_report = initial_analysis()
    initial = read_records(ROOT / "initial-records.jsonl")
    followup_path = ROOT / "followup-records.jsonl"
    request_path = ROOT / "followup-requests.json"
    followup = read_records(followup_path)
    requests = json.loads(request_path.read_text())
    metadata = json.loads((ROOT / "followup-acquisition-metadata.json").read_text())
    initial_metadata = json.loads((ROOT / "initial-acquisition-metadata.json").read_text())
    assert len(followup) == len(requests) == 4
    for request, record in zip(requests, followup):
        assert request == {"operation": record["operation"], "args": record["args"]}
    assert metadata["requests_sha256"] == sha256(request_path.read_bytes()).hexdigest()
    assert metadata["records_sha256"] == sha256(followup_path.read_bytes()).hexdigest()
    assert metadata["native_table_sha256"] == initial_metadata["native_table_sha256"]
    assert metadata["role"] == "comparison_b"
    assert metadata["source"] == "B"
    assert metadata["charged_this_call"] == metadata["attempts_this_call"] == 4
    assert metadata["budget_used"] == metadata["total_attempts"] == 40
    assert metadata["budget_remaining"] == 216
    assert metadata["status_counts"] == {"ok": 4}

    records = initial + followup
    acquired = {tuple(record["args"]): record["value"] for record in records}
    assert len(records) == len(acquired) == 40
    assert acquired["b2", "b4"] in {"b0", "b1"}
    new_labels = [acquired[x, y] for x, y in
                  (("b4", "b2"), ("b4", "b3"), ("b7", "b2"))]
    assert len(set(new_labels)) == 3
    assert set(new_labels) <= {"b5", "b6", "b8", "b9"}

    remaining_counts = []
    for count in range(5):
        observed = initial + followup[:count]
        remaining_counts.append(sum(agrees(table, observed)
                                    for _, table in candidates()))
    assert remaining_counts == [48, 24, 6, 2, 1]
    remaining = [(coordinates, table) for coordinates, table in candidates()
                 if agrees(table, records)]
    assert len(remaining) == 1
    coordinates, table = remaining[0]
    inverses = check_laws(table)

    maps = {ZERO: ()}
    for name, (i, j) in coordinates.items():
        maps[name] = ((j, i),)
    assert len(set(maps.values())) == len(ELEMENTS) == 10
    for x, y in product(ELEMENTS, repeat=2):
        assert compose_partial(maps[x], maps[y]) == maps[table[x, y]]
    assert [len(partial_bijections(n)) for n in range(3)] == [1, 2, 7]

    idempotents = [x for x in ELEMENTS if table[x, x] == x]
    square_zero_nonzero = [x for x in ELEMENTS
                          if x != ZERO and table[x, x] == ZERO]
    identities = [x for x in ELEMENTS if all(
        table[x, y] == y == table[y, x] for y in ELEMENTS)]
    assert idempotents == ["b0", "b1", "b5", "b9"]
    assert square_zero_nonzero == ["b2", "b3", "b4", "b6", "b7", "b8"]
    assert identities == []
    assert table["b2", "b4"] == "b1"
    assert table["b4", "b2"] == "b5"
    assert table["b7", "b3"] == "b9"
    assert sum(value != ZERO for value in table.values()) == 27

    full_records = [
        {"source": "B", "operation": "compose", "args": [x, y],
         "value": table[x, y],
         "evidence": "acquired" if (x, y) in acquired else "deduced"}
        for x, y in product(ELEMENTS, repeat=2)
    ]
    write_derived(ROOT / "derived-complete-table.json", {
        "description": "Formula-derived completion, not a downloaded native table",
        "native_element_order": ELEMENTS,
        "coordinates_for_nonzero_elements": coordinates,
        "rows_in_native_order": table_rows(table),
        "cell_evidence": full_records,
        "acquired_cells": 40,
        "deduced_unacquired_cells": 60,
    })
    lines = [
        "# Derived complete operation table", "",
        "This table follows from the proof and 40 acquired records. Bold entries were acquired; unbolded entries are deductions. The initial partial table is preserved separately.",
        "", "| compose | " + " | ".join(ELEMENTS) + " |",
        "|---|" + "---|" * 10,
    ]
    for x in ELEMENTS:
        row = [f"**{table[x, y]}**" if (x, y) in acquired else table[x, y]
               for y in ELEMENTS]
        lines.append("| " + x + " | " + " | ".join(row) + " |")
    lines.extend(["", "## Constructed coordinate arrangement", "",
                  "Native b0 denotes the empty partial map. A name at row i, column j denotes the singleton partial map j→i. Multiplication is function composition with the right factor applied first.",
                  "", "| i \\ j | 0 | 1 | 2 |", "|---|---|---|---|"])
    names = {pair: name for name, pair in coordinates.items()}
    for i in range(3):
        lines.append("| " + str(i) + " | " +
                     " | ".join(names[i, j] for j in range(3)) + " |")
    write_text_derived(ROOT / "derived-complete-table.md", "\n".join(lines) + "\n")

    accounting = {
        "role": "comparison_b", "source": "B",
        "initial_submitted": 36, "followup_submitted": 4,
        "total_attempted": 40, "total_charged": 40,
        "successful_records": 40, "distinct_acquired_cells": 40,
        "repeat_requests": 0, "invalid_requests": 0,
        "budget_limit": 256, "budget_remaining": 216,
        "source_A_requests": 0,
        "unacquired_cells_in_derived_table": 60,
        "metadata_files": ["initial-acquisition-metadata.json",
                           "followup-acquisition-metadata.json"],
        "request_files": ["initial-requests.json", "followup-requests.json"],
        "record_files": ["initial-records.jsonl", "followup-records.jsonl"],
    }
    write_derived(ROOT / "query-accounting.json", accounting)
    results = {
        "all_checks_passed": True,
        "initial_completion_count": initial_report["distinct_law_satisfying_completions"],
        "completion_counts_after_each_followup": remaining_counts,
        "exact_completion_count_after_40_records": 1,
        "all_40_acquired_records_match": True,
        "derived_completion_associativity_triples_checked": 1000,
        "partial_map_composition_pairs_checked": 100,
        "partial_bijection_counts_on_0_1_2_states": [1, 2, 7],
        "faithful_realization_minimum_states": 3,
        "idempotents": idempotents,
        "square_zero_nonzero_elements": square_zero_nonzero,
        "two_sided_identities": identities,
        "inverse_map": inverses,
        "nonzero_product_cells": 27,
        "unqueried_b7_times_b3_deduced": table["b7", "b3"],
        "native_requests_made_by_this_program": 0,
        "scope": "Acquired records plus public laws and proved completion classification; no private native table verification.",
    }
    write_derived(ROOT / "verification-results.json", results)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
