#!/usr/bin/env python3
"""Exact native-witness reconstruction for finite connected difference graphs.

Python 3.10+, standard library only.  All arithmetic is rational.

For each oriented edge u -> v, the input means
    a - eps <= p[v] - p[u] <= a + eps,
with one gauge choice p[root] = 0.  Parallel edges and self-loops are allowed.

Commands:
    python3 Q177-native-witness.py --demo
    python3 Q177-native-witness.py --self-test
    python3 Q177-native-witness.py --solve problem.json
    python3 Q177-native-witness.py --verify report.json
    python3 Q177-native-witness.py --verify report.json --against problem.json

Use '-' in place of a filename to read standard input.  A problem is JSON:
    {"n":3,"root":0,"edges":[
      {"u":0,"v":1,"a":"60","eps":"2"},
      {"u":1,"v":2,"a":"93","eps":"2"},
      {"u":0,"v":2,"a":"150","eps":"2"}],
     "queries":[[0,1],[1,2],[0,2]]}

Integers, finite decimal strings, and fraction strings are accepted as rationals.
JSON floating-point numbers are rejected: use strings for nonintegral values.
Arc 2*i is the forward inequality for edge i; arc 2*i+1 is its reverse.

Feasibility: Bellman-Ford, O(n*m) rational operations.
Pair readback: Floyd-Warshall, O(n^3) rational operations.
Uniform repair: fixed-root Karp minimum-cycle-mean DP, O(n*m+n^2)
operations and O(n^2) memory, followed by Bellman-Ford and a tight-arc cycle.
The uniform repair radius minimizes max_e |p[v]-p[u]-a_e|.  It is a separate
quantity from the supplied per-edge measurement uncertainties eps_e.

Karp's formula is Theorem 1 of Richard M. Karp, "A Characterization of the
Minimum Cycle Mean in a Digraph", UCB/ERL M77/47 (1977), pp. 1-3:
https://www2.eecs.berkeley.edu/Pubs/TechRpts/1977/Archive/ERL-m-77-47.pdf

The verify_* routines do not call any reconstruction or optimization routine.
They check rational inequalities, directed paths/cycles, and attaining native
potentials.  A uniform-repair certificate is a feasible potential at radius t
and a directed cycle whose shifted cost is zero.  Their combination proves
that the reported t is exactly optimal.  The exhaustive cycle routine is used
only by --self-test to check the polynomial optimizer independently.
Without --against, verification concerns the problem embedded in the report.
With --against, the normalized external problem and ordered requested queries
must match.  This binds mathematical inputs; it does not authenticate sensors.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import json
from pathlib import Path
import random
import sys
from typing import Any, Iterable


Q = Fraction


def rational(value: Any) -> Q:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool) or not isinstance(value, (int, str)):
        raise ValueError("A rational must be an integer or an exact string.")
    try:
        return Q(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"Invalid rational: {value!r}") from exc


def integer(value: Any, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f"{label} must be an integer.")
    return value


def encoded(value: Any) -> Any:
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {key: encoded(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [encoded(item) for item in value]
    return value


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    a: Q
    eps: Q


@dataclass(frozen=True)
class Problem:
    n: int
    root: int
    edges: tuple[Edge, ...]

    def data(self) -> dict[str, Any]:
        return {
            "n": self.n,
            "root": self.root,
            "edges": [
                {"u": e.u, "v": e.v, "a": str(e.a), "eps": str(e.eps)}
                for e in self.edges
            ],
        }


@dataclass(frozen=True)
class Arc:
    index: int
    u: int
    v: int
    cost: Q


def problem_from_data(data: dict[str, Any]) -> Problem:
    if not isinstance(data, dict):
        raise ValueError("A problem must be a JSON dictionary.")
    n = integer(data.get("n"), "n")
    if n < 1:
        raise ValueError("n must be positive.")
    root = integer(data.get("root", 0), "root")
    if not 0 <= root < n:
        raise ValueError("root is outside the vertex set.")
    raw_edges = data.get("edges")
    if not isinstance(raw_edges, list):
        raise ValueError("edges must be a list.")
    edges = []
    adjacency = [[] for _ in range(n)]
    for raw in raw_edges:
        if not isinstance(raw, dict):
            raise ValueError("Each edge must be a dictionary.")
        u = integer(raw.get("u"), "edge.u")
        v = integer(raw.get("v"), "edge.v")
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("An edge endpoint is outside the vertex set.")
        a = rational(raw.get("a"))
        eps = rational(raw.get("eps", 0))
        if eps < 0:
            raise ValueError("Measurement uncertainties must be nonnegative.")
        edges.append(Edge(u, v, a, eps))
        adjacency[u].append(v)
        adjacency[v].append(u)
    seen = {root}
    stack = [root]
    while stack:
        u = stack.pop()
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    if len(seen) != n:
        raise ValueError("The graph must be connected; add relative anchors first.")
    return Problem(n, root, tuple(edges))


def arcs(problem: Problem, uniform: Q | None = None) -> list[Arc]:
    result = []
    for i, e in enumerate(problem.edges):
        eps = e.eps if uniform is None else uniform
        result.append(Arc(2 * i, e.u, e.v, e.a + eps))
        result.append(Arc(2 * i + 1, e.v, e.u, -e.a + eps))
    return result


def vertex(problem: Problem, value: Any) -> int:
    result = integer(value, "vertex")
    if not 0 <= result < problem.n:
        raise ValueError("A vertex is outside the vertex set.")
    return result


def requested_queries(problem: Problem, data: dict[str, Any]) -> list[tuple[int, int]]:
    raw = data.get("queries", [[problem.root, v] for v in range(problem.n)])
    if not isinstance(raw, list):
        raise ValueError("queries must be a list of [source,target] pairs.")
    result = []
    for query in raw:
        if not isinstance(query, list) or len(query) != 2:
            raise ValueError("Each query must be a [source,target] pair.")
        result.append((vertex(problem, query[0]), vertex(problem, query[1])))
    return result


# Independent certificate verification.  None of these routines calls a solver.
def verify_potential(problem: Problem, values: Iterable[Any],
                     uniform: Q | None = None) -> list[Q]:
    p = [rational(item) for item in values]
    if len(p) != problem.n or p[problem.root] != 0:
        raise ValueError("Potential has the wrong size or the wrong anchor.")
    if uniform is not None and uniform < 0:
        raise ValueError("A uniform repair radius must be nonnegative.")
    for i, e in enumerate(problem.edges):
        eps = e.eps if uniform is None else uniform
        if abs(p[e.v] - p[e.u] - e.a) > eps:
            raise ValueError(f"Potential violates edge {i}.")
    return p


def verify_path(problem: Problem, ids: Iterable[Any], start: int, end: int,
                uniform: Q | None = None, require_nonempty: bool = False) -> Q:
    table = arcs(problem, uniform)
    current = vertex(problem, start)
    vertex(problem, end)
    path = list(ids)
    if require_nonempty and not path:
        raise ValueError("A cycle certificate must be nonempty.")
    weight = Q(0)
    for raw in path:
        index = integer(raw, "arc index")
        if not 0 <= index < len(table):
            raise ValueError("An arc index is outside the arc table.")
        edge = table[index]
        if edge.u != current:
            raise ValueError("The certificate is not a directed path.")
        current = edge.v
        weight += edge.cost
    if current != end:
        raise ValueError("The path has the wrong final vertex.")
    return weight


def verify_cycle(problem: Problem, ids: Iterable[Any],
                 uniform: Q | None = None) -> Q:
    cycle = list(ids)
    if not cycle:
        raise ValueError("A cycle certificate must be nonempty.")
    first = integer(cycle[0], "first cycle arc")
    table = arcs(problem, uniform)
    if not 0 <= first < len(table):
        raise ValueError("The first cycle arc is invalid.")
    start = table[first].u
    return verify_path(problem, cycle, start, start, uniform, True)


def verify_feasibility(problem: Problem, certificate: dict[str, Any]) -> None:
    status = certificate.get("status")
    if status == "feasible":
        verify_potential(problem, certificate["potential"])
    elif status == "infeasible":
        weight = verify_cycle(problem, certificate["negative_cycle"])
        if weight >= 0 or weight != rational(certificate["weight"]):
            raise ValueError("The infeasibility cycle is not strictly negative.")
    else:
        raise ValueError("Unknown feasibility status.")


def verify_optimum(problem: Problem, certificate: dict[str, Any]) -> None:
    radius = rational(certificate["radius"])
    p = verify_potential(problem, certificate["potential"], radius)
    if rational(certificate["minimum_base_cycle_mean"]) != -radius:
        raise ValueError("The claimed minimum mean disagrees with the radius.")
    cycle = certificate["critical_cycle"]
    if problem.edges:
        shifted = verify_cycle(problem, cycle, radius)
        base = verify_cycle(problem, cycle, Q(0))
        if shifted != 0 or base != -len(cycle) * radius:
            raise ValueError("The cycle does not establish the claimed lower bound.")
        if base != rational(certificate["base_cycle_weight"]):
            raise ValueError("The reported base cycle weight is incorrect.")
    elif (radius != 0 or cycle or problem.n != 1
          or rational(certificate["base_cycle_weight"]) != 0):
        raise ValueError("Incorrect certificate for the edgeless singleton.")
    fits = all(abs(p[e.v] - p[e.u] - e.a) <= e.eps for e in problem.edges)
    if certificate.get("fits_supplied_errors") is not fits:
        raise ValueError("Incorrect claim about the original measurement errors.")


def verify_pair_range(problem: Problem, certificate: dict[str, Any]) -> None:
    s = vertex(problem, certificate["s"])
    t = vertex(problem, certificate["t"])
    lower = rational(certificate["lower"])
    upper = rational(certificate["upper"])
    if verify_path(problem, certificate["upper_path"], s, t) != upper:
        raise ValueError("The upper path does not prove its bound.")
    if verify_path(problem, certificate["lower_path"], t, s) != -lower:
        raise ValueError("The reverse path does not prove its lower bound.")
    lo_p = verify_potential(problem, certificate["lower_witness"])
    hi_p = verify_potential(problem, certificate["upper_witness"])
    if lo_p[t] - lo_p[s] != lower or hi_p[t] - hi_p[s] != upper:
        raise ValueError("A claimed endpoint is not attained by its witness.")
    if lower > upper:
        raise ValueError("The interval endpoints are reversed.")


def verify_linear_range(problem: Problem, certificate: dict[str, Any]) -> None:
    coeff = [rational(x) for x in certificate["coefficients"]]
    if len(coeff) != problem.n or sum(coeff) != 0:
        raise ValueError("The linear query must be invariant under translation.")
    table = arcs(problem)
    for side, sign in (("upper", Q(1)), ("lower", Q(-1))):
        target = sign * rational(certificate[side])
        derived = [Q(0)] * problem.n
        bound = Q(0)
        for term in certificate[side + "_dual"]:
            index = integer(term["arc"], "dual arc")
            multiplier = rational(term["multiplier"])
            if not 0 <= index < len(table) or multiplier < 0:
                raise ValueError("Invalid nonnegative dual multiplier.")
            edge = table[index]
            derived[edge.u] -= multiplier
            derived[edge.v] += multiplier
            bound += multiplier * edge.cost
        if derived != [sign * x for x in coeff] or bound != target:
            raise ValueError("The dual combination does not prove its bound.")
        p = verify_potential(problem, certificate[side + "_witness"])
        if sum(x * y for x, y in zip(coeff, p)) != rational(certificate[side]):
            raise ValueError("The proposed endpoint is not attained.")


def verify_graph_report(report: dict[str, Any]) -> None:
    if report.get("schema") != "q177-graph-report-v1":
        raise ValueError("Unknown graph report schema.")
    problem = problem_from_data(report["problem"])
    verify_feasibility(problem, report["feasibility"])
    verify_optimum(problem, report["uniform_repair"])
    ranges = report.get("pair_ranges", [])
    if report["feasibility"]["status"] != "feasible" and ranges:
        raise ValueError("An infeasible graph cannot have native readback ranges.")
    for certificate in ranges:
        verify_pair_range(problem, certificate)


def verify_against(report: dict[str, Any], external_data: dict[str, Any]) -> None:
    if report.get("schema") != "q177-graph-report-v1":
        raise ValueError("--against applies to one graph report, not a demonstration bundle.")
    expected = problem_from_data(external_data)
    embedded = problem_from_data(report["problem"])
    if expected != embedded:
        raise ValueError("The report's native problem differs from the external input.")
    required = requested_queries(expected, external_data)
    actual = [(integer(item["s"], "query source"), integer(item["t"], "query target"))
              for item in report.get("pair_ranges", [])]
    expected_ranges = required if report["feasibility"]["status"] == "feasible" else []
    if actual != expected_ranges:
        raise ValueError("The report omits, adds, or reorders the requested readback queries.")


# Reconstruction and optimization.
def bellman_ford(problem: Problem, uniform: Q | None = None) -> dict[str, Any]:
    table = arcs(problem, uniform)
    distance = [Q(0)] * problem.n  # An implicit source has zero arcs to all nodes.
    predecessor: list[int | None] = [None] * problem.n
    last: int | None = None
    for _ in range(problem.n):
        last = None
        for edge in table:
            candidate = distance[edge.u] + edge.cost
            if candidate < distance[edge.v]:
                distance[edge.v] = candidate
                predecessor[edge.v] = edge.index
                last = edge.v
        if last is None:
            origin = distance[problem.root]
            p = [value - origin for value in distance]
            verify_potential(problem, p, uniform)
            return {"status": "feasible", "potential": p}
    if last is None:
        raise RuntimeError("Bellman-Ford reached an impossible state.")
    current = last
    for _ in range(problem.n):
        index = predecessor[current]
        if index is None:
            raise RuntimeError("A negative-cycle predecessor is missing.")
        current = table[index].u
    start = current
    reverse_cycle = []
    while True:
        index = predecessor[current]
        if index is None:
            raise RuntimeError("A cycle predecessor is missing.")
        reverse_cycle.append(index)
        current = table[index].u
        if current == start:
            break
        if len(reverse_cycle) > problem.n:
            raise RuntimeError("Negative-cycle extraction did not close.")
    cycle = list(reversed(reverse_cycle))
    weight = verify_cycle(problem, cycle, uniform)
    if weight >= 0:
        raise RuntimeError("The extracted cycle is not negative.")
    return {"status": "infeasible", "negative_cycle": cycle, "weight": weight}


def floyd_warshall(problem: Problem) -> tuple[list[list[Q]], list[list[int | None]]]:
    n = problem.n
    distance: list[list[Q | None]] = [[None] * n for _ in range(n)]
    first: list[list[int | None]] = [[None] * n for _ in range(n)]
    for v in range(n):
        distance[v][v] = Q(0)
    for edge in arcs(problem):
        previous = distance[edge.u][edge.v]
        if previous is None or edge.cost < previous:
            distance[edge.u][edge.v] = edge.cost
            first[edge.u][edge.v] = edge.index
    for k in range(n):
        for i in range(n):
            for j in range(n):
                left, right = distance[i][k], distance[k][j]
                if left is None or right is None:
                    continue
                candidate = left + right
                previous = distance[i][j]
                if previous is None or candidate < previous:
                    distance[i][j] = candidate
                    initial = first[i][k] if first[i][k] is not None else first[k][j]
                    if initial is None:
                        raise RuntimeError("A shortest path is missing.")
                    first[i][j] = initial
        if any(distance[v][v] is not None and distance[v][v] < 0 for v in range(n)):
            raise ValueError("Readback requires a feasible graph.")
    if any(item is None for row in distance for item in row):
        raise RuntimeError("The connected graph has an unreachable vertex.")
    return distance, first  # type: ignore[return-value]


def pair_range(problem: Problem, distance: list[list[Q]],
               first: list[list[int | None]], s: int, t: int) -> dict[str, Any]:
    vertex(problem, s)
    vertex(problem, t)
    table = arcs(problem)

    def path(start: int, end: int) -> list[int]:
        result = []
        current = start
        while current != end:
            index = first[current][end]
            if index is None:
                raise RuntimeError("A shortest path is missing its initial arc.")
            result.append(index)
            current = table[index].v
            if len(result) >= problem.n:
                raise RuntimeError("Shortest-path reconstruction found a cycle.")
        return result

    upper_p = [value - distance[s][problem.root] for value in distance[s]]
    lower_p = [value - distance[t][problem.root] for value in distance[t]]
    result = {
        "s": s,
        "t": t,
        "lower": -distance[t][s],
        "upper": distance[s][t],
        "lower_path": path(t, s),
        "upper_path": path(s, t),
        "lower_witness": lower_p,
        "upper_witness": upper_p,
    }
    verify_pair_range(problem, result)
    return result


def minimum_cycle_mean_karp(problem: Problem) -> Q | None:
    if not problem.edges:
        return None
    table = arcs(problem, Q(0))
    n = problem.n
    dp: list[list[Q | None]] = [[None] * n for _ in range(n + 1)]
    dp[0][problem.root] = Q(0)
    for k in range(1, n + 1):
        for edge in table:
            previous = dp[k - 1][edge.u]
            if previous is None:
                continue
            candidate = previous + edge.cost
            old = dp[k][edge.v]
            if old is None or candidate < old:
                dp[k][edge.v] = candidate
    values = []
    for v in range(n):
        final = dp[n][v]
        if final is None:
            continue
        quotients = [
            (final - dp[k][v]) / (n - k)
            for k in range(n) if dp[k][v] is not None
        ]
        if not quotients:
            raise RuntimeError("Karp's reachable vertex has no shorter walk.")
        values.append(max(quotients))
    if not values:
        raise RuntimeError("A nonempty strongly connected graph has no cycle.")
    return min(values)


def tight_cycle(problem: Problem, p: list[Q], radius: Q) -> list[int]:
    table = arcs(problem, radius)
    adjacency: list[list[int]] = [[] for _ in range(problem.n)]
    for edge in table:
        reduced = edge.cost + p[edge.u] - p[edge.v]
        if reduced < 0:
            raise RuntimeError("The proposed optimum violates an inequality.")
        if reduced == 0:
            adjacency[edge.u].append(edge.index)
    color = [0] * problem.n
    parent: list[int | None] = [None] * problem.n
    for start in range(problem.n):
        if color[start]:
            continue
        color[start] = 1
        stack = [(start, iter(adjacency[start]))]
        while stack:
            u, iterator = stack[-1]
            try:
                index = next(iterator)
            except StopIteration:
                color[u] = 2
                stack.pop()
                continue
            v = table[index].v
            if color[v] == 0:
                parent[v] = index
                color[v] = 1
                stack.append((v, iter(adjacency[v])))
            elif color[v] == 1:
                reverse_path = []
                current = u
                while current != v:
                    previous = parent[current]
                    if previous is None:
                        raise RuntimeError("The DFS ancestor path is missing.")
                    reverse_path.append(previous)
                    current = table[previous].u
                return list(reversed(reverse_path)) + [index]
    raise RuntimeError("An optimal nonempty graph must have a tight cycle.")


def optimal_uniform_repair(problem: Problem) -> dict[str, Any]:
    mean = minimum_cycle_mean_karp(problem)
    if mean is None:
        result = {
            "radius": Q(0), "potential": [Q(0)],
            "minimum_base_cycle_mean": Q(0), "critical_cycle": [],
            "base_cycle_weight": Q(0), "fits_supplied_errors": True,
        }
    else:
        radius = -mean
        if radius < 0:
            raise RuntimeError("Paired reverse arcs must give a nonpositive mean.")
        reconstruction = bellman_ford(problem, radius)
        if reconstruction["status"] != "feasible":
            raise RuntimeError("Karp's optimum did not yield a feasible graph.")
        p = reconstruction["potential"]
        cycle = tight_cycle(problem, p, radius)
        result = {
            "radius": radius,
            "potential": p,
            "minimum_base_cycle_mean": mean,
            "critical_cycle": cycle,
            "base_cycle_weight": verify_cycle(problem, cycle, Q(0)),
            "fits_supplied_errors": all(
                abs(p[e.v] - p[e.u] - e.a) <= e.eps for e in problem.edges
            ),
        }
    verify_optimum(problem, result)
    return result


def solve_report(data: dict[str, Any]) -> dict[str, Any]:
    problem = problem_from_data(data)
    queries = requested_queries(problem, data)
    feasibility = bellman_ford(problem)
    report = {
        "schema": "q177-graph-report-v1",
        "problem": problem.data(),
        "feasibility": feasibility,
        "uniform_repair": optimal_uniform_repair(problem),
        "pair_ranges": [],
    }
    if feasibility["status"] == "feasible":
        distance, paths = floyd_warshall(problem)
        for s, t in queries:
            report["pair_ranges"].append(pair_range(problem, distance, paths, s, t))
    verify_graph_report(report)
    return report


def positive_problem() -> dict[str, Any]:
    return {
        "n": 3, "root": 0,
        "edges": [
            {"u": 0, "v": 1, "a": 60, "eps": 2},
            {"u": 1, "v": 2, "a": 93, "eps": 2},
            {"u": 0, "v": 2, "a": 150, "eps": 2},
        ],
        "queries": [[0, 1], [1, 2], [0, 2]],
    }


def annulus_problem() -> dict[str, Any]:
    # A_i = i, B_i = i+3.  Edge order is a_i,b_i,r_i,d_i for each i.
    edges = []
    for i in range(3):
        j = (i + 1) % 3
        for u, v, a in ((i, j, 1), (i + 3, j + 3, 1),
                        (i + 3, i, 0), (i + 3, j, 1)):
            edges.append({"u": u, "v": v, "a": a, "eps": "1/4"})
    return {"n": 6, "root": 0, "edges": edges}


def midpoint_certificate() -> dict[str, Any]:
    return {
        "coefficients": [Q(1, 2), Q(-1), Q(1, 2)],
        "lower": Q(15), "upper": Q(18),
        "lower_dual": [
            {"arc": 3, "multiplier": Q(1)},
            {"arc": 4, "multiplier": Q(1, 2)},
        ],
        "upper_dual": [
            {"arc": 4, "multiplier": Q(1, 2)},
            {"arc": 1, "multiplier": Q(1)},
        ],
        "lower_witness": [Q(0), Q(61), Q(152)],
        "upper_witness": [Q(0), Q(58), Q(152)],
    }


def native_estimation_certificate(positive: dict[str, Any]) -> dict[str, Any]:
    problem = problem_from_data(positive["problem"])
    ranges = {(item["s"], item["t"]): item for item in positive["pair_ranges"]}
    bounds = [(rational(ranges[0, v]["lower"]), rational(ranges[0, v]["upper"]))
              for v in (1, 2)]
    center = [Q(0)] + [(lower + upper) / 2 for lower, upper in bounds]
    selected = list(map(rational, positive["uniform_repair"]["potential"]))
    b_lower = problem.edges[0].a - problem.edges[0].eps
    c_upper = problem.edges[2].a + problem.edges[2].eps
    bc_lower = problem.edges[1].a - problem.edges[1].eps
    triangle = [[Q(0), b_lower, b_lower + bc_lower],
                [Q(0), b_lower, c_upper],
                [Q(0), c_upper - bc_lower, c_upper]]
    lower_bound = max((upper - lower) / 2 for lower, upper in bounds)

    def worst_error(p: list[Q]) -> Q:
        return max(max(abs(p[v] - lower), abs(p[v] - upper))
                   for v, (lower, upper) in enumerate(bounds, 1))

    farthest = max(triangle, key=lambda p: max(abs(a - b) for a, b in zip(p, selected)))
    corrections = [center[e.v] - center[e.u] - e.a for e in problem.edges]
    return {
        "metric": "anchored_coordinate_l_infinity_pixels",
        "consistent_triangle_vertices_pixels": triangle,
        "coordinate_ranges_pixels": bounds,
        "minimum_native_error_lower_bound_pixels": lower_bound,
        "selected_minimum_repair_potential_pixels": selected,
        "selected_minimum_repair_worst_native_error_pixels": worst_error(selected),
        "selected_minimum_repair_farthest_witness_pixels": farthest,
        "optimal_estimator_pixels": center,
        "optimal_estimator_worst_native_error_pixels": worst_error(center),
        "unique_native_estimation_optimum": all(upper - lower == 2 * lower_bound
                                                 for lower, upper in bounds),
        "estimator_ruler_corrections_pixels": corrections,
        "estimator_maximum_ruler_correction_pixels": max(map(abs, corrections)),
    }


def verify_native_estimation(positive: dict[str, Any], certificate: dict[str, Any]) -> None:
    problem = problem_from_data(positive["problem"])
    if problem.n != 3 or problem.root != 0 or len(problem.edges) != 3:
        raise ValueError("The positive estimator certificate needs the three named vertices.")
    if [(e.u, e.v) for e in problem.edges] != [(0, 1), (1, 2), (0, 2)]:
        raise ValueError("The estimator's edge incidences differ from its stated subject.")
    if certificate["metric"] != "anchored_coordinate_l_infinity_pixels":
        raise ValueError("The native-estimation metric changed.")
    ranges = {(item["s"], item["t"]): item for item in positive["pair_ranges"]}
    bounds = []
    for v in (1, 2):
        pair = ranges[0, v]
        verify_pair_range(problem, pair)
        bounds.append((rational(pair["lower"]), rational(pair["upper"])))
    if [list(map(rational, pair)) for pair in certificate["coordinate_ranges_pixels"]] != [list(pair) for pair in bounds]:
        raise ValueError("The native error bound used incorrect coordinate ranges.")
    # Every feasible state obeys b>=b_lower, c<=c_upper, c-b>=bc_lower.
    # These three half-spaces give the triangle below.  Feasibility of all its
    # vertices proves the converse because every original inequality is linear.
    b_lower = problem.edges[0].a - problem.edges[0].eps
    c_upper = problem.edges[2].a + problem.edges[2].eps
    bc_lower = problem.edges[1].a - problem.edges[1].eps
    expected_triangle = [[Q(0), b_lower, b_lower + bc_lower],
                         [Q(0), b_lower, c_upper],
                         [Q(0), c_upper - bc_lower, c_upper]]
    triangle = [verify_potential(problem, p)
                for p in certificate["consistent_triangle_vertices_pixels"]]
    if triangle != expected_triangle or b_lower + bc_lower > c_upper:
        raise ValueError("The consistent-state triangle is incorrect.")
    lower_bound = max((upper - lower) / 2 for lower, upper in bounds)
    if rational(certificate["minimum_native_error_lower_bound_pixels"]) != lower_bound:
        raise ValueError("The coordinate-width lower bound is incorrect.")

    def worst_error(p: list[Q]) -> Q:
        return max(max(abs(p[v] - lower), abs(p[v] - upper))
                   for v, (lower, upper) in enumerate(bounds, 1))

    selected = verify_potential(problem, certificate["selected_minimum_repair_potential_pixels"])
    if selected != list(map(rational, positive["uniform_repair"]["potential"])):
        raise ValueError("The comparison used a different display-repair witness.")
    selected_radius = rational(certificate["selected_minimum_repair_worst_native_error_pixels"])
    if selected_radius != worst_error(selected):
        raise ValueError("The display-repair witness's native error is incorrect.")
    farthest = verify_potential(problem, certificate["selected_minimum_repair_farthest_witness_pixels"])
    if max(abs(a - b) for a, b in zip(farthest, selected)) != selected_radius:
        raise ValueError("The selected witness's worst native error is not attained.")
    center = verify_potential(problem, certificate["optimal_estimator_pixels"])
    expected_center = [Q(0)] + [(lower + upper) / 2 for lower, upper in bounds]
    if center != expected_center or worst_error(center) != lower_bound:
        raise ValueError("The proposed native estimator fails to attain the lower bound.")
    if rational(certificate["optimal_estimator_worst_native_error_pixels"]) != lower_bound:
        raise ValueError("The reported optimum native radius is incorrect.")
    unique = all(upper - lower == 2 * lower_bound for lower, upper in bounds)
    if certificate["unique_native_estimation_optimum"] is not unique:
        raise ValueError("The stated uniqueness conclusion lacks its coordinate-width proof.")
    corrections = [center[e.v] - center[e.u] - e.a for e in problem.edges]
    if list(map(rational, certificate["estimator_ruler_corrections_pixels"])) != corrections:
        raise ValueError("The estimator ruler corrections are incorrect.")
    if rational(certificate["estimator_maximum_ruler_correction_pixels"]) != max(map(abs, corrections)):
        raise ValueError("The estimator's graphical repair cost is incorrect.")


def controls() -> dict[str, Any]:
    B = Q(9)
    threshold = 1 / (B + 1)
    e = Q(1, 1000000)
    N, delta = 100, Q(1, 1000)
    trajectory = [k * delta for k in range(N + 1)]
    shadow_radius = N * delta / 2
    contraction_lambda = Q(1, 2)
    contraction_marks = [Q(0)]
    for _ in range(N):
        contraction_marks.append(contraction_lambda * contraction_marks[-1] + delta)
    contraction_radius = delta * (1 - contraction_lambda**N) / (1 - contraction_lambda)
    return {
        "bounded_scale": {
            "B": B, "minimum_joint_residual": threshold,
            "attaining_pair": [threshold, B],
            "residuals": [threshold, threshold],
            "unbounded_small_residual_pairs": [
                {"x": Q(1, 2**k), "y": Q(2**k), "residuals": [Q(1, 2**k), Q(0)]}
                for k in range(1, 9)
            ],
        },
        "linear_vs_cubic": {
            "dimensionless_residual_budget": e,
            "linear_max_displacement": e,
            "cubic_max_displacement": Q(1, 100),
            "dimensionless_use_tolerance": Q(1, 1000),
            "linear_residual_needed_for_use": Q(1, 1000),
            "cubic_residual_needed_for_use": Q(1, 1000000000),
            "linear_use_certified": True,
            "cubic_use_certified": False,
        },
        "identity_shadowing": {
            "N": N, "delta": delta, "trajectory": trajectory,
            "optimal_constant": shadow_radius, "optimal_radius": shadow_radius,
            "fixed_initial_state": Q(0),
            "fixed_initial_optimal_radius": N * delta,
            "endpoints": [trajectory[0], trajectory[-1]],
            "comparison_horizons": [
                {"N": 20, "same_delta": delta, "optimal_radius": 10 * delta},
                {"N": 100, "same_delta": delta, "optimal_radius": 50 * delta},
            ],
        },
        "contraction_shadowing": {
            "N": N, "delta": delta, "lambda": contraction_lambda,
            "observed_trajectory": contraction_marks,
            "fixed_initial_state": Q(0),
            "exact_native_trajectory": [Q(0)] * (N + 1),
            "sharp_fixed_initial_radius": contraction_radius,
            "uniform_radius_bound": delta / (1 - contraction_lambda),
            "requested_radius": Q(1, 100),
            "contraction_use_certified": True,
            "identity_existential_use_certified": False,
        },
        "sign_information": {
            "distinct_native_candidates": [Q(-1), Q(1)],
            "squared_observations": [Q(1), Q(1)],
            "nonnegative_query_answers": [False, True],
            "exact_sign_mark_bits": 1,
        },
    }


def verify_controls(data: dict[str, Any]) -> None:
    bounded = data["bounded_scale"]
    B = rational(bounded["B"])
    bound = rational(bounded["minimum_joint_residual"])
    x, y = map(rational, bounded["attaining_pair"])
    if B < 0 or bound != 1 / (B + 1) or abs(y) > B:
        raise ValueError("The bounded-scale threshold is incorrect.")
    residuals = [abs(x), abs(x * y - 1)]
    if residuals != [bound, bound] or residuals != list(map(rational, bounded["residuals"])):
        raise ValueError("The bounded-scale extremum is not attained.")
    for pair in bounded["unbounded_small_residual_pairs"]:
        xx, yy = rational(pair["x"]), rational(pair["y"])
        if xx <= 0 or [abs(xx), abs(xx * yy - 1)] != list(map(rational, pair["residuals"])):
            raise ValueError("An unbounded-scale residual example is incorrect.")
    lc = data["linear_vs_cubic"]
    eps = rational(lc["dimensionless_residual_budget"])
    linear = rational(lc["linear_max_displacement"])
    cubic = rational(lc["cubic_max_displacement"])
    tolerance = rational(lc["dimensionless_use_tolerance"])
    if eps < 0 or linear != eps or cubic < 0 or cubic**3 != eps:
        raise ValueError("The linear/cubic bounds are incorrect.")
    if (rational(lc["linear_residual_needed_for_use"]) != tolerance
            or rational(lc["cubic_residual_needed_for_use"]) != tolerance**3):
        raise ValueError("The derived residual budgets are incorrect.")
    if lc["linear_use_certified"] is not (linear <= tolerance):
        raise ValueError("The linear use decision is incorrect.")
    if lc["cubic_use_certified"] is not (cubic <= tolerance):
        raise ValueError("The cubic use decision is incorrect.")
    shadow = data["identity_shadowing"]
    N = integer(shadow["N"], "N")
    delta = rational(shadow["delta"])
    seq = list(map(rational, shadow["trajectory"]))
    center = rational(shadow["optimal_constant"])
    radius = rational(shadow["optimal_radius"])
    if N < 1 or delta < 0 or seq != [k * delta for k in range(N + 1)]:
        raise ValueError("The pseudo-trajectory is incorrect.")
    if center != N * delta / 2 or radius != center:
        raise ValueError("The proposed shadowing optimum is incorrect.")
    if max(abs(item - center) for item in seq) != radius or seq[-1] - seq[0] != 2 * radius:
        raise ValueError("The shadowing upper and lower certificates disagree.")
    if list(map(rational, shadow["endpoints"])) != [seq[0], seq[-1]]:
        raise ValueError("Incorrect trajectory endpoints.")
    fixed_initial = rational(shadow["fixed_initial_state"])
    fixed_radius = rational(shadow["fixed_initial_optimal_radius"])
    if fixed_initial != seq[0] or fixed_radius != N * delta:
        raise ValueError("The fixed-initial identity trajectory has the wrong radius.")
    if max(abs(value - fixed_initial) for value in seq) != fixed_radius:
        raise ValueError("The fixed-initial identity radius is not attained.")
    for comparison in shadow["comparison_horizons"]:
        horizon = integer(comparison["N"], "comparison N")
        if rational(comparison["same_delta"]) != delta:
            raise ValueError("The comparison changed the local error.")
        if rational(comparison["optimal_radius"]) != horizon * delta / 2:
            raise ValueError("Incorrect comparison radius.")
    contraction = data["contraction_shadowing"]
    contraction_N = integer(contraction["N"], "contraction N")
    contraction_delta = rational(contraction["delta"])
    factor = rational(contraction["lambda"])
    observed = list(map(rational, contraction["observed_trajectory"]))
    exact = list(map(rational, contraction["exact_native_trajectory"]))
    initial = rational(contraction["fixed_initial_state"])
    finite_radius = rational(contraction["sharp_fixed_initial_radius"])
    uniform_radius = rational(contraction["uniform_radius_bound"])
    requested_radius = rational(contraction["requested_radius"])
    if contraction_N != N or contraction_delta != delta or not 0 <= factor < 1:
        raise ValueError("The trajectory comparison changed the horizon or local error.")
    if len(observed) != N + 1 or len(exact) != N + 1 or initial != 0:
        raise ValueError("The contraction trajectories have incorrect dimensions or initial state.")
    if observed[0] != initial or exact[0] != initial or exact != [Q(0)] * (N + 1):
        raise ValueError("The proposed exact contraction orbit has the wrong initial state.")
    for k in range(N):
        if observed[k + 1] - factor * observed[k] != delta:
            raise ValueError("The contraction local residual is incorrect.")
        if exact[k + 1] != factor * exact[k]:
            raise ValueError("The proposed native contraction trajectory violates its law.")
    closed_form = delta * (1 - factor**N) / (1 - factor)
    if finite_radius != closed_form or uniform_radius != delta / (1 - factor):
        raise ValueError("The contraction bounds disagree with the exact geometric sum.")
    if max(abs(a - z) for a, z in zip(observed, exact)) != finite_radius:
        raise ValueError("The fixed-initial contraction bound is not attained.")
    if not finite_radius <= uniform_radius:
        raise ValueError("The contraction exceeded its uniform bound.")
    if contraction["contraction_use_certified"] is not (uniform_radius <= requested_radius):
        raise ValueError("The contraction use decision is incorrect.")
    if contraction["identity_existential_use_certified"] is not (radius <= requested_radius):
        raise ValueError("The identity use decision is incorrect.")
    sign = data["sign_information"]
    candidates = list(map(rational, sign["distinct_native_candidates"]))
    if candidates != [Q(-1), Q(1)]:
        raise ValueError("Incorrect sign candidates.")
    if list(map(rational, sign["squared_observations"])) != [x * x for x in candidates]:
        raise ValueError("The observations do not have the claimed values.")
    if sign["nonnegative_query_answers"] != [x >= 0 for x in candidates]:
        raise ValueError("The query answers are incorrect.")
    if sign["exact_sign_mark_bits"] != 1:
        raise ValueError("The exact binary sign mark needs one bit.")


def demonstration() -> dict[str, Any]:
    positive = solve_report(positive_problem())
    basis = solve_report({
        "n": 2, "root": 0,
        "edges": [{"u": 0, "v": 1, "a": a, "eps": 1} for a in (0, 2, -2)],
    })
    annulus = solve_report(annulus_problem())
    chosen = [Q(0), Q(59), Q(151)]
    moved = [Q(0), Q(60), Q(151)]
    clearance = midpoint_certificate()
    a = [rational(edge["a"]) for edge in annulus["problem"]["edges"]]
    faces = []
    for i in range(3):
        j = (i + 1) % 3
        faces.extend([a[4*i+2] + a[4*i] - a[4*i+3],
                      a[4*i+3] - a[4*j+2] - a[4*i+1]])
    report = {
        "schema": "q177-demo-v1",
        "positive": positive,
        "basis_cycle_trap": basis,
        "annulus": annulus,
        "positive_native_uses": {
            "pixels_per_native_unit": Q(30),
            "chosen_potential_pixels": chosen,
            "chosen_potential_native": [x / 30 for x in chosen],
            "corrected_edge_readings_pixels": [Q(59), Q(92), Q(151)],
            "midpoint_native": Q(151, 60),
            "midpoint_clearance_native": Q(11, 20),
            "midpoint_clearance_pixel_range_certificate": clearance,
            "midpoint_clearance_native_range": [Q(1, 2), Q(3, 5)],
            "move_B_by_one_pixel_result": moved,
            "moved_edge_readings_pixels": [Q(60), Q(91), Q(151)],
            "universally_safe_move_native": Q(1, 2),
            "selected_witness_safe_move_native": Q(11, 20),
            "uncertified_source_move_native": Q(13, 25),
            "source_counterexample_pixels": [Q(0), Q(61), Q(152)],
        },
        "positive_native_estimation": native_estimation_certificate(positive),
        "basis_individual_certificates": [
            {"edges": [0, 1], "potential": [Q(0), Q(1)]},
            {"edges": [0, 2], "potential": [Q(0), Q(-1)]},
        ],
        "annulus_local_information": {
            "face_residuals": faces,
            "outer_period": sum(a[4*i] for i in range(3)),
            "outer_period_uncertainty": Q(3, 4),
            "face_only_legal_state": [Q(0)] * 12,
            "face_only_illegal_state": a,
            "cut_strip_A_potentials": [Q(0), Q(1), Q(2), Q(3)],
            "cut_strip_B_potentials": [Q(0), Q(1), Q(2), Q(3)],
        },
        "controls": controls(),
    }
    verify_demo(report)
    return report


def verify_demo(report: dict[str, Any]) -> None:
    if report.get("schema") != "q177-demo-v1":
        raise ValueError("Unknown demonstration schema.")
    for name in ("positive", "basis_cycle_trap", "annulus"):
        verify_graph_report(report[name])
    verify_native_estimation(report["positive"], report["positive_native_estimation"])
    problem = problem_from_data(report["positive"]["problem"])
    use = report["positive_native_uses"]
    scale = rational(use["pixels_per_native_unit"])
    if scale <= 0:
        raise ValueError("A graphical scale must be positive.")
    chosen = verify_potential(problem, use["chosen_potential_pixels"])
    verify_potential(problem, chosen, rational(report["positive"]["uniform_repair"]["radius"]))
    if [x / scale for x in chosen] != list(map(rational, use["chosen_potential_native"])):
        raise ValueError("Native readback used the wrong calibration.")
    if [chosen[e.v] - chosen[e.u] for e in problem.edges] != list(map(rational, use["corrected_edge_readings_pixels"])):
        raise ValueError("The corrected readings do not come from one potential.")
    midpoint = (chosen[0] + chosen[2]) / (2 * scale)
    selected_clearance = midpoint - chosen[1] / scale
    if midpoint != rational(use["midpoint_native"]) or selected_clearance != rational(use["midpoint_clearance_native"]):
        raise ValueError("The native midpoint calculation is incorrect.")
    linear = use["midpoint_clearance_pixel_range_certificate"]
    if list(map(rational, linear["coefficients"])) != [Q(1, 2), Q(-1), Q(1, 2)]:
        raise ValueError("The linear certificate proves a different query.")
    verify_linear_range(problem, linear)
    low, high = rational(linear["lower"]) / scale, rational(linear["upper"]) / scale
    if [low, high] != list(map(rational, use["midpoint_clearance_native_range"])):
        raise ValueError("The source-safe native interval is incorrect.")
    moved = verify_potential(problem, use["move_B_by_one_pixel_result"])
    expected = chosen[:]
    expected[1] += 1
    if moved != expected:
        raise ValueError("The edit did not apply to the chosen native witness.")
    if [moved[e.v] - moved[e.u] for e in problem.edges] != list(map(rational, use["moved_edge_readings_pixels"])):
        raise ValueError("The edited edges do not describe the edited potential.")
    if rational(use["universally_safe_move_native"]) != low:
        raise ValueError("The source-safe move bound is incorrect.")
    if rational(use["selected_witness_safe_move_native"]) != selected_clearance:
        raise ValueError("The existential edit bound is incorrect.")
    uncertain_move = rational(use["uncertified_source_move_native"])
    counterexample = verify_potential(problem, use["source_counterexample_pixels"])
    bad_clearance = ((counterexample[0] + counterexample[2]) / 2 - counterexample[1]) / scale
    if not (bad_clearance < uncertain_move <= selected_clearance):
        raise ValueError("The edit example does not separate the two quantifiers.")
    basis_problem = problem_from_data(report["basis_cycle_trap"]["problem"])
    for partial in report["basis_individual_certificates"]:
        indices = partial["edges"]
        subproblem = Problem(basis_problem.n, basis_problem.root,
                             tuple(basis_problem.edges[integer(i, "edge")] for i in indices))
        verify_potential(subproblem, partial["potential"])
    annulus_problem_value = problem_from_data(report["annulus"]["problem"])
    info = report["annulus_local_information"]
    a = [e.a for e in annulus_problem_value.edges]
    faces = []
    for i in range(3):
        j = (i + 1) % 3
        faces.extend([a[4*i+2] + a[4*i] - a[4*i+3],
                      a[4*i+3] - a[4*j+2] - a[4*i+1]])
    if faces != [Q(0)] * 6 or faces != list(map(rational, info["face_residuals"])):
        raise ValueError("The annulus faces are not all locally exact.")
    period = sum(a[4*i] for i in range(3))
    period_eps = sum(annulus_problem_value.edges[4*i].eps for i in range(3))
    if period != rational(info["outer_period"]) or period_eps != rational(info["outer_period_uncertainty"]):
        raise ValueError("The annulus period data are incorrect.")
    if period <= period_eps:
        raise ValueError("The annulus period does not certify inconsistency.")
    if list(map(rational, info["face_only_legal_state"])) != [Q(0)] * 12:
        raise ValueError("Incorrect legal face-only comparison.")
    if list(map(rational, info["face_only_illegal_state"])) != a:
        raise ValueError("Incorrect illegal face-only comparison.")
    cut_a = list(map(rational, info["cut_strip_A_potentials"]))
    cut_b = list(map(rational, info["cut_strip_B_potentials"]))
    if len(cut_a) != 4 or len(cut_b) != 4:
        raise ValueError("The cut strip must have four distinct vertices on each boundary.")
    for i in range(3):
        if (cut_a[i+1] - cut_a[i], cut_b[i+1] - cut_b[i],
                cut_a[i] - cut_b[i], cut_a[i+1] - cut_b[i]) != (a[4*i], a[4*i+1], a[4*i+2], a[4*i+3]):
            raise ValueError("The cut-strip lift is incorrect.")
    if cut_a[3] == cut_a[0] or cut_b[3] == cut_b[0]:
        raise ValueError("The example must expose the incompatible seam identifications.")
    verify_controls(report["controls"])


def verify_any(report: dict[str, Any]) -> None:
    if report.get("schema") == "q177-graph-report-v1":
        verify_graph_report(report)
    elif report.get("schema") == "q177-demo-v1":
        verify_demo(report)
    else:
        raise ValueError("Unrecognized certificate document.")


def _enumerated_minimum_mean(problem: Problem) -> Q | None:
    """Independent exponential oracle, used only for small self-test graphs."""
    table = arcs(problem, Q(0))
    adjacency = [[] for _ in range(problem.n)]
    for edge in table:
        adjacency[edge.u].append(edge)
    best = None
    for start in range(problem.n):
        def visit(u: int, visited: set[int], weight: Q, length: int) -> None:
            nonlocal best
            for edge in adjacency[u]:
                if edge.v == start:
                    mean = (weight + edge.cost) / (length + 1)
                    if best is None or mean < best:
                        best = mean
                elif edge.v > start and edge.v not in visited:
                    visit(edge.v, visited | {edge.v}, weight + edge.cost, length + 1)
        visit(start, {start}, Q(0), 0)
    return best


def _floyd_has_negative_cycle(problem: Problem) -> bool:
    """Independent distance-only feasibility oracle used by self-tests."""
    n = problem.n
    distance: list[list[Q | None]] = [[None] * n for _ in range(n)]
    for i in range(n):
        distance[i][i] = Q(0)
    for edge in arcs(problem):
        old = distance[edge.u][edge.v]
        if old is None or edge.cost < old:
            distance[edge.u][edge.v] = edge.cost
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if distance[i][k] is not None and distance[k][j] is not None:
                    candidate = distance[i][k] + distance[k][j]
                    if distance[i][j] is None or candidate < distance[i][j]:
                        distance[i][j] = candidate
    return any(distance[v][v] is not None and distance[v][v] < 0 for v in range(n))


def self_test() -> dict[str, Any]:
    demo = demonstration()
    verify_any(json.loads(json.dumps(encoded(demo))))
    verify_against(demo["positive"], positive_problem())
    if rational(demo["positive"]["uniform_repair"]["radius"]) != 1:
        raise AssertionError("Positive optimum must be one pixel.")
    if demo["positive"]["uniform_repair"]["potential"] != [Q(0), Q(59), Q(151)]:
        raise AssertionError("Positive optimal witness differs from the proved values.")
    if rational(demo["basis_cycle_trap"]["uniform_repair"]["radius"]) != 2:
        raise AssertionError("The basis-cycle trap optimum must be two.")
    if rational(demo["annulus"]["uniform_repair"]["radius"]) != 1:
        raise AssertionError("The annulus optimum must be one.")
    random_source = random.Random(177)
    checked = feasible_count = infeasible_count = 0
    for n in range(1, 7):
        for trial in range(12):
            hidden = [Q(random_source.randrange(-5, 6), random_source.randrange(1, 5)) for _ in range(n)]
            raw_edges = []
            endpoints = [(random_source.randrange(v), v) for v in range(1, n)]
            endpoints += [(random_source.randrange(n), random_source.randrange(n))
                          for _ in range(random_source.randrange(0, n + 2))]
            for u, v in endpoints:
                eps = Q(random_source.randrange(0, 5), random_source.randrange(1, 5))
                if trial % 2 == 0:
                    noise = eps * Q(random_source.randrange(-2, 3), 2)
                    a = hidden[v] - hidden[u] + noise
                else:
                    a = Q(random_source.randrange(-8, 9), random_source.randrange(1, 6))
                raw_edges.append({"u": u, "v": v, "a": str(a), "eps": str(eps)})
            data = {"n": n, "root": random_source.randrange(n), "edges": raw_edges,
                    "queries": [[s, t] for s in range(n) for t in range(n)]}
            problem = problem_from_data(data)
            mean = minimum_cycle_mean_karp(problem)
            if mean != _enumerated_minimum_mean(problem):
                raise AssertionError("Karp disagrees with exhaustive simple-cycle enumeration.")
            report = solve_report(data)
            verify_any(json.loads(json.dumps(encoded(report))))
            is_infeasible = report["feasibility"]["status"] == "infeasible"
            if is_infeasible != _floyd_has_negative_cycle(problem):
                raise AssertionError("Bellman-Ford disagrees with the independent Floyd oracle.")
            infeasible_count += int(is_infeasible)
            feasible_count += int(not is_infeasible)
            checked += 1
    tamper_rejections = 0
    mutations = [
        ("positive", "feasibility", "potential"),
        ("positive", "uniform_repair", "radius"),
        ("annulus", "feasibility", "weight"),
    ]
    for name, section, field in mutations:
        altered = json.loads(json.dumps(encoded(demo)))
        if field == "potential":
            altered[name][section][field][1] = "10000"
        elif field == "radius":
            altered[name][section][field] = "0"
        else:
            altered[name][section][field] = "0"
        try:
            verify_any(altered)
        except ValueError:
            tamper_rejections += 1
        else:
            raise AssertionError("The independent verifier accepted a corrupted certificate.")
    altered = json.loads(json.dumps(encoded(demo)))
    altered["positive"]["pair_ranges"][0]["upper"] = "62"
    try:
        verify_any(altered)
    except ValueError:
        tamper_rejections += 1
    else:
        raise AssertionError("The verifier accepted a false native readback bound.")
    altered = json.loads(json.dumps(encoded(demo)))
    altered["positive_native_uses"]["midpoint_clearance_pixel_range_certificate"]["upper_dual"][0]["multiplier"] = "1"
    try:
        verify_any(altered)
    except ValueError:
        tamper_rejections += 1
    else:
        raise AssertionError("The verifier accepted a false dual certificate.")
    for invalid in ({"n": 2, "edges": []},
                    {"n": 1, "edges": [{"u": 0, "v": 0, "a": 0.1, "eps": 0}]},
                    {"n": 1, "edges": [{"u": 0, "v": 0, "a": 0, "eps": -1}]}):
        try:
            problem_from_data(invalid)
        except ValueError:
            pass
        else:
            raise AssertionError("An invalid input was accepted.")
    binding_rejections = 0
    incomplete = json.loads(json.dumps(encoded(demo["positive"])))
    incomplete["pair_ranges"].pop()
    changed_input = positive_problem()
    changed_input["edges"][0]["a"] = 61
    for report, problem_data in ((incomplete, positive_problem()),
                                 (demo["positive"], changed_input)):
        try:
            verify_against(report, problem_data)
        except ValueError:
            binding_rejections += 1
        else:
            raise AssertionError("Input binding accepted altered inputs or an omitted query.")
    return {"status": "passed", "random_connected_graphs": checked,
            "feasible_cases": feasible_count, "infeasible_cases": infeasible_count,
            "tampered_certificates_rejected": tamper_rejections,
            "external_input_binding_rejections": binding_rejections,
            "optimizer_cross_check": "exhaustive simple-cycle enumeration on n<=6",
            "feasibility_cross_check": "independent Floyd negative-diagonal test",
            "demo_certificates": "all verified with exact rational arithmetic"}


def read_json(filename: str) -> dict[str, Any]:
    text = sys.stdin.read() if filename == "-" else Path(filename).read_text(encoding="utf-8")
    value = json.loads(text)
    if not isinstance(value, dict):
        raise ValueError("The top-level JSON value must be a dictionary.")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", action="store_true", help="Print exact examples and their certificates.")
    group.add_argument("--self-test", action="store_true", help="Run independent exact validation tests.")
    group.add_argument("--solve", metavar="FILE", help="Solve a connected rational difference graph.")
    group.add_argument("--verify", metavar="FILE", help="Check a report without running a solver.")
    parser.add_argument("--against", metavar="FILE", help="With --verify, bind a graph report to external inputs and requested queries.")
    options = parser.parse_args()
    if options.against is not None and options.verify is None:
        parser.error("--against requires --verify.")
    if options.against == "-" and options.verify == "-":
        parser.error("Only one of --against and --verify may read standard input.")
    try:
        if options.demo:
            result = demonstration()
        elif options.self_test:
            result = self_test()
        elif options.solve is not None:
            result = solve_report(read_json(options.solve))
        else:
            report = read_json(options.verify)
            verify_any(report)
            if options.against is not None:
                verify_against(report, read_json(options.against))
            result = {"status": "verified", "schema": report["schema"],
                      "method": "independent exact certificate checking; no solver called",
                      "input_binding": ("external_problem_and_ordered_queries_verified"
                                        if options.against is not None else "embedded_problem_only")}
        print(json.dumps(encoded(result), indent=2, sort_keys=True))
        return 0
    except (ValueError, KeyError, TypeError, IndexError, OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "message": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
