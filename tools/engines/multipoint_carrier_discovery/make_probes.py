#!/usr/bin/env python3
"""Construct the initial opaque probes. This generator is not run by test_suite.py."""

import itertools
import json
import pathlib
import random

ROOT = pathlib.Path(__file__).resolve().parent


def variable(index):
    return ["v", index]


def application(symbol, *arguments):
    return ["op", symbol] + list(arguments)


def law(count, left, right):
    return {"variables": count, "left": left, "right": right}


def lattice_laws(meet, join):
    x, y, z = (variable(i) for i in range(3))
    result = []
    for symbol in (meet, join):
        result.append(law(2, application(symbol, x, y), application(symbol, y, x)))
        result.append(law(1, application(symbol, x, x), x))
        result.append(law(3, application(symbol, application(symbol, x, y), z),
                          application(symbol, x, application(symbol, y, z))))
    result.append(law(2, application(meet, x, application(join, x, y)), x))
    result.append(law(2, application(join, x, application(meet, x, y)), x))
    return result


def opaque_spec(size, operations, relations, equations, seed):
    rng = random.Random(seed)
    old_to_new = list(range(size))
    rng.shuffle(old_to_new)
    new_to_old = [old_to_new.index(i) for i in range(size)]
    symbols = [symbol for symbol, arity, operation in operations + relations]
    renamed = {symbol: "k" + format(rng.getrandbits(80), "020x") for symbol in symbols}

    def rename_term(term):
        if term[0] == "v":
            return list(term)
        return ["op", renamed[term[1]]] + [rename_term(child) for child in term[2:]]

    result = {"schema": "q101.spec/1",
              "elements": ["s" + format(rng.getrandbits(80), "020x") for _ in range(size)],
              "operations": [], "relations": [], "equations": []}
    for field, definitions in (("operations", operations), ("relations", relations)):
        for symbol, arity, operation in definitions:
            table = []
            for arguments in itertools.product(range(size), repeat=arity):
                old_arguments = [new_to_old[i] for i in arguments]
                value = operation(*old_arguments)
                table.append(old_to_new[value] if field == "operations" else int(value))
            result[field].append({"symbol": renamed[symbol], "arity": arity, "table": table})
        rng.shuffle(result[field])
    for equation in equations:
        result["equations"].append({"variables": equation["variables"],
                                    "left": rename_term(equation["left"]),
                                    "right": rename_term(equation["right"])})
    rng.shuffle(result["equations"])
    return result


def determinant(a, b, c):
    return (a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0]))


def build_probes():
    x, y, z = (variable(i) for i in range(3))
    probes = {}
    expected = {}

    def add(number, size, operations, relations, equations, **expectations):
        key = "p" + str(number).zfill(3)
        probes[key] = opaque_spec(size, operations, relations, equations, 101000 + number)
        expected[key] = expectations

    add(1, 3, [("u", 1, lambda a: 2 - a)], [],
        [law(1, application("u", application("u", x)), x)],
        realized=["affine", "euclidean", "permutation"])

    square = list(itertools.product(range(2), repeat=2))
    add(2, 4, [("f", 2, lambda a, b: square.index((square[a][1], square[b][0])))], [],
        [law(1, application("f", application("f", x, x), application("f", x, x)), x)],
        realized=["affine"], nonmedial=True)

    add(3, 3, [("r", 2, lambda a, b: (2 * a - b) % 3)], [],
        [law(1, application("r", x, x), x),
         law(2, application("r", x, application("r", x, y)), y),
         law(3, application("r", x, application("r", y, z)),
             application("r", application("r", x, y), application("r", x, z)))],
        realized=["householder"], impossible=["affine"])

    add(4, 3, [("u", 1, lambda a: (a + 1) % 3)], [],
        [law(1, application("u", application("u", application("u", x))), x)],
        realized=["affine", "euclidean", "permutation"])

    permutations = list(itertools.permutations(range(3)))

    def compose(a, b):
        return permutations.index(tuple(permutations[a][permutations[b][i]] for i in range(3)))

    def inverse(a):
        return permutations.index(tuple(permutations[a].index(i) for i in range(3)))

    unit = permutations.index((0, 1, 2))
    e = application("e")
    add(5, 6, [("m", 2, compose), ("i", 1, inverse), ("e", 0, lambda: unit)], [],
        [law(3, application("m", application("m", x, y), z),
             application("m", x, application("m", y, z))),
         law(1, application("m", e, x), x), law(1, application("m", x, e), x),
         law(1, application("m", x, application("i", x)), e),
         law(1, application("m", application("i", x), x), e)],
        realized=["permutation"], impossible=["affine"])

    chain_equations = lattice_laws("m", "j")
    chain_equations.append(law(3, application("m", x, application("j", y, z)),
                               application("j", application("m", x, y), application("m", x, z))))
    add(6, 3, [("m", 2, min), ("j", 2, max)], [("r", 2, lambda a, b: a <= b)],
        chain_equations, realized=["order"], impossible=["affine"])

    def meet(a, b):
        if a == b:
            return a
        if a == 4:
            return b
        if b == 4:
            return a
        return 0

    def join(a, b):
        if a == b:
            return a
        if a == 0:
            return b
        if b == 0:
            return a
        return 4

    add(7, 5, [("m", 2, meet), ("j", 2, join)], [("r", 2, lambda a, b: meet(a, b) == a)],
        lattice_laws("m", "j"), impossible=["affine", "order", "mixed"])

    add(8, 2, [("n", 2, lambda a, b: 1 - min(a, b))], [],
        [law(2, application("n", x, y), application("n", y, x)),
         law(1, application("n", application("n", x, x), application("n", x, x)), x),
         law(2, application("n", application("n", x, x), application("n", x, y)), x)],
        realized=["mixed"], impossible=["affine", "euclidean", "order", "permutation", "householder", "projective_q", "projective_fp"])

    cyclic_selector = ((0, 0, 2), (0, 1, 1), (2, 1, 2))
    add(9, 3, [("w", 2, lambda a, b: cyclic_selector[a][b])], [],
        [law(1, application("w", x, x), x),
         law(2, application("w", x, y), application("w", y, x))],
        all_impossible=True)

    fano = [point for point in itertools.product(range(2), repeat=3) if any(point)]
    add(10, 7, [], [("r", 3, lambda a, b, c: determinant(fano[a], fano[b], fano[c]) % 2 == 0)],
        [], realized=["projective_fp"], impossible=["projective_q"])

    rational_points = ((1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1))
    add(11, 4, [], [("r", 3, lambda a, b, c:
                    determinant(rational_points[a], rational_points[b], rational_points[c]) == 0)],
        [], realized=["projective_q", "projective_fp"])
    return probes, expected


def main():
    destination = ROOT / "probes"
    destination.mkdir(parents=True, exist_ok=True)
    probes, expected = build_probes()
    for key, spec in probes.items():
        (destination / (key + ".json")).write_text(
            json.dumps(spec, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
    (destination / "EXPECTATIONS.json").write_text(
        json.dumps(expected, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    print("WROTE " + str(len(probes)) + " initial opaque probes; no holdouts were constructed")


if __name__ == "__main__":
    main()
