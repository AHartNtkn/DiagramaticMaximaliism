#!/usr/bin/env python3
"""Deterministic independent holdout builder; stdlib only, no sibling imports.

The fixed OS seed was drawn once. Existing nonidentical files are never replaced.
"""
import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path

SEED = "6d01f0b4d196a589755868ee5d6d99f0"
K = 2 + int(SEED, 16) % 11
MANIFEST = "7d03bd54ed8f650b5c56e08e7708cd3584a460af57eef3b42d3b4ce4b38b0593"
SEED_TIME = "2026-12-02T02:23:32.013156+00:00"


def raw(x):
    return (json.dumps(x, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode()


def canon(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(x):
    return hashlib.sha256(x).hexdigest()


def rational(x):
    x = Fraction(x)
    return x.numerator if x.denominator == 1 else {"q": [x.numerator, x.denominator]}


def add(g, a, b):
    return (a + b) % 2 if g == "base" else a ^ b if g == "split" else (a + b) % 4


def inv(g, a):
    return (-a) % 4 if g == "twisted" else a


def cost(a):
    return Fraction(K * (a - 1), 2)


def incidence(g, order):
    return [[int(add(g, a, a) == 0), int(a % 2 == 1), int(cost(a) >= 0),
             int(cost(a) <= Fraction(K, 2))] for a in order]


def E(m, cs):
    return [r for r in range(len(m)) if all(m[r][c] for c in cs)]


def I(m, rs):
    return [c for c in range(len(m[0])) if all(m[r][c] for r in rs)]


def concept(m, rs):
    cs = I(m, rs)
    return {"rows": E(m, cs), "columns": cs}


def dual(m, cs):
    if E(m, cs):
        return None
    todo, result = set(range(len(m))), []
    while todo:
        c = min(cs, key=lambda j: (-sum(not m[r][j] for r in todo), j))
        hit = {r for r in todo if not m[r][c]}
        assert hit
        todo -= hit
        result.append(c)
    return sorted(result)


def V(n):
    return ["var", n]


def T(n, g):
    return {"name": n, "structure": g, "sort": "g"}


def O(g, n, *xs):
    return ["op", g, n, list(xs)]


def eq(x, y):
    return ["eq", x, y]


def plus(*xs):
    return ["add", *xs]


def mul(*xs):
    return ["mul", *xs]


def low(x):
    return ["mod", x, 2]


def high(x):
    return ["div", ["sub", x, low(x)], 2]


def caps(x):
    c = ["div", mul(K, ["sub", x, 1]), 2]
    return [{"id": "cost_nonnegative", "predicate": ["le", 0, c]},
            {"id": "capacity", "predicate": ["le", c, rational(Fraction(K, 2))]}]


def homs(g):
    return [(a, b) for a, b in itertools.product(range(4), repeat=2)
            if a == 0 and all((a, b)[(x+y) % 2] == add(g, (a, b)[x], (a, b)[y])
                             for x, y in itertools.product(range(2), repeat=2))
            and all((a, b)[x] == inv(g, (a, b)[x]) and (a, b)[x] % 2 == x for x in range(2))
            and 0 <= cost(b) <= Fraction(K, 2)]


def audit():
    assert K == 5
    for g in ("base", "split", "twisted"):
        n = 2 if g == "base" else 4
        for a, b, c in itertools.product(range(n), repeat=3):
            assert add(g, add(g, a, b), c) == add(g, a, add(g, b, c))
        for a, b in itertools.product(range(n), repeat=2):
            assert add(g, a, b) == add(g, b, a)
            assert add(g, a, b) % 2 == (a+b) % 2
            assert add(g, a % 2, b % 2) % 2 == add(g, a, b) % 2
            if g != "base":
                x, z, y, w = a % 2, a // 2, b % 2, b // 2
                assert add(g, a, b) == (x+y) % 2 + 2*((z+w+int(g == "twisted")*x*y) % 2)
        for a in range(n):
            assert add(g, a, 0) == a == add(g, 0, a)
            assert add(g, a, inv(g, a)) == 0
            assert inv(g, a) % 2 == a % 2
    for x, y, z in itertools.product(range(2), repeat=3):
        assert (x*y+((x+y) % 2)*z) % 2 == (y*z+x*((y+z) % 2)) % 2
    assert homs("split") == [(0, 1)] and homs("twisted") == []
    assert all(add("twisted", 1+2*z, 1+2*z) == 2 for z in range(2))
    assert 0 < Fraction(K, 2) < K


def build():
    audit()
    d = {"version": "q98-finite-1", "title": "Post-freeze capacity-constrained sections of split and twisted central extensions"}
    for k in ("structures", "arrows", "compositions", "identities", "axioms", "normalizers", "profiles",
              "tasks", "polarities", "transports", "transport_compositions", "quotients"):
        d[k] = []
    expected = {"version": "q98-receipt-1", "axioms": {}, "normalizers": {}, "profiles": {},
                "tasks": {}, "polarities": {}, "transports": {}, "quotients": {}, "validated": {}}
    def ax(name, vs, p, n):
        d["axioms"].append({"id": name, "vars": vs, "predicate": p})
        expected["axioms"][name] = n
    x, y, z = V("x"), V("y"), V("z")
    for g in ("base", "split", "twisted"):
        n = 2 if g == "base" else 4
        ops = [{"id": "zero", "in": [], "out": "g", "table": [[0]]},
               {"id": "add", "in": ["g", "g"], "out": "g", "table": [[a, b, add(g, a, b)] for a in range(n) for b in range(n)]},
               {"id": "inv", "in": ["g"], "out": "g", "table": [[a, inv(g, a)] for a in range(n)]}]
        d["structures"].append({"id": g, "sorts": {"g": n}, "ops": ops, "rels": []})
        a = lambda *vs: O(g, "add", *vs)
        zero = O(g, "zero")
        ax(g+"_associativity", [T(v, g) for v in ("x", "y", "z")], eq(a(a(x, y), z), a(x, a(y, z))), n**3)
        ax(g+"_identity", [T("x", g)], ["and", eq(a(x, zero), x), eq(a(zero, x), x)], n)
        ax(g+"_inverse", [T("x", g)], ["and", eq(a(x, O(g, "inv", x)), zero), eq(a(O(g, "inv", x), x), zero)], n)
        ax(g+"_commutativity", [T("x", g), T("y", g)], eq(a(x, y), a(y, x)), n*n)
        if g != "twisted":
            ax(g+"_exponent_two", [T("x", g)], eq(a(x, x), zero), n)
    ax("twist_cocycle", [T(v, "base") for v in ("x", "y", "z")],
       eq(low(plus(mul(x, y), mul(low(plus(x, y)), z))), low(plus(mul(y, z), mul(x, low(plus(y, z)))))), 8)
    ax("twisted_boundary", [{"name": "z", "domain": [0, 1]}],
       ["and", eq(O("twisted", "add", plus(1, mul(2, z)), plus(1, mul(2, z))), 2), ["not", eq(2, 0)]], 2)
    ax("budget_separates_fiber_choices", [], ["and", ["lt", 0, rational(Fraction(K, 2))], ["lt", rational(Fraction(K, 2)), K]], 1)
    ax("quotient_products_agree", [T("x", "split"), T("y", "split")], eq(low(O("split", "add", x, y)), low(O("twisted", "add", x, y))), 16)
    d["arrows"] = [{"id": "base_identity", "source": "base", "target": "base", "map": {"g": [0, 1]}},
        *[{"id": g+"_projection", "source": g, "target": "base", "map": {"g": [0, 1, 0, 1]}} for g in ("split", "twisted")],
        {"id": "split_embedding", "source": "base", "target": "split", "map": {"g": [0, 1]}, "injective": 1},
        {"id": "split_projector", "source": "split", "target": "split", "map": {"g": [0, 1, 0, 1]}}]
    d["identities"] = ["base_identity"]
    d["compositions"] = [{"id": "section_retract", "first": "split_embedding", "second": "split_projection", "composite": "base_identity"},
                         {"id": "section_projector", "first": "split_projection", "second": "split_embedding", "composite": "split_projector"}]
    matrices = {}
    for g in ("split", "twisted"):
        carry = mul(low(x), low(y)) if g == "twisted" else 0
        ax(g+"_coordinate_law", [T("x", g), T("y", g)],
           eq(O(g, "add", x, y), plus(low(plus(low(x), low(y))), mul(2, low(plus(high(x), high(y), carry))))), 16)
        for identity in (1, 0):
            name = g+("_identity" if identity else "_repair")
            fixed = list(range(4)) if identity else [0, 1]
            e = (lambda a: a) if identity else (lambda a: a % 2)
            norm = {"id": name, "structure": g, "map": {"g": [e(a) for a in range(4)]}, "observation": {"g": [0, 1, 0, 1]}}
            if not identity:
                norm.update(steps={"g": [[2, 0], [3, 1]]}, rank={"g": [0, 0, 1, 1]})
            d["normalizers"].append(norm)
            expected["normalizers"][name] = {"fixed": {"g": fixed}, "raw_closed": int(identity or g == "split"),
                "normalized_ops": {"zero": [[e(0)]], "add": [[a, b, e(add(g, a, b))] for a in fixed for b in fixed],
                                   "inv": [[a, e(inv(g, a))] for a in fixed]}, "max_distance": None if identity else 1}
        laws = [{"id": "doubling_zero", "vars": [T("x", g)], "sort": "g", "left": O(g, "add", x, x), "right": O(g, "zero")},
                {"id": "inverse_identity", "vars": [T("x", g)], "sort": "g", "left": O(g, "inv", x), "right": x},
                {"id": "commutativity", "vars": [T("x", g), T("y", g)], "sort": "g", "left": O(g, "add", x, y), "right": O(g, "add", y, x)}]
        d["profiles"].append({"id": g+"_absorption", "structure": g, "laws": laws, "candidates": [
            {"normalizer": g+"_identity", "level": 0}, {"normalizer": g+"_repair", "level": 1}]})
        truth = {"doubling_zero": int(g == "split"), "inverse_identity": int(g == "split"), "commutativity": 1}
        expected["profiles"][g+"_absorption"] = {"candidates": [
            {"normalizer": g+"_identity", "level": 0, "law_truths": truth, "absorbs": int(g == "split")},
            {"normalizer": g+"_repair", "level": 1, "law_truths": {k: 1 for k in truth}, "absorbs": 1}],
            "level": 0 if g == "split" else 1, "tier": "A" if g == "split" else "L"}
        d["tasks"].append({"id": g+"_section", "source": "base", "target": g, "over": g+"_projection", "constraints": caps(V("g:1"))})
        solutions = homs(g)
        expected["tasks"][g+"_section"] = {"candidate_count": 16, "constraint_count": 11, "solution_count": len(solutions),
            "witness": {"g:0": 0, "g:1": 1} if solutions else None, "image": {"g": [0, 1]} if solutions else None,
            "raw_closed": 1 if solutions else None}
        if solutions:
            expected["tasks"][g+"_section"]["dual"] = None
        for suffix, order, seeds in (("state", [0, 1, 2, 3], [0, 2]), ("bits", [0, 2, 1, 3], [0, 1])):
            if suffix == "state":
                variables, lift = [T("lift", g)], V("lift")
                loop, readout = eq(O(g, "add", lift, lift), O(g, "zero")), eq(["map", g+"_projection", "g", lift], 1)
            else:
                variables, lift = [{"name": "x", "domain": [0, 1]}, {"name": "z", "domain": [0, 1]}], plus(x, mul(2, z))
                loop = eq(["mod", mul(2, x), 2 if g == "split" else 4], 0)
                readout = eq(x, 1)
            task = g+"_"+suffix
            d["tasks"].append({"id": task, "vars": variables, "constraints": [{"id": "loop", "predicate": loop}, {"id": "readout", "predicate": readout}, *caps(lift)]})
            m = incidence(g, order)
            expected["tasks"][task] = {"candidate_count": 4, "constraint_count": 4, "tests": ["loop", "readout", "cost_nonnegative", "capacity"],
                "solution_count": len(E(m, [0, 1, 2, 3])), "witness": ({"lift": 1} if suffix == "state" else {"x": 1, "z": 0}) if g == "split" else None,
                "dual": dual(m, [0, 1, 2, 3]), "incidence_sha256": digest(canon(m)), "image": None, "raw_closed": None}
            pid = task+"_polarity"
            matrices[pid] = m
            d["polarities"].append({"id": pid, "task": task, "required": [0, 1, 2, 3], "seed_rows": seeds, "seed_columns": [1],
                                    "concepts": [concept(m, seeds), concept(m, []), concept(m, list(range(4)))]})
        for name, source, target, rows in (("to_native", "bits", "state", [0, 2, 1, 3]), ("to_bits", "state", "bits", [0, 2, 1, 3]), ("bits_identity", "bits", "bits", [0, 1, 2, 3])):
            d["transports"].append({"id": g+"_"+name, "source": g+"_"+source+"_polarity", "target": g+"_"+target+"_polarity", "rows": rows, "columns": [0, 1, 2, 3]})
        d["transport_compositions"].append({"id": g+"_substrate_roundtrip", "first": g+"_to_native", "second": g+"_to_bits", "composite": g+"_bits_identity"})
    d["polarities"].append({"id": "split_without_capacity", "task": "split_state", "required": [0, 1, 2], "seed_rows": [0, 2], "seed_columns": [1], "concepts": []})
    matrices["split_without_capacity"] = incidence("split", range(4))
    for suffix, required, target in (("budgeted", [0, 1, 2, 3], "split_state_polarity"), ("unbudgeted", [0, 1, 2], "split_without_capacity")):
        m, pid = incidence("split", [0, 1]), "normal_forms_"+suffix
        d["polarities"].append({"id": pid, "rows": [[0], [1]], "columns": [[0], [1], [2], [3]], "matrix": m,
            "required": required, "seed_rows": [0], "seed_columns": [1], "concepts": [concept(m, [0]), concept(m, [])]})
        matrices[pid] = m
        d["transports"].append({"id": pid+"_inclusion", "source": pid, "target": target, "rows": [0, 1], "columns": [0, 1, 2, 3]})
    specs = {p["id"]: p for p in d["polarities"]}
    for pid, p in specs.items():
        m, rs, cs, req = matrices[pid], p["seed_rows"], p["seed_columns"], p["required"]
        for c in p["concepts"]:
            assert I(m, c["rows"]) == c["columns"] and E(m, c["columns"]) == c["rows"]
        expected["polarities"][pid] = {"row_count": len(m), "column_count": len(m[0]), "incidence_sha256": digest(canon(m)),
            "required": req, "extent": E(m, req), "intent_of_seed": I(m, rs), "row_closure": E(m, I(m, rs)),
            "extent_of_seed": E(m, cs), "column_closure": I(m, E(m, cs)), "dual": dual(m, req)}
    for t in d["transports"]:
        p, target, u, v = specs[t["source"]], specs[t["target"]], t["rows"], t["columns"]
        pm, tm = matrices[p["id"]], matrices[target["id"]]
        assert all(pm[x][v[y]] == tm[u[x]][y] for x in range(len(pm)) for y in range(len(tm[0])))
        missing = sorted(set(range(len(tm))) - set(u))
        pull = sorted({v[y] for y in target["required"]})
        se, te = E(pm, pull), E(tm, target["required"])
        image = sorted({u[x] for x in se})
        defect = sorted(set(te) - set(image))
        expected["transports"][t["id"]] = {"row_surjective": int(not missing), "column_surjective": int(set(v) == set(range(len(pm[0])))),
            "missing_rows": missing, "pullback_required": pull, "requirements_match": int(p["required"] == pull),
            "source_extent": se, "transported_extent": image, "target_extent": te, "exact_image": int(image == te), "defect": defect[0] if defect else None}
    def observer(g):
        terms = [mul(2**(2*a+b), ["map", g+"_projection", "g", O(g, "add", a, b)]) for a in range(2) for b in range(2)]
        terms += [mul(2**(4+a), ["map", g+"_projection", "g", O(g, "inv", a)]) for a in range(2)]
        return plus(*terms, mul(64, ["map", g+"_projection", "g", O(g, "zero")]), 512, rational(Fraction(K, 2)))
    d["quotients"] = [{"id": "normalized_budget_observation", "states": [{"task": g+"_section", "observation": observer(g)} for g in ("split", "twisted")]}]
    observation = rational(Fraction(550) + Fraction(K, 2))
    expected["quotients"] = {"normalized_budget_observation": {"observations": [observation, observation], "truths": [1, 0], "descends": 0, "witness": [0, 1], "function": None}}
    for field in ("structures", "arrows", "compositions", "transport_compositions"):
        expected["validated"][field] = [v["id"] for v in d[field]]
    expected["validated"]["identities"] = d["identities"]
    expected["input_sha256"] = digest(canon(d))
    return d, {"expectation_version": "q98-independent-holdout-1", "freeze_raw_sha256": MANIFEST, "seed_hex": SEED,
        "seed_recorded_utc": SEED_TIME, "unit_cost": K, "budget": rational(Fraction(K, 2)), "input_raw_sha256": digest(raw(d)),
        "receipt_fields": expected,
        "comparison_scope": "All listed receipt fields must match exactly. Generated homomorphism test names/order, their incidence digest, and the twisted homomorphism dual are left to the frozen checker because the schema does not fully specify their order."}


def reject_bad_numbers(v):
    assert not isinstance(v, (bool, float))
    if isinstance(v, dict):
        for x in v.values():
            reject_bad_numbers(x)
    elif isinstance(v, list):
        for x in v:
            reject_bad_numbers(x)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    data, expected = build()
    outputs = {"input.json": raw(data), "EXPECTED.txt": raw(expected)}
    reject_bad_numbers(data)
    reject_bad_numbers(expected)
    if not args.verify:
        args.out.mkdir(parents=True, exist_ok=True)
    for name, content in outputs.items():
        p = args.out / name
        if args.verify or p.exists():
            assert p.read_bytes() == content, "Existing bytes differ: " + str(p)
        else:
            with p.open("xb") as stream:
                stream.write(content)
    print(json.dumps({"verified": 1, "unit_cost": K, "hashes": {n: digest(v) for n, v in outputs.items()}}, sort_keys=True))


if __name__ == "__main__":
    main()
