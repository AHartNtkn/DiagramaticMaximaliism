#!/usr/bin/env python3
"""Deterministic pre-freeze overlay countercodes, not blind-transfer inputs.

Finite formula provenance:
Clark, Elhamdadi, Hou, Saito, Yeatman (2013), Connected quandles associated
with pointed abelian groups, Pacific J. Math. 264(1), 31-60.
https://doi.org/10.2140/pjm.2013.264.31

All law and native-code claims are checked here by complete finite enumeration.
No sibling imports, external dependencies, or theory-specific decoder rules.
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json


def require(test, message):
    if not test:
        raise ValueError(message)


def galkin_table(modulus=5, parameter=0, handedness="right"):
    require(type(modulus) is int and modulus > 0, "positive integral modulus required")
    require(type(parameter) is int, "integral parameter required")
    require(handedness in ("left", "right"), "left or right convention required")
    result = [
        [modulus * ((2*y-x) % 3)
         + ((-a + (2 if x == y else -1)*b
             + (parameter if (x-y) % 3 == 2 else 0)) % modulus)
         for y in range(3) for b in range(modulus)]
        for x in range(3) for a in range(modulus)
    ]
    return result if handedness == "right" else transpose(result)


def transpose(table):
    return [list(row) for row in zip(*table)]


def compose(after, before):
    return tuple(after[x] for x in before)


def inverse(permutation):
    require(sorted(permutation) == list(range(len(permutation))), "not a permutation")
    result = [0] * len(permutation)
    for i, value in enumerate(permutation):
        result[value] = i
    return tuple(result)


def conjugate(first, second):
    return compose(first, compose(second, inverse(first)))


def matching(permutation):
    inverse(permutation)
    unused, digits = list(range(len(permutation))), []
    for value in permutation:
        digits.append(unused.index(value))
        unused.remove(value)
    return {"op": "matching", "digits": digits}


def family(table, fixed=False):
    n = len(table)
    require(n > 0 and all(len(row) == n for row in table), "square table required")
    children = []
    for i, row in enumerate(table):
        inverse(row)
        if not fixed:
            children.append(matching(row))
            continue
        require(row[i] == i, "the diagonal is not fixed")
        remaining = [j for j in range(n) if j != i]
        positions = {j: k for k, j in enumerate(remaining)}
        reduced = [positions[row[j]] for j in remaining]
        children.append({"op": "fix", "point": i, "child": matching(reduced)})
    return {"op": "family", "children": children}


def closure(permutations):
    """Close a finite permutation set under conjugation by seeds and inverses."""
    seeds = set(map(tuple, permutations))
    require(bool(seeds), "nonempty seeds required")
    degrees = {len(p) for p in seeds}
    require(len(degrees) == 1, "different permutation degrees")
    for p in seeds:
        inverse(p)
    actors = seeds | {inverse(p) for p in seeds}
    found, pending = set(seeds), sorted(seeds)
    while pending:
        value = pending.pop()
        for actor in sorted(actors):
            output = conjugate(actor, value)
            if output not in found:
                found.add(output)
                pending.append(output)
    return sorted(found)


def translation_conjugation_term(table, handedness="left"):
    """Use faithful left translations, or faithful right translations plus transpose."""
    require(handedness in ("left", "right"), "left or right convention required")
    rows = table if handedness == "left" else transpose(table)
    n = len(rows)
    require(all(len(row) == n for row in rows), "square table required")
    for row in rows:
        inverse(row)
    require(len(set(map(tuple, rows))) == n, "translation assignment is not injective")
    saturated = closure(rows)
    require(len(saturated) == n, "translation set has extra conjugates")
    order = [saturated.index(tuple(row)) for row in rows]
    term = {
        "op": "conjugate",
        "child": {"op": "saturate", "children": [matching(row) for row in rows]},
        "order": order,
    }
    if handedness == "right":
        term = {"op": "transpose", "child": term}
    require(decode(term)["table"] == table, "native conjugation does not decode the supplied operation")
    return term


def decode(term):
    """Independent decoder of only the generic combinators used by this proof."""
    require(type(term) is dict and type(term.get("op")) is str, "malformed term")
    operation = term["op"]

    def exact(*fields):
        require(set(term) == {"op", *fields}, "unexpected term fields")

    if operation == "matching":
        exact("digits")
        require(type(term["digits"]) is list, "digit array required")
        unused, values = list(range(len(term["digits"]))), []
        for digit in term["digits"]:
            require(type(digit) is int and 0 <= digit < len(unused), "invalid matching digit")
            values.append(unused.pop(digit))
        return {"type": "map", "values": values}
    if operation == "fix":
        exact("point", "child")
        require(term["child"].get("op") == "matching", "fixed-point insertion takes a matching")
        values = decode(term["child"])["values"]
        n, point = len(values) + 1, term["point"]
        require(type(point) is int and 0 <= point < n, "invalid inserted point")
        remaining = [i for i in range(n) if i != point]
        enlarged = [point] * n
        for i, source in enumerate(remaining):
            enlarged[source] = remaining[values[i]]
        return {"type": "map", "values": enlarged}
    if operation == "family":
        exact("children")
        require(type(term["children"]) is list and bool(term["children"]), "nonempty family required")
        children = [decode(child) for child in term["children"]]
        require(all(child["type"] == "map" for child in children), "matching maps required")
        n = len(children[0]["values"])
        require(n > 0 and all(len(child["values"]) == n for child in children), "matching degrees differ")
        kinds = {child["op"] for child in term["children"]}
        require(kinds == {"matching"} or
                (kinds == {"fix"} and len(children) == n
                 and all(child["point"] == i for i, child in enumerate(term["children"]))),
                "mixed or misaligned fixed-point family")
        return {"type": "operation", "inputs": [len(children), n], "output": n,
                "table": [child["values"] for child in children]}
    if operation == "saturate":
        exact("children")
        require(type(term["children"]) is list and bool(term["children"]), "seed list required")
        require(all(child.get("op") == "matching" for child in term["children"]), "matching seeds required")
        permutations = [decode(child)["values"] for child in term["children"]]
        require(len(set(map(tuple, permutations))) == len(permutations), "duplicate seeds")
        return {"type": "permutation_set", "permutations": closure(permutations)}
    if operation == "conjugate":
        exact("child", "order")
        require(term["child"].get("op") == "saturate", "saturated permutation set required")
        permutations = decode(term["child"])["permutations"]
        order = term["order"]
        require(type(order) is list and all(type(i) is int for i in order), "integral order required")
        require(sorted(order) == list(range(len(permutations))), "order must be a permutation")
        chosen = [permutations[i] for i in order]
        position = {p: i for i, p in enumerate(chosen)}
        table = [[position[conjugate(a, b)] for b in chosen] for a in chosen]
        return {"type": "operation", "inputs": [len(chosen)] * 2, "output": len(chosen), "table": table}
    if operation == "transpose":
        exact("child")
        child = decode(term["child"])
        require(child["type"] == "operation", "operation required")
        return {"type": "operation", "inputs": child["inputs"][::-1],
                "output": child["output"], "table": transpose(child["table"])}
    if operation == "overlay":
        exact("children")
        require(type(term["children"]) is list and len(term["children"]) == 2, "binary overlay required")
        first, second = (decode(child) for child in term["children"])
        require(first["type"] == second["type"] == "operation", "two operation decodings required")
        require(all(first[field] == second[field] for field in ("inputs", "output", "table")),
                "operation projections disagree")
        return first
    raise ValueError("Unknown generic combinator: " + operation)


def profile(table):
    n = len(table)
    require(n > 0 and all(len(row) == n and all(type(x) is int and 0 <= x < n for x in row)
                         for row in table), "invalid total homogeneous table")
    indices = range(n)
    facts = {
        "row_bijective": all(sorted(row) == list(indices) for row in table),
        "column_bijective": all(sorted(row) == list(indices) for row in transpose(table)),
        "idempotent": all(table[a][a] == a for a in indices),
        "commutative": all(table[a][b] == table[b][a] for a, b in itertools.product(indices, repeat=2)),
        "two_sided_identity": any(all(table[e][a] == a == table[a][e] for a in indices) for e in indices),
    }
    failures, counts = {}, {}
    for law in ("associative", "left_self_distributive", "right_self_distributive"):
        failures[law], counts[law] = None, 0
        for a, b, c in itertools.product(indices, repeat=3):
            if law == "associative":
                lhs, rhs = table[table[a][b]][c], table[a][table[b][c]]
            elif law == "left_self_distributive":
                lhs, rhs = table[a][table[b][c]], table[table[a][b]][table[a][c]]
            else:
                lhs, rhs = table[table[a][b]][c], table[table[a][c]][table[b][c]]
            if lhs != rhs:
                counts[law] += 1
                if failures[law] is None:
                    failures[law] = {"args": [a, b, c], "lhs": lhs, "rhs": rhs}
        facts[law] = counts[law] == 0
    return {"laws": facts, "triple_counts": {"checked_per_law": n**3, "failed": counts},
            "first_failures": {k: v for k, v in failures.items() if v is not None}}


def overlay_witness(handedness="left"):
    table = galkin_table(handedness=handedness)
    conjugation = translation_conjugation_term(table, handedness)
    if handedness == "left":
        matching_projection = {"op": "transpose", "child": family(transpose(table))}
        absorbed = ["row_bijective", "column_bijective", "idempotent", "left_self_distributive"]
        external_sd = "right_self_distributive"
    else:
        matching_projection = family(table)
        absorbed = ["row_bijective", "column_bijective", "idempotent", "right_self_distributive"]
        external_sd = "left_self_distributive"
    term = {"op": "overlay", "children": [conjugation, matching_projection]}
    require(decode(term)["table"] == table, "overlay decoding mismatch")
    facts = profile(table)
    require(all(facts["laws"][law] for law in absorbed), "absorbed law failed")
    require(not facts["laws"][external_sd], "external law was not refuted")
    return {
        "purpose": "Disclosed pre-freeze theorem countercode; not a blind transfer",
        "handedness": handedness,
        "element_order": [[x, a] for x in range(3) for a in range(5)],
        "formula_parameters": {"modulus": 5, "parameter": 0},
        "table": table,
        "profile": facts,
        "union_absorbed_laws": absorbed,
        "refuted_external_sd": external_sd,
        "translation_permutation_degree": 15,
        "distinct_translations": 15,
        "saturated_translation_set_size": 15,
        "native_term": term,
    }


def self_test():
    expected = {"row_bijective", "column_bijective", "idempotent"}
    witnesses = [overlay_witness(side) for side in ("left", "right")]
    for witness in witnesses:
        laws = witness["profile"]["laws"]
        assert all(laws[key] for key in expected)
        assert laws[witness["handedness"] + "_self_distributive"]
        assert not laws[witness["refuted_external_sd"]]
        assert not laws["associative"] and not laws["commutative"] and not laws["two_sided_identity"]
        assert decode(witness["native_term"])["table"] == witness["table"]
    right = witnesses[1]["table"]
    assert right[0][right[1][5]] == 6
    assert right[right[0][1]][right[0][5]] == 8
    left = witnesses[0]["table"]
    assert left[left[5][1]][0] == 6
    assert left[left[5][0]][left[1][0]] == 8
    for parameter in (0, 1):
        for side in ("left", "right"):
            table = galkin_table(parameter=parameter, handedness=side)
            assert all(profile(table)["laws"][law] for law in expected | {side + "_self_distributive"})
            assert decode(translation_conjugation_term(table, side))["table"] == table
    malformed = copy.deepcopy(witnesses[0]["native_term"])
    addition = [[(a+b) % 15 for b in range(15)] for a in range(15)]
    malformed["children"][1] = family(addition)
    try:
        decode(malformed)
    except ValueError as error:
        assert str(error) == "operation projections disagree"
    else:
        raise AssertionError("An overlay of different operations was accepted")
    return {
        "passed": True,
        "elements_per_witness": 15,
        "triples_checked_per_law_per_witness": 3375,
        "left_overlay_profile": witnesses[0]["profile"],
        "right_overlay_profile": witnesses[1]["profile"],
        "all_translation_encodings_exact": True,
        "saturated_translation_set_sizes": [15, 15],
        "mismatched_overlay_rejected": True,
        "blind_transfer_selected": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", action="store_true", help="print both complete native countercodes")
    args = parser.parse_args()
    result = self_test()
    if args.report:
        result["witnesses"] = [overlay_witness(side) for side in ("left", "right")]
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

