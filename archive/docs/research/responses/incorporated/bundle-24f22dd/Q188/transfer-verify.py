#!/usr/bin/env python3
"""Independent native checks for the Q188 matrix device; standard library only.

Run `python transfer-verify.py` for all finite states and polynomial identities.
Run `python transfer-verify.py Q188-matrix-state.json` to check a device export.
The checker accepts matrix entries, not an application's displayed verdicts.
"""

from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

N = 120


def native_check(matrix, restricted=False):
    assert len(matrix) == 2 and all(len(row) == 2 for row in matrix)
    a, b, c, d = (F(x) for row in matrix for x in row)
    assert b == c, "Matrix is not symmetric"
    assert a + d == 3, "Trace is not 3"
    assert a * d - b * c == 2, "Determinant is not 2"
    assert a > 0, "First principal minor is not positive"
    # The determinant is already positive; completing the square proves PD.
    if restricted:
        assert a <= d, "The additional inequality is violated"
    return a, b, d


def decode(side, k):
    assert side in (-1, 1) and -N <= k <= N
    t = F(k, N)
    u, v = side * (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    return ((3 + u) / 2, v / 2, (3 - u) / 2)


def decode_real_parameter(side, t):
    assert side in (-1, 1) and -1 <= t <= 1
    u, v = side * (1 - t * t) / (1 + t * t), 2 * t / (1 + t * t)
    return ((3 + u) / 2, v / 2, (3 - u) / 2)


def matrix_of(entries):
    a, b, d = entries
    return [[a, b], [b, d]]


def path_value(start, end, r):
    s0, k0 = start
    s1, k1 = end
    t0, t1 = F(k0, N), F(k1, N)
    if s0 == s1:
        return decode_real_parameter(s0, (1 - r) * t0 + r * t1)
    if r <= F(1, 2):
        return decode_real_parameter(s0, t0 + 2 * r * (1 - t0))
    return decode_real_parameter(s1, 1 + (2 * r - 1) * (t1 - 1))


def poly_add(a, b):
    c = [0] * max(len(a), len(b))
    for i, v in enumerate(a):
        c[i] += v
    for i, v in enumerate(b):
        c[i] += v
    return c


def poly_scale(n, a):
    return [n * v for v in a]


def poly_mul(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def equal_poly(a, b):
    return all(v == 0 for v in poly_add(a, poly_scale(-1, b)))


def verify_formal_identities():
    denominator, difference, twice_t = [1, 0, 1], [1, 0, -1], [0, 2]
    assert equal_poly(poly_add(poly_mul(difference, difference), poly_mul(twice_t, twice_t)),
                      poly_mul(denominator, denominator))
    for side in (-1, 1):
        aa = poly_add(poly_scale(3, denominator), poly_scale(side, difference))
        dd = poly_add(poly_scale(3, denominator), poly_scale(-side, difference))
        assert equal_poly(poly_add(aa, dd), poly_scale(6, denominator))
        assert equal_poly(poly_add(poly_mul(aa, dd), [0, 0, -4]),
                          poly_scale(8, poly_mul(denominator, denominator)))
    # Denominator 1+t^2 is positive for all real t; no untested poles occur.


def validate_sample(data, with_resolution=False):
    assert isinstance(data, dict)
    side, k = data["s"], data["k"]
    assert type(side) is int and type(k) is int
    assert side in (-1, 1) and -N <= k <= N
    assert abs(k) != N or side == -1, "Chart seam must use the canonical identifier"
    if with_resolution:
        assert type(data["N"]) is int and data["N"] == N
    return side, k


def validate_export(data):
    restricted = "a <= d" in data.get("brief", "")
    a, b, d = native_check(data["matrix"], restricted)
    assert data.get("basis") == "fixed ordered basis"
    assert F(data["u"]) == a - d and F(data["v"]) == 2 * b
    sample = validate_sample(data["sample"], with_resolution=True)
    assert decode(*sample) == (a, b, d), "Sample does not decode to the exported matrix"
    certificate = data["lastCommitPath"]
    if certificate is not None:
        assert type(certificate["N"]) is int and certificate["N"] == N
        start, end = validate_sample(certificate["from"]), validate_sample(certificate["to"])
        assert end == sample
        native_check(matrix_of(decode(*start)), restricted)
        if start[0] == end[0]:
            assert certificate["rule"] == "linear t on one semicircle"
            assert certificate["firstSeam"] is None
        else:
            assert certificate["rule"] == "two linear t paths through top seam"
            assert certificate["firstSeam"] == {"t": "1", "u": "0", "v": "1"}
        if restricted:
            assert start[0] == end[0] == -1
    else:
        assert sample == (-1, 0), "A noninitial export must give its commit-path certificate"
    return a, b, d, restricted


def check_export(path):
    data = json.loads(Path(path).read_text())
    a, b, d, restricted = validate_export(data)
    print(json.dumps({"export": str(path), "verified_matrix": [[str(a), str(b)], [str(b), str(d)]],
                      "restricted": restricted, "sample_and_path_certificate": "valid",
                      "valid": True}, indent=2))


def verify_all():
    samples = [(s, k) for s in (-1, 1) for k in range(-N, N + 1)
               if not (s == 1 and abs(k) == N)]
    matrices = {}
    for s, k in samples:
        entries = decode(s, k)
        a, b, d = native_check(matrix_of(entries), s == -1)
        u, v = a - d, 2 * b
        assert u * u + v * v == 1
        assert (a, b, d) == ((3 + u) / 2, v / 2, (3 - u) / 2)
        # Invert the chosen semicircle chart and identify its endpoints.
        assert v / (1 + abs(u)) == F(k, N)
        assert (a, b, d) not in matrices, "Duplicate native state not identified"
        matrices[(a, b, d)] = (s, k)
    assert len(samples) == len(matrices) == 480
    restricted = [p for p in samples if p[0] == -1]
    assert len(restricted) == 241
    target_states = [m for m in matrices if m[1] == F(2, 5)]
    assert len(target_states) == 2
    assert len([m for m in target_states if m[0] <= m[2]]) == 1
    assert not any(m[1] == F(3, 5) for m in matrices)
    assert not any(m[1] == F(1, 4) for m in matrices)
    # The last target is natively feasible but cannot be a rational circle point:
    # u^2=3/4, hence u=+-sqrt(3)/2; no rational-chart sample can realize it.
    verify_formal_identities()
    assert decode_real_parameter(-1, F(1)) == decode_real_parameter(1, F(1))
    assert decode_real_parameter(-1, F(-1)) == decode_real_parameter(1, F(-1))
    start_actions = [((-1, 0), (-1, 60)), ((-1, 0), (1, 60)),
                     ((-1, -80), (1, 60)), ((1, 30), (-1, -47)),
                     ((-1, -120), (1, 119)), ((-1, 120), (-1, -120))]
    path_checks = 0
    for start, end in start_actions:
        assert path_value(start, end, F(0)) == decode(*start)
        assert path_value(start, end, F(1)) == decode(*end)
        for r in (F(0), F(1, 7), F(1, 2), F(5, 7), F(1)):
            native_check(matrix_of(path_value(start, end, r)), start[0] == end[0] == -1)
            path_checks += 1
    # Count pairs covered by the path proof. This is not an exhaustive runtime
    # path simulation; the formal identities establish all-parameter legality.
    full_pairs = restricted_pairs = 0
    for start, end in product(samples, repeat=2):
        assert -1 <= F(start[1], N) <= 1 and -1 <= F(end[1], N) <= 1
        full_pairs += 1
        if start[0] == end[0] == -1:
            restricted_pairs += 1
    assert full_pairs == 230400 and restricted_pairs == 58081
    output = {"native_states": len(matrices), "restricted_states": len(restricted),
            "target_native_branches": len(target_states), "restricted_target_branches": 1,
            "full_ordered_pairs_covered_by_path_proof": full_pairs,
            "restricted_ordered_pairs_covered_by_path_proof": restricted_pairs,
            "exact_path_samples_checked": path_checks,
            "formal_polynomial_identities": "passed", "result": "PASS"}
    produced = Path(__file__).with_name("transfer-device-states.json")
    if produced.exists():
        data = json.loads(produced.read_text())
        observed = set()
        for row in data:
            m = row["matrix"]
            a, b, d = native_check([[m["a"], m["b"]], [m["b"], m["d"]]])
            assert F(m["u"]) == a - d and F(m["v"]) == 2 * b
            observed.add((a, b, d))
        assert len(data) == 480 and observed == set(matrices)
        output["actual_html_states_independently_checked"] = len(data)
    example = Path(__file__).with_name("transfer-example-state.json")
    if example.exists():
        valid = json.loads(example.read_text())
        validate_export(valid)
        mutations = []
        bad = json.loads(json.dumps(valid)); bad["sample"]["k"] += 1; mutations.append(bad)
        bad = json.loads(json.dumps(valid)); bad["lastCommitPath"]["firstSeam"]["v"] = "0"; mutations.append(bad)
        bad = json.loads(json.dumps(valid)); bad["lastCommitPath"]["rule"] = "linear t on one semicircle"; mutations.append(bad)
        bad = json.loads(json.dumps(valid)); bad["lastCommitPath"]["to"]["k"] -= 1; mutations.append(bad)
        bad = json.loads(json.dumps(valid)); bad["lastCommitPath"]["from"]["s"] = True; mutations.append(bad)
        for bad in mutations:
            try:
                validate_export(bad)
            except AssertionError:
                continue
            raise AssertionError("A corrupt export certificate was accepted")
        output["export_certificate_mutations_rejected"] = len(mutations)
    return output


if __name__ == "__main__":
    if len(sys.argv) > 1:
        for filename in sys.argv[1:]:
            check_export(filename)
    else:
        print(json.dumps(verify_all(), indent=2))
