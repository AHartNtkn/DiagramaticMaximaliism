#!/usr/bin/env python3
"""Exact Boolean join-tree engine, Python standard library only.

Rows are sets, with columns normalized to variable-name order. Names choose no
mathematical role. A commitment is tested only at its first supplied bag; the
running-intersection property transports it to every other bag using the name.

Messages record JOINT separator assignments. Bit position j in an assignment
index belongs to separator[j], so index 1 on separator (a,b) means a=1,b=0.
An empty separator has one assignment, the empty string, indexed by zero.

Counters count explicit source-table bit reads and cached Boolean/integer mark
reads, not wall time, Python allocations, identifier comparisons, or dictionary
implementation steps. Every edited/rebuilt message, changed row-support count,
changed local-row mark, and commitment record is counted separately. The
affected_records counter counts distinct changed records, not just visits.
Loading and discovery have separate counters. storage() reports an ideal packed
encoding of logical values and identifier/index payloads, NOT Python heap use.

All tree traversals are iterative. With arity <=4, initial DP uses O(n) bit/mark
inspections and stored logical bits; an edit uses O(n) worst-case inspections,
and unchanged messages away from its propagation frontier are reused.
"""
from __future__ import annotations

import itertools
from collections import deque
from dataclasses import dataclass
from typing import Any


def _width(count: int) -> int:
    return max(0, count - 1).bit_length()


def _bits_string(index: int, width: int) -> str:
    return "".join(str((index >> j) & 1) for j in range(width))


def _index(bits: str) -> int:
    return sum(int(bit) << j for j, bit in enumerate(bits))


@dataclass(frozen=True)
class Bag:
    id: str
    variables: tuple[str, ...]
    rows: tuple[tuple[int, ...], ...]

    @property
    def vars(self):
        return self.variables


class Instance:
    """Validated nonempty tree. Empty allowed-tuple tables remain valid input."""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Instance":
        if not isinstance(data, dict) or not isinstance(data.get("nodes"), list) or not data["nodes"]:
            raise ValueError("nodes must be a nonempty list")
        if not isinstance(data.get("edges"), list):
            raise ValueError("edges must be a list")
        self = cls()
        self.nodes: dict[str, Bag] = {}
        members: dict[str, list[str]] = {}
        input_bits = input_rows = 0
        for raw in data["nodes"]:
            if not isinstance(raw, dict):
                raise ValueError("each node must be a dictionary")
            name, variables, source_rows = raw.get("id"), raw.get("vars"), raw.get("rows")
            if not isinstance(name, str) or name in self.nodes:
                raise ValueError("node identifiers must be distinct strings")
            if (not isinstance(variables, list) or not 1 <= len(variables) <= 4
                    or not all(isinstance(v, str) for v in variables) or len(set(variables)) != len(variables)):
                raise ValueError("each node must name one to four distinct string variables")
            if not isinstance(source_rows, list):
                raise ValueError("rows must be a list of bitstrings")
            normalized_vars = tuple(sorted(variables))
            positions = [variables.index(v) for v in normalized_vars]
            rows = set()
            for row in source_rows:
                if not isinstance(row, str) or len(row) != len(variables) or any(b not in "01" for b in row):
                    raise ValueError("each row must be a bitstring of exactly the node arity")
                input_bits += len(row)
                input_rows += 1
                rows.add(tuple(int(row[j]) for j in positions))
            self.nodes[name] = Bag(name, normalized_vars, tuple(sorted(rows)))
            for v in normalized_vars:
                members.setdefault(v, []).append(name)
        adjacency = {u: [] for u in self.nodes}
        edges = []
        edge_set = set()
        for edge in data["edges"]:
            if (not isinstance(edge, (list, tuple)) or len(edge) != 2
                    or not all(isinstance(u, str) and u in self.nodes for u in edge)):
                raise ValueError("each edge must name two existing nodes")
            u, v = edge
            key = frozenset((u, v))
            if u == v or key in edge_set:
                raise ValueError("edges may not repeat or join a node to itself")
            edge_set.add(key)
            edges.append((u, v))
            adjacency[u].append(v)
            adjacency[v].append(u)
        if len(edges) != len(self.nodes) - 1:
            raise ValueError("edges must form a tree")
        self.root = next(iter(self.nodes))
        seen, stack = set(), [self.root]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            stack.extend(v for v in adjacency[u] if v not in seen)
        if len(seen) != len(self.nodes):
            raise ValueError("edges must form a connected tree")
        variable_edges = dict.fromkeys(members, 0)
        self.separators = {}
        for u, v in edges:
            separator = tuple(sorted(set(self.nodes[u].variables).intersection(self.nodes[v].variables)))
            self.separators[u, v] = self.separators[v, u] = separator
            for name in separator:
                variable_edges[name] += 1
        if any(variable_edges[v] != len(nodes) - 1 for v, nodes in members.items()):
            raise ValueError("bags naming each variable must form a connected subtree")
        self.adjacency = {u: tuple(vs) for u, vs in adjacency.items()}
        self.edges = tuple(edges)
        self.variables = tuple(members)
        self.members = {v: tuple(nodes) for v, nodes in members.items()}
        self.owner = {v: nodes[0] for v, nodes in members.items()}
        self.owned = {u: tuple(v for v in bag.variables if self.owner[v] == u) for u, bag in self.nodes.items()}
        self.load_stats = {"input_table_bit_inspections": input_bits, "input_row_records": input_rows,
                           "normalized_row_records": sum(len(b.rows) for b in self.nodes.values()),
                           "node_records": len(self.nodes), "edge_records": len(edges),
                           "variable_incidence_records": sum(len(b.variables) for b in self.nodes.values())}
        return self

    def to_dict(self):
        return {"nodes": [{"id": b.id, "vars": list(b.variables),
                            "rows": ["".join(map(str, r)) for r in b.rows]} for b in self.nodes.values()],
                "edges": [list(e) for e in self.edges]}


def discover(instance: Instance) -> dict[str, Any]:
    """Enumerate all valid nonempty affine equations and all a<=b implications.

    Empty tables receive an explicit empty flag, without vacuous feature claims.
    The implication family includes the independently derived fixed-bit clauses.
    exact_combined concerns the conjunction of both discovered families.
    """
    table_reads = mark_reads = candidate_tests = 0
    result = {}
    for u, bag in instance.nodes.items():
        variables, rows = bag.variables, bag.rows
        k = len(variables)
        affine, implications, fixed = [], [], []
        if rows:
            for mask in range(1, 1 << k):
                indices = [j for j in range(k) if mask >> j & 1]
                values = set()
                for row in rows:
                    parity = 0
                    for j in indices:
                        table_reads += 1
                        parity ^= row[j]
                    values.add(parity)
                if len(values) == 1:
                    affine.append({"variables": [variables[j] for j in indices], "rhs": next(iter(values))})
            for a in range(k):
                values = set()
                for row in rows:
                    table_reads += 1
                    values.add(row[a])
                if len(values) == 1:
                    fixed.append({"variable": variables[a], "value": next(iter(values))})
                for b in range(k):
                    if a == b:
                        continue
                    valid = True
                    for row in rows:
                        table_reads += 2
                        if row[a] > row[b]:
                            valid = False
                    if valid:
                        implications.append({"antecedent": variables[a], "consequent": variables[b]})
        affine_models, implication_models, combined_models = set(), set(), set()
        positions = {v: j for j, v in enumerate(variables)}
        for row in itertools.product((0, 1), repeat=k):
            candidate_tests += 1
            affine_ok = True
            for equation in affine:
                parity = 0
                for v in equation["variables"]:
                    mark_reads += 1
                    parity ^= row[positions[v]]
                mark_reads += 1
                affine_ok &= parity == equation["rhs"]
            implication_ok = True
            for item in implications:
                mark_reads += 2
                implication_ok &= row[positions[item["antecedent"]]] <= row[positions[item["consequent"]]]
            for item in fixed:
                mark_reads += 2
                implication_ok &= row[positions[item["variable"]]] == item["value"]
            if affine_ok:
                affine_models.add(row)
            if implication_ok:
                implication_models.add(row)
            if affine_ok and implication_ok:
                combined_models.add(row)
        actual = set(rows)
        result[u] = {"source_node": u, "row_count": len(rows), "empty": not rows,
                     "affine": affine, "implications": implications, "fixed": fixed,
                     "exact_affine": bool(rows) and affine_models == actual,
                     "exact_implications_with_fixed": bool(rows) and implication_models == actual,
                     "exact_combined": bool(rows) and combined_models == actual}
    return {"nodes": result, "stats": {"table_bit_inspections": table_reads,
                                        "mark_inspections": mark_reads, "candidate_assignment_records": candidate_tests},
            "semantics": "Each affine equation XORs its named variables. Each implication means antecedent<=consequent. Fixed bits participate in implication exactness. Empty tables are explicit contradictions."}


def verify_metadata(instance: Instance, metadata: dict[str, Any]) -> bool:
    """Re-enumerate source truth sets, including completeness of reported forms."""
    try:
        if set(metadata["nodes"]) != set(instance.nodes):
            return False
        for u, bag in instance.nodes.items():
            data, variables, rows = metadata["nodes"][u], bag.variables, set(bag.rows)
            if data["source_node"] != u or data["row_count"] != len(rows) or data["empty"] != (not rows):
                return False
            valid_equations = set()
            valid_implications = set()
            valid_fixed = set()
            if rows:
                for mask in range(1, 1 << len(variables)):
                    indices = tuple(j for j in range(len(variables)) if mask >> j & 1)
                    for rhs in (0, 1):
                        if all(sum(row[j] for j in indices) % 2 == rhs for row in rows):
                            valid_equations.add((tuple(variables[j] for j in indices), rhs))
                for a, name in enumerate(variables):
                    for bit in (0, 1):
                        if all(row[a] == bit for row in rows):
                            valid_fixed.add((name, bit))
                    for b, other in enumerate(variables):
                        if a != b and all(not row[a] or row[b] for row in rows):
                            valid_implications.add((name, other))
            equations = [(tuple(x["variables"]), x["rhs"]) for x in data["affine"]]
            implications = [(x["antecedent"], x["consequent"]) for x in data["implications"]]
            fixed = [(x["variable"], x["value"]) for x in data["fixed"]]
            if (set(equations) != valid_equations or len(equations) != len(valid_equations)
                    or set(implications) != valid_implications or len(implications) != len(valid_implications)
                    or set(fixed) != valid_fixed or len(fixed) != len(valid_fixed)):
                return False
            affine_models, implication_models = set(), set()
            for bits in itertools.product((0, 1), repeat=len(variables)):
                assignment = dict(zip(variables, bits))
                if all(sum(assignment[v] for v in vs) % 2 == rhs for vs, rhs in equations):
                    affine_models.add(bits)
                if all(assignment[a] <= assignment[b] for a, b in implications) and all(assignment[v] == bit for v, bit in fixed):
                    implication_models.add(bits)
            if data["exact_affine"] != (bool(rows) and rows == affine_models):
                return False
            if data["exact_implications_with_fixed"] != (bool(rows) and rows == implication_models):
                return False
            if data["exact_combined"] != (bool(rows) and rows == affine_models & implication_models):
                return False
        return True
    except (KeyError, TypeError, ValueError):
        return False


@dataclass(frozen=True)
class Message:
    mask: int
    witnesses: dict[int, int]


class Solver:
    def __init__(self, instance: Instance, commitments: dict[str, int] | None = None):
        """Apply a complete initial commitment map before the two DP passes.

        Copying/validating c commitments costs O(c). Each row checks at most
        four owned variables, so initializing with commitments remains O(n)
        source-bit/mark work; it does not perform c incremental propagations.
        """
        self.instance = instance
        if commitments is not None and not isinstance(commitments, dict):
            raise ValueError("initial commitments must be a dictionary")
        self.commitments: dict[str, int] = dict(commitments) if commitments is not None else {}
        for var, bit in self.commitments.items():
            if var not in instance.owner:
                raise KeyError(var)
            if type(bit) is not int or bit not in (0, 1):
                raise ValueError("each initial commitment must be 0 or 1")
        self.metadata = discover(instance)
        self.preprocessing_stats = self.metadata["stats"].copy()
        self.positions = {u: {v: j for j, v in enumerate(b.variables)} for u, b in instance.nodes.items()}
        self.messages: dict[tuple[str, str], Message] = {}
        self.projections: dict[tuple[str, str], tuple[int, ...]] = {}
        self.local: dict[str, list[bool]] = {}
        self.failures: dict[str, list[int]] = {}
        self._begin("initial_dp")
        for var in self.commitments:
            self._touch("commitment", var)
        for u, bag in instance.nodes.items():
            self.local[u] = []
            self.failures[u] = [len(instance.adjacency[u])] * len(bag.rows)
            for i, row in enumerate(bag.rows):
                valid = True
                for var in instance.owned[u]:
                    self.stats["mark_inspections"] += 1
                    if var in self.commitments:
                        self.stats["table_bit_inspections"] += 1
                        valid &= row[self.positions[u][var]] == self.commitments[var]
                self.local[u].append(valid)
                self._touch("local", (u, i))
                self._touch("failure", (u, i))
            for v in instance.adjacency[u]:
                self.messages[u, v] = Message(0, {})
                positions = [self.positions[u][name] for name in instance.separators[u, v]]
                projection = []
                for i, row in enumerate(bag.rows):
                    self.stats["table_bit_inspections"] += len(positions)
                    projection.append(sum(row[j] << bit for bit, j in enumerate(positions)))
                    self._touch("projection", (u, v, i))
                self.projections[u, v] = tuple(projection)
        parent, order = {instance.root: None}, [instance.root]
        for u in order:
            for v in instance.adjacency[u]:
                if v != parent[u]:
                    parent[v] = u
                    order.append(v)
        for u in reversed(order[1:]):
            self._rebuild(u, parent[u])
        for u in order:
            for v in instance.adjacency[u]:
                if parent.get(v) == u:
                    self._rebuild(u, v)
        self._finish()
        self.initial_stats = self.stats.copy()
        self.last_update_stats = {}
        self.last_query_stats = {}

    def _begin(self, operation):
        self.stats = {"operation": operation, "table_bit_inspections": 0, "mark_inspections": 0,
                      "message_recomputations": 0, "changed_message_records": 0,
                      "changed_failure_records": 0, "changed_local_records": 0,
                      "changed_commitment_records": 0, "affected_records": 0}
        self._affected = set()

    def _touch(self, kind, key):
        record = (kind, key)
        if record not in self._affected:
            self._affected.add(record)
            field = {"message": "changed_message_records", "failure": "changed_failure_records",
                     "local": "changed_local_records", "commitment": "changed_commitment_records"}.get(kind)
            if field:
                self.stats[field] += 1

    def _finish(self):
        self.stats["affected_records"] = len(self._affected)

    def _rebuild(self, u, v):
        """Use one row-failure count to exclude exactly neighbor v, in O(rows)."""
        self.stats["message_recomputations"] += 1
        old = self.messages[u, v]
        opposite = self.messages[v, u].mask
        witnesses = {}
        for i in range(len(self.instance.nodes[u].rows)):
            self.stats["mark_inspections"] += 4
            projection = self.projections[u, v][i]
            missing_opposite = 1 - ((opposite >> projection) & 1)
            if self.local[u][i] and self.failures[u][i] == missing_opposite:
                self.stats["mark_inspections"] += 1
                witnesses.setdefault(projection, i)
        mask = sum(1 << value for value in witnesses)
        self.stats["mark_inspections"] += 1 + len(old.witnesses) + len(witnesses)
        if mask == old.mask and witnesses == old.witnesses:
            return False
        self.messages[u, v] = Message(mask, witnesses)
        self._touch("message", (u, v))
        changed_mask = mask != old.mask
        if changed_mask:
            for i, projection in enumerate(self.projections[v, u]):
                self.stats["mark_inspections"] += 3
                before, after = (old.mask >> projection) & 1, (mask >> projection) & 1
                if before != after:
                    self.stats["mark_inspections"] += 1
                    self.failures[v][i] += before - after
                    self._touch("failure", (v, i))
        return changed_mask

    def set_commitment(self, var: str, bit: int | None):
        if var not in self.instance.owner:
            raise KeyError(var)
        if bit is not None and (type(bit) is not int or bit not in (0, 1)):
            raise ValueError("a commitment is 0, 1, or None")
        self._begin("set_commitment")
        self.stats["mark_inspections"] += 1
        if self.commitments.get(var) == bit:
            self._finish()
            self.last_update_stats = self.stats.copy()
            return self.last_update_stats
        if bit is None:
            del self.commitments[var]
        else:
            self.commitments[var] = bit
        self._touch("commitment", var)
        owner = self.instance.owner[var]
        any_changed = False
        for i, row in enumerate(self.instance.nodes[owner].rows):
            valid = True
            for name in self.instance.owned[owner]:
                self.stats["mark_inspections"] += 1
                if name in self.commitments:
                    self.stats["table_bit_inspections"] += 1
                    valid &= row[self.positions[owner][name]] == self.commitments[name]
            self.stats["mark_inspections"] += 1
            if valid != self.local[owner][i]:
                self.local[owner][i] = valid
                self._touch("local", (owner, i))
                any_changed = True
        queue = deque([(owner, None)]) if any_changed else deque()
        while queue:
            u, previous = queue.popleft()
            for v in self.instance.adjacency[u]:
                if v != previous and self._rebuild(u, v):
                    queue.append((v, u))
        self._finish()
        self.last_update_stats = self.stats.copy()
        return self.last_update_stats

    def _viable_rows(self, u):
        for i in range(len(self.instance.nodes[u].rows)):
            self.stats["mark_inspections"] += 2
            if self.local[u][i] and self.failures[u][i] == 0:
                yield i

    def feasible(self) -> bool:
        self._begin("feasible")
        result = next(self._viable_rows(self.instance.root), None) is not None
        self._finish()
        self.last_query_stats = self.stats.copy()
        return result

    def domain(self, var: str) -> tuple[int, ...]:
        if var not in self.instance.owner:
            raise KeyError(var)
        self._begin("domain")
        u = self.instance.owner[var]
        column = self.positions[u][var]
        values = set()
        for i in self._viable_rows(u):
            self.stats["table_bit_inspections"] += 1
            values.add(self.instance.nodes[u].rows[i][column])
        self._finish()
        self.last_query_stats = self.stats.copy()
        return tuple(sorted(values))

    def witness(self, var: str | None = None, bit: int | None = None) -> dict[str, int] | None:
        """Return ONE satisfying assignment, optionally with var=bit, or None.

        This does not enumerate completions and does not change commitments.
        """
        if var is not None and var not in self.instance.owner:
            raise KeyError(var)
        if (var is None) != (bit is None) or (bit is not None and (type(bit) is not int or bit not in (0, 1))):
            raise ValueError("supply both a variable and a bit, or neither")
        self._begin("witness")
        root = self.instance.root if var is None else self.instance.owner[var]
        chosen = None
        for i in self._viable_rows(root):
            if var is not None:
                self.stats["table_bit_inspections"] += 1
                if self.instance.nodes[root].rows[i][self.positions[root][var]] != bit:
                    continue
            chosen = i
            break
        if chosen is None:
            self._finish()
            self.last_query_stats = self.stats.copy()
            return None
        assignment, stack = {}, [(root, None, chosen)]
        while stack:
            u, previous, i = stack.pop()
            bag = self.instance.nodes[u]
            row = bag.rows[i]
            for name, value in zip(bag.variables, row):
                self.stats["table_bit_inspections"] += 1
                if name in assignment and assignment[name] != value:
                    raise AssertionError("inconsistent separator witness")
                assignment[name] = value
            for v in self.instance.adjacency[u]:
                if v != previous:
                    self.stats["mark_inspections"] += 2
                    projection = self.projections[u, v][i]
                    child_row = self.messages[v, u].witnesses[projection]
                    stack.append((v, u, child_row))
        self._finish()
        self.last_query_stats = self.stats.copy()
        return assignment

    def certificate(self, root: str | None = None) -> dict[str, Any]:
        """Complete, independently checkable recurrence, including zero marks.

        For a contradiction every root row fails. The message records explain
        missing supports all the way to source rows and current commitments.
        Rechecking does not trust Solver or the selected witness.
        """
        self._begin("certificate")
        records = []
        for (u, v), message in self.messages.items():
            separator = self.instance.separators[u, v]
            allowed, witnesses = [], {}
            for index in range(1 << len(separator)):
                self.stats["mark_inspections"] += 1
                if message.mask >> index & 1:
                    key = _bits_string(index, len(separator))
                    allowed.append(key)
                    self.stats["mark_inspections"] += 1
                    witnesses[key] = message.witnesses[index]
            records.append({"from": u, "to": v, "separator": list(separator),
                            "allowed": allowed, "row_witnesses": witnesses})
        root = self.instance.root if root is None else root
        root_rows = list(self._viable_rows(root))
        cert = {"kind": "joint-separator-tree-certificate-v1", "commitments": dict(self.commitments),
                "messages": records, "root": root, "root_rows": root_rows,
                "feasible": bool(root_rows),
                "row_numbering": "zero-based, sorted unique bitstrings in Instance.to_dict() column order"}
        self._finish()
        self.last_query_stats = self.stats.copy()
        return cert

    def storage(self) -> dict[str, Any]:
        """Ideal packed logical values, separating identifier/index payloads.

        Projection indices and failure counts are included as marks. Witness
        row slots are charged at full separator capacity, even for zero marks.
        Serialized certificates are additional outputs, not retained by Solver.
        """
        instance = self.instance
        table_bits = sum(len(b.variables) * len(b.rows) for b in instance.nodes.values())
        message_bits = sum(1 << len(s) for s in instance.separators.values())
        witness_bits = sum((1 << len(instance.separators[u, v])) * _width(len(instance.nodes[u].rows)) for u, v in self.messages)
        projection_bits = sum(len(self.projections[u, v]) * len(instance.separators[u, v]) for u, v in self.projections)
        failure_bits = sum(len(b.rows) * _width(len(instance.adjacency[u]) + 1) for u, b in instance.nodes.items())
        local_bits = sum(len(b.rows) for b in instance.nodes.values())
        metadata_bits = 0
        for u, data in self.metadata["nodes"].items():
            k = len(instance.nodes[u].variables)
            metadata_bits += len(data["affine"]) * (k + 1)
            metadata_bits += len(data["implications"]) * 2 * _width(k)
            metadata_bits += len(data["fixed"]) * (_width(k) + 1) + 4
        payload = {"source_table_bits": table_bits, "joint_message_mask_bits": message_bits,
                   "witness_row_index_bits": witness_bits, "projection_index_bits": projection_bits,
                   "failure_count_bits": failure_bits, "local_row_mark_bits": local_bits,
                   "commitment_bits": 2 * len(instance.variables), "discovered_metadata_bits": metadata_bits}
        index_records = {"adjacency_node_indices": 2 * len(instance.edges),
                         "bag_variable_indices": sum(len(b.variables) for b in instance.nodes.values()),
                         "variable_owner_node_indices": len(instance.variables)}
        index_bits = (index_records["adjacency_node_indices"] + index_records["variable_owner_node_indices"]) * _width(len(instance.nodes))
        index_bits += index_records["bag_variable_indices"] * _width(len(instance.variables))
        return {**payload, "logical_payload_bits": sum(payload.values()),
                "identifier_index_records": index_records, "identifier_index_bits": index_bits,
                "identifier_text_bits": 8 * sum(len(x.encode("utf-8")) for x in list(instance.nodes) + list(instance.variables)),
                "message_records": len(self.messages), "source_row_records": local_bits,
                "interpretation": "Packed logical encoding of the listed retained values, not Python heap bytes. Identifier text and topology/name indices are reported separately. Metadata counts use local column indices; messages use supplied edge order. Temporary operation counters and serialized outputs are excluded."}


def verify_certificate(instance: Instance, commitments: dict[str, int], certificate: dict[str, Any],
                       counters: dict[str, int] | None = None) -> bool:
    """Check every message against source rows, independently of Solver.

    The checker reads claimed incoming supports, counts failures for each row,
    then checks the exclusion recurrence for each directed edge. This costs
    O(n) primitive inspections with arity<=4, including unbounded degree. It
    verifies completeness (all feasible separator assignments) as well as each
    listed row witness. No DP cache or discovered metadata is trusted.
    """
    counts = {"table_bit_inspections": 0, "mark_inspections": 0, "message_records_checked": 0}
    def check():
        if certificate["kind"] != "joint-separator-tree-certificate-v1":
            return False
        if any(v not in instance.owner or type(b) is not int or b not in (0, 1) for v, b in commitments.items()):
            return False
        if certificate["commitments"] != commitments:
            return False
        records = {}
        supports = {}
        for record in certificate["messages"]:
            key = record["from"], record["to"]
            if key in records or key not in instance.separators:
                return False
            separator = instance.separators[key]
            if record["separator"] != list(separator):
                return False
            allowed = record["allowed"]
            if (not isinstance(allowed, list) or any(not isinstance(s, str) or len(s) != len(separator)
                                                   or any(b not in "01" for b in s) for s in allowed)):
                return False
            if len(set(allowed)) != len(allowed) or set(record["row_witnesses"]) != set(allowed):
                return False
            records[key], supports[key] = record, set(allowed)
        if set(records) != set(instance.separators):
            return False
        projections, local, failures = {}, {}, {}
        for u, bag in instance.nodes.items():
            positions = {v: j for j, v in enumerate(bag.variables)}
            local[u], failures[u] = [], []
            for row in bag.rows:
                okay = True
                for v in instance.owned[u]:
                    counts["mark_inspections"] += 1
                    if v in commitments:
                        counts["table_bit_inspections"] += 1
                        okay &= row[positions[v]] == commitments[v]
                local[u].append(okay)
                failures[u].append(0)
            for v in instance.adjacency[u]:
                projection = []
                for i, row in enumerate(bag.rows):
                    counts["table_bit_inspections"] += len(instance.separators[u, v])
                    key = "".join(str(row[positions[name]]) for name in instance.separators[u, v])
                    projection.append(key)
                    counts["mark_inspections"] += 1
                    failures[u][i] += key not in supports[v, u]
                projections[u, v] = projection
        for (u, v), record in records.items():
            counts["message_records_checked"] += 1
            expected = set()
            admissible_rows = set()
            for i, key in enumerate(projections[u, v]):
                counts["mark_inspections"] += 4
                failures_except_v = failures[u][i] - (key not in supports[v, u])
                if local[u][i] and failures_except_v == 0:
                    expected.add(key)
                    admissible_rows.add(i)
            if supports[u, v] != expected:
                return False
            for key, row_index in record["row_witnesses"].items():
                counts["mark_inspections"] += 2
                if type(row_index) is not int or row_index not in admissible_rows or projections[u, v][row_index] != key:
                    return False
        root = certificate["root"]
        if root not in instance.nodes:
            return False
        surviving = []
        for i in range(len(instance.nodes[root].rows)):
            counts["mark_inspections"] += 2
            if local[root][i] and failures[root][i] == 0:
                surviving.append(i)
        if (certificate["root_rows"] != surviving or type(certificate["feasible"]) is not bool
                or certificate["feasible"] != bool(surviving)):
            return False
        return True
    try:
        valid = check()
    except (KeyError, TypeError, ValueError, IndexError, AttributeError):
        valid = False
    if counters is not None:
        counters.update(counts)
    return valid
