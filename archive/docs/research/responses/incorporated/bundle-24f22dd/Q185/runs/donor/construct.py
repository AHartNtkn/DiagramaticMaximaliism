"""Construct two complete geometric candidates from the public native equations."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
READER = ["ge", ["dimension", ["common", "selected"]], 0]

def segment(a, b):
    return {"kind": "segment", "from": list(a), "to": list(b)}

def mark(identifier, owner, pieces):
    return {"id": identifier, "owner": owner, "pieces": pieces}

parity = {
    "marks": [
        mark("a_zero", "C0", [segment((0, 0), (0, 1)), segment((2, 0), (2, 1))]),
        mark("b_zero", "C1", [{"kind": "rect", "bounds": [0, 0, 1, 1]}]),
        mark("c_zero", "C2", [segment((0, 0), (1, 0)), segment((2, 0), (3, 0))]),
        mark("odd_parity", "C3", [segment((0, 1), (1, 0)), segment((2, 0), (3, 1))]),
    ],
    "reader": READER,
}
vertices = [(0, 0), (4, 0), (2, 4), (2, 1)]
facets = {
    "marks": [
        mark(f"facet_{i}", f"C{i}", [{"kind": "polygon", "vertices": [list(vertices[j]) for j in range(4) if j != i]}])
        for i in range(3)
    ] + [mark("outer_facet", "C3", [segment(vertices[i], vertices[(i + 1) % 3]) for i in range(3)])],
    "reader": READER,
}
for filename, scene in (("proposal1.json", parity), ("proposal2.json", facets)):
    (OUT / filename).write_text(json.dumps(scene, indent=2) + "\n")
print(json.dumps({"created": ["proposal1.json", "proposal2.json"], "generation": "two explicit constructions; no parameter search"}))
