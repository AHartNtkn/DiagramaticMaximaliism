#!/usr/bin/env python3
"""Standalone standard-library checker for exact SOS/SONC nonmembership.

python3 -I obstruction_checker.py certificate.json [--problem raw_problem.json]
Single certificates and q70.obstruction_bundle.v1 bundles are accepted. Exit 0
means every claim was checked; exit 1 means rejection. No sibling imports.
"""

import argparse
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from math import comb
from pathlib import Path
import re
import sys


SCHEMA = "q70.obstruction.v1"
BUNDLE_SCHEMA = "q70.obstruction_bundle.v1"
MAX_BYTES = 4194304
MAX_NVARS = 4
MAX_TERMS = 64
MAX_EXPONENT = 24
MAX_DEGREE = 24
MAX_BASIS = 24
MAX_INPUT_BITS = 1024
MAX_BITS = 8192
MAX_OPERATIONS = 2000000
MAX_CANDIDATES = 10000
MAX_CONVEX_TESTS = 200000
MAX_ZEROS = 16
_RATIONAL = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z")


def _need(condition, message):
    if not condition:
        raise ValueError(message)


def _record(value, fields, name):
    _need(type(value) is dict and set(value) == set(fields), name + " has an invalid record schema")


def _array(value, maximum, name):
    _need(type(value) is list and len(value) <= maximum, name + " must be a bounded array")
    return value


def _q(value):
    _need(type(value) is str and 0 < len(value) <= 1024 and _RATIONAL.fullmatch(value) is not None,
          "expected a bounded canonical rational string")
    result = Fraction(value)
    _need(str(result) == value, "rational string is not canonical and reduced")
    _need(result.numerator.bit_length() <= MAX_INPUT_BITS and
          result.denominator.bit_length() <= MAX_INPUT_BITS, "input rational bit limit exceeded")
    return result


def _exp(value, nvars):
    _need(type(value) is list and len(value) == nvars, "wrong exponent dimension")
    _need(all(type(e) is int and 0 <= e <= MAX_EXPONENT for e in value), "invalid exponent")
    _need(sum(value) <= MAX_DEGREE, "degree resource limit exceeded")
    return tuple(value)


def _problem(value):
    _record(value, {"nvars", "domain", "terms"}, "problem")
    nvars = value["nvars"]
    _need(type(nvars) is int and 1 <= nvars <= MAX_NVARS, "variable resource limit exceeded")
    _need(type(value["domain"]) is str and value["domain"] == "R",
          "these nonmembership certificates require the real domain")
    polynomial = {}
    for term in _array(value["terms"], MAX_TERMS, "terms"):
        _need(type(term) is list and len(term) == 2, "malformed polynomial term")
        exponent, coefficient = _exp(term[0], nvars), _q(term[1])
        _need(exponent not in polynomial and coefficient != 0,
              "duplicate exponent or zero coefficient in problem")
        polynomial[exponent] = coefficient
    return nvars, polynomial


class _Budget:
    def __init__(self):
        self.operations = 0
        self.convex_tests = 0

    def tick(self):
        self.operations += 1
        _need(self.operations <= MAX_OPERATIONS, "exact arithmetic operation limit exceeded")

    def checked(self, value):
        _need(value.numerator.bit_length() <= MAX_BITS and value.denominator.bit_length() <= MAX_BITS,
              "intermediate rational bit limit exceeded")
        return value

    def add(self, a, b):
        self.tick()
        return self.checked(a + b)

    def mul(self, a, b):
        self.tick()
        return self.checked(a * b)

    def div(self, a, b):
        self.tick()
        _need(b != 0, "unexpected zero pivot")
        return self.checked(a / b)

    def power(self, a, exponent):
        self.tick()
        for integer in (abs(a.numerator), a.denominator):
            _need(integer <= 1 or integer.bit_length() * exponent <= MAX_BITS,
                  "power bit limit exceeded")
        return self.checked(a ** exponent)


def _monomial(exponent, point, budget):
    result = Fraction(1)
    for power, coordinate in zip(exponent, point):
        result = budget.mul(result, budget.power(coordinate, power))
    return result


def _evaluate(polynomial, point, budget):
    total = Fraction(0)
    for exponent, coefficient in polynomial.items():
        total = budget.add(total, budget.mul(coefficient, _monomial(exponent, point, budget)))
    return total


def _simplex_membership(vertices, point, budget):
    """Unique nonnegative affine weights in an independent candidate simplex."""
    budget.convex_tests += 1
    _need(budget.convex_tests <= MAX_CONVEX_TESTS, "convex membership test limit exceeded")
    columns = len(vertices)
    rows = [[Fraction(1)] * columns + [Fraction(1)]]
    rows.extend([[Fraction(vertex[k]) for vertex in vertices] + [Fraction(point[k])]
                 for k in range(len(point))])
    pivot_row = 0
    for column in range(columns):
        pivot = next((r for r in range(pivot_row, len(rows)) if rows[r][column]), None)
        if pivot is None:
            return False
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        divisor = rows[pivot_row][column]
        rows[pivot_row] = [budget.div(entry, divisor) for entry in rows[pivot_row]]
        for r in range(len(rows)):
            if r == pivot_row:
                continue
            factor = rows[r][column]
            if factor:
                rows[r] = [budget.add(a, -budget.mul(factor, b))
                           for a, b in zip(rows[r], rows[pivot_row])]
        pivot_row += 1
    if any(all(entry == 0 for entry in row[:-1]) and row[-1] != 0 for row in rows):
        return False
    return all(rows[column][-1] >= 0 for column in range(columns))


def _half_newton_basis(polynomial, nvars, budget):
    _need(polynomial, "the zero polynomial has no nonmembership obstruction here")
    support = sorted(polynomial)
    ranges = [range((min(alpha[k] for alpha in support) + 1) // 2,
                    max(alpha[k] for alpha in support) // 2 + 1) for k in range(nvars)]
    candidates = 1
    for interval in ranges:
        candidates *= len(interval)
    _need(candidates <= MAX_CANDIDATES, "half-Newton lattice enumeration limit exceeded")
    simplex_count = sum(comb(len(support), k) for k in range(2, min(nvars + 1, len(support)) + 1))
    _need(simplex_count <= MAX_CONVEX_TESTS, "simplex enumeration limit exceeded")
    simplices = [vertices for size in range(2, min(nvars + 1, len(support)) + 1)
                 for vertices in combinations(support, size)]
    result = []
    for candidate in product(*ranges):
        doubled = tuple(2 * exponent for exponent in candidate)
        member = doubled in polynomial
        if not member:
            member = any(_simplex_membership(simplex, doubled, budget) for simplex in simplices)
        if member:
            result.append(candidate)
            _need(len(result) <= MAX_BASIS, "half-Newton basis size limit exceeded")
    return result


def _gram_equations(polynomial, basis, flips, zeros, budget):
    size = len(basis)
    variables = [(i, j) for i in range(size) for j in range(i, size)]
    indices = {pair: index for index, pair in enumerate(variables)}
    coefficient_rows = {}
    for index, (i, j) in enumerate(variables):
        exponent = tuple(a + b for a, b in zip(basis[i], basis[j]))
        coefficient_rows.setdefault(exponent, {})[index] = Fraction(1 if i == j else 2)
    equations = []
    for exponent in sorted(set(coefficient_rows) | set(polynomial)):
        equations.append((coefficient_rows.get(exponent, {}), polynomial.get(exponent, Fraction(0)),
                          {"type": "coefficient", "exponent": list(exponent)}))
    for index, (i, j) in enumerate(variables):
        if any((basis[i][coordinate] + basis[j][coordinate]) % 2 for coordinate in flips):
            equations.append(({index: Fraction(1)}, Fraction(0),
                              {"type": "sign_average", "entry": [i, j]}))
    for zero_index, point in enumerate(zeros):
        vector = [_monomial(exponent, point, budget) for exponent in basis]
        for i in range(size):
            coefficients = {indices[(min(i, j), max(i, j))]: vector[j]
                            for j in range(size) if vector[j]}
            equations.append((coefficients, Fraction(0),
                              {"type": "zero_kernel", "point_index": zero_index, "row": i}))
    return variables, equations


def _subtract_sparse(target, factor, source, budget):
    result = dict(target)
    for index, value in source.items():
        difference = budget.add(result.get(index, Fraction(0)), -budget.mul(factor, value))
        if difference:
            result[index] = difference
        else:
            result.pop(index, None)
    return result


def _rref_with_witness(equations, nvariables, budget):
    rows = [[dict(coefficients), right, {index: Fraction(1)}]
            for index, (coefficients, right, _) in enumerate(equations)]
    pivot_row = 0
    for column in range(nvariables):
        pivot = next((r for r in range(pivot_row, len(rows)) if rows[r][0].get(column)), None)
        if pivot is None:
            continue
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        coefficients, right, witness = rows[pivot_row]
        divisor = coefficients[column]
        rows[pivot_row] = [
            {index: budget.div(value, divisor) for index, value in coefficients.items()},
            budget.div(right, divisor),
            {index: budget.div(value, divisor) for index, value in witness.items()}]
        for r in range(len(rows)):
            if r == pivot_row:
                continue
            factor = rows[r][0].get(column)
            if factor:
                rows[r] = [
                    _subtract_sparse(rows[r][0], factor, rows[pivot_row][0], budget),
                    budget.add(rows[r][1], -budget.mul(factor, rows[pivot_row][1])),
                    _subtract_sparse(rows[r][2], factor, rows[pivot_row][2], budget)]
        pivot_row += 1
        if pivot_row == len(rows):
            break
    return rows


def _sparse_json(entries):
    return [[index, str(value)] for index, value in sorted(entries.items()) if value]


def _nonsos(certificate, nvars, polynomial, budget):
    _record(certificate, {"half_newton_basis", "sign_flips", "zeros"}, "non-SOS certificate")
    supplied = [_exp(exponent, nvars) for exponent in
                _array(certificate["half_newton_basis"], MAX_BASIS, "half-Newton basis")]
    _need(len(supplied) == len(set(supplied)), "duplicate half-Newton basis exponent")
    basis = _half_newton_basis(polynomial, nvars, budget)
    _need(sorted(supplied) == basis, "supplied half-Newton basis is not complete and exact")
    flips = _array(certificate["sign_flips"], nvars, "sign flips")
    _need(all(type(coordinate) is int and 0 <= coordinate < nvars for coordinate in flips),
          "invalid sign-flip coordinate")
    _need(len(flips) == len(set(flips)), "duplicate sign-flip coordinate")
    _need(all(all(exponent[coordinate] % 2 == 0 for exponent in polynomial) for coordinate in flips),
          "polynomial is not invariant under a requested sign flip")
    zeros = []
    for encoded in _array(certificate["zeros"], MAX_ZEROS, "zeros"):
        _need(type(encoded) is list and len(encoded) == nvars, "zero point dimension mismatch")
        point = [_q(value) for value in encoded]
        _need(_evaluate(polynomial, point, budget) == 0, "supplied zero is not a zero of the polynomial")
        zeros.append(point)
    variables, equations = _gram_equations(polynomial, basis, flips, zeros, budget)
    rows = _rref_with_witness(equations, len(variables), budget)
    obstruction = None
    for coefficients, right, witness in rows:
        if not coefficients and right:
            obstruction = {"type": "linear_inconsistency", "right": str(right),
                           "linear_witness": _sparse_json(witness)}
            break
    if obstruction is None:
        for coefficients, right, witness in rows:
            if len(coefficients) == 1:
                column, coefficient = next(iter(coefficients.items()))
                i, j = variables[column]
                if i == j and right / coefficient < 0:
                    obstruction = {"type": "negative_diagonal", "entry": [i, i],
                                   "exponent": list(basis[i]), "value": str(right / coefficient),
                                   "linear_witness": _sparse_json(witness)}
                    break
    _need(obstruction is not None, "linear/PSD consequences did not establish Gram infeasibility")
    return {"basis_size": len(basis), "half_newton_basis": [list(exponent) for exponent in basis],
            "kernel_points": len(zeros), "sign_flips": flips,
            "gram_variables": [list(pair) for pair in variables],
            "gram_equations": [{"left": _sparse_json(coefficients), "right": str(right), "source": source}
                               for coefficients, right, source in equations],
            "obstruction": obstruction}


def _nonsonc_quadratic(certificate, nvars, polynomial, budget):
    _record(certificate, {"diagonal_weights", "cross_weights"}, "non-SONC quadratic certificate")
    _need(polynomial and all(sum(exponent) == 2 for exponent in polynomial),
          "quadratic separating functional requires a nonzero homogeneous quadratic")
    encoded_diagonal = _array(certificate["diagonal_weights"], nvars, "diagonal weights")
    _need(len(encoded_diagonal) == nvars, "diagonal functional dimension mismatch")
    diagonal = [_q(value) for value in encoded_diagonal]
    _need(all(value >= 0 for value in diagonal), "negative dual diagonal weight")
    pairs = {(i, j) for i in range(nvars) for j in range(i + 1, nvars)}
    cross = {}
    for term in _array(certificate["cross_weights"], len(pairs), "cross weights"):
        _need(type(term) is list and len(term) == 2, "malformed cross functional entry")
        pair = term[0]
        _need(type(pair) is list and len(pair) == 2 and all(type(i) is int for i in pair),
              "invalid cross functional indices")
        pair = tuple(pair)
        _need(pair in pairs and pair not in cross, "invalid or duplicate cross functional pair")
        cross[pair] = _q(term[1])
    _need(set(cross) == pairs, "cross functional must specify every unordered pair")
    for (i, j), value in cross.items():
        _need(budget.mul(value, value) <= budget.mul(diagonal[i], diagonal[j]),
              "quadratic functional is not nonnegative on every real circuit")
    functional = Fraction(0)
    for exponent, coefficient in polynomial.items():
        support = [index for index, power in enumerate(exponent) if power]
        if len(support) == 1:
            weight = diagonal[support[0]]
        else:
            _need(len(support) == 2 and all(exponent[index] == 1 for index in support),
                  "malformed quadratic exponent")
            weight = cross[tuple(support)]
        functional = budget.add(functional, budget.mul(weight, coefficient))
    _need(functional < 0, "functional does not strictly separate the target polynomial")
    return {"functional_value": str(functional), "functional_nonnegative_on": "all_real_quadratic_sonc"}


def check_document(document, expected_problem=None):
    """Check one nonmembership claim; ValueError means no certified exclusion."""
    _record(document, {"schema", "problem", "kind", "certificate"}, "obstruction document")
    _need(type(document["schema"]) is str and document["schema"] == SCHEMA, "unknown obstruction schema")
    nvars, polynomial = _problem(document["problem"])
    if expected_problem is not None:
        _need((nvars, polynomial) == _problem(expected_problem), "obstruction is bound to a different input")
    kind = document["kind"]
    _need(type(kind) is str and kind in {"not_sos", "not_sonc_quadratic"}, "unknown obstruction kind")
    canonical_problem = {"nvars": nvars, "domain": "R",
                         "terms": [[list(exponent), str(coefficient)]
                                   for exponent, coefficient in sorted(polynomial.items())]}
    fingerprint = hashlib.sha256(json.dumps(canonical_problem, sort_keys=True,
                                            separators=(",", ":")).encode("utf-8")).hexdigest()
    budget = _Budget()
    details = (_nonsos(document["certificate"], nvars, polynomial, budget) if kind == "not_sos"
               else _nonsonc_quadratic(document["certificate"], nvars, polynomial, budget))
    return {"schema": SCHEMA, "verified": True, "kind": kind, "problem_sha256": fingerprint,
            **details}


def check_bundle(document, expected_problems=None):
    _record(document, {"schema", "documents"}, "obstruction bundle")
    _need(document["schema"] == BUNDLE_SCHEMA, "unknown bundle schema")
    documents = _array(document["documents"], 32, "bundle documents")
    _need(documents, "empty obstruction bundle")
    if expected_problems is None:
        expected_problems = [None] * len(documents)
    else:
        _need(type(expected_problems) is list and len(expected_problems) == len(documents),
              "bundle binding requires an equally sized array of raw problems")
    results = [check_document(claim, expected) for claim, expected in zip(documents, expected_problems)]
    return {"schema": BUNDLE_SCHEMA, "verified": True, "results": results}


validate = check_document


def _unique(pairs):
    result = {}
    for key, value in pairs:
        _need(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def _bad_number(value):
    raise ValueError("floating-point and nonfinite JSON numbers are forbidden")


def _integer(value):
    _need(len(value) <= 20, "JSON integer resource limit exceeded")
    return int(value)


def _load(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_BYTES + 1)
    _need(len(data) <= MAX_BYTES, "JSON file resource limit exceeded")
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                      parse_float=_bad_number, parse_constant=_bad_number, parse_int=_integer)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate")
    parser.add_argument("--problem")
    args = parser.parse_args(argv)
    try:
        document = _load(args.certificate)
        expected = _load(args.problem) if args.problem else None
        if type(document) is dict and document.get("schema") == BUNDLE_SCHEMA:
            result = check_bundle(document, expected)
        else:
            result = check_document(document, expected)
    except (ValueError, OSError, UnicodeError, RecursionError, OverflowError) as error:
        print(json.dumps({"verified": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
