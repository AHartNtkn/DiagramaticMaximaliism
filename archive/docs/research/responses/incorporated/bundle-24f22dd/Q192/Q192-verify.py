#!/usr/bin/env python3
"""Exact, dependency-free checks for the constructive Q192 result.

Run:
    python Q192-verify.py
    python Q192-verify.py --output Q192-verification.json

Keep Q192-figure-data.json next to this script, or supply --figure-data PATH.

The program checks mathematical claims and finite models of particular
readouts. It does not simulate acquisition, memory, or human learning.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from collections import Counter, deque
from dataclasses import dataclass
from itertools import combinations, product
from pathlib import Path
from typing import Iterable, Sequence


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


@dataclass(frozen=True)
class Edge:
    u: int
    v: int
    bit: int


@dataclass(frozen=True)
class Pin:
    vertex: int
    bit: int


@dataclass(frozen=True)
class Instance:
    n: int
    edges: tuple[Edge, ...] = ()
    pins: tuple[Pin, ...] = ()
    names: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        require(self.n >= 0, "Negative number of variables")
        require(not self.names or len(self.names) == self.n, "Wrong name count")
        require(not self.names or len(set(self.names)) == self.n, "Duplicate names")
        for edge in self.edges:
            require(0 <= edge.u < self.n and 0 <= edge.v < self.n, "Invalid edge")
            require(edge.bit in (0, 1), "An edge label is not a bit")
        for pin in self.pins:
            require(0 <= pin.vertex < self.n, "Invalid pin")
            require(pin.bit in (0, 1), "A pin value is not a bit")

    def name(self, vertex: int) -> str:
        if vertex == self.n:
            return "reference=0"
        return self.names[vertex] if self.names else str(vertex)


@dataclass(frozen=True)
class EquationRef:
    kind: str
    index: int


@dataclass(frozen=True)
class Solution:
    values: tuple[int, ...]
    free_roots: tuple[int, ...]

    @property
    def count(self) -> int:
        return 1 << len(self.free_roots)


@dataclass(frozen=True)
class Conflict:
    vertices: tuple[int, ...]
    equations: tuple[EquationRef, ...]


Result = Solution | Conflict


def equation(instance: Instance, ref: EquationRef) -> tuple[int, int, int]:
    """Pins become edges to a separate reference vertex whose value is zero."""
    if ref.kind == "edge" and 0 <= ref.index < len(instance.edges):
        edge = instance.edges[ref.index]
        return edge.u, edge.v, edge.bit
    if ref.kind == "pin" and 0 <= ref.index < len(instance.pins):
        pin = instance.pins[ref.index]
        return instance.n, pin.vertex, pin.bit
    raise ValueError("Invalid equation reference")


def close_tree_path(
    u: int,
    v: int,
    closing: EquationRef,
    parent: Sequence[int],
    parent_equation: Sequence[EquationRef | None],
    depth: Sequence[int],
) -> Conflict:
    """Return the tree path u--v followed by the offending edge v--u."""
    left_vertices, right_vertices = [u], [v]
    left_edges: list[EquationRef] = []
    right_edges: list[EquationRef] = []
    a, b = u, v
    while depth[a] > depth[b]:
        ref = parent_equation[a]
        require(ref is not None, "Broken forest on left ascent")
        left_edges.append(ref)
        a = parent[a]
        left_vertices.append(a)
    while depth[b] > depth[a]:
        ref = parent_equation[b]
        require(ref is not None, "Broken forest on right ascent")
        right_edges.append(ref)
        b = parent[b]
        right_vertices.append(b)
    while a != b:
        left_ref, right_ref = parent_equation[a], parent_equation[b]
        require(left_ref is not None and right_ref is not None, "Different forest roots")
        left_edges.append(left_ref)
        right_edges.append(right_ref)
        a, b = parent[a], parent[b]
        left_vertices.append(a)
        right_vertices.append(b)
    vertices = left_vertices + list(reversed(right_vertices[:-1])) + [u]
    refs = left_edges + list(reversed(right_edges)) + [closing]
    return Conflict(tuple(vertices), tuple(refs))


def solve(instance: Instance) -> Result:
    """Find an assignment or a checkable odd-xor closed walk in O(n+m+p)."""
    reference = instance.n
    size = instance.n + 1
    adjacency: list[list[tuple[int, int, EquationRef]]] = [[] for _ in range(size)]
    refs = [EquationRef("edge", i) for i in range(len(instance.edges))]
    refs += [EquationRef("pin", i) for i in range(len(instance.pins))]
    for ref in refs:
        u, v, bit = equation(instance, ref)
        adjacency[u].append((v, bit, ref))
        adjacency[v].append((u, bit, ref))
    value = [-1] * size
    parent = [-1] * size
    parent_equation: list[EquationRef | None] = [None] * size
    depth = [0] * size
    free_roots: list[int] = []
    for root in [reference] + list(range(instance.n)):
        if value[root] != -1:
            continue
        value[root] = 0
        parent[root] = root
        if root != reference:
            free_roots.append(root)
        queue = deque([root])
        while queue:
            u = queue.popleft()
            for v, bit, ref in adjacency[u]:
                proposed = value[u] ^ bit
                if value[v] == -1:
                    value[v] = proposed
                    parent[v] = u
                    parent_equation[v] = ref
                    depth[v] = depth[u] + 1
                    queue.append(v)
                elif value[v] != proposed:
                    return close_tree_path(u, v, ref, parent, parent_equation, depth)
    return Solution(tuple(value[: instance.n]), tuple(free_roots))


def satisfies(instance: Instance, values: Sequence[int]) -> bool:
    return (
        len(values) == instance.n
        and all(bit in (0, 1) for bit in values)
        and all((values[e.u] ^ values[e.v]) == e.bit for e in instance.edges)
        and all(values[p.vertex] == p.bit for p in instance.pins)
    )


def valid_conflict(instance: Instance, conflict: Conflict) -> bool:
    """Check both walk incidence and the native equation sum 0 = 1."""
    if not conflict.equations or len(conflict.vertices) != len(conflict.equations) + 1:
        return False
    if conflict.vertices[0] != conflict.vertices[-1]:
        return False
    if any(v < 0 or v > instance.n for v in conflict.vertices):
        return False
    xor = 0
    native_coefficients = [0] * instance.n
    try:
        for index, ref in enumerate(conflict.equations):
            u, v, bit = equation(instance, ref)
            a, b = conflict.vertices[index : index + 2]
            if not ((a == u and b == v) or (a == v and b == u)):
                return False
            xor ^= bit
            if u < instance.n:
                native_coefficients[u] ^= 1
            if v < instance.n:
                native_coefficients[v] ^= 1
    except ValueError:
        return False
    return xor == 1 and not any(native_coefficients)


def brute_solutions(instance: Instance) -> list[tuple[int, ...]]:
    return [bits for bits in product((0, 1), repeat=instance.n) if satisfies(instance, bits)]


def check_instance(instance: Instance) -> tuple[Result, int]:
    result = solve(instance)
    brute = brute_solutions(instance)
    if isinstance(result, Solution):
        require(satisfies(instance, result.values), "Invalid returned assignment")
        require(len(set(result.free_roots)) == len(result.free_roots), "Repeated free root")
        require(all(0 <= v < instance.n for v in result.free_roots), "Invalid free root")
        require(result.count == len(brute), "Incorrect count of assignments")
    else:
        require(valid_conflict(instance, result), "Invalid returned contradiction certificate")
        require(not brute, "A contradiction was returned for a satisfiable instance")
    return result, len(brute)


def native_equation(instance: Instance, ref: EquationRef) -> str:
    if ref.kind == "pin":
        pin = instance.pins[ref.index]
        return f"{instance.name(pin.vertex)} = {pin.bit}"
    edge = instance.edges[ref.index]
    relation = "different" if edge.bit else "same"
    return f"{instance.name(edge.u)} {relation} {instance.name(edge.v)}"


def result_json(instance: Instance, result: Result) -> dict:
    if isinstance(result, Solution):
        return {
            "status": "satisfiable",
            "assignment": {instance.name(v): result.values[v] for v in range(instance.n)},
            "free_roots": [instance.name(v) for v in result.free_roots],
            "solution_count": result.count,
        }
    return {
        "status": "inconsistent",
        "certificate": {
            "walk": [instance.name(v) for v in result.vertices],
            "equation_ids": [{"kind": ref.kind, "index": ref.index} for ref in result.equations],
            "native_equations": [native_equation(instance, ref) for ref in result.equations],
            "xor_of_right_sides": 1,
            "all_native_left_coefficients_cancel": True,
            "checked": valid_conflict(instance, result),
        },
    }


def simple_graphs(n: int) -> Iterable[tuple[Edge, ...]]:
    pairs = tuple(combinations(range(n), 2))
    for labels in product((-1, 0, 1), repeat=len(pairs)):
        yield tuple(Edge(u, v, bit) for (u, v), bit in zip(pairs, labels) if bit != -1)


def exhaustive_checks() -> dict:
    groups = []
    total = 0
    for n in range(6):
        pin_patterns = tuple(product((-1, 0, 1), repeat=n)) if n <= 4 else ((-1,) * n,)
        instances = satisfiable = inconsistent = 0
        for edges in simple_graphs(n):
            for pattern in pin_patterns:
                pins = tuple(Pin(v, bit) for v, bit in enumerate(pattern) if bit != -1)
                result, _ = check_instance(Instance(n, edges, pins))
                instances += 1
                satisfiable += isinstance(result, Solution)
                inconsistent += isinstance(result, Conflict)
        expected = 3 ** (n * (n - 1) // 2 + (n if n <= 4 else 0))
        require(instances == expected, "Incorrect exhaustive enumeration count")
        total += instances
        groups.append({
            "n": n,
            "pin_patterns": "all absent/0/1" if n <= 4 else "unpinned only",
            "instances": instances,
            "satisfiable": satisfiable,
            "inconsistent": inconsistent,
        })
    require(total == 118858, "Incorrect total verification count")
    return {
        "groups": groups,
        "total_instances": total,
        "every_assignment_count_compared_with_brute_force": True,
        "every_returned_witness_or_refusal_certificate_checked": True,
    }


def edge_case_checks() -> dict:
    cases: list[tuple[str, Instance, int]] = [
        ("empty", Instance(0), 1),
        ("isolated", Instance(1), 2),
        ("isolated_pinned_one", Instance(1, pins=(Pin(0, 1),)), 1),
        ("same_self_loop", Instance(1, (Edge(0, 0, 0),)), 2),
        ("different_self_loop", Instance(1, (Edge(0, 0, 1),)), 0),
        ("duplicate_same_edge", Instance(2, (Edge(0, 1, 0), Edge(0, 1, 0))), 2),
        ("duplicate_different_edge", Instance(2, (Edge(0, 1, 1), Edge(1, 0, 1))), 2),
        ("conflicting_parallel_edges", Instance(2, (Edge(0, 1, 0), Edge(1, 0, 1))), 0),
        ("duplicate_pin", Instance(1, pins=(Pin(0, 1), Pin(0, 1))), 1),
        ("conflicting_pins_same_vertex", Instance(1, pins=(Pin(0, 0), Pin(0, 1))), 0),
        ("disconnected_pins", Instance(2, pins=(Pin(0, 0), Pin(1, 1))), 1),
        ("connected_compatible_pins", Instance(2, (Edge(0, 1, 1),), (Pin(0, 0), Pin(1, 1))), 1),
        ("connected_conflicting_pins", Instance(2, (Edge(0, 1, 1),), (Pin(0, 0), Pin(1, 0))), 0),
    ]
    results = {}
    for label, instance, expected in cases:
        result, count = check_instance(instance)
        require(count == expected, f"Wrong expected count for {label}")
        results[label] = result_json(instance, result)
    return {"case_count": len(cases), "cases": results}


def recognize_binary_bijection(pairs: Iterable[tuple[int, int]]) -> dict:
    relation = frozenset(pairs)
    if any(a not in (0, 1) or b not in (0, 1) for a, b in relation):
        return {"supported": False, "reason": "The value alphabet is not binary."}
    row_degrees = [sum(a == bit for a, _ in relation) for bit in (0, 1)]
    column_degrees = [sum(b == bit for _, b in relation) for bit in (0, 1)]
    if row_degrees != [1, 1] or column_degrees != [1, 1]:
        return {
            "supported": False,
            "reason": "The allowed-pair relation is not a bijection.",
            "row_degrees": row_degrees,
            "column_degrees": column_degrees,
        }
    labels = {a ^ b for a, b in relation}
    require(len(labels) == 1, "A binary permutation has inconsistent xor labels")
    return {"supported": True, "xor_label": labels.pop()}


def recognize_family(
    relations: Iterable[Iterable[tuple[int, int]]],
    *,
    one_fixed_bit_per_variable: bool,
) -> dict:
    """The identity premise is explicit source metadata, not an inferred fact."""
    if not one_fixed_bit_per_variable:
        return {
            "supported": False,
            "reason": "The same variable identifier denotes changing states; index it by time.",
        }
    results = [recognize_binary_bijection(relation) for relation in relations]
    return {
        "supported": all(result["supported"] for result in results),
        "relation_checks": results,
        "identity_premise": "one fixed binary value per variable",
    }


def relation_and_scope_checks() -> dict:
    possible_pairs = tuple(product((0, 1), repeat=2))
    supported = []
    for flags in product((False, True), repeat=4):
        relation = tuple(pair for pair, flag in zip(possible_pairs, flags) if flag)
        result = recognize_binary_bijection(relation)
        if result["supported"]:
            supported.append({"pairs": relation, "xor_label": result["xor_label"]})
    require(len(supported) == 2, "Binary-bijection recognizer accepted the wrong number of tables")
    require({r["xor_label"] for r in supported} == {0, 1}, "Recognizer missed keep or flip")
    or_relation = ((0, 1), (1, 0), (1, 1))
    or_check = recognize_binary_bijection(or_relation)
    require(not or_check["supported"], "OR incorrectly accepted as a bijection")
    # Draw all allowed pairs of OR. Its graph joins both states of each
    # variable, although the relation has three native satisfying assignments.
    or_adjacency = [set() for _ in range(4)]
    for a, b in or_relation:
        or_adjacency[a].add(2 + b)
        or_adjacency[2 + b].add(a)
    or_components = graph_components(or_adjacency)
    require(len(or_components) == 1, "Wrong OR relation graph")
    require(len(or_relation) == 3, "Wrong OR solution count")
    return {
        "all_binary_relation_tables_checked": 16,
        "supported_tables": supported,
        "T4_OR": {
            "scope": or_check,
            "satisfying_assignments": or_relation,
            "solution_count": 3,
            "allowed_pair_graph_connected": True,
            "refusing_this_method_does_not_mean_the_native_problem_is_inconsistent": True,
        },
    }


def graph_components(adjacency: Sequence[Iterable[int]]) -> list[tuple[int, ...]]:
    seen: set[int] = set()
    result = []
    for start in range(len(adjacency)):
        if start in seen:
            continue
        seen.add(start)
        queue = deque([start])
        reached = []
        while queue:
            u = queue.popleft()
            reached.append(u)
            for v in adjacency[u]:
                if v not in seen:
                    seen.add(v)
                    queue.append(v)
        result.append(tuple(sorted(reached)))
    return result


def binary_lift(instance: Instance) -> list[set[int]]:
    require(not instance.pins, "This display check uses unpinned native constraints")
    adjacency = [set() for _ in range(2 * instance.n)]
    for edge in instance.edges:
        for bit in (0, 1):
            u = 2 * edge.u + bit
            v = 2 * edge.v + (bit ^ edge.bit)
            adjacency[u].add(v)
            adjacency[v].add(u)
    return adjacency


def reachable(adjacency: Sequence[Iterable[int]], start: int) -> set[int]:
    seen = {start}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in adjacency[u]:
            if v not in seen:
                seen.add(v)
                queue.append(v)
    return seen


def teaching_instance(changed: bool) -> Instance:
    return Instance(
        5,
        (Edge(0, 1, 1), Edge(1, 3, 1), Edge(0, 2, 0), Edge(2, 3, int(changed)), Edge(3, 4, 1)),
        names=("A", "B", "C", "D", "E"),
    )


def unfolded_instance(changed: bool) -> tuple[Instance, tuple[int, ...]]:
    # D and Dcopy are distinct display records projecting to native D.
    # E is attached only to the upper D record, exactly as in the figure.
    instance = Instance(
        6,
        (Edge(0, 1, 1), Edge(1, 3, 1), Edge(0, 2, 0), Edge(2, 5, int(changed)), Edge(3, 4, 1)),
        names=("A", "B", "C", "D", "E", "Dcopy"),
    )
    return instance, (0, 1, 2, 3, 4, 3)


def display_checks() -> dict:
    output = {}
    for changed in (False, True):
        native = teaching_instance(changed)
        result, count = check_instance(native)
        require(count == (0 if changed else 2), "Incorrect teaching-instance answer")
        lifted = binary_lift(native)
        components = graph_components(lifted)
        opposite_reachable = 1 in reachable(lifted, 0)
        require(opposite_reachable == changed, "Wrong identified-lift readout")
        unfolded, projection = unfolded_instance(changed)
        unfolded_lift = binary_lift(unfolded)
        unfolded_opposite = 1 in reachable(unfolded_lift, 0)
        require(not unfolded_opposite, "A tree unfolding unexpectedly made a contradiction")
        require(sorted(map(len, graph_components(unfolded_lift))) == [6, 6], "Wrong split-D figure size")
        repaired = Instance(6, unfolded.edges + (Edge(3, 5, 0),), names=unfolded.names)
        repaired_lift = binary_lift(repaired)
        repaired_sizes = sorted(map(len, graph_components(repaired_lift)))
        require(repaired_sizes == ([12] if changed else [6, 6]), "Wrong identity-link repair")
        require((1 in reachable(repaired_lift, 0)) == changed, "Identity-link repair failed")
        # Identifying display records with the same native identity restores
        # exactly the native lifted adjacency. Duplicate display edges merge.
        quotient = [set() for _ in range(2 * native.n)]
        for u, neighbors in enumerate(unfolded_lift):
            native_u = 2 * projection[u // 2] + u % 2
            for v in neighbors:
                native_v = 2 * projection[v // 2] + v % 2
                quotient[native_u].add(native_v)
        require(quotient == lifted, "Unfolding quotient differs from native lift")
        label = "F_variant" if changed else "K_variant"
        output[label] = {
            "native_result": result_json(native, result),
            "total_flip_edges": sum(edge.bit for edge in native.edges),
            "lift_component_sizes": sorted(map(len, components)),
            "identified_lift_reaches_A1_from_A0": opposite_reachable,
            "unfolded_route_graph_reaches_A1_from_A0": unfolded_opposite,
            "unfolded_route_graph_component_sizes": sorted(map(len, graph_components(unfolded_lift))),
            "adding_keep_links_between_D_and_Dcopy_component_sizes": repaired_sizes,
            "identity_link_repair_reaches_A1_from_A0": 1 in reachable(repaired_lift, 0),
            "identifying_equal_native_variable_state_labels_recovers_exact_lift": True,
        }
    same_endpoints = [(e.u, e.v) for e in teaching_instance(False).edges] == [
        (e.u, e.v) for e in teaching_instance(True).edges
    ]
    require(same_endpoints, "Teaching variants unexpectedly differ in native endpoint incidence")
    output["ablation_limit"] = {
        "same_unlabelled_native_adjacency": same_endpoints,
        "native_edge_labels_still_differ": True,
        "claim": "The ablation defeats this connectivity readout; it does not erase the labelled input or preclude symbolic reasoning.",
    }
    return output


def figure_binding_checks(path: Path) -> dict:
    """Check the exported drawing records against its legend and native brief."""
    require(path.is_file(), f"Figure data is missing: {path}; supply --figure-data PATH")
    raw_bytes = path.read_bytes()
    data = json.loads(raw_bytes)
    tables = data["rule_tables"]
    require(set(tables) == {"K", "F"}, "Unexpected figure legend rules")
    extracted = {}
    for label, expected_bit in (("K", 0), ("F", 1)):
        table = [tuple(pair) for pair in tables[label]]
        recognition = recognize_binary_bijection(table)
        require(recognition["supported"], f"Legend table {label} is not bijective")
        require(recognition["xor_label"] == expected_bit, f"Legend table {label} has wrong meaning")
        require(len(table) == len(set(table)) == 2, "Repeated or missing legend pair")
        extracted[label] = recognition["xor_label"]

    def connection_key(a: tuple, b: tuple) -> tuple:
        return tuple(sorted((a, b)))

    def rule_key(u: str, v: str, label: str) -> tuple:
        return (*sorted((u, v)), label)

    expected_panels = {
        ("teaching", "left"): (False, False),
        ("teaching", "right"): (True, False),
        ("ablation", "merged"): (True, False),
        ("ablation", "split"): (True, True),
    }
    require(set(data["teaching"]) == {"left", "right"}, "Unexpected teaching panels")
    require(set(data["ablation"]) == {"merged", "split"}, "Unexpected ablation panels")
    checked = {}
    port_count = connection_count = 0
    for (group, name), (changed, unfolded) in expected_panels.items():
        panel = data[group][name]
        require(panel["changed"] == changed and panel["unfolded"] == unfolded, "Incorrect panel metadata")
        native = teaching_instance(changed)
        record_model, projection = unfolded_instance(changed) if unfolded else (native, tuple(range(5)))
        records = record_model.names
        expected_native_names = {record: native.names[projection[i]] for i, record in enumerate(records)}
        require(panel["native_names"] == expected_native_names, "Wrong native identity of a display record")
        require(set(panel["positions"]) == set(records), "Missing or extra positioned display records")
        ports = [tuple(port) for port in panel["ports"]]
        expected_ports = [(record, bit) for record in records for bit in (0, 1)]
        require(Counter(ports) == Counter(expected_ports), "Figure has incorrect or duplicated state ports")
        port_index = {port: i for i, port in enumerate(ports)}
        expected_rules = Counter(
            rule_key(records[edge.u], records[edge.v], "F" if edge.bit else "K")
            for edge in record_model.edges
        )
        actual_rules = Counter(rule_key(u, v, label) for u, v, label in panel["rules"])
        require(actual_rules == expected_rules, "Drawn rules do not match the exact intended panel")
        native_rules = Counter(
            rule_key(expected_native_names[u], expected_native_names[v], label)
            for u, v, label in panel["rules"]
        )
        expected_native_rules = Counter(
            rule_key(native.names[edge.u], native.names[edge.v], "F" if edge.bit else "K")
            for edge in native.edges
        )
        require(native_rules == expected_native_rules, "Quotient rules differ from native constraints")
        expected_connections = Counter()
        for u, v, label in panel["rules"]:
            require(u in records and v in records and label in tables, "Invalid rule endpoint or label")
            for a, b in tables[label]:
                expected_connections[connection_key((u, a), (v, b))] += 1
        connections = [(tuple(a), tuple(b)) for a, b in panel["connections"]]
        actual_connections = Counter(connection_key(a, b) for a, b in connections)
        require(actual_connections == expected_connections, "Drawn connections do not realize legend tables exactly")
        adjacency = [set() for _ in ports]
        native_adjacency = [set() for _ in range(2 * native.n)]
        native_index = {native.name(v): v for v in range(native.n)}
        for a, b in connections:
            require(a in port_index and b in port_index, "Connection ends at an absent port")
            ia, ib = port_index[a], port_index[b]
            adjacency[ia].add(ib)
            adjacency[ib].add(ia)
            qa = 2 * native_index[expected_native_names[a[0]]] + a[1]
            qb = 2 * native_index[expected_native_names[b[0]]] + b[1]
            native_adjacency[qa].add(qb)
            native_adjacency[qb].add(qa)
        require(native_adjacency == binary_lift(native), "Figure's semantic quotient is not the native lift")
        sizes = sorted(map(len, graph_components(adjacency)))
        expected_sizes = [6, 6] if unfolded else ([10] if changed else [5, 5])
        require(sizes == expected_sizes, "Incorrect exact-figure connectivity")
        opposite = port_index[("A", 1)] in reachable(adjacency, port_index[("A", 0)])
        require(opposite == (changed and not unfolded), "Incorrect exact-figure return readout")
        port_count += len(ports)
        connection_count += len(connections)
        checked[f"{group}.{name}"] = {
            "display_records": len(records),
            "state_ports": len(ports),
            "connections": len(connections),
            "component_sizes": sizes,
            "reaches_A1_from_A0": opposite,
            "legend_connection_binding_checked": True,
            "exact_native_constraints_checked": True,
            "semantic_quotient_equals_native_lift": True,
        }
    return {
        "source_file": path.name,
        "source_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "rules_extracted_from_legend": extracted,
        "panels_checked": len(checked),
        "state_ports_checked": port_count,
        "connections_checked": connection_count,
        "panels": checked,
    }


def state_relabelling_checks() -> dict:
    checked = 0
    for changed in (False, True):
        original = teaching_instance(changed)
        original_solutions = brute_solutions(original)
        original_lift = binary_lift(original)
        for relabelling in product((0, 1), repeat=original.n):
            transformed = Instance(
                original.n,
                tuple(Edge(e.u, e.v, e.bit ^ relabelling[e.u] ^ relabelling[e.v]) for e in original.edges),
            )
            expected_solutions = sorted(tuple(bit ^ relabelling[v] for v, bit in enumerate(values)) for values in original_solutions)
            require(sorted(brute_solutions(transformed)) == expected_solutions, "State relabelling changed native solutions")
            transformed_lift = binary_lift(transformed)
            permutation = [2 * v + (bit ^ relabelling[v]) for v in range(original.n) for bit in (0, 1)]
            for u, neighbors in enumerate(original_lift):
                require({permutation[v] for v in neighbors} == transformed_lift[permutation[u]], "State relabelling changed lifted incidence")
            require((1 in reachable(transformed_lift, 0)) == changed, "State relabelling changed opposite-state reachability")
            checked += 1
    require(checked == 64, "Wrong number of local relabellings")
    return {
        "teaching_variants": 2,
        "all_local_bit_relabellings_per_variant": 32,
        "cases_checked": checked,
        "native_solutions_map_by_xor_with_local_relabelling": True,
        "lift_isomorphism_and_return_readout_preserved": True,
    }


def transfer_checks() -> dict:
    t1 = Instance(
        8,
        (Edge(0, 1, 1), Edge(1, 2, 1), Edge(2, 0, 0), Edge(2, 3, 1), Edge(3, 4, 0), Edge(5, 6, 0)),
        (Pin(0, 1),),
        ("Iris", "Jules", "Kai", "Lena", "Mina", "Noor", "Omar", "Pia"),
    )
    t2 = Instance(
        7,
        (Edge(0, 1, 0), Edge(2, 3, 0), Edge(4, 5, 0), Edge(1, 2, 1), Edge(3, 4, 1), Edge(5, 0, 1), Edge(5, 6, 1)),
        names=("Rhea", "Sam", "Tariq", "Uma", "Vera", "Wes", "Xena"),
    )
    t3 = Instance(
        4,
        (Edge(0, 1, 0), Edge(1, 2, 1), Edge(2, 3, 0)),
        (Pin(0, 0), Pin(3, 0)),
        ("Ava", "Ben", "Cora", "Dion"),
    )
    output = {}
    for name, instance, expected in (("T1", t1, 4), ("T2", t2, 0), ("T3", t3, 0)):
        result, count = check_instance(instance)
        require(count == expected, f"Wrong expected answer for {name}")
        entry = result_json(instance, result)
        entry["total_flip_edges"] = sum(edge.bit for edge in instance.edges)
        if name == "T1":
            entry["all_assignments_in_named_order"] = brute_solutions(instance)
            entry["variable_order"] = list(instance.names)
        output[name] = entry
    t2_without_leaf = Instance(6, t2.edges[:-1], names=t2.names[:-1])
    no_leaf_result, no_leaf_count = check_instance(t2_without_leaf)
    require(no_leaf_count == 0 and isinstance(no_leaf_result, Conflict),
            "Removing the Xena branch incorrectly repaired the odd cycle")
    output["T2"]["without_Xena"] = result_json(t2_without_leaf, no_leaf_result)
    output["T2"]["without_Xena"]["total_flip_edges"] = 3
    operations = (1, 0, 1, 1)
    temporal = Instance(5, tuple(Edge(t, t + 1, bit) for t, bit in enumerate(operations)), (Pin(0, 0),))
    result, count = check_instance(temporal)
    require(isinstance(result, Solution) and result.values == (0, 1, 1, 0, 1), "Wrong dynamic trace")
    require(count == 1, "Temporal initial state did not determine one trace")
    relations = [((0, bit), (1, 1 ^ bit)) for bit in operations]
    unindexed_scope = recognize_family(relations, one_fixed_bit_per_variable=False)
    indexed_scope = recognize_family(relations, one_fixed_bit_per_variable=True)
    require(not unindexed_scope["supported"] and indexed_scope["supported"], "Identity scope guard failed")
    false_static_merge = Instance(1, tuple(Edge(0, 0, bit) for bit in operations), (Pin(0, 0),))
    false_result, false_count = check_instance(false_static_merge)
    require(false_count == 0 and isinstance(false_result, Conflict), "Wrong merged-time counterexample")
    output["T5"] = {
        "operations": ["F" if bit else "K" for bit in operations],
        "state_trace": result.values,
        "final_state": result.values[-1],
        "unindexed_mutable_name_scope": unindexed_scope,
        "time_indexed_scope": indexed_scope,
        "incorrectly_identifying_all_times_makes_a_different_inconsistent_problem": True,
    }
    return output


def finite_permutation_check() -> dict:
    n, q = 3, 3
    identity = (0, 1, 2)
    transpose = (1, 0, 2)
    edges = ((0, 1, identity), (1, 2, identity), (2, 0, transpose))
    adjacency = [set() for _ in range(n * q)]
    for u, v, permutation in edges:
        require(sorted(permutation) == list(range(q)), "Invalid finite permutation")
        for state in range(q):
            a, b = q * u + state, q * v + permutation[state]
            adjacency[a].add(b)
            adjacency[b].add(a)
    components = graph_components(adjacency)
    sections = []
    bad_components = []
    for component in components:
        counts = [sum(vertex // q == v for vertex in component) for v in range(n)]
        if counts == [1] * n:
            values = tuple(next(vertex % q for vertex in component if vertex // q == v) for v in range(n))
            sections.append(values)
        else:
            bad_components.append(component)
    brute = [values for values in product(range(q), repeat=n) if all(values[v] == permutation[values[u]] for u, v, permutation in edges)]
    require(sorted(sections) == sorted(brute) == [(2, 2, 2)], "Incorrect finite-permutation result")
    require(len(bad_components) == 1 and len(bad_components[0]) == 6, "Missing colliding orbit")
    return {
        "alphabet_size": q,
        "triangle_edge_permutations": [list(permutation) for _, _, permutation in edges],
        "lift_component_sizes": sorted(map(len, components)),
        "native_solutions": sections,
        "a_colliding_lift_component_coexists_with_a_valid_solution_component": True,
        "correct_general_rule": "Select a connected lift component meeting each native-variable fiber exactly once.",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Also save the JSON report to this path")
    parser.add_argument("--figure-data", type=Path, default=Path(__file__).with_name("Q192-figure-data.json"), help="Exported legend, ports, rules and connections")
    args = parser.parse_args()
    report = {
        "claim_type": "Exact mathematical and finite-readout verification; no human-learning evidence",
        "exhaustive": exhaustive_checks(),
        "edge_cases": edge_case_checks(),
        "teaching_figure_and_ablation": display_checks(),
        "exported_figure_binding": figure_binding_checks(args.figure_data),
        "local_state_relabellings": state_relabelling_checks(),
        "transfer_cases": transfer_checks(),
        "relation_scope": relation_and_scope_checks(),
        "finite_permutation_extension": finite_permutation_check(),
        "passed": True,
    }
    serialized = json.dumps(report, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    if args.output:
        print(json.dumps({"passed": True,
                          "exhaustive_instances": report["exhaustive"]["total_instances"],
                          "figure_panels_checked": report["exported_figure_binding"]["panels_checked"],
                          "output": str(args.output)}, indent=2))
    else:
        print(serialized)


if __name__ == "__main__":
    main()
