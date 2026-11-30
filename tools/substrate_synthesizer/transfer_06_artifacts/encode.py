#!/usr/bin/env python3
"""Independent, prospective encoding and answer commitment for transfer 06.

This program imports only Python's standard library. No synthesizer, checker,
detector, renderer, development fixture, or other transfer result is consulted.
"""

from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations, product
import json
from math import factorial
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
FREEZE = "901958988d91dc07bc59ae76377dbb9f8aa163dfe72dceea6d72fe00769154ca"
SORT, SYMBOL = "k8", "r2"
LABELS = ("w8", "q2", "n7", "b5")


def compose(p, q):
    return tuple(p[q[i]] for i in range(4))


def inverse(p):
    return tuple(p.index(i) for i in range(4))


def even(p):
    return sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4)) % 2 == 0


def conjugate(x, y):
    return compose(inverse(y), compose(x, y))


GROUP = tuple(p for p in permutations(range(4)) if even(p))
SEED = (1, 2, 0, 3)
CLASS = tuple(sorted({conjugate(SEED, g) for g in GROUP}))
assert len(GROUP) == 12 and len(CLASS) == 4
assert all(conjugate(x, y) in CLASS for x, y in product(CLASS, repeat=2))
LABEL = dict(zip(CLASS, LABELS))
PERM = dict(zip(LABELS, CLASS))


def v(name):
    return {"var": name}


def op(x, y):
    return {"op": {"symbol": SYMBOL, "args": [x, y]}}


def eq(x, y):
    return {"eq": [x, y]}


def both(*args):
    return {"and": list(args)}


def forall(name, body):
    return {"forall": {"var": name, "sort": SORT, "body": body}}


def exists(name, body):
    return {"exists": {"var": name, "sort": SORT, "body": body}}


X, Y, Z, W, U = (v(name) for name in ("a", "b", "c", "d", "e"))
TASKS = []
ORACLES = []


def task(identifier, names, expression, meaning, oracle):
    TASKS.append({
        "id": identifier,
        "variables": [{"id": name, "sort": SORT} for name in names],
        "expression": expression,
    })
    ORACLES.append((identifier, names, meaning, oracle))


Q = conjugate
task("s0", ("a", "b"), op(X, Y), "Binary quandle operation.", lambda x, y: Q(x, y))
task("s1", ("a",), eq(op(X, X), X), "Idempotence.", lambda x: Q(x, x) == x)
task(
    "s2", ("a", "b"),
    exists("c", both(eq(op(Z, X), Y), forall("d", {"or": [
        {"not": eq(op(W, X), Y)}, eq(W, Z),
    ]}))),
    "For every right argument and target there is exactly one left preimage.",
    lambda x, y: sum(Q(z, x) == y for z in CLASS) == 1,
)
task(
    "s3", ("a", "b", "c"),
    eq(op(op(X, Y), Z), op(op(X, Z), op(Y, Z))),
    "Right self-distributivity: (x ▷ y) ▷ z = (x ▷ z) ▷ (y ▷ z).",
    lambda x, y, z: Q(Q(x, y), z) == Q(Q(x, z), Q(y, z)),
)
task(
    "s4", ("a", "b", "c"), eq(op(op(X, Y), Z), op(X, op(Y, Z))),
    "Associativity comparison.", lambda x, y, z: Q(Q(x, y), z) == Q(x, Q(y, z)),
)
task("s5", ("a", "b"), eq(op(X, Y), op(Y, X)), "Commutativity comparison.", lambda x, y: Q(x, y) == Q(y, x))
task("s6", ("a", "b"), eq(op(op(X, Y), Y), X), "Involutivity comparison: R_y squared fixes x.", lambda x, y: Q(Q(x, y), y) == x)
task("s7", ("a", "b"), eq(op(op(op(X, Y), Y), Y), X), "Every right translation has order dividing three.", lambda x, y: Q(Q(Q(x, y), y), y) == x)
task(
    "s8", (), exists("e", forall("a", both(eq(op(U, X), X), eq(op(X, U), X)))),
    "Existence of a two-sided identity.",
    lambda: any(all(Q(e, x) == x and Q(x, e) == x for x in CLASS) for e in CLASS),
)
task(
    "s9", ("a", "b", "c"), both(eq(op(X, Y), Z), eq(op(Y, Z), X), eq(op(Z, X), Y)),
    "Cyclic crossing equations x ▷ y = z, y ▷ z = x, z ▷ x = y.",
    lambda x, y, z: Q(x, y) == z and Q(y, z) == x and Q(z, x) == y,
)
task(
    "s10", ("a", "b", "c", "d"),
    eq(op(op(X, Y), op(Z, W)), op(op(X, Z), op(Y, W))),
    "Mediality: (x ▷ y) ▷ (z ▷ w) = (x ▷ z) ▷ (y ▷ w).",
    lambda x, y, z, w: Q(Q(x, y), Q(z, w)) == Q(Q(x, z), Q(y, w)),
)
task(
    "s11", ("a", "b"), eq(eq(op(X, Y), X), eq(X, Y)),
    "The right translation R_y fixes exactly y.", lambda x, y: (Q(x, y) == x) == (x == y),
)


RAW = {
    "sorts": [{"id": SORT, "elements": list(LABELS)}],
    "relations": [],
    "operations": [{
        "id": SYMBOL, "inputs": [SORT, SORT], "output": SORT,
        "table": [
            {"args": [LABEL[x], LABEL[y]], "value": LABEL[Q(x, y)]}
            for x, y in product(CLASS, repeat=2)
        ],
    }],
    "tasks": TASKS,
}


def canonical_bytes(value):
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode()


def write_once(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data, f"Refusing to overwrite a different commitment: {path}"
    else:
        path.write_bytes(data)


def main():
    expected_tasks = []
    for identifier, names, meaning, oracle in ORACLES:
        rows = []
        for assignment in product(CLASS, repeat=len(names)):
            value = oracle(*assignment)
            value = LABEL[value] if isinstance(value, tuple) else value
            rows.append({"assignment": dict(zip(names, map(LABEL.__getitem__, assignment))), "value": value})
        expected_tasks.append({"id": identifier, "meaning": meaning, "variables": list(names), "rows": rows})
    expected = {
        "format": "independent-permutation-oracle-v1",
        "freeze_sha256": FREEZE,
        "subject": "Tetrahedral quandle, with x ▷ y = y^-1 x y",
        "element_permutations": {LABEL[x]: list(x) for x in CLASS},
        "operation_table": [[LABEL[Q(x, y)] for y in CLASS] for x in CLASS],
        "label_order": list(LABELS),
        "tasks": expected_tasks,
    }
    assert set(RAW) == {"sorts", "relations", "operations", "tasks"}
    assert factorial(len(CLASS)) == 24
    write_once(ROOT / "inputs" / "transfer_06.json", canonical_bytes(RAW))
    write_once(OUT / "expected_answers.json", canonical_bytes(expected))
    summary = {
        item["id"]: {
            "assignments": len(item["rows"]),
            "true": sum(row["value"] is True for row in item["rows"]),
            "false": sum(row["value"] is False for row in item["rows"]),
            "element_results": sum(isinstance(row["value"], str) for row in item["rows"]),
        }
        for item in expected_tasks
    }
    write_once(OUT / "expected_summary.json", canonical_bytes(summary))
    paths = [ROOT / "transfer_selection_06.md", ROOT / "inputs" / "transfer_06.json", Path(__file__), OUT / "expected_answers.json", OUT / "expected_summary.json"]
    record = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "freeze_sha256": FREEZE,
        "status": "Subject, opaque input, and exact answers fixed before any engine run or source inspection.",
        "files": {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest() for path in paths},
    }
    commitment = OUT / "precommit.json"
    if commitment.exists():
        previous = json.loads(commitment.read_text())
        assert previous["files"] == record["files"]
    else:
        commitment.write_bytes(canonical_bytes(record))
    print(json.dumps({"precommit": json.loads(commitment.read_text()), "expected_summary": summary}, indent=2))


if __name__ == "__main__":
    main()
