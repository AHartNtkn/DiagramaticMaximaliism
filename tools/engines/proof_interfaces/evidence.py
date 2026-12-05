"""Compile native proof constructors to a detachable reader for fresh obligations."""
from __future__ import annotations

from collections import deque
from copy import deepcopy
from fractions import Fraction
import json
from typing import Any, Iterable, Sequence


SCHEMA = "evidence-interface-v1"


def canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def rational(value: Any) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (str, int, Fraction)):
        raise ValueError("Use an exact integer or fraction string, not a floating-point value.")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError(f"Invalid exact rational {value!r}.") from error


def rational_text(value: Fraction | int) -> str:
    value = Fraction(value)
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def vector_text(values: Sequence[Fraction]) -> list[str]:
    return [rational_text(value) for value in values]


def label_key(value: Any) -> tuple[int, Any]:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ValueError("Native labels must be integers or strings.")
    return (0, value) if isinstance(value, int) else (1, value)


def tick(costs: dict[str, int], name: str, count: int = 1) -> None:
    costs[name] = costs.get(name, 0) + count


def op(name: str, args: Sequence[dict[str, Any]] = (), **params: Any) -> dict[str, Any]:
    return {"op": name, "params": params, "args": list(args)}


def entry_term(entry: dict[str, Any]) -> dict[str, Any]:
    return {"seed" if entry["origin"] == "old" else "slot": entry["id"]}


def hypothetical_entries(entries: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Erase all evidence values and native traces before constructor closure."""
    return [{"id": entry["id"], "origin": entry["origin"], "goal": deepcopy(entry["goal"])} for entry in entries]


def require_hypotheses(entries: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    if any(set(entry) != {"id", "origin", "goal"} for entry in entries):
        raise ValueError("Constructor closure accepts hypothetical request descriptors only, never native evidence values or source traces.")
    return deepcopy(list(entries))


def check_result(accepted: bool, reason: str, **details: Any) -> dict[str, Any]:
    return {"accepted": bool(accepted), "reason": reason, **details}


def rref(
    rows: Sequence[Sequence[Fraction]], dimension: int,
    costs: dict[str, int] | None = None,
    track_transform: bool = True,
) -> tuple[list[list[Fraction]], list[list[Fraction]], list[int], list[dict[str, Any]]]:
    """Exact row reduction with a transformation trace R = U A."""
    matrix = [list(row) for row in rows]
    count = len(matrix)
    transform = [[Fraction(i == j) for j in range(count)] for i in range(count)] if track_transform else []
    pivots: list[int] = []
    trace: list[dict[str, Any]] = []
    at = 0
    for column in range(dimension):
        pivot = next((i for i in range(at, count) if matrix[i][column]), None)
        if pivot is None:
            continue
        if pivot != at:
            matrix[at], matrix[pivot] = matrix[pivot], matrix[at]
            if track_transform:
                transform[at], transform[pivot] = transform[pivot], transform[at]
                trace.append({"op": "swap_rows", "rows": [at, pivot]})
        factor = 1 / matrix[at][column]
        matrix[at] = [factor * value for value in matrix[at]]
        if track_transform:
            transform[at] = [factor * value for value in transform[at]]
            trace.append({"op": "scale_row", "row": at, "scalar": rational_text(factor)})
        if costs is not None:
            tick(costs, "elimination_scalar_updates", dimension + (count if track_transform else 0))
        for row in range(count):
            if row == at or not matrix[row][column]:
                continue
            factor = matrix[row][column]
            matrix[row] = [x - factor * y for x, y in zip(matrix[row], matrix[at])]
            if track_transform:
                transform[row] = [x - factor * y for x, y in zip(transform[row], transform[at])]
                trace.append({"op": "add_scaled_row", "to": row, "from": at, "scalar": rational_text(-factor)})
            if costs is not None:
                tick(costs, "elimination_scalar_updates", dimension + (count if track_transform else 0))
        pivots.append(column)
        at += 1
        if at == count:
            break
    return matrix, transform, pivots, trace


def span_coefficients(
    rows: Sequence[Sequence[Fraction]], dimension: int, query: Sequence[Fraction],
    reduced: tuple[list[list[Fraction]], list[list[Fraction]], list[int], list[dict[str, Any]]] | None = None,
    costs: dict[str, int] | None = None,
) -> list[Fraction] | None:
    matrix, transform, pivots, _ = reduced if reduced is not None else rref(rows, dimension, costs)
    remainder = list(query)
    answer = [Fraction(0) for _ in rows]
    for i, pivot in enumerate(pivots):
        factor = remainder[pivot]
        if not factor:
            continue
        remainder = [x - factor * y for x, y in zip(remainder, matrix[i])]
        answer = [x + factor * y for x, y in zip(answer, transform[i])]
        if costs is not None:
            tick(costs, "span_scalar_updates", dimension + len(rows))
    return None if any(remainder) else answer


def combine_rows(coefficients: Sequence[Fraction], rows: Sequence[Sequence[Fraction]], dimension: int) -> list[Fraction]:
    return [sum((coefficient * row[j] for coefficient, row in zip(coefficients, rows)), Fraction(0)) for j in range(dimension)]


def partition_from_pairs(vertices: Sequence[Any], pairs: Iterable[tuple[Any, Any]]) -> list[list[Any]]:
    adjacency = {vertex: [] for vertex in vertices}
    for left, right in pairs:
        adjacency[left].append(right)
        adjacency[right].append(left)
    unseen = set(vertices)
    groups = []
    for root in vertices:
        if root not in unseen:
            continue
        unseen.remove(root)
        group, pending = [root], [root]
        for vertex in pending:
            for neighbour in adjacency[vertex]:
                if neighbour in unseen:
                    unseen.remove(neighbour)
                    group.append(neighbour)
                    pending.append(neighbour)
        groups.append(sorted(group, key=label_key))
    return groups


class ForestPolicy:
    name = "forest_paths"

    def __init__(self, source: dict[str, Any]):
        self.costs: dict[str, int] = {}
        self.vertices = sorted(source.get("vertices", []), key=label_key)
        if not self.vertices or len(set(self.vertices)) != len(self.vertices):
            raise ValueError("A forest needs distinct native vertex labels.")
        self.scope = source.get("scope", "all")
        if self.scope not in ("all", "identities"):
            raise ValueError("Forest scope must be all or identities.")
        self.expose = bool(source.get("expose_premises", False))
        self.edges = []
        self.by_id: dict[str, dict[str, Any]] = {}
        parent = {vertex: vertex for vertex in self.vertices}

        def root(vertex: Any) -> Any:
            while parent[vertex] != vertex:
                vertex = parent[vertex]
            return vertex

        for original in source.get("edges", []):
            edge = {"id": original["id"], "from": original["from"], "to": original["to"]}
            identity, left, right = edge["id"], edge["from"], edge["to"]
            label_key(left)
            label_key(right)
            if not isinstance(identity, str) or not identity or identity in self.by_id:
                raise ValueError("Every original edge needs a distinct nonempty string ID.")
            if left not in parent or right not in parent:
                raise ValueError("An original edge names an unknown vertex.")
            if root(left) == root(right):
                raise ValueError("The source edge records form a cycle, loop, or parallel two-cycle.")
            parent[root(left)] = root(right)
            self.edges.append(edge)
            self.by_id[identity] = edge
        self.groups = partition_from_pairs(self.vertices, ((edge["from"], edge["to"]) for edge in self.edges))
        self.edge_ids = list(self.by_id)
        self.index_sorts = {"vertices": self.vertices, "original_edge_ids": self.edge_ids}
        self.group_of = {vertex: i for i, group in enumerate(self.groups) for vertex in group}
        self.source = {"vertices": self.vertices, "edges": self.edges, "scope": self.scope, "expose_premises": self.expose}
        self.old_data: dict[str, Any] = {
            "degrees": [{"vertex": v, "degree": sum(v in (e["from"], e["to"]) for e in self.edges)} for v in self.vertices],
            "partition": self.groups, "scope": self.scope,
        }
        if self.expose:
            self.old_data["visible_premises"] = self.edges
        self.rank_bound = 0 if self.scope == "identities" else len(self.vertices) - len(self.groups)
        tick(self.costs, "source_vertices_read", len(self.vertices))
        tick(self.costs, "source_edge_records_read", len(self.edges))
        self.contract = {
            "query_type": {"kind": "endpoint_pair", "vertices": self.vertices},
            "evidence_schema": "Oriented references to original edge IDs, forming the unique simple path.",
            "constructors": [
                {"name": "identity", "label": "identity path", "params": ["vertex"], "arity": 0},
                {"name": "reverse", "label": "reverse path", "params": [], "arity": 1},
                {"name": "compose", "label": "compose and cancel adjacent inverse edge references", "params": [], "arity": 2},
            ],
            "closure_resource": "Path closure of selected endpoint claims only; original edges are not read by closure.",
            "coverage_resource": "Compare the generated endpoint partition with the old legal-query partition.",
            "native_prover_resource": "Breadth-first search using original edge records.",
            "rank_argument": "Each uncovered nonidentity endpoint pair joins two distinct generated classes.",
        }

    @classmethod
    def from_marks(cls, reader: dict[str, Any]) -> Any:
        instance = cls.__new__(cls)
        instance.costs = {}
        instance.old_data = deepcopy(reader["old_data"])
        instance.index_sorts = deepcopy(reader["index_sorts"])
        instance.vertices = list(instance.index_sorts["vertices"])
        instance.edge_ids = list(instance.index_sorts["original_edge_ids"])
        instance.groups = instance.old_data["partition"]
        instance.group_of = {v: i for i, group in enumerate(instance.groups) for v in group}
        instance.scope = instance.old_data["scope"]
        return instance

    def normalize_query(self, query: Any) -> dict[str, Any]:
        if isinstance(query, list) and len(query) == 2:
            query = {"from": query[0], "to": query[1]}
        if not isinstance(query, dict):
            raise ValueError("A path query must give known from and to vertex labels.")
        label_key(query.get("from"))
        label_key(query.get("to"))
        if query.get("from") not in self.group_of or query.get("to") not in self.group_of:
            raise ValueError("A path query must give known from and to vertex labels.")
        return {"from": query["from"], "to": query["to"]}

    def evidence_type(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"kind": "OriginalEdgePath", "from": goal["from"], "to": goal["to"], "edge_ids": self.edge_ids}

    def request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        if self.scope == "identities" and goal["from"] != goal["to"]:
            return {"legal": False, "kind": "outside_declared_use", "reason": "Only identity requests are declared for this interface."}
        if self.group_of[goal["from"]] == self.group_of[goal["to"]]:
            return {"legal": True}
        left = self.groups[self.group_of[goal["from"]]]
        crossing = [e["id"] for e in self.edges if (e["from"] in left) != (e["to"] in left)]
        return {"legal": False, "kind": "native_refutation", "reason": "The requested endpoints are disconnected.",
                "counterexample": {"kind": "vertex_cut", "left": left, "right": [v for v in self.vertices if v not in left],
                                   "crossing_original_edge_ids": crossing, "verified": not crossing}}

    def reader_request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        if self.scope == "identities" and goal["from"] != goal["to"]:
            return {"legal": False, "kind": "outside_declared_use", "reason": "Only identity requests are declared."}
        if self.group_of[goal["from"]] != self.group_of[goal["to"]]:
            return {"legal": False, "kind": "outside_old_claim_scope", "reason": "The old endpoint partition does not assert this path claim."}
        return {"legal": True}

    def check_public_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        try:
            label_key(value["from"])
            label_key(value["to"])
            if value["from"] != goal["from"] or value["to"] != goal["to"]:
                return check_result(False, "The proof value has a different endpoint type.")
            vertices, references = value["vertices"], value["edges"]
            for vertex in vertices:
                label_key(vertex)
            good = (len(vertices) == len(references) + 1 and vertices[0] == goal["from"] and vertices[-1] == goal["to"]
                    and len(set(vertices)) == len(vertices) and all(v in self.vertices for v in vertices)
                    and all(ref["id"] in self.edge_ids and type(ref["direction"]) is int and ref["direction"] in (-1, 1) for ref in references))
            return check_result(good, "Source-free path-value typing checked; original edge incidence is reserved for native audit.")
        except (KeyError, TypeError, ValueError, IndexError) as error:
            return check_result(False, str(error))

    def path_value(self, goal: dict[str, Any], references: Sequence[dict[str, Any]]) -> dict[str, Any]:
        vertices = [goal["from"]]
        for reference in references:
            edge = self.by_id[reference["id"]]
            left, right = (edge["from"], edge["to"]) if reference["direction"] == 1 else (edge["to"], edge["from"])
            if vertices[-1] != left:
                raise ValueError("An original edge reference does not continue the claimed path.")
            vertices.append(right)
        return {"from": goal["from"], "to": goal["to"], "edges": deepcopy(list(references)), "vertices": vertices}

    def check_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        tick(self.costs, "native_evidence_checks")
        try:
            self.normalize_query(goal)
            typed = self.check_public_evidence(goal, value)
            if not typed["accepted"]:
                return typed
            if not isinstance(value, dict) or value.get("from") != goal["from"] or value.get("to") != goal["to"]:
                return check_result(False, "The evidence has different requested endpoints.")
            references = value["edges"]
            for reference in references:
                direction = reference.get("direction")
                if reference.get("id") not in self.by_id or type(direction) is not int or direction not in (-1, 1):
                    return check_result(False, "Unknown original edge ID or invalid orientation.")
            recovered = self.path_value(goal, references)
            vertices = recovered["vertices"]
            if vertices[-1] != goal["to"] or len(set(vertices)) != len(vertices):
                return check_result(False, "The original edge references do not form a simple path to the target.")
            if value.get("vertices") != vertices:
                return check_result(False, "The displayed vertex trace disagrees with the original edge references.")
            return check_result(True, "Every oriented reference is an original edge; the trace is a simple path.", recovered_vertices=vertices)
        except (KeyError, TypeError, ValueError) as error:
            return check_result(False, str(error))

    def old_seeds(self) -> list[dict[str, Any]]:
        if not self.expose:
            return []
        result = []
        for edge in self.edges:
            goal = {"from": edge["from"], "to": edge["to"]}
            result.append({"id": "premise:" + edge["id"], "origin": "old", "goal": goal,
                           "evidence_type": self.evidence_type(goal),
                           "value": self.path_value(goal, [{"id": edge["id"], "direction": 1}]),
                           "native_proof": {"method": "visible_original_premise", "edge_id": edge["id"]}})
        return result

    def prove(self, goal: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        adjacency = {v: [] for v in self.vertices}
        for edge in self.edges:
            adjacency[edge["from"]].append((edge["to"], {"id": edge["id"], "direction": 1}))
            adjacency[edge["to"]].append((edge["from"], {"id": edge["id"], "direction": -1}))
        start, finish = goal["from"], goal["to"]
        parents = {start: None}
        pending = deque([start])
        while pending and finish not in parents:
            vertex = pending.popleft()
            for neighbour, reference in adjacency[vertex]:
                tick(self.costs, "native_path_edge_inspections")
                if neighbour not in parents:
                    parents[neighbour] = (vertex, reference)
                    pending.append(neighbour)
        if finish not in parents:
            raise ValueError("No native path exists for the selected request.")
        references = []
        at = finish
        while parents[at] is not None:
            previous, reference = parents[at]
            references.append(reference)
            at = previous
        references.reverse()
        value = self.path_value(goal, references)
        return value, {"method": "original_edge_search", "original_edge_ids": [ref["id"] for ref in references], "vertex_trace": value["vertices"]}

    def apply(self, name: str, params: dict[str, Any], arguments: Sequence[tuple[dict[str, Any], Any]]) -> tuple[dict[str, Any], Any]:
        if name == "identity" and not arguments:
            vertex = params.get("vertex")
            label_key(vertex)
            if vertex not in self.vertices:
                raise ValueError("The identity constructor needs a vertex of its declared type.")
            goal = {"from": vertex, "to": vertex}
            return goal, {**goal, "edges": [], "vertices": [vertex]}
        if name == "reverse" and len(arguments) == 1:
            before, value = arguments[0]
            goal = {"from": before["to"], "to": before["from"]}
            refs = [{"id": ref["id"], "direction": -ref["direction"]} for ref in reversed(value["edges"])]
            return goal, {**goal, "edges": refs, "vertices": list(reversed(value["vertices"]))}
        if name == "compose" and len(arguments) == 2:
            (left, lv), (right, rv) = arguments
            if left["to"] != right["from"]:
                raise ValueError("Path composition has different intermediate vertex identities.")
            goal = {"from": left["from"], "to": right["to"]}
            reduced: list[dict[str, Any]] = []
            reduced_vertices = [left["from"]]
            input_vertices = lv["vertices"] + rv["vertices"][1:]
            for reference, next_vertex in zip(lv["edges"] + rv["edges"], input_vertices[1:]):
                if reduced and reduced[-1]["id"] == reference["id"] and reduced[-1]["direction"] == -reference["direction"]:
                    reduced.pop()
                    reduced_vertices.pop()
                    if reduced_vertices[-1] != next_vertex:
                        raise ValueError("The supplied inverse-edge proof traces disagree.")
                else:
                    reduced.append(reference)
                    reduced_vertices.append(next_vertex)
            # This constructor uses the already supplied proof traces, never
            # original edge lookup.  The separate native checker audits IDs.
            return goal, {**goal, "edges": reduced, "vertices": reduced_vertices}
        raise ValueError(f"Unknown or ill-typed path constructor {name!r}.")

    def closure(self, entries: Sequence[dict[str, Any]]) -> Any:
        tick(self.costs, "closure_calls")
        return ForestClosure(self, entries)

    def verify_coverage(self, entries: Sequence[dict[str, Any]], certificate: dict[str, Any]) -> bool:
        fresh = ForestClosure(self, entries)
        return certificate == fresh.certificate() and fresh.uncovered() is None


class ForestClosure:
    def __init__(self, policy: ForestPolicy, entries: Sequence[dict[str, Any]]):
        self.policy, self.entries = policy, require_hypotheses(entries)
        self.adjacency = {v: [] for v in policy.vertices}
        for entry in entries:
            goal, term = entry["goal"], entry_term(entry)
            left, right = goal["from"], goal["to"]
            self.adjacency[left].append((right, term))
            self.adjacency[right].append((left, op("reverse", [term])))
        self.groups = partition_from_pairs(policy.vertices, ((entry["goal"]["from"], entry["goal"]["to"]) for entry in entries))
        self.group_of = {v: i for i, group in enumerate(self.groups) for v in group}
        self.rank = 0 if policy.scope == "identities" else len(policy.vertices) - len(self.groups)

    def contains(self, goal: dict[str, Any]) -> bool:
        return self.group_of[goal["from"]] == self.group_of[goal["to"]]

    def uncovered(self) -> dict[str, Any] | None:
        if self.policy.scope == "identities":
            return None
        for left in self.policy.vertices:
            for right in self.policy.vertices:
                goal = {"from": left, "to": right}
                if self.policy.group_of[left] == self.policy.group_of[right] and not self.contains(goal):
                    return goal
        return None

    def decompose(self, goal: dict[str, Any]) -> dict[str, Any]:
        start, finish = goal["from"], goal["to"]
        if start == finish:
            return op("identity", vertex=start)
        parents = {start: None}
        pending = deque([start])
        while pending and finish not in parents:
            vertex = pending.popleft()
            for neighbour, term in self.adjacency[vertex]:
                if neighbour not in parents:
                    parents[neighbour] = (vertex, term)
                    pending.append(neighbour)
        if finish not in parents:
            raise ValueError("The selected evidence claims do not generate this endpoint request.")
        terms = []
        at = finish
        while parents[at] is not None:
            previous, term = parents[at]
            terms.append(term)
            at = previous
        terms.reverse()
        result = terms[0]
        for term in terms[1:]:
            result = op("compose", [result, term])
        return result

    def summary(self) -> dict[str, Any]:
        return {"generated_partition": self.groups, "constructor_rank": self.rank}

    def gap_certificate(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"kind": "endpoint_partition_separation", "query": goal,
                "left_generated_class": self.groups[self.group_of[goal["from"]]],
                "right_generated_class": self.groups[self.group_of[goal["to"]]],
                "selected_endpoint_claims": [entry["goal"] for entry in self.entries],
                "meaning": "No identity/reverse/compose term over the selected endpoint claims reaches the requested pair."}

    def verify_gap(self, goal: dict[str, Any], certificate: dict[str, Any]) -> bool:
        left = certificate.get("left_generated_class", [])
        return (certificate == self.gap_certificate(goal) and goal["from"] in left and goal["to"] not in left
                and all((entry["goal"]["from"] in left) == (entry["goal"]["to"] in left) for entry in self.entries))

    def certificate(self) -> dict[str, Any]:
        required = [[v] for v in self.policy.vertices] if self.policy.scope == "identities" else self.policy.groups
        return {"kind": "path_constructor_closure", "generated_partition": self.groups,
                "required_partition": required, "generator_goals": [e["goal"] for e in self.entries],
                "identity_only": self.policy.scope == "identities",
                "coverage_statement": "Each permitted endpoint request has a term using identity, reverse, and compose."}


class LinearPolicy:
    name = "linear_rows"

    def __init__(self, source: dict[str, Any]):
        self.costs: dict[str, int] = {}
        records = source.get("rows", [])
        self.dimension = source.get("dimension", len(records[0]["values"]) if records else 0)
        if isinstance(self.dimension, bool) or not isinstance(self.dimension, int) or self.dimension < 0:
            raise ValueError("The vector dimension must be a nonnegative integer.")
        self.ids, self.rows = [], []
        for record in records:
            identity = record["id"]
            if not isinstance(identity, str) or not identity or identity in self.ids:
                raise ValueError("Original rows need distinct nonempty string IDs.")
            values = [rational(value) for value in record["values"]]
            if len(values) != self.dimension:
                raise ValueError("All original rows must have the declared dimension.")
            self.ids.append(identity)
            self.rows.append(values)
        self.expose = bool(source.get("expose_premises", False))
        self.source = {"dimension": self.dimension, "rows": [{"id": i, "values": vector_text(r)} for i, r in zip(self.ids, self.rows)], "expose_premises": self.expose}
        old_reduction = rref(self.rows, self.dimension, self.costs, track_transform=False)
        self.basis = old_reduction[0][:len(old_reduction[2])]
        self.native_reduced = None
        self.old_data: dict[str, Any] = {"dimension": self.dimension, "row_index_type": self.ids,
                                        "rref": [vector_text(row) for row in self.basis]}
        self.index_sorts = {"dimension": self.dimension, "original_row_ids": self.ids}
        self.old_reduced = rref(self.basis, self.dimension)
        if self.expose:
            self.old_data["visible_premises"] = self.source["rows"]
        self.rank_bound = len(self.basis)
        tick(self.costs, "source_rational_entries_read", len(self.rows) * self.dimension)
        self.contract = {
            "query_type": {"kind": "rational_row", "dimension": self.dimension},
            "evidence_schema": "Exact rational coefficients indexed by the original persistent row IDs; lambda A = query.",
            "constructors": [
                {"name": "zero", "label": "zero combination", "params": [], "arity": 0},
                {"name": "add", "label": "add combinations", "params": [], "arity": 2},
                {"name": "scale", "label": "scale combination", "params": ["scalar: rational"], "arity": 1},
            ],
            "closure_resource": "Exact rational span of selected request rows, with coefficient terms.",
            "coverage_resource": "Compare selected-request RREF with the old canonical rowspace RREF.",
            "native_prover_resource": "Exact elimination retaining coefficients against original row IDs.",
            "rank_argument": "Each selected uncovered request strictly raises generated linear rank.",
        }

    @classmethod
    def from_marks(cls, reader: dict[str, Any]) -> Any:
        instance = cls.__new__(cls)
        instance.costs = {}
        instance.old_data = deepcopy(reader["old_data"])
        instance.index_sorts = deepcopy(reader["index_sorts"])
        instance.dimension = instance.old_data["dimension"]
        instance.ids = list(instance.old_data["row_index_type"])
        instance.basis = [[rational(value) for value in row] for row in instance.old_data["rref"]]
        instance.old_reduced = rref(instance.basis, instance.dimension)
        return instance

    def normalize_query(self, query: Any) -> dict[str, Any]:
        values = query.get("vector") if isinstance(query, dict) else query
        if not isinstance(values, list) or len(values) != self.dimension:
            raise ValueError("A linear query must give a vector of the declared dimension.")
        return {"vector": vector_text([rational(value) for value in values])}

    def evidence_type(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"kind": "OriginalRowCoefficients", "row_ids": self.ids, "target": goal["vector"]}

    def request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        query = [rational(value) for value in goal["vector"]]
        # Membership reads the already visible rowspace, not original-row
        # coefficients.  Only a separate negative-certificate audit uses A.
        if span_coefficients(self.basis, self.dimension, query, self.old_reduced, self.costs) is not None:
            return {"legal": True}
        matrix, _, pivots, _ = self.old_reduced
        for free in range(self.dimension):
            if free in pivots:
                continue
            witness = [Fraction(0) for _ in range(self.dimension)]
            witness[free] = 1
            for i, pivot in enumerate(pivots):
                witness[pivot] = -matrix[i][free]
            query_value = sum((x * y for x, y in zip(query, witness)), Fraction(0))
            if query_value:
                premise_values = [sum((x * y for x, y in zip(row, witness)), Fraction(0)) for row in self.rows]
                return {"legal": False, "kind": "native_refutation", "reason": "The target is not a consequence of the homogeneous row premises.",
                        "counterexample": {"kind": "linear_countermodel", "assignment": vector_text(witness),
                                           "premise_values": vector_text(premise_values), "query_value": rational_text(query_value),
                                           "verified": not any(premise_values) and query_value != 0}}
        raise AssertionError("Nonmembership did not yield its nullspace countermodel.")

    def reader_request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        coefficients = span_coefficients(self.basis, self.dimension, [rational(x) for x in goal["vector"]], self.old_reduced, self.costs)
        return {"legal": True} if coefficients is not None else {"legal": False, "kind": "outside_old_rowspace", "reason": "The old rowspace does not assert this homogeneous linear consequence."}

    def check_public_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        try:
            coefficients = [rational(x) for x in value["coefficients"]]
            good = value["row_ids"] == self.ids and len(coefficients) == len(self.ids) and len(goal["vector"]) == self.dimension
            return check_result(good, "Source-free coefficient indexing and exact rational typing checked; original row equations are reserved for native audit.")
        except (KeyError, TypeError, ValueError) as error:
            return check_result(False, str(error))

    def coefficient_value(self, coefficients: Sequence[Fraction]) -> dict[str, Any]:
        return {"row_ids": list(self.ids), "coefficients": vector_text(coefficients)}

    def check_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        tick(self.costs, "native_evidence_checks")
        try:
            if not isinstance(value, dict) or value.get("row_ids") != self.ids:
                return check_result(False, "Coefficient positions do not name the original row identities.")
            coefficients = [rational(x) for x in value["coefficients"]]
            if len(coefficients) != len(self.rows):
                return check_result(False, "The coefficient vector has the wrong number of original rows.")
            obtained = combine_rows(coefficients, self.rows, self.dimension)
            desired = [rational(x) for x in goal["vector"]]
            tick(self.costs, "coefficient_check_products", len(self.rows) * self.dimension)
            return check_result(obtained == desired, "Exact original-row combination checked.", obtained=vector_text(obtained), target=goal["vector"])
        except (KeyError, TypeError, ValueError) as error:
            return check_result(False, str(error))

    def old_seeds(self) -> list[dict[str, Any]]:
        if not self.expose:
            return []
        return [{"id": "premise:" + identity, "origin": "old", "goal": {"vector": vector_text(row)},
                 "evidence_type": self.evidence_type({"vector": vector_text(row)}),
                 "value": self.coefficient_value([Fraction(i == j) for j in range(len(self.rows))]),
                 "native_proof": {"method": "visible_original_premise", "row_id": identity}}
                for i, (identity, row) in enumerate(zip(self.ids, self.rows))]

    def prove(self, goal: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        if self.native_reduced is None:
            # Source-row provenance is computed only after the generic design
            # loop has selected a previously uncovered request.
            tick(self.costs, "original_row_provenance_eliminations")
            self.native_reduced = rref(self.rows, self.dimension, self.costs)
        coefficients = span_coefficients(self.rows, self.dimension, [rational(x) for x in goal["vector"]], self.native_reduced, self.costs)
        if coefficients is None:
            raise ValueError("No original-row coefficient witness exists.")
        return self.coefficient_value(coefficients), {"method": "exact_original_row_elimination", "row_operation_trace": self.native_reduced[3],
                                                     "original_row_ids": self.ids, "coefficients": vector_text(coefficients)}

    def apply(self, name: str, params: dict[str, Any], arguments: Sequence[tuple[dict[str, Any], Any]]) -> tuple[dict[str, Any], Any]:
        if name == "zero" and not arguments:
            return {"vector": ["0"] * self.dimension}, self.coefficient_value([Fraction(0)] * len(self.ids))
        if name == "add" and len(arguments) == 2:
            (left, lv), (right, rv) = arguments
            goal = {"vector": vector_text([rational(a) + rational(b) for a, b in zip(left["vector"], right["vector"])])}
            value = self.coefficient_value([rational(a) + rational(b) for a, b in zip(lv["coefficients"], rv["coefficients"])])
            return goal, value
        if name == "scale" and len(arguments) == 1:
            factor = rational(params["scalar"])
            before, value = arguments[0]
            return {"vector": vector_text([factor * rational(a) for a in before["vector"]])}, self.coefficient_value([factor * rational(a) for a in value["coefficients"]])
        raise ValueError(f"Unknown or ill-typed linear constructor {name!r}.")

    def closure(self, entries: Sequence[dict[str, Any]]) -> Any:
        tick(self.costs, "closure_calls")
        return LinearClosure(self, entries)

    def verify_coverage(self, entries: Sequence[dict[str, Any]], certificate: dict[str, Any]) -> bool:
        fresh = LinearClosure(self, entries)
        return certificate == fresh.certificate() and fresh.uncovered() is None


class LinearClosure:
    def __init__(self, policy: LinearPolicy, entries: Sequence[dict[str, Any]]):
        self.policy, self.entries = policy, require_hypotheses(entries)
        self.rows = [[rational(x) for x in entry["goal"]["vector"]] for entry in entries]
        self.reduced = rref(self.rows, policy.dimension, policy.costs)
        self.rank = len(self.reduced[2])

    def coefficients(self, goal: dict[str, Any]) -> list[Fraction] | None:
        return span_coefficients(self.rows, self.policy.dimension, [rational(x) for x in goal["vector"]], self.reduced, self.policy.costs)

    def contains(self, goal: dict[str, Any]) -> bool:
        return self.coefficients(goal) is not None

    def uncovered(self) -> dict[str, Any] | None:
        for row in self.policy.basis:
            goal = {"vector": vector_text(row)}
            if not self.contains(goal):
                return goal
        return None

    def decompose(self, goal: dict[str, Any]) -> dict[str, Any]:
        coefficients = self.coefficients(goal)
        if coefficients is None:
            raise ValueError("The selected evidence claims do not linearly generate the target.")
        terms = []
        for coefficient, entry in zip(coefficients, self.entries):
            if coefficient:
                term = entry_term(entry)
                terms.append(term if coefficient == 1 else op("scale", [term], scalar=rational_text(coefficient)))
        if not terms:
            return op("zero")
        result = terms[0]
        for term in terms[1:]:
            result = op("add", [result, term])
        return result

    def summary(self) -> dict[str, Any]:
        return {"selected_rref": [vector_text(row) for row in self.reduced[0][:self.rank]], "constructor_rank": self.rank}

    def gap_certificate(self, goal: dict[str, Any]) -> dict[str, Any]:
        query = [rational(value) for value in goal["vector"]]
        matrix, _, pivots, _ = self.reduced
        for free in range(self.policy.dimension):
            if free in pivots:
                continue
            functional = [Fraction(0) for _ in range(self.policy.dimension)]
            functional[free] = 1
            for i, pivot in enumerate(pivots):
                functional[pivot] = -matrix[i][free]
            query_value = sum((a * b for a, b in zip(query, functional)), Fraction(0))
            if query_value:
                return {"kind": "selected_request_span_separation", "query": goal,
                        "functional": vector_text(functional), "selected_requests": [entry["goal"] for entry in self.entries],
                        "selected_values": [rational_text(sum((a * b for a, b in zip(row, functional)), Fraction(0))) for row in self.rows],
                        "query_value": rational_text(query_value),
                        "meaning": "This functional vanishes on every selected request but not on the requested row; zero/add/scale cannot generate it."}
        raise ValueError("The requested row is not separated from the selected-request span.")

    def verify_gap(self, goal: dict[str, Any], certificate: dict[str, Any]) -> bool:
        functional = [rational(value) for value in certificate.get("functional", [])]
        if len(functional) != self.policy.dimension:
            return False
        selected_values = [sum((a * b for a, b in zip(row, functional)), Fraction(0)) for row in self.rows]
        query_value = sum((rational(a) * b for a, b in zip(goal["vector"], functional)), Fraction(0))
        return (certificate == self.gap_certificate(goal) and not any(selected_values) and query_value != 0)

    def certificate(self) -> dict[str, Any]:
        return {"kind": "linear_constructor_closure", "selected_requests": [e["goal"] for e in self.entries],
                "selected_rref": [vector_text(row) for row in self.reduced[0][:self.rank]],
                "required_rref": self.policy.old_data["rref"],
                "coverage_statement": "Every target in the old rowspace has an exact zero/add/scale term over the selected requests."}


class ContinuityPolicy:
    name = "continuity_linear"

    def __init__(self, source: dict[str, Any]):
        self.costs: dict[str, int] = {}
        self.slope = rational(source["slope"])
        if self.slope <= 0:
            raise ValueError("This native family requires a strictly positive rational slope.")
        bound = source.get("visible_bound")
        self.bound = None if bound is None else rational(bound)
        if self.bound is not None and (self.bound <= 0 or self.bound < self.slope):
            raise ValueError("The visible bound premise must satisfy M > 0 and M >= slope.")
        self.source = {"slope": rational_text(self.slope), "visible_bound": None if self.bound is None else rational_text(self.bound)}
        self.index_sorts: dict[str, Any] = {}
        self.old_data: dict[str, Any] = {"family": "positive_linear_function", "continuity_at_zero": True, "query_domain": "epsilon > 0"}
        if self.bound is not None:
            self.old_data["visible_bound"] = rational_text(self.bound)
        self.rank_bound = 1
        tick(self.costs, "source_rational_entries_read", 1 + (self.bound is not None))
        self.contract = {
            "query_type": {"kind": "positive_rational_tolerance"},
            "evidence_schema": "A positive rational delta with slope*delta <= epsilon; the real epsilon-delta theorem is proved in the accompanying argument.",
            "constructors": [{"name": "scale", "label": "positive rescaling of tolerance and radius", "params": ["scalar: positive rational"], "arity": 1}],
            "closure_resource": "An empty set produces no positive request; any positive request generates all positive requests by scaling.",
            "coverage_resource": "Check positivity of one available producer and the exact rescaling identity.",
            "native_prover_resource": "Starting at M=1, double until M>=slope; choose delta=epsilon/M and check the numerical bound.",
            "rank_argument": "One discovered positive producer covers every positive tolerance.",
        }

    @classmethod
    def from_marks(cls, reader: dict[str, Any]) -> Any:
        instance = cls.__new__(cls)
        instance.costs = {}
        instance.old_data = deepcopy(reader["old_data"])
        instance.index_sorts = {}
        return instance

    def normalize_query(self, query: Any) -> dict[str, Any]:
        epsilon = rational(query["epsilon"] if isinstance(query, dict) else query)
        if epsilon <= 0:
            raise ValueError("A continuity request must have epsilon > 0.")
        return {"epsilon": rational_text(epsilon)}

    def evidence_type(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"kind": "PositiveModulusWitness", "epsilon": goal["epsilon"], "condition": "delta > 0 and slope*delta <= epsilon"}

    def request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"legal": rational(goal["epsilon"]) > 0}

    def reader_request_status(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"legal": rational(goal["epsilon"]) > 0}

    def check_public_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        try:
            positive = rational(goal["epsilon"]) > 0 and rational(value["delta"]) > 0
            return check_result(positive, "Source-free positive scalar typing checked; the slope inequality is reserved for native audit.")
        except (KeyError, TypeError, ValueError) as error:
            return check_result(False, str(error))

    def check_evidence(self, goal: dict[str, Any], value: Any) -> dict[str, Any]:
        tick(self.costs, "native_evidence_checks")
        try:
            delta, epsilon = rational(value["delta"]), rational(goal["epsilon"])
            product = self.slope * delta
            return check_result(delta > 0 and product <= epsilon, "Exact positivity and slope-radius inequality checked.",
                                delta=rational_text(delta), slope_times_delta=rational_text(product), epsilon=rational_text(epsilon))
        except (KeyError, TypeError, ValueError) as error:
            return check_result(False, str(error))

    def old_seeds(self) -> list[dict[str, Any]]:
        if self.bound is None:
            return []
        goal = {"epsilon": "1"}
        return [{"id": "old_unit", "origin": "old", "goal": goal, "evidence_type": self.evidence_type(goal),
                 "value": {"delta": rational_text(1 / self.bound)},
                 "native_proof": {"method": "visible_uniform_bound", "bound": rational_text(self.bound), "rule": "slope <= M and delta = 1/M imply slope*delta <= 1"}}]

    def prove(self, goal: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
        epsilon = rational(goal["epsilon"])
        bound, doublings = Fraction(1), 0
        while True:
            tick(self.costs, "dyadic_bound_comparisons")
            if bound >= self.slope:
                break
            bound *= 2
            doublings += 1
            tick(self.costs, "dyadic_bound_doublings")
        delta = epsilon / bound
        return {"delta": rational_text(delta)}, {"method": "checked_dyadic_bound_search", "calculation": "epsilon/M",
                                               "slope": rational_text(self.slope), "dyadic_upper_bound": rational_text(bound),
                                               "doublings": doublings, "epsilon": rational_text(epsilon), "delta": rational_text(delta)}

    def apply(self, name: str, params: dict[str, Any], arguments: Sequence[tuple[dict[str, Any], Any]]) -> tuple[dict[str, Any], Any]:
        if name != "scale" or len(arguments) != 1:
            raise ValueError("The continuity policy only supplies positive rescaling.")
        factor = rational(params["scalar"])
        if factor <= 0:
            raise ValueError("A continuity scaling factor must be strictly positive.")
        before, value = arguments[0]
        return {"epsilon": rational_text(factor * rational(before["epsilon"]))}, {"delta": rational_text(factor * rational(value["delta"]))}

    def closure(self, entries: Sequence[dict[str, Any]]) -> Any:
        tick(self.costs, "closure_calls")
        return ContinuityClosure(self, entries)

    def verify_coverage(self, entries: Sequence[dict[str, Any]], certificate: dict[str, Any]) -> bool:
        fresh = ContinuityClosure(self, entries)
        return certificate == fresh.certificate() and fresh.uncovered() is None


class ContinuityClosure:
    def __init__(self, policy: ContinuityPolicy, entries: Sequence[dict[str, Any]]):
        self.policy, self.entries = policy, require_hypotheses(entries)
        if any(rational(entry["goal"]["epsilon"]) <= 0 for entry in entries):
            raise ValueError("An available continuity producer has a nonpositive tolerance.")
        self.rank = int(bool(entries))

    def contains(self, goal: dict[str, Any]) -> bool:
        return bool(self.entries) and rational(goal["epsilon"]) > 0

    def uncovered(self) -> dict[str, Any] | None:
        return None if self.entries else {"epsilon": "1"}

    def decompose(self, goal: dict[str, Any]) -> dict[str, Any]:
        if not self.entries:
            raise ValueError("No positive-tolerance producer is available.")
        first = self.entries[0]
        factor = rational(goal["epsilon"]) / rational(first["goal"]["epsilon"])
        term = entry_term(first)
        return term if factor == 1 else op("scale", [term], scalar=rational_text(factor))

    def summary(self) -> dict[str, Any]:
        return {"positive_requests_covered": bool(self.entries), "constructor_rank": self.rank}

    def gap_certificate(self, goal: dict[str, Any]) -> dict[str, Any]:
        return {"kind": "empty_positive_producer_set", "query": goal, "available_producer_count": len(self.entries),
                "constructor_arity": 1, "nullary_producers": 0,
                "meaning": "Positive scaling requires an existing positive producer; it creates none from an empty set."}

    def verify_gap(self, goal: dict[str, Any], certificate: dict[str, Any]) -> bool:
        return certificate == self.gap_certificate(goal) and not self.entries and rational(goal["epsilon"]) > 0

    def certificate(self) -> dict[str, Any]:
        return {"kind": "positive_scaling_closure", "producer_goals": [e["goal"] for e in self.entries],
                "coverage_statement": "For any epsilon>0, scale an available epsilon0>0 witness by epsilon/epsilon0.",
                "all_positive_requests_covered": bool(self.entries)}


POLICIES = {policy.name: policy for policy in (ForestPolicy, LinearPolicy, ContinuityPolicy)}


def make_policy(name: str, source: dict[str, Any]) -> Any:
    try:
        constructor = POLICIES[name]
    except KeyError as error:
        raise ValueError(f"Unknown native policy {name!r}; choose one of {sorted(POLICIES)}.") from error
    return constructor(source)


def make_reader_policy(reader: dict[str, Any]) -> Any:
    """Instantiate only public type/old-mark data; no original source is passed."""
    if reader.get("schema") != "evidence-reader-v1":
        raise ValueError("Unknown source-free reader schema.")
    if "source" in reader:
        raise ValueError("A source-free reader must not carry an original source.")
    try:
        constructor = POLICIES[reader["policy"]]
    except KeyError as error:
        raise ValueError("Unknown native policy in the public reader.") from error
    return constructor.from_marks(reader)


def compile_interface(specification: dict[str, Any]) -> dict[str, Any]:
    """The common design loop: no policy names or source-specific tests occur here."""
    policy = make_policy(specification["policy"], specification["source"])
    claim_policy = make_reader_policy({"schema": "evidence-reader-v1", "policy": policy.name,
                                      "old_data": policy.old_data, "index_sorts": policy.index_sorts})
    seeds = policy.old_seeds()
    slots: list[dict[str, Any]] = []
    for seed in seeds:
        checked = policy.check_evidence(seed["goal"], seed["value"])
        if not checked["accepted"]:
            raise ValueError("An allegedly old-supported evidence seed failed its native check.")
        seed["native_check"] = checked
    entries = list(seeds)
    closure = claim_policy.closure(hypothetical_entries(entries))
    trace = []
    while True:
        demand = closure.uncovered()
        event: dict[str, Any] = {"iteration": len(slots), "available_evidence_ids": [e["id"] for e in entries],
                                 "covered": closure.summary(), "uncovered": demand}
        if demand is None:
            certificate = closure.certificate()
            if not claim_policy.verify_coverage(hypothetical_entries(entries), certificate):
                raise AssertionError("The native constructor-closure certificate failed verification.")
            event["decision"] = "coverage_complete"
            trace.append(event)
            break
        if closure.contains(demand):
            raise AssertionError("The closure service returned a request it already covers.")
        status = claim_policy.reader_request_status(demand)
        if not status["legal"]:
            raise AssertionError("The closure service returned a request outside its legal scope.")
        if len(slots) >= policy.rank_bound:
            raise AssertionError("The declared finite generation bound was exceeded.")
        gap = closure.gap_certificate(demand)
        if not closure.verify_gap(demand, gap):
            raise AssertionError("The constructor-gap certificate failed checking.")
        inferred = claim_policy.evidence_type(demand)
        event.update({"decision": "request_native_evidence", "inferred_slot_type": inferred,
                      "gap_certificate": gap, "gap_verified": True})
        tick(policy.costs, "native_lift_calls")
        value, proof = policy.prove(demand)
        checked = policy.check_evidence(demand, value)
        if not checked["accepted"]:
            raise AssertionError("The native evidence producer returned an invalid witness.")
        slot = {"id": "w" + str(len(slots)), "origin": "new", "goal": demand, "evidence_type": inferred,
                "value": value, "native_proof": proof, "native_check": checked}
        slots.append(slot)
        entries.append(slot)
        new_closure = claim_policy.closure(hypothetical_entries(entries))
        if new_closure.rank <= closure.rank:
            raise AssertionError("The uncovered request did not strictly increase constructor rank.")
        trace.append(event)
        closure = new_closure
    combined_costs = dict(policy.costs)
    for name, value in claim_policy.costs.items():
        tick(combined_costs, name, value)
    result = {
        "schema": SCHEMA, "policy": policy.name, "source": policy.source, "old_data": policy.old_data, "index_sorts": policy.index_sorts,
        "policy_contract": policy.contract, "constructors": policy.contract["constructors"],
        "seeds": seeds, "slots": slots, "selection_trace": trace, "coverage": certificate,
        "coverage_verified": True, "rank_bound": policy.rank_bound,
        "generated_interface_type": {"kind": "DependentEvidenceProduct", "fields": [{"id": slot["id"], "type": slot["evidence_type"]} for slot in slots]},
        "status": "constructor-complete relative to the stated available old evidence",
        "information_minimal": False,
        "uncovered_semantics": "Not constructor-generated from currently available evidence; this is neither a native refutation nor, by itself, a proof that the full old-reading fibre lacks a common witness.",
        "reader_rule": "Decompose a fresh query using native claim constructors; replace available leaves by their checked evidence; apply the corresponding native evidence constructors.",
        "no_new_mark": not slots, "costs": dict(sorted(combined_costs.items())),
        "selection_has_source_access": False, "selection_receives_evidence_values": False,
    }
    return result


def export_reader(bundle: dict[str, Any]) -> dict[str, Any]:
    """Keep only marks, proof values, public index types, and constructor laws.

    Native input data and native producer traces are deliberately absent.  When
    original premises were explicitly chosen as old visible marks, those marks
    remain in old_data; that is the declared no-new-mark control.
    """
    fields = ("id", "origin", "goal", "evidence_type", "value")
    return {
        "schema": "evidence-reader-v1", "policy": bundle["policy"],
        "old_data": deepcopy(bundle["old_data"]), "index_sorts": deepcopy(bundle["index_sorts"]),
        "constructors": deepcopy(bundle["constructors"]),
        "seeds": [{key: deepcopy(entry[key]) for key in fields} for entry in bundle["seeds"]],
        "slots": [{key: deepcopy(entry[key]) for key in fields} for entry in bundle["slots"]],
        "coverage": deepcopy(bundle["coverage"]), "rank_bound": bundle["rank_bound"],
        "generated_interface_type": deepcopy(bundle["generated_interface_type"]),
        "status": bundle["status"], "information_minimal": False,
    }


class RejectedEvidence(ValueError):
    def __init__(self, message: str, record: dict[str, Any]):
        super().__init__(message)
        self.record = record


def evaluate_term(
    policy: Any, term: dict[str, Any], entries: Sequence[dict[str, Any]],
    trace: list[dict[str, Any]] | None = None,
    audit: bool = True,
) -> tuple[dict[str, Any], Any, list[dict[str, Any]]]:
    """Generic typed evidence evaluation; all native content is policy-supplied."""
    trace = [] if trace is None else trace
    by_name = {(e["origin"], e["id"]): e for e in entries}
    cache: dict[str, tuple[dict[str, Any], Any]] = {}

    def visit(node: dict[str, Any]) -> tuple[dict[str, Any], Any]:
        key = canonical(node)
        if key in cache:
            return cache[key]
        if "slot" in node or "seed" in node:
            field = "slot" if "slot" in node else "seed"
            origin = "new" if field == "slot" else "old"
            entry = by_name.get((origin, node[field]))
            if entry is None:
                raise ValueError("The term refers to an unknown evidence leaf.")
            goal, value = entry["goal"], deepcopy(entry["value"])
            label = field + ":" + str(node[field])
        else:
            arguments = [visit(argument) for argument in node.get("args", [])]
            goal, value = policy.apply(node["op"], node.get("params", {}), arguments)
            label = node["op"]
            tick(policy.costs, "evaluated_constructor_nodes")
        typed = policy.check_public_evidence(goal, value)
        checked = policy.check_evidence(goal, value) if audit else None
        record = {"node": len(trace), "label": label, "term": node, "goal": goal,
                  "evidence_type": policy.evidence_type(goal), "value": value,
                  "constructor_checked": typed["accepted"], "constructor_check": typed,
                  "accepted": checked["accepted"] if checked is not None else None,
                  "native_check": checked, "native_audit_performed": audit}
        trace.append(record)
        if not typed["accepted"]:
            raise RejectedEvidence("Source-free constructor typing rejected " + label + ".", record)
        if checked is not None and not checked["accepted"]:
            raise RejectedEvidence("Native evidence check rejected " + label + ".", record)
        cache[key] = (goal, value)
        return goal, value

    goal, value = visit(term)
    return goal, value, trace


def read_from_marks(reader: dict[str, Any], query: Any) -> dict[str, Any]:
    """Produce native evidence without any source, prover, or native audit access.

    This function can be run from the exported reader after the entire original
    source and every compilation trace have been deleted.  Its result separates
    construction from the subsequent independent native acceptance check.
    """
    policy = make_reader_policy(reader)
    goal = policy.normalize_query(query)
    status = policy.reader_request_status(goal)
    base: dict[str, Any] = {"schema": "source-free-read-v1", "policy": policy.name, "query": goal,
                            "legal": status["legal"], "accepted": None, "native_source_access": False,
                            "native_audit_performed": False}
    if not status["legal"]:
        return {**base, "produced": False, "status": status["kind"], "reason": status["reason"],
                "term": None, "evidence": None, "evaluation_trace": [], "costs": dict(sorted(policy.costs.items()))}
    entries = reader["seeds"] + reader["slots"]
    closure = policy.closure(hypothetical_entries(entries))
    if not closure.contains(goal):
        return {**base, "produced": False, "status": "uncovered_request",
                "reason": "The visible evidence claims do not constructor-generate the request.",
                "term": None, "evidence": None, "evaluation_trace": [], "costs": dict(sorted(policy.costs.items()))}
    term = closure.decompose(goal)
    trace: list[dict[str, Any]] = []
    try:
        obtained, evidence, trace = evaluate_term(policy, term, entries, trace, audit=False)
        if obtained != goal:
            raise ValueError("The constructor decomposition denotes a different requested claim.")
        return {**base, "produced": True, "status": "evidence_constructed_without_source", "term": term,
                "evidence": evidence, "evaluation_trace": trace, "pending_native_audit": True,
                "costs": dict(sorted(policy.costs.items()))}
    except RejectedEvidence as error:
        return {**base, "produced": False, "status": "public_evidence_ill_typed", "reason": str(error),
                "term": term, "evidence": None, "failed_obligation": error.record, "evaluation_trace": trace,
                "costs": dict(sorted(policy.costs.items()))}


def audit_evidence(source_specification: dict[str, Any], produced: dict[str, Any]) -> dict[str, Any]:
    """Audit an already produced value against original native premises.

    No native evidence producer is invoked.  Native refutations are returned
    only when the policy supplies a checked countermodel/cut.
    """
    policy = make_policy(source_specification["policy"], source_specification["source"])
    if policy.name != produced["policy"]:
        raise ValueError("An evidence value cannot be audited under a different native policy.")
    goal = policy.normalize_query(produced["query"])
    status = policy.request_status(goal)
    if not status["legal"]:
        return {"accepted": False, "status": status["kind"], "reason": status["reason"],
                "counterexample": status.get("counterexample"), "checks": [], "costs": dict(sorted(policy.costs.items()))}
    if not produced.get("produced"):
        return {"accepted": False, "status": produced["status"], "reason": "No candidate native evidence was produced.",
                "checks": [], "costs": dict(sorted(policy.costs.items()))}
    checks = []
    for record in produced["evaluation_trace"]:
        checked = policy.check_evidence(record["goal"], record["value"])
        checks.append({"node": record["node"], "goal": record["goal"], "native_check": checked})
    final = policy.check_evidence(goal, produced["evidence"])
    accepted = final["accepted"] and all(check["native_check"]["accepted"] for check in checks)
    failure = next((check for check in checks if not check["native_check"]["accepted"]), None)
    return {"accepted": accepted, "status": "native_evidence_accepted" if accepted else "stored_evidence_invalid_for_source",
            "native_check": final, "checks": checks, "failed_obligation": failure,
            "costs": dict(sorted(policy.costs.items()))}


def verify_interface(bundle: dict[str, Any]) -> dict[str, Any]:
    """Recheck all stored native witnesses and constructor coverage from source data."""
    if bundle.get("schema") != SCHEMA:
        raise ValueError("Unknown interface schema.")
    policy = make_policy(bundle["policy"], bundle["source"])
    failures = []
    if bundle.get("old_data") != policy.old_data:
        failures.append("The exported old data disagrees with its native source.")
    if bundle.get("index_sorts") != policy.index_sorts:
        failures.append("The public index types disagree with the original native IDs.")
    entries = bundle.get("seeds", []) + bundle.get("slots", [])
    names = [(entry.get("origin"), entry.get("id")) for entry in entries]
    if len(set(names)) != len(names):
        failures.append("Evidence leaf IDs are not distinct within their namespace.")
    if any(e.get("origin") != "old" for e in bundle.get("seeds", [])) or any(e.get("origin") != "new" for e in bundle.get("slots", [])):
        failures.append("Evidence seeds and generated slots have incorrect origins.")
    for entry in entries:
        checked = policy.check_evidence(entry["goal"], entry["value"])
        if not checked["accepted"]:
            failures.append("Invalid native witness " + entry["id"])
        if entry.get("evidence_type") != policy.evidence_type(entry["goal"]):
            failures.append("Incorrect inferred evidence type for " + entry["id"])
    expected_old = policy.old_seeds()
    if [{k: e[k] for k in ("id", "origin", "goal", "value")} for e in bundle.get("seeds", [])] != [{k: e[k] for k in ("id", "origin", "goal", "value")} for e in expected_old]:
        failures.append("The certificate changed which evidence was originally visible.")
    public = make_reader_policy(export_reader(bundle))
    if not public.verify_coverage(hypothetical_entries(entries), bundle.get("coverage", {})):
        failures.append("Constructor coverage failed verification.")
    selected = list(bundle.get("seeds", []))
    selection_trace = bundle.get("selection_trace", [])
    if len(selection_trace) != len(bundle.get("slots", [])) + 1:
        failures.append("The selection trace has the wrong length.")
    for i, slot in enumerate(bundle.get("slots", [])):
        closure = public.closure(hypothetical_entries(selected))
        event = selection_trace[i] if i < len(selection_trace) else {}
        if closure.uncovered() != slot["goal"] or event.get("uncovered") != slot["goal"]:
            failures.append("The selection trace did not choose the constructor service's uncovered request.")
        try:
            if not closure.verify_gap(slot["goal"], event.get("gap_certificate", {})):
                failures.append("A selected request lacks a valid constructor-gap certificate.")
        except (ValueError, KeyError, TypeError):
            failures.append("A constructor-gap certificate is malformed.")
        selected.append(slot)
    if public.closure(hypothetical_entries(selected)).uncovered() is not None:
        failures.append("The selected requests do not reach constructor coverage.")
    expected_type = {"kind": "DependentEvidenceProduct", "fields": [{"id": e["id"], "type": policy.evidence_type(e["goal"])} for e in bundle.get("slots", [])]}
    if bundle.get("generated_interface_type") != expected_type:
        failures.append("The inferred interface type does not match the generated slots.")
    return {"accepted": not failures, "failures": failures, "stored_evidence_checked": len(entries),
            "coverage_checked": True, "selection_and_gap_certificates_checked": True}


def read_interface(bundle: dict[str, Any], query: Any, source_override: dict[str, Any] | None = None) -> dict[str, Any]:
    """Construct from exported public marks first, then audit independently."""
    reader = export_reader(bundle)
    produced = read_from_marks(reader, query)
    source = bundle["source"] if source_override is None else source_override
    audited = audit_evidence({"policy": bundle["policy"], "source": source}, produced)
    original_policy = make_policy(bundle["policy"], source)
    return {"schema": "evidence-read-v1", "policy": bundle["policy"], "query": produced["query"],
            "legal": audited["status"] not in ("native_refutation", "outside_declared_use"),
            "old_mark_unchanged": original_policy.old_data == bundle["old_data"],
            "source_changed": original_policy.source != bundle["source"],
            "accepted": audited["accepted"], "status": audited["status"],
            "term": produced["term"], "evidence": produced["evidence"], "evaluation_trace": produced["evaluation_trace"],
            "native_check": audited.get("native_check"), "failed_obligation": audited.get("failed_obligation"),
            "counterexample": audited.get("counterexample"), "reader_result": produced, "audit": audited,
            "costs": {"reader": produced["costs"], "audit": audited["costs"]}}
