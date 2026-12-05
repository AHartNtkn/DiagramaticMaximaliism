#!/usr/bin/env python3
"""Complete finite search for inclusion-minimal lossless projection covers.

This companion checks arbitrary finite relations. It introduces no hidden
helper coordinates. Search and explicit tuple storage can be exponential.

    python3 projection_search.py selftest
    python3 projection_search.py native.json

Input JSON: {"p": 2, "variables": ["x","y"], "rows": [[0,0],[1,1]]}.
The integer p here is an alphabet size, not necessarily a prime field order.
"""

from __future__ import annotations

import argparse
from itertools import combinations, product
import json
from pathlib import Path


def find_projection_covers(alphabet_size, variables, rows, proper_only=True):
    if not isinstance(alphabet_size, int) or alphabet_size < 1:
        raise ValueError("The alphabet size must be a positive integer")
    variables = tuple(variables)
    if len(set(variables)) != len(variables):
        raise ValueError("Native coordinate names must be distinct")
    relation = frozenset(tuple(row) for row in rows)
    width = len(variables)
    if any(len(row) != width or any(not isinstance(x, int) or not 0 <= x < alphabet_size
                                   for x in row) for row in relation):
        raise ValueError("The source has an invalid native tuple")
    universe = tuple(product(range(alphabet_size), repeat=width))
    forbidden = tuple(row for row in universe if row not in relation)
    target = (1 << len(forbidden)) - 1
    candidates = []
    maximum = width - 1 if proper_only else width
    for size in range(maximum + 1):
        for scope in combinations(range(width), size):
            projected = frozenset(tuple(row[i] for i in scope) for row in relation)
            if len(projected) == alphabet_size ** size:
                continue
            excluded = 0
            for index, row in enumerate(forbidden):
                if tuple(row[i] for i in scope) not in projected:
                    excluded |= 1 << index
            candidates.append({"scope": scope, "rows": projected, "excluded": excluded})

    by_tuple = [tuple(i for i, candidate in enumerate(candidates)
                      if candidate["excluded"] >> index & 1)
                for index in range(len(forbidden))]
    minimal = set()
    visited = set()

    def search(selected, covered):
        if selected in visited:
            return
        visited.add(selected)
        if any(solution <= selected for solution in minimal):
            return
        if covered == target:
            # A cover is inclusion-minimal iff removing any one selected factor
            # destroys coverage; there is no need to search its supersets.
            for removed in selected:
                reduced = 0
                for index in selected - {removed}:
                    reduced |= candidates[index]["excluded"]
                if reduced == target:
                    return
            minimal.add(selected)
            return
        missing = [index for index in range(len(forbidden)) if not covered >> index & 1]
        witness = min(missing, key=lambda index: len(by_tuple[index]))
        for index in by_tuple[witness]:
            search(selected | {index}, covered | candidates[index]["excluded"])

    search(frozenset(), 0)
    covers = []
    for selected in sorted(minimal, key=lambda s: (len(s), tuple(sorted(s)))):
        factors = []
        for index in sorted(selected):
            candidate = candidates[index]
            factors.append({"coordinates": [variables[i] for i in candidate["scope"]],
                            "rows": [list(row) for row in sorted(candidate["rows"])]})
        # Check with a separate direct join, not with the exclusion-bit masks.
        joined = {row for row in universe
                  if all(tuple(row[i] for i in candidates[index]["scope"])
                         in candidates[index]["rows"] for index in selected)}
        assert joined == set(relation)
        covers.append({"factors": factors,
                       "incidences": sum(len(candidates[i]["scope"]) for i in selected)})
    return {"variables": list(variables), "alphabet_size": alphabet_size,
            "source_rows": len(relation), "proper_only": proper_only,
            "nontrivial_candidate_count": len(candidates),
            "candidate_families_visited": len(visited),
            "minimal_lossless_covers": covers,
            "scope": "Projection factors on existing coordinates; no hidden helper search"}


def selftest():
    at_most_one = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)]
    multiway = find_projection_covers(2, ["x", "y", "z"], at_most_one)
    assert len(multiway["minimal_lossless_covers"]) == 1
    assert len(multiway["minimal_lossless_covers"][0]["factors"]) == 3
    parity = [row for row in product(range(2), repeat=3) if sum(row) % 2 == 0]
    irreducible = find_projection_covers(2, ["x", "y", "z"], parity)
    assert irreducible["minimal_lossless_covers"] == []
    whole = find_projection_covers(2, ["x", "y", "z"], parity, False)
    assert len(whole["minimal_lossless_covers"]) == 1
    assert len(whole["minimal_lossless_covers"][0]["factors"]) == 1
    full = find_projection_covers(2, ["x", "y"], product(range(2), repeat=2))
    assert full["minimal_lossless_covers"] == [{"factors": [], "incidences": 0}]
    empty = find_projection_covers(2, ["x"], [])
    assert empty["minimal_lossless_covers"][0]["factors"] == [{"coordinates": [], "rows": []}]
    return {"status": "passed", "multiway_control": multiway,
            "parity_proper_projection_control": irreducible,
            "parity_whole_factor_control": whole,
            "full_and_empty_controls": "passed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Native JSON path, or selftest")
    parser.add_argument("--allow-whole", action="store_true")
    arguments = parser.parse_args()
    if arguments.source == "selftest":
        result = selftest()
    else:
        data = json.loads(Path(arguments.source).read_text(encoding="utf-8"))
        result = find_projection_covers(data["p"], data["variables"], data["rows"],
                                        not arguments.allow_whole)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
