"""Find minimum common-mark families fixed by every automorphism of a graph."""
import argparse
from itertools import combinations
import json
from pathlib import Path

from check import automorphisms, verify
from synthesize import minimum_covers, synthesize


def invariant_marks(spec):
    if spec.get("signature") != "symmetric_irreflexive_relation":
        raise ValueError("This comparison accepts a symmetric irreflexive relation.")
    result = synthesize(spec)
    verify(spec, result)
    records = result["candidates"]
    supports = [tuple(record["support"]) for record in records]
    index = {support: i for i, support in enumerate(supports)}
    edges = {tuple(edge): i for i, edge in enumerate(result["obligations"])}
    automs = automorphisms(spec["matrix"])
    exact = spec.get("unique_evidence", False)
    seen = set()
    orbits, masks = [], []
    for i, support in enumerate(supports):
        if i in seen:
            continue
        orbit = sorted({index[tuple(sorted(p[v] for v in support))] for p in automs})
        seen.update(orbit)
        hits = [edges[edge] for member in orbit for edge in combinations(supports[member], 2)]
        if exact and len(set(hits)) != len(hits):
            continue
        orbits.append(orbit)
        masks.append(sum(1 << hit for hit in set(hits)))

    def labelled(ids):
        return [[spec["states"][v] for v in supports[i]] for i in sorted(ids)]

    report = {"automorphisms": len(automs), "unique_evidence": exact}
    for key in ("minimum_records", "minimum_data_cells"):
        prices = [len(orbit) if key == "minimum_records" else
                  sum(records[i]["data_cells"] for i in orbit) for orbit in orbits]
        optimum = minimum_covers(masks, prices, len(edges), exact)
        fixed = [labelled(i for orbit in family for i in orbits[orbit])
                 for family in optimum["families"]]
        ordinary = result[key]
        report[key] = {"unrestricted": ordinary["value"], "invariant": optimum["value"],
                       "unrestricted_families": [labelled(f) for f in ordinary["families"]],
                       "invariant_families": fixed}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        from display_json import read
        result = invariant_marks(read(args.source))
    except (ValueError, TypeError, KeyError, OSError) as exc:
        parser.exit(2, f"invariant marks: {exc}\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
