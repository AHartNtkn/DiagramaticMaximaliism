#!/usr/bin/env python3
"""Exact, dependency-free certificate generation and display synthesis for Q157.

Python 3.10+. Run `python3 q157.py --self-test --out checks.json` or
`python3 q157.py --input examples/five-vectors.json --intervals 1 --out result.json`.
All arithmetic is exact. Layout enumeration is factorial; no scalability claim.
"""
from __future__ import annotations

import argparse
from collections import deque
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from math import isqrt
from pathlib import Path
from typing import Any


def indices(mask: int, n: int) -> list[int]:
    return [i for i in range(n) if mask >> i & 1]


def submasks(mask: int):
    current = mask
    while True:
        yield current
        if not current:
            return
        current = (current - 1) & mask


def is_prime(p: int) -> bool:
    return p >= 2 and all(p % d for d in range(2, isqrt(p) + 1))


def scalar(x: Any, p: int):
    if isinstance(x, (float, bool)) or not isinstance(x, (int, str, Fraction)):
        raise ValueError("Exact coordinates must be integers or rational strings, never JSON floats")
    value = Fraction(str(x))
    return (value.numerator * pow(value.denominator % p, -1, p)) % p if p else value


def norm(x, p: int):
    return x % p if p else x


def solve(rows, rhs, nvars: int, p: int):
    """One exact solution of rows*x=rhs, or None. Free variables are zero."""
    zero = scalar(0, p)
    matrix = [[scalar(x, p) for x in row] + [scalar(y, p)]
              for row, y in zip(rows, rhs)]
    if len(rows) != len(rhs) or any(len(row) != nvars for row in rows):
        raise ValueError("Invalid linear system dimensions")
    pivots = []
    r = 0
    for c in range(nvars):
        pivot = next((j for j in range(r, len(matrix)) if matrix[j][c]), None)
        if pivot is None:
            continue
        matrix[r], matrix[pivot] = matrix[pivot], matrix[r]
        inv = pow(matrix[r][c], -1, p) if p else 1 / matrix[r][c]
        matrix[r] = [norm(x * inv, p) for x in matrix[r]]
        for j in range(len(matrix)):
            if j != r and matrix[j][c]:
                f = matrix[j][c]
                matrix[j] = [norm(x - f * y, p)
                             for x, y in zip(matrix[j], matrix[r])]
        pivots.append(c)
        r += 1
        if r == len(matrix):
            break
    if any(all(x == 0 for x in row[:-1]) and row[-1] != 0 for row in matrix):
        return None
    answer = [zero] * nvars
    for j, c in enumerate(pivots):
        answer[c] = matrix[j][-1]
    return answer


def json_scalar(value):
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else str(value)
    return value


class Source:
    """Semantic adapters. The generator below sees only closure membership."""

    def __init__(self, data: dict):
        self.data = data
        self.kind = data["type"]
        self.cache: dict[int, int] = {}
        if self.kind == "graph":
            self.vertices = list(data["vertices"])
            if any(not isinstance(v, str) or not v for v in self.vertices):
                raise ValueError("Vertex identifiers must be nonempty strings")
            if len(set(self.vertices)) != len(self.vertices):
                raise ValueError("Vertex identifiers must be distinct")
            self.edges = list(data["edges"])
            self.labels = [e["id"] for e in self.edges]
            seen = set()
            for e in self.edges:
                if e["u"] not in self.vertices or e["v"] not in self.vertices:
                    raise ValueError("Every endpoint must name a supplied vertex")
                key = frozenset((e["u"], e["v"]))
                if len(key) != 2 or key in seen:
                    raise ValueError("Graph input must be simple and loopless")
                seen.add(key)
        elif self.kind == "vectors":
            self.p = data.get("p", 0)
            if type(self.p) is not int:
                raise ValueError("p must be an integer")
            if self.p and not is_prime(self.p):
                raise ValueError("p must be zero (rationals) or a prime")
            self.labels = [v["id"] for v in data["vectors"]]
            self.vectors = [[scalar(x, self.p) for x in v["coords"]]
                            for v in data["vectors"]]
            self.dimension = len(self.vectors[0]) if self.vectors else 0
            if any(len(v) != self.dimension for v in self.vectors):
                raise ValueError("Vector dimensions must agree")
        elif self.kind == "truth":
            self.labels = list(data["atoms"])
            self.truth_rows = []
            for row in data["valuations"]:
                if len(row) != len(self.labels) or any(x not in (0, 1, False, True) for x in row):
                    raise ValueError("Valuations must be Boolean rows of the stated width")
                self.truth_rows.append(sum(int(bool(x)) << i for i, x in enumerate(row)))
        else:
            raise ValueError("type must be graph, vectors, or truth")
        if any(not isinstance(x, str) or not x for x in self.labels):
            raise ValueError("Native element identifiers must be nonempty strings")
        if len(set(self.labels)) != len(self.labels):
            raise ValueError("Native element identifiers must be distinct")
        self.n = len(self.labels)
        self.full = (1 << self.n) - 1

    def names(self, mask: int):
        return [self.labels[i] for i in indices(mask, self.n)]

    def reachable(self, mask: int, start):
        adjacent = {v: [] for v in self.vertices}
        for i in indices(mask, self.n):
            e = self.edges[i]
            adjacent[e["u"]].append((e["v"], i))
            adjacent[e["v"]].append((e["u"], i))
        previous = {start: None}
        queue = deque([start])
        while queue:
            u = queue.popleft()
            for v, i in adjacent[u]:
                if v not in previous:
                    previous[v] = (u, i)
                    queue.append(v)
        return previous

    def combination(self, mask: int, e: int):
        chosen = indices(mask, self.n)
        rows = [[self.vectors[i][j] for i in chosen] for j in range(self.dimension)]
        return solve(rows, self.vectors[e], len(chosen), self.p)

    def closure(self, mask: int):
        if mask not in self.cache:
            if self.kind == "graph":
                groups = {v: self.reachable(mask, v) for v in self.vertices}
                result = sum((e["v"] in groups[e["u"]]) << i
                             for i, e in enumerate(self.edges))
            elif self.kind == "vectors":
                result = sum((self.combination(mask, e) is not None) << e
                             for e in range(self.n))
            else:
                result = self.full
                for row in self.truth_rows:
                    if row & mask == mask:
                        result &= row
            self.cache[mask] = result
        return self.cache[mask]

    def entails(self, mask: int, e: int):
        return bool(self.closure(mask) >> e & 1)

    def countermodel(self, mask: int, e: int):
        assert not self.entails(mask, e)
        if self.kind == "graph":
            edge = self.edges[e]
            connected = self.reachable(mask, edge["u"])
            coloring = {v: int(v not in connected) for v in self.vertices}
            assert coloring[edge["u"]] != coloring[edge["v"]]
            assert all(coloring[self.edges[i]["u"]] == coloring[self.edges[i]["v"]]
                       for i in indices(mask, self.n))
            return {"kind": "vertex_coloring", "values": coloring,
                    "target_endpoints": [edge["u"], edge["v"]]}
        if self.kind == "vectors":
            rows = [self.vectors[i] for i in indices(mask, self.n)] + [self.vectors[e]]
            z = solve(rows, [0] * (len(rows) - 1) + [1], self.dimension, self.p)
            assert z is not None
            dot = lambda v: norm(sum(x * y for x, y in zip(v, z)), self.p)
            assert all(dot(self.vectors[i]) == 0 for i in indices(mask, self.n))
            assert dot(self.vectors[e]) == 1
            return {"kind": "annihilating_functional", "coordinates": list(map(json_scalar, z)),
                    "retained_values": 0, "target_value": 1,
                    "meaning": "zero and this functional agree on retained readings, differ on target"}
        for j, row in enumerate(self.truth_rows):
            if row & mask == mask and not (row >> e & 1):
                return {"kind": "valuation", "index": j, "true_atoms": self.names(row)}
        raise AssertionError("A false finite entailment must have a countervaluation")

    def positive_witness(self, mask: int, e: int):
        assert self.entails(mask, e)
        if self.kind == "graph":
            edge = self.edges[e]
            previous = self.reachable(mask, edge["u"])
            v = edge["v"]
            vertices, path = [v], []
            while v != edge["u"]:
                u, i = previous[v]
                path.append(self.labels[i])
                vertices.append(u)
                v = u
            return {"kind": "path", "vertices": vertices[::-1], "edges": path[::-1]}
        if self.kind == "vectors":
            coefficients = self.combination(mask, e)
            assert coefficients is not None
            chosen = indices(mask, self.n)
            for j in range(self.dimension):
                assert norm(sum(c * self.vectors[i][j] for c, i in zip(coefficients, chosen)), self.p) == self.vectors[e][j]
            return {"kind": "linear_combination", "coefficients":
                    {self.labels[i]: json_scalar(c) for i, c in zip(chosen, coefficients)}}
        eligible = [j for j, row in enumerate(self.truth_rows) if row & mask == mask]
        return {"kind": "finite_entailment", "satisfying_valuation_indices": eligible,
                "vacuous": not eligible}


def minimal_members(universe: int, predicate):
    """For an upward-closed predicate, immediate deletions certify minimality."""
    result = []
    for mask in sorted(submasks(universe), key=lambda x: (x.bit_count(), x)):
        if predicate(mask) and all(not predicate(mask ^ (1 << i)) for i in indices(mask, universe.bit_length())):
            result.append(mask)
    return result


def generate(source: Source):
    """No target, desired capability, domain tag, design, or score is an argument."""
    families, capabilities, statuses = [], [], []
    for e, label in enumerate(source.labels):
        universe = source.full ^ (1 << e)
        positive = minimal_members(universe, lambda a: source.entails(a, e))
        negative = minimal_members(universe, lambda d: not source.entails(universe ^ d, e))
        dual = minimal_members(universe, lambda d: all(d & a for a in positive))
        assert negative == dual, "Direct negative semantics must equal transversal dualization"
        families.append({"target_index": e, "target": label, "positive": positive, "negative": negative})
        for prefix, requirements in (("W", positive), ("B", negative)):
            if requirements and requirements != [0]:
                capabilities.append({"id": f"{prefix}:{label}", "kind": prefix,
                                     "target_index": e, "requirements": requirements})
        if not positive:
            statuses.append({"target": label, "status": "no_alternative_entailment", "blocking_deletion": []})
        elif positive == [0]:
            statuses.append({"target": label, "status": "entailed_without_premises", "blocking_deletion": None})
    return families, capabilities, statuses


def run_count(mask: int, order):
    answer, prior = 0, False
    for i in order:
        active = bool(mask >> i & 1)
        answer += active and not prior
        prior = active
    return answer


def interval_decomposition(mask: int, order):
    spans = []
    for j, i in enumerate(order):
        if mask >> i & 1:
            if spans and spans[-1][1] == j:
                spans[-1][1] = j + 1
            else:
                spans.append([j + 1, j + 1])
    return spans


def analyze_layouts(source: Source, capabilities, intervals: int):
    if intervals < 1:
        raise ValueError("interval budget must be positive")
    witnesses, counts = {}, {}
    requirements = {r for c in capabilities for r in c["requirements"]}
    for order in permutations(range(source.n)):
        allowed = {r for r in requirements if run_count(r, order) <= intervals}
        profile = sum(all(r in allowed for r in c["requirements"]) << j
                      for j, c in enumerate(capabilities))
        witnesses.setdefault(profile, order)
        counts[profile] = counts.get(profile, 0) + 1
    profiles = sorted(witnesses)
    maximal = [s for s in profiles if not any(s != t and s & t == s for t in profiles)]
    m = len(capabilities)
    feasible = bytearray(1 << m)
    for s in maximal:
        for t in submasks(s):
            feasible[t] = 1
    obstructions = [s for s in range(1, 1 << m) if not feasible[s]
                    and all(feasible[s ^ (1 << i)] for i in indices(s, m))]
    ids = lambda s: [capabilities[i]["id"] for i in indices(s, m)]
    signature = {c["id"]: frozenset(p for p in profiles if p >> j & 1)
                 for j, c in enumerate(capabilities)}
    equivalent = []
    ungrouped = set(signature)
    while ungrouped:
        first = min(ungrouped)
        group = sorted(c for c in ungrouped if signature[c] == signature[first])
        ungrouped.difference_update(group)
        if len(group) > 1:
            equivalent.append(group)
    return {"interval_budget": intervals, "orders_checked": sum(counts.values()),
            "distinct_profiles": len(profiles),
            "maximal_profiles": [{"capabilities": ids(s),
                                  "order": [source.labels[i] for i in witnesses[s]],
                                  "orders_with_exact_profile": counts[s]}
                                 for s in maximal],
            "minimal_infeasible_bundles": [ids(s) for s in obstructions],
            "device_equivalent_capabilities": equivalent}


def analyze(data: dict, intervals: int = 1, certificates: bool = True):
    source = Source(data)
    families, capabilities, statuses = generate(source)
    result = {"source": data, "policy": "all minimal positive and negative entailment certificates",
              "active_capabilities": [], "statuses": statuses, "families": []}
    for family in families:
        e = family["target_index"]
        entry = {"target": family["target"], "supports": [], "blockers": []}
        for a in family["positive"]:
            cert = {"elements": source.names(a)}
            if certificates:
                cert["witness"] = source.positive_witness(a, e)
                cert["minimality"] = [{"remove": source.labels[i],
                                       "countermodel": source.countermodel(a ^ (1 << i), e)}
                                      for i in indices(a, source.n)]
            entry["supports"].append(cert)
        universe = source.full ^ (1 << e)
        for d in family["negative"]:
            retained = universe ^ d
            cert = {"elements": source.names(d), "retained": source.names(retained)}
            if certificates:
                cert["countermodel"] = source.countermodel(retained, e)
                cert["minimality"] = [{"restore": source.labels[i],
                                       "witness": source.positive_witness(retained | (1 << i), e)}
                                      for i in indices(d, source.n)]
            entry["blockers"].append(cert)
        result["families"].append(entry)
    for c in capabilities:
        result["active_capabilities"].append({"id": c["id"], "kind": c["kind"],
                                               "target": source.labels[c["target_index"]],
                                               "required_sets": [source.names(a) for a in c["requirements"]]})
    result["display"] = analyze_layouts(source, capabilities, intervals)
    return result


def cycle(n: int):
    return {"type": "graph", "vertices": [str(i) for i in range(n)],
            "edges": [{"id": chr(97 + i), "u": str(i), "v": str((i + 1) % n)} for i in range(n)]}


def uniform_rank_two(n: int, p: int = 0):
    return {"type": "vectors", "p": p,
            "vectors": [{"id": chr(97 + i), "coords": [1, i]} for i in range(n)]}


def fan(m: int, dimension: int | None = None):
    d = dimension or m + 1
    basis = [[int(i == j) for i in range(d)] for j in range(m + 1)]
    vectors = [{"id": "a", "coords": basis[0]}]
    for j in range(1, m + 1):
        vectors += [{"id": chr(96 + 2 * j), "coords": basis[j]},
                    {"id": chr(97 + 2 * j), "coords": [x ^ y for x, y in zip(basis[0], basis[j])]}]
    return {"type": "vectors", "p": 2, "vectors": vectors}


def profile_sets(result):
    return {frozenset(x["capabilities"]) for x in result["display"]["maximal_profiles"]}


def explicit_truth_check(source: Source):
    """Independent truth-table check of graph/span adapters, including all masks."""
    if source.kind == "graph":
        rows = []
        for values in product((0, 1), repeat=len(source.vertices)):
            v = dict(zip(source.vertices, values))
            rows.append([int(v[e["u"]] == v[e["v"]]) for e in source.edges])
    elif source.kind == "vectors" and source.p:
        rows = [[int(sum(x * y for x, y in zip(v, values)) % source.p == 0)
                 for v in source.vectors]
                for values in product(range(source.p), repeat=source.dimension)]
    else:
        raise ValueError("Independent finite truth check needs graph or finite field")
    truth = Source({"type": "truth", "atoms": source.labels, "valuations": rows})
    for mask in range(1 << source.n):
        assert source.closure(mask) == truth.closure(mask)
    return {"valuation_count": len(rows), "subsets_checked": 1 << source.n}


def self_test():
    checks = []
    # The supplied control uses orbit capabilities; it is not an input preset to generate().
    a = [0b0011, 0b1100]
    b = [0b0101, 0b1010]
    orders = list(permutations(range(4)))
    fits = lambda p, rows: all(run_count(s, p) <= 1 for s in rows)
    assert any(fits(p, a) for p in orders) and any(fits(p, b) for p in orders)
    assert not any(fits(p, a + b) for p in orders)
    assert any(fits(p, a + a) for p in orders)
    square = [[0, 1], [2, 3]]
    square_pairs = [{*row} for row in square] + [{square[0][j], square[1][j]} for j in range(2)]
    assert all(set(indices(s, 4)) in square_pairs for s in a + b)
    checks.append({"name": "control, duplicate command, and square", "orders": 24})
    # All simple graphs on four named vertices: semantics, not just a duplicated algorithm.
    pairs = list(combinations(range(4), 2))
    for graphmask in range(1 << len(pairs)):
        data = {"type": "graph", "vertices": list(map(str, range(4))),
                "edges": [{"id": str(j), "u": str(u), "v": str(v)}
                          for j, (u, v) in enumerate(pairs) if graphmask >> j & 1]}
        src = Source(data)
        explicit_truth_check(src)
        generate(src)
    checks.append({"name": "graph semantic adapters and blocker duality", "graphs": 64})
    # Interval run counts independently agree with explicitly enumerated intervals.
    interval_checks = 0
    for n in range(1, 8):
        order = tuple(range(n))
        available = {0}
        for i in range(n):
            for j in range(i, n):
                available.add(sum(1 << k for k in order[i:j + 1]))
        for mask in range(1 << n):
            assert (run_count(mask, order) <= 1) == (mask in available)
            assert len(interval_decomposition(mask, order)) == run_count(mask, order)
            interval_checks += 1
    checks.append({"name": "interval semantics", "subsets": interval_checks})
    for n in range(3, 8):
        r = analyze(cycle(n), certificates=(n <= 4))
        labels = [chr(97 + i) for i in range(n)]
        all_b = {f"B:{x}" for x in labels}
        expected = {frozenset(all_b | {f"W:{x}", f"W:{y}"}) for x, y in combinations(labels, 2)}
        assert profile_sets(r) == expected
        assert len(r["display"]["minimal_infeasible_bundles"]) == len(list(combinations(labels, 3)))
    checks.append({"name": "cycle family complete frontier", "sizes": list(range(3, 8))})
    for n in range(4, 7):
        src = Source(uniform_rank_two(n))
        families, caps, _ = generate(src)
        for f in families:
            e = f["target_index"]
            u = src.full ^ (1 << e)
            assert set(f["positive"]) == {s for s in submasks(u) if s.bit_count() == 2}
            assert set(f["negative"]) == {s for s in submasks(u) if s.bit_count() == n - 2}
        assert profile_sets(analyze(uniform_rank_two(n), certificates=False)) == {frozenset()}
        budget = min(3, n - 2)
        for order in permutations(range(n)):
            needed = max(run_count(s, order) for c in caps for s in c["requirements"])
            assert needed == budget
    checks.append({"name": "rank-two families and exact joint interval budgets", "sizes": [4, 5, 6]})
    five = fan(2, 4)
    r = analyze(five)
    expected = {frozenset(["W:a"]), frozenset(["W:b", "B:d", "B:e"]),
                frozenset(["W:c", "B:d", "B:e"]), frozenset(["W:d", "B:b", "B:c"]),
                frozenset(["W:e", "B:b", "B:c"])}
    assert profile_sets(r) == expected
    truth_audit = explicit_truth_check(Source(five))
    assert len(profile_sets(analyze(five, 2))) == 1
    assert len(next(iter(profile_sets(analyze(five, 2))))) == 10
    checks.append({"name": "five-vector native certificates and complete profiles", "orders": 120, **truth_audit})
    # Native, harmless re-description: invertible row operation; then relabel/reorder atoms.
    transformed = json.loads(json.dumps(five))
    for v in transformed["vectors"]:
        v["coords"][0] ^= v["coords"][1]
    assert profile_sets(analyze(transformed, certificates=False)) == expected
    a_src, b_src = Source(five), Source(transformed)
    for mask in range(1 << a_src.n):
        assert a_src.closure(mask) == b_src.closure(mask)
    renamed = json.loads(json.dumps(transformed))
    renaming = {x: "native-" + str(4 - i) for i, x in enumerate(a_src.labels)}
    for v in renamed["vectors"]:
        v["id"] = renaming[v["id"]]
    renamed["vectors"].reverse()
    renamed_expected = {frozenset(c[:2] + renaming[c[2:]] for c in s) for s in expected}
    assert profile_sets(analyze(renamed, certificates=False)) == renamed_expected
    checks.append({"name": "invertible coordinate change and native identifier permutation", "subsets": 32})
    changed = json.loads(json.dumps(five))
    changed["vectors"][-1]["coords"] = [0, 0, 0, 1]
    r_changed = analyze(changed)
    all_b = {"B:a", "B:b", "B:c"}
    changed_expected = {frozenset(all_b | set(pair)) for pair in combinations(["W:a", "W:b", "W:c"], 2)}
    assert profile_sets(r_changed) == changed_expected
    assert {x["target"] for x in r_changed["statuses"]} == {"d", "e"}
    checks.append({"name": "changed law and unavailable recovery status", "maximal_profiles": 3})
    r_fan3 = analyze(fan(3), certificates=False)
    assert profile_sets(r_fan3) == {frozenset(["W:a"])}
    explicit_truth_check(Source(fan(3)))
    checks.append({"name": "larger fan introduces new obstructions", "elements": 7, "orders": 5040})
    # Degenerate native facts must be status reports, never vacuous recovery promises.
    for data in [
        {"type": "vectors", "p": 2, "vectors": [{"id": "z", "coords": [0, 0]}]},
        {"type": "graph", "vertices": ["u", "v"], "edges": [{"id": "bridge", "u": "u", "v": "v"}]},
        {"type": "truth", "atoms": ["tautology", "independent"], "valuations": [[1, 0], [1, 1]]},
        {"type": "truth", "atoms": [], "valuations": [[]]},
    ]:
        assert not analyze(data)["active_capabilities"]
    checks.append({"name": "empty, tautological, and unavailable cases", "cases": 4})
    return {"status": "passed", "check_groups": len(checks), "checks": checks,
            "five_vector_result": r, "changed_law_result": r_changed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--intervals", type=int, default=1)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--omit-certificates", action="store_true")
    args = parser.parse_args()
    if args.self_test == bool(args.input):
        parser.error("Choose exactly one of --self-test and --input")
    result = self_test() if args.self_test else analyze(json.loads(args.input.read_text()), args.intervals, not args.omit_certificates)
    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(text, encoding="utf-8")
        print(json.dumps({"status": "written", "path": str(args.out.resolve()), "bytes": args.out.stat().st_size}))
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
