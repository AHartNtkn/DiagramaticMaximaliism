#!/usr/bin/env python3
"""Verify the reader's B certificate offline, using only acquired records.

Run: python verify.py
No network, evaluator, instrument import, source table, or third-party library.
The output table is a deduction from the declared associativity law, not a
claim that the other 56 native cells were acquired.
"""

from __future__ import annotations

import hashlib
import itertools
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"
ASSOCIATIVITY = (
    "For all x,y,z: compose(compose(x,y),z)=compose(x,compose(y,z))."
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def write_json(name: str, value: object) -> None:
    (ROOT / name).write_text(json.dumps(value, indent=2) + "\n")


def main() -> None:
    schema_path = EVIDENCE / "native-schema.json"
    records_path = EVIDENCE / "observations.jsonl"
    schema = json.loads(schema_path.read_text())["sources"]["B"]
    names = tuple(schema["elements"])
    require(len(names) == len(set(names)) == 10, "Ten distinct native names required")
    require(schema["operations"] == {"compose": {"arity": 2}}, "Signature changed")
    require(ASSOCIATIVITY in schema["declared_laws"], "Associativity not declared")
    zero, e = "b0", "b1"
    require(zero in names and e in names and zero != e, "Invalid named anchors")
    records = [json.loads(line) for line in records_path.read_text().splitlines()]
    observed = {}
    for record in records:
        require(set(record) == {"source", "operation", "args", "value"}, "Nonliteral record")
        require(record["source"] == "B" and record["operation"] == "compose", "Foreign record")
        args = tuple(record["args"])
        require(len(args) == 2 and all(x in names for x in args), "Invalid arguments")
        require(record["value"] in names, "Invalid native result")
        require(args not in observed or observed[args] == record["value"], "Inconsistent repeated cell")
        observed[args] = record["value"]
    require(len(records) == len(observed) == 44, "Expected 44 distinct acquired cells")

    def fact(a: str, b: str) -> str:
        require((a, b) in observed, f"Proof requires unacquired record {a}*{b}")
        return observed[a, b]

    for x in names:
        require(fact(x, zero) == fact(zero, x) == zero, "Zero is not absorbing")
    require(fact(e, e) == e, "Anchor is not idempotent")
    u = tuple(x for x in names if x != zero and fact(x, e) == x)
    v_unordered = tuple(x for x in names if x != zero and fact(e, x) == x)
    require(len(u) == len(v_unordered) == 3, "Fixed sets are not of size three")
    matching = {}
    for vj in v_unordered:
        row = [fact(vj, uk) for uk in u]
        require(set(row) <= {zero, e} and row.count(e) == 1, "Reverse row is not a matching")
        matching[vj] = u[row.index(e)]
    require(set(matching.values()) == set(u), "Reverse matching is not bijective")
    v = tuple(next(vj for vj in v_unordered if matching[vj] == ui) for ui in u)
    factors = {(i, j): fact(ui, vj) for i, ui in enumerate(u) for j, vj in enumerate(v)}
    require(len(set(factors.values())) == 9, "Factor values collide")
    require(set(factors.values()) == set(names) - {zero}, "Factors do not exhaust nonzero names")
    coordinates = {value: pair for pair, value in factors.items()}

    # Each result is obtained by reassociating four factors and evaluating
    # five acquired records. No unacquired native record is read here.
    table = {}
    derivations = []
    for x, y in itertools.product(names, repeat=2):
        if zero in (x, y):
            value = fact(x, y)
            derivation = {"args": [x, y], "value": value, "rule": "acquired zero record"}
        else:
            i, j = coordinates[x]
            k, ell = coordinates[y]
            ui, vj, uk, vl = u[i], v[j], u[k], v[ell]
            middle = fact(vj, uk)
            prefix = fact(ui, middle)
            value = fact(prefix, vl)
            derivation = {
                "args": [x, y], "value": value,
                "rule": "(ui*vj)*(uk*vl) = (ui*(vj*uk))*vl by associativity",
                "acquired_equalities": [
                    {"args": [ui, vj], "value": x},
                    {"args": [uk, vl], "value": y},
                    {"args": [vj, uk], "value": middle},
                    {"args": [ui, middle], "value": prefix},
                    {"args": [prefix, vl], "value": value},
                ],
            }
            expected = factors[i, ell] if j == k else zero
            require(value == expected, "Acquired-factor deduction differs from coordinate rule")
        table[x, y] = value
        derivations.append(derivation)
    require(all(table[key] == value for key, value in observed.items()), "Derived table contradicts evidence")

    def product(x: str, y: str) -> str:
        return table[x, y]

    triples = 0
    for x, y, z in itertools.product(names, repeat=3):
        require(product(product(x, y), z) == product(x, product(y, z)), "Associativity fails")
        triples += 1
    inverses = {}
    for x in names:
        square = product(x, x)
        require(product(square, x) == square, "Declared cubic law fails")
        candidates = [
            y for y in names
            if product(product(x, y), x) == x and product(product(y, x), y) == y
        ]
        require(len(candidates) == 1, "Generalized inverse is not unique")
        inverses[x] = candidates[0]
        expected = zero if x == zero else factors[coordinates[x][1], coordinates[x][0]]
        require(candidates[0] == expected, "Inverse does not transpose coordinates")
    idempotents = [x for x in names if product(x, x) == x]
    require(idempotents == ["b0", "b1", "b5", "b9"], "Idempotent prediction failed")
    identities = [e0 for e0 in names if all(product(e0, x) == product(x, e0) == x for x in names)]
    require(not identities, "Unexpected identity")
    require(product("b2", "b4") == "b1" and product("b4", "b2") == "b5", "Noncommutativity witness changed")
    predicted_products = {("b6", "b8"): "b5", ("b8", "b6"): "b9", ("b6", "b6"): "b0"}
    for key, value in predicted_products.items():
        require(key not in observed, "A proof-check prediction was already acquired")
        require(table[key] == value, "Unacquired-product prediction failed")

    ideals = []
    for mask in range(1, 1 << len(names)):
        subset = {x for i, x in enumerate(names) if mask & (1 << i)}
        if all(product(x, y) in subset and product(y, x) in subset for x in subset for y in names):
            ideals.append([x for x in names if x in subset])
    require(ideals == [[zero], list(names)], "Ideal classification failed")

    def generated_congruence(a: str, b: str) -> dict:
        parent = {x: x for x in names}
        joins = []

        def find(x: str) -> str:
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        def join(x: str, y: str, reason: object) -> bool:
            rx, ry = find(x), find(y)
            if rx == ry:
                return False
            parent[ry] = rx
            joins.append({"pair": [x, y], "reason": reason})
            return True

        join(a, b, "seed")
        changed = True
        while changed:
            changed = False
            for x, y in itertools.combinations(names, 2):
                if find(x) != find(y):
                    continue
                for z in names:
                    changed |= join(product(z, x), product(z, y), {"related": [x, y], "left": z})
                    changed |= join(product(x, z), product(y, z), {"related": [x, y], "right": z})
        classes = {}
        for x in names:
            classes.setdefault(find(x), []).append(x)
        require(len(classes) == 1, f"Pair {a},{b} generates a nonuniversal congruence")
        return {"seed": [a, b], "classes": list(classes.values()), "joins": joins}

    closures = [generated_congruence(a, b) for a, b in itertools.combinations(names, 2)]
    require(len(closures) == 45, "Not every nonequality pair was checked")
    status = json.loads((EVIDENCE / "access-status.json").read_text())
    require(status["role"] == "reader_b", "Wrong access role")
    require(status["observed_cells"] == status["native_requests"] == 44, "Access totals differ")
    require(status["allowance"] == 256, "Allowance differs")
    report = {
        "result": "PASS",
        "input_sha256": {
            p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (schema_path, records_path, EVIDENCE / "access-status.json")
        },
        "native_requests": 44,
        "author_initial_requests": 36,
        "reader_new_requests": 8,
        "allowance_remaining": 212,
        "acquired_cells": 44,
        "unacquired_cells_deduced": 56,
        "derived_cells": len(table),
        "associativity_triples_checked": triples,
        "u_in_coordinate_order": list(u),
        "v_in_matched_coordinate_order": list(v),
        "coordinate_array": [[factors[i, j] for j in range(3)] for i in range(3)],
        "idempotents": idempotents,
        "generalized_inverses": inverses,
        "identities": identities,
        "nonempty_subsets_checked_for_ideals": (1 << len(names)) - 1,
        "nonempty_two_sided_ideals": ideals,
        "nonequality_pairs_checked_for_generated_congruences": len(closures),
        "semigroup_congruences": ["equality", "universal"],
        "unacquired_product_predictions": [
            {"args": list(key), "value": value} for key, value in predicted_products.items()
        ],
    }
    write_json("derived-table.json", {
        "status": "deduced from acquired records and declared associativity; not new native observations",
        "element_order": list(names),
        "table": [[table[x, y] for y in names] for x in names],
    })
    write_json("derivation-certificate.json", derivations)
    write_json("congruence-certificates.json", closures)
    write_json("verification-result.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
