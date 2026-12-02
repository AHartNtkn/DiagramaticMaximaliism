#!/usr/bin/env python3
"""Reproduce the four development inputs. Domain choices occur only here/data."""
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def v(name):
    return ["var", name]


def op(structure, symbol, *args):
    return ["op", structure, symbol, list(args)]


def c(name, predicate):
    return {"id": name, "predicate": predicate}


def var(name, values):
    return {"name": name, "domain": values}


def typed(name, structure, sort):
    return {"name": name, "structure": structure, "sort": sort}


def ax(name, variables, predicate):
    return {"id": name, "vars": variables, "predicate": predicate}


def base(title):
    return {"version": "q98-finite-1", "title": title}


def algebra():
    d = base("Retractions, native closure, and an active normalized algebra")
    def semilattice(name, size, flip=False):
        ops = [{"id": "m", "in": ["s", "s"], "out": "s",
                "table": [[i, j, min(i, j)] for i in range(size) for j in range(size)]},
               {"id": "z", "in": [], "out": "s", "table": [[0]]}]
        if flip:
            vals = [0, 1] if size == 2 else [1, 0, 2]
            ops.append({"id": "f", "in": ["s"], "out": "s",
                        "table": [[i, x] for i, x in enumerate(vals)]})
        return {"id": name, "sorts": {"s": size}, "ops": ops, "rels": []}
    d["structures"] = [semilattice("T", 2), semilattice("S", 3),
                       semilattice("U", 2, True), semilattice("V", 3, True)]
    d["arrows"] = [
        {"id": "d", "source": "S", "target": "T", "map": {"s": [0, 0, 1]}},
        {"id": "r", "source": "V", "target": "U", "map": {"s": [0, 0, 1]}},
        {"id": "i", "source": "T", "target": "T", "map": {"s": [0, 1]},
         "injective": 1, "reflect": 1}]
    d["identities"] = ["i"]
    d["compositions"] = [{"id": "unit", "first": "d", "second": "i", "composite": "d"}]
    d["axioms"] = []
    for s in d["structures"]:
        name = s["id"]
        xs = [typed(x, name, "s") for x in ("x", "y", "z")]
        d["axioms"].append(ax(name + "_assoc", xs,
            ["eq", op(name, "m", op(name, "m", v("x"), v("y")), v("z")),
             op(name, "m", v("x"), op(name, "m", v("y"), v("z")))]))
        d["axioms"].append(ax(name + "_idempotent", xs[:1],
            ["eq", op(name, "m", v("x"), v("x")), v("x")]))
        d["axioms"].append(ax(name + "_commutative", xs[:2],
            ["eq", op(name, "m", v("x"), v("y")), op(name, "m", v("y"), v("x"))]))
    d["normalizers"] = [
        {"id": "identity_S", "structure": "S", "map": {"s": [0, 1, 2]}},
        {"id": "identity_V", "structure": "V", "map": {"s": [0, 1, 2]}},
        {"id": "closed", "structure": "S", "map": {"s": [0, 0, 2]},
         "observation": {"s": [0, 0, 1]}, "steps": {"s": [[1, 0]]}, "rank": {"s": [0, 1, 0]}},
        {"id": "active", "structure": "V", "map": {"s": [0, 0, 2]},
         "observation": {"s": [0, 0, 1]}, "steps": {"s": [[1, 0]]}, "rank": {"s": [0, 1, 0]}},
        {"id": "coherent", "structure": "V", "map": {"s": [0, 0, 2]}, "observation": {"s": [0, 0, 1]}}]
    def law(name, model, left, right):
        return {"id": name, "vars": [typed("x", model, "s")], "sort": "s", "left": left, "right": right}
    d["profiles"] = [
        {"id": "native", "structure": "S", "laws": [law("idempotence", "S", op("S", "m", v("x"), v("x")), v("x"))],
         "candidates": [{"normalizer": "identity_S", "level": 0}, {"normalizer": "closed", "level": 1}]},
        {"id": "local", "structure": "V", "laws": [law("fixed", "V", op("V", "f", v("x")), v("x")), law("idempotence", "V", op("V", "m", v("x"), v("x")), v("x"))],
         "candidates": [{"normalizer": "identity_V", "level": 0}, {"normalizer": "active", "level": 1}]},
        {"id": "global_catalogue", "structure": "V", "laws": [law("fixed", "V", op("V", "f", v("x")), v("x"))],
         "candidates": [{"normalizer": "coherent", "level": 2}]},
        {"id": "unattainable_catalogue", "structure": "V", "laws": [law("constant", "V", op("V", "z"), v("x"))],
         "candidates": [{"normalizer": "identity_V", "level": 0}, {"normalizer": "active", "level": 1}]}]
    d["tasks"] = [
        {"id": "section", "source": "T", "target": "S", "over": "d"},
        {"id": "raw_section", "source": "U", "target": "V", "over": "r"}]
    d["polarities"] = [
        {"id": "P", "task": "section"},
        {"id": "N", "task": "raw_section"},
        {"id": "C", "rows": [[0], [1]], "columns": [[0], [1]],
         "predicate": ["le", v("x0"), v("y0")], "seed_rows": [1], "seed_columns": [0],
         "concepts": [{"rows": [0], "columns": [0, 1]}]}]
    d["transports"] = [{"id": "unit", "source": "P", "target": "P",
                        "rows": list(range(9)), "columns": list(range(7))}]
    d["transport_compositions"] = [{"id": "unit_law", "first": "unit", "second": "unit", "composite": "unit"}]
    return d


def order():
    d = base("The standard example S3: two linear extensions fail; three succeed")
    points = range(6)
    le = {(i, i) for i in points} | {(i, 3+j) for i in range(3) for j in range(3) if i != j}
    extensions = [p for p in itertools.permutations(points)
                  if all(p.index(a) < p.index(b) for a, b in le if a != b)]
    rank = [[p.index(x) for x in points] for p in extensions]
    d["structures"] = [
        {"id": "P", "sorts": {"p": 6}, "ops": [],
         "rels": [{"id": "le", "sorts": ["p", "p"], "tuples": [list(t) for t in sorted(le)]}]},
        {"id": "L", "sorts": {"e": len(extensions), "p": 6, "r": 6},
         "ops": [{"id": "rank", "in": ["e", "p"], "out": "r",
                  "table": [[i, j, rank[i][j]] for i in range(len(rank)) for j in points]}], "rels": []}]
    x, y, z = v("x"), v("y"), v("z")
    rel = lambda a, b: ["rel", "P", "le", [a, b]]
    xs = [typed(a, "P", "p") for a in ("x", "y", "z")]
    d["axioms"] = [
        ax("reflexive", xs[:1], rel(x, x)),
        ax("antisymmetric", xs[:2], ["implies", ["and", rel(x, y), rel(y, x)], ["eq", x, y]]),
        ax("transitive", xs, ["implies", ["and", rel(x, y), rel(y, z)], rel(x, z)]),
        ax("extension_injective", [typed("e", "L", "e")] + xs[:2],
           ["implies", ["eq", op("L", "rank", v("e"), x), op("L", "rank", v("e"), y)], ["eq", x, y]]),
        ax("extension_monotone", [typed("e", "L", "e")] + xs[:2],
           ["implies", rel(x, y), ["le", op("L", "rank", v("e"), x), op("L", "rank", v("e"), y)]])]
    def criteria(count):
        return [c("reverse_" + str(i), ["or"] + [
            ["lt", op("L", "rank", v("e"+str(j)), 3+i),
             op("L", "rank", v("e"+str(j)), i)] for j in range(count)]) for i in range(3)]
    chosen = [next(k for k, r in enumerate(rank) if r[3+i] < r[i]) for i in range(3)]
    pair = [typed("e"+str(j), "L", "e") for j in range(2)]
    d["tasks"] = [
        {"id": "two", "vars": pair, "constraints": criteria(2)},
        {"id": "three", "vars": [var("e"+str(i), [chosen[i]]) for i in range(3)], "constraints": criteria(3)},
        {"id": "partial", "vars": pair, "constraints": criteria(2)[:2]}]
    n = len(rank) ** 2
    d["polarities"] = [{"id": "P", "task": "two"}, {"id": "Q", "task": "partial"}]
    d["transports"] = [{"id": "forget", "source": "P", "target": "Q",
                        "rows": list(range(n)), "columns": [0, 1]}]
    d["quotients"] = [{"id": "partial_observation", "states": [
        {"task": "two", "observation": ["feasible", "partial"]},
        {"task": "three", "observation": ["feasible", "partial"]}]}]
    return d


def convex():
    d = base("Exact rational Farkas arithmetic and its explicitly finite incidence trace")
    x = v("x")
    variables = [var("x", [-2, -1, 0, 1, 2])]
    tests = [c("upper", ["le", x, 0]), c("lower", ["le", ["neg", x], -1]), c("positive", ["le", 0, x])]
    d["axioms"] = [
        ax("dual_nonnegative", [], ["and", ["le", 0, 1], ["le", 0, 1]]),
        ax("transpose_product", [], ["le", 0, ["add", ["mul", 1, 1], ["mul", -1, 1]]]),
        ax("negative_bound_product", [], ["lt", ["add", ["mul", 0, 1], ["mul", -1, 1]], 0]),
        ax("exact_fraction", [], ["eq", ["mul", 2, {"q": [1, 2]}], 1]),
        ax("beyond_binary_float_precision", [], ["eq", ["sub", 9007199254740993, 9007199254740992], 1])]
    d["tasks"] = [
        {"id": "inconsistent", "vars": variables, "constraints": tests},
        {"id": "interval", "vars": variables, "constraints": [c("upper", ["le", x, 1]), c("lower", ["le", 0, x])]},
        {"id": "relaxed", "vars": variables, "constraints": [tests[0], tests[2]]}]
    d["polarities"] = [
        {"id": "P", "task": "inconsistent"}, {"id": "Q", "task": "relaxed"},
        {"id": "E", "rows": [[i] for i in range(-2, 3)], "columns": [[1, 0], [-1, -1], [-1, 0]],
         "predicate": ["le", ["mul", v("x0"), v("y0")], v("y1")]},
        {"id": "small", "rows": [[0]], "columns": [[1]], "predicate": ["le", v("x0"), v("y0")]},
        {"id": "large", "rows": [[0], [1]], "columns": [[1]], "predicate": ["le", v("x0"), v("y0")]}]
    d["transports"] = [
        {"id": "same_incidence", "source": "P", "target": "E", "rows": list(range(5)), "columns": [0, 1, 2]},
        {"id": "forget", "source": "P", "target": "Q", "rows": list(range(5)), "columns": [0, 2]},
        {"id": "inclusion", "source": "small", "target": "large", "rows": [0], "columns": [0]}]
    return d


def topology():
    d = base("Twisted local gluing over Z/2, and the loss of parity under rational relaxation")
    d["structures"] = [{"id": "G", "sorts": {"s": 2},
        "ops": [{"id": "a", "in": ["s", "s"], "out": "s", "table": [[x, y, (x+y) % 2] for x in range(2) for y in range(2)]},
                {"id": "z", "in": [], "out": "s", "table": [[0]]}], "rels": []}]
    xs = [typed(n, "G", "s") for n in ("x", "y", "z")]
    x, y, z = (v(n) for n in ("x", "y", "z"))
    d["axioms"] = [
        ax("associative", xs, ["eq", op("G", "a", op("G", "a", x, y), z), op("G", "a", x, op("G", "a", y, z))]),
        ax("identity", xs[:1], ["eq", op("G", "a", x, 0), x]),
        ax("self_inverse", xs[:1], ["eq", op("G", "a", x, x), 0]),
        ax("commutative", xs[:2], ["eq", op("G", "a", x, y), op("G", "a", y, x)]),
        ax("rational_half", [], ["eq", ["mul", 2, {"q": [1, 2]}], 1])]
    variables = [typed("x"+str(i), "G", "s") for i in range(3)]
    edges = [c("edge01", ["eq", v("x1"), v("x0")]), c("edge12", ["eq", v("x2"), v("x1")])]
    d["tasks"] = [
        {"id": "twisted", "vars": variables, "constraints": edges + [c("edge20", ["eq", v("x0"), op("G", "a", v("x2"), 1)])]},
        {"id": "untwisted", "vars": variables, "constraints": edges + [c("edge20", ["eq", v("x0"), v("x2")])]},
        {"id": "open", "vars": variables, "constraints": edges},
        {"id": "parity_one", "vars": [typed("x", "G", "s")], "constraints": [c("boundary", ["eq", op("G", "a", x, x), 1])]},
        {"id": "parity_zero", "vars": [typed("x", "G", "s")], "constraints": [c("boundary", ["eq", op("G", "a", x, x), 0])]},
        {"id": "rational_one", "vars": [var("x", [{"q": [1, 2]}])], "constraints": [c("boundary", ["eq", ["mul", 2, x], 1])]},
        {"id": "rational_zero", "vars": [var("x", [0])], "constraints": [c("boundary", ["eq", ["mul", 2, x], 0])]}]
    d["polarities"] = [{"id": "P", "task": "twisted"}, {"id": "Q", "task": "open"}]
    d["transports"] = [{"id": "forget", "source": "P", "target": "Q", "rows": list(range(8)), "columns": [0, 1]}]
    d["quotients"] = [
        {"id": "local_data", "states": [{"task": "twisted", "observation": ["feasible", "open"]}, {"task": "untwisted", "observation": ["feasible", "open"]}]},
        {"id": "rational_feasibility", "states": [{"task": "parity_one", "observation": ["feasible", "rational_one"]}, {"task": "parity_zero", "observation": ["feasible", "rational_zero"]}]}]
    return d


def main():
    for name, maker in [("algebra", algebra), ("order", order), ("convex", convex), ("topology", topology)]:
        path = HERE / (name + ".json")
        path.write_text(json.dumps(maker(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(path.name)


if __name__ == "__main__":
    main()
