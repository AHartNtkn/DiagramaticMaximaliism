#!/usr/bin/env python3
"""Final, narrow native checks requested after the main consequence audit."""
import json
import sys
from fractions import Fraction as F
from pathlib import Path

sys.dont_write_bytecode = True
from verify_native import COUNTS, a_multiply, b_equilibrium, read_edges


def main():
    for key in COUNTS:
        COUNTS[key] = 0
    words = []
    for word in ((7, 11, 14), (12, 7, 1, 14)):
        result = word[0]
        partial_products = [result]
        for matrix in word[1:]:
            result = a_multiply(result, matrix)
            partial_products.append(result)
        words.append({"word": list(word), "partial_products": partial_products, "result": result})
    edges = read_edges()
    boundary = (F(1, 2), F(0), F(1), F(0), F(0), F(9, 10))
    q_native = b_equilibrium(boundary, edges)
    currents = [q_native["current"][edge] for edge in (9, 10)]
    directions = []
    for edge, current in zip((9, 10), currents):
        u, v, _ = edges[edge]
        direction = f"{u} to {v}" if current > 0 else f"{v} to {u}" if current < 0 else "zero"
        directions.append({"edge_id": edge, "current": str(current), "direction": direction})
    changed_edges = list(edges)
    u, v, c = changed_edges[10]
    changed_edges[10] = (u, v, 2 * c)
    zero_boundary = (F(38, 51), F(0), F(1), F(0), F(0), F(29, 51))
    changed_zero = b_equilibrium(zero_boundary, changed_edges)
    assert changed_zero["current"][9] == changed_zero["current"][10] == 0
    assert COUNTS == {"A_entries": 0, "A_add": 0, "A_multiply": 5, "B_equilibrium": 2}
    result = {
        "all_checks_passed": True,
        "A_words": words,
        "B_Q": {"boundary": [str(value) for value in boundary], "currents_and_directions": directions},
        "B_changed_law_zero": {"changed_edge_id": 10, "new_conductance": str(2 * c),
                               "boundary": [str(value) for value in zero_boundary],
                               "currents_j9_j10": [str(changed_zero["current"][edge]) for edge in (9, 10)]},
        "incremental_native_evaluation_counts": dict(COUNTS)
    }
    path = Path(__file__).resolve().parent / "supplement-verification.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
