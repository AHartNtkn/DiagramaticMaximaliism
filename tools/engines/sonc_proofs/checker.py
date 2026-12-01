#!/usr/bin/env python3
"""Standalone exact checker for q70.v1; imports only the Python standard library.

Usage: python3 -I checker.py certificate.json [--problem raw_problem.json]
Exit 0: checked proof or counterexample. Exit 1: rejection. Exit 2: valid unknown.
No synthesizer code or certificate-supplied equality claim is trusted.
"""

import argparse
from fractions import Fraction
import hashlib
import json
from math import gcd
from pathlib import Path
import re
import sys


SCHEMA = "q70.v1"
MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_NVARS = 16
MAX_TERMS = 4096
MAX_DERIVED_TERMS = 16384
MAX_EXPONENT = 256
MAX_TOTAL_DEGREE = 512
MAX_RATIONAL_TEXT = 2048
MAX_INPUT_BITS = 4096
MAX_INTERMEDIATE_BITS = 65536
MAX_CIRCUITS = 256
MAX_SQUARES = 256
MAX_POWER = 65536
MAX_OPERATIONS = 1000000
_RATIONAL_PATTERN = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z")
_STATUSES = {"proved_sonc", "proved_sos", "proved_rational_sos", "counterexample", "unknown"}


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _record(value, fields, where):
    _require(type(value) is dict, where + " must be a JSON object")
    _require(set(value) == set(fields), where + " has missing or unexpected keys")
    return value


def _sequence(value, maximum, where):
    _require(type(value) is list, where + " must be a JSON array")
    _require(len(value) <= maximum, where + " exceeds the item resource limit")
    return value


def _rational(value, where):
    _require(type(value) is str, where + " must be a canonical rational string")
    _require(0 < len(value) <= MAX_RATIONAL_TEXT, where + " exceeds the rational text resource limit")
    _require(_RATIONAL_PATTERN.fullmatch(value) is not None, where + " is not a rational string")
    result = Fraction(value)
    _require(result.numerator.bit_length() <= MAX_INPUT_BITS and
             result.denominator.bit_length() <= MAX_INPUT_BITS,
             where + " exceeds the rational bit resource limit")
    _require(str(result) == value, where + " is not reduced canonical rational notation")
    return result


def _exponent(value, nvars, where):
    _require(type(value) is list and len(value) == nvars, where + " has the wrong exponent dimension")
    _require(all(type(e) is int and 0 <= e <= MAX_EXPONENT for e in value),
             where + " must use bounded nonnegative integer exponents")
    _require(sum(value) <= MAX_TOTAL_DEGREE, where + " exceeds the total degree resource limit")
    return tuple(value)


def _polynomial(terms, nvars, where):
    result = {}
    for index, term in enumerate(_sequence(terms, MAX_TERMS, where)):
        at = where + " term " + str(index)
        _require(type(term) is list and len(term) == 2, at + " must be [exponent, coefficient]")
        exponent = _exponent(term[0], nvars, at)
        coefficient = _rational(term[1], at)
        _require(coefficient != 0, at + " has a zero coefficient")
        _require(exponent not in result, at + " duplicates an exponent")
        result[exponent] = coefficient
    return result


def _problem(value):
    _record(value, {"nvars", "domain", "terms"}, "problem")
    nvars = value["nvars"]
    _require(type(nvars) is int and 1 <= nvars <= MAX_NVARS,
             "nvars must be an integer between 1 and " + str(MAX_NVARS))
    domain = value["domain"]
    _require(type(domain) is str and domain in {"R", "nonnegative"}, "unknown domain")
    return nvars, domain, _polynomial(value["terms"], nvars, "problem terms")


class _Budget:
    def __init__(self):
        self.operations = 0

    def tick(self, count=1):
        self.operations += count
        _require(self.operations <= MAX_OPERATIONS, "arithmetic operation resource limit exceeded")

    def check(self, value):
        _require(value.numerator.bit_length() <= MAX_INTERMEDIATE_BITS and
                 value.denominator.bit_length() <= MAX_INTERMEDIATE_BITS,
                 "intermediate rational bit resource limit exceeded")
        return value


def _addq(left, right, budget):
    budget.tick()
    return budget.check(left + right)


def _mulq(left, right, budget):
    budget.tick()
    return budget.check(left * right)


def _divq(left, right, budget):
    budget.tick()
    _require(right != 0, "division by zero in certificate arithmetic")
    return budget.check(left / right)


def _powq(base, exponent, budget):
    _require(type(exponent) is int and exponent >= 0, "invalid arithmetic exponent")
    for integer in (abs(base.numerator), base.denominator):
        estimate = integer.bit_length() * exponent if integer > 1 else 0
        _require(estimate <= MAX_INTERMEDIATE_BITS, "power bit resource limit exceeded")
    budget.tick(max(1, exponent.bit_length()))
    return budget.check(base ** exponent)


def _add_term(poly, exponent, coefficient, budget):
    value = _addq(poly.get(exponent, Fraction(0)), coefficient, budget)
    if value:
        poly[exponent] = value
    else:
        poly.pop(exponent, None)
    _require(len(poly) <= MAX_DERIVED_TERMS, "derived polynomial term resource limit exceeded")


def _poly_add(target, source, budget, scale=Fraction(1)):
    for exponent, coefficient in source.items():
        _add_term(target, exponent, _mulq(scale, coefficient, budget), budget)


def _poly_multiply(left, right, budget):
    _require(budget.operations + 2 * len(left) * len(right) <= MAX_OPERATIONS,
             "polynomial multiplication operation resource limit exceeded")
    result = {}
    for alpha, a in left.items():
        for beta, b in right.items():
            exponent = tuple(x + y for x, y in zip(alpha, beta))
            _add_term(result, exponent, _mulq(a, b, budget), budget)
    return result


def _evaluate(poly, point, budget):
    value = Fraction(0)
    for exponent, coefficient in poly.items():
        term = coefficient
        for coordinate, power in zip(point, exponent):
            term = _mulq(term, _powq(coordinate, power, budget), budget)
        value = _addq(value, term, budget)
    return value


def _rank(matrix, budget):
    rows = [[Fraction(entry) for entry in row] for row in matrix]
    if not rows:
        return 0
    pivot_row = 0
    for column in range(len(rows[0])):
        pivot = next((i for i in range(pivot_row, len(rows)) if rows[i][column]), None)
        if pivot is None:
            continue
        rows[pivot_row], rows[pivot] = rows[pivot], rows[pivot_row]
        divisor = rows[pivot_row][column]
        rows[pivot_row] = [_divq(x, divisor, budget) for x in rows[pivot_row]]
        for i in range(pivot_row + 1, len(rows)):
            factor = rows[i][column]
            if factor:
                rows[i] = [_addq(x, -_mulq(factor, y, budget), budget)
                           for x, y in zip(rows[i], rows[pivot_row])]
        pivot_row += 1
        if pivot_row == len(rows):
            break
    return pivot_row


def _integer_text(value):
    """Bounded decimal output without changing Python's process-wide digit cap."""
    if abs(value).bit_length() <= 12000:
        return str(value)
    sign = "-" if value < 0 else ""
    value = abs(value)
    chunks = []
    while value:
        value, remainder = divmod(value, 1000000000)
        chunks.append(remainder)
    return sign + str(chunks[-1]) + "".join(str(chunk).zfill(9) for chunk in reversed(chunks[:-1]))


def _rational_text(value):
    numerator = _integer_text(value.numerator)
    return numerator if value.denominator == 1 else numerator + "/" + _integer_text(value.denominator)


def _terms(poly):
    return [[list(exponent), _rational_text(coefficient)]
            for exponent, coefficient in sorted(poly.items())]


def _constraint(kind, poly):
    return {"kind": kind, "terms": _terms(poly)}


def _obvious_impossibility(formula):
    if "all" in formula:
        return any(_obvious_impossibility(part) for part in formula["all"])
    if "any" in formula:
        return all(_obvious_impossibility(part) for part in formula["any"])
    terms = formula["terms"]
    if any(any(exponent) for exponent, _ in terms):
        return False
    constant = Fraction(terms[0][1]) if terms else Fraction(0)
    if formula["kind"] == "polynomial_zero":
        return constant != 0
    if formula["kind"] == "polynomial_nonzero":
        return constant == 0
    if formula["kind"] == "polynomial_nonpositive":
        return constant > 0
    raise ValueError("unrecognized internally generated equality constraint")


def _equality(domain, formula):
    return {"domain": domain, "formula": formula,
            "definitely_empty": _obvious_impossibility(formula)}


def _check_sonc(certificate, nvars, domain, target, budget):
    _record(certificate, {"circuits", "remainder"}, "SONC certificate")
    circuits = _sequence(certificate["circuits"], MAX_CIRCUITS, "circuits")
    total = {}
    constraints = []
    circuit_checks = []
    for number, circuit in enumerate(circuits):
        at = "circuit " + str(number)
        _record(circuit, {"outer", "inner"}, at)
        outer = _sequence(circuit["outer"], nvars + 1, at + " outer terms")
        _require(len(outer) >= 2, at + " requires at least two outer exponents")
        exponents, coefficients, weights = [], [], []
        for term in outer:
            _record(term, {"exp", "coeff", "weight"}, at + " outer term")
            alpha = _exponent(term["exp"], nvars, at + " outer exponent")
            coefficient = _rational(term["coeff"], at + " outer coefficient")
            weight = _rational(term["weight"], at + " weight")
            _require(coefficient > 0 and weight > 0, at + " requires positive coefficients and weights")
            _require(domain != "R" or all(e % 2 == 0 for e in alpha),
                     at + " outer exponents must be even on R")
            _require(alpha not in exponents, at + " repeats an outer exponent")
            exponents.append(alpha)
            coefficients.append(coefficient)
            weights.append(weight)
        _record(circuit["inner"], {"exp", "coeff"}, at + " inner term")
        beta = _exponent(circuit["inner"]["exp"], nvars, at + " inner exponent")
        tail = _rational(circuit["inner"]["coeff"], at + " inner coefficient")
        _require(tail != 0, at + " inner coefficient must be nonzero")
        _require(tail < 0 or (domain == "R" and any(e % 2 for e in beta)),
                 at + " benign nonnegative inner terms must be encoded as remainder")
        weight_sum = Fraction(0)
        for weight in weights:
            weight_sum = _addq(weight_sum, weight, budget)
        _require(weight_sum == 1, at + " weights do not sum to one")
        difference_rows = [[a - b for a, b in zip(alpha, exponents[0])]
                           for alpha in exponents[1:]]
        _require(_rank(difference_rows, budget) == len(exponents) - 1,
                 at + " outer exponents are affinely dependent")
        for coordinate in range(nvars):
            barycenter = Fraction(0)
            for alpha, weight in zip(exponents, weights):
                barycenter = _addq(barycenter, _mulq(weight, alpha[coordinate], budget), budget)
            _require(barycenter == beta[coordinate], at + " has a false barycenter")
        _require(beta not in exponents, at + " inner exponent equals an outer exponent")
        power = 1
        for weight in weights:
            power = power // gcd(power, weight.denominator) * weight.denominator
            _require(power <= MAX_POWER, at + " clearing exponent exceeds the resource limit")
        ratios = [_divq(coefficient, weight, budget)
                  for coefficient, weight in zip(coefficients, weights)]
        left = _powq(abs(tail), power, budget)
        right = Fraction(1)
        for ratio, weight in zip(ratios, weights):
            exponent = weight.numerator * (power // weight.denominator)
            right = _mulq(right, _powq(ratio, exponent, budget), budget)
        _require(left <= right, at + " violates the exact circuit-number bound")
        for alpha, coefficient in zip(exponents, coefficients):
            _add_term(total, alpha, coefficient, budget)
        _add_term(total, beta, tail, budget)
        saturated = left == right
        if saturated:
            for alpha, ratio in zip(exponents[1:], ratios[1:]):
                constraints.append(_constraint("polynomial_zero", {
                    alpha: ratio, exponents[0]: -ratios[0]}))
            constraints.append(_constraint("polynomial_nonpositive", {beta: tail}))
        else:
            constraints.extend(_constraint("polynomial_zero", {alpha: Fraction(1)})
                               for alpha in exponents)
        circuit_checks.append({"power": power, "left": _rational_text(left),
                               "right": _rational_text(right), "saturated": saturated})
    remainder = _polynomial(certificate["remainder"], nvars, "SONC remainder")
    for exponent, coefficient in remainder.items():
        _require(coefficient > 0, "SONC remainder coefficient must be positive")
        _require(domain != "R" or all(e % 2 == 0 for e in exponent),
                 "SONC remainder exponents must be even on R")
        constraints.append(_constraint("polynomial_zero", {exponent: Fraction(1)}))
    _poly_add(total, remainder, budget)
    _require(total == target, "SONC coefficient identity does not equal the input polynomial")
    return {"circuit_checks": circuit_checks, "equality": _equality(domain, {"all": constraints})}


def _squares(value, nvars, budget):
    result = {}
    polynomials = []
    for number, square in enumerate(_sequence(value, MAX_SQUARES, "squares")):
        at = "square " + str(number)
        _record(square, {"weight", "terms"}, at)
        weight = _rational(square["weight"], at + " weight")
        _require(weight > 0, at + " weight must be positive")
        polynomial = _polynomial(square["terms"], nvars, at + " polynomial")
        _poly_add(result, _poly_multiply(polynomial, polynomial, budget), budget, weight)
        polynomials.append(polynomial)
    return result, polynomials


def _check_sos(certificate, nvars, domain, target, budget, rational):
    fields = {"denominator", "squares"} if rational else {"squares"}
    _record(certificate, fields, "rational-SOS certificate" if rational else "SOS certificate")
    total, squares = _squares(certificate["squares"], nvars, budget)
    square_zeros = [_constraint("polynomial_zero", square) for square in squares]
    if rational:
        denominator = _polynomial(certificate["denominator"], nvars, "denominator")
        _require(denominator, "rational-SOS denominator is the zero polynomial")
        expected = _poly_multiply(_poly_multiply(denominator, denominator, budget), target, budget)
        _require(total == expected, "rational-SOS coefficient identity does not equal d^2 times the input")
        formula = {"any": [
            {"all": [_constraint("polynomial_nonzero", denominator)] + square_zeros},
            {"all": [_constraint("polynomial_zero", denominator),
                     _constraint("polynomial_zero", target)]}]}
    else:
        _require(total == target, "SOS coefficient identity does not equal the input polynomial")
        formula = {"all": square_zeros}
    return {"equality": _equality(domain, formula)}


def check_document(document, expected_problem=None):
    """Check an untrusted parsed document exactly; reject by raising ValueError.

    Optional expected_problem binds the certificate to a separately supplied raw
    polynomial and domain, modulo only term ordering. A valid `unknown` returns
    verified=False and does not establish either sign of the polynomial.
    """
    _record(document, {"schema", "problem", "status", "certificate"}, "document")
    _require(type(document["schema"]) is str and document["schema"] == SCHEMA, "unknown schema")
    nvars, domain, target = _problem(document["problem"])
    if expected_problem is not None:
        _require((nvars, domain, target) == _problem(expected_problem),
                 "certificate problem differs from the separately supplied input")
    status = document["status"]
    _require(type(status) is str and status in _STATUSES, "unknown status")
    canonical_problem = {"nvars": nvars, "domain": domain, "terms": _terms(target)}
    canonical_bytes = json.dumps(canonical_problem, sort_keys=True, separators=(",", ":")).encode("utf-8")
    result = {"schema": SCHEMA, "status": status, "verified": status != "unknown",
              "problem_sha256": hashlib.sha256(canonical_bytes).hexdigest()}
    certificate = document["certificate"]
    budget = _Budget()
    if status == "proved_sonc":
        result.update(_check_sonc(certificate, nvars, domain, target, budget))
    elif status in {"proved_sos", "proved_rational_sos"}:
        result.update(_check_sos(certificate, nvars, domain, target, budget,
                                 status == "proved_rational_sos"))
    elif status == "counterexample":
        _record(certificate, {"point", "value"}, "counterexample")
        coordinates = _sequence(certificate["point"], nvars, "counterexample point")
        _require(len(coordinates) == nvars, "counterexample point has wrong dimension")
        point = [_rational(value, "counterexample coordinate") for value in coordinates]
        _require(domain != "nonnegative" or all(value >= 0 for value in point),
                 "counterexample point is outside the requested domain")
        claimed_value = _rational(certificate["value"], "counterexample value")
        _require(claimed_value < 0, "counterexample value is not negative")
        actual_value = _evaluate(target, point, budget)
        _require(actual_value == claimed_value, "counterexample evaluation does not equal its claimed value")
        result.update({"point": [_rational_text(value) for value in point],
                       "value": _rational_text(actual_value)})
    else:
        _record(certificate, {"reason", "limits"}, "unknown certificate")
        reason = certificate["reason"]
        _require(type(reason) is str and 0 < len(reason) <= 4096,
                 "unknown reason must be a nonempty bounded string")
        limits = certificate["limits"]
        _require(type(limits) is dict and len(limits) <= 64, "unknown limits must be a bounded record")
        for key, value in limits.items():
            _require(type(key) is str and 0 < len(key) <= 128, "unknown limit name is invalid")
            _require((type(value) is int and 0 <= value <= 1000000000) or
                     (type(value) is str and 0 < len(value) <= 256),
                     "unknown limit must be a bounded nonnegative integer or string")
        result["reason"] = reason
    return result


validate = check_document


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        _require(key not in result, "duplicate JSON key: " + key[:128])
        result[key] = value
    return result


def _reject_json_number(value):
    raise ValueError("floating-point and nonfinite JSON numbers are forbidden")


def _json_integer(value):
    _require(len(value) <= 20, "JSON integer exceeds the text resource limit")
    return int(value)


def _load_json(path):
    with Path(path).open("rb") as handle:
        data = handle.read(MAX_FILE_BYTES + 1)
    _require(len(data) <= MAX_FILE_BYTES, "JSON file resource limit exceeded")
    return json.loads(data.decode("utf-8"), object_pairs_hook=_unique_object,
                      parse_float=_reject_json_number, parse_constant=_reject_json_number,
                      parse_int=_json_integer)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate", help="q70.v1 certificate document JSON")
    parser.add_argument("--problem", help="separate raw problem JSON to bind the certificate to")
    args = parser.parse_args(argv)
    try:
        document = _load_json(args.certificate)
        expected = _load_json(args.problem) if args.problem else None
        result = check_document(document, expected)
    except (ValueError, OSError, UnicodeError, RecursionError, OverflowError) as error:
        print(json.dumps({"verified": False, "error": str(error)}, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["verified"] else 2


if __name__ == "__main__":
    sys.exit(main())
