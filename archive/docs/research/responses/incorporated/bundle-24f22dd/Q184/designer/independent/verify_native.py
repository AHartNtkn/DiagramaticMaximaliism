#!/usr/bin/env python3
"""Independent exact checks derived from SOURCE.md, without native imports.

The network calculation uses a full 12-by-12 boundary/interior system,
forward elimination, and back substitution. The supplied implementation uses
an interior-only system and Gauss-Jordan elimination.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import deque
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE.parent / "source-copy"
BOUNDARY = (0, 1, 2, 9, 10, 11)
INTERIOR = (3, 4, 5, 6, 7, 8)
COUNTS = {"A_entries": 0, "A_add": 0, "A_multiply": 0, "B_equilibrium": 0}


def _digits(identifier: int) -> tuple[tuple[int, int], tuple[int, int]]:
    if type(identifier) is not int or not 0 <= identifier < 16:
        raise ValueError("matrix identifier must be an integer in 0,...,15")
    return (
        (identifier // 8 % 2, identifier // 4 % 2),
        (identifier // 2 % 2, identifier % 2),
    )


def _encode(rows) -> int:
    return sum(rows[i][j] * 2 ** (3 - 2 * i - j)
               for i in range(2) for j in range(2))


def a_entries(identifier: int) -> tuple[int, int, int, int]:
    COUNTS["A_entries"] += 1
    rows = _digits(identifier)
    return tuple(rows[i][j] for i in range(2) for j in range(2))


def a_add(left: int, right: int) -> int:
    COUNTS["A_add"] += 1
    x, y = _digits(left), _digits(right)
    return _encode([[(x[i][j] + y[i][j]) % 2 for j in range(2)]
                    for i in range(2)])


def a_multiply(left: int, right: int) -> int:
    COUNTS["A_multiply"] += 1
    x, y = _digits(left), _digits(right)
    return _encode([[sum(x[i][k] * y[k][j] for k in range(2)) % 2
                     for j in range(2)] for i in range(2)])


def read_edges() -> list[tuple[int, int, Fraction]]:
    with (SOURCES / "B" / "edges.csv").open(newline="") as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ["edge_id", "u", "v", "conductance"]
        edges = []
        for index, row in enumerate(reader):
            assert int(row["edge_id"]) == index
            u, v = int(row["u"]), int(row["v"])
            c = Fraction(row["conductance"])
            assert 0 <= u < v < 12 and c > 0
            edges.append((u, v, c))
    assert len(edges) == 18 and len({(u, v) for u, v, _ in edges}) == 18
    return edges


def _forward_backsolve(matrix, rhs):
    n = len(rhs)
    a = [[Fraction(value) for value in row] + [Fraction(rhs[i])]
         for i, row in enumerate(matrix)]
    for k in range(n):
        selected = next((r for r in range(k, n) if a[r][k] != 0), None)
        if selected is None:
            raise ValueError("singular native equation system")
        a[k], a[selected] = a[selected], a[k]
        for i in range(k + 1, n):
            factor = a[i][k] / a[k][k]
            for j in range(k + 1, n + 1):
                a[i][j] -= factor * a[k][j]
            a[i][k] = Fraction(0)
    x = [Fraction(0)] * n
    for i in range(n - 1, -1, -1):
        x[i] = (a[i][n] - sum(a[i][j] * x[j] for j in range(i + 1, n))) / a[i][i]
    return x


def b_equilibrium(values, edges=None):
    """Evaluate the native law, optionally with explicitly changed edge data."""
    COUNTS["B_equilibrium"] += 1
    if len(values) != 6:
        raise ValueError("six boundary values are required")
    if any(isinstance(v, (float, bool)) for v in values):
        raise ValueError("use exact rational boundary values")
    s = [Fraction(v) for v in values]
    edges = read_edges() if edges is None else list(edges)
    a = [[Fraction(0)] * 12 for _ in range(12)]
    rhs = [Fraction(0)] * 12
    for b, value in zip(BOUNDARY, s):
        a[b][b] = 1
        rhs[b] = value
    for u, v, c in edges:
        for vertex, neighbor in ((u, v), (v, u)):
            if vertex in INTERIOR:
                a[vertex][vertex] += c
                a[vertex][neighbor] -= c
    t = _forward_backsolve(a, rhs)
    j = [c * (t[u] - t[v]) for u, v, c in edges]
    q = []
    for b in BOUNDARY:
        q.append(sum(c * (t[b] - t[v if u == b else u])
                     for u, v, c in edges if b in (u, v)))
    result = {"boundary": s, "temperature": t, "current": j, "injection": q}
    assert_native_residuals(result, edges)
    return result


def assert_native_residuals(result, edges):
    s, t, j, q = (result[key] for key in ("boundary", "temperature", "current", "injection"))
    assert [t[b] for b in BOUNDARY] == s
    for v in INTERIOR:
        assert sum(c * (t[v] - t[w if v == u else u])
                   for u, w, c in edges if v in (u, w)) == 0
    assert j == [c * (t[u] - t[v]) for u, v, c in edges]
    for index, b in enumerate(BOUNDARY):
        assert q[index] == sum(c * (t[b] - t[v if u == b else u])
                               for u, v, c in edges if b in (u, v))


def boundary_paths(edges):
    adjacent = {v: [] for v in range(12)}
    for u, v, _ in edges:
        adjacent[u].append(v)
        adjacent[v].append(u)
    paths = {}
    for start in INTERIOR:
        queue = deque([(start,)])
        visited = {start}
        while queue:
            path = queue.popleft()
            if path[-1] in BOUNDARY:
                paths[str(start)] = list(path)
                break
            for neighbor in sorted(adjacent[path[-1]]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(path + (neighbor,))
        assert str(start) in paths
    return paths


def _serial(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _serial(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [_serial(v) for v in value]
    return value


def verify():
    for key in COUNTS:
        COUNTS[key] = 0
    with (SOURCES / "A" / "elements.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 16
    for identifier, row in enumerate(rows):
        assert int(row["id"]) == identifier
        assert tuple(int(row[k]) for k in ("a", "b", "c", "d")) == a_entries(identifier)
    for filename, operation in (("addition.csv", a_add), ("multiplication.csv", a_multiply)):
        with (SOURCES / "A" / filename).open(newline="") as stream:
            rows = list(csv.reader(stream))
        assert len(rows) == 17 and tuple(map(int, rows[0][1:])) == tuple(range(16))
        for left in range(16):
            assert int(rows[left + 1][0]) == left
            assert len(rows[left + 1]) == 17
            for right in range(16):
                assert int(rows[left + 1][right + 1]) == operation(left, right)
    edges = read_edges()
    paths = boundary_paths(edges)
    with (SOURCES / "B" / "experiments.csv").open(newline="") as stream:
        experiments = list(csv.DictReader(stream))
    with (SOURCES / "B" / "measurements.csv").open(newline="") as stream:
        measurements = list(csv.DictReader(stream))
    assert len(experiments) == len(measurements) == 64
    evaluations = []
    for e in range(64):
        s = [Fraction(e // (2 ** i) % 2) for i in range(6)]
        assert int(experiments[e]["experiment_id"]) == e
        assert int(measurements[e]["experiment_id"]) == e
        assert [Fraction(experiments[e]["s_" + str(b)]) for b in BOUNDARY] == s
        result = b_equilibrium(s, edges)
        for prefix, key, indices in (("t", "temperature", range(12)),
                                      ("j", "current", range(18)),
                                      ("q", "injection", BOUNDARY)):
            strings = [measurements[e][prefix + "_" + str(i)] for i in indices]
            assert all(str(Fraction(value)) == value for value in strings)
            assert list(map(Fraction, strings)) == result[key]
        evaluations.append({"experiment_id": e, **_serial(result)})
    with (HERE / "B-independent-evaluations.jsonl").open("w") as stream:
        for row in evaluations:
            stream.write(json.dumps(row, separators=(",", ":")) + "\n")
    hashes = {}
    for subject in ("A", "B"):
        for path in sorted((SOURCES / subject).iterdir()):
            if path.is_file():
                hashes[subject + "/" + path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    (HERE / "source-hashes.json").write_text(json.dumps(hashes, indent=2) + "\n")
    summary = {
        "all_checks_passed": True,
        "native_evaluation_counts": dict(COUNTS),
        "A_operation_table_values_compared": 512,
        "A_entry_records_compared": 16,
        "B_complete_records_compared": 64,
        "B_temperature_current_injection_values_compared": 64 * (12 + 18 + 6),
        "B_interior_equations_checked": 64 * 6,
        "interior_paths_to_boundary": paths,
        "independence": "No import or execution of either supplied evaluator; full 12-by-12 system with forward elimination/back substitution for B."
    }
    (HERE / "native-verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2))
