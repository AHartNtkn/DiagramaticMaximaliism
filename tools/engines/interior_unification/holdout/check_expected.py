#!/usr/bin/env python3
"""Compare a post-replay receipt with independently committed expectations.

This script imports only stdlib, never the engine, checker, or builder. Its
arithmetic audit is available before replay with --audit-only.
"""
import argparse
import hashlib
import itertools
import json
from fractions import Fraction
from pathlib import Path


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def compare(expected, actual, path="receipt"):
    require(type(expected) is type(actual), path + ": differing types")
    if isinstance(expected, dict):
        extras = {"tests", "incidence_sha256"} if path == "receipt.tasks.split_section" else (
            {"tests", "incidence_sha256", "dual"} if path == "receipt.tasks.twisted_section" else set())
        require(set(actual) == set(expected) | extras, path + ": differing keys")
        for key, value in expected.items():
            compare(value, actual[key], path + "." + key)
    elif isinstance(expected, list):
        require(len(expected) == len(actual), path + ": differing lengths")
        for i, (left, right) in enumerate(zip(expected, actual)):
            compare(left, right, path + "[" + str(i) + "]")
    else:
        require(expected == actual, path + ": expected " + repr(expected) + ", got " + repr(actual))


def audit(directory, expected):
    raw = (directory / "input.json").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == expected["input_raw_sha256"], "Raw input hash changed")
    data = json.loads(raw)
    canonical = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    require(hashlib.sha256(canonical).hexdigest() == expected["receipt_fields"]["input_sha256"], "Canonical input hash differs")
    k = 2 + int(expected["seed_hex"], 16) % 11
    require(k == 5 == expected["unit_cost"], "Seed/cost disagreement")
    results = {}
    for g in ("base", "split", "twisted"):
        group = next(s for s in data["structures"] if s["id"] == g)
        n = group["sorts"]["g"]
        ops = {op["id"]: op for op in group["ops"]}
        table = {(a, b): value for a, b, value in ops["add"]["table"]}
        inverse = {a: value for a, value in ops["inv"]["table"]}
        require(ops["zero"]["table"] == [[0]], g + ": identity literal")
        for a, b in itertools.product(range(n), repeat=2):
            predicted = (a+b) % 2 if g == "base" else a ^ b if g == "split" else (a+b) % 4
            require(table[a, b] == predicted, g + ": native addition table")
            require(table[a, b] == table[b, a], g + ": commutativity")
            require(table[a, b] % 2 == (a+b) % 2, g + ": quotient preservation")
            require(table[a % 2, b % 2] % 2 == table[a, b] % 2, g + ": normalization coherence")
        for a, b, c in itertools.product(range(n), repeat=3):
            require(table[table[a, b], c] == table[a, table[b, c]], g + ": associativity")
        for a in range(n):
            require(table[0, a] == a == table[a, 0], g + ": unit laws")
            require(table[a, inverse[a]] == 0 == table[inverse[a], a], g + ": inverse laws")
        if g == "base":
            continue
        solutions = []
        for values in itertools.product(range(4), repeat=2):
            valid = values[0] == 0
            valid = valid and all(values[(a+b) % 2] == table[values[a], values[b]] for a, b in itertools.product(range(2), repeat=2))
            valid = valid and all(values[a] == inverse[values[a]] and values[a] % 2 == a for a in range(2))
            valid = valid and 0 <= Fraction(k*(values[1]-1), 2) <= Fraction(k, 2)
            if valid:
                solutions.append(values)
        results[g] = solutions
        require(len(solutions) == expected["receipt_fields"]["tasks"][g+"_section"]["solution_count"], g + ": independent solution count")
        code = sum(2**(2*a+b)*(table[a, b] % 2) for a, b in itertools.product(range(2), repeat=2))
        code += sum(2**(4+a)*(inverse[a] % 2) for a in range(2)) + 128*n
        require(code == 550, g + ": observed normalized algebra code")
        for a in range(4):
            require(table[a, a] % 2 == 0 and inverse[a] % 2 == a % 2, g + ": absorption laws")
    require(results == {"split": [(0, 1)], "twisted": []}, "Positive/boundary distinction")
    require(Fraction(550) + Fraction(k, 2) == Fraction(1105, 2), "Observation value")
    for x, y, z in itertools.product(range(2), repeat=3):
        require((x*y+((x+y) % 2)*z) % 2 == (y*z+x*((y+z) % 2)) % 2, "Cocycle identity")
    return {g: len(s) for g, s in results.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("receipt", nargs="?", type=Path)
    parser.add_argument("--audit-only", action="store_true")
    args = parser.parse_args()
    directory = Path(__file__).resolve().parent
    expected = json.loads((directory / "EXPECTED.txt").read_bytes())
    results = audit(directory, expected)
    if not args.audit_only:
        path = args.receipt or directory / "input.receipt.json"
        receipt = json.loads(path.read_bytes())
        compare(expected["receipt_fields"], receipt)
        cover = receipt["tasks"]["twisted_section"]["dual"]
        require(type(cover) is list and len(cover) > 0, "Twisted homomorphism requires a nonempty dual cover")
        require(cover == sorted(set(cover)) and all(type(i) is int and 0 <= i < 11 for i in cover), "Malformed twisted dual indices")
    print(json.dumps({"independent_arithmetic_verified": 1, "receipt_compared": int(not args.audit_only),
                      "section_solution_counts": results}, sort_keys=True))


if __name__ == "__main__":
    main()
