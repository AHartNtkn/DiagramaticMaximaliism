#!/usr/bin/env python3
"""Derive quotient and exact native-realization diagnostics from finite tables.

No operation name, element name, group law, quotient, or activity annotation is
interpreted.  Operation tables use lexicographic argument order.  All element
references in reports are zero-based positions in ``subject.elements``.

"""

from __future__ import annotations

from collections import deque
import itertools
from typing import Any, Iterable, Sequence


COUNTER_NAMES = (
    "input_table_rows",
    "congruence_candidates",
    "congruence_closure_passes",
    "congruence_table_rows",
    "congruence_unions",
    "quotient_table_rows",
    "transversal_candidates",
    "closure_passes",
    "closure_table_rows",
    "constant_check_rows",
    "section_equation_rows",
    "restricted_table_rows",
    "joint_partition_rows",
    "joint_factor_rows",
)


def checked_subject(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("The input must be a JSON dictionary.")
    elements = value.get("elements")
    if not isinstance(elements, list) or not elements:
        raise ValueError("elements must be a nonempty list of distinct strings.")
    if not all(isinstance(x, str) for x in elements):
        raise ValueError("Every element label must be a string.")
    if len(set(elements)) != len(elements):
        raise ValueError("Element labels must be distinct.")
    operations = value.get("operations")
    if not isinstance(operations, list):
        raise ValueError("operations must be a list.")
    n = len(elements)
    checked_operations = []
    for index, operation in enumerate(operations):
        if not isinstance(operation, dict):
            raise ValueError(f"Operation {index} must be a dictionary.")
        name, arity, table = (
            operation.get("name"),
            operation.get("arity"),
            operation.get("table"),
        )
        if not isinstance(name, str):
            raise ValueError(f"Operation {index} needs a string name.")
        if type(arity) is not int or arity < 0:
            raise ValueError(f"Operation {index} needs a nonnegative integer arity.")
        if not isinstance(table, list) or len(table) != n**arity:
            raise ValueError(f"Operation {index} needs exactly {n**arity} rows.")
        if any(type(x) is not int or not 0 <= x < n for x in table):
            raise ValueError(f"Operation {index} has an invalid result index.")
        checked_operations.append({"name": name, "arity": arity, "table": table[:]})
    name = value.get("name", "Finite algebra")
    if not isinstance(name, str):
        raise ValueError("name must be a string when supplied.")
    return {"name": name, "elements": elements[:], "operations": checked_operations}


def arguments(elements: Iterable[int], arity: int) -> Iterable[tuple[int, ...]]:
    return itertools.product(tuple(elements), repeat=arity)


def table_index(values: Sequence[int], alphabet_size: int) -> int:
    index = 0
    for value in values:
        index = index * alphabet_size + value
    return index


def apply(operation: dict[str, Any], values: Sequence[int], n: int) -> int:
    return operation["table"][table_index(values, n)]


class Discovery:
    def __init__(self, source: dict[str, Any]):
        self.source = checked_subject(source)
        self.n = len(self.source["elements"])
        self.operations = self.source["operations"]
        self.counters = {key: 0 for key in COUNTER_NAMES}
        self.counters["input_table_rows"] = sum(len(op["table"]) for op in self.operations)
        self.rows = [
            list(zip(arguments(range(self.n), op["arity"]), op["table"]))
            for op in self.operations
        ]

    def congruence_closure(
        self, partition: tuple[int, ...], first: int, second: int
    ) -> tuple[int, ...]:
        """Least congruence above partition that equates first with second."""
        representatives: dict[int, int] = {}
        parent = []
        for element, block in enumerate(partition):
            representatives.setdefault(block, element)
            parent.append(representatives[block])

        def root(element: int) -> int:
            while parent[element] != element:
                parent[element] = parent[parent[element]]
                element = parent[element]
            return element

        def unite(left: int, right: int) -> bool:
            left_root, right_root = root(left), root(right)
            if left_root == right_root:
                return False
            if left_root > right_root:
                left_root, right_root = right_root, left_root
            parent[right_root] = left_root
            self.counters["congruence_unions"] += 1
            return True

        unite(first, second)
        while True:
            self.counters["congruence_closure_passes"] += 1
            changed = False
            for operation_rows in self.rows:
                seen: dict[tuple[int, ...], int] = {}
                for values, output in operation_rows:
                    self.counters["congruence_table_rows"] += 1
                    signature = tuple(root(value) for value in values)
                    if signature in seen:
                        changed = unite(seen[signature], output) or changed
                    else:
                        seen[signature] = output
            if not changed:
                break
        renumber: dict[int, int] = {}
        result = []
        for element in range(self.n):
            representative = root(element)
            if representative not in renumber:
                renumber[representative] = len(renumber)
            result.append(renumber[representative])
        return tuple(result)

    def congruences(self) -> list[tuple[int, ...]]:
        discrete = tuple(range(self.n))
        found = {discrete}
        pending = deque([discrete])
        while pending:
            partition = pending.popleft()
            representatives: dict[int, int] = {}
            for element, block in enumerate(partition):
                representatives.setdefault(block, element)
            for first, second in itertools.combinations(representatives.values(), 2):
                self.counters["congruence_candidates"] += 1
                candidate = self.congruence_closure(partition, first, second)
                if candidate not in found:
                    found.add(candidate)
                    pending.append(candidate)
        return sorted(found, key=lambda partition: (len(set(partition)), partition))

    def quotient_operations(self, partition: tuple[int, ...]) -> list[dict[str, Any]]:
        size = len(set(partition))
        result = []
        for operation, rows in zip(self.operations, self.rows):
            table: list[int | None] = [None] * size ** operation["arity"]
            for values, output in rows:
                self.counters["quotient_table_rows"] += 1
                index = table_index([partition[x] for x in values], size)
                proposed = partition[output]
                if table[index] is not None and table[index] != proposed:
                    raise AssertionError("The supplied partition is not a congruence.")
                table[index] = proposed
            if any(value is None for value in table):
                raise AssertionError("A quotient table row was not determined.")
            result.append({"name": operation["name"], "arity": operation["arity"], "table": table})
        return result

    def native_closure(self, selected: tuple[int, ...]) -> tuple[int, ...]:
        closed = set(selected)
        while True:
            self.counters["closure_passes"] += 1
            before = len(closed)
            for operation in self.operations:
                current = sorted(closed)
                for values in arguments(current, operation["arity"]):
                    self.counters["closure_table_rows"] += 1
                    closed.add(apply(operation, values, self.n))
            if len(closed) == before:
                return tuple(sorted(closed))

    def section_obstruction(
        self,
        selected: tuple[int, ...],
        quotient_operations: list[dict[str, Any]],
    ) -> dict[str, Any] | None:
        size = len(selected)
        for operation_index, (operation, quotient_operation) in enumerate(
            zip(self.operations, quotient_operations)
        ):
            for values in arguments(range(size), operation["arity"]):
                self.counters["section_equation_rows"] += 1
                source_arguments = tuple(selected[value] for value in values)
                source_result = apply(operation, source_arguments, self.n)
                quotient_result = apply(quotient_operation, values, size)
                selected_result = selected[quotient_result]
                if source_result != selected_result:
                    return {
                        "operation_index": operation_index,
                        "arguments": list(values),
                        "source_arguments": list(source_arguments),
                        "source_result": source_result,
                        "selected_result": selected_result,
                    }
        return None

    def restricted_operations(self, closed: tuple[int, ...]) -> list[dict[str, Any]]:
        result = []
        allowed = set(closed)
        for operation in self.operations:
            table = []
            for values in arguments(closed, operation["arity"]):
                self.counters["restricted_table_rows"] += 1
                output = apply(operation, values, self.n)
                if output not in allowed:
                    raise AssertionError("A reported realization is not closed.")
                table.append(output)
            result.append({"name": operation["name"], "arity": operation["arity"], "table": table})
        return result

    def quotient_report(self, partition: tuple[int, ...]) -> dict[str, Any]:
        size = len(set(partition))
        classes = [
            [element for element, block in enumerate(partition) if block == target]
            for target in range(size)
        ]
        quotient_operations = self.quotient_operations(partition)
        transversals = []
        for selected in itertools.product(*classes):
            self.counters["transversal_candidates"] += 1
            closed = self.native_closure(selected)
            constant_preserving = True
            for operation in self.operations:
                if operation["arity"] == 0:
                    self.counters["constant_check_rows"] += 1
                    result = operation["table"][0]
                    constant_preserving = constant_preserving and selected[partition[result]] == result
            obstruction = self.section_obstruction(selected, quotient_operations)
            is_section = obstruction is None
            if is_section != (len(closed) == size):
                raise AssertionError("Closure size and section equations disagree.")
            transversals.append(
                {
                    "representatives": list(selected),
                    "closure": list(closed),
                    "constant_preserving": constant_preserving,
                    "is_section": is_section,
                    "obstruction": obstruction,
                }
            )
        minimum_closure_size = min(len(item["closure"]) for item in transversals)
        minimum_indices = [
            index
            for index, item in enumerate(transversals)
            if len(item["closure"]) == minimum_closure_size
        ]
        minimum_closed_sets = sorted(
            {tuple(transversals[index]["closure"]) for index in minimum_indices}
        )
        realizations = [
            {
                "elements": list(closed),
                "quotient_projection": [partition[element] for element in closed],
                "operations": self.restricted_operations(closed),
            }
            for closed in minimum_closed_sets
        ]
        return {
            "partition": list(partition),
            "classes": classes,
            "operations": quotient_operations,
            "minimum_closure_size": minimum_closure_size,
            "transversals": transversals,
            "minimum_transversal_indices": minimum_indices,
            "section_indices": [
                index for index, item in enumerate(transversals) if item["is_section"]
            ],
            "realizations": realizations,
        }

    def run(self) -> dict[str, Any]:
        congruences = self.congruences()
        proper_nonconstant = [
            partition for partition in congruences if 1 < len(set(partition)) < self.n
        ]
        minimum_quotient_size = (
            min(len(set(partition)) for partition in proper_nonconstant)
            if proper_nonconstant
            else None
        )
        selected = [
            partition
            for partition in proper_nonconstant
            if len(set(partition)) == minimum_quotient_size
        ]
        quotients = [self.quotient_report(partition) for partition in selected]
        joint_sources: dict[tuple[int, ...], list[list[int]]] = {}
        for first_index, second_index in itertools.combinations(range(len(selected)), 2):
            first, second = selected[first_index], selected[second_index]
            renumber: dict[tuple[int, int], int] = {}
            joint = []
            for first_class, second_class in zip(first, second):
                self.counters["joint_partition_rows"] += 1
                signature = (first_class, second_class)
                if signature not in renumber:
                    renumber[signature] = len(renumber)
                joint.append(renumber[signature])
            joint_sources.setdefault(tuple(joint), []).append([first_index, second_index])
        joint_reports = []
        for partition, source_pairs in sorted(joint_sources.items()):
            report = self.quotient_report(partition)
            report["source_quotient_pairs"] = source_pairs
            representatives = [members[0] for members in report["classes"]]
            factors = []
            for index, target in enumerate(selected):
                projection = [target[element] for element in representatives]
                consistent = True
                for element, block in enumerate(partition):
                    self.counters["joint_factor_rows"] += 1
                    if target[element] != projection[block]:
                        consistent = False
                if consistent:
                    factors.append({"quotient_index": index, "projection": projection})
            report["factor_projections"] = factors
            joint_reports.append(report)
        return {
            "schema_version": 1,
            "subject": self.source,
            "congruences": [list(partition) for partition in congruences],
            "minimum_quotient_size": minimum_quotient_size,
            "quotients": quotients,
            "generated_joint_views": joint_reports,
            "counters": self.counters.copy(),
        }


def discover(source: dict[str, Any]) -> dict[str, Any]:
    return Discovery(source).run()
