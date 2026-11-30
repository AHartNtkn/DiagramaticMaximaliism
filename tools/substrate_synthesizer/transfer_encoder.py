#!/usr/bin/env python3
"""Encode the independently selected post-freeze S3 transfer input.

This program does not import or execute any synthesizer, checker, detector,
renderer, fixture, or existing observation. Frozen files are read solely for
SHA-256 verification. The mathematical definition and the independent oracle
are finite permutations, with composition (g h)(i) = g(h(i)).
"""

from __future__ import annotations

import hashlib
import itertools
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from random import Random


BASE = Path(__file__).resolve().parent
FREEZE_SHA256 = "1fa6fec8821ed908dff2df6d862a6793394dc1eb201f2008c72c18650104c7ba"
SELECTED_UTC = "2026-11-30T19:04:28.474281+00:00"
SORT = "p5"
MULTIPLICATION = "w3"
INVERSION = "f8"
IDENTITY = "u5"
PERMUTATIONS = tuple(itertools.permutations(range(3)))
UNIT = (0, 1, 2)
ELEMENT_IDS = {
    (0, 1, 2): "k7",
    (1, 0, 2): "v2",
    (2, 1, 0): "c9",
    (0, 2, 1): "h4",
    (1, 2, 0): "r6",
    (2, 0, 1): "b8",
}
ELEMENT_NAMES = {
    (0, 1, 2): "e",
    (1, 0, 2): "(12)",
    (2, 1, 0): "(13)",
    (0, 2, 1): "(23)",
    (1, 2, 0): "(123)",
    (2, 0, 1): "(132)",
}


def compose(g: tuple[int, ...], h: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(g[h[i]] for i in range(3))


def inverse(g: tuple[int, ...]) -> tuple[int, ...]:
    return tuple(g.index(i) for i in range(3))


def conjugate(g: tuple[int, ...], x: tuple[int, ...]) -> tuple[int, ...]:
    return compose(compose(g, x), inverse(g))


def commutator(x: tuple[int, ...], y: tuple[int, ...]) -> tuple[int, ...]:
    return compose(compose(compose(x, y), inverse(x)), inverse(y))


def var(name: str) -> dict:
    return {"var": name}


def operation(symbol: str, *arguments: dict) -> dict:
    return {"op": {"symbol": symbol, "args": list(arguments)}}


def product(left: dict, right: dict) -> dict:
    return operation(MULTIPLICATION, left, right)


def inv(argument: dict) -> dict:
    return operation(INVERSION, argument)


def unit() -> dict:
    return operation(IDENTITY)


def equality(left: dict, right: dict) -> dict:
    return {"eq": [left, right]}


def quantify(kind: str, name: str, body: dict) -> dict:
    return {kind: {"var": name, "sort": SORT, "body": body}}


def task(identifier: str, variables: list[str], expression: dict) -> dict:
    return {
        "id": identifier,
        "variables": [{"id": name, "sort": SORT} for name in variables],
        "expression": expression,
    }


def build_tasks() -> list[dict]:
    x, y, z, g = (var(name) for name in ("a6", "j2", "d0", "n4"))
    commute = equality(product(x, y), product(y, x))
    conjugacy = quantify(
        "exists", "n4", equality(product(product(g, x), inv(g)), y)
    )
    central = quantify("forall", "j2", commute)
    order_two = {
        "and": [
            {"not": equality(x, unit())},
            equality(product(x, x), unit()),
        ]
    }
    order_three = {
        "and": [
            {"not": equality(x, unit())},
            equality(product(product(x, x), x), unit()),
        ]
    }
    commutator_value = product(product(product(x, y), inv(x)), inv(y))
    is_commutator = quantify(
        "exists", "a6", quantify("exists", "j2", equality(commutator_value, z))
    )
    is_square = quantify("exists", "a6", equality(product(x, x), z))
    associative = quantify(
        "forall", "a6", quantify(
            "forall", "j2", quantify(
                "forall", "d0",
                equality(product(product(x, y), z), product(x, product(y, z))),
            )
        )
    )
    identities_and_inverses = quantify(
        "forall", "a6", {
            "and": [
                equality(product(unit(), x), x),
                equality(product(x, unit()), x),
                equality(product(inv(x), x), unit()),
                equality(product(x, inv(x)), unit()),
            ]
        }
    )
    return [
        task("q61", ["a6", "j2"], commute),
        task("q23", ["a6", "j2"], conjugacy),
        task("q87", ["a6"], central),
        task("q42", ["a6"], order_two),
        task("q15", ["a6"], order_three),
        task("q96", ["d0"], is_commutator),
        task("q34", ["d0"], is_square),
        task("q70", [], {"and": [associative, identities_and_inverses]}),
    ]


def build_input() -> dict:
    rng = Random(704903)
    elements = list(ELEMENT_IDS.values())
    rng.shuffle(elements)
    multiplication_rows = [
        {"args": [ELEMENT_IDS[x], ELEMENT_IDS[y]],
         "value": ELEMENT_IDS[compose(x, y)]}
        for x in PERMUTATIONS for y in PERMUTATIONS
    ]
    inversion_rows = [
        {"args": [ELEMENT_IDS[x]], "value": ELEMENT_IDS[inverse(x)]}
        for x in PERMUTATIONS
    ]
    rng.shuffle(multiplication_rows)
    rng.shuffle(inversion_rows)
    operations = [
        {"id": MULTIPLICATION, "inputs": [SORT, SORT], "output": SORT,
         "table": multiplication_rows},
        {"id": INVERSION, "inputs": [SORT], "output": SORT,
         "table": inversion_rows},
        {"id": IDENTITY, "inputs": [], "output": SORT,
         "table": [{"args": [], "value": ELEMENT_IDS[UNIT]}]},
    ]
    rng.shuffle(operations)
    tasks = build_tasks()
    rng.shuffle(tasks)
    result = {
        "sorts": [{"id": SORT, "elements": elements}],
        "relations": [],
        "operations": operations,
        "tasks": tasks,
    }
    assert set(result) == {"sorts", "relations", "operations", "tasks"}
    assert len(elements) == len(set(elements)) == 6
    assert math.factorial(len(elements)) == 720 <= 250_000
    for symbol in operations:
        arity = len(symbol["inputs"])
        arguments = [tuple(row["args"]) for row in symbol["table"]]
        assert len(arguments) == len(set(arguments)) == 6 ** arity
        assert all(len(args) == arity for args in arguments)
        assert all(arg in elements for args in arguments for arg in args)
        assert all(row["value"] in elements for row in symbol["table"])
    return result


def build_expected_answers() -> dict:
    """Direct permutation enumeration; deliberately no task-AST evaluator."""
    central = [x for x in PERMUTATIONS
               if all(compose(x, y) == compose(y, x) for y in PERMUTATIONS)]
    involutions = [x for x in PERMUTATIONS
                   if x != UNIT and compose(x, x) == UNIT]
    order_three = [x for x in PERMUTATIONS
                   if x != UNIT and compose(compose(x, x), x) == UNIT]
    commuting_pairs = [
        (x, y) for x in PERMUTATIONS for y in PERMUTATIONS
        if compose(x, y) == compose(y, x)
    ]
    conjugate_pairs = [
        (x, y) for x in PERMUTATIONS for y in PERMUTATIONS
        if any(conjugate(g, x) == y for g in PERMUTATIONS)
    ]
    commutators = {commutator(x, y) for x in PERMUTATIONS for y in PERMUTATIONS}
    squares = {compose(x, x) for x in PERMUTATIONS}
    alternating = {UNIT, (1, 2, 0), (2, 0, 1)}
    assert central == [UNIT]
    assert set(involutions) == {(1, 0, 2), (2, 1, 0), (0, 2, 1)}
    assert set(order_three) == {(1, 2, 0), (2, 0, 1)}
    assert len(commuting_pairs) == 18
    assert len(conjugate_pairs) == 14
    assert commutators == squares == alternating
    assert compose((1, 0, 2), (0, 2, 1)) == (1, 2, 0)
    assert compose((0, 2, 1), (1, 0, 2)) == (2, 0, 1)
    associative = all(
        compose(compose(x, y), z) == compose(x, compose(y, z))
        for x in PERMUTATIONS for y in PERMUTATIONS for z in PERMUTATIONS
    )
    identities_and_inverses = all(
        compose(UNIT, x) == x and compose(x, UNIT) == x
        and compose(x, inverse(x)) == UNIT and compose(inverse(x), x) == UNIT
        for x in PERMUTATIONS
    )
    assert associative and identities_and_inverses

    def encode_assignments(names: list[str], values: list[tuple]) -> dict:
        assignments = [
            {name: ELEMENT_IDS[value] for name, value in zip(names, row)}
            for row in values
        ]
        assignments.sort(key=lambda row: tuple(row[name] for name in names))
        total = 6 ** len(names)
        return {
            "free_variables": names,
            "total_assignments": total,
            "true_count": len(assignments),
            "false_count": total - len(assignments),
            "true_assignments": assignments,
        }

    return {
        "q61": encode_assignments(["a6", "j2"], commuting_pairs),
        "q23": encode_assignments(["a6", "j2"], conjugate_pairs),
        "q87": encode_assignments(["a6"], [(x,) for x in central]),
        "q42": encode_assignments(["a6"], [(x,) for x in involutions]),
        "q15": encode_assignments(["a6"], [(x,) for x in order_three]),
        "q96": encode_assignments(["d0"], [(x,) for x in commutators]),
        "q34": encode_assignments(["d0"], [(x,) for x in squares]),
        "q70": encode_assignments([], [()]),
    }


def verify_freeze() -> dict:
    raw = (BASE / "freeze.json").read_bytes()
    actual_manifest_hash = hashlib.sha256(raw).hexdigest()
    assert actual_manifest_hash == FREEZE_SHA256, actual_manifest_hash
    manifest = json.loads(raw)
    failures = []
    for relative_path, expected_hash in manifest["files"].items():
        actual_hash = hashlib.sha256((BASE / relative_path).read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            failures.append((relative_path, expected_hash, actual_hash))
    assert not failures, failures
    return {
        "verified_utc": datetime.now(timezone.utc).isoformat(),
        "manifest_sha256": actual_manifest_hash,
        "frozen_files_verified": len(manifest["files"]),
        "all_match": True,
    }


def selection_document(expected: dict, before: dict, after: dict,
                       input_sha256: str) -> str:
    mapping = "\n".join(
        f"| `{ELEMENT_IDS[p]}` | `{ELEMENT_NAMES[p]}` | "
        f"`{tuple(i + 1 for i in p)}` |"
        for p in ELEMENT_IDS
    )
    return f"""# Independent post-freeze transfer selection

## Selection and information boundary

Selected theory: **the symmetric group S3**, acting on {{1, 2, 3}}.
Selection UTC: `{SELECTED_UTC}`.
Implementation freeze UTC: `2026-11-30T19:03:17.527272+00:00`.
Freeze manifest SHA-256: `{FREEZE_SHA256}`.

One candidate was selected. The choice was fixed before the transfer input was
written and before any implementation, detector, view, or pipeline result was
inspected. No candidate search or tuning based on detector behavior occurred.

The only external file contents read for selection and encoding were
`SCHEMA.md` and `freeze.json`. The frozen files named by the manifest were read
as byte streams solely to calculate SHA-256 hashes; their contents were not
printed, interpreted, or used in selection or encoding. No implementation,
test, vocabulary, development input, generated pipeline output, or other
agent's discussion was inspected. This report and the encoder are independent
of the synthesizer and checker. Neither program has been run by the selector.

## Exact finite structure

The domain is the set of all six bijections from {{1,2,3}} to itself. A triple
`(a,b,c)` denotes the permutation taking `1` to `a`, `2` to `b`, and `3` to `c`.
The binary operation is composition: `(g h)(i) = g(h(i))`, so the right argument
acts first. The unary operation sends each permutation to its inverse. The
nullary operation returns the identity permutation. There are no supplied
relations. All operation tables are total.

The JSON sort ID is `{SORT}`. Its element identities are:

| Opaque element ID | Permutation | Image triple |
|---|---|---|
{mapping}

| Opaque operation ID | Exact interpretation | Table rows |
|---|---|---:|
| `{MULTIPLICATION}` | `(g,h)` maps to `g` composed with `h` | 36 |
| `{INVERSION}` | `g` maps to its inverse | 6 |
| `{IDENTITY}` | the unique empty argument tuple maps to `e` | 1 |

The input has exactly the four schema keys `sorts`, `relations`, `operations`,
and `tasks`. It supplies opaque IDs, finite raw tables, and formal task
expressions. It has no theory tag, decomposition, construction recipe, drawing
instruction, coordinate, detector selector, or answer annotation. Mathematical
names and the identity mapping appear only in this separate report and encoder.
Element, operation, table-row, and task order are shuffled by a fixed seed.
One sort of size six requires `6! = 720` candidate renumberings, below the
schema limit of 250,000; its size is below the limit of eight.

## Why this is a new subject

The supplied structure and questions are about noncommutative finite groups.
They use permutation composition, inversion, conjugacy, centralizers, element
orders, and commutators. The signature supplies no ring addition, topology
incidence, or edit adjacency. In particular, `(12)(23) = (123)` whereas
`(23)(12) = (132)`, so multiplication is noncommutative. This subject is distinct
from the three development subjects: commutative rings, finite topological
spaces, and reversible/undirected edit graphs. This statement does not predict
which frozen detectors or views will succeed.

## Formal tasks and independent expected answers

For interpretation below, free variable `a6` is x, `j2` is y, and `d0` is z;
the quantified variable `n4` is g. All these variables range over the six
permutations. `e` is the nullary operation value. Juxtaposition is the supplied
composition, with parentheses explicitly present in the JSON AST.

| Task ID | Predicate | Expected true assignments |
|---|---|---|
| `q61` | x y = y x | 18 of 36 ordered pairs |
| `q23` | there exists g such that g x g^(-1) = y | 14 of 36 ordered pairs |
| `q87` | for every y, x y = y x | x = e; 1 of 6 |
| `q42` | x differs from e and x x = e | the three transpositions; 3 of 6 |
| `q15` | x differs from e and (x x) x = e | the two 3-cycles; 2 of 6 |
| `q96` | there exist x,y such that ((x y) x^(-1)) y^(-1) = z | z in {{e,(123),(132)}}; 3 of 6 |
| `q34` | there exists x such that x x = z | z in {{e,(123),(132)}}; 3 of 6 |
| `q70` | associativity, two-sided identity, and two-sided inverse laws | true, with the one empty free-variable assignment |

Task `q70` is the conjunction of: for all x,y,z, `(x y) z = x (y z)`;
and for all x, `e x = x`, `x e = x`, `x^(-1) x = e`, and `x x^(-1) = e`.

These answers follow directly from the specified permutation action and are
exhaustively recomputed by `build_expected_answers()` in `transfer_encoder.py`.
That function does not interpret the task AST or import pipeline code.

For `q61`, the centralizer of e has six elements, each transposition has a
centralizer of size two, and each 3-cycle has a centralizer of size three.
Thus the number of commuting ordered pairs is `6 + 3*2 + 2*3 = 18`.
For `q23`, the conjugacy classes are `{{e}}`, `{{(12),(13),(23)}}`, and
`{{(123),(132)}}`, giving `1^2 + 3^2 + 2^2 = 14` ordered pairs. These same
centralizers give center `{{e}}`. The identity has order one, transpositions
have order two, and 3-cycles have order three. Every commutator is even; the
identity and both 3-cycles are attained. The transpositions and identity square
to e; each 3-cycle squares to the other 3-cycle. Associativity follows from
function composition, and the supplied identity and inverses satisfy both
sides of their respective laws.

Complete expected true assignments are recorded below. Every other assignment
of the listed free variables is false. The input supplies total operations, so
none of these tasks has an undefined intermediate result.

```json
{json.dumps(expected, indent=2, sort_keys=True)}
```

## Reproduction and freeze verification

Run this standalone encoder with:

```sh
python /workspace/scratch/b108cef64e7b/q55/transfer_encoder.py
```

It writes only `inputs/transfer_04.json` and `transfer_selection.md`, neither of
which is listed in the freeze manifest. The existing source file
`transfer_encoder.py` is also outside that manifest. It checks the exact
manifest digest and every listed frozen-file digest before and after writing.

Input SHA-256: `{input_sha256}`.

Before-write verification:

```json
{json.dumps(before, indent=2, sort_keys=True)}
```

After-input-write verification:

```json
{json.dumps(after, indent=2, sort_keys=True)}
```

The encoder performs one further hash verification after saving this report and
prints its result. No synthesizer/checker outcomes are claimed here. The parent
agent will run the frozen pipeline and report its actual successes, failures,
and missed structure.
"""


def main() -> None:
    before = verify_freeze()
    data = build_input()
    expected = build_expected_answers()
    input_path = BASE / "inputs" / "transfer_04.json"
    report_path = BASE / "transfer_selection.md"
    frozen_paths = set(json.loads((BASE / "freeze.json").read_text())["files"])
    for output in (input_path, report_path, Path(__file__).resolve()):
        assert str(output.relative_to(BASE)) not in frozen_paths
    input_path.parent.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(data, indent=2) + "\n"
    input_path.write_text(serialized)
    input_sha256 = hashlib.sha256(serialized.encode()).hexdigest()
    after_input = verify_freeze()
    report_path.write_text(selection_document(expected, before, after_input, input_sha256))
    after_all = verify_freeze()
    print(json.dumps({
        "selected_theory": "symmetric group S3",
        "selection_utc": SELECTED_UTC,
        "input": str(input_path),
        "selection_report": str(report_path),
        "encoder": str(Path(__file__).resolve()),
        "input_sha256": input_sha256,
        "operation_rows": [len(op["table"]) for op in data["operations"]],
        "task_true_counts": {key: value["true_count"] for key, value in expected.items()},
        "before_write_freeze_verification": before,
        "after_all_writes_freeze_verification": after_all,
    }, indent=2))


if __name__ == "__main__":
    main()
