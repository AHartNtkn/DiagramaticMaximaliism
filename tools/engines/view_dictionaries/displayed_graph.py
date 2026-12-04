"""Resolve complete native dictionaries using a physical reading of the selected graph."""

import argparse
import json
from pathlib import Path
import sys

from graphs import solve

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "redraw_inspections"))
from wire_census import read as read_display


def native_dimension(translation):
    """GF(2) incidence nullity of exactly the native edges in this dictionary."""
    edges = list(translation.values())
    vertices = sorted({v for e in edges for v in e})
    index = {v: i for i, v in enumerate(vertices)}
    basis = {}
    for a, b in edges:
        column = (1 << index[a]) ^ (1 << index[b])
        while column:
            i = column.bit_length() - 1
            if i not in basis:
                basis[i] = column
                break
            column ^= basis[i]
    return len(edges) - len(basis)


def apply_reading(source, display):
    # A connected pair-meeting graph guarantees each candidate's image is connected.
    points = source["source"]["points"]
    reached = {points[0]} if points else set()
    for _ in points:
        for a, b in source["source"]["pair_meets"]:
            if a in reached or b in reached:
                reached.update((a, b))
    if not points or reached != set(points):
        raise ValueError("This workflow requires a nonempty connected edge selection")
    result = solve(source)
    reading = read_display(display, connected=True)
    survivors = [c for c in result["candidates"] if native_dimension(c["translation"]) == reading["cycle_rank"]]
    return {"display_reading": reading, "before": result["candidate_count"], "after": len(survivors),
            "survivors": survivors}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("display", type=Path, help="depiction of the same entire connected edge selection")
    args = p.parse_args()
    try:
        result = apply_reading(json.loads(args.source.read_text()), args.display)
    except (ValueError, KeyError, TypeError, OSError) as err:
        p.exit(2, f"{err}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
