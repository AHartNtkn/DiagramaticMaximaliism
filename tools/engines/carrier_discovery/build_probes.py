#!/usr/bin/env python3
"""Build training probes. Source JSON never receives the descriptive file names."""
import itertools
import json
from pathlib import Path
import random


def var(i):
    return {"var": i}


def elem(i):
    return {"element": i}


def app(symbol, *args):
    return {"op": symbol, "args": list(args)}


def make(n, operations=(), relations=(), equations=()):
    return {
        "schema": "q97.spec/1",
        "elements": [str(i) for i in range(n)],
        "operations": [{"symbol": s, "arity": k,
                        "table": [f(*xs) for xs in itertools.product(range(n), repeat=k)]}
                       for s, k, f in operations],
        "relations": [{"symbol": s, "arity": k,
                       "tuples": [list(xs) for xs in itertools.product(range(n), repeat=k) if f(*xs)]}
                      for s, k, f in relations],
        "equations": [{"id": str(i), "variables": k, "left": l, "right": r}
                      for i, (k, l, r) in enumerate(equations)],
    }


def scramble(source, seed):
    """State reindexing and independent namespace renaming; preserves semantics."""
    rng = random.Random(seed)
    n = len(source["elements"])
    perm = list(range(n))
    rng.shuffle(perm)
    inverse = [perm.index(i) for i in range(n)]
    used = set()

    def opaque():
        while True:
            value = "s" + format(rng.getrandbits(56), "014x")
            if value not in used:
                used.add(value)
                return value

    names = {op["symbol"]: opaque() for op in source["operations"]}

    def rewrite(t):
        if "var" in t:
            return dict(t)
        if "element" in t:
            return elem(perm[t["element"]])
        return app(names[t["op"]], *(rewrite(c) for c in t["args"]))

    result = {"schema": source["schema"], "elements": [opaque() for _ in range(n)],
              "operations": [], "relations": [], "equations": []}
    for op in source["operations"]:
        values = []
        for xs in itertools.product(range(n), repeat=op["arity"]):
            address = 0
            for x in xs:
                address = address * n + inverse[x]
            values.append(perm[op["table"][address]])
        result["operations"].append({"symbol": names[op["symbol"]], "arity": op["arity"], "table": values})
    for rel in source["relations"]:
        result["relations"].append({"symbol": opaque(), "arity": rel["arity"],
                                    "tuples": sorted([perm[i] for i in xs] for xs in rel["tuples"])})
    for eq in source["equations"]:
        result["equations"].append({"id": opaque(), "variables": eq["variables"],
                                    "left": rewrite(eq["left"]), "right": rewrite(eq["right"])})
    return result


def lattice(n, le):
    def meet(x, y):
        candidates = [z for z in range(n) if le(z, x) and le(z, y)]
        return next(z for z in candidates if all(le(w, z) for w in candidates))

    def join(x, y):
        candidates = [z for z in range(n) if le(x, z) and le(y, z)]
        return next(z for z in candidates if all(le(z, w) for w in candidates))

    x, y, z = map(var, range(3))
    laws = [(1, app("m", x, x), x),
            (1, app("j", x, x), x),
            (2, app("m", x, y), app("m", y, x)),
            (2, app("j", x, y), app("j", y, x)),
            (2, app("m", x, app("j", x, y)), x),
            (2, app("j", x, app("m", x, y)), x),
            (3, app("m", app("m", x, y), z), app("m", x, app("m", y, z))),
            (3, app("j", app("j", x, y), z), app("j", x, app("j", y, z)))]
    return make(n, [("m", 2, meet), ("j", 2, join)], [("r", 2, le)], laws)


def probes():
    x, y, z, w = map(var, range(4))
    result = {}
    band = lambda a, b: (a // 2) * 2 + b % 2
    result["01_rectangular"] = make(4, [("f", 2, band)], equations=[
        (1, app("f", x, x), x),
        (3, app("f", app("f", x, y), z), app("f", x, app("f", y, z))),
        (4, app("f", app("f", x, y), app("f", z, w)), app("f", app("f", x, z), app("f", y, w)))])
    result["02_matrix_nonmedial"] = make(4, [("f", 2, lambda a, b: (a % 2) * 2 + b // 2)], equations=[
        (1, app("f", app("f", x, x), app("f", x, x)), x)])
    result["03_parity_group"] = make(4, [("f", 2, lambda a, b: a ^ b), ("c", 0, lambda: 0)], equations=[
        (2, app("f", x, y), app("f", y, x)),
        (3, app("f", app("f", x, y), z), app("f", x, app("f", y, z))),
        (1, app("f", x, x), app("c")), (1, app("f", x, app("c")), x)])
    result["04_three_reflections"] = make(3, [("f", 2, lambda a, b: (2 * a - b) % 3)], equations=[
        (1, app("f", x, x), x), (2, app("f", x, app("f", x, y)), y),
        (3, app("f", x, app("f", y, z)), app("f", app("f", x, y), app("f", x, z)))])
    result["05_distributive"] = lattice(4, lambda a, b: (a & b) == a)
    result["06_modular_nondistributive"] = lattice(5, lambda a, b: a == b or a == 0 or b == 4)
    result["07_nonmodular"] = lattice(5, lambda a, b: a == b or a == 0 or b == 4 or (a, b) == (1, 2))
    result["08_order_dimension"] = make(6, relations=[("r", 2, lambda a, b: a == b or (a < 3 <= b and a != b - 3))])
    result["09_incidence_parity"] = make(3, relations=[("r", 3, lambda a, b, c: len({a, b, c}) == 3)])
    result["10_split"] = make(2, [("u", 1, lambda a: 1-a)], equations=[(1, app("u", app("u", x)), x)])
    result["11_none"] = make(2, [("f", 2, lambda a, b: 1 - a*b)], equations=[
        (2, app("f", x, y), app("f", y, x)),
        (1, app("f", app("f", x, x), app("f", x, x)), x)])
    result["12_hybrid_retraction"] = make(4, [("f", 2, band), ("u", 1, lambda a: (a//2)*2)], equations=[
        (1, app("f", x, x), x), (1, app("u", app("u", x)), app("u", x)),
        (2, app("u", app("f", x, y)), app("f", app("u", x), app("u", y)))])
    result["13_negative_relations"] = make(3, relations=[("r", 2, lambda a, b: False), ("s", 1, lambda a: a == 1)])
    result["14_nullary_compatibility"] = make(2, [("c", 0, lambda: 0), ("d", 0, lambda: 1), ("u", 1, lambda a: 1-a)], equations=[
        (0, app("u", app("c")), app("d")), (0, app("u", app("d")), app("c"))])
    result["15_ternary_majority"] = make(2, [("t", 3, lambda a, b, c: int(a+b+c >= 2))], equations=[
        (2, app("t", x, x, y), x), (2, app("t", x, y, x), x), (2, app("t", y, x, x), x)])
    return {name: scramble(spec, 97000+i) for i, (name, spec) in enumerate(result.items())}


def main():
    folder = Path(__file__).resolve().parent / "probes"
    folder.mkdir(exist_ok=True)
    records = probes()
    for name, spec in records.items():
        (folder / (name + ".spec.json")).write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": "ok", "written": len(records)}))


if __name__ == "__main__":
    main()
