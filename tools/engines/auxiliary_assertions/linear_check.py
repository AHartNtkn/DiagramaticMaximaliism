"""Check generation of a residue coset or affine image and its equations."""
from __future__ import annotations

from fractions import Fraction
from typing import Sequence


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def integer(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def validate_modular_source(m: int, start: int, steps: Sequence[int]) -> None:
    require(integer(m) and m >= 1, "modulus must be a positive integer")
    require(integer(start), "start must be an integer")
    require(all(integer(s) for s in steps), "all increments must be integers")


def check_modular_certificate(
    m: int, steps: Sequence[int], certificate: dict[str, object]
) -> bool:
    """Check exact subgroup generation without calling gcd or graph search."""
    validate_modular_source(m, 0, steps)
    g = certificate.get("g")
    coefficients = certificate.get("bezout")
    if not integer(g) or g <= 0:
        return False
    if not isinstance(coefficients, list) or len(coefficients) != len(steps) + 1:
        return False
    if not all(integer(c) for c in coefficients):
        return False
    values = [m, *steps]
    return (
        all(v % g == 0 for v in values)
        and sum(c * v for c, v in zip(coefficients, values)) == g
    )


def verify_core_modular_query(
    source: dict[str, object], certificate: dict[str, object], query: dict[str, object],
    expected_target: int | None = None,
) -> bool:
    """Inspect a fresh query without invoking the producer's query checker."""
    try:
        m, start, steps = source["modulus"], source["start"], source["increments"]
        validate_modular_source(m, start, steps)
        g, target = certificate["gcd"], query["target"]
        require(integer(g) and g > 0, "query certificate gcd must be positive")
        require(integer(target) and 0 <= target < m, "query target must be normalized")
        if expected_target is not None:
            require(integer(expected_target) and target == expected_target % m, "query target differs")
        reachable = (target - start) % g == 0
        require(query.get("reachable") is reachable, "query classification differs from certificate")
        if not reachable:
            require(query.get("remainder") == (target - start) % g, "wrong separating remainder")
            return True
        counts = query.get("counts")
        require(isinstance(counts, (list, tuple)) and len(counts) == len(steps), "wrong count vector")
        require(all(integer(c) and 0 <= c < m for c in counts), "counts must encode nonnegative repetition")
        endpoint = (start + sum(c * s for c, s in zip(counts, steps))) % m
        require(endpoint == target == query.get("endpoint"), "compressed native word has wrong endpoint")
        return True
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return False


def verify_core_modular_certificate(source: dict[str, object], certificate: dict[str, object]) -> bool:
    """Inspect the core's modular certificate, including source binding."""
    try:
        require(source.get("kind") == certificate.get("kind") == "modular", "wrong source kind")
        require(certificate.get("source") == source, "certificate is bound to a different source")
        m, start, steps = source["modulus"], source["start"], source["increments"]
        validate_modular_source(m, start, steps)
        coefficients = certificate.get("bezout")
        require(isinstance(coefficients, (list, tuple)), "missing Bezout coefficients")
        g = certificate.get("gcd")
        require(check_modular_certificate(m, steps, {"g": g, "bezout": list(coefficients)}), "invalid Bezout proof")
        require(certificate.get("start_class") == start % g, "wrong initial residue class")
        require(certificate.get("modulus_multiplier") == m // g, "wrong modulus quotient")
        quotients = certificate.get("increment_multipliers")
        require(isinstance(quotients, (list, tuple)) and len(quotients) == len(steps), "wrong increment quotients")
        require(all(integer(q) and q * g == s for q, s in zip(quotients, steps)), "increment divisibility fails")
        if "target" in source:
            require("query" in certificate, "requested target has no query result")
            require(verify_core_modular_query(source, certificate, certificate["query"], source["target"]), "invalid target query")
        return True
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return False


def rref(rows: Sequence[Sequence[object]]) -> tuple[list[list[Fraction]], list[int]]:
    """Exact row reduction; rows must form a nonempty rectangular matrix."""
    require(bool(rows), "matrix must have at least one row")
    width = len(rows[0])
    require(all(len(row) == width for row in rows), "matrix must be rectangular")
    a = [[Fraction(v) for v in row] for row in rows]
    pivots: list[int] = []
    next_row = 0
    for column in range(width):
        pivot = next((i for i in range(next_row, len(a)) if a[i][column]), None)
        if pivot is None:
            continue
        a[next_row], a[pivot] = a[pivot], a[next_row]
        divisor = a[next_row][column]
        a[next_row] = [v / divisor for v in a[next_row]]
        for i in range(len(a)):
            if i != next_row:
                multiplier = a[i][column]
                if multiplier:
                    a[i] = [u - multiplier * v for u, v in zip(a[i], a[next_row])]
        pivots.append(column)
        next_row += 1
        if next_row == len(a):
            break
    return a, pivots


def matrix_rank(rows: Sequence[Sequence[object]]) -> int:
    return len(rref(rows)[1])


def verify_core_static_certificate(source: dict[str, object], certificate: dict[str, object]) -> bool:
    """Validate all affine equations and completeness, with the leading 1.

    Source variables are independent arbitrary real scalars.  A vector-valued
    midpoint source applies the same checked scalar identity to each coordinate.
    A row h is valid exactly when h[0]+h[1:] dot offset=0 and h[1:] A=0.
    """
    try:
        require(source.get("kind") == certificate.get("kind") == "static", "wrong source kind")
        require(certificate.get("source") == source, "certificate is bound to a different source")
        source_ids, output_ids = source["source_ids"], source["output_ids"]
        require(isinstance(source_ids, list) and isinstance(output_ids, list), "ID lists are required")
        require(len(set(source_ids)) == len(source_ids), "source IDs must be distinct")
        require(len(set(output_ids)) == len(output_ids), "output IDs must be distinct")
        n, p = len(output_ids), len(source_ids)
        a = [[Fraction(v) for v in row] for row in source["matrix"]]
        require(len(a) == n and all(len(row) == p for row in a), "wrong source matrix dimensions")
        offset = [Fraction(v) for v in source.get("offset", [0] * n)]
        require(len(offset) == n, "wrong offset dimension")
        seeds = [[Fraction(1), *offset]] + [
            [Fraction(0), *(a[i][j] for i in range(n))] for j in range(p)
        ]
        require(certificate.get("features") == ["1", *output_ids], "wrong feature IDs")
        stored_seeds = [[Fraction(v) for v in row] for row in certificate["seeds"]]
        require(stored_seeds == seeds, "seed columns differ from actual source")
        expected_rank = matrix_rank(seeds)
        require(certificate.get("span_rank") == expected_rank, "wrong affine span rank")
        span = [[Fraction(v) for v in row] for row in certificate["span_basis"]]
        require(all(len(row) == n + 1 for row in span), "wrong span vector dimensions")
        require(len(span) == expected_rank and matrix_rank(span) == expected_rank, "span basis dependent or incomplete")
        require(matrix_rank(seeds + span) == expected_rank, "span basis adds unauthorized vectors")
        provenance = certificate["span_provenance"]
        require(len(provenance) == len(span), "wrong provenance count")
        for vector, record in zip(span, provenance):
            require(isinstance(record, dict) and set(record) == {"seed"}, "invalid static provenance rule")
            index = record["seed"]
            require(integer(index) and 0 <= index < len(seeds), "invalid seed reference")
            require(vector == seeds[index], "span provenance fails exact equality")
        equations = [[Fraction(v) for v in row] for row in certificate["equations"]]
        require(all(len(row) == n + 1 for row in equations), "wrong equation dimensions")
        for h in equations:
            require(h[0] + sum((h[i + 1] * offset[i] for i in range(n)), Fraction(0)) == 0,
                    "equation fails constant substitution")
            for j in range(p):
                require(sum((h[i + 1] * a[i][j] for i in range(n)), Fraction(0)) == 0,
                        "equation fails source coefficient substitution")
        relation_rank = matrix_rank(equations) if equations else 0
        require(relation_rank == len(equations) == n + 1 - expected_rank,
                "equations are dependent or omit a universal affine relation")
        transportable = [h[0] == 0 and sum(h[1:], Fraction(0)) == 0 for h in equations]
        require(certificate.get("affine_transportable") == transportable, "incorrect affine transport flag")
        return True
    except (KeyError, TypeError, ValueError, ZeroDivisionError, IndexError):
        return False
