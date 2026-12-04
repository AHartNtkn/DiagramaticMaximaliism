"""Generate minimal entailment certificates and complete fixed-line capability bundles."""
from __future__ import annotations

from collections import deque
from fractions import Fraction
from itertools import permutations
from math import isqrt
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
    for mask in submasks(universe):
        if predicate(mask) and all(not predicate(mask ^ (1 << i)) for i in indices(mask, universe.bit_length())):
            result.append(mask)
    return sorted(result, key=lambda x: (x.bit_count(), x))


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
