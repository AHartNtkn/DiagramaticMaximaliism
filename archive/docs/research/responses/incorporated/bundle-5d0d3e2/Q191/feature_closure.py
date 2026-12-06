#!/usr/bin/env python3
"""Exact, certificate-producing bounded polynomial-observable discovery.

Native words are lists in execution order: [a, b] means apply a, then b.
Features are whole coordinate pullbacks along such words.  No native command
is consulted by either compiled reader.  SymPy 1.14.0 is sufficient.

Examples:
  python feature_closure.py audit --output-dir evidence
  python feature_closure.py close sources/primary.json --budget 5 --output model.json
  python feature_closure.py check sources/primary.json model.json
  python feature_closure.py horizon source.json --length 3 --output layered.json
  python feature_closure.py read layered.json --point '[2,-1]' --word '["H","h"]'

The native domain is all of Z^d.  The lower bound concerns polynomial
features, linear feature updates, and LINEAR readback of native coordinates.
It does not rule out nonlinear updates/readback or other geometric methods.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import time
from typing import Any, Mapping, Sequence

import sympy as sp


SCHEMA = "q191.polynomial-feature-certificate.v1"
SOURCE_SCHEMA = "q191.integer-polynomial-native.v1"


class CertificateError(ValueError):
    """A finite purported certificate failed an exact check."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


def _integer(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("Boolean values are not integer coefficients")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value and value.lstrip("-").isdigit():
        return int(value)
    raise ValueError(f"Expected an exact integer, received {value!r}")


def _rational(value: Any) -> sp.Rational:
    if isinstance(value, (int, str)) and not isinstance(value, bool):
        try:
            q = Fraction(value)
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"Invalid rational {value!r}") from exc
        return sp.Rational(q.numerator, q.denominator)
    if isinstance(value, sp.Rational):
        return value
    raise ValueError(f"Expected integer or rational string, received {value!r}")


def _json_q(value: Any) -> int | str:
    q = sp.Rational(value)
    return int(q.p) if q.q == 1 else f"{q.p}/{q.q}"


def _fraction(value: Any) -> Fraction:
    q = _rational(value)
    return Fraction(int(q.p), int(q.q))


def polynomial_from_terms(
    terms: Sequence[Sequence[Any]], variables: Sequence[sp.Symbol], *, integer: bool = False
) -> sp.Poly:
    """Read [[coefficient,[exponents...]], ...] without evaluating source text."""
    d = len(variables)
    coefficients: dict[tuple[int, ...], sp.Rational] = {}
    if not isinstance(terms, (list, tuple)):
        raise ValueError("A polynomial must be a list of coefficient/exponent pairs")
    for term in terms:
        if not isinstance(term, (list, tuple)) or len(term) != 2:
            raise ValueError("Each polynomial term needs a coefficient and exponent list")
        coefficient = sp.Rational(_integer(term[0])) if integer else _rational(term[0])
        powers = tuple(_integer(e) for e in term[1])
        if len(powers) != d or any(e < 0 for e in powers):
            raise ValueError("Polynomial exponents must be nonnegative and match the dimension")
        coefficients[powers] = coefficients.get(powers, sp.Rational(0)) + coefficient
    return sp.Poly.from_dict(coefficients, *variables, domain=sp.QQ)


def polynomial_to_terms(poly: sp.Poly) -> list[list[Any]]:
    return [[_json_q(c), list(m)] for m, c in poly.terms() if c]


def _canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


@dataclass
class Metrics:
    pullbacks: int = 0
    span_tests: int = 0
    rank_computations: int = 0
    inverse_compositions: int = 0
    rounds: int = 0
    maximum_polynomial_terms: int = 0
    maximum_total_degree: int = 0
    maximum_coefficient_bits: int = 0

    def observe(self, poly: sp.Poly) -> None:
        self.maximum_polynomial_terms = max(self.maximum_polynomial_terms, len(poly.terms()))
        self.maximum_total_degree = max(self.maximum_total_degree, int(poly.total_degree()))
        for coefficient in poly.coeffs():
            q = sp.Rational(coefficient)
            self.maximum_coefficient_bits = max(
                self.maximum_coefficient_bits,
                abs(int(q.p)).bit_length(),
                int(q.q).bit_length(),
            )

    def as_json(self) -> dict[str, int]:
        return dict(self.__dict__)


def pullback(poly: sp.Poly, native_map: Sequence[sp.Poly], metrics: Metrics | None = None) -> sp.Poly:
    """Exact simultaneous substitution p(g_1,...,g_d), without string evaluation."""
    result = sp.Poly(0, *poly.gens, domain=sp.QQ)
    for monomial, coefficient in poly.terms():
        term = sp.Poly(coefficient, *poly.gens, domain=sp.QQ)
        for coordinate, exponent in zip(native_map, monomial):
            if exponent:
                term *= coordinate**exponent
        result += term
    if metrics is not None:
        metrics.pullbacks += 1
        metrics.observe(result)
    return result


@dataclass(frozen=True)
class NativeSystem:
    names: tuple[str, ...]
    symbols: tuple[sp.Symbol, ...]
    commands: Mapping[str, tuple[sp.Poly, ...]]
    inverse_pairs: tuple[tuple[str, str], ...] = ()
    name: str = "exact integer polynomial commands"

    @classmethod
    def from_json(cls, data: Mapping[str, Any]) -> "NativeSystem":
        raw_names = data.get("state_variables", data.get("variables"))
        if not isinstance(raw_names, list) or not raw_names:
            raise ValueError("Native source needs nonempty state_variables or variables")
        names = tuple(raw_names)
        if any(not isinstance(n, str) or not n.isidentifier() for n in names):
            raise ValueError("Variable names must be identifiers")
        if len(set(names)) != len(names):
            raise ValueError("Native variable names must be distinct")
        symbols = tuple(sp.Symbol(n) for n in names)
        raw_commands = data.get("commands")
        if not isinstance(raw_commands, dict):
            raise ValueError("Native commands must be a name-to-coordinate-polynomials mapping")
        commands: dict[str, tuple[sp.Poly, ...]] = {}
        for name, coordinates in raw_commands.items():
            if not isinstance(name, str) or not name:
                raise ValueError("Command names must be nonempty strings")
            if len(coordinates) != len(symbols):
                raise ValueError(f"Wrong coordinate count for native command {name!r}")
            commands[name] = tuple(polynomial_from_terms(p, symbols, integer=True) for p in coordinates)
        pairs: list[tuple[str, str]] = []
        for pair in data.get("inverse_pairs", []):
            if len(pair) != 2 or any(a not in commands for a in pair):
                raise ValueError("An inverse pair must name two supplied commands")
            pairs.append((pair[0], pair[1]))
        return cls(names, symbols, commands, tuple(pairs), str(data.get("name", "native source")))

    @classmethod
    def from_expressions(
        cls,
        symbols: Sequence[sp.Symbol],
        commands: Mapping[str, Sequence[sp.Expr]],
        inverse_pairs: Sequence[tuple[str, str]] = (),
        name: str = "expression source",
    ) -> "NativeSystem":
        """Internal constructor: expressions are SymPy values, never parsed strings."""
        variables = tuple(symbols)
        data = {
            "name": name,
            "state_variables": [str(x) for x in variables],
            "commands": {
                action: [polynomial_to_terms(sp.Poly(p, *variables, domain=sp.ZZ)) for p in maps]
                for action, maps in commands.items()
            },
            "inverse_pairs": [list(pair) for pair in inverse_pairs],
        }
        return cls.from_json(data)

    def as_json(self) -> dict[str, Any]:
        return {
            "schema": SOURCE_SCHEMA,
            "state_variables": list(self.names),
            "commands": {a: [polynomial_to_terms(p) for p in g] for a, g in self.commands.items()},
            "inverse_pairs": [list(pair) for pair in self.inverse_pairs],
        }

    def digest(self) -> str:
        return sha256(_canonical_json(self.as_json())).hexdigest()

    def validate_inverses(self, metrics: Metrics | None = None) -> int:
        checks = 0
        for forward, inverse in self.inverse_pairs:
            for outer, inner in ((forward, inverse), (inverse, forward)):
                for j, polynomial in enumerate(self.commands[outer]):
                    composition = pullback(polynomial, self.commands[inner], metrics)
                    _require(composition == sp.Poly(self.symbols[j], *self.symbols, domain=sp.QQ),
                             f"Invalid claimed inverse: {outer} after {inner}, coordinate {j}")
                    checks += 1
                    if metrics is not None:
                        metrics.inverse_compositions += 1
        return checks


@dataclass(frozen=True)
class Feature:
    polynomial: sp.Poly
    coordinate: int | None
    word: tuple[str, ...] = ()

    def as_json(self) -> dict[str, Any]:
        return {
            "polynomial": polynomial_to_terms(self.polynomial),
            "derivation": {"coordinate": self.coordinate, "native_word": list(self.word)},
        }


def initial_features(source: NativeSystem) -> list[Feature]:
    return [Feature(sp.Poly(1, *source.symbols, domain=sp.QQ), None)] + [
        Feature(sp.Poly(x, *source.symbols, domain=sp.QQ), j)
        for j, x in enumerate(source.symbols)
    ]


def _coefficient_matrix(polynomials: Sequence[sp.Poly]) -> tuple[list[tuple[int, ...]], sp.Matrix]:
    monomials = sorted({m for p in polynomials for m, c in p.terms() if c})
    return monomials, sp.Matrix([[p.coeff_monomial(m) for p in polynomials] for m in monomials])


def span_coefficients(
    poly: sp.Poly, basis: Sequence[Feature], metrics: Metrics | None = None
) -> list[sp.Rational] | None:
    if metrics is not None:
        metrics.span_tests += 1
    polynomials = [f.polynomial for f in basis]
    _, matrix = _coefficient_matrix(polynomials + [poly])
    left, right = matrix[:, : len(basis)], matrix[:, len(basis)]
    try:
        solution, parameters = left.gauss_jordan_solve(right)
    except ValueError:
        return None
    if parameters.rows:
        raise ValueError("Internal basis is linearly dependent")
    return [sp.Rational(c) for c in solution]


def _matrix_json(rows: Sequence[Sequence[Any]]) -> list[list[int | str]]:
    return [[_json_q(c) for c in row] for row in rows]


def _decoder(source: NativeSystem, basis: Sequence[Feature], metrics: Metrics) -> list[list[int | str]]:
    rows = []
    for variable in source.symbols:
        coefficients = span_coefficients(sp.Poly(variable, *source.symbols, domain=sp.QQ), basis, metrics)
        if coefficients is None:
            raise AssertionError("Native coordinates were lost from an enlarging feature span")
        rows.append(coefficients)
    return _matrix_json(rows)


def rank_minor(basis: Sequence[Feature], metrics: Metrics | None = None) -> dict[str, Any]:
    monomials, column_matrix = _coefficient_matrix([f.polynomial for f in basis])
    matrix = column_matrix.T
    _, columns = matrix.rref()
    if metrics is not None:
        metrics.rank_computations += 1
    if len(columns) != len(basis):
        raise ValueError("Cannot certify rank of dependent features")
    chosen = list(columns)
    determinant = matrix[:, chosen].det()
    return {"monomials": [list(monomials[i]) for i in chosen], "determinant": _json_q(determinant)}


def _certificate_base(source: NativeSystem, kind: str) -> dict[str, Any]:
    return {
        "schema": SCHEMA,
        "kind": kind,
        "native_sha256": source.digest(),
        "state_variables": list(source.names),
        "command_names": list(source.commands),
        "word_convention": "left-to-right execution",
        "native_domain": "all integer tuples",
        "feature_contract": "polynomial features; linear updates; linear native-coordinate readback; constant counted",
    }


def discover_bounded(source: NativeSystem, budget: int) -> dict[str, Any]:
    """Complete decision for the fixed-budget feature class, with no time cutoff."""
    if isinstance(budget, bool) or not isinstance(budget, int) or budget < 0:
        raise ValueError("Feature budget must be a nonnegative integer")
    started = time.perf_counter()
    metrics = Metrics()
    inverse_checks = source.validate_inverses(metrics)
    basis = initial_features(source)
    for feature in basis:
        metrics.observe(feature.polynomial)
    for g in source.commands.values():
        for p in g:
            metrics.observe(p)
    round_dimensions = [len(basis)]

    def overflow() -> dict[str, Any]:
        witness = basis[: budget + 1]
        certificate = _certificate_base(source, "overflow")
        certificate.update({
            "budget": budget,
            "dimension_lower_bound": len(witness),
            "features": [f.as_json() for f in witness],
            "rank_minor": rank_minor(witness, metrics),
            "round_dimensions": round_dimensions,
            "inverse_identity_checks": inverse_checks,
            "metrics": metrics.as_json(),
            "elapsed_seconds": time.perf_counter() - started,
        })
        return certificate

    if len(basis) > budget:
        return overflow()
    while True:
        metrics.rounds += 1
        old_basis = tuple(basis)
        for feature in old_basis:
            for action, native_map in source.commands.items():
                polynomial = pullback(feature.polynomial, native_map, metrics)
                if span_coefficients(polynomial, basis, metrics) is None:
                    basis.append(Feature(polynomial, feature.coordinate, (action,) + feature.word))
                    if len(basis) > budget:
                        round_dimensions.append(len(basis))
                        return overflow()
        round_dimensions.append(len(basis))
        if len(basis) == len(old_basis):
            break
    matrices: dict[str, list[list[int | str]]] = {}
    for action, native_map in source.commands.items():
        rows = []
        for feature in basis:
            coefficients = span_coefficients(pullback(feature.polynomial, native_map, metrics), basis, metrics)
            if coefficients is None:
                raise AssertionError("Reported stable basis is not invariant")
            rows.append(coefficients)
        matrices[action] = _matrix_json(rows)
    certificate = _certificate_base(source, "closed")
    certificate.update({
        "budget": budget,
        "dimension": len(basis),
        "features": [f.as_json() for f in basis],
        "rank_minor": rank_minor(basis, metrics),
        "coordinate_decoder": _decoder(source, basis, metrics),
        "action_matrices": matrices,
        "round_dimensions": round_dimensions,
        "inverse_identity_checks": inverse_checks,
        "metrics": metrics.as_json(),
        "elapsed_seconds": time.perf_counter() - started,
    })
    return certificate


def construct_horizon(source: NativeSystem, length: int) -> dict[str, Any]:
    """Exact layered model for every native word of length at most length.

    With t actions remaining, the visible vector has basis W_t.  An action
    uses a rectangular matrix W_t-values -> W_(t-1)-values.  This is a bounded
    horizon alternative, not a claim of a finite invariant feature space.
    """
    if isinstance(length, bool) or not isinstance(length, int) or length < 0:
        raise ValueError("Horizon length must be a nonnegative integer")
    started = time.perf_counter()
    metrics = Metrics()
    inverse_checks = source.validate_inverses(metrics)
    bases: list[list[Feature]] = [initial_features(source)]
    for feature in bases[0]:
        metrics.observe(feature.polynomial)
    for native_map in source.commands.values():
        for polynomial in native_map:
            metrics.observe(polynomial)
    for _ in range(length):
        metrics.rounds += 1
        previous = bases[-1]
        basis = list(previous)
        for feature in previous:
            for action, native_map in source.commands.items():
                polynomial = pullback(feature.polynomial, native_map, metrics)
                if span_coefficients(polynomial, basis, metrics) is None:
                    basis.append(Feature(polynomial, feature.coordinate, (action,) + feature.word))
        bases.append(basis)
    layers = []
    for t, basis in enumerate(bases):
        layer: dict[str, Any] = {
            "remaining": t,
            "dimension": len(basis),
            "features": [f.as_json() for f in basis],
            "rank_minor": rank_minor(basis, metrics),
            "coordinate_decoder": _decoder(source, basis, metrics),
        }
        if t:
            previous = bases[t - 1]
            embedding = [span_coefficients(f.polynomial, basis, metrics) for f in previous]
            if any(row is None for row in embedding):
                raise AssertionError("Horizon feature spans must increase")
            layer["previous_basis_embedding"] = _matrix_json(embedding)
            matrices = {}
            for action, native_map in source.commands.items():
                rows = [span_coefficients(pullback(f.polynomial, native_map, metrics), basis, metrics)
                        for f in previous]
                if any(row is None for row in rows):
                    raise AssertionError("A horizon layer omitted a required pullback")
                matrices[action] = _matrix_json(rows)
            layer["action_matrices"] = matrices
        layers.append(layer)
    certificate = _certificate_base(source, "horizon")
    certificate.update({
        "length": length,
        "layers": layers,
        "inverse_identity_checks": inverse_checks,
        "metrics": metrics.as_json(),
        "elapsed_seconds": time.perf_counter() - started,
    })
    return certificate


def _read_features(source: NativeSystem, entries: Sequence[Mapping[str, Any]], max_length: int | None = None) -> list[Feature]:
    result = []
    for entry in entries:
        poly = polynomial_from_terms(entry["polynomial"], source.symbols)
        derivation = entry["derivation"]
        coordinate = derivation["coordinate"]
        word = tuple(derivation["native_word"])
        if coordinate is None:
            _require(not word, "The constant seed has the empty canonical derivation")
            expected = sp.Poly(1, *source.symbols, domain=sp.QQ)
        else:
            _require(isinstance(coordinate, int) and not isinstance(coordinate, bool)
                     and 0 <= coordinate < len(source.symbols), "Invalid feature coordinate seed")
            expected = sp.Poly(source.symbols[coordinate], *source.symbols, domain=sp.QQ)
            for action in reversed(word):
                _require(action in source.commands, "Feature derivation names an unavailable native command")
                expected = pullback(expected, source.commands[action])
        if max_length is not None:
            _require(len(word) <= max_length, "Feature derivation exceeds its horizon")
        _require(poly == expected, "Feature polynomial does not equal its complete native pullback")
        result.append(Feature(poly, coordinate, word))
    _require(bool(result), "A feature certificate needs at least the constant feature")
    return result


def _check_minor(basis: Sequence[Feature], certificate: Mapping[str, Any]) -> None:
    monomials = [tuple(_integer(e) for e in m) for m in certificate["monomials"]]
    _require(len(monomials) == len(basis) and len(set(monomials)) == len(monomials),
             "Rank minor must have one distinct monomial column per feature")
    _require(all(len(m) == len(basis[0].polynomial.gens) and all(e >= 0 for e in m) for m in monomials),
             "Rank minor has invalid exponent tuples")
    determinant = sp.Matrix([[f.polynomial.coeff_monomial(m) for m in monomials] for f in basis]).det()
    _require(determinant != 0, "Claimed rank minor is zero")
    _require(determinant == _rational(certificate["determinant"]), "Rank determinant is incorrect")


def _check_linear_identity(
    expected: sp.Poly, row: Sequence[Any], basis: Sequence[Feature], message: str
) -> None:
    _require(len(row) == len(basis), message + ": wrong row width")
    actual = sp.Poly(0, *expected.gens, domain=sp.QQ)
    for coefficient, feature in zip(row, basis):
        actual += feature.polynomial * _rational(coefficient)
    _require(actual == expected, message)


def _check_decoder(source: NativeSystem, layer: Mapping[str, Any], basis: Sequence[Feature]) -> int:
    rows = layer["coordinate_decoder"]
    _require(len(rows) == len(source.symbols), "Wrong native decoder height")
    for variable, row in zip(source.symbols, rows):
        _check_linear_identity(sp.Poly(variable, *source.symbols, domain=sp.QQ), row, basis,
                               "Native coordinate decoder identity failed")
    # Constant readback is part of the model class, even when not used by readers.
    _require(span_coefficients(sp.Poly(1, *source.symbols, domain=sp.QQ), basis) is not None,
             "The constant 1 is absent from the feature span")
    return len(rows) + 1


def check_certificate(source: NativeSystem, certificate: Mapping[str, Any]) -> dict[str, Any]:
    """Recheck finite polynomial identities independently of discovery history."""
    _require(certificate.get("schema") == SCHEMA, "Unknown certificate schema")
    _require(certificate.get("native_sha256") == source.digest(), "Certificate belongs to different native laws")
    _require(certificate.get("state_variables") == list(source.names), "Native coordinate names disagree")
    _require(certificate.get("command_names") == list(source.commands), "Native command list disagrees")
    inverse_checks = source.validate_inverses()
    identities = 0
    derivations = 0
    kind = certificate.get("kind")
    if kind in ("closed", "overflow"):
        budget = _integer(certificate["budget"])
        _require(budget >= 0, "Negative feature budget")
        basis = _read_features(source, certificate["features"])
        derivations += len(basis)
        _check_minor(basis, certificate["rank_minor"])
        if kind == "overflow":
            _require(len(basis) == budget + 1, "Overflow certificate needs exactly R+1 independent generated features")
            _require(certificate["dimension_lower_bound"] == len(basis), "Wrong rank lower bound")
        else:
            _require(certificate["dimension"] == len(basis) <= budget, "Closed model exceeds its budget")
            identities += _check_decoder(source, certificate, basis)
            matrices = certificate["action_matrices"]
            _require(set(matrices) == set(source.commands), "Missing or unexpected action matrix")
            for action, native_map in source.commands.items():
                _require(len(matrices[action]) == len(basis), "Wrong action matrix height")
                for feature, row in zip(basis, matrices[action]):
                    _check_linear_identity(pullback(feature.polynomial, native_map), row, basis,
                                           f"Action identity failed for {action}")
                    identities += 1
    elif kind == "horizon":
        length = _integer(certificate["length"])
        _require(length >= 0, "Negative horizon")
        layers = certificate["layers"]
        _require(len(layers) == length + 1, "Missing horizon layer")
        bases = []
        for t, layer in enumerate(layers):
            _require(layer["remaining"] == t, "Horizon layers are out of order")
            basis = _read_features(source, layer["features"], t)
            derivations += len(basis)
            _require(layer["dimension"] == len(basis), "Incorrect horizon dimension")
            _check_minor(basis, layer["rank_minor"])
            identities += _check_decoder(source, layer, basis)
            if t:
                previous = bases[-1]
                embedding = layer["previous_basis_embedding"]
                _require(len(embedding) == len(previous), "Wrong previous-layer embedding height")
                for feature, row in zip(previous, embedding):
                    _check_linear_identity(feature.polynomial, row, basis, "Previous-layer embedding failed")
                    identities += 1
                matrices = layer["action_matrices"]
                _require(set(matrices) == set(source.commands), "Missing horizon action matrix")
                for action, native_map in source.commands.items():
                    _require(len(matrices[action]) == len(previous), "Wrong rectangular horizon matrix height")
                    for feature, row in zip(previous, matrices[action]):
                        _check_linear_identity(pullback(feature.polynomial, native_map), row, basis,
                                               f"Horizon action identity failed for {action}, remaining={t}")
                        identities += 1
            bases.append(basis)
    else:
        raise CertificateError(f"Unsupported certificate kind {kind!r}")
    return {
        "valid": True,
        "kind": kind,
        "native_sha256": source.digest(),
        "inverse_polynomial_identities": inverse_checks,
        "feature_derivations_checked": derivations,
        "universal_polynomial_identities_checked": identities,
        "scope": "all integer native states; identities checked coefficientwise",
    }


def _evaluate_terms(terms: Sequence[Sequence[Any]], point: Sequence[Fraction], arithmetic: dict[str, int]) -> Fraction:
    result = Fraction(0)
    for coefficient, exponents in terms:
        value = _fraction(coefficient)
        for x, exponent in zip(point, exponents):
            # Multiplications are explicit; exponentiation is not an uncharged primitive.
            for _ in range(_integer(exponent)):
                value *= x
                arithmetic["multiplications"] += 1
        result += value
        arithmetic["additions"] += 1
    return result


def _matrix_vector(rows: Sequence[Sequence[Any]], vector: Sequence[Fraction], arithmetic: dict[str, int]) -> list[Fraction]:
    result = []
    for row in rows:
        if len(row) != len(vector):
            raise ValueError("Malformed compiled matrix width")
        total = Fraction(0)
        for coefficient, value in zip(row, vector):
            q = _fraction(coefficient)
            if q:
                total += q * value
                arithmetic["multiplications"] += 1
                arithmetic["additions"] += 1
        result.append(total)
    return result


def _fraction_json(values: Sequence[Fraction]) -> list[int | str]:
    return [v.numerator if v.denominator == 1 else f"{v.numerator}/{v.denominator}" for v in values]


def read_compiled(model: Mapping[str, Any], point: Sequence[int], word: Sequence[str]) -> dict[str, Any]:
    """Source-free exact reader: injection terms, matrices, decoder, visible vectors.

    Only model, point and word are arguments.  This function has no source,
    symbolic substitution, native command evaluator or source-law lookup.
    """
    if len(point) != len(model["state_variables"]):
        raise ValueError("Native query point has the wrong dimension")
    native_point = [Fraction(_integer(x)) for x in point]
    actions = list(word)
    if any(a not in model["command_names"] for a in actions):
        raise ValueError("Unknown compiled command")
    kind = model["kind"]
    if kind == "horizon":
        remaining = model["length"]
        if len(actions) > remaining:
            raise ValueError("The word exceeds the compiled horizon")
        layer = model["layers"][remaining]
    elif kind == "closed":
        remaining = None
        layer = model
    else:
        raise ValueError("An overflow certificate is an obstruction, not an executable model")
    arithmetic = {"additions": 0, "multiplications": 0}
    vector = [_evaluate_terms(f["polynomial"], native_point, arithmetic) for f in layer["features"]]
    injection_arithmetic = dict(arithmetic)
    injection_description = {
        "polynomials": len(layer["features"]),
        "terms": sum(len(f["polynomial"]) for f in layer["features"]),
        "maximum_total_degree": max((sum(exponents) for f in layer["features"]
                                     for _, exponents in f["polynomial"]), default=0),
        "scalar_arithmetic": injection_arithmetic,
        "note": "Horizon injection evaluates stored future-observable pullbacks; this preprocessing is charged and can dominate reading.",
    }
    decoded = _matrix_vector(layer["coordinate_decoder"], vector, arithmetic)
    readback_arithmetic = {k: arithmetic[k] - injection_arithmetic[k] for k in arithmetic}
    update_arithmetic = {"additions": 0, "multiplications": 0}
    transcript = [{"step": 0, "remaining": remaining, "features": _fraction_json(vector),
                   "native_output": _fraction_json(decoded), "injection_arithmetic": injection_arithmetic,
                   "readback_arithmetic": dict(readback_arithmetic)}]
    for step, action in enumerate(actions, start=1):
        before = list(vector)
        matrix = layer["action_matrices"][action]
        arithmetic_before = dict(arithmetic)
        vector = _matrix_vector(matrix, vector, arithmetic)
        step_update = {k: arithmetic[k] - arithmetic_before[k] for k in arithmetic}
        for k in arithmetic:
            update_arithmetic[k] += step_update[k]
        if kind == "horizon":
            remaining -= 1
            layer = model["layers"][remaining]
        arithmetic_before = dict(arithmetic)
        decoded = _matrix_vector(layer["coordinate_decoder"], vector, arithmetic)
        step_readback = {k: arithmetic[k] - arithmetic_before[k] for k in arithmetic}
        for k in arithmetic:
            readback_arithmetic[k] += step_readback[k]
        transcript.append({
            "step": step, "action": action, "remaining": remaining,
            "before_features": _fraction_json(before), "matrix": matrix,
            "features": _fraction_json(vector), "native_output": _fraction_json(decoded),
            "update_arithmetic": step_update, "readback_arithmetic": step_readback,
        })
    return {
        "native_point": list(point), "word": actions,
        "native_output": _fraction_json(decoded), "transcript": transcript,
        "scalar_arithmetic": arithmetic,
        "query_injection": injection_description,
        "action_update_arithmetic": update_arithmetic,
        "native_readback_arithmetic": readback_arithmetic,
        "source_calls_during_reading": 0,
        "cost_note": "scalar counts are reported; exact integer/rational bit-operation costs are additional",
    }


def direct_native(source: NativeSystem, point: Sequence[int], word: Sequence[str]) -> list[int]:
    """Independent native replay, used only by the audit after reader results."""
    state = [sp.Integer(_integer(x)) for x in point]
    for action in word:
        substitution = dict(zip(source.symbols, state))
        state = [p.as_expr().subs(substitution, simultaneous=True) for p in source.commands[action]]
    return [int(x) for x in state]


def _words(alphabet: Sequence[str], length: int):
    for n in range(length + 1):
        yield from product(alphabet, repeat=n)


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n")


def run_audit(directory: Path) -> dict[str, Any]:
    """Reproduce all constructive claims and corruption checks in the note."""
    started = time.perf_counter()
    u, v = sp.symbols("u v")
    square = (2 * u - v) ** 2
    positive = NativeSystem.from_expressions(
        (u, v), {"A": (u, v - 1), "a": (u, v + 1),
                 "B": (u + square, v + 2 * square), "b": (u - square, v - 2 * square)},
        (("A", "a"), ("B", "b")), "whole-polynomial hidden-square fixture")
    positive_model = discover_bounded(positive, 4)
    _require(positive_model["kind"] == "closed" and positive_model["dimension"] == 4,
             "Hidden-square fixture should close with four whole-polynomial features")
    positive_check = check_certificate(positive, positive_model)
    positive_cases = 0
    for point in product((-1, 0, 2), repeat=2):
        for word in _words(tuple(positive.commands), 3):
            actual = read_compiled(positive_model, point, word)["native_output"]
            _require(actual == direct_native(positive, point, word), "Positive reader/native disagreement")
            positive_cases += 1

    x, y = sp.symbols("x y")
    henon = NativeSystem.from_expressions(
        (x, y), {"H": (y, y**2 - x), "h": (x**2 - y, x)},
        (("H", "h"),), "invertible nonlinear degree-growth fixture")
    obstruction = discover_bounded(henon, 4)
    _require(obstruction["kind"] == "overflow" and obstruction["dimension_lower_bound"] == 5,
             "The nonlinear fixture should exceed feature budget four")
    obstruction_check = check_certificate(henon, obstruction)
    horizon = construct_horizon(henon, 3)
    horizon_check = check_certificate(henon, horizon)
    horizon_cases = 0
    for point in product((-2, -1, 0, 1, 2), repeat=2):
        for word in _words(tuple(henon.commands), 3):
            actual = read_compiled(horizon, point, word)["native_output"]
            _require(actual == direct_native(henon, point, word), "Horizon reader/native disagreement")
            horizon_cases += 1

    rejected = []
    corrupt = deepcopy(positive_model)
    corrupt["action_matrices"]["A"][0][0] = 2
    corruptions = [("wrong action coefficient", positive, corrupt)]
    corrupt = deepcopy(obstruction)
    corrupt["rank_minor"]["determinant"] = 0
    corruptions.append(("false rank determinant", henon, corrupt))
    corrupt = deepcopy(horizon)
    corrupt["layers"][3]["action_matrices"]["H"][1][0] = 1
    corruptions.append(("wrong horizon transition", henon, corrupt))
    corrupt = deepcopy(positive_model)
    corrupt["features"][-1]["derivation"]["native_word"] = []
    corruptions.append(("false native feature derivation", positive, corrupt))
    for name, source, bad in corruptions:
        try:
            check_certificate(source, bad)
        except CertificateError as exc:
            rejected.append({"mutation": name, "rejected": True, "reason": str(exc)})
        else:
            raise AssertionError(f"Checker accepted corruption: {name}")
    try:
        read_compiled(horizon, [0, 1], ["H"] * 4)
    except ValueError as exc:
        rejected.append({"mutation": "word beyond horizon", "rejected": True, "reason": str(exc)})
    else:
        raise AssertionError("Horizon reader accepted an unsupported word")

    bad_inverse = NativeSystem.from_expressions((x, y), {"H": (y, y**2 - x), "h": (x, y)}, (("H", "h"),))
    try:
        discover_bounded(bad_inverse, 4)
    except CertificateError as exc:
        rejected.append({"mutation": "false supplied inverse", "rejected": True, "reason": str(exc)})
    else:
        raise AssertionError("Constructor accepted a false inverse")

    # Each degree is an exact symbolic calculation; the note proves the general recurrence.
    degree_polynomial = sp.Poly(y, x, y, domain=sp.QQ)
    degrees = []
    for n in range(6):
        degrees.append({"n": n, "degree": int(degree_polynomial.total_degree())})
        if n < 5:
            degree_polynomial = pullback(degree_polynomial, henon.commands["H"])
    _require([r["degree"] for r in degrees] == [2**n for n in range(6)], "Degree-growth calculation failed")

    edge_cases = []
    for budget in (0, 1, 2):
        certificate = discover_bounded(positive, budget)
        edge_cases.append({"budget": budget, **check_certificate(positive, certificate)})
    zero_horizon = construct_horizon(henon, 0)
    check_certificate(henon, zero_horizon)
    _require(read_compiled(zero_horizon, [7, -3], [])["native_output"] == [7, -3], "Zero horizon failed")

    outputs = {
        "closure-positive-source.json": positive.as_json(),
        "closure-positive-certificate.json": positive_model,
        "closure-henon-source.json": henon.as_json(),
        "closure-henon-R4.json": obstruction,
        "closure-henon-horizon3.json": horizon,
    }
    for filename, value in outputs.items():
        _write_json(directory / filename, value)
    audit = {
        "status": "PASS", "sympy_version": sp.__version__,
        "positive": {"dimension": positive_model["dimension"], "certificate_check": positive_check,
                     "exact_native_replays": positive_cases, "metrics": positive_model["metrics"]},
        "henon_R4": {"dimension_lower_bound": obstruction["dimension_lower_bound"],
                     "certificate_check": obstruction_check, "rank_minor": obstruction["rank_minor"],
                     "metrics": obstruction["metrics"]},
        "henon_horizon3": {"layer_dimensions": [layer["dimension"] for layer in horizon["layers"]],
                           "certificate_check": horizon_check, "exact_native_replays": horizon_cases,
                           "all_words_length_at_most": 3, "sample_grid": [-2, -1, 0, 1, 2],
                           "example_reader_trace": read_compiled(horizon, [1, 2], ["H", "H", "H"]),
                           "metrics": horizon["metrics"]},
        "symbolic_degree_checks": degrees,
        "rejected_corruptions": rejected,
        "initial_budget_overflow_checks": edge_cases,
        "zero_horizon": "PASS",
        "sample_scope": "Finite native replays supplement the universal coefficient-identity certificate checks; they are not their proof.",
        "elapsed_seconds": time.perf_counter() - started,
        "artifacts": list(outputs),
    }
    _write_json(directory / "closure-audit.json", audit)
    return audit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    close = sub.add_parser("close", help="Decide the fixed feature budget")
    close.add_argument("source", type=Path)
    close.add_argument("--budget", type=int, required=True)
    close.add_argument("--output", type=Path)
    horizon = sub.add_parser("horizon", help="Compile an exact bounded-horizon alternative")
    horizon.add_argument("source", type=Path)
    horizon.add_argument("--length", type=int, required=True)
    horizon.add_argument("--output", type=Path)
    check = sub.add_parser("check", help="Check a certificate against native laws")
    check.add_argument("source", type=Path)
    check.add_argument("certificate", type=Path)
    read = sub.add_parser("read", help="Use only compiled marks, matrices and readback")
    read.add_argument("model", type=Path)
    read.add_argument("--point", required=True, help="JSON list of exact integers")
    read.add_argument("--word", required=True, help="JSON list of command names")
    audit = sub.add_parser("audit", help="Reproduce positive, negative, horizon and corruption checks")
    audit.add_argument("--output-dir", type=Path, default=Path(__file__).parent / "evidence")
    args = parser.parse_args()
    if args.command == "audit":
        result = run_audit(args.output_dir)
        print(json.dumps({"status": result["status"], "positive_dimension": result["positive"]["dimension"],
                          "henon_lower_bound": result["henon_R4"]["dimension_lower_bound"],
                          "horizon_dimensions": result["henon_horizon3"]["layer_dimensions"],
                          "audit": str(args.output_dir / "closure-audit.json")}, indent=2))
    elif args.command == "read":
        result = read_compiled(json.loads(args.model.read_text()), json.loads(args.point), json.loads(args.word))
        print(json.dumps(result, indent=2))
    else:
        source = NativeSystem.from_json(json.loads(args.source.read_text()))
        if args.command == "check":
            result = check_certificate(source, json.loads(args.certificate.read_text()))
            print(json.dumps(result, indent=2))
        else:
            result = discover_bounded(source, args.budget) if args.command == "close" else construct_horizon(source, args.length)
            check_certificate(source, result)
            if args.output:
                _write_json(args.output, result)
                print(json.dumps({"kind": result["kind"], "output": str(args.output)}, indent=2))
            else:
                print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
