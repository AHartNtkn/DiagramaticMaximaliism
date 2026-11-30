#!/usr/bin/env python3
"""Encode one fixed finite category as raw tables, without importing synthesis code.

This is an input encoder and an independent expected-answer generator.  It
imports only Python's standard library and reads no detector, carrier, policy,
previous input, or synthesis output.  The finite-function realization stays in
this provenance file; input JSON has only the four schema keys.
"""
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import factorial
from pathlib import Path
import json
import random


ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "transfer_artifacts"
OBJECTS = ("A", "B")
SETS = {"A": (0, 1), "B": (0,)}


@dataclass(frozen=True)
class Arrow:
    name: str
    source: str
    target: str
    values: tuple


ARROWS = (
    Arrow("1_A", "A", "A", (0, 1)),
    Arrow("1_B", "B", "B", (0,)),
    Arrow("i", "B", "A", (0,)),
    Arrow("r", "A", "B", (0, 0)),
    Arrow("e", "A", "A", (0, 0)),
)
BY_NAME = {f.name: f for f in ARROWS}
BY_FUNCTION = {(f.source, f.target, f.values): f for f in ARROWS}
IDENTITY = {a: BY_NAME["1_" + a] for a in OBJECTS}


def compose(f, g):
    """f after g, as actual function composition; None means undefined."""
    if f is None or g is None or g.target != f.source:
        return None
    values = tuple(f.values[y] for y in g.values)
    return BY_FUNCTION[(g.source, f.target, values)]


def idempotent(f):
    return compose(f, f) == f


def isomorphism(f):
    return any(
        compose(f, g) == IDENTITY[f.target]
        and compose(g, f) == IDENTITY[f.source]
        for g in ARROWS
    )


def strict_retraction_pair(f, g):
    return (
        compose(f, g) == IDENTITY[f.target]
        and compose(g, f) != IDENTITY[g.target]
    )


def splits(f):
    return any(
        a.source == x and a.target == f.source
        and b.source == f.source and b.target == x
        and compose(a, b) == f and compose(b, a) == IDENTITY[x]
        for x, a, b in product(OBJECTS, ARROWS, ARROWS)
    )


# Independent semantic checks before constructing any JSON syntax.
assert len(BY_FUNCTION) == len(ARROWS) == 5
for f in ARROWS:
    assert len(f.values) == len(SETS[f.source])
    assert set(f.values) <= set(SETS[f.target])
    assert compose(IDENTITY[f.target], f) == f
    assert compose(f, IDENTITY[f.source]) == f
for f, g, h in product(ARROWS, repeat=3):
    assert compose(compose(f, g), h) == compose(f, compose(g, h))
assert compose(BY_NAME["r"], BY_NAME["i"]) == BY_NAME["1_B"]
assert compose(BY_NAME["i"], BY_NAME["r"]) == BY_NAME["e"]
assert BY_NAME["e"] != BY_NAME["1_A"]
assert {f.name for f in ARROWS if idempotent(f)} == {"1_A", "1_B", "e"}
assert {f.name for f in ARROWS if isomorphism(f)} == {"1_A", "1_B"}
assert {
    (f.name, g.name) for f, g in product(ARROWS, repeat=2)
    if strict_retraction_pair(f, g)
} == {("r", "i")}
assert all(not idempotent(f) or splits(f) for f in ARROWS)


# Arbitrary token assignments are recorded only here, not supplied as hints.
S_OBJECT, S_ARROW = "q7", "v3"
OBJECT_LABEL = {"A": "u6", "B": "k2"}
ARROW_LABEL = {"1_A": "r8", "1_B": "c5", "i": "j1", "r": "w4", "e": "n9"}
SOURCE, TARGET, UNIT, COMPOSE = "d8", "m6", "n4", "p2"


def encoded(value):
    if isinstance(value, Arrow):
        return ARROW_LABEL[value.name]
    if value in OBJECTS:
        return OBJECT_LABEL[value]
    return value


def var(label):
    return {"var": label}


def op(symbol, *args):
    return {"op": {"symbol": symbol, "args": list(args)}}


def eq(left, right):
    return {"eq": [left, right]}


def neg(expr):
    return {"not": expr}


def conj(*args):
    return {"and": list(args)}


def disj(*args):
    return {"or": list(args)}


def exists(label, sort, body):
    return {"exists": {"var": label, "sort": sort, "body": body}}


def forall(label, sort, body):
    return {"forall": {"var": label, "sort": sort, "body": body}}


def s(f):
    return op(SOURCE, f)


def t(f):
    return op(TARGET, f)


def identity(x):
    return op(UNIT, x)


def c(f, g):
    return op(COMPOSE, f, g)


def iso_expr(f, bound="b4"):
    g = var(bound)
    return exists(bound, S_ARROW, conj(
        eq(c(f, g), identity(t(f))), eq(c(g, f), identity(s(f)))
    ))


tasks, expectations, descriptions = [], [], []


def task(label, declarations, expression, compute, meaning, result_sort=None):
    tasks.append({"id": label, "variables": [
        {"id": variable, "sort": sort} for variable, sort in declarations
    ], "expression": expression})
    domains = [OBJECTS if sort == S_OBJECT else ARROWS for _, sort in declarations]
    cases = []
    for values in product(*domains):
        cases.append({
            "assignment": {
                variable: encoded(value)
                for (variable, _), value in zip(declarations, values)
            },
            "value": encoded(compute(*values)),
        })
    expectations.append({"task": label, "result_sort": result_sort, "cases": cases})
    descriptions.append({
        "task": label, "meaning": meaning, "assignments": len(cases),
        "true": sum(case["value"] is True for case in cases),
        "false": sum(case["value"] is False for case in cases),
        "undefined": sum(case["value"] is None for case in cases),
        "element_valued": sum(isinstance(case["value"], str) for case in cases),
    })


f, g, h, x = var("a7"), var("b2"), var("c9"), var("d3")
one = [("a7", S_ARROW)]
two = one + [("b2", S_ARROW)]
three = two + [("c9", S_ARROW)]

task("t68", one, s(f), lambda f: f.source, "source of each arrow", S_OBJECT)
task("t23", one, t(f), lambda f: f.target, "target of each arrow", S_OBJECT)
task("t91", [("d3", S_OBJECT)], identity(x), lambda x: IDENTITY[x],
     "identity of each object", S_ARROW)
task("t46", two, c(f, g), compose, "all ordered partial compositions", S_ARROW)
task("t15", one, eq(c(identity(t(f)), f), f),
     lambda f: compose(IDENTITY[f.target], f) == f, "left identity law")
task("t72", one, eq(c(f, identity(s(f))), f),
     lambda f: compose(f, IDENTITY[f.source]) == f, "right identity law")
task("t34", two, eq(
    exists("e6", S_ARROW, eq(c(f, g), var("e6"))), eq(s(f), t(g))
), lambda f, g: (compose(f, g) is not None) == (f.source == g.target),
     "composition is defined exactly for matching endpoints")
task("t87", three, eq(c(c(f, g), h), c(f, c(g, h))),
     lambda f, g, h: compose(compose(f, g), h) == compose(f, compose(g, h)),
     "associativity with the declared propagation of undefined results")
task("t52", one, eq(c(f, f), f), idempotent, "idempotent arrows")
task("t06", one, iso_expr(f), isomorphism, "isomorphisms")
task("t79", two, conj(
    eq(c(f, g), identity(t(f))), neg(eq(c(g, f), identity(t(g))))
), strict_retraction_pair, "strict one-sided inverse pairs")
task("t41", one, conj(eq(c(f, f), f), neg(eq(f, identity(s(f))))),
     lambda f: idempotent(f) and f != IDENTITY[f.source],
     "nonidentity idempotent arrows")

u, a, b = var("f1"), var("g8"), var("h5")
split_expr = exists("f1", S_OBJECT, exists("g8", S_ARROW, exists("h5", S_ARROW,
    conj(eq(s(a), u), eq(t(a), s(f)), eq(s(b), s(f)), eq(t(b), u),
         eq(c(a, b), f), eq(c(b, a), identity(u)))
)))
task("t97", [], forall("a7", S_ARROW, disj(neg(eq(c(f, f), f)), split_expr)),
     lambda: all(not idempotent(f) or splits(f) for f in ARROWS),
     "every idempotent splits")
task("t28", [], forall("a7", S_ARROW, iso_expr(f)),
     lambda: all(isomorphism(f) for f in ARROWS), "every arrow is an isomorphism")

operations = [
    {"id": SOURCE, "inputs": [S_ARROW], "output": S_OBJECT,
     "table": [{"args": [encoded(f)], "value": encoded(f.source)} for f in ARROWS]},
    {"id": TARGET, "inputs": [S_ARROW], "output": S_OBJECT,
     "table": [{"args": [encoded(f)], "value": encoded(f.target)} for f in ARROWS]},
    {"id": UNIT, "inputs": [S_OBJECT], "output": S_ARROW,
     "table": [{"args": [encoded(a)], "value": encoded(IDENTITY[a])} for a in OBJECTS]},
    {"id": COMPOSE, "inputs": [S_ARROW, S_ARROW], "output": S_ARROW,
     "table": [
         {"args": [encoded(f), encoded(g)], "value": encoded(compose(f, g))}
         for f, g in product(ARROWS, repeat=2) if compose(f, g) is not None
     ]},
]
data = {
    "sorts": [
        {"id": S_OBJECT, "elements": list(OBJECT_LABEL.values())},
        {"id": S_ARROW, "elements": list(ARROW_LABEL.values())},
    ],
    "relations": [], "operations": operations, "tasks": tasks,
}

# Permute all presentation orders independently of the abstract definitions.
rng = random.Random(137841)
rng.shuffle(data["sorts"])
for sort in data["sorts"]:
    rng.shuffle(sort["elements"])
rng.shuffle(data["operations"])
for operation in data["operations"]:
    rng.shuffle(operation["table"])
rng.shuffle(data["tasks"])

assert set(data) == {"sorts", "relations", "operations", "tasks"}
assert factorial(2) * factorial(5) == 240 <= 250000
assert len(tasks) == 14
assert sum(len(t["cases"]) for t in expectations) == 239
assert sum(len(operation["table"]) for operation in operations) == 25
assert len(next(o for o in operations if o["id"] == COMPOSE)["table"]) == 13


def save_fixed(path, value):
    """Never silently replace precommitted inputs or expected answers."""
    payload = (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == payload, f"Explicit correction required for {path}"
    else:
        with path.open("xb") as stream:
            stream.write(payload)
    return sha256(payload).hexdigest()


input_sha = save_fixed(ROOT / "inputs" / "transfer_05.json", data)
expected_sha = save_fixed(ARTIFACTS / "expected_tasks.json", {
    "format": "independent-finite-function-expectations-v1",
    "input_sha256": input_sha,
    "tasks": expectations,
})
semantic_sha = save_fixed(ARTIFACTS / "independent_definition.json", {
    "objects": {a: list(SETS[a]) for a in OBJECTS},
    "arrows": [
        {"name": f.name, "source": f.source, "target": f.target, "values": list(f.values)}
        for f in ARROWS
    ],
    "opaque_labels": {
        "sorts": {"objects": S_OBJECT, "arrows": S_ARROW},
        "objects": OBJECT_LABEL, "arrows": ARROW_LABEL,
        "operations": {"source": SOURCE, "target": TARGET,
                       "identity": UNIT, "composition": COMPOSE},
    },
    "task_meanings_and_counts": descriptions,
    "counts": {"sorts": 2, "elements": 7, "relations": 0,
               "operations": 4, "defined_operation_rows": 25,
               "undefined_operation_arguments": 12, "tasks": 14,
               "task_assignments": 239, "candidate_renumberings": 240},
})
print(json.dumps({
    "input_sha256": input_sha, "expected_tasks_sha256": expected_sha,
    "independent_definition_sha256": semantic_sha,
    "task_assignments": 239,
}, sort_keys=True))
