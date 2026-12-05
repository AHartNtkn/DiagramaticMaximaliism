#!/usr/bin/env python3
"""Independent native checks of the applying designer's explicit proposals.

This module reads no applying-designer proposal file, source interpretation,
review, or sealed material. Its candidate equations were received as a task.
"""
from __future__ import annotations

import json
import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

sys.dont_write_bytecode = True
from verify_native import (BOUNDARY, COUNTS, a_entries, a_multiply,
                           b_equilibrium, read_edges)

HERE = Path(__file__).resolve().parent
POINTS = ((1, 0), (0, 1), (1, 1))
POINT_NAMES = {(1, 0): "p", (0, 1): "q", (1, 1): "r", (0, 0): "0"}
S = (1, 2, 3, 4, 5, 8, 10, 12, 15)


def serial(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {str(k): serial(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [serial(v) for v in value]
    return value


def network_energy(result, edges):
    t = result["temperature"]
    return sum(c * (t[u] - t[v]) ** 2 for u, v, c in edges)


def main():
    for key in COUNTS:
        COUNTS[key] = 0
    entries = {n: a_entries(n) for n in range(16)}

    def action(n, vector):
        a, b, c, d = entries[n]
        x, y = vector
        return ((a * x + b * y) % 2, (c * x + d * y) % 2)

    pairs = {}
    action_rows = {}
    for n in range(16):
        images = tuple(action(n, v) for v in POINTS)
        action_rows[n] = [POINT_NAMES[v] for v in images]
        p_image, q_image = images[:2]
        reconstructed = 8 * p_image[0] + 4 * q_image[0] + 2 * p_image[1] + q_image[1]
        assert reconstructed == n
        if n in S:
            nonzero_outputs = {v for v in images if v != (0, 0)}
            zero_inputs = [v for v, image in zip(POINTS, images) if image == (0, 0)]
            assert len(nonzero_outputs) == len(zero_inputs) == 1
            pairs[n] = (next(iter(nonzero_outputs)), zero_inputs[0])
    assert len({tuple(row) for row in action_rows.values()}) == 16
    assert len(set(pairs.values())) == 9
    assert set(pairs.values()) == set(product(POINTS, repeat=2))
    pair_to_id = {pair: n for n, pair in pairs.items()}
    units = tuple(n for n in range(16) if n not in S and n != 0)
    assert units == (6, 7, 9, 11, 13, 14)
    assert all(set(action_rows[n]) == {"p", "q", "r"} for n in units)
    assert len({tuple(action_rows[n]) for n in units}) == 6
    pair_results = []
    for left, right in product(S, repeat=2):
        expected = (0 if pairs[left][1] == pairs[right][0]
                    else pair_to_id[pairs[left][0], pairs[right][1]])
        actual = a_multiply(left, right)
        assert actual == expected
        pair_results.append([left, right, actual])
    triple_results = []
    for left, middle, right in product(S, repeat=3):
        expected = (0 if pairs[left][1] == pairs[middle][0]
                    or pairs[middle][1] == pairs[right][0]
                    else pair_to_id[pairs[left][0], pairs[right][1]])
        left_association = a_multiply(a_multiply(left, middle), right)
        right_association = a_multiply(left, a_multiply(middle, right))
        assert left_association == right_association == expected
        triple_results.append([left, middle, right, left_association])
    word_results = []
    for replacement in (1, 2, 3):
        word = (12, replacement, 5, 10)
        value = word[0]
        partial = [value]
        for n in word[1:]:
            value = a_multiply(value, n)
            partial.append(value)
        gates = [pairs[x][1] != pairs[y][0] for x, y in zip(word, word[1:])]
        prediction = pair_to_id[pairs[word[0]][0], pairs[word[-1]][1]] if all(gates) else 0
        assert value == prediction
        word_results.append({"word": word, "partial_products": partial,
                             "gates_open": gates, "result": value})
    (HERE / "A-pair-certificate.json").write_text(json.dumps(pair_results) + "\n")
    (HERE / "A-triple-certificate.json").write_text(json.dumps(triple_results) + "\n")
    a_count = dict(COUNTS)
    edges = read_edges()
    basis = []
    for k in range(6):
        basis.append(b_equilibrium([int(i == k) for i in range(6)], edges))
    response = [[basis[j]["injection"][i] for j in range(6)] for i in range(6)]
    assert all(response[i][j] == response[j][i] for i in range(6) for j in range(6))
    assert all(sum(row) == 0 for row in response)
    assert all(response[i][j] < 0 for i in range(6) for j in range(6) if i != j)
    g = [[-response[i][j] if i != j else F(0) for j in range(6)] for i in range(6)]

    def verify_boundary_prediction(s, native):
        predicted_q = [sum(g[i][j] * (s[i] - s[j]) for j in range(6)) for i in range(6)]
        predicted_energy = sum(g[i][j] * (s[i] - s[j]) ** 2
                               for i in range(6) for j in range(i + 1, 6))
        actual_energy = network_energy(native, edges)
        assert predicted_q == native["injection"]
        assert predicted_energy == actual_energy
        return {"boundary": s, "injection": predicted_q, "energy": actual_energy}

    binary_results = []
    for e in range(64):
        s = [F(e // (2 ** i) % 2) for i in range(6)]
        native = b_equilibrium(s, edges)
        binary_results.append({"experiment_id": e, **verify_boundary_prediction(s, native)})
    rational_s = [F(2), F(-1), F(3, 2), F(0), F(4, 3), F(-2)]
    rational = b_equilibrium(rational_s, edges)
    rational_certificate = verify_boundary_prediction(rational_s, rational)
    cut_vertices = (0, 2, 10)
    cut_indices = tuple(BOUNDARY.index(v) for v in cut_vertices)
    cut_experiment = sum(2 ** i for i in cut_indices)
    cut_result = binary_results[cut_experiment]
    cut_edges = [{"u": BOUNDARY[i], "v": BOUNDARY[j], "g": g[i][j]}
                 for i in cut_indices for j in range(6) if j not in cut_indices]
    cut_sum = sum(item["g"] for item in cut_edges)
    total_injection = sum(cut_result["injection"][i] for i in cut_indices)
    assert cut_sum == total_injection == cut_result["energy"]

    denominator = 6958
    local_coefficients = [tuple(denominator * basis[i]["current"][edge]
                                for edge in (9, 10)) for i in range(6)]
    claimed_coefficients = [(2912, 1224), (-252, -450), (-490, -1869),
                            (1288, 312), (-504, -900), (-2954, 1683)]
    assert local_coefficients == claimed_coefficients
    a, b, c, d = F(2912), F(-2954), F(1224), F(1683)
    rhs1, rhs2 = F(490), F(1869)
    determinant = a * d - b * c
    assert determinant != 0
    zero_x = (rhs1 * d - b * rhs2) / determinant
    zero_z = (a * rhs2 - rhs1 * c) / determinant
    zero_s = [zero_x, F(0), F(1), F(0), F(0), zero_z]
    zero_native = b_equilibrium(zero_s, edges)
    assert zero_native["current"][9] == zero_native["current"][10] == 0
    x, z = F(1, 2), F(3, 4)
    test_s = [x, F(0), F(1), F(0), F(0), z]
    test_native = b_equilibrium(test_s, edges)
    local_prediction = [F(2912) * x - 490 - F(2954) * z,
                        F(1224) * x - 1869 + F(1683) * z]
    assert local_prediction == [denominator * test_native["current"][edge] for edge in (9, 10)]

    changed_edges = list(edges)
    u, v, conductance = changed_edges[10]
    assert (u, v, conductance) == (5, 6, F(1))
    changed_edges[10] = (u, v, 2 * conductance)
    changed_basis = [b_equilibrium([int(i == k) for i in range(6)], changed_edges)
                     for k in range(6)]
    changed_coefficients = [tuple(r["current"][edge] for edge in (9, 10))
                            for r in changed_basis]
    changed_native = b_equilibrium(test_s, changed_edges)
    changed_local_currents = [changed_native["current"][edge] for edge in (9, 10)]
    changed_predictions = [sum(changed_coefficients[i][k] * test_s[i] for i in range(6))
                           for k in range(2)]
    assert changed_predictions == changed_local_currents
    frozen_predictions = [value / denominator for value in local_prediction]
    assert changed_local_currents != frozen_predictions
    summary = {
        "all_checks_passed": True,
        "A": {
            "action_rows_p_q_r": action_rows,
            "pair_u_k": {n: [POINT_NAMES[u], POINT_NAMES[k]] for n, (u, k) in pairs.items()},
            "units": units,
            "all_16_actions_distinct": True,
            "all_16_identifiers_reconstructed_from_p_and_q": True,
            "all_six_unit_actions_are_distinct_permutations": True,
            "pair_checks": 81,
            "triple_checks": 729,
            "triple_associations_checked": "both",
            "word_tasks": word_results,
            "native_evaluation_counts": a_count,
        },
        "B": {
            "response_R": response,
            "offdiagonal_conductances_g": g,
            "R_symmetric": True,
            "R_times_one_zero": True,
            "offdiagonal_R_strictly_negative": True,
            "binary_boundary_and_energy_checks": 64,
            "fresh_rational_certificate": rational_certificate,
            "cut_certificate": {"selected_vertices": cut_vertices,
                                "experiment_id": cut_experiment,
                                "crossing_edges": cut_edges,
                                "crossing_sum": cut_sum,
                                "selected_injection_sum": total_injection,
                                "energy": cut_result["energy"]},
            "local_denominator": denominator,
            "local_coefficients": local_coefficients,
            "simultaneous_zero": {"determinant": determinant, "x": zero_x, "z": zero_z,
                                   "native_currents_j9_j10": [zero_native["current"][9], zero_native["current"][10]]},
            "local_test": {"x": x, "z": z,
                           "scaled_currents_j9_j10": local_prediction,
                           "native_currents_j9_j10": frozen_predictions,
                           "signs": ["positive" if value > 0 else "negative" if value < 0 else "zero"
                                     for value in frozen_predictions]},
            "changed_law": {"edge_id": 10, "endpoints": [u, v], "old_conductance": conductance,
                            "new_conductance": 2 * conductance,
                            "basis_coefficients_j9_j10": changed_coefficients,
                            "test_boundary": test_s,
                            "new_currents_j9_j10": changed_local_currents,
                            "frozen_predictions_j9_j10": frozen_predictions,
                            "frozen_coefficients_valid": False},
        },
        "native_evaluation_counts": dict(COUNTS),
        "counts_scope": "This consequence script only; do not add native-verification.json counts twice."
    }
    (HERE / "B-boundary-certificate.json").write_text(json.dumps(serial(binary_results), indent=2) + "\n")
    (HERE / "consequence-verification.json").write_text(json.dumps(serial(summary), indent=2) + "\n")
    print(json.dumps(serial(summary), indent=2))


if __name__ == "__main__":
    main()
