#!/usr/bin/env python3
"""Discover native evidence losses and exact diagram choices from finite tables.

The native input contains only labelled values and total operation tables.
The common interface generates free construction trees with at most --calls
primitive applications. Each repeated child reference is executed again: the
cost is the unfolded tree cost, not a memoized run-time DAG cost.

"""
from __future__ import annotations

from collections import defaultdict
import itertools
from typing import Any, Iterable, Sequence


def checked_subject(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("The native input must be a JSON dictionary.")
    elements = value.get("elements")
    if not isinstance(elements, list) or not elements:
        raise ValueError("elements must be a nonempty list of distinct strings.")
    if any(not isinstance(x, str) for x in elements) or len(set(elements)) != len(elements):
        raise ValueError("Every native value needs a distinct string label.")
    operations = value.get("operations")
    if not isinstance(operations, list):
        raise ValueError("operations must be a list.")
    n = len(elements)
    checked = []
    for index, operation in enumerate(operations):
        if not isinstance(operation, dict):
            raise ValueError(f"Operation {index} must be a dictionary.")
        name, arity, table = operation.get("name"), operation.get("arity"), operation.get("table")
        if not isinstance(name, str) or type(arity) is not int or arity < 0:
            raise ValueError(f"Operation {index} needs a string name and a nonnegative integer arity.")
        if not isinstance(table, list) or len(table) != n**arity:
            raise ValueError(f"Operation {index} requires {n**arity} table entries.")
        if any(type(x) is not int or not 0 <= x < n for x in table):
            raise ValueError(f"Operation {index} has an invalid native result index.")
        checked.append({"name": name, "arity": arity, "table": table[:]})
    if len({operation["name"] for operation in checked}) != len(checked):
        raise ValueError("Native operation names must be distinct for unambiguous display.")
    name = value.get("name", "Finite native algebra")
    if not isinstance(name, str):
        raise ValueError("The subject name must be a string.")
    return {"name": name, "elements": elements[:], "operations": checked}


def compositions(total: int, length: int) -> Iterable[tuple[int, ...]]:
    if length == 0:
        if total == 0:
            yield ()
    elif length == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for rest in compositions(total - first, length - 1):
                yield (first,) + rest


def table_index(arguments: Sequence[int], size: int) -> int:
    result = 0
    for argument in arguments:
        result = result * size + argument
    return result


def fixed_width_bits(size: int) -> int:
    if size < 1:
        raise ValueError("A message alphabet must be nonempty.")
    return (size - 1).bit_length()


def frozen(value: Any) -> Any:
    if isinstance(value, list):
        return tuple(frozen(x) for x in value)
    return value


def partitions(size: int) -> Iterable[tuple[int, ...]]:
    """Every set partition, as a restricted-growth class-index sequence."""
    if size == 0:
        yield ()
        return

    def extend(prefix: list[int], maximum: int) -> Iterable[tuple[int, ...]]:
        if len(prefix) == size:
            yield tuple(prefix)
        else:
            for block in range(maximum + 2):
                prefix.append(block)
                yield from extend(prefix, max(maximum, block))
                prefix.pop()

    yield from extend([0], 0)


COUNTERS = (
    "input_table_rows", "term_templates_generated", "native_table_evaluations",
    "semantic_vector_entries", "inspection_paths", "inspection_answer_rows",
    "selector_visits", "factorization_rows", "witness_pairs_tested",
    "witness_replay_native_calls", "witness_replay_node_reads",
    "capability_rows", "bundle_answer_tuples", "classifier_rows", "diagram_rows",
    "native_baseline_partitions_tested", "native_baseline_table_rows",
)


class Discovery:
    def __init__(self, subject: dict[str, Any], calls: int = 3, bits: int = 3):
        if type(calls) is not int or calls < 0:
            raise ValueError("calls must be a nonnegative integer.")
        if type(bits) is not int or bits < 0:
            raise ValueError("bits must be a nonnegative integer.")
        self.subject = checked_subject(subject)
        self.n = len(self.subject["elements"])
        self.operations = self.subject["operations"]
        self.calls, self.bits = calls, bits
        self.max_arity = max((op["arity"] for op in self.operations), default=0)
        self.input_ports = max(1, self.max_arity)
        self.assignments = list(itertools.product(range(self.n), repeat=self.input_ports))
        self.terms: list[dict[str, Any]] = []
        self.functions: list[tuple[int, ...]] = []
        self.by_cost: dict[int, list[int]] = {}
        self.effects: list[dict[str, Any]] = []
        self.counters = {name: 0 for name in COUNTERS}
        self.counters["input_table_rows"] = sum(len(op["table"]) for op in self.operations)

    def apply(self, operation_index: int, arguments: Sequence[int]) -> int:
        return self.operations[operation_index]["table"][table_index(arguments, self.n)]

    def generate_terms(self) -> None:
        self.by_cost[0] = []
        for input_index in range(self.input_ports):
            term_id = len(self.terms)
            self.terms.append({"kind": "input", "input_index": input_index, "calls": 0})
            self.functions.append(tuple(assignment[input_index] for assignment in self.assignments))
            self.by_cost[0].append(term_id)
        for calls in range(1, self.calls + 1):
            self.by_cost[calls] = []
            for operation_index, operation in enumerate(self.operations):
                arity = operation["arity"]
                for costs in compositions(calls - 1, arity):
                    for children in itertools.product(*(self.by_cost[cost] for cost in costs)):
                        term_id = len(self.terms)
                        self.terms.append({
                            "kind": "apply", "operation_index": operation_index,
                            "children": list(children), "calls": calls,
                        })
                        function = []
                        for assignment_index in range(len(self.assignments)):
                            arguments = [self.functions[child][assignment_index] for child in children]
                            self.counters["native_table_evaluations"] += 1
                            function.append(self.apply(operation_index, arguments))
                        self.functions.append(tuple(function))
                        self.by_cost[calls].append(term_id)
        self.counters["term_templates_generated"] = len(self.terms)
        self.counters["semantic_vector_entries"] = len(self.terms) * len(self.assignments)
        effect_ids: dict[tuple[int, ...], int] = {}
        for term_id, function in enumerate(self.functions):
            if function not in effect_ids:
                effect_ids[function] = len(self.effects)
                self.effects.append({"function": list(function), "term_ids": []})
            effect_id = effect_ids[function]
            self.terms[term_id]["effect_id"] = effect_id
            self.effects[effect_id]["term_ids"].append(term_id)
        for effect in self.effects:
            minimum = min(self.terms[i]["calls"] for i in effect["term_ids"])
            effect["minimum_calls"] = minimum
            effect["optimal_term_ids"] = [i for i in effect["term_ids"] if self.terms[i]["calls"] == minimum]

    def inspect(self, term_id: int, path: tuple[int, ...]) -> list[Any]:
        self.counters["selector_visits"] += 1
        current = term_id
        for index in path:
            self.counters["selector_visits"] += 1
            term = self.terms[current]
            if term["kind"] != "apply" or index >= len(term["children"]):
                return ["missing"]
            current = term["children"][index]
        term = self.terms[current]
        if term["kind"] == "input":
            return ["input", term["input_index"]]
        return ["operation", term["operation_index"]]

    def replay(self, term_id: int, assignment: tuple[int, ...]) -> dict[str, Any]:
        nodes = []

        def visit(current: int, path: tuple[int, ...]) -> int:
            term = self.terms[current]
            self.counters["witness_replay_node_reads"] += 1
            if term["kind"] == "input":
                value = assignment[term["input_index"]]
                nodes.append({"path": list(path), "term_id": current, "kind": "input", "input_index": term["input_index"], "value": value})
            else:
                arguments = [visit(child, path + (index,)) for index, child in enumerate(term["children"])]
                value = self.apply(term["operation_index"], arguments)
                self.counters["witness_replay_native_calls"] += 1
                nodes.append({"path": list(path), "term_id": current, "kind": "apply", "operation_index": term["operation_index"], "arguments": arguments, "value": value})
            return value

        value = visit(term_id, ())
        return {"value": value, "nodes": nodes}

    def witnesses(self, answers: list[list[Any]], include_replays: bool) -> tuple[list[int] | None, list[dict[str, Any]]]:
        best: tuple[int, int] | None = None
        pairs: list[tuple[int, int]] = []
        for effect in self.effects:
            for first, second in itertools.combinations(effect["term_ids"], 2):
                self.counters["witness_pairs_tested"] += 1
                if answers[first] == answers[second]:
                    continue
                a, b = self.terms[first]["calls"], self.terms[second]["calls"]
                rank = (max(a, b), a + b)
                if best is None or rank < best:
                    best, pairs = rank, [(first, second)]
                elif rank == best:
                    pairs.append((first, second))
        results = []
        for first, second in pairs:
            results.append({
                "term_ids": [first, second],
                "effect_id": self.terms[first]["effect_id"],
                "calls": [self.terms[first]["calls"], self.terms[second]["calls"]],
                "answers": [answers[first], answers[second]],
                "replays": [{"assignment": list(assignment), "left": self.replay(first, assignment), "right": self.replay(second, assignment)} for assignment in self.assignments] if include_replays else [],
            })
        return list(best) if best is not None else None, results

    def inspect_all_paths(self) -> tuple[list[dict[str, Any]], int | None]:
        paths = [path for depth in range(self.calls + 1) for path in itertools.product(range(self.max_arity), repeat=depth)]
        self.counters["inspection_paths"] = len(paths)
        inspections = []
        for path in paths:
            answers = [self.inspect(term_id, path) for term_id in range(len(self.terms))]
            self.counters["inspection_answer_rows"] += len(self.terms)
            seen: dict[int, list[Any]] = {}
            factors = True
            for term_id, answer in enumerate(answers):
                self.counters["factorization_rows"] += 1
                effect_id = self.terms[term_id]["effect_id"]
                if effect_id in seen and seen[effect_id] != answer:
                    factors = False
                else:
                    seen[effect_id] = answer
            inspections.append({"path": list(path), "cost": len(path) + 1, "answers": answers,
                                "factors_through_effect": factors, "selected": False,
                                "witness_rank": None, "witnesses": [], "replays_included": False})
        cheapest = min((item["cost"] for item in inspections if not item["factors_through_effect"]), default=None)
        for item in inspections:
            item["selected"] = not item["factors_through_effect"] and item["cost"] == cheapest
            item["replays_included"] = item["selected"]
            if not item["factors_through_effect"]:
                item["witness_rank"], item["witnesses"] = self.witnesses(item["answers"], item["selected"])
        return inspections, cheapest

    def make_capabilities(self, inspections: list[dict[str, Any]], strict_savings: list[int]) -> list[dict[str, Any]]:
        capabilities = []
        if strict_savings:
            capabilities.append({
                "kind": "minimum_construction",
                "answers": [term["effect_id"] for term in self.terms],
                "strict_saving_term_ids": strict_savings[:],
                "native_decoders": [{"effect_id": i, "optimal_term_ids": effect["optimal_term_ids"]} for i, effect in enumerate(self.effects)],
            })
        groups: dict[Any, list[int]] = {}
        for index, inspection in enumerate(inspections):
            if inspection["selected"]:
                groups.setdefault(frozen(inspection["answers"]), []).append(index)
        for indices in groups.values():
            capabilities.append({
                "kind": "native_inspection", "inspection_indices": indices,
                "paths": [inspections[i]["path"] for i in indices],
                "inspection_cost": inspections[indices[0]]["cost"],
                "answers": inspections[indices[0]]["answers"],
            })
        self.counters["capability_rows"] = len(capabilities) * len(self.terms)
        return capabilities

    def make_bundles(self, capabilities: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[int]]:
        bundles = []
        for mask in range(1 << len(capabilities)):
            indices = [i for i in range(len(capabilities)) if mask & (1 << i)]
            profiles: dict[Any, dict[str, Any]] = {}
            classifier = []
            for term_id in range(len(self.terms)):
                answers = [capabilities[i]["answers"][term_id] for i in indices]
                self.counters["bundle_answer_tuples"] += 1
                key = frozen(answers)
                if key not in profiles:
                    profiles[key] = {"answers": answers, "term_ids": [], "message": len(profiles)}
                profiles[key]["term_ids"].append(term_id)
                classifier.append(profiles[key]["message"])
            profile_list = list(profiles.values())
            message_count = len(profile_list)
            self.counters["classifier_rows"] += len(classifier)
            self.counters["diagram_rows"] += len(profile_list)
            bundles.append({
                "capability_indices": indices, "profiles": profile_list,
                "classifier": classifier, "message_count": message_count,
                "required_bits": fixed_width_bits(message_count),
                "feasible": message_count <= 1 << self.bits, "maximal_feasible": False,
                "obstruction_representatives": [profile["term_ids"][0] for profile in profile_list],
            })
        feasible = [i for i, bundle in enumerate(bundles) if bundle["feasible"]]
        maximal = [i for i in feasible if not any(i != j and (i & j) == i for j in feasible)]
        for i in maximal:
            bundles[i]["maximal_feasible"] = True
        return bundles, maximal

    def native_quotient_baseline(self) -> dict[str, Any]:
        congruences = []
        for partition in partitions(self.n):
            self.counters["native_baseline_partitions_tested"] += 1
            good = True
            for operation in self.operations:
                signatures: dict[tuple[int, ...], int] = {}
                for arguments, output in zip(itertools.product(range(self.n), repeat=operation["arity"]), operation["table"]):
                    self.counters["native_baseline_table_rows"] += 1
                    signature = tuple(partition[x] for x in arguments)
                    result = partition[output]
                    if signature in signatures and signatures[signature] != result:
                        good = False
                        break
                    signatures[signature] = result
                if not good:
                    break
            if good:
                congruences.append(list(partition))
        proper = [partition for partition in congruences if 1 < len(set(partition)) < self.n]
        return {
            "partition_count": self.counters["native_baseline_partitions_tested"],
            "congruences": congruences, "congruence_count": len(congruences),
            "proper_nonconstant_count": len(proper),
            "minimum_proper_nonconstant_size": min((len(set(partition)) for partition in proper), default=None),
        }

    def run(self) -> dict[str, Any]:
        self.generate_terms()
        inspections, cheapest = self.inspect_all_paths()
        strict_savings = [i for i, term in enumerate(self.terms) if term["calls"] > self.effects[term["effect_id"]]["minimum_calls"]]
        capabilities = self.make_capabilities(inspections, strict_savings)
        bundles, maximal = self.make_bundles(capabilities)
        full_index = len(bundles) - 1
        full = bundles[full_index]
        if not capabilities:
            kind = "native_baseline"
        elif full["feasible"]:
            kind = "joint"
        elif len(maximal) == 1 and bundles[maximal[0]]["capability_indices"]:
            kind = "single_feasible_offer"
        elif any(bundles[i]["capability_indices"] for i in maximal):
            kind = "clarify"
        else:
            kind = "resource_obstruction"
        baseline = self.native_quotient_baseline()
        return {
            "schema_version": 1, "subject": self.subject,
            "resources": {"calls": self.calls, "bits": self.bits, "message_capacity": 1 << self.bits},
            "input_ports": self.input_ports, "assignments": [list(x) for x in self.assignments],
            "terms": self.terms, "effects": self.effects,
            "inspections": inspections, "selected_inspection_cost": cheapest,
            "strict_saving_term_ids": strict_savings,
            "capabilities": capabilities, "bundles": bundles,
            "maximal_feasible_bundle_indices": maximal,
            "decision": {
                "kind": kind, "joint_bundle_index": full_index,
                "full_message_count": full["message_count"], "full_required_bits": full["required_bits"],
                "minimum_extra_bits_for_all_generated_promises": max(0, full["required_bits"] - self.bits),
                "maximal_feasible_bundle_indices": maximal,
                "native_record_count": len(self.terms), "full_record_bits": fixed_width_bits(len(self.terms)),
                "full_record_fits": len(self.terms) <= 1 << self.bits,
            },
            "baseline": baseline, "counters": self.counters.copy(),
            "contracts": {
                "native_construction_cost": "Each Apply contributes one plus the costs of every child reference; repeated references execute repeatedly.",
                "effect": "Full native function on all assignments to max(1, maximum native arity) input ports.",
                "inspection": "Read the native constructor/input-port label at a child path; absent positions return Missing.",
                "selection": "All least-cost native inspections that fail to factor through effect; exact duplicate answer functions are merged with paths retained.",
                "retention": "After encoding, the original construction record is unavailable; public tables and their production are separately charged.",
                "scope": "All free construction trees within the native-call bound, all node paths through that depth, and every bundle of generated capabilities.",
                "replay_scope": "All minimum witness pairs and inspection answers are retained. Explicit native step traces are emitted on every assignment for selected offered inspections only; unselected witness replays are empty.",
            },
        }


def discover(subject: dict[str, Any], calls: int = 3, bits: int = 3) -> dict[str, Any]:
    return Discovery(subject, calls, bits).run()
