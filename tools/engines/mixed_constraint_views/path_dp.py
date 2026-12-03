#!/usr/bin/env python3
"""Balanced exact Boolean transfer matrices for arbitrary factor paths.

The source is an engine.Instance, including its running-intersection check.
No discovered relation type, variable name, or special fixture is consulted.
For path order u[0],...,u[n-1], boundary S[i] is the joint separator between
u[i-1] and u[i]; S[0]=S[n]=(). A matrix for [a,b) relates assignments to S[a]
and S[b]. Assignment bit j names boundary[j]. Matrix entry (l,r) is bit
l*right_size+r. Leaves existentially quantify source rows; products use
Boolean matrix multiplication and retain one middle assignment per true entry.

Arity <=4 bounds every dimension by 16 and every matrix by 256 entries.
Initialization, complete certificates, and full witnesses cost O(n); a point
commitment or a selected domain costs O(1+log n). These are primitive bounds,
not claims about Python object sizes. All traversals are iterative.

Counters count each explicitly inspected source-table bit, cached relation
bit, projection index, commitment value/presence, or witness index. Static
topology, identifiers, loop counters, and allocation are excluded. A matrix is
one affected record of at most 256 relation bits plus 256 bounded indices.
Temporary query matrices count as recomputations, never as affected retained
records. Source loading is separately reported by Instance.load_stats.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from engine import Instance


def _width(count: int) -> int:
    return max(0, count - 1).bit_length()


@dataclass(frozen=True)
class Matrix:
    left_size: int
    right_size: int
    mask: int
    witnesses: tuple[int, ...]


@dataclass(frozen=True)
class Interval:
    lo: int
    hi: int
    left: int
    right: int
    parent: int


class PathSolver:
    """Exact path baseline; commitments are applied at their source owner once."""

    def __init__(self, instance: Instance, commitments: dict[str, int] | None = None):
        if any(len(neighbors) > 2 for neighbors in instance.adjacency.values()):
            raise ValueError("PathSolver requires a factor path; a node has degree greater than two")
        if commitments is not None and not isinstance(commitments, dict):
            raise ValueError("initial commitments must be a dictionary")
        self.instance = instance
        self.commitments = dict(commitments) if commitments is not None else {}
        for var, bit in self.commitments.items():
            self._validate(var, bit, allow_none=False)
        self.load_stats = instance.load_stats.copy()

        # Endpoint ties follow input iteration order, never identifier meaning.
        endpoint = next(u for u in instance.nodes if len(instance.adjacency[u]) <= 1)
        order = []
        previous, current = None, endpoint
        while current is not None:
            order.append(current)
            following = next((v for v in instance.adjacency[current] if v != previous), None)
            previous, current = current, following
        self.order = tuple(order)
        self.node_position = {u: i for i, u in enumerate(order)}
        self.boundaries = ((),) + tuple(instance.separators[a, b] for a, b in zip(order, order[1:])) + ((),)
        self.positions = {u: {v: j for j, v in enumerate(b.variables)} for u, b in instance.nodes.items()}

        # Children always have larger indices, so reversing indices is postorder.
        work = [(0, len(order), -1)]
        intervals: list[Interval] = []
        pending_children: dict[int, list[int]] = {}
        while work:
            lo, hi, parent = work.pop()
            index = len(intervals)
            intervals.append(Interval(lo, hi, -1, -1, parent))
            if parent >= 0:
                pending_children.setdefault(parent, []).append(index)
            if hi - lo > 1:
                mid = (lo + hi) // 2
                work.append((mid, hi, index))
                work.append((lo, mid, index))
        for i, children in pending_children.items():
            old = intervals[i]
            intervals[i] = Interval(old.lo, old.hi, children[0], children[1], old.parent)
        self.intervals = tuple(intervals)
        self.leaf_for_node = {order[t.lo]: i for i, t in enumerate(intervals) if t.hi - t.lo == 1}
        self.matrices: list[Matrix] = [Matrix(1, 1, 0, (-1,)) for _ in intervals]
        self.projections: dict[str, tuple[tuple[int, int], ...]] = {}
        self._begin("initial_dp")
        for var in self.commitments:
            self._touch("commitment", var)
        for i, u in enumerate(order):
            pairs = []
            for row_index, row in enumerate(instance.nodes[u].rows):
                pair = []
                for side, boundary in enumerate(self.boundaries[i:i + 2]):
                    value = 0
                    for j, var in enumerate(boundary):
                        self._source_read()
                        value |= row[self.positions[u][var]] << j
                    pair.append(value)
                    self._touch("projection", (u, row_index, side))
                pairs.append(tuple(pair))
            self.projections[u] = tuple(pairs)
        for i in reversed(range(len(intervals))):
            t = intervals[i]
            if t.left < 0:
                self.matrices[i] = self._leaf(i)
            else:
                self.matrices[i] = self._product(self.matrices[t.left], self.matrices[t.right])
            self._touch("matrix", i)
        self._finish()
        self.initial_stats = self.stats.copy()
        self.preprocessing_stats = {"operation": "incidence_layout_and_commitment_validation", "source_table_bit_inspections": 0,
                                    "table_bit_inspections": 0, "mark_inspections": 2 * len(self.commitments),
                                    "path_node_records": len(order), "interval_records": len(intervals),
                                    "scope": "One value inspection to copy and one to validate each initial commitment. Static incidence/index work is separately listed, excluded from primitive value inspections."}
        self.last_update_stats: dict[str, Any] = {}
        self.last_query_stats: dict[str, Any] = {}
        self.last_certificate_stats: dict[str, Any] = {}

    def _validate(self, var, bit=None, *, allow_none=True):
        if var not in self.instance.owner:
            raise KeyError(var)
        if bit is None and allow_none:
            return
        if type(bit) is not int or bit not in (0, 1):
            raise ValueError("a commitment is 0, 1, or None" if allow_none else "an initial commitment is 0 or 1")

    def _begin(self, operation):
        self.stats = {"operation": operation, "source_table_bit_inspections": 0,
                      "table_bit_inspections": 0, "mark_inspections": 0,
                      "leaf_recomputations": 0, "product_recomputations": 0,
                      "matrix_recomputations": 0, "temporary_matrix_records": 0,
                      "changed_matrix_records": 0, "changed_commitment_records": 0,
                      "changed_projection_records": 0, "affected_records": 0,
                      "assignment_output_bits": 0, "source_row_output_records": 0,
                      "source_row_output_index_bits": 0, "certificate_matrix_records": 0}
        self._affected = set()

    def _source_read(self, count=1):
        self.stats["source_table_bit_inspections"] += count
        self.stats["table_bit_inspections"] += count

    def _touch(self, kind, key):
        record = (kind, key)
        if record not in self._affected:
            self._affected.add(record)
            self.stats["changed_" + kind + "_records"] += 1

    def _finish(self):
        self.stats["affected_records"] = len(self._affected)

    def _bit(self, matrix, i, j):
        self.stats["mark_inspections"] += 1
        return (matrix.mask >> (i * matrix.right_size + j)) & 1

    def _leaf(self, index, restriction=None, *, temporary=False):
        self.stats["leaf_recomputations"] += 1
        self.stats["matrix_recomputations"] += 1
        self.stats["temporary_matrix_records"] += temporary
        t = self.intervals[index]
        u = self.order[t.lo]
        bag = self.instance.nodes[u]
        rows, columns = 1 << len(self.boundaries[t.lo]), 1 << len(self.boundaries[t.hi])
        witnesses = [-1] * (rows * columns)
        mask = 0
        for row_index, row in enumerate(bag.rows):
            valid = True
            for var in self.instance.owned[u]:
                self.stats["mark_inspections"] += 1
                required = self.commitments.get(var)
                if required is not None:
                    self._source_read()
                    valid &= row[self.positions[u][var]] == required
            if restriction is not None:
                var, bit = restriction
                self._source_read()
                valid &= row[self.positions[u][var]] == bit
            if valid:
                self.stats["mark_inspections"] += 2
                left, right = self.projections[u][row_index]
                cell = left * columns + right
                self.stats["mark_inspections"] += 1
                if not (mask >> cell & 1):
                    mask |= 1 << cell
                    witnesses[cell] = row_index
        return Matrix(rows, columns, mask, tuple(witnesses))

    def _product(self, left, right, *, temporary=False):
        if left.right_size != right.left_size:
            raise AssertionError("incompatible separator dimensions")
        self.stats["product_recomputations"] += 1
        self.stats["matrix_recomputations"] += 1
        self.stats["temporary_matrix_records"] += temporary
        witnesses = [-1] * (left.left_size * right.right_size)
        mask = 0
        for i in range(left.left_size):
            for j in range(right.right_size):
                for middle in range(left.right_size):
                    if self._bit(left, i, middle) and self._bit(right, middle, j):
                        cell = i * right.right_size + j
                        mask |= 1 << cell
                        witnesses[cell] = middle
                        break
        return Matrix(left.left_size, right.right_size, mask, tuple(witnesses))

    def _replace(self, index, candidate):
        old = self.matrices[index]
        same_mask, same_witnesses = True, True
        for i in range(old.left_size):
            for j in range(old.right_size):
                before, after = self._bit(old, i, j), self._bit(candidate, i, j)
                same_mask &= before == after
                if before and after:
                    cell = i * old.right_size + j
                    self.stats["mark_inspections"] += 2
                    same_witnesses &= old.witnesses[cell] == candidate.witnesses[cell]
        if not same_mask or not same_witnesses:
            self.matrices[index] = candidate
            self._touch("matrix", index)
        return not same_mask

    def set_commitment(self, var: str, bit: int | None):
        self._validate(var, bit)
        self._begin("set_commitment")
        self.stats["mark_inspections"] += 1
        if self.commitments.get(var) != bit:
            if bit is None:
                del self.commitments[var]
            else:
                self.commitments[var] = bit
            self._touch("commitment", var)
            index = self.leaf_for_node[self.instance.owner[var]]
            changed_mask = self._replace(index, self._leaf(index))
            while changed_mask and self.intervals[index].parent >= 0:
                index = self.intervals[index].parent
                t = self.intervals[index]
                changed_mask = self._replace(index, self._product(self.matrices[t.left], self.matrices[t.right]))
        self._finish()
        self.last_update_stats = self.stats.copy()
        return self.last_update_stats

    def _restricted_tree(self, var, bit):
        """Temporary matrices indexed only along the owner's ancestor chain."""
        index = self.leaf_for_node[self.instance.owner[var]]
        candidate = self._leaf(index, (var, bit), temporary=True)
        temporary = {index: candidate}
        while self.intervals[index].parent >= 0:
            parent = self.intervals[index].parent
            t = self.intervals[parent]
            if index == t.left:
                candidate = self._product(candidate, self.matrices[t.right], temporary=True)
            else:
                candidate = self._product(self.matrices[t.left], candidate, temporary=True)
            temporary[parent] = candidate
            index = parent
        return temporary

    def feasible(self) -> bool:
        self._begin("feasible")
        result = bool(self._bit(self.matrices[0], 0, 0))
        self._finish()
        self.last_query_stats = self.stats.copy()
        return result

    def domain(self, var: str) -> tuple[int, ...]:
        self._validate(var)
        self._begin("domain")
        values = []
        for bit in (0, 1):
            temporary = self._restricted_tree(var, bit)
            if self._bit(temporary[0], 0, 0):
                values.append(bit)
        self._finish()
        self.last_query_stats = self.stats.copy()
        return tuple(values)

    def witness(self, var: str | None = None, bit: int | None = None, *, with_sources=False):
        """One assignment, or None; with_sources adds its chosen source row indices.

        Optional var=bit is an additional restriction and never withdraws an
        existing commitment. Neither form edits retained matrices/commitments.
        """
        if (var is None) != (bit is None):
            raise ValueError("supply a variable and bit together, or neither")
        if var is not None:
            self._validate(var, bit, allow_none=False)
        self._begin("witness")
        temporary = self._restricted_tree(var, bit) if var is not None else {}
        root = temporary.get(0, self.matrices[0])
        if not self._bit(root, 0, 0):
            self._finish()
            self.last_query_stats = self.stats.copy()
            return None
        assignment, source_rows = {}, []
        stack = [(0, 0, 0)]
        while stack:
            index, left, right = stack.pop()
            t = self.intervals[index]
            matrix = temporary.get(index, self.matrices[index])
            self.stats["mark_inspections"] += 1
            choice = matrix.witnesses[left * matrix.right_size + right]
            if choice < 0:
                raise AssertionError("true matrix entry lacks a witness")
            if t.left >= 0:
                stack.append((t.right, choice, right))
                stack.append((t.left, left, choice))
            else:
                u = self.order[t.lo]
                bag = self.instance.nodes[u]
                for name, value in zip(bag.variables, bag.rows[choice]):
                    self._source_read()
                    if name in assignment:
                        self.stats["mark_inspections"] += 1
                        if assignment[name] != value:
                            raise AssertionError("inconsistent source witness")
                    assignment[name] = value
                if with_sources:
                    source_rows.append({"node": u, "row": choice})
                    self.stats["source_row_output_records"] += 1
                    self.stats["source_row_output_index_bits"] += _width(len(bag.rows))
        self.stats["assignment_output_bits"] = len(assignment)
        self._finish()
        self.last_query_stats = self.stats.copy()
        return {"assignment": assignment, "source_rows": source_rows} if with_sources else assignment

    def certificate(self) -> dict[str, Any]:
        """Full recurrence, including every zero entry and each positive witness."""
        self._begin("certificate")
        records = []
        for i, t in enumerate(self.intervals):
            matrix = self.matrices[i]
            mask, witnesses = 0, []
            for left in range(matrix.left_size):
                for right in range(matrix.right_size):
                    cell = left * matrix.right_size + right
                    if self._bit(matrix, left, right):
                        mask |= 1 << cell
                        self.stats["mark_inspections"] += 1
                        witnesses.append(matrix.witnesses[cell])
                    else:
                        witnesses.append(-1)
            records.append({"span": [t.lo, t.hi], "children": [t.left, t.right] if t.left >= 0 else [],
                            "source_node": self.order[t.lo] if t.left < 0 else None,
                            "left_size": matrix.left_size, "right_size": matrix.right_size,
                            "mask": mask, "witnesses": witnesses})
        self.stats["mark_inspections"] += len(self.commitments)
        result = {"kind": "balanced-path-joint-separator-certificate-v1", "order": list(self.order),
                  "boundaries": [list(s) for s in self.boundaries], "commitments": dict(self.commitments),
                  "root": 0, "matrices": records, "feasible": bool(self._bit(self.matrices[0], 0, 0)),
                  "row_numbering": "zero-based sorted unique rows in Instance.to_dict() column order"}
        self.stats["certificate_matrix_records"] = len(records)
        self._finish()
        self.last_certificate_stats = self.stats.copy()
        self.last_query_stats = self.stats.copy()
        return result

    def storage(self) -> dict[str, Any]:
        """Fixed-slot packed encoding; metadata/index bounds are separately scoped.

        A false entry's witness is omitted and reconstructed as -1. True-entry
        slots are nevertheless reserved for every entry. Identifier strings
        occur once per namespace. Derived index caches are charged again as
        listed, making the complete packed total an upper bound. Python object
        overhead, operation counters, temporary query matrices and returned
        certificates/witnesses are excluded.
        """
        ins = self.instance
        n, v, t = len(self.order), len(ins.variables), len(self.intervals)
        k = sum(len(b.variables) for b in ins.nodes.values())
        r = sum(len(b.rows) for b in ins.nodes.values())
        separator_names = sum(map(len, self.boundaries))
        leaves = products = leaf_witnesses = middle_witnesses = 0
        for node, matrix in zip(self.intervals, self.matrices):
            cells = matrix.left_size * matrix.right_size
            if node.left < 0:
                leaves += cells
                leaf_witnesses += cells * _width(len(ins.nodes[self.order[node.lo]].rows))
            else:
                products += cells
                middle_witnesses += cells * len(self.boundaries[self.intervals[node.left].hi])
        payload = {"source_table_bits": sum(len(b.rows) * len(b.variables) for b in ins.nodes.values()),
                   "leaf_matrix_mask_bits": leaves, "product_matrix_mask_bits": products,
                   "witness_row_index_bits": leaf_witnesses, "witness_middle_index_bits": middle_witnesses,
                   "projection_index_bits": sum(len(ins.nodes[u].rows) *
                                                (len(self.boundaries[i]) + len(self.boundaries[i + 1]))
                                                for i, u in enumerate(self.order)),
                   "commitment_bits": 2 * v, "discovered_metadata_bits": 0}
        indices = {"source_adjacency_node_indices": (2 * (n - 1), _width(n)),
                   "source_edge_node_indices": (2 * (n - 1), _width(n)),
                   "variable_membership_node_indices": (k, _width(n)),
                   "variable_owner_node_indices": (v, _width(n)),
                   "source_bag_variable_indices": (k, _width(v)),
                   "owned_variable_indices": (v, _width(v)),
                   "directed_separator_variable_indices": (2 * separator_names, _width(v)),
                   "path_order_node_indices": (n, _width(n)),
                   "path_node_position_indices": (n, _width(n)),
                   "leaf_interval_indices": (n, _width(t)),
                   "boundary_variable_indices": (separator_names, _width(v)),
                   "bag_column_position_indices": (k, 2),
                   "product_child_parent_indices": (3 * t, _width(t + 1)),
                   "product_interval_endpoint_indices": (2 * t, _width(n + 1))}
        index_bits = sum(count * width for count, width in indices.values())
        metadata_bits = (3 * n + 5 * n + 2 * n + v * _width(n + 1) + 3 * n
                         + 6 * (n - 1) + 3 * (n + 1) + 10 * t + _width(t))
        names = list(ins.nodes) + list(ins.variables)
        lengths = [len(name.encode("utf-8")) for name in names]
        text_bits = 8 * sum(lengths)
        length_bits = len(lengths) * _width(max(lengths, default=0) + 1)
        # Elias-gamma code for x+1, so sizes and UTF-8 length widths are encoded.
        header_bits = sum(2 * (x + 1).bit_length() - 1 for x in (n, v, max(lengths, default=0)))
        logical = sum(payload.values())
        return {**payload, "logical_payload_bits": logical,
                "identifier_index_records": {name: count for name, (count, _) in indices.items()},
                "identifier_index_widths": {name: width for name, (_, width) in indices.items()},
                "identifier_index_bits": index_bits, "structural_metadata_bits": metadata_bits,
                "identifier_text_bits": text_bits, "identifier_length_bits": length_bits,
                "encoding_header_bits": header_bits,
                "total_packed_bits_upper_bound": logical + index_bits + metadata_bits + text_bits + length_bits + header_bits,
                "matrix_records": t, "leaf_records": n, "product_records": n - 1,
                "source_row_records": r, "projection_records": 2 * r,
                "height": (n - 1).bit_length(),
                "interpretation": "Fixed-slot packed value counts, with a separately charged upper bound for retained structural/index caches. Not Python heap bytes; temporary work, counters and returned outputs are excluded. Metadata includes arities, row counts, degrees, membership/owner-list lengths, separator lengths, matrix dimensions and root index. Names are charged once per namespace, including UTF-8 length fields; gamma-coded headers specify node count, variable count and maximum name byte length."}


def verify_certificate(instance: Instance, commitments: dict[str, int], certificate: dict[str, Any],
                       counters: dict[str, int] | None = None) -> bool:
    """Independent source recurrence checker; never constructs or calls PathSolver.

    Each leaf is rederived from all source rows and owner commitments. Every
    internal Boolean product is checked completely, and every recorded witness
    is checked separately. Thus a false root requires a source-checked absence
    of all global completions, rather than merely a failed selected witness.
    """
    counts = {"source_table_bit_inspections": 0, "table_bit_inspections": 0,
              "mark_inspections": 0, "leaf_records_checked": 0, "product_records_checked": 0,
              "matrix_records_checked": 0, "affected_records": 0}

    def source(row, column):
        counts["source_table_bit_inspections"] += 1
        counts["table_bit_inspections"] += 1
        return row[column]

    def marked(record, left, right):
        counts["mark_inspections"] += 1
        return (record["mask"] >> (left * record["right_size"] + right)) & 1

    def check():
        if (not isinstance(commitments, dict) or not isinstance(certificate, dict)
                or certificate["kind"] != "balanced-path-joint-separator-certificate-v1"
                or any(len(ns) > 2 for ns in instance.adjacency.values())):
            return False
        if any(v not in instance.owner or type(b) is not int or b not in (0, 1) for v, b in commitments.items()):
            return False
        claimed_commitments = certificate["commitments"]
        if (not isinstance(claimed_commitments, dict) or claimed_commitments != commitments
                or any(type(b) is not int for b in claimed_commitments.values())):
            return False
        counts["mark_inspections"] += len(commitments) + len(claimed_commitments)
        order = certificate["order"]
        if (not isinstance(order, list) or len(order) != len(instance.nodes)
                or any(not isinstance(u, str) for u in order) or set(order) != set(instance.nodes)):
            return False
        if any(b not in instance.adjacency[a] for a, b in zip(order, order[1:])):
            return False
        boundaries = [()] + [tuple(sorted(set(instance.nodes[a].variables) & set(instance.nodes[b].variables)))
                            for a, b in zip(order, order[1:])] + [()]
        if certificate["boundaries"] != [list(s) for s in boundaries]:
            return False
        records = certificate["matrices"]
        n = len(order)
        if not isinstance(records, list) or len(records) != 2 * n - 1 or type(certificate["root"]) is not int or certificate["root"] != 0:
            return False
        visited = set()
        pending = [(0, 0, n)]
        while pending:
            index, lo, hi = pending.pop()
            if type(index) is not int or index < 0 or index >= len(records) or index in visited:
                return False
            visited.add(index)
            rec = records[index]
            left_size, right_size = 1 << len(boundaries[lo]), 1 << len(boundaries[hi])
            if (rec["span"] != [lo, hi] or type(rec["left_size"]) is not int
                    or type(rec["right_size"]) is not int or rec["left_size"] != left_size
                    or rec["right_size"] != right_size):
                return False
            cells, mask, witnesses = left_size * right_size, rec["mask"], rec["witnesses"]
            if (type(mask) is not int or mask < 0 or mask >= (1 << cells)
                    or not isinstance(witnesses, list) or len(witnesses) != cells
                    or any(type(w) is not int for w in witnesses)):
                return False
            counts["matrix_records_checked"] += 1
            if hi - lo == 1:
                counts["leaf_records_checked"] += 1
                u, bag = order[lo], instance.nodes[order[lo]]
                if rec["children"] != [] or rec["source_node"] != u:
                    return False
                columns = {v: j for j, v in enumerate(bag.variables)}
                admissible: dict[int, set[int]] = {}
                for row_index, row in enumerate(bag.rows):
                    valid = True
                    for var in bag.variables:
                        if instance.owner[var] == u:
                            counts["mark_inspections"] += 1
                            required = commitments.get(var)
                            if required is not None:
                                valid &= source(row, columns[var]) == required
                    left = sum(source(row, columns[var]) << j for j, var in enumerate(boundaries[lo]))
                    right = sum(source(row, columns[var]) << j for j, var in enumerate(boundaries[hi]))
                    if valid:
                        admissible.setdefault(left * right_size + right, set()).add(row_index)
                for left in range(left_size):
                    for right in range(right_size):
                        cell = left * right_size + right
                        expected = cell in admissible
                        if bool(marked(rec, left, right)) != expected:
                            return False
                        counts["mark_inspections"] += 1
                        if ((expected and witnesses[cell] not in admissible[cell])
                                or (not expected and witnesses[cell] != -1)):
                            return False
            else:
                counts["product_records_checked"] += 1
                children = rec["children"]
                if (rec["source_node"] is not None or not isinstance(children, list) or len(children) != 2
                        or any(type(c) is not int or c < 0 or c >= len(records) for c in children)
                        or children[0] == children[1]):
                    return False
                mid = (lo + hi) // 2
                a, b = records[children[0]], records[children[1]]
                if a["right_size"] != 1 << len(boundaries[mid]) or b["left_size"] != a["right_size"]:
                    return False
                pending.append((children[0], lo, mid))
                pending.append((children[1], mid, hi))
                for left in range(left_size):
                    for right in range(right_size):
                        expected = False
                        for middle in range(1 << len(boundaries[mid])):
                            if marked(a, left, middle) and marked(b, middle, right):
                                expected = True
                                break
                        if bool(marked(rec, left, right)) != expected:
                            return False
                        counts["mark_inspections"] += 1
                        witness = witnesses[left * right_size + right]
                        if expected:
                            if (not 0 <= witness < 1 << len(boundaries[mid])
                                    or not marked(a, left, witness) or not marked(b, witness, right)):
                                return False
                        elif witness != -1:
                            return False
        if len(visited) != len(records) or type(certificate["feasible"]) is not bool:
            return False
        return certificate["feasible"] == bool(marked(records[0], 0, 0))

    try:
        valid = check()
    except (KeyError, TypeError, ValueError, IndexError, AttributeError, OverflowError):
        valid = False
    if counters is not None:
        counters.update(counts)
    return valid
