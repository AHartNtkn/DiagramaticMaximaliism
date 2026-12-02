"""Construct the six Q108 input fixtures. No carrier maps are supplied as input."""
import itertools
import json
from pathlib import Path


def tab(size, arity, fn):
    return {"arity": arity, "table": [fn(*args) for args in itertools.product(range(size), repeat=arity)]}


def subj(n, ops, rels):
    return {"elements": [f"u{i}" for i in range(n)], "operations": ops, "relations": rels}


def task(name, table, ops=(), rels=()):
    return {"name": name, **table, "required_operations": list(ops), "required_relations": list(rels)}


def arg(i=0):
    return ["arg", i]


def coord(j, i=0):
    return ["coord", arg(i), j]


def tup(*args):
    return ["tuple", *args]


def prim(name, expr, span=1, work=1, arity=1):
    return {"name": name, "arity": arity, "expr": expr, "resources": {"span": span, "work": work}}


def reader(name="P0", **kw):
    return {"name": name, "weights": {"span": 1}, "sequential_weights": {"work": 1}, **kw}


def spec(subject, tasks, families, profiles, laws=(), linked=False):
    return {"schema_version": 1, "subject": subject, "tasks": tasks, "families": families,
            "profiles": profiles, "laws": list(laws), "linked": linked}


def compression():
    ops = {"o0": tab(4, 2, lambda a, b: a & b), "o1": tab(4, 2, lambda a, b: a | b),
           "o2": tab(4, 0, lambda: 0), "o3": tab(4, 0, lambda: 3)}
    fs = []
    for dim in (1, 2):
        native = {op: tup(*([fn, coord(j), coord(j, 1)] for j in range(dim)))
                  for op, fn in [("o0", "min"), ("o1", "max")]}
        native.update({"o2": tup(*([0] * dim)), "o3": tup(*([1] * dim))})
        fs.append({"name": f"F{dim-1}", "axes": [[0, 1] for _ in range(dim)],
                   "operations": native, "relations": {}, "cues": [], "primitives": [prim("p0", arg())]})
    tasks = [task("T0", tab(4, 1, lambda i: i // 2), ops), task("T1", tab(4, 1, lambda i: i), ops)]
    return spec(subj(4, ops, {}), tasks, fs, [reader()])


def media(linked=False):
    ops = {"o0": tab(4, 1, lambda i: (i + 1) % 4), "o1": tab(4, 0, lambda: 0)}
    rels = {"r0": tab(4, 2, lambda a, b: a == b)}
    aligned = ["eq", coord(1), 0]
    x, y = coord(0), coord(1)
    u = ["mod", ["add", x, 1], 4]
    shapes = [
        ([[0, 1], [0, 1]], True, tup(["sub", 1, y], x), tup(0, 0)),
        ([[-1, 0, 1], [-1, 0, 1]], ["eq", ["add", ["mul", x, x], ["mul", y, y]], 1],
         tup(["neg", y], x), tup(1, 0)),
        ([list(range(4)), [0, 1, 4, 9]], ["eq", y, ["mul", x, x]], tup(u, ["mul", u, u]), tup(0, 0)),
    ]
    tasks, fs = [], []
    for j, (shape, active) in enumerate(zip(shapes, [(0, 1), (0, 2), (0,)])):
        relname = f"r{j+1}"
        rels[relname] = tab(4, 1, lambda i: i in active)
        axes, predicate, step, origin = shape
        fs.append({"name": f"F{j}", "axes": axes, "filter": predicate,
                   "operations": {"o0": step, "o1": origin},
                   "relations": {"r0": ["eq", arg(), arg(1)], relname: aligned}, "cues": [relname],
                   "primitives": [prim("p0", aligned), prim("p1", arg(), 2, 2)]})
        tasks.append(task(f"T{j}", rels[relname], ops, ["r0"]))
    v = ["var", 0]
    lhs = v
    for _ in range(4):
        lhs = ["call", "o0", lhs]
    law = {"name": "L0", "variables": 1, "tier": 1, "lhs": lhs, "rhs": v}
    profile = reader(switch_cost="1/4", coupling_cost="1/4") if linked else reader()
    return spec(subj(4, ops, rels), tasks[:2] if linked else tasks, fs, [profile], [law], linked)


def affine(impossible=False):
    ops = {"o0": tab(4, 2, lambda a, b: a ^ b)}
    rels = {"r0": tab(4, 2, lambda a, b: a == b)}
    def xor(a, b):
        return ["mod", ["add", a, b], 2]
    native_add = tup(*(xor(coord(j), coord(j, 1)) for j in range(2)))
    fs = [{"name": "F0", "axes": [[0, 1], [0, 1]], "operations": {"o0": native_add},
           "relations": {"r0": ["eq", arg(), arg(1)]}, "cues": ["r0"],
           "primitives": [prim("p0", coord(0), 2, 1), prim("p1", coord(1), 2, 1),
                          prim("p2", xor(coord(0), coord(1)), 1, 2)]}]
    operation = lambda i: i if impossible else (i // 2) ^ (i % 2)
    tasks = [task("T0", tab(4, 1, operation), ops, rels)]
    profiles = ([reader("P0", observation=0), reader("P1", enabled_primitives=["p0"]),
                 reader("P2", budget="5/2")] if impossible else
                [reader("P0"), reader("P1", weights={"work": 1})])
    x, y = ["var", 0], ["var", 1]
    law = {"name": "L0", "variables": 2, "tier": 1,
           "lhs": ["call", "o0", x, y], "rhs": ["call", "o0", y, x]}
    return spec(subj(4, ops, rels), tasks, fs, profiles, [law])


def refinement_trap():
    ops = {"o0": tab(2, 1, lambda a: 1-a)}
    fs = [{"name": "F0", "axes": [[0, 1]], "operations": {"o0": tup(["sub", 1, coord(0)])},
           "relations": {}, "cues": [], "primitives": []}]
    return spec(subj(2, ops, {}), [task("T0", tab(2, 1, lambda i: False), ops)], fs, [reader()])


def examples():
    return {"01-compression": compression(), "02-three-media": media(), "03-modality-flip": affine(),
            "04-linked": media(linked=True), "05-obstructions": affine(impossible=True),
            "06-refinement-trap": refinement_trap()}


if __name__ == "__main__":
    dest = Path(__file__).resolve().parent / "probes"
    dest.mkdir(exist_ok=True)
    for name, example in examples().items():
        (dest / f"{name}.json").write_text(json.dumps(example, indent=2) + "\n", encoding="utf-8")
