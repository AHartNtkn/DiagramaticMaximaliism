"""Finite, exhaustive synthesis of affine scenes for quadratic equations.

There are no source-name branches and no source-to-picture templates.  The
measurement polynomial is obtained from invariants.discover.  Candidate point
coordinates are exhaustively generated from one coefficient/support budget.
Polynomial effects are quotiented before additive reader search.
"""
from __future__ import annotations

import argparse
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
import re
from math import gcd, lcm
from pathlib import Path

from invariants import discover


def constant_value(text):
    if not isinstance(text, str) or re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", text.strip()) is None:
        raise ValueError("Use an integer-or-fraction string for each constant")
    parts = text.strip().split("/")
    denominator = int(parts[1]) if len(parts) == 2 else 1
    if denominator == 0:
        raise ValueError("A constant has a zero denominator")
    return Fraction(int(parts[0]), denominator)


def source_degree(expr, dimension):
    if not isinstance(expr, list) or not expr:
        raise ValueError("An expression must be a nonempty tagged list")
    op = expr[0]
    if op == "const" and len(expr) == 2:
        constant_value(expr[1])
        return 0
    if op == "var" and len(expr) == 2:
        if type(expr[1]) is not int or not 0 <= expr[1] < dimension:
            raise ValueError("Invalid variable index")
        return 1
    if op == "neg" and len(expr) == 2:
        return source_degree(expr[1], dimension)
    if op in ("add", "sub", "mul") and len(expr) == 3:
        a, b = (source_degree(t, dimension) for t in expr[1:])
        degree = a + b if op == "mul" else max(a, b)
        if degree > 2:
            raise ValueError("Source syntactic degree exceeds two")
        return degree
    raise ValueError("Unknown expression constructor or wrong arity")


def _expanded(expr, d):
    zero = (0,) * d
    op = expr[0]
    if op == "const":
        value = constant_value(expr[1])
        return {zero: value} if value else {}
    if op == "var":
        powers = [0] * d
        powers[expr[1]] = 1
        return {tuple(powers): Fraction(1)}
    if op == "neg":
        return {p: -v for p, v in _expanded(expr[1], d).items()}
    left, right = (_expanded(t, d) for t in expr[1:])
    result = {}
    if op == "mul":
        for p, a in left.items():
            for q, b in right.items():
                power = tuple(i + j for i, j in zip(p, q))
                result[power] = result.get(power, Fraction(0)) + a * b
    else:
        result = dict(left)
        for p, b in right.items():
            result[p] = result.get(p, Fraction(0)) + (b if op == "add" else -b)
    return {p: v for p, v in result.items() if v}


def monomial_pairs(d):
    # x_0 is the constant 1.  All homogeneous degree-two monomials occur once.
    return ([(i, j) for i in range(1, d + 1) for j in range(i, d + 1)]
            + [(0, i) for i in range(1, d + 1)] + [(0, 0)])


def normalise(source):
    if not isinstance(source, dict) or not isinstance(source.get("name"), str):
        raise ValueError("Source name must be a string; it is otherwise ignored")
    names = source.get("variables")
    if not isinstance(names, list) or not all(isinstance(n, str) for n in names):
        raise ValueError("variables must be a list of strings")
    if len(set(names)) != len(names):
        raise ValueError("Variable labels must be distinct")
    d = len(names)
    source_degree(source.get("expr"), d)
    expanded = _expanded(source["expr"], d)
    coefficients = []
    for i, j in monomial_pairs(d):
        powers = [0] * d
        for index in (i, j):
            if index:
                powers[index - 1] += 1
        coefficients.append(expanded.get(tuple(powers), Fraction(0)))
    denominator = 1
    for c in coefficients:
        denominator = lcm(denominator, c.denominator)
    integers = [int(c * denominator) for c in coefficients]
    divisor = 0
    for c in integers:
        divisor = gcd(divisor, abs(c))
    if not divisor:
        return d, tuple(integers), Fraction(1)
    first = next(c for c in integers if c)
    signed_divisor = divisor if first > 0 else -divisor
    return (d, tuple(c // signed_divisor for c in integers),
            Fraction(signed_divisor, denominator))


def support(form):
    return sum(c != 0 for c in form)


def affine_forms(d, bound):
    h = d + 1
    forms = [(0,) * h]
    nonzero = tuple(range(1, bound + 1)) + tuple(range(-1, -bound - 1, -1))
    for count in range(1, min(2, h) + 1):
        for indices in combinations(range(h), count):
            for coefficients in product(nonzero, repeat=count):
                form = [0] * h
                for i, c in zip(indices, coefficients):
                    form[i] = c
                forms.append(tuple(form))
    return forms


def _forms_cost(forms):
    sizes = [support(a) for a in forms]
    return (max(sizes, default=0), sum(sizes),
            sum(abs(c) for a in forms for c in a),
            sum(c < 0 for a in forms for c in a),
            tuple(tuple(-c for c in a) for a in forms))


def _product_polynomial(a, b, pairs):
    return tuple(a[i] * b[j] + (a[j] * b[i] if i != j else 0)
                 for i, j in pairs)


@lru_cache(maxsize=None)
def build_catalogue(d, bound):
    invariant_result = discover(2)
    if invariant_result["nullity"] != 1:
        raise ArithmeticError("The declared substrate did not produce one basic measurement")
    measurement = invariant_result["basis"][0]

    # Generic optimization for a polynomial whose quadratic monomials use
    # disjoint scalar slots: enumerate distinct products, not duplicate factors.
    # This examines the DERIVED polynomial, never the source equation/name.
    term_slots, term_coefficients = [], []
    used_slots = []
    for term in measurement:
        slots = [i for i, p in enumerate(term["powers"]) for _ in range(p)]
        coefficient = Fraction(term["coefficient"])
        if len(slots) != 2 or slots[0] == slots[1] or coefficient.denominator != 1:
            raise ArithmeticError("Derived measurement is outside the implemented product optimizer")
        term_slots.append(slots)
        term_coefficients.append(int(coefficient))
        used_slots += slots
    if sorted(used_slots) != list(range(4)):
        raise ArithmeticError("Derived quadratic monomials do not partition the scalar slots")

    forms = affine_forms(d, bound)
    pairs = monomial_pairs(d)
    products = {}
    for a in forms:
        for b in forms:
            p = _product_polynomial(a, b, pairs)
            old = products.get(p)
            if old is None or _forms_cost((a, b)) < _forms_cost(old):
                products[p] = (a, b)

    catalogue = {}
    product_items = list(products.items())
    assignments_examined = 0
    for chosen in product(product_items, repeat=len(term_slots)):
        assignments_examined += 1
        coefficients = tuple(sum(weight * choice[0][i]
                                 for weight, choice in zip(term_coefficients, chosen))
                             for i in range(len(pairs)))
        if not any(coefficients):
            continue
        coordinates = [None] * 4
        for slots, (_, factors) in zip(term_slots, chosen):
            for slot, factor in zip(slots, factors):
                coordinates[slot] = factor
        triangle = tuple(coordinates)
        old = catalogue.get(coefficients)
        if old is None or _forms_cost(triangle) < _forms_cost(old):
            catalogue[coefficients] = triangle
    ordered = tuple(sorted(catalogue, key=lambda p: (_forms_cost(catalogue[p]), p)))
    stats = {
        "affine_forms": len(forms), "distinct_products": len(products),
        "raw_scalar_assignments": len(forms) ** 4,
        "product_assignments_examined": assignments_examined,
        "distinct_nonzero_measurement_polynomials": len(catalogue),
    }
    return catalogue, ordered, stats, invariant_result


def _expression_cost(polynomials, catalogue):
    triangles = [catalogue[p] for p in polynomials]
    return _forms_cost(tuple(a for t in triangles for a in t))


def search_sum(target, catalogue, ordered, maximum_terms):
    if not any(target):
        return [], [{"terms": 0, "found": True}]
    indices = {p: i for i, p in enumerate(ordered)}
    trace = []

    def solve(count, remainder, lower_index):
        if count == 1:
            index = indices.get(remainder)
            return [remainder] if index is not None and index >= lower_index else None
        if count == 2:
            best = None
            best_cost = None
            for index in range(lower_index, len(ordered)):
                p = ordered[index]
                rest = tuple(a - b for a, b in zip(remainder, p))
                j = indices.get(rest)
                if j is not None and j >= index:
                    candidate = [p, rest]
                    cost = _expression_cost(candidate, catalogue)
                    if best is None or cost < best_cost:
                        best, best_cost = candidate, cost
            return best
        for index in range(lower_index, len(ordered)):
            p = ordered[index]
            rest = tuple(a - b for a, b in zip(remainder, p))
            answer = solve(count - 1, rest, index)
            if answer is not None:
                return [p] + answer
        return None

    for count in range(1, maximum_terms + 1):
        answer = solve(count, target, 0)
        trace.append({"terms": count, "found": answer is not None})
        if answer is not None:
            return answer, trace
    raise ArithmeticError("Coverage bound failed: the source monomials should be realizable")


def synthesize(source, coefficient_bound=1):
    dimension, target, scale = normalise(source)
    if type(coefficient_bound) is not int or coefficient_bound < 1:
        raise ValueError("coefficient_bound must be a positive integer")
    bound = coefficient_bound
    catalogue, ordered, statistics, measurement = build_catalogue(dimension, bound)
    maximum_terms = sum((abs(c) + bound - 1) // bound for c in target)
    expression, trace = search_sum(target, catalogue, ordered, maximum_terms)
    triangles = []
    for p in expression:
        a, b, c, d = catalogue[p]
        triangles.append({"u": [list(a), list(b)], "v": [list(c), list(d)]})
    return {
        "format": "quadratic-spatial-warrant/1", "source": source,
        "source_scale": str(scale), "dimension": dimension,
        "canonical_pairs": [list(p) for p in monomial_pairs(dimension)],
        "canonical_coefficients": list(target),
        "coefficient_bound": bound, "coordinate_support_bound": 2,
        "derived_measurement": measurement,
        "catalogue": statistics, "search_trace": trace,
        "measurement_count": len(triangles), "triangles": triangles,
        "reader": {"operation": "equals_zero", "argument": {
            "operation": "sum", "measurements": list(range(len(triangles)))}}
    }


def affine_text(form, names):
    pieces = []
    for i, coefficient in enumerate(form):
        if not coefficient:
            continue
        variable = "1" if i == 0 else names[i - 1]
        magnitude = abs(coefficient)
        term = str(magnitude) if i == 0 else (variable if magnitude == 1 else f"{magnitude}*{variable}")
        pieces.append((coefficient < 0, term))
    if not pieces:
        return "0"
    first_negative, first = pieces[0]
    return ("-" if first_negative else "") + first + "".join(
        (" - " if negative else " + ") + text for negative, text in pieces[1:])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--coordinate-bound", type=int, default=1)
    args = parser.parse_args()
    try:
        certificate = synthesize(json.loads(args.source.read_text()), args.coordinate_bound)
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + "\n")
    content = json.dumps(certificate, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content)
    else:
        print(content, end="")
