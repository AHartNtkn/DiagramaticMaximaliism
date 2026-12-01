"""Regenerate the blind input, or independently verify the result via partitions."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERTICES = tuple(range(5))
EDGES = list(combinations(VERTICES, 2))
EDGES = [EDGES[i] for i in (4, 1, 8, 2, 0, 6, 9, 3, 7, 5)]
# Give each unordered cut its side excluding vertex 4; this side is nonempty.
CUTS = (12, 3, 9, 5, 1, 13, 8, 15, 6, 2, 11, 7, 4, 10, 14)


def same_side(cut, edge):
    u, v = edge
    return (cut >> u) % 2 == (cut >> v) % 2


def raw_document():
    relation = {
        "id": "n0800",
        "left": [f"n{810 + i:04}" for i in range(len(EDGES))],
        "right": [f"n{830 + i:04}" for i in range(len(CUTS))],
        "matrix": [[int(same_side(cut, edge)) for cut in CUTS] for edge in EDGES],
    }
    return {"version": 1, "relations": [relation], "operations": [],
            "actions": [], "algebras": [], "pairings": [], "linear_maps": [], "maps": []}


def partitions(vertices):
    """Generate each partition once by inserting the last vertex."""
    if not vertices:
        yield ()
        return
    bit = 1 << vertices[-1]
    for previous in partitions(vertices[:-1]):
        yield previous + (bit,)
        for i, block in enumerate(previous):
            yield previous[:i] + (block | bit,) + previous[i + 1:]


def masks(blocks):
    extent = sum(1 << i for i, (u, v) in enumerate(EDGES)
                 if any(b & (1 << u) and b & (1 << v) for b in blocks))
    intent = sum(1 << j for j, c in enumerate(CUTS)
                 if all((b & c) in (0, b) for b in blocks))
    return extent, intent


def check():
    raw = json.loads((ROOT / "fixtures/blind.json").read_text())
    cert = json.loads((ROOT / "blind.cert.json").read_text())["results"]
    assert raw == raw_document()
    [relation] = cert["relations"]
    by_partition = {p: masks(p) for p in partitions(VERTICES)}
    expected = sorted(by_partition.values())
    assert len(expected) == len(set(expected)) == 52
    assert relation["concepts"] == [list(c) for c in expected]
    index = {c: i for i, c in enumerate(expected)}
    covers = set()
    for p, pair in by_partition.items():
        k = len(p)
        assert pair[1].bit_count() == (1 << (k - 1)) - 1
        for a, b in combinations(p, 2):
            merged = tuple(block for block in p if block not in (a, b)) + (a | b,)
            covers.add((index[pair], index[masks(merged)]))
    assert len(covers) == 160
    assert sorted(covers) == sorted(tuple(c) for c in relation["covers"])
    assert cert["topologies"] == [{"id": "n0800", "valid": False}]
    assert not cert["tasks"] and not cert["spatial"]
    rank = dict(sorted(Counter(len(p) for p in by_partition).items()))
    print(json.dumps({"concepts_exact": len(expected), "covers_exact": len(covers),
                      "by_block_count": rank, "spatial_tasks": 0, "topology": False}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["generate", "check"])
    if parser.parse_args().command == "generate":
        (ROOT / "fixtures/blind.json").write_text(json.dumps(raw_document(), indent=2) + "\n")
    else:
        check()
