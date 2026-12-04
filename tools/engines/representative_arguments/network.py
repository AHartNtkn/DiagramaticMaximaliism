#!/usr/bin/env python3
"""Native network adapter for the shared nonnegative-coefficient constructor.

All candidate tuples are translated before the cone constructor is called.
The adapter never removes a tuple because its labels, incidence or identities
are incompatible.
"""
from __future__ import annotations

import copy
import itertools
from fractions import Fraction

import sympy as sp

import cone


if not __debug__:
    raise RuntimeError("Run the checker without Python -O/-OO")


def rational(pair):
    if isinstance(pair, (tuple, list)):
        assert len(pair) == 2
        assert all(type(x) is int for x in pair) and pair[1] > 0
        return Fraction(*pair)
    return Fraction(pair)


def validate_spec(spec):
    assert set(spec) <= {"kind", "title", "premise", "public", "goal"}
    assert spec.get("kind", "network") == "network"
    premise, goal = spec["premise"], spec["goal"]
    assert set(premise) == {"vertices", "edges"}
    assert set(goal) <= {"walks", "vertex_equalities", "edge_equalities"}
    vertices = premise["vertices"]
    assert isinstance(vertices, list) and all(isinstance(v, str) for v in vertices)
    assert len(vertices) == len(set(vertices))
    vertex_set = set(vertices)
    edges = premise["edges"]
    assert len({e["id"] for e in edges}) == len(edges)
    for edge in edges:
        assert set(edge) == {"id", "src", "label", "dst"}
        assert isinstance(edge["id"], str) and isinstance(edge["label"], str)
        assert edge["src"] in vertex_set and edge["dst"] in vertex_set
    public = spec["public"]
    assert len(public) == len(set(public)) and set(public) <= vertex_set
    assert goal["walks"], "This application class requires at least one nonempty walk"
    assert len({w["id"] for w in goal["walks"]}) == len(goal["walks"])
    names, edge_names = set(), set()
    for walk in goal["walks"]:
        assert set(walk) == {"id", "vertices", "labels", "edge_slots"}
        assert isinstance(walk["id"], str)
        n = len(walk["labels"])
        assert n > 0, "The fixed-word application class uses nonempty walks"
        assert len(walk["vertices"]) == n + 1 and len(walk["edge_slots"]) == n
        assert all(isinstance(x, str) for key in ("vertices", "labels", "edge_slots") for x in walk[key])
        names.update(walk["vertices"])
        edge_names.update(walk["edge_slots"])
    for pair in goal.get("vertex_equalities", []):
        assert len(pair) == 2 and set(pair) <= names
    for pair in goal.get("edge_equalities", []):
        assert len(pair) == 2 and set(pair) <= edge_names
    return premise, goal


def description_rows(spec):
    """Mechanical compilation of the claim's primitive native tests."""
    _, goal = validate_spec(spec)
    slots, vertex_handles, edge_handles, walk_positions = [], {}, {}, []
    rows = [{"kind": "normalization", "meaning": "sum of coefficients equals one"}]
    for walk in goal["walks"]:
        positions = []
        for j, (label, edge_name) in enumerate(zip(walk["labels"], walk["edge_slots"])):
            i = len(slots)
            slots.append({"walk": walk["id"], "position": j, "edge_slot": edge_name,
                          "src_variable": walk["vertices"][j], "dst_variable": walk["vertices"][j + 1],
                          "label": label})
            positions.append(i)
            rows.append({"kind": "label", "slot": i, "expected": label})
            vertex_handles.setdefault(walk["vertices"][j], []).append([i, "src"])
            vertex_handles.setdefault(walk["vertices"][j + 1], []).append([i, "dst"])
            edge_handles.setdefault(edge_name, []).append(i)
        walk_positions.append(positions)
    for name, handles in vertex_handles.items():
        if name in spec["public"]:
            rows.append({"kind": "public_vertex", "variable": name, "handle": handles[0], "expected": name})
        for other in handles[1:]:
            rows.append({"kind": "same_vertex", "variable": name, "left": handles[0], "right": other})
    for name, positions in edge_handles.items():
        for other in positions[1:]:
            rows.append({"kind": "same_edge", "edge_variable": name, "left": positions[0], "right": other})
    for a, b in goal.get("vertex_equalities", []):
        rows.append({"kind": "same_vertex", "variables": [a, b],
                     "left": vertex_handles[a][0], "right": vertex_handles[b][0]})
    for a, b in goal.get("edge_equalities", []):
        rows.append({"kind": "same_edge", "edge_variables": [a, b],
                     "left": edge_handles[a][0], "right": edge_handles[b][0]})
    return slots, rows, walk_positions


def raw_entry(row, candidate, edges):
    def endpoint(handle):
        position, end = handle
        return edges[candidate[position]][end]

    kind = row["kind"]
    if kind == "normalization":
        return 1
    if kind == "label":
        return int(edges[candidate[row["slot"]]]["label"] != row["expected"])
    if kind == "public_vertex":
        return int(endpoint(row["handle"]) != row["expected"])
    if kind == "same_vertex":
        return int(endpoint(row["left"]) != endpoint(row["right"]))
    if kind == "same_edge":
        return int(candidate[row["left"]] != candidate[row["right"]])
    raise AssertionError(kind)


def prepare(spec, max_columns=None):
    premise, _ = validate_spec(spec)
    slots, rows, positions = description_rows(spec)
    count = len(premise["edges"]) ** len(slots)
    if max_columns is not None and count > max_columns:
        return {"status": "UNKNOWN", "reason": "translation column budget", "raw_columns": count,
                "budget": max_columns}
    candidates = list(itertools.product(range(len(premise["edges"])), repeat=len(slots)))
    # No compatibility filtering occurs here: every candidate contributes a column.
    rows_data = [[raw_entry(row, candidate, premise["edges"]) for candidate in candidates] for row in rows]
    A = sp.Matrix(rows_data) if candidates else sp.zeros(len(rows), 0)
    b = sp.Matrix([1] + [0] * (len(rows) - 1))
    return {"status": "TRANSLATED", "A": A, "b": b, "candidates": candidates,
            "rows": rows, "slots": slots, "walk_positions": positions,
            "raw_columns": count, "raw_rows": len(rows),
            "native_test_entries": count * (len(rows) - 1)}


def tuple_edge_ids(spec, prepared, index):
    return [spec["premise"]["edges"][i]["id"] for i in prepared["candidates"][index]]


def graph_index(graph):
    vertices = set(graph["vertices"])
    assert len(vertices) == len(graph["vertices"])
    edges = {}
    for e in graph["edges"]:
        assert set(e) == {"id", "src", "label", "dst"}
        assert e["id"] not in edges
        assert e["src"] in vertices and e["dst"] in vertices
        edges[e["id"]] = e
    return vertices, edges


def validate_premise(spec, instance, indexed=None):
    premise, _ = validate_spec(spec)
    vertices, native_edges = indexed or graph_index(instance["graph"])
    match = instance["premise_match"]
    assert set(match["vertices"]) == set(premise["vertices"])
    assert set(match["edges"]) == {e["id"] for e in premise["edges"]}
    assert all(v in vertices for v in match["vertices"].values())
    for e in premise["edges"]:
        native = native_edges[match["edges"][e["id"]]]
        assert native["label"] == e["label"]
        assert native["src"] == match["vertices"][e["src"]]
        assert native["dst"] == match["vertices"][e["dst"]]
    return native_edges


def validate_goal(spec, native_edges, public_assignment, walks):
    """Independent native checker: no raw matrix or cone certificate is used."""
    _, goal = validate_spec(spec)
    assert len(walks) == len(goal["walks"])
    vertices, edge_assignments = dict(public_assignment), {}

    def bind(table, name, value):
        if name in table:
            assert table[name] == value, f"Incompatible native assignments for {name}"
        else:
            table[name] = value

    for pattern, walk in zip(goal["walks"], walks):
        assert len(walk) == len(pattern["labels"])
        previous = None
        for j, eid in enumerate(walk):
            edge = native_edges[eid]
            assert edge["label"] == pattern["labels"][j], "Wrong native edge label"
            if previous is not None:
                assert previous == edge["src"], "Nonincident native walk edges"
            bind(vertices, pattern["vertices"][j], edge["src"])
            bind(vertices, pattern["vertices"][j + 1], edge["dst"])
            bind(edge_assignments, pattern["edge_slots"][j], eid)
            previous = edge["dst"]
    for a, b in goal.get("vertex_equalities", []):
        assert vertices[a] == vertices[b]
    for a, b in goal.get("edge_equalities", []):
        assert edge_assignments[a] == edge_assignments[b]
    return {"vertices": vertices, "edge_variables": edge_assignments}


def canonical_instance(spec):
    premise, _ = validate_spec(spec)
    return {"graph": copy.deepcopy(premise),
            "premise_match": {"vertices": {v: v for v in premise["vertices"]},
                              "edges": {e["id"]: e["id"] for e in premise["edges"]}}}


def independent_native_search(spec, graph, public_assignment):
    """Finite native search, independent of the matrix interpretation."""
    _, edge_map = graph_index(graph)
    _, _, positions = description_rows(spec)
    count = sum(len(w["labels"]) for w in spec["goal"]["walks"])
    for ids in itertools.product(edge_map, repeat=count):
        walks = [[ids[i] for i in ps] for ps in positions]
        try:
            assignment = validate_goal(spec, edge_map, public_assignment, walks)
        except AssertionError:
            continue
        return {"walks": walks, **assignment}
    return None


def verify_separator(A, b, separator):
    assert separator["status"] == "SEPARATOR"
    vector = [rational(q) for q in separator["vector"]]
    assert len(vector) == A.rows
    observations = [sum(vector[i] * Fraction(A[i, j]) for i in range(A.rows)) for j in range(A.cols)]
    target = sum(vector[i] * Fraction(b[i]) for i in range(A.rows))
    assert all(x >= 0 for x in observations) and target < 0
    return {"checked": "DUAL_SEPARATOR", "columns": A.cols, "target": [target.numerator, target.denominator]}


def produce(spec, max_columns=None):
    prepared = prepare(spec, max_columns)
    if prepared["status"] == "UNKNOWN":
        return prepared
    A, b = prepared["A"], prepared["b"]
    certificate = cone.synthesize(A, b)
    checked = cone.check_certificate(A, b, (), (), certificate)
    evaluation = cone.evaluate(certificate, {})
    common = {"core_certificate": certificate,
              "core_check": checked, "core_evaluation": evaluation,
              "translation": {k: prepared[k] for k in ("raw_columns", "raw_rows", "native_test_entries")},
              "rows": prepared["rows"], "slots": prepared["slots"]}
    if evaluation["status"] == "WITNESS":
        index = evaluation["support"][0]
        assert all(A[i, index] == 0 for i in range(1, A.rows))
        ids = tuple_edge_ids(spec, prepared, index)
        return {"status": "VALID", **common, "selected_column": index,
                "selected_premise_edges": ids,
                "positive_supported_columns": evaluation["support"]}
    separator = cone.separate(A, b)
    if separator["status"] == "SEPARATOR":
        verify_separator(A, b, separator)
        countermodel = canonical_instance(spec)
        public = {v: v for v in spec["public"]}
        assert independent_native_search(spec, countermodel["graph"], public) is None
        return {"status": "FALSE", **common, "separator": separator, "countermodel": countermodel,
                "meaning": "The canonical premise graph refutes the universal claim; other recipients may still satisfy it."}
    return {"status": "UNKNOWN", **common, "reason": "shared core supplied neither a witness nor a separator"}


def check_proof(spec, proof):
    if proof["status"] == "UNKNOWN":
        return {"checked": "NO_CLAIM", "reason": proof["reason"]}
    prepared = prepare(spec)
    A, b = prepared["A"], prepared["b"]
    cone.check_certificate(A, b, (), (), proof["core_certificate"])
    ev = cone.evaluate(proof["core_certificate"], {})
    assert proof["rows"] == prepared["rows"] and proof["slots"] == prepared["slots"]
    if proof["status"] == "VALID":
        assert ev["status"] == "WITNESS"
        index = proof["selected_column"]
        assert index in ev["support"]
        assert proof["selected_premise_edges"] == tuple_edge_ids(spec, prepared, index)
        ids = proof["selected_premise_edges"]
        walks = [[ids[i] for i in positions] for positions in prepared["walk_positions"]]
        instance = canonical_instance(spec)
        _, edge_map = graph_index(instance["graph"])
        validate_goal(spec, edge_map, {v: v for v in spec["public"]}, walks)
        return {"checked": "VALID", "raw_columns": A.cols, "rows": A.rows,
                "selected_column": index, "native_tuple": ids}
    assert proof["status"] == "FALSE"
    verify_separator(A, b, proof["separator"])
    instance = proof["countermodel"]
    validate_premise(spec, instance)
    public = {v: instance["premise_match"]["vertices"][v] for v in spec["public"]}
    assert independent_native_search(spec, instance["graph"], public) is None
    return {"checked": "FALSE", "raw_columns": A.cols, "countermodel_vertices": len(instance["graph"]["vertices"]),
            "countermodel_edges": len(instance["graph"]["edges"])}


def read_native(spec, proof, instance):
    assert proof["status"] == "VALID", "There is no certified universal reader; a particular recipient may still have a witness"
    indexed = graph_index(instance["graph"])
    edge_map = validate_premise(spec, instance, indexed)
    _, _, positions = description_rows(spec)
    supplied = instance["premise_match"]
    actual = [supplied["edges"][eid] for eid in proof["selected_premise_edges"]]
    walks = [[actual[i] for i in ps] for ps in positions]
    public = {v: supplied["vertices"][v] for v in spec["public"]}
    assignment = validate_goal(spec, edge_map, public, walks)
    return {"walks": walks, **assignment,
            "counts": {"provided_vertices_indexed": len(instance["graph"]["vertices"]),
                       "provided_edges_indexed": len(instance["graph"]["edges"]),
                       "premise_vertex_assignments_validated": len(spec["premise"]["vertices"]),
                       "premise_edge_records_validated": len(spec["premise"]["edges"]),
                       "selected_tuple_edge_lookups": len(actual),
                       "goal_edge_records_checked": sum(map(len, walks)),
                       "retained_selected_native_edge_ids": len(set(actual)),
                       "output_edge_references": sum(map(len, walks)), "recipient_adjacency_queries": 0}}


def check_native(spec, instance, witness):
    edge_map = validate_premise(spec, instance)
    public = {v: instance["premise_match"]["vertices"][v] for v in spec["public"]}
    assignment = validate_goal(spec, edge_map, public, witness["walks"])
    assert assignment["vertices"] == witness["vertices"]
    assert assignment["edge_variables"] == witness["edge_variables"]
    return {"checked": "NATIVE_WITNESS", "walks": len(witness["walks"]),
            "edge_references": sum(map(len, witness["walks"])), "edge_variables": witness["edge_variables"]}
