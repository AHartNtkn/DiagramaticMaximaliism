#!/usr/bin/env python3
"""Finite-field extension types and native evidence.

The source language has vector zero, addition, and multiplication by the
explicit scalars of F_p. A type on k named vectors at quantifier budget q is
their complete linear-relation subspace together with the ambient excess
dimension capped at q. Observation predicates are generated from k and q.

No spanning, rank, independence, or ambient-dimension predicate is accepted as
an input observation. Native evidence is constructed with field arithmetic,
native equality, and, when authorized, a certified complete coordinate basis.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from math import isqrt
from typing import Any, Iterable, Sequence


Vector = tuple[int, ...]
Rows = tuple[Vector, ...]


class AccessUnavailable(ValueError):
    """The stated native access cannot establish the requested observation."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


@lru_cache(maxsize=None)
def prime(p: int) -> bool:
    if type(p) is not int or p < 2:
        return False
    return all(p % divisor for divisor in range(2, isqrt(p) + 1))


def vector(values: Sequence[int], p: int, dimension: int | None = None) -> Vector:
    require(isinstance(values, (list, tuple)), "A vector must be an integer sequence")
    require(all(type(x) is int for x in values), "Vector coordinates must be integers")
    require(dimension is None or len(values) == dimension, "Vector dimension mismatch")
    return tuple(x % p for x in values)


def rref(rows: Iterable[Sequence[int]], p: int, ncols: int) -> Rows:
    """The unique reduced row-echelon basis of a row subspace over F_p."""
    require(prime(p), "p must be prime")
    matrix = [list(vector(row, p, ncols)) for row in rows]
    pivot_row = 0
    for column in range(ncols):
        chosen = next((i for i in range(pivot_row, len(matrix)) if matrix[i][column]), None)
        if chosen is None:
            continue
        matrix[pivot_row], matrix[chosen] = matrix[chosen], matrix[pivot_row]
        inverse = pow(matrix[pivot_row][column], -1, p)
        matrix[pivot_row] = [(x * inverse) % p for x in matrix[pivot_row]]
        for i in range(len(matrix)):
            if i != pivot_row and matrix[i][column]:
                multiple = matrix[i][column]
                matrix[i] = [(x - multiple * y) % p
                             for x, y in zip(matrix[i], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return tuple(tuple(row) for row in matrix[:pivot_row])


def pivots(rows: Rows) -> tuple[int, ...]:
    return tuple(next(i for i, value in enumerate(row) if value) for row in rows)


def residue(values: Sequence[int], row_basis: Rows, p: int) -> Vector:
    result = list(vector(values, p))
    for row, pivot in zip(row_basis, pivots(row_basis)):
        multiple = result[pivot]
        if multiple:
            result = [(x - multiple * y) % p for x, y in zip(result, row)]
    return tuple(result)


def belongs(values: Sequence[int], row_basis: Rows, p: int) -> bool:
    return not any(residue(values, row_basis, p))


@lru_cache(maxsize=None)
def subspaces(p: int, dimension: int) -> tuple[Rows, ...]:
    """Enumerate every subspace once, through its unique RREF matrix."""
    require(prime(p) and type(dimension) is int and dimension >= 0, "Invalid field or dimension")
    result: list[Rows] = []
    for rank in range(dimension + 1):
        for pivot_columns in combinations(range(dimension), rank):
            positions = [(i, column) for i, pivot in enumerate(pivot_columns)
                         for column in range(pivot + 1, dimension)
                         if column not in pivot_columns]
            for entries in product(range(p), repeat=len(positions)):
                rows = [[0] * dimension for _ in range(rank)]
                for i, pivot in enumerate(pivot_columns):
                    rows[i][pivot] = 1
                for (i, column), entry in zip(positions, entries):
                    rows[i][column] = entry
                result.append(tuple(tuple(row) for row in rows))
    return tuple(result)


def combine(vectors: Sequence[Sequence[int]], coefficients: Sequence[int], p: int,
            dimension: int | None = None) -> Vector:
    require(len(vectors) == len(coefficients), "Wrong number of linear coefficients")
    if dimension is None:
        dimension = len(vectors[0]) if vectors else 0
    result = [0] * dimension
    for value, coefficient in zip(vectors, coefficients):
        for i, coordinate in enumerate(vector(value, p, dimension)):
            result[i] = (result[i] + coefficient * coordinate) % p
    return tuple(result)


def solve(columns: Sequence[Sequence[int]], target: Sequence[int], p: int) -> Vector | None:
    """Solve sum(c_i * columns_i) = target, choosing free coefficients zero."""
    target = vector(target, p)
    dimension, count = len(target), len(columns)
    cols = [vector(column, p, dimension) for column in columns]
    rows = [[cols[j][i] for j in range(count)] + [target[i]] for i in range(dimension)]
    reduced = rref(rows, p, count + 1)
    if any(not any(row[:count]) and row[count] for row in reduced):
        return None
    answer = [0] * count
    for row in reduced:
        pivot = next(i for i, x in enumerate(row) if x)
        require(pivot < count, "An inconsistent row escaped detection")
        answer[pivot] = row[count]
    result = tuple(answer)
    require(combine(cols, result, p, dimension) == target, "Internal linear-solve failure")
    return result


def kernel_of_columns(columns: Sequence[Sequence[int]], p: int, dimension: int) -> Rows:
    count = len(columns)
    cols = [vector(column, p, dimension) for column in columns]
    reduced = rref(([cols[j][i] for j in range(count)] for i in range(dimension)), p, count)
    pivot_columns = pivots(reduced)
    basis = []
    for free in range(count):
        if free in pivot_columns:
            continue
        relation = [0] * count
        relation[free] = 1
        for row, pivot in zip(reduced, pivot_columns):
            relation[pivot] = -row[free] % p
        basis.append(relation)
    return rref(basis, p, count)


def independent_subsequence(values: Sequence[Sequence[int]], p: int, dimension: int) -> list[Vector]:
    chosen: list[Vector] = []
    for raw in values:
        value = vector(raw, p, dimension)
        if solve(chosen, value, p) is None:
            chosen.append(value)
    return chosen


def standard_basis(dimension: int) -> list[Vector]:
    return [tuple(int(i == j) for i in range(dimension)) for j in range(dimension)]


def dot(left: Sequence[int], right: Sequence[int], p: int) -> int:
    require(len(left) == len(right), "Dot-product dimension mismatch")
    return sum(x * y for x, y in zip(left, right)) % p


def linear_term(coefficients: Sequence[int], names: Sequence[str], p: int) -> Any:
    require(len(coefficients) == len(names), "Linear term has wrong variable count")
    terms = []
    for coefficient, name in zip(coefficients, names):
        coefficient %= p
        if coefficient:
            terms.append(name if coefficient == 1 else ["scale", coefficient, name])
    if not terms:
        return "zero"
    term = terms[0]
    for other in terms[1:]:
        term = ["add", term, other]
    return term


def linear_label(coefficients: Sequence[int], names: Sequence[str], p: int) -> str:
    pieces = [name if coefficient % p == 1 else str(coefficient % p) + "·" + name
              for coefficient, name in zip(coefficients, names) if coefficient % p]
    return " + ".join(pieces) if pieces else "0"


def term_coefficients(term: Any, names: Sequence[str], p: int) -> Vector:
    count = len(names)
    if isinstance(term, str):
        if term in names:
            position = max(i for i, name in enumerate(names) if name == term)
            return tuple(int(i == position) for i in range(count))
        require(term == "zero", "Unknown vector term name: " + term)
        return (0,) * count
    if type(term) is int and term == 0:
        return (0,) * count
    require(isinstance(term, (list, tuple)) and bool(term), "Invalid vector term")
    operation = term[0]
    if operation == "zero" and len(term) == 1:
        return (0,) * count
    if operation in {"add", "sub"} and len(term) == 3:
        left, right = term_coefficients(term[1], names, p), term_coefficients(term[2], names, p)
        sign = 1 if operation == "add" else -1
        return tuple((x + sign * y) % p for x, y in zip(left, right))
    if operation == "scale" and len(term) == 3:
        require(type(term[1]) is int, "A scalar must be an explicit integer")
        return tuple(term[1] * x % p for x in term_coefficients(term[2], names, p))
    if operation == "neg" and len(term) == 2:
        return tuple(-x % p for x in term_coefficients(term[1], names, p))
    raise ValueError("Unknown native vector term operation: " + str(operation))


@dataclass(frozen=True)
class VectorType:
    k: int
    q: int
    kernel: Rows
    excess: int


def excess_formula(names: Sequence[str], threshold: int, p: int) -> Any:
    """Derive a pure native FO formula for excess dimension at least threshold."""
    require(threshold >= 0, "A dimension threshold must be nonnegative")
    if threshold == 0:
        return True
    fresh = []
    for i in range(threshold):
        candidate = "__extra_" + str(i)
        while candidate in names or candidate in fresh:
            candidate = "_" + candidate
        fresh.append(candidate)
    tests = []
    for i, extra in enumerate(fresh):
        earlier = list(names) + fresh[:i]
        for coefficients in product(range(p), repeat=len(earlier)):
            tests.append({"neq": [extra, linear_term(coefficients, earlier, p)]})
    formula: Any = {"and": tests}
    for extra in reversed(fresh):
        formula = {"exists": [extra, formula]}
    return formula


def make_native(p: int, variables: dict[str, Sequence[int]], dimension: int | None = None,
                basis: Sequence[Sequence[int]] | None = None) -> dict[str, Any]:
    """Describe the WHOLE vector space F_p^dimension, with a checked basis.

    The coordinate carrier is part of the native model definition. This
    constructor does not infer ambient completeness from a partial chart.
    """
    require(prime(p), "p must be prime")
    if dimension is None:
        require(bool(variables), "An empty named tuple needs an explicit ambient dimension")
        dimension = len(next(iter(variables.values())))
    require(type(dimension) is int and dimension >= 0, "Invalid ambient dimension")
    named = {name: vector(value, p, dimension) for name, value in variables.items()}
    ambient_basis = [vector(value, p, dimension)
                     for value in (standard_basis(dimension) if basis is None else basis)]
    require(len(ambient_basis) == dimension, "The complete basis must have dimension many vectors")
    unit_coefficients = [solve(ambient_basis, unit, p) for unit in standard_basis(dimension)]
    require(all(row is not None for row in unit_coefficients),
            "The purported ambient basis does not span the declared entire coordinate carrier")
    return {
        "kind": "vector", "p": p, "dimension": dimension,
        "carrier": {"kind": "all_coordinate_vectors", "p": p, "dimension": dimension},
        "variables": {name: list(value) for name, value in named.items()},
        "basis": [list(value) for value in ambient_basis],
        "basis_certificate": {
            "kind": "coordinate_basis", "scope": "whole_model", "dimension": dimension,
            "unit_coefficients": [list(row) for row in unit_coefficients],
        },
    }


def native_data(native: dict[str, Any], *, complete_basis: bool = False):
    p, dimension = native["p"], native["dimension"]
    require(prime(p) and type(dimension) is int and dimension >= 0, "Invalid coordinate model")
    require(native.get("kind") == "vector", "Expected a vector-space native model")
    require(native.get("carrier") == {"kind": "all_coordinate_vectors", "p": p, "dimension": dimension},
            "A partial coordinate chart is not a definition of the entire ambient model")
    named = {name: vector(value, p, dimension) for name, value in native["variables"].items()}
    basis = [vector(value, p, dimension) for value in native.get("basis", [])]
    if complete_basis:
        certificate = native.get("basis_certificate", {})
        require(certificate.get("kind") == "coordinate_basis" and
                certificate.get("scope") == "whole_model" and
                certificate.get("dimension") == dimension,
                "A whole-model ambient basis certificate is required")
        require(len(basis) == dimension, "Wrong number of ambient basis vectors")
        coefficients = certificate.get("unit_coefficients", [])
        require(len(coefficients) == dimension, "The basis certificate omits coordinate units")
        for unit, row in zip(standard_basis(dimension), coefficients):
            require(len(row) == dimension and combine(basis, row, p, dimension) == unit,
                    "The basis certificate does not express every coordinate unit")
    return p, dimension, named, basis


class VectorAdapter:
    def __init__(self, source: dict[str, Any]):
        require(source.get("kind", "vector") == "vector", "Wrong source kind for vector adapter")
        require(not set(source) - {"kind", "p"},
                "Unsupported vector source constraint; the implemented class has unrestricted ambient dimension")
        require("p" in source, "The vector source requires an explicitly specified prime p")
        self.p = source["p"]
        require(prime(self.p), "The vector source requires an explicitly prime field order p")
        self.source = {"kind": "vector", "p": self.p}

    @lru_cache(maxsize=None)
    def types(self, k: int, q: int) -> tuple[VectorType, ...]:
        require(type(k) is int and k >= 0 and type(q) is int and q >= 0,
                "Type arity and quantifier budget must be nonnegative integers")
        return tuple(VectorType(k, q, kernel, excess)
                     for kernel in subspaces(self.p, k) for excess in range(q + 1))

    def reduce(self, tp: VectorType, q: int) -> VectorType:
        require(0 <= q <= tp.q, "A type can only be reduced to a smaller quantifier budget")
        return VectorType(tp.k, q, tp.kernel, min(tp.excess, q))

    def extend(self, tp: VectorType) -> tuple[VectorType, ...]:
        require(tp.q >= 1, "Extension requires a positive quantifier budget")
        q = tp.q - 1
        old_rows = tuple(row + (0,) for row in tp.kernel)
        free_columns = [i for i in range(tp.k) if i not in pivots(tp.kernel)]
        result = []
        for entries in product(range(self.p), repeat=len(free_columns)):
            alpha = [0] * tp.k
            for column, entry in zip(free_columns, entries):
                alpha[column] = entry
            relation = tuple(-x % self.p for x in alpha) + (1,)
            kernel = rref((*old_rows, relation), self.p, tp.k + 1)
            result.append(VectorType(tp.k + 1, q, kernel, min(tp.excess, q)))
        if tp.excess:
            result.append(VectorType(tp.k + 1, q, old_rows, tp.excess - 1))
        require(len(set(result)) == len(result), "Duplicate one-variable extension type")
        return tuple(result)

    def atom(self, tp: VectorType, names: Sequence[str], left: Any, right: Any) -> bool:
        require(len(names) == tp.k, "Type and lexical variable tuple differ")
        a, b = term_coefficients(left, names, self.p), term_coefficients(right, names, self.p)
        return belongs(tuple((x - y) % self.p for x, y in zip(a, b)), tp.kernel, self.p)

    def validate_term(self, names: Sequence[str], term: Any) -> None:
        term_coefficients(term, names, self.p)

    def features(self, k: int, q: int, names: Sequence[str]) -> list[dict[str, Any]]:
        require(len(names) == k, "Feature variable tuple differs from k")
        result = []
        for raw in product(range(self.p), repeat=k):
            if not any(raw):
                continue
            if next(x for x in raw if x) != 1:
                continue
            coefficients = tuple(raw)
            term = linear_term(coefficients, names, self.p)
            result.append({
                "id": "linear_zero:" + ",".join(map(str, coefficients)),
                "label": linear_label(coefficients, names, self.p) + " = 0",
                "kind": "linear_zero", "required_access": "named",
                "data": {"p": self.p, "names": list(names), "coefficients": list(coefficients)},
                "native_formula": {"eq": [term, "zero"]},
                "truth": lambda tp, c=coefficients: belongs(c, tp.kernel, self.p),
            })
        for threshold in range(1, q + 1):
            result.append({
                "id": "excess_ge:" + str(threshold),
                "label": "at least " + str(threshold) + " independent ambient directions beyond the named span",
                "kind": "excess_ge", "required_access": "coordinates",
                "data": {"p": self.p, "names": list(names), "j": threshold},
                "native_formula": excess_formula(names, threshold, self.p),
                "truth": lambda tp, j=threshold: tp.excess >= j,
            })
        return result

    def native(self, tp: VectorType, names: Sequence[str]) -> dict[str, Any]:
        require(len(names) == tp.k and len(set(names)) == len(names),
                "Native representative needs distinct names for its full tuple")
        free_columns = [i for i in range(tp.k) if i not in pivots(tp.kernel)]
        dimension = len(free_columns) + tp.excess
        variables = {}
        for i, name in enumerate(names):
            unit = tuple(int(i == j) for j in range(tp.k))
            reduced = residue(unit, tp.kernel, self.p)
            variables[name] = tuple(reduced[column] for column in free_columns) + (0,) * tp.excess
        return make_native(self.p, variables, dimension)

    def type_json(self, tp: VectorType) -> dict[str, Any]:
        return {"kind": "vector_type", "p": self.p, "k": tp.k, "q": tp.q,
                "kernel_rref": [list(row) for row in tp.kernel],
                "named_rank": tp.k - len(tp.kernel), "excess_cap": tp.excess}

    def named_key(self, tp: VectorType):
        return tp.k, tp.kernel

    def type_of_native(self, native: dict[str, Any], names: Sequence[str], q: int) -> VectorType:
        require(type(q) is int and q >= 0, "Quantifier budget must be nonnegative")
        p, dimension, values, _ = native_data(native)
        require(p == self.p, "Native field differs from the compiled source")
        columns = [values[name] for name in names]
        kernel = kernel_of_columns(columns, p, dimension)
        rank = len(names) - len(kernel)
        return VectorType(len(names), q, kernel, min(dimension - rank, q))


def basis_extension(named: Sequence[Vector], basis: Sequence[Vector], p: int, dimension: int):
    independent_names = independent_subsequence(named, p, dimension)
    full = list(independent_names)
    extras = []
    for value in basis:
        if solve(full, value, p) is None:
            full.append(value)
            extras.append(value)
    return independent_names, extras, full


def finite_span_expression(value: Vector, generators: Sequence[Vector], p: int) -> Vector | None:
    """Use only native linear combinations and equality, not ambient coordinates."""
    for coefficients in product(range(p), repeat=len(generators)):
        if combine(generators, coefficients, p, len(value)) == value:
            return coefficients
    return None


def search_vector_feature(feature: dict[str, Any], native: dict[str, Any],
                          samples: Sequence[Sequence[int]]) -> dict[str, Any]:
    """Search a finite open-stream prefix; failure returns unknown, never false."""
    p, dimension, values, _ = native_data(native)
    data = feature["data"]
    require(feature["kind"] == "excess_ge" and data["p"] == p, "Expected a native excess threshold")
    names, threshold = data["names"], data["j"]
    named = [values[name] for name in names]
    supplied = [vector(value, p, dimension) for value in samples]
    witnesses: list[Vector] = []
    indices = []
    for index, value in enumerate(supplied):
        if finite_span_expression(value, named + witnesses, p) is None:
            witnesses.append(value)
            indices.append(index)
        if len(witnesses) == threshold:
            comparisons = []
            for i, witness in enumerate(witnesses):
                generators = named + witnesses[:i]
                for coefficients in product(range(p), repeat=len(generators)):
                    comparisons.append({"witness": i, "coefficients": list(coefficients),
                                        "different": combine(generators, coefficients, p, dimension) != witness})
            certificate = {
                "kind": "excess_lower_by_native_tests", "feature": feature["id"], "answer": True,
                "threshold": threshold, "names": list(names),
                "witness_vectors": [list(value) for value in witnesses],
                "sample_prefix": [list(value) for value in supplied[:index + 1]],
                "witness_sample_indices": indices, "inequality_checks": comparisons,
                "access_used": ["ambient_element_supply", "zero", "addition",
                                "scalar_multiplication", "equality"],
                "used_END": False,
                "scope": "independent ambient witnesses, with no exhaustion assumption",
            }
            require(verify_feature_certificate(feature, native, certificate),
                    "Native stream witness failed verification")
            return {"status": "certified_true", "certificate": certificate}
    return {"status": "unknown", "feature": feature["id"],
            "sample_prefix": [list(value) for value in supplied],
            "scope": "unfinished ambient-element stream; no upper certificate",
            "used_END": False}


def _complete_element_evidence(feature: dict[str, Any], native: dict[str, Any]) -> dict[str, Any]:
    """Simulate a certified whole-model element enumeration, then reason from it."""
    p, dimension, values, _ = native_data(native)
    names, threshold = feature["data"]["names"], feature["data"]["j"]
    named = [values[name] for name in names]
    # This list and its END certificate are supplied by the complete-elements
    # access facility. They are unavailable under an open-stream contract.
    elements = list(product(range(p), repeat=dimension))
    positive = search_vector_feature(feature, native, elements)
    if positive["status"] == "certified_true":
        return positive["certificate"]
    extras = []
    for value in elements:
        if finite_span_expression(value, named + extras, p) is None:
            extras.append(value)
    require(len(extras) < threshold, "Exhaustive scan missed independent witnesses")
    expressions = [finite_span_expression(value, named + extras, p) for value in elements]
    require(all(row is not None for row in expressions), "Exhaustive upper certificate omitted a value")
    certificate = {
        "kind": "excess_upper_by_exhaustion", "feature": feature["id"], "answer": False,
        "threshold": threshold, "names": list(names),
        "extra_vectors": [list(value) for value in extras],
        "coverage": {"kind": "all_coordinate_vectors", "p": p, "dimension": dimension,
                     "elements": [list(value) for value in elements], "END": True,
                     "scope": "whole_model"},
        "element_coefficients": [list(row) for row in expressions],
        "access_used": ["complete_ambient_elements", "zero", "addition",
                        "scalar_multiplication", "equality"],
        "scope": "every element in the certified complete ambient enumeration",
    }
    require(verify_feature_certificate(feature, native, certificate), "Exhaustive certificate failed verification")
    return certificate


def realize_feature(feature: dict[str, Any], native: dict[str, Any],
                    access_kind: str = "coordinates") -> dict[str, Any]:
    """Construct native observations and evidence; never query a task predicate."""
    data = feature["data"]
    access_kind = {"coordinate_basis": "coordinates", "set_complete": "complete_elements"}.get(access_kind, access_kind)
    names, p = data["names"], data["p"]
    field, dimension, named_values, _ = native_data(native)
    require(field == p, "Feature field differs from native field")
    named = [named_values[name] for name in names]
    if feature["kind"] == "linear_zero":
        coefficients = tuple(data["coefficients"])
        answer = not any(combine(named, coefficients, p, dimension))
        # No coordinate array or ambient dimension is emitted in named mode.
        return {
            "kind": "named_linear_equality", "feature": feature["id"], "answer": answer,
            "names": list(names), "coefficients": list(coefficients),
            "native_test": {"eq": [linear_term(coefficients, names, p), "zero"]},
            "access_used": ["zero", "addition", "scalar_multiplication", "equality"],
            "scope": "the named vectors and their native linear combinations",
        }
    require(feature["kind"] == "excess_ge", "Unknown vector observation kind")
    if access_kind == "complete_elements":
        return _complete_element_evidence(feature, native)
    if access_kind != "coordinates":
        raise AccessUnavailable("Ambient excess cannot be decided from named operations alone; "
                                "a positive independent-extension witness or a whole-model "
                                "upper-bound certificate is required")
    _, _, _, basis = native_data(native, complete_basis=True)
    threshold = data["j"]
    require(type(threshold) is int and threshold >= 1, "Invalid excess threshold")
    independent_names, extras, full = basis_extension(named, basis, p, dimension)
    require(len(full) == dimension, "Ambient basis failed its completeness contract")
    if len(extras) >= threshold:
        witnesses = extras[:threshold]
        functionals = []
        for i in range(threshold):
            target = [int(j == len(independent_names) + i) for j in range(dimension)]
            transpose_columns = [tuple(value[column] for value in full) for column in range(dimension)]
            functional = solve(transpose_columns, target, p)
            require(functional is not None, "Could not construct a dual independence certificate")
            functionals.append(functional)
        certificate = {
            "kind": "excess_lower_certificate", "feature": feature["id"], "answer": True,
            "threshold": threshold, "names": list(names),
            "witness_vectors": [list(value) for value in witnesses],
            "annihilating_functionals": [list(value) for value in functionals],
            "check": "Each functional kills every named vector and evaluates to the identity "
                     "matrix on the listed witness vectors.",
            "scope": "ambient native witness vectors, independent modulo the named span",
        }
    else:
        enlarged = named + extras
        expressions = [solve(enlarged, value, p) for value in basis]
        require(all(row is not None for row in expressions), "Could not express the complete ambient basis")
        certificate = {
            "kind": "excess_upper_certificate", "feature": feature["id"], "answer": False,
            "threshold": threshold, "names": list(names),
            "extra_vectors": [list(value) for value in extras],
            "ambient_basis": [list(value) for value in basis],
            "basis_coefficients": [list(row) for row in expressions],
            "basis_cover": native["basis_certificate"],
            "check": "Fewer than threshold extra vectors, together with the named vectors, "
                     "express every vector of a certified complete ambient basis.",
            "scope": "the entire declared coordinate carrier",
        }
    require(verify_feature_certificate(feature, native, certificate), "Constructed certificate failed verification")
    return certificate


def verify_feature_certificate(feature: dict[str, Any], native: dict[str, Any],
                               certificate: dict[str, Any]) -> bool:
    """Verify native linear equalities; do not trust a computed rank or task result."""
    try:
        p, dimension, values, _ = native_data(native)
        data = feature["data"]
        names = data["names"]
        named = [values[name] for name in names]
        require(p == data["p"] and certificate["feature"] == feature["id"], "Certificate/source mismatch")
        require(certificate["names"] == names and type(certificate["answer"]) is bool,
                "Invalid certificate names or answer")
        if feature["kind"] == "linear_zero":
            require(certificate["kind"] == "named_linear_equality", "Wrong equality certificate kind")
            require(certificate["coefficients"] == data["coefficients"], "Linear coefficients changed")
            require(certificate["native_test"] ==
                    {"eq": [linear_term(data["coefficients"], names, p), "zero"]},
                    "Native equality recipe changed")
            return certificate["answer"] == (not any(combine(named, data["coefficients"], p, dimension)))
        require(feature["kind"] == "excess_ge", "Unknown vector observation")
        threshold = data["j"]
        require(certificate["threshold"] == threshold, "Threshold changed")
        if certificate["answer"]:
            if certificate["kind"] == "excess_lower_by_native_tests":
                witnesses = [vector(v, p, dimension) for v in certificate["witness_vectors"]]
                supplied = [vector(v, p, dimension) for v in certificate["sample_prefix"]]
                indices = certificate["witness_sample_indices"]
                require(len(witnesses) == len(indices) == threshold and
                        all(type(i) is int and 0 <= i < len(supplied) and supplied[i] == witness
                            for i, witness in zip(indices, witnesses)),
                        "Stream witnesses were not acquired from the recorded prefix")
                expected = []
                for i, witness in enumerate(witnesses):
                    generators = named + witnesses[:i]
                    for coefficients in product(range(p), repeat=len(generators)):
                        require(combine(generators, coefficients, p, dimension) != witness,
                                "A stream witness belongs to the preceding span")
                        expected.append({"witness": i, "coefficients": list(coefficients), "different": True})
                require(certificate["inequality_checks"] == expected and certificate["used_END"] is False,
                        "Stream certificate omits a native coefficient comparison")
                return True
            require(certificate["kind"] == "excess_lower_certificate", "Wrong lower certificate kind")
            witnesses = [vector(v, p, dimension) for v in certificate["witness_vectors"]]
            functionals = [vector(v, p, dimension) for v in certificate["annihilating_functionals"]]
            require(len(witnesses) == len(functionals) == threshold, "Wrong number of lower witnesses")
            for i, functional in enumerate(functionals):
                require(all(dot(functional, value, p) == 0 for value in named),
                        "A functional fails to annihilate a named vector")
                require(all(dot(functional, witness, p) == int(i == j)
                            for j, witness in enumerate(witnesses)),
                        "The witness/functionals matrix is not the identity")
        else:
            if certificate["kind"] == "excess_upper_by_exhaustion":
                extras = [vector(v, p, dimension) for v in certificate["extra_vectors"]]
                require(len(extras) < threshold, "Exhaustive upper certificate uses too many extra vectors")
                coverage = certificate["coverage"]
                elements = [vector(v, p, dimension) for v in coverage["elements"]]
                require(coverage["kind"] == "all_coordinate_vectors" and coverage["p"] == p and
                        coverage["dimension"] == dimension and coverage["END"] is True and
                        coverage["scope"] == "whole_model" and
                        elements == list(product(range(p), repeat=dimension)),
                        "The enumeration certificate is not complete for the entire native model")
                expressions = certificate["element_coefficients"]
                require(len(expressions) == len(elements), "An enumerated element has no coefficient witness")
                require(all(combine(named + extras, row, p, dimension) == value
                            for row, value in zip(expressions, elements)),
                        "An enumerated element is not expressed by the named values and extra vectors")
                return True
            require(certificate["kind"] == "excess_upper_certificate", "Wrong upper certificate kind")
            _, _, _, basis = native_data(native, complete_basis=True)
            require(certificate["basis_cover"] == native["basis_certificate"] and
                    certificate["ambient_basis"] == [list(v) for v in basis],
                    "Upper certificate has no authorized complete ambient basis")
            extras = [vector(v, p, dimension) for v in certificate["extra_vectors"]]
            require(len(extras) < threshold, "Upper certificate uses too many extra directions")
            coefficients = certificate["basis_coefficients"]
            require(len(coefficients) == len(basis), "Upper certificate omits an ambient basis vector")
            for basis_vector, row in zip(basis, coefficients):
                require(len(row) == len(named) + len(extras) and
                        combine(named + extras, row, p, dimension) == basis_vector,
                        "A claimed basis expression is false")
        return True
    except (ValueError, KeyError, TypeError, IndexError):
        return False


def change_coordinates(native: dict[str, Any], matrix: Sequence[Sequence[int]]) -> dict[str, Any]:
    """Apply an invertible linear coordinate change to names and ambient basis."""
    p, dimension, named, basis = native_data(native, complete_basis=True)
    rows = tuple(vector(row, p, dimension) for row in matrix)
    require(len(rows) == dimension and len(rref(rows, p, dimension)) == dimension,
            "Coordinate change must be an invertible square matrix")

    def transform(value: Vector) -> Vector:
        return tuple(dot(row, value, p) for row in rows)

    return make_native(p, {name: transform(value) for name, value in named.items()},
                       dimension, [transform(value) for value in basis])


def readback_upper_certificate(feature: dict[str, Any], native: dict[str, Any],
                               certificate: dict[str, Any], value: Sequence[int]) -> dict[str, Any]:
    """Use an upper certificate to express a fresh native vector visibly."""
    require(certificate.get("kind") == "excess_upper_certificate" and
            verify_feature_certificate(feature, native, certificate),
            "A checked ambient upper certificate is required")
    p, dimension, named_values, basis = native_data(native, complete_basis=True)
    target = vector(value, p, dimension)
    unit_coefficients = certificate["basis_cover"]["unit_coefficients"]
    coefficients_on_basis = combine(unit_coefficients, target, p, len(basis))
    names = certificate["names"]
    extras = [vector(v, p, dimension) for v in certificate["extra_vectors"]]
    coefficients = combine(certificate["basis_coefficients"], coefficients_on_basis,
                           p, len(names) + len(extras))
    labels = list(names)
    for i in range(len(extras)):
        label = "__extension_" + str(i)
        while label in labels:
            label = "_" + label
        labels.append(label)
    require(combine([named_values[name] for name in names] + extras, coefficients, p, dimension) == target,
            "Coefficient readback failed")
    return {"native_value": list(target), "labels": labels, "coefficients": list(coefficients),
            "native_expression": linear_term(coefficients, labels, p),
            "additional_native_marks": {label: list(v) for label, v in zip(labels[len(names):], extras)}}


def spanning_formula(names: Sequence[str], p: int, bound_name: str = "z") -> dict[str, Any]:
    """Build the native question; the adapter does not receive a spanning probe."""
    while bound_name in names:
        bound_name = "_" + bound_name
    return {"forall": [bound_name, {"or": [
        {"eq": [bound_name, linear_term(coefficients, names, p)]}
        for coefficients in product(range(p), repeat=len(names))
    ]}]}


def independence_formula(names: Sequence[str], p: int) -> dict[str, Any]:
    """Build a quantifier-free native question from coefficient equations."""
    return {"and": [
        {"neq": [linear_term(coefficients, names, p), "zero"]}
        for coefficients in product(range(p), repeat=len(names)) if any(coefficients)
    ]}


def evaluate_native_formula(formula: Any, native: dict[str, Any]) -> bool:
    """Direct whole-model finite FO evaluation, explicitly a richer baseline.

    This routine enumerates F_p^dimension. It must not be treated as an
    available observation under the named-only native access contract.
    """
    p, dimension, values, _ = native_data(native)
    universe = tuple(product(range(p), repeat=dimension))

    def read_term(term: Any, environment: dict[str, Vector]) -> Vector:
        names = list(environment)
        return combine([environment[name] for name in names],
                       term_coefficients(term, names, p), p, dimension)

    def evaluate(node: Any, environment: dict[str, Vector]) -> bool:
        if type(node) is bool:
            return node
        require(isinstance(node, dict) and len(node) == 1, "Invalid formula")
        operation, arguments = next(iter(node.items()))
        if operation in {"eq", "neq"}:
            require(len(arguments) == 2, "Equality needs two native terms")
            equal = read_term(arguments[0], environment) == read_term(arguments[1], environment)
            return equal if operation == "eq" else not equal
        if operation == "not":
            return not evaluate(arguments, environment)
        if operation == "and":
            return all(evaluate(child, environment) for child in arguments)
        if operation == "or":
            return any(evaluate(child, environment) for child in arguments)
        if operation == "implies":
            require(len(arguments) == 2, "Implication needs two formulas")
            return not evaluate(arguments[0], environment) or evaluate(arguments[1], environment)
        if operation in {"exists", "forall"}:
            name, body = arguments
            outcomes = (evaluate(body, {**environment, name: value}) for value in universe)
            return any(outcomes) if operation == "exists" else all(outcomes)
        raise ValueError("Unknown formula connective: " + str(operation))

    return evaluate(formula, values)
