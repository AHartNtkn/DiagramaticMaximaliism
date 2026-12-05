#!/usr/bin/env python3
"""Certify a finite arithmetic-grammar minimum for the Q197 coordinate rule.

Run with Python 3.10 or newer; only the standard library is required:

    python Q197-symbolic.py
    python Q197-symbolic.py --output Q197-symbolic-verification.json

The grammar has leaves c, r, and integer constants 0 through 12. Binary
operators are addition, multiplication, and exponentiation. Every subtree
must evaluate to an integer in [0, 4096] on all six coordinates. Exponentiation
uses 0**0 = 1. Cost is the number of binary operator nodes. Coordinates are
(0,0), (1,0), (2,0), (0,1), (1,1), (2,1).

This certifies a minimum only for this explicit finite grammar and cost.
It is not a universal shortest-description result, a human learning result,
or a claim that the grammar includes every concise competing notation.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import TypeAlias


BOUND = 4096
COORDINATES = ((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (2, 1))
TARGET = (1, 2, 4, 3, 6, 12)
OPERATORS = ("+", "*", "^")
Vector: TypeAlias = tuple[int, ...]
Expression: TypeAlias = int | str | tuple[str, "Expression", "Expression"]


def bounded_power(base: int, exponent: int) -> int | None:
    """Return base**exponent if it is at most BOUND; avoid large powers."""
    if exponent == 0:
        return 1
    if base == 0:
        return 0
    if base == 1:
        return 1
    # For base >= 2, exponent > floor(log2(BOUND)) already exceeds BOUND.
    if exponent > BOUND.bit_length() - 1:
        return None
    result = 1
    for _ in range(exponent):
        if result > BOUND // base:
            return None
        result *= base
    return result


def bounded_scalar(operator: str, left: int, right: int) -> int | None:
    if not (0 <= left <= BOUND and 0 <= right <= BOUND):
        raise ValueError("Inputs must satisfy the subtree bound")
    if operator == "+":
        value = left + right
    elif operator == "*":
        value = left * right
    elif operator == "^":
        return bounded_power(left, right)
    else:
        raise ValueError(f"Unknown operator: {operator}")
    return value if value <= BOUND else None


def combine(operator: str, left: Vector, right: Vector) -> Vector | None:
    result = []
    for a, b in zip(left, right, strict=True):
        value = bounded_scalar(operator, a, b)
        if value is None:
            return None
        result.append(value)
    return tuple(result)


def evaluate(expression: Expression) -> Vector | None:
    if isinstance(expression, int):
        if not 0 <= expression <= 12:
            raise ValueError("A constant leaf must be in 0 through 12")
        return (expression,) * len(COORDINATES)
    if isinstance(expression, str):
        if expression == "c":
            return tuple(c for c, _ in COORDINATES)
        if expression == "r":
            return tuple(r for _, r in COORDINATES)
        raise ValueError(f"Unknown variable: {expression}")
    operator, left_expression, right_expression = expression
    left = evaluate(left_expression)
    right = evaluate(right_expression)
    if left is None or right is None:
        return None
    return combine(operator, left, right)


def operator_count(expression: Expression) -> int:
    if isinstance(expression, (int, str)):
        return 0
    _, left, right = expression
    return 1 + operator_count(left) + operator_count(right)


def enumerate_vectors(maximum_operators: int) -> tuple[list[dict[Vector, str]], list[dict]]:
    """Enumerate all semantic vectors at each exact operator count.

    A dictionary keeps one textual witness per vector at that exact count.
    Deduplication is complete because a parent expression uses a subtree
    only through its six values. For every cost k, every root operator and
    every split left_cost + right_cost = k - 1 is considered.
    """
    leaves: dict[Vector, str] = {}
    for constant in range(13):
        leaves[(constant,) * len(COORDINATES)] = str(constant)
    leaves[tuple(c for c, _ in COORDINATES)] = "c"
    leaves[tuple(r for _, r in COORDINATES)] = "r"
    levels = [leaves]
    seen = set(leaves)
    statistics = [{
        "exact_operator_count": 0,
        "distinct_vectors": len(leaves),
        "new_vectors": len(leaves),
        "union_vectors_through_this_count": len(seen),
        "target_present": TARGET in leaves,
    }]
    for cost in range(1, maximum_operators + 1):
        current: dict[Vector, str] = {}
        attempted = 0
        within_bound = 0
        for left_cost in range(cost):
            right_cost = cost - 1 - left_cost
            for left, left_text in levels[left_cost].items():
                for right, right_text in levels[right_cost].items():
                    for operator in OPERATORS:
                        attempted += 1
                        value = combine(operator, left, right)
                        if value is None:
                            continue
                        within_bound += 1
                        if value not in current:
                            current[value] = f"({left_text}{operator}{right_text})"
        new_vectors = set(current).difference(seen)
        seen.update(current)
        statistics.append({
            "exact_operator_count": cost,
            "attempted_semantic_combinations": attempted,
            "within_bound_semantic_combinations": within_bound,
            "distinct_vectors": len(current),
            "new_vectors": len(new_vectors),
            "union_vectors_through_this_count": len(seen),
            "target_present": TARGET in current,
        })
        levels.append(current)
    return levels, statistics


def certify() -> dict:
    # These checks concern the exact rejection boundary used in enumeration.
    assert bounded_power(0, 0) == 1
    assert bounded_power(0, BOUND) == 0
    assert bounded_power(1, BOUND) == 1
    assert bounded_power(2, 12) == BOUND
    assert bounded_power(2, 13) is None
    assert bounded_power(BOUND, 1) == BOUND
    assert bounded_power(BOUND, 2) is None

    levels, statistics = enumerate_vectors(2)
    assert all(TARGET not in level for level in levels)
    formula: Expression = ("*", ("^", 2, "c"), ("^", 3, "r"))
    formula_values = evaluate(formula)
    assert formula_values == TARGET
    assert operator_count(formula) == 3
    return {
        "status": "verified",
        "scope": (
            "Minimum number of binary operators in the stated bounded arithmetic "
            "grammar; no universal shortest-description or human-learning claim."
        ),
        "grammar": {
            "variables": ["c", "r"],
            "constant_leaves": list(range(13)),
            "binary_operators": list(OPERATORS),
            "every_subtree_integer_value_range": [0, BOUND],
            "zero_to_zero_power": 1,
            "cost": "number of binary operator nodes",
        },
        "coordinate_order": COORDINATES,
        "target_values": TARGET,
        "enumeration": (
            "Deduplicate six-coordinate value vectors at each exact operator "
            "count; combine every root operator and every cost split."
        ),
        "levels": statistics,
        "formula": "(2^c)*(3^r)",
        "formula_values": formula_values,
        "formula_operator_count": operator_count(formula),
        "minimum_operator_count": 3,
        "minimum_total_tree_nodes": 7,
        "minimality_reason": (
            "The target is absent at costs 0, 1, and 2, and the supplied "
            "admissible formula attains it at cost 3. A binary tree with "
            "three operator nodes has four leaf nodes."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also write the JSON result to this file")
    arguments = parser.parse_args()
    result = certify()
    serialized = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if arguments.output is not None:
        arguments.output.write_text(serialized, encoding="utf-8")
    print(serialized, end="")


if __name__ == "__main__":
    main()
