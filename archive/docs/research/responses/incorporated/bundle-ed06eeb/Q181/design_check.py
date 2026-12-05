#!/usr/bin/env python3
"""Exact finite checks of Q181's contact obstruction and cost distinctions.

No external packages. Run: python3 design_check.py
The parameterized inequality statements are also proved in the report;
the affine coefficient equality below is symbolic, not numeric sampling.
"""

from fractions import Fraction
from itertools import permutations, product
import json

import linear_check as lc


def require(test, message):
    if not test:
        raise RuntimeError(message)


def edge(a, b):
    return frozenset((a, b))


def adjacency(order):
    return frozenset(edge(a, b) for a, b in zip(order, order[1:]))


def order_type(values):
    return tuple(tuple((a > b)-(a < b) for b in values) for a in values)


def check_factor_contacts():
    terms = ("ac", "ad", "bc", "bd")
    rows = frozenset((edge("ac", "ad"), edge("bc", "bd")))
    columns = frozenset((edge("ac", "bc"), edge("ad", "bd")))
    cases = []
    for order in permutations(terms):
        contacts = adjacency(order)
        cases.append((order, rows <= contacts, columns <= contacts))
        require(len(contacts) == 3, "Four line cards must have three contacts.")
        require(not (rows | columns) <= contacts, "A line realized all four required contacts.")
    both = [o for o, r, c in cases if r and c]
    row_orders = [o for o, r, c in cases if r]
    column_orders = [o for o, r, c in cases if c]
    require(not both, "Incompatible line requirements unexpectedly intersected.")
    require(len(row_orders) == len(column_orders) == 8, "Unexpected exact order counts.")
    grid = {(0, 0): "ac", (1, 0): "ad", (0, 1): "bc", (1, 1): "bd"}
    grid_contacts = frozenset(edge(a, b)
        for (x, y), a in grid.items() for (u, v), b in grid.items()
        if abs(x-u)+abs(y-v) == 1)
    require(grid_contacts == rows | columns, "The grid did not realize precisely the four contacts.")
    # The coefficient vector of (a+b)(c+d), in the four monomials' order.
    coefficients = [0, 0, 0, 0]
    for left, right in product(("a", "b"), ("c", "d")):
        coefficients[terms.index(left+right)] += 1
    contrasts = [eps for eps in product((0, 1), repeat=4) if tuple(coefficients) != eps]
    require(coefficients == [1, 1, 1, 1] and len(contrasts) == 15,
            "The matched-evidence coefficient calculation failed.")
    return {"orders_checked": len(cases), "row_optimal_orders": len(row_orders),
            "column_optimal_orders": len(column_orders), "orders_supporting_both": len(both),
            "grid_contacts": len(grid_contacts), "excluded_coefficient_alternatives": len(contrasts)}


def check_separated_lengths():
    first = (Fraction(0), Fraction(2), Fraction(2), Fraction(3))
    second = (Fraction(0), Fraction(2), Fraction(2), Fraction(5))
    require(order_type(first) == order_type(second), "Separate endpoint order types differ.")
    require((first[1]+first[2] > first[3]) != (second[1]+second[2] > second[3]),
            "The missing sum comparison was not distinguished.")
    return {"equal_separate_endpoint_order_type": True,
            "opposite_sum_comparison": True,
            "additional_act_in_declared_program": "one Add or one Move"}


def check_joint_width():
    problem = lc.example_inputs()["joint_M9"]
    result = lc.analyze(**problem)
    certs = result["minimal_infeasible_certificates"]
    require({tuple(c["support"]) for c in certs} == {(1, 2), (3, 4, 5)},
            "Unexpected native minimal supports.")
    widths = {}
    for certificate in certs:
        strips = certificate["strips"]
        width = max(max(s["positive_total"], s["negative_total"]) for s in strips)
        widths[tuple(certificate["support"])] = width
    require(widths[(1, 2)] == 10 and widths[(3, 4, 5)] == 4,
            "Unexpected raw widths at unit strict gap.")
    # An affine function is stored as (constant, coefficient of alpha).
    # With beta = 1-alpha, the negative constant sum is 10 alpha + 4 beta.
    negative_after_normalization = (Fraction(4), Fraction(10)-Fraction(4))
    claimed = (Fraction(4), Fraction(6))
    require(negative_after_normalization == claimed,
            "The symbolic mixture-width identity failed.")
    require(claimed[1] > 0,
            "Positive alpha must increase width beyond four after gap normalization.")
    return {"minimal_support_widths": {",".join(map(str,k)): str(v) for k,v in widths.items()},
            "all_mixture_formula_at_gap_one": "4 + 6*alpha, alpha >= 0",
            "only_alpha_zero_fits_width_four": True}


def run_all():
    return {"all_checks_passed": True,
            "factor_contacts": check_factor_contacts(),
            "separated_lengths": check_separated_lengths(),
            "joint_width": check_joint_width()}


if __name__ == "__main__":
    print(json.dumps(run_all(), indent=2))
