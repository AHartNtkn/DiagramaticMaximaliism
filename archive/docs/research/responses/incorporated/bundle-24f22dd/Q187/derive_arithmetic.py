#!/usr/bin/env python3
"""Exact native-law-to-certificate compiler for Q187.

Usage:
    python derive_arithmetic.py native.json certificate.json
    python derive_arithmetic.py --self-test

The native JSON must have exactly four fields:
  increments: a list of vectors, in the same dimension as start and target;
  start, target: nonempty vectors;
  coefficients: "Z", "Q", "Q_nonnegative", or "N".
Numbers must be JSON integers or exact integer/fraction strings such as "-3/2".
JSON floating-point numbers, booleans, duplicate keys, and unknown fields fail.
The first three coefficient laws admit an empty increments list.  "N" requires
a nonempty list of strictly positive one-dimensional integer increments.

derive(data) returns a JSON-compatible result.  verify_certificate(data, result)
checks its mathematical conclusion without repeating the discovery search and
raises CertificateError on failure.  Rational labels are serialized as strings.

The mathematical ingredients are standard: Smith normal form, Gaussian
elimination, conic support reduction and Farkas separation, and the Apéry /
Frobenius residue graph.  This module claims no new algorithm for those tasks.
SymPy is needed only for Smith decomposition and exact determinant checks.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
from heapq import heappop, heappush
from itertools import combinations
import json
from math import gcd, lcm
from pathlib import Path
import random
import re
import sys
from typing import Any


SCHEMA = "q187-arithmetic-certificate-v1"
_RATIONAL = re.compile(r"[+-]?\d+(?:/[+-]?\d+)?\Z")
_FIELDS = {"increments", "start", "target", "coefficients"}
_LAWS = {"Z", "Q", "Q_nonnegative", "N"}


class InputError(ValueError):
    """The supplied native brief is outside the declared input syntax/domain."""


class CertificateError(ValueError):
    """A purported certificate fails an exact check."""


def _need(condition: bool, message: str) -> None:
    if not condition:
        raise CertificateError(message)


def _q(value: Any, where: str = "number") -> Fraction:
    if isinstance(value, bool):
        raise InputError(f"{where}: booleans are not rational numbers")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str) and _RATIONAL.fullmatch(value):
        parts = value.split("/")
        denominator = int(parts[1]) if len(parts) == 2 else 1
        if denominator == 0:
            raise InputError(f"{where}: zero denominator")
        return Fraction(int(parts[0]), denominator)
    raise InputError(f"{where}: expected an integer or exact integer/fraction string")


def _parse(data: Any) -> tuple[list[list[Fraction]], list[Fraction], list[Fraction], str]:
    if not isinstance(data, dict):
        raise InputError("the native brief must be a JSON object")
    if any(not isinstance(key, str) for key in data):
        raise InputError("native field names must be strings")
    if set(data) != _FIELDS:
        missing = sorted(_FIELDS - set(data))
        extra = sorted(set(data) - _FIELDS)
        raise InputError(f"native fields differ: missing={missing}; unknown={extra}")
    law = data["coefficients"]
    if not isinstance(law, str) or law not in _LAWS:
        raise InputError("coefficients must be Z, Q, Q_nonnegative, or N")
    if not isinstance(data["start"], list) or not data["start"]:
        raise InputError("start must be a nonempty vector")
    n = len(data["start"])
    if not isinstance(data["target"], list) or len(data["target"]) != n:
        raise InputError("target must be a vector with the same dimension as start")
    start = [_q(x, f"start[{i}]") for i, x in enumerate(data["start"])]
    target = [_q(x, f"target[{i}]") for i, x in enumerate(data["target"])]
    raw = data["increments"]
    if not isinstance(raw, list):
        raise InputError("increments must be a list of vectors")
    increments = []
    for j, vector in enumerate(raw):
        if not isinstance(vector, list) or len(vector) != n:
            raise InputError(f"increments[{j}] must have dimension {n}")
        increments.append([_q(x, f"increments[{j}][{i}]") for i, x in enumerate(vector)])
    if law == "N" and (
        n != 1 or not increments
        or any(v[0].denominator != 1 or v[0] <= 0 for v in increments)
    ):
        raise InputError("N requires a nonempty list of positive 1D integer increments")
    return increments, start, target, law


def _serial(value: Any) -> Any:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {key: _serial(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serial(item) for item in value]
    return value


def _matrix(increments: list[list[Fraction]], n: int) -> list[list[Fraction]]:
    return [[vector[i] for vector in increments] for i in range(n)]


def _identity(n: int) -> list[list[Fraction]]:
    return [[Fraction(i == j) for j in range(n)] for i in range(n)]


def _mv(matrix: list[list[Fraction]], vector: list[Fraction]) -> list[Fraction]:
    return [sum((a * b for a, b in zip(row, vector)), Fraction(0)) for row in matrix]


def _mm(left: list[list[Fraction]], right: list[list[Fraction]], columns: int) -> list[list[Fraction]]:
    return [[sum((left[i][h] * right[h][j] for h in range(len(right))), Fraction(0))
             for j in range(columns)] for i in range(len(left))]


def _dot(left: list[Fraction], right: list[Fraction]) -> Fraction:
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def _rref(matrix: list[list[Fraction]]) -> tuple[list[list[Fraction]], list[list[Fraction]], list[int], dict[str, int]]:
    """Return R,E,pivots with R=E*A, tracking exact elementary row operations."""
    n = len(matrix)
    k = len(matrix[0]) if n else 0
    reduced = [row[:] for row in matrix]
    transform = _identity(n)
    pivots: list[int] = []
    count = {"pivot_candidate_tests": 0, "row_swaps": 0, "row_normalizations": 0,
             "row_eliminations": 0, "field_operations": 0}
    row = 0
    for column in range(k):
        if row == n:
            break
        chosen = None
        for candidate in range(row, n):
            count["pivot_candidate_tests"] += 1
            if reduced[candidate][column]:
                chosen = candidate
                break
        if chosen is None:
            continue
        if chosen != row:
            reduced[chosen], reduced[row] = reduced[row], reduced[chosen]
            transform[chosen], transform[row] = transform[row], transform[chosen]
            count["row_swaps"] += 1
        pivot = reduced[row][column]
        if pivot != 1:
            reduced[row] = [x / pivot for x in reduced[row]]
            transform[row] = [x / pivot for x in transform[row]]
            count["row_normalizations"] += 1
            count["field_operations"] += k + n
        for other in range(n):
            if other == row:
                continue
            factor = reduced[other][column]
            if factor:
                reduced[other] = [x - factor * y for x, y in zip(reduced[other], reduced[row])]
                transform[other] = [x - factor * y for x, y in zip(transform[other], transform[row])]
                count["row_eliminations"] += 1
                count["field_operations"] += 2 * (k + n)
        pivots.append(column)
        row += 1
    return reduced, transform, pivots, count


def _kernel(reduced: list[list[Fraction]], pivots: list[int], k: int) -> list[list[Fraction]]:
    result = []
    pivot_set = set(pivots)
    for free in range(k):
        if free not in pivot_set:
            vector = [Fraction(0)] * k
            vector[free] = Fraction(1)
            for row, pivot in enumerate(pivots):
                vector[pivot] = -reduced[row][free]
            result.append(vector)
    return result


def _integer(A: list[list[Fraction]], b: list[Fraction]) -> dict[str, Any]:
    from sympy import ZZ
    from sympy.polys.matrices import DomainMatrix
    from sympy.polys.matrices.normalforms import smith_normal_decomp

    n, k = len(A), len(A[0])
    scale = 1
    for value in [x for row in A for x in row] + b:
        scale = lcm(scale, value.denominator)
    integer_matrix = [[int(scale * x) for x in row] for row in A]
    integer_displacement = [int(scale * x) for x in b]
    domain_matrix = DomainMatrix([[ZZ(x) for x in row] for row in integer_matrix], (n, k), ZZ)
    dm, um, vm = smith_normal_decomp(domain_matrix)
    D = [[int(x) for x in row] for row in dm.to_Matrix().tolist()]
    U = [[int(x) for x in row] for row in um.to_Matrix().tolist()]
    V = [[int(x) for x in row] for row in vm.to_Matrix().tolist()]
    transformed = [int(x) for x in _mv(U, integer_displacement)]
    rank = sum(D[i][i] != 0 for i in range(min(n, k)))
    invariants = []
    obstruction = None
    for i in range(n):
        functional = [scale * x for x in U[i]]
        if i < rank:
            modulus = D[i][i]
            residue = transformed[i] % modulus
            check = {"row": i, "kind": "residue", "modulus": modulus,
                     "functional": functional, "target_value": transformed[i],
                     "target_residue": residue, "satisfied": residue == 0}
        else:
            check = {"row": i, "kind": "equality", "functional": functional,
                     "target_value": transformed[i], "required_value": 0,
                     "satisfied": transformed[i] == 0}
        invariants.append(check)
        if not check["satisfied"] and obstruction is None:
            obstruction = check.copy()
    witness = None
    if obstruction is None:
        normal_coefficients = [0] * k
        for i in range(rank):
            normal_coefficients[i] = transformed[i] // D[i][i]
        witness = [int(x) for x in _mv(V, normal_coefficients)]
    return {
        "status": "reachable" if witness is not None else "unreachable",
        "construction": "smith_quotient",
        "certificate": {"scale": scale, "integer_matrix": integer_matrix,
            "integer_displacement": integer_displacement, "D": D, "U": U, "V": V,
            "transformed_displacement": transformed, "rank": rank,
            "invariants": invariants, "witness": witness, "obstruction": obstruction},
        "meaning": {
            "native_displacement": "b = target - start; columns of A are the supplied increments",
            "coordinate_map": "p(s) = U * scale * (s - start), on the grid scale*(s-start) in Z^n",
            "same_cyclic_slot": "row i<rank has the same residue modulo D[i,i]",
            "same_free_position": "row i>=rank has the same exact integer value",
            "legal_step": "each increment preserves every cyclic residue and every free value",
            "test": "target is reachable exactly when every displayed residue is 0 and every free value is 0",
            "witness": "entry j is the signed integer coefficient of increments[j]; inverse legal moves implement negative entries",
            "precision": "cyclic identity and exact labels, not approximately equal geometric lengths"},
        "counters": {"smith_library_calls": 1, "smith_elementary_operations": None,
                     "smith_elementary_operations_note": "not instrumented by SymPy",
                     "invariants_checked": n},
        "bounds": {"invariant_rows": n, "nontrivial_cyclic_rows": sum(D[i][i] > 1 for i in range(rank)),
                   "free_rows": n-rank,
                   "expanded_cyclic_slots": sum(D[i][i] for i in range(rank) if D[i][i] > 1),
                   "witness_coefficients": k}}


def _rational(A: list[list[Fraction]], b: list[Fraction]) -> dict[str, Any]:
    n, k = len(A), len(A[0])
    R, E, pivots, counts = _rref(A)
    transformed = _mv(E, b)
    rank = len(pivots)
    left_null_basis = E[rank:]
    obstruction = None
    for i in range(rank, n):
        if transformed[i]:
            obstruction = {"row": i, "functional": E[i], "target_value": transformed[i],
                           "generator_values": _mv([[A[h][j] for h in range(n)] for j in range(k)], E[i])}
            break
    witness = None
    if obstruction is None:
        witness = [Fraction(0)] * k
        for i, pivot in enumerate(pivots):
            witness[pivot] = transformed[i]
    return {
        "status": "reachable" if witness is not None else "unreachable",
        "construction": "rational_span",
        "certificate": {"reduced_matrix": R, "row_transform": E,
            "transformed_displacement": transformed, "pivot_columns": pivots, "rank": rank,
            "left_null_basis": left_null_basis, "kernel_basis": _kernel(R, pivots, k),
            "witness": witness, "obstruction": obstruction},
        "meaning": {
            "native_displacement": "b = target - start; columns of A are the supplied increments",
            "coordinate_map": "p(s) = E * (s - start)",
            "same_free_position": "rows rank,...,n-1 have the same exact rational value",
            "legal_step": "every rational multiple of an increment preserves those free coordinates",
            "test": "target is reachable exactly when all free coordinates are 0",
            "witness": "entry j is the signed rational coefficient of increments[j]",
            "precision": "exact coordinate labels establish equality; finite-resolution proximity does not"},
        "counters": {"gaussian_calls": 1, **counts},
        "bounds": {"residual_coordinate_rows": n-rank, "witness_nonzero_coefficients_at_most": rank,
                   "kernel_basis_vectors": k-rank}}


def _normalize_inequalities(inequalities: list[tuple[tuple[Fraction, ...], Fraction]], dimension: int
                           ) -> tuple[list[tuple[tuple[Fraction, ...], Fraction]], bool]:
    """Keep strongest normalized row for each left side; flag a false constant row."""
    strongest: dict[tuple[Fraction, ...], Fraction] = {}
    for coefficients, rhs in inequalities:
        if len(coefficients) != dimension:
            raise ArithmeticError("incorrect internal Fourier-Motzkin dimension")
        denominator = 1
        for value in coefficients + (rhs,):
            denominator = lcm(denominator, value.denominator)
        integers = [int(value * denominator) for value in coefficients + (rhs,)]
        divisor = 0
        for value in integers[:-1]:
            divisor = gcd(divisor, abs(value))
        if divisor == 0:
            if integers[-1] > 0:
                return [], False
            continue
        # Normalize the left side only.  Retaining a rational RHS makes rows
        # with identical left sides comparable even when their RHSs differ.
        left = tuple(Fraction(value, divisor) for value in integers[:-1])
        right = Fraction(integers[-1], divisor)
        if left not in strongest or right > strongest[left]:
            strongest[left] = right
    return sorted(strongest.items()), True


def _fourier_motzkin(inequalities: list[tuple[tuple[Fraction, ...], Fraction]], dimension: int
                    ) -> tuple[list[Fraction] | None, dict[str, Any]]:
    """Solve c*x >= d over Q by exact elimination and back substitution."""
    current, feasible = _normalize_inequalities(inequalities, dimension)
    stages = []
    counts: dict[str, Any] = {"input_constraints": len(inequalities),
        "normalized_input_constraints": len(current), "generated_pairs": 0,
        "maximum_active_constraints": len(current), "elimination_stages": []}
    if not feasible:
        return None, counts
    for remaining in range(dimension, 0, -1):
        stages.append(current)
        positive = [(c, d) for c, d in current if c[-1] > 0]
        negative = [(c, d) for c, d in current if c[-1] < 0]
        zero = [(c[:-1], d) for c, d in current if c[-1] == 0]
        projected = list(zero)
        for pc, pd in positive:
            for nc, nd in negative:
                pp, nn = pc[-1], -nc[-1]
                coefficients = tuple(pc[i]/pp + nc[i]/nn for i in range(remaining-1))
                projected.append((coefficients, pd/pp + nd/nn))
        pairs = len(positive) * len(negative)
        counts["generated_pairs"] += pairs
        following, feasible = _normalize_inequalities(projected, remaining-1)
        counts["elimination_stages"].append({"variables_before": remaining,
            "constraints_before": len(current), "positive": len(positive),
            "negative": len(negative), "zero": len(zero), "pairs_generated": pairs,
            "constraints_after": len(following), "consistent": feasible})
        counts["maximum_active_constraints"] = max(counts["maximum_active_constraints"], len(projected))
        if not feasible:
            return None, counts
        current = following
    solution: list[Fraction] = []
    for rows in reversed(stages):
        lower = None
        upper = None
        for coefficients, rhs in rows:
            residual = rhs - _dot(list(coefficients[:-1]), solution)
            coefficient = coefficients[-1]
            if coefficient > 0:
                bound = residual/coefficient
                lower = bound if lower is None else max(lower, bound)
            elif coefficient < 0:
                bound = residual/coefficient
                upper = bound if upper is None else min(upper, bound)
            elif residual > 0:
                raise ArithmeticError("Fourier-Motzkin back substitution violated a constant row")
        if lower is not None and upper is not None and lower > upper:
            raise ArithmeticError("Fourier-Motzkin back substitution has crossed bounds")
        value = Fraction(0)
        if lower is not None and value < lower:
            value = lower
        if upper is not None and value > upper:
            value = upper
        solution.append(value)
    if any(_dot(list(c), solution) < d for c, d in inequalities):
        raise ArithmeticError("Fourier-Motzkin returned a point outside the original system")
    return solution, counts


def _cone(A: list[list[Fraction]], b: list[Fraction]) -> dict[str, Any]:
    n, k = len(A), len(A[0])
    _, _, pivots, initial_counts = _rref(A)
    rank = len(pivots)
    tested = 0
    dependent = 0
    gaussian_operations = initial_counts["field_operations"]
    witness = None
    chosen_support = None
    for size in range(rank+1):
        for support_tuple in combinations(range(k), size):
            tested += 1
            support = list(support_tuple)
            submatrix = [[row[j] for j in support] for row in A]
            R, E, subpivots, counts = _rref(submatrix)
            gaussian_operations += counts["field_operations"]
            if len(subpivots) != size:
                dependent += 1
                continue
            transformed = _mv(E, b)
            if any(transformed[i] for i in range(size, n)):
                continue
            values = transformed[:size]
            if any(value < 0 for value in values):
                continue
            witness = [Fraction(0)] * k
            for j, value in zip(support, values):
                witness[j] = value
            chosen_support = [j for j in support if witness[j] != 0]
            break
        if witness is not None:
            break
    dual = None
    pairings = None
    target_pairing = None
    fm_counts: dict[str, Any] | None = None
    if witness is None:
        inequalities = [(tuple(A[i][j] for i in range(n)), Fraction(0)) for j in range(k)]
        inequalities += [(tuple(b), Fraction(-1)), (tuple(-x for x in b), Fraction(1))]
        dual, fm_counts = _fourier_motzkin(inequalities, n)
        if dual is None:
            raise ArithmeticError("support enumeration and exact Farkas alternative disagree")
        pairings = [sum((dual[i]*A[i][j] for i in range(n)), Fraction(0)) for j in range(k)]
        target_pairing = _dot(dual, b)
    return {
        "status": "reachable" if witness is not None else "unreachable",
        "construction": "nonnegative_rational_cone",
        "certificate": {"rank": rank, "witness": witness, "support": chosen_support,
            "dual": dual, "dual_pairings": pairings, "target_pairing": target_pairing},
        "meaning": {
            "native_displacement": "b = target - start; columns of A are the supplied increments",
            "dual_height": "if a separator is returned, height(s) = dual dot (s-start)",
            "baseline": "height 0 denotes the starting state and the kernel of the separator",
            "at_or_above": "every permitted nonnegative rational combination has height >= 0",
            "below_baseline": "the target has certified height -1, so no permitted combination reaches it",
            "witness": "if a witness is returned, its nonnegative coefficients give an explicit sum of the increments",
            "precision": "height has order semantics; rank-compressing heights preserves order but not metric addition"},
        "counters": {"supports_tested": tested, "dependent_supports_rejected": dependent,
                     "gaussian_calls": tested+1, "gaussian_field_operations": gaussian_operations,
                     "fourier_motzkin": fm_counts},
        "bounds": {"support_size_at_most": rank,
                   "dual_height_marks_at_most": k+2,
                   "fourier_motzkin_initial_constraints": k+2,
                   "fourier_motzkin_variables": n,
                   "fourier_motzkin_constraint_recurrence": "M_next <= M + floor(M*M/4), before duplicate removal"}}


def _monoid(A: list[list[Fraction]], b: list[Fraction]) -> dict[str, Any]:
    generators = [int(x) for x in A[0]]
    k = len(generators)
    modulus = min(generators)
    base_index = generators.index(modulus)
    thresholds: list[int | None] = [None] * modulus
    thresholds[0] = 0
    predecessors: list[dict[str, int] | None] = [None] * modulus
    queue = [(0, 0)]
    popped = stale = scanned = updates = 0
    while queue:
        distance, residue = heappop(queue)
        popped += 1
        if thresholds[residue] != distance:
            stale += 1
            continue
        for j, step in enumerate(generators):
            scanned += 1
            destination = (residue+step) % modulus
            proposed = distance+step
            old = thresholds[destination]
            if old is None or proposed < old:
                thresholds[destination] = proposed
                predecessors[destination] = {"residue": residue, "increment": j}
                heappush(queue, (proposed, destination))
                updates += 1
    reachable = [r for r, value in enumerate(thresholds) if value is not None]
    bellman = []
    for residue, distance in enumerate(thresholds):
        for j, step in enumerate(generators):
            destination = (residue+step) % modulus
            target_distance = thresholds[destination]
            if distance is not None:
                if target_distance is None:
                    raise ArithmeticError("reachable residues are not closed under a legal increment")
                slack = distance+step-target_distance
            else:
                slack = None
            bellman.append({"source": residue, "increment": j, "destination": destination,
                            "source_reachable": distance is not None, "slack": slack})
    target = b[0]
    residue = int(target) % modulus if target.denominator == 1 else None
    threshold = thresholds[residue] if residue is not None else None
    witness = None
    obstruction = None
    if residue is None:
        obstruction = {"kind": "noninteger_displacement", "value": target,
                       "denominator": target.denominator}
    elif threshold is None:
        obstruction = {"kind": "unreachable_residue", "residue": residue}
    elif target < threshold:
        obstruction = {"kind": "below_threshold", "residue": residue,
                       "target_value": int(target), "threshold": threshold,
                       "shortfall": threshold-int(target)}
    else:
        witness = [0] * k
        current = residue
        while current != 0:
            predecessor = predecessors[current]
            if predecessor is None:
                raise ArithmeticError("a finite residue has no predecessor path")
            witness[predecessor["increment"]] += 1
            current = predecessor["residue"]
        witness[base_index] += (int(target)-threshold)//modulus
    return {
        "status": "reachable" if witness is not None else "unreachable",
        "construction": "positive_integer_thresholds",
        "certificate": {"modulus": modulus, "thresholds": thresholds,
            "predecessors": predecessors, "reachable_residues": reachable,
            "bellman": bellman, "target_displacement": target,
            "target_residue": residue, "witness": witness, "obstruction": obstruction},
        "meaning": {
            "column": "column r denotes displacements congruent to r modulo min(increments)",
            "threshold": "the first reachable displacement in column r; null denotes an unreachable residue",
            "upward_progression": "w_r + modulus*N, not an interval of real numbers",
            "height": "ordinary numerical order; the target must be integral and at or above its threshold",
            "predecessor_edge": "one supplied increment realizes the equality between predecessor distance and threshold",
            "bellman_comparison": "every finite threshold plus every supplied increment is at or above the destination threshold",
            "witness": "entry j is the nonnegative integer number of uses of increments[j]",
            "precision": "rank-compressed height preserves order only; exact labels and arithmetic certify each addition"},
        "counters": {"heap_entries_popped": popped, "stale_heap_entries": stale,
                     "residues_processed": popped-stale, "edges_scanned": scanned,
                     "distance_updates": updates, "bellman_rows": len(bellman)},
        "bounds": {"residue_columns": modulus, "reachable_columns": len(reachable),
                   "directed_edges": modulus*k, "shortest_path_edges_at_most": modulus-1,
                   "finite_threshold_at_most": (modulus-1)*max(generators),
                   "witness_coefficients": k}}


def _labels(value: Any) -> dict[str, int | str]:
    numbers: list[Fraction] = []
    def visit(item: Any) -> None:
        if isinstance(item, bool) or item is None:
            return
        if isinstance(item, int):
            numbers.append(Fraction(item))
        elif isinstance(item, str) and _RATIONAL.fullmatch(item):
            numbers.append(_q(item))
        elif isinstance(item, list):
            for child in item:
                visit(child)
        elif isinstance(item, dict):
            for child in item.values():
                visit(child)
    visit(value)
    return {"scope": "numeric scalar entries in native plus certificate, including repeated entries",
        "numeric_scalar_entries": len(numbers),
        "maximum_numerator_bits": max((max(1, abs(x.numerator).bit_length()) for x in numbers), default=0),
        "maximum_denominator_bits": max((x.denominator.bit_length() for x in numbers), default=0),
        "maximum_exact_label_characters": max((len(str(x)) for x in numbers), default=0),
        "total_exact_label_characters": sum(len(str(x)) for x in numbers)}


def derive(data: Any) -> dict[str, Any]:
    """Compile a native brief, then recheck the exported exact certificate."""
    increments, start, target, law = _parse(data)
    A = _matrix(increments, len(start))
    b = [t-s for s, t in zip(start, target)]
    compiler = {"Z": _integer, "Q": _rational, "Q_nonnegative": _cone, "N": _monoid}[law]
    result = compiler(A, b)
    result["schema"] = SCHEMA
    result["native"] = {"increments": increments, "start": start, "target": target, "coefficients": law}
    result = _serial(result)
    result["label_resources"] = _labels({"native": result["native"], "certificate": result["certificate"]})
    verify_certificate(data, result)
    return result


def _read_vector(raw: Any, size: int, name: str) -> list[Fraction]:
    _need(isinstance(raw, list) and len(raw) == size, f"{name} has incorrect dimension")
    try:
        return [_q(x, name) for x in raw]
    except InputError as error:
        raise CertificateError(str(error)) from error


def _read_matrix(raw: Any, rows: int, columns: int, name: str) -> list[list[Fraction]]:
    _need(isinstance(raw, list) and len(raw) == rows, f"{name} has incorrect row count")
    return [_read_vector(row, columns, name) for row in raw]


def _determinant(matrix: list[list[Fraction]]) -> Fraction:
    from sympy import Matrix, Rational
    if not matrix:
        return Fraction(1)
    value = Matrix([[Rational(x.numerator, x.denominator) for x in row] for row in matrix]).det()
    return Fraction(int(value.p), int(value.q))


def verify_certificate(data: Any, result: Any) -> None:
    """Verify the conclusion and the native-to-coordinate equations.

    This verifier checks certificates, not optimality or measured running time.
    In particular, it does not rerun Smith search, cone support enumeration,
    Fourier-Motzkin elimination, or Dijkstra's algorithm.
    It checks mathematical certificate fields; it does not parse the prose
    legend or independently measure the reported construction counters.
    """
    increments, start, target, law = _parse(data)
    n, k = len(start), len(increments)
    A = _matrix(increments, n)
    b = [t-s for s, t in zip(start, target)]
    _need(isinstance(result, dict) and result.get("schema") == SCHEMA, "incorrect certificate schema")
    _need(result.get("native") == _serial({"increments": increments, "start": start,
          "target": target, "coefficients": law}), "certificate is for a different native brief")
    status = result.get("status")
    _need(status in ("reachable", "unreachable"), "incorrect status")
    cert = result.get("certificate")
    _need(isinstance(cert, dict), "missing certificate")
    witness_raw = cert.get("witness")
    witness = None
    if witness_raw is not None:
        witness = _read_vector(witness_raw, k, "witness")
        _need(_mv(A, witness) == b, "witness does not produce target-start")
        if law in ("Z", "N"):
            _need(all(x.denominator == 1 for x in witness), "nonintegral witness for integer law")
        if law in ("N", "Q_nonnegative"):
            _need(all(x >= 0 for x in witness), "negative witness for nonnegative law")
    _need((witness is not None) == (status == "reachable"), "witness/status mismatch")
    if law == "Z":
        _need(result.get("construction") == "smith_quotient", "wrong construction for Z")
        scale = cert.get("scale")
        _need(isinstance(scale, int) and not isinstance(scale, bool) and scale > 0, "invalid scale")
        IA = _read_matrix(cert.get("integer_matrix"), n, k, "integer_matrix")
        ib = _read_vector(cert.get("integer_displacement"), n, "integer_displacement")
        _need(all(x.denominator == 1 for row in IA for x in row) and all(x.denominator == 1 for x in ib), "scaled data are not integral")
        _need(IA == [[scale*x for x in row] for row in A] and ib == [scale*x for x in b], "incorrect denominator clearing")
        D = _read_matrix(cert.get("D"), n, k, "D")
        U = _read_matrix(cert.get("U"), n, n, "U")
        V = _read_matrix(cert.get("V"), k, k, "V")
        _need(all(x.denominator == 1 for matrix in (D, U, V) for row in matrix for x in row), "Smith data are not integer matrices")
        _need(abs(_determinant(U)) == 1 and abs(_determinant(V)) == 1, "Smith transforms are not unimodular")
        _need(_mm(_mm(U, IA, k), V, k) == D, "D != U*A*V")
        _need(all(D[i][j] == 0 for i in range(n) for j in range(k) if i != j), "D is not diagonal")
        diagonal = [D[i][i] for i in range(min(n, k))]
        rank = sum(x != 0 for x in diagonal)
        _need(all(x > 0 for x in diagonal[:rank]) and all(x == 0 for x in diagonal[rank:]), "Smith diagonal has invalid signs/order")
        _need(all(diagonal[i+1] % diagonal[i] == 0 for i in range(rank-1)), "Smith divisibility chain fails")
        _need(cert.get("rank") == rank, "incorrect Smith rank")
        transformed = _mv(U, ib)
        _need(_read_vector(cert.get("transformed_displacement"), n, "transformed_displacement") == transformed, "incorrect transformed displacement")
        invariants = cert.get("invariants")
        _need(isinstance(invariants, list) and len(invariants) == n, "missing invariant rows")
        checks = []
        for i, row in enumerate(invariants):
            _need(isinstance(row, dict) and row.get("row") == i, "incorrect invariant row index")
            _need(_read_vector(row.get("functional"), n, "functional") == [scale*x for x in U[i]], "incorrect invariant functional")
            _need(_q(row.get("target_value")) == transformed[i], "incorrect invariant target value")
            if i < rank:
                condition = transformed[i] % diagonal[i] == 0
                _need(row.get("kind") == "residue" and _q(row.get("modulus")) == diagonal[i], "incorrect residue modulus")
                _need(_q(row.get("target_residue")) == transformed[i] % diagonal[i], "incorrect residue")
            else:
                condition = transformed[i] == 0
                _need(row.get("kind") == "equality" and row.get("required_value") == 0, "incorrect free coordinate")
            _need(row.get("satisfied") is condition, "incorrect invariant comparison")
            checks.append(condition)
        _need(all(checks) == (status == "reachable"), "Smith invariants contradict status")
        expected_obstruction = next((row for row in invariants if not row["satisfied"]), None)
        _need(cert.get("obstruction") == expected_obstruction, "incorrect selected Smith obstruction")
    elif law == "Q":
        _need(result.get("construction") == "rational_span", "wrong construction for Q")
        R = _read_matrix(cert.get("reduced_matrix"), n, k, "reduced_matrix")
        E = _read_matrix(cert.get("row_transform"), n, n, "row_transform")
        _need(_determinant(E) != 0 and _mm(E, A, k) == R, "invalid rational row equivalence")
        actual_pivots = []
        zero_seen = False
        for i, row in enumerate(R):
            nonzero = [j for j, value in enumerate(row) if value]
            if not nonzero:
                zero_seen = True
                continue
            _need(not zero_seen, "nonzero row follows a zero row")
            pivot = nonzero[0]
            _need(not actual_pivots or pivot > actual_pivots[-1], "pivot columns are not increasing")
            _need(row[pivot] == 1 and all(R[h][pivot] == 0 for h in range(n) if h != i), "matrix is not reduced row echelon form")
            actual_pivots.append(pivot)
        rank = len(actual_pivots)
        _need(cert.get("rank") == rank and cert.get("pivot_columns") == actual_pivots, "incorrect rational rank/pivots")
        transformed = _mv(E, b)
        _need(_read_vector(cert.get("transformed_displacement"), n, "transformed_displacement") == transformed, "incorrect rational displacement")
        _need(_read_matrix(cert.get("left_null_basis"), n-rank, n, "left_null_basis") == E[rank:], "incorrect left-null basis")
        _need(_read_matrix(cert.get("kernel_basis"), k-rank, k, "kernel_basis") == _kernel(R, actual_pivots, k), "incorrect kernel basis")
        good = all(transformed[i] == 0 for i in range(rank, n))
        _need(good == (status == "reachable"), "rational residual contradicts status")
        obstruction = cert.get("obstruction")
        if good:
            _need(obstruction is None, "unexpected rational obstruction")
        else:
            i = next(i for i in range(rank, n) if transformed[i])
            _need(isinstance(obstruction, dict) and obstruction.get("row") == i, "incorrect rational obstruction row")
            _need(_read_vector(obstruction.get("functional"), n, "obstruction functional") == E[i], "incorrect rational separator")
            _need(_q(obstruction.get("target_value")) == transformed[i], "incorrect separator target value")
            _need(_read_vector(obstruction.get("generator_values"), k, "generator_values") == [Fraction(0)]*k, "nonzero generator value in rational separator")
    elif law == "Q_nonnegative":
        _need(result.get("construction") == "nonnegative_rational_cone", "wrong construction for Q_nonnegative")
        # The witness or dual is the certificate.  Rank/support counts are
        # auxiliary claims; checking rank here is cheap Gaussian verification.
        _, _, pivots, _ = _rref(A)
        rank = len(pivots)
        _need(cert.get("rank") == rank, "incorrect cone rank")
        if witness is not None:
            support = [j for j, value in enumerate(witness) if value]
            _need(cert.get("support") == support and len(support) <= rank, "incorrect conic support")
            _need(cert.get("dual") is None and cert.get("dual_pairings") is None and cert.get("target_pairing") is None, "unexpected dual alongside primal witness")
        else:
            _need(cert.get("support") is None, "unexpected support for failed membership")
            dual = _read_vector(cert.get("dual"), n, "dual")
            pairings = [sum((dual[i]*A[i][j] for i in range(n)), Fraction(0)) for j in range(k)]
            _need(all(value >= 0 for value in pairings), "dual is negative on an allowed increment")
            _need(_dot(dual, b) == -1, "dual is not normalized to -1 on target displacement")
            _need(_read_vector(cert.get("dual_pairings"), k, "dual_pairings") == pairings, "incorrect dual pairings")
            _need(_q(cert.get("target_pairing")) == -1, "incorrect reported target pairing")
    else:
        _need(result.get("construction") == "positive_integer_thresholds", "wrong construction for N")
        generators = [int(x) for x in A[0]]
        modulus = min(generators)
        _need(cert.get("modulus") == modulus, "incorrect modulus")
        thresholds = cert.get("thresholds")
        predecessors = cert.get("predecessors")
        _need(isinstance(thresholds, list) and len(thresholds) == modulus, "incorrect threshold count")
        _need(isinstance(predecessors, list) and len(predecessors) == modulus, "incorrect predecessor count")
        _need(thresholds[0] == 0 and predecessors[0] is None, "incorrect root threshold")
        for r, value in enumerate(thresholds):
            if value is None:
                _need(predecessors[r] is None, "unreachable residue has a predecessor")
                continue
            _need(isinstance(value, int) and not isinstance(value, bool) and value >= 0 and value % modulus == r, "invalid threshold value/residue")
            _need(value <= (modulus-1)*max(generators), "threshold exceeds simple-path bound")
            if r:
                p = predecessors[r]
                _need(isinstance(p, dict) and set(p) == {"residue", "increment"}, "invalid predecessor record")
                s, j = p["residue"], p["increment"]
                _need(isinstance(s, int) and not isinstance(s, bool) and 0 <= s < modulus
                      and isinstance(j, int) and not isinstance(j, bool) and 0 <= j < k, "invalid predecessor indices")
                _need(thresholds[s] is not None and thresholds[s]+generators[j] == value
                      and (s+generators[j]) % modulus == r, "predecessor does not realize threshold")
                _need(thresholds[s] < value, "predecessor path does not decrease")
        reached = [r for r, value in enumerate(thresholds) if value is not None]
        _need(cert.get("reachable_residues") == reached, "incorrect reachable residue set")
        rows = cert.get("bellman")
        _need(isinstance(rows, list) and len(rows) == modulus*k, "incomplete Bellman certificate")
        for r in range(modulus):
            for j, step in enumerate(generators):
                row = rows[r*k+j]
                s = (r+step) % modulus
                _need(isinstance(row, dict) and row.get("source") == r and row.get("increment") == j
                      and row.get("destination") == s, "incorrect Bellman edge")
                finite = thresholds[r] is not None
                _need(row.get("source_reachable") is finite, "incorrect Bellman source flag")
                if finite:
                    _need(thresholds[s] is not None, "finite residue set is not closed")
                    slack = thresholds[r]+step-thresholds[s]
                    _need(slack >= 0 and row.get("slack") == slack, "Bellman inequality fails")
                else:
                    _need(row.get("slack") is None, "vacuous Bellman edge has a numeric slack")
        value = b[0]
        _need(_q(cert.get("target_displacement")) == value, "incorrect monoid target displacement")
        residue = int(value) % modulus if value.denominator == 1 else None
        _need(cert.get("target_residue") == residue, "incorrect target residue")
        threshold = thresholds[residue] if residue is not None else None
        good = residue is not None and threshold is not None and value >= threshold
        _need(good == (status == "reachable"), "threshold test contradicts status")
        obstruction = cert.get("obstruction")
        if good:
            _need(obstruction is None, "unexpected monoid obstruction")
        elif residue is None:
            expected = {"kind": "noninteger_displacement", "value": str(value), "denominator": value.denominator}
            _need(obstruction == expected, "incorrect nonintegral obstruction")
        elif threshold is None:
            _need(obstruction == {"kind": "unreachable_residue", "residue": residue}, "incorrect residue obstruction")
        else:
            expected = {"kind": "below_threshold", "residue": residue, "target_value": int(value),
                        "threshold": threshold, "shortfall": threshold-int(value)}
            _need(obstruction == expected, "incorrect threshold obstruction")


def _no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise InputError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def _no_nonfinite(value: str) -> None:
    raise InputError(f"nonfinite JSON number is forbidden: {value}")


def load_native(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"),
                      object_pairs_hook=_no_duplicates, parse_constant=_no_nonfinite)


def self_test() -> dict[str, Any]:
    """Deterministic comparisons with bounded DP, determinants, and direct gcd."""
    rng = random.Random(187)
    checks = {"integer_gcd_cases": 0, "invertible_2D_cases": 0,
              "dependent_span_cases": 0, "known_cone_cases": 0,
              "monoid_DP_targets": 0, "fourier_motzkin_cases": 0,
              "edge_cases": 0, "invalid_inputs_rejected": 0,
              "tampered_certificates_rejected": 0}
    def brief(vectors: list[list[Any]], target: list[Any], law: str, start: list[Any] | None = None) -> dict[str, Any]:
        return {"increments": vectors, "start": start if start is not None else [0]*len(target),
                "target": target, "coefficients": law}
    def expect(data: dict[str, Any], expected: bool) -> dict[str, Any]:
        answer = derive(data)
        _need((answer["status"] == "reachable") == expected, f"self-test mismatch for {data}")
        return answer
    for _ in range(45):
        values = [rng.randint(-8, 8) for _ in range(rng.randrange(5))]
        target = rng.randint(-30, 30)
        divisor = 0
        for value in values:
            divisor = gcd(divisor, abs(value))
        expect(brief([[x] for x in values], [target], "Z"), target == 0 if divisor == 0 else target % divisor == 0)
        checks["integer_gcd_cases"] += 1
    for _ in range(45):
        while True:
            a, c, b, d = [rng.randint(-4, 4) for _ in range(4)]
            det = a*d-b*c
            if det:
                break
        x, y = [rng.randint(-10, 10) for _ in range(2)]
        u, v = Fraction(d*x-b*y, det), Fraction(a*y-c*x, det)
        vectors = [[a, c], [b, d]]
        expect(brief(vectors, [x, y], "Z"), u.denominator == v.denominator == 1)
        expect(brief(vectors, [x, y], "Q"), True)
        expect(brief(vectors, [x, y], "Q_nonnegative"), u >= 0 and v >= 0)
        checks["invertible_2D_cases"] += 3
    for _ in range(25):
        u, v = rng.randint(1, 5), rng.randint(-5, 5)
        scalars = [rng.randint(-5, 5) for _ in range(rng.randint(1, 4))]
        if not any(scalars):
            scalars[0] = 1
        vectors = [[s*u, s*v] for s in scalars]
        target = [rng.randint(-8, 8), rng.randint(-8, 8)]
        expect(brief(vectors, target, "Q"), u*target[1] == v*target[0])
        checks["dependent_span_cases"] += 1
    for _ in range(25):
        vectors = [[rng.randint(-4, 4), rng.randint(-4, 4)] for _ in range(rng.randint(1, 5))]
        weights = [Fraction(rng.randint(0, 4), rng.randint(1, 4)) for _ in vectors]
        target = [sum((weights[j]*vectors[j][i] for j in range(len(vectors))), Fraction(0)) for i in range(2)]
        expect(brief(vectors, [str(x) for x in target], "Q_nonnegative"), True)
        positive_vectors = [[rng.randint(0, 5), rng.randint(-5, 5)] for _ in range(rng.randint(0, 5))]
        expect(brief(positive_vectors, [-rng.randint(1, 5), rng.randint(-5, 5)], "Q_nonnegative"), False)
        checks["known_cone_cases"] += 2
    for _ in range(35):
        values = [rng.randint(1, 12) for _ in range(rng.randint(1, 5))]
        limit = max(80, (min(values)-1)*max(values))
        reachable = [False]*(limit+1)
        reachable[0] = True
        for t in range(1, limit+1):
            reachable[t] = any(t >= a and reachable[t-a] for a in values)
        targets = {-2, -1, 0, limit, rng.randint(0, limit), rng.randint(0, limit)}
        one = None
        for t in sorted(targets):
            one = expect(brief([[x] for x in values], [t], "N"), t >= 0 and reachable[t])
            checks["monoid_DP_targets"] += 1
        thresholds = one["certificate"]["thresholds"]
        modulus = min(values)
        for t in range(limit+1):
            w = thresholds[t % modulus]
            _need(reachable[t] == (w is not None and t >= w), "thresholds disagree with exhaustive bounded DP")
            checks["monoid_DP_targets"] += 1
    for dimension in (1, 2, 3):
        for _ in range(8):
            point = [Fraction(rng.randint(-4, 4), rng.randint(1, 3)) for _ in range(dimension)]
            rows = []
            for _ in range(7):
                row = tuple(Fraction(rng.randint(-3, 3)) for _ in range(dimension))
                rhs = _dot(list(row), point)-rng.randint(0, 4)
                rows.append((row, rhs))
            solution, _ = _fourier_motzkin(rows, dimension)
            _need(solution is not None and all(_dot(list(c), solution) >= d for c, d in rows), "FM lost a known feasible point")
            checks["fourier_motzkin_cases"] += 1
    solution, _ = _fourier_motzkin([((Fraction(1),), Fraction(1)), ((Fraction(-1),), Fraction(0))], 1)
    _need(solution is None, "FM failed to reject crossed bounds")
    checks["fourier_motzkin_cases"] += 1
    for law in ("Z", "Q", "Q_nonnegative"):
        expect(brief([], [0, 0], law), True)
        expect(brief([], [1, -2], law), False)
        expect(brief([[0, 0]], [0, 0], law), True)
        expect(brief([[0, 0]], [0, 1], law), False)
        checks["edge_cases"] += 4
    expect(brief([["1/2"]], ["3/2"], "Z"), True)
    expect(brief([["1/2"]], ["1/3"], "Z"), False)
    expect(brief([["2/3"], ["5/7"]], ["1/11"], "Q_nonnegative"), True)
    expect(brief([[2], [3]], ["3/2"], "N", ["1/2"]), False)
    expect(brief([[2], [3]], ["7/2"], "N", ["1/2"]), True)
    expect(brief([[2], [3]], ["1/2"], "N"), False)
    checks["edge_cases"] += 6
    good = brief([[1]], [1], "Z")
    malformed = [None, [], {}, {**good, "extra": 1}, {key: value for key, value in good.items() if key != "start"},
                 {**good, "start": []}, {**good, "target": [1, 2]}, {**good, "increments": [[1, 2]]},
                 {**good, "increments": [1]}, {**good, "target": [True]}, {**good, "target": [0.5]},
                 {**good, "target": ["1/0"]}, {**good, "target": ["1.5"]}, {**good, "coefficients": "R"},
                 brief([], [0], "N"), brief([[-1]], [0], "N"), brief([[1, 2]], [0, 0], "N")]
    for data in malformed:
        try:
            derive(data)
        except InputError:
            checks["invalid_inputs_rejected"] += 1
        else:
            raise CertificateError(f"invalid input accepted: {data}")
    for encoded in ('{"start": [0], "start": [1]}', '{"target": [NaN]}'):
        try:
            json.loads(encoded, object_pairs_hook=_no_duplicates, parse_constant=_no_nonfinite)
        except InputError:
            checks["invalid_inputs_rejected"] += 1
        else:
            raise CertificateError("invalid JSON extension accepted")
    tamper_inputs = [brief([[2, 1], [1, 2]], [1, 0], law) for law in ("Z", "Q", "Q_nonnegative")]
    tamper_inputs.append(brief([[6], [9], [20]], [43], "N"))
    for data in tamper_inputs:
        answer = derive(data)
        altered = json.loads(json.dumps(answer))
        if altered["status"] == "reachable":
            altered["certificate"]["witness"][0] = "999"
        elif data["coefficients"] == "Z":
            altered["certificate"]["D"][0][0] += 1
        elif data["coefficients"] == "Q_nonnegative":
            altered["certificate"]["dual"] = ["0", "0"]
        else:
            altered["certificate"]["thresholds"][1] += 6
        try:
            verify_certificate(data, altered)
        except CertificateError:
            checks["tampered_certificates_rejected"] += 1
        else:
            raise CertificateError("tampered certificate accepted")
    return {"status": "passed", "seed": 187, "checks": checks,
            "total_checks": sum(checks.values()),
            "comparators": ["one-dimensional gcd membership", "2x2 determinant formulas",
                            "rank-one collinearity", "known primal/dual cone instances",
                            "bounded exhaustive nonnegative-integer DP", "known-feasible rational inequalities"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="native JSON input")
    parser.add_argument("output", nargs="?", help="certificate JSON output")
    parser.add_argument("--self-test", action="store_true", help="run deterministic exact verification")
    args = parser.parse_args(argv)
    if args.self_test:
        if args.input or args.output:
            parser.error("--self-test takes no input/output paths")
        print(json.dumps(self_test(), indent=2, sort_keys=True))
        return 0
    if args.input is None or args.output is None:
        parser.error("supply native.json and certificate.json, or --self-test")
    try:
        result = derive(load_native(args.input))
        Path(args.output).write_text(json.dumps(result, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    except (InputError, CertificateError, OSError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
