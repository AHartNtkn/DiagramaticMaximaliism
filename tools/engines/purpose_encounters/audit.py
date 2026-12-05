#!/usr/bin/env python3
"""Independent exhaustive audit of bounded native constructions.

The checker imports no producer code.  It enumerates trees independently,
replays every term recursively on every assignment, and reconstructs every
evidence partition and resource bound from those native computations.
"""
from __future__ import annotations

import itertools
from typing import Any, Iterator

AST = tuple


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def freeze(value: Any) -> Any:
    if isinstance(value, list):
        return tuple(freeze(x) for x in value)
    if isinstance(value, dict):
        return tuple(sorted((k, freeze(v)) for k, v in value.items()))
    return value


def native_subject(subject: dict) -> tuple[int, list[dict], int, int]:
    require(isinstance(subject, dict), "native subject must be a dictionary")
    labels = subject.get("elements")
    require(isinstance(labels, list) and labels and all(isinstance(x, str) for x in labels), "invalid native labels")
    require(len(set(labels)) == len(labels), "native labels must be distinct")
    n = len(labels)
    operations = subject.get("operations")
    require(isinstance(operations, list), "native operations must be a list")
    for oi, op in enumerate(operations):
        require(isinstance(op, dict) and isinstance(op.get("name"), str), f"operation {oi}: invalid name")
        arity = op.get("arity")
        require(type(arity) is int and arity >= 0, f"operation {oi}: invalid arity")
        table = op.get("table")
        require(isinstance(table, list) and len(table) == n**arity, f"operation {oi}: wrong table length")
        require(all(type(x) is int and 0 <= x < n for x in table), f"operation {oi}: invalid native result")
    largest_arity = max((op["arity"] for op in operations), default=0)
    return n, operations, max(1, largest_arity), largest_arity


def native_apply(op: dict, arguments: tuple[int, ...] | list[int], n: int) -> int:
    index = 0
    for value in arguments:
        index = index * n + value
    return op["table"][index]


def independent_terms(operations: list[dict], ports: int, bound: int) -> dict[AST, int]:
    """Enumerate bounded Polish token streams, then parse each complete tree.

    This does not use the producer's call-count partitions or cached child-term
    lists. A prefix tracks only its unfilled expression positions. Native Apply
    tokens spend one call and introduce their declared number of positions.
    """
    result = {}

    def parse(tokens: tuple[tuple[str, int], ...]) -> AST:
        position = 0

        def expression() -> AST:
            nonlocal position
            kind, index = tokens[position]
            position += 1
            if kind == "input":
                return (kind, index)
            return (kind, index, tuple(expression() for _ in range(operations[index]["arity"])))

        tree = expression()
        require(position == len(tokens), "independent Polish parser left extra tokens")
        return tree

    def extend(unfilled: int, calls: int, tokens: tuple[tuple[str, int], ...]) -> None:
        if unfilled == 0:
            tree = parse(tokens)
            require(tree not in result, "independent Polish enumeration repeated a tree")
            result[tree] = calls
            return
        for port in range(ports):
            extend(unfilled - 1, calls, tokens + (("input", port),))
        if calls < bound:
            for oi, operation in enumerate(operations):
                extend(unfilled - 1 + operation["arity"], calls + 1, tokens + (("apply", oi),))

    extend(1, 0, ())
    return result


def recursive_value(tree: AST, assignment: tuple[int, ...], operations: list[dict], n: int) -> int:
    if tree[0] == "input":
        return assignment[tree[1]]
    children = tuple(recursive_value(c, assignment, operations, n) for c in tree[2])
    return native_apply(operations[tree[1]], children, n)


def inspection_answer(tree: AST, path: tuple[int, ...]) -> tuple:
    current = tree
    for child in path:
        if current[0] != "apply" or child >= len(current[2]):
            return ("missing",)
        current = current[2][child]
    return ("input", current[1]) if current[0] == "input" else ("operation", current[1])


def inspection_visits(tree: AST, path: tuple[int, ...]) -> int:
    visited = 1
    current = tree
    for child in path:
        visited += 1
        if current[0] != "apply" or child >= len(current[2]):
            break
        current = current[2][child]
    return visited


def factors(functions: list[tuple], answers: list[Any]) -> bool:
    seen = {}
    for f, answer in zip(functions, answers):
        if f in seen and seen[f] != answer:
            return False
        seen[f] = answer
    return True


def all_partitions(n: int) -> Iterator[tuple[int, ...]]:
    if n == 0:
        yield ()
        return
    values = [0] * n

    def visit(position: int, largest: int) -> Iterator[tuple[int, ...]]:
        if position == n:
            yield tuple(values)
            return
        for block in range(largest + 2):
            values[position] = block
            yield from visit(position + 1, max(largest, block))

    yield from visit(1, 0)


def canonical_partition(values: Any) -> tuple[int, ...]:
    names = {}
    result = []
    for value in values:
        key = freeze(value)
        if key not in names:
            names[key] = len(names)
        result.append(names[key])
    return tuple(result)


def independent_congruences(n: int, operations: list[dict]) -> tuple[int, set[tuple[int, ...]], int]:
    found = set()
    tested = 0
    table_rows = 0
    for partition in all_partitions(n):
        tested += 1
        compatible = True
        for op in operations:
            classes = {}
            for values in itertools.product(range(n), repeat=op["arity"]):
                table_rows += 1
                signature = tuple(partition[x] for x in values)
                result = partition[native_apply(op, values, n)]
                if signature in classes and classes[signature] != result:
                    compatible = False
                    break
                classes[signature] = result
            if not compatible:
                break
        if compatible:
            found.add(partition)
    return tested, found, table_rows


def unpack_terms(raw_terms: list[dict], operations: list[dict], ports: int) -> list[AST]:
    cache = {}
    active = set()

    def visit(index: int) -> AST:
        require(type(index) is int and 0 <= index < len(raw_terms), "invalid child term reference")
        if index in cache:
            return cache[index]
        require(index not in active, "cyclic producer term references")
        active.add(index)
        term = raw_terms[index]
        if term.get("kind") == "input":
            i = term.get("input_index")
            require(type(i) is int and 0 <= i < ports, "invalid input-port index")
            tree = ("input", i)
        else:
            require(term.get("kind") == "apply", "invalid producer term kind")
            oi = term.get("operation_index")
            require(type(oi) is int and 0 <= oi < len(operations), "invalid native operation index")
            children = term.get("children")
            require(isinstance(children, list) and len(children) == operations[oi]["arity"], "wrong native operation arity")
            tree = ("apply", oi, tuple(visit(c) for c in children))
        active.remove(index)
        cache[index] = tree
        return tree

    return [visit(i) for i in range(len(raw_terms))]


def exact_replay(term_id: int, assignment: tuple[int, ...], raw_terms: list[dict], operations: list[dict], n: int) -> dict:
    nodes = []

    def visit(index: int, path: tuple[int, ...]) -> int:
        term = raw_terms[index]
        if term["kind"] == "input":
            value = assignment[term["input_index"]]
            nodes.append({"path": list(path), "term_id": index, "kind": "input", "input_index": term["input_index"], "value": value})
        else:
            values = [visit(child, path + (i,)) for i, child in enumerate(term["children"])]
            value = native_apply(operations[term["operation_index"]], values, n)
            nodes.append({"path": list(path), "term_id": index, "kind": "apply", "operation_index": term["operation_index"], "arguments": values, "value": value})
        return value

    value = visit(term_id, ())
    return {"value": value, "nodes": nodes}


def audit(subject: dict, report: dict, calls: int | None = None, bits: int | None = None) -> dict:
    n, operations, ports, largest_arity = native_subject(subject)
    require(report.get("schema_version") == 1, "unrecognized producer schema")
    subject = {"name": subject.get("name", "Finite native algebra"),
               "elements": subject["elements"],
               "operations": [{k: op[k] for k in ("name", "arity", "table")} for op in subject["operations"]]}
    require(report.get("subject") == subject, "report subject differs from supplied native input")
    contracts = report.get("contracts")
    require(isinstance(contracts, dict), "explicit interface contracts missing")
    require(contracts.get("replay_scope") == "All minimum witness pairs and inspection answers are retained. Explicit native step traces are emitted on every assignment for selected offered inspections only; unselected witness replays are empty.", "native replay scope is not the declared selected-inspection contract")
    resources = report.get("resources")
    require(isinstance(resources, dict), "missing resource contract")
    bound = resources.get("calls")
    width = resources.get("bits")
    require(type(bound) is int and bound >= 0 and type(width) is int and width >= 0, "invalid resource contract")
    require(calls is None or calls == bound, "producer used wrong native-call bound")
    require(bits is None or bits == width, "producer used wrong message width")
    require(resources.get("message_capacity") == 1 << width, "wrong retained-message capacity")
    require(report.get("input_ports") == ports, "wrong generated input-port count")
    assignments = list(itertools.product(range(n), repeat=ports))
    require(report.get("assignments") == [list(a) for a in assignments], "native assignment enumeration differs")
    expected_terms = independent_terms(operations, ports, bound)
    raw_terms = report.get("terms")
    require(isinstance(raw_terms, list), "producer terms must be a list")
    trees = unpack_terms(raw_terms, operations, ports)
    require(len(set(trees)) == len(trees), "duplicate syntactic term record")
    require(set(trees) == set(expected_terms), "term enumeration omitted or added native syntax")
    for tree, term in zip(trees, raw_terms):
        require(term.get("calls") == expected_terms[tree], "unfolded native-call count is incorrect")
    functions = [tuple(recursive_value(tree, a, operations, n) for a in assignments) for tree in trees]
    group_indices = {}
    for i, function in enumerate(functions):
        group_indices.setdefault(function, []).append(i)
    effects = report.get("effects")
    require(isinstance(effects, list), "effects must be a list")
    effect_functions = [tuple(effect.get("function", [])) for effect in effects]
    require(len(set(effect_functions)) == len(effect_functions), "duplicated native-function effect")
    require(set(effect_functions) == set(group_indices), "native-function effect enumeration incorrect")
    effect_id_of = {f: i for i, f in enumerate(effect_functions)}
    minimum_calls = {}
    for ei, effect in enumerate(effects):
        function = effect_functions[ei]
        ids = group_indices[function]
        cost = min(raw_terms[i]["calls"] for i in ids)
        optimal = [i for i in ids if raw_terms[i]["calls"] == cost]
        require(effect.get("term_ids") == ids, "effect lists wrong native records")
        require(effect.get("minimum_calls") == cost, "wrong least native-call cost")
        require(effect.get("optimal_term_ids") == optimal, "missing or nonoptimal native implementation")
        minimum_calls[function] = cost
    for i, term in enumerate(raw_terms):
        require(term.get("effect_id") == effect_id_of[functions[i]], "term names wrong native effect")
    saving = [i for i, term in enumerate(raw_terms) if term["calls"] > minimum_calls[functions[i]]]
    require(report.get("strict_saving_term_ids") == saving, "strict-savings records are incomplete or incorrect")

    expected_paths = [path for depth in range(bound + 1) for path in itertools.product(range(largest_arity), repeat=depth)]
    inspections = report.get("inspections")
    require(isinstance(inspections, list), "inspections must be a list")
    observed_paths = [tuple(x.get("path", [])) for x in inspections]
    require(len(set(observed_paths)) == len(observed_paths) and set(observed_paths) == set(expected_paths), "native inspector path enumeration is incomplete")
    expected_answers = {path: [inspection_answer(tree, path) for tree in trees] for path in expected_paths}
    lost = {path for path in expected_paths if not factors(functions, expected_answers[path])}
    selected_cost = min((len(p) + 1 for p in lost), default=None)
    selected_paths = {p for p in lost if len(p) + 1 == selected_cost}
    require(report.get("selected_inspection_cost") == selected_cost, "wrong minimum missing-evidence inspection cost")
    witness_pairs_checked = 0
    selected_witness_pairs_checked = 0
    unselected_witness_pairs_checked = 0
    replay_node_records_checked = 0
    replay_native_calls_checked = 0
    for inspection, path in zip(inspections, observed_paths):
        answers = expected_answers[path]
        is_factor = path not in lost
        require(inspection.get("cost") == len(path) + 1, "incorrect native inspection cost")
        require(inspection.get("answers") == [list(a) for a in answers], "native inspection answers are wrong")
        require(inspection.get("factors_through_effect") is is_factor, "incorrect evidence factorization claim")
        require(inspection.get("selected") is (path in selected_paths), "cheapest missing-evidence inspectors not selected exactly")
        require(inspection.get("replays_included") is (path in selected_paths), "native inspection has incorrect explicit replay scope")
        pairs = [(i, j) for ids in group_indices.values() for i, j in itertools.combinations(ids, 2) if answers[i] != answers[j]]
        rank = min(((max(raw_terms[i]["calls"], raw_terms[j]["calls"]), raw_terms[i]["calls"] + raw_terms[j]["calls"]) for i, j in pairs), default=None)
        wanted = {tuple(sorted((i, j))) for i, j in pairs if (max(raw_terms[i]["calls"], raw_terms[j]["calls"]), raw_terms[i]["calls"] + raw_terms[j]["calls"]) == rank}
        require(inspection.get("witness_rank") == (list(rank) if rank is not None else None), "wrong shortest native witness rank")
        witnesses = inspection.get("witnesses")
        require(isinstance(witnesses, list), "native witness list missing")
        listed = [tuple(w.get("term_ids", [])) for w in witnesses]
        require(all(len(pair) == 2 and pair[0] < pair[1] for pair in listed), "native witness must use an ordered distinct record pair")
        require(len(set(listed)) == len(listed) and set(listed) == wanted, "minimum native witnesses missing, duplicated, or nonminimal")
        for w, (i, j) in zip(witnesses, listed):
            require(w.get("effect_id") == effect_id_of[functions[i]], "witness has wrong native effect")
            require(w.get("calls") == [raw_terms[i]["calls"], raw_terms[j]["calls"]], "witness native costs wrong")
            require(w.get("answers") == [list(answers[i]), list(answers[j])], "witness native inspection values wrong")
            require(functions[i] == functions[j], "native witness equality fails independent recursive function replay")
            replays = w.get("replays")
            if path in selected_paths:
                require(isinstance(replays, list) and len(replays) == len(assignments), "selected witness does not replay all native assignments")
                for replay, assignment in zip(replays, assignments):
                    require(replay.get("assignment") == list(assignment), "witness replay assignment incorrect")
                    left = exact_replay(i, assignment, raw_terms, operations, n)
                    right = exact_replay(j, assignment, raw_terms, operations, n)
                    require(replay.get("left") == left and replay.get("right") == right, "native source replay does not match recursive evaluation")
                    require(left["value"] == right["value"], "claimed witness has unequal native effects")
                    replay_node_records_checked += len(left["nodes"]) + len(right["nodes"])
                    replay_native_calls_checked += raw_terms[i]["calls"] + raw_terms[j]["calls"]
                selected_witness_pairs_checked += 1
            else:
                require(replays == [], "unselected inspection retained undeclared native step traces")
                unselected_witness_pairs_checked += 1
            witness_pairs_checked += 1

    expected_inspector_groups = {}
    for index, path in enumerate(observed_paths):
        if path in selected_paths:
            expected_inspector_groups.setdefault(tuple(expected_answers[path]), []).append(index)
    capabilities = report.get("capabilities")
    require(isinstance(capabilities, list), "capabilities must be a list")
    require(len(capabilities) == bool(saving) + len(expected_inspector_groups), "wrong count of generated capability classes")
    native_caps = []
    construction_caps = []
    for ci, capability in enumerate(capabilities):
        if capability.get("kind") == "minimum_construction":
            construction_caps.append(ci)
            require(capability.get("answers") == [effect_id_of[f] for f in functions], "minimum-construction capability has wrong answers")
            require(capability.get("strict_saving_term_ids") == saving, "construction capability has wrong strict-saving evidence")
            require(capability.get("native_decoders") == [{"effect_id": i, "optimal_term_ids": e["optimal_term_ids"]} for i, e in enumerate(effects)], "native implementation decoder is incorrect")
        elif capability.get("kind") == "native_inspection":
            answer_key = tuple(freeze(a) for a in capability.get("answers", []))
            require(answer_key in expected_inspector_groups, "inspection capability not generated by a cheapest native inspector")
            indices = expected_inspector_groups[answer_key]
            require(capability.get("inspection_indices") == indices, "equal-inspector grouping incorrect")
            require(capability.get("paths") == [list(observed_paths[i]) for i in indices], "inspection capability has wrong native paths")
            require(capability.get("inspection_cost") == selected_cost, "inspection capability charges wrong observation cost")
            native_caps.append(answer_key)
        else:
            raise AssertionError("unknown capability kind")
    require(len(construction_caps) == bool(saving), "construction offer does not match strict native work savings")
    require(len(set(native_caps)) == len(native_caps) and set(native_caps) == set(expected_inspector_groups), "inspection capabilities omit or duplicate generated evidence")

    expected_bundles = {tuple(i for i in range(len(capabilities)) if mask & (1 << i)) for mask in range(1 << len(capabilities))}
    bundles = report.get("bundles")
    require(isinstance(bundles, list), "bundles must be a list")
    indices = [tuple(bundle.get("capability_indices", [])) for bundle in bundles]
    require(len(set(indices)) == len(indices) and set(indices) == expected_bundles, "capability bundles incompletely enumerated")
    feasible_sets = []
    counts = {}
    for bundle, chosen in zip(bundles, indices):
        groups = {}
        for ti in range(len(trees)):
            profile = tuple(freeze(capabilities[ci]["answers"][ti]) for ci in chosen)
            groups.setdefault(profile, []).append(ti)
        listed_profiles = bundle.get("profiles")
        require(isinstance(listed_profiles, list), "bundle profiles missing")
        actual_profiles = {}
        message_of = {}
        for profile in listed_profiles:
            key = tuple(freeze(a) for a in profile.get("answers", []))
            require(key not in actual_profiles, "duplicate attainable profile")
            actual_profiles[key] = profile.get("term_ids")
            message = profile.get("message")
            require(type(message) is int and message not in message_of.values(), "duplicate or invalid retained message")
            message_of[key] = message
        require(actual_profiles == groups, "attainable native profile classes are incorrect")
        count = len(groups)
        require(set(message_of.values()) == set(range(count)), "retained-message alphabet is not the claimed exact-size alphabet")
        classifier = [message_of[tuple(freeze(capabilities[ci]["answers"][ti]) for ci in chosen)] for ti in range(len(trees))]
        require(bundle.get("classifier") == classifier, "native record classifier does not implement the proposed figure")
        representatives = bundle.get("obstruction_representatives")
        require(isinstance(representatives, list) and len(representatives) == count and all(type(i) is int and 0 <= i < len(trees) for i in representatives), "invalid native obstruction representative list")
        require({classifier[i] for i in representatives} == set(range(count)), "native lower-bound witnesses do not realize every required message")
        required_bits = (count - 1).bit_length()
        feasible = count <= (1 << width)
        counts[chosen] = count
        require(bundle.get("message_count") == count, "wrong exact minimum message count")
        require(bundle.get("required_bits") == required_bits, "wrong exact minimum bit count")
        require(bundle.get("feasible") is feasible, "incorrect native capability feasibility")
        if feasible:
            feasible_sets.append(set(chosen))
    maximal_indices = []
    for bi, (bundle, chosen) in enumerate(zip(bundles, indices)):
        maximal = set(chosen) in feasible_sets and not any(set(chosen) < other for other in feasible_sets)
        require(bundle.get("maximal_feasible") is maximal, "incorrect maximal feasible bundle")
        if maximal:
            maximal_indices.append(bi)
    require(report.get("maximal_feasible_bundle_indices") == maximal_indices, "maximal feasible bundle indices incorrect")
    decision = report.get("decision")
    require(isinstance(decision, dict), "design decision missing")
    full = tuple(range(len(capabilities)))
    full_index = indices.index(full)
    require(decision.get("joint_bundle_index") == full_index, "decision points to wrong joint view")
    require(decision.get("full_message_count") == counts[full], "decision gives wrong full joint message count")
    require(decision.get("full_required_bits") == (counts[full] - 1).bit_length(), "decision gives wrong full joint bit count")
    require(decision.get("minimum_extra_bits_for_all_generated_promises") == max(0, (counts[full] - 1).bit_length() - width), "decision gives wrong additional state requirement")
    require(decision.get("maximal_feasible_bundle_indices") == maximal_indices, "decision offers wrong maximal feasible bundles")
    require(decision.get("native_record_count") == len(trees), "decision misstates the raw native record count")
    require(decision.get("full_record_bits") == (len(trees) - 1).bit_length(), "decision misstates exact native-record retention cost")
    require(decision.get("full_record_fits") is (len(trees) <= (1 << width)), "decision misstates raw native-record feasibility")
    if not capabilities:
        expected_kind = "native_baseline"
    elif bundles[full_index]["feasible"]:
        expected_kind = "joint"
    elif len(maximal_indices) == 1 and bundles[maximal_indices[0]]["capability_indices"]:
        expected_kind = "single_feasible_offer"
    elif any(bundles[i]["capability_indices"] for i in maximal_indices):
        expected_kind = "clarify"
    else:
        expected_kind = "resource_obstruction"
    require(decision.get("kind") == expected_kind, "design action does not follow the capability feasibility result")

    baseline = report.get("baseline")
    require(isinstance(baseline, dict), "familiar quotient baseline missing")
    partition_count, congruences, baseline_table_rows = independent_congruences(n, operations)
    raw_congruences = baseline.get("congruences")
    require(isinstance(raw_congruences, list), "baseline congruence list missing")
    normalized = [canonical_partition(p) for p in raw_congruences]
    require(all(len(p) == n for p in raw_congruences) and len(set(normalized)) == len(normalized), "invalid baseline equivalence partitions")
    require(set(normalized) == congruences, "baseline congruence enumeration incomplete")
    proper = [p for p in congruences if 1 < len(set(p)) < n]
    require(baseline.get("partition_count") == partition_count, "baseline partition-search count incorrect")
    require(baseline.get("congruence_count") == len(congruences), "baseline congruence count incorrect")
    require(baseline.get("proper_nonconstant_count") == len(proper), "baseline proper quotient count incorrect")
    require(baseline.get("minimum_proper_nonconstant_size") == min((len(set(p)) for p in proper), default=None), "baseline quotient optimum incorrect")
    counters = report.get("counters")
    require(isinstance(counters, dict) and all(type(v) is int and v >= 0 for v in counters.values()), "producer work counters must be nonnegative integers")
    expected_counters = {
        "input_table_rows": sum(len(op["table"]) for op in operations),
        "term_templates_generated": len(trees),
        "native_table_evaluations": (len(trees) - ports) * len(assignments),
        "semantic_vector_entries": len(trees) * len(assignments),
        "inspection_paths": len(expected_paths),
        "inspection_answer_rows": len(expected_paths) * len(trees),
        "selector_visits": sum(inspection_visits(tree, path) for tree in trees for path in expected_paths),
        "factorization_rows": len(expected_paths) * len(trees),
        "witness_pairs_tested": len(lost) * sum(len(ids) * (len(ids) - 1) // 2 for ids in group_indices.values()),
        "witness_replay_native_calls": replay_native_calls_checked,
        "witness_replay_node_reads": replay_node_records_checked,
        "capability_rows": len(capabilities) * len(trees),
        "bundle_answer_tuples": len(bundles) * len(trees),
        "classifier_rows": len(bundles) * len(trees),
        "diagram_rows": sum(counts.values()),
        "native_baseline_partitions_tested": partition_count,
        "native_baseline_table_rows": baseline_table_rows,
    }
    require(counters == expected_counters, "producer work ledger does not match independently counted units")

    return {"status": "passed", "name": subject.get("name"), "calls": bound, "bits": width,
            "native_values": n, "input_ports": ports, "native_assignments": len(assignments),
            "terms": len(trees), "effects": len(effects), "strict_saving_records": len(saving),
            "inspections": len(inspections), "selected_paths": [list(p) for p in sorted(selected_paths)],
            "selected_inspection_cost": selected_cost, "native_witness_pairs_checked": witness_pairs_checked,
            "selected_witness_pairs_with_full_step_replays": selected_witness_pairs_checked,
            "unselected_witness_pairs_checked_against_complete_functions": unselected_witness_pairs_checked,
            "source_replay_node_records_checked": replay_node_records_checked,
            "independent_recursive_native_table_queries": len(assignments) * sum(expected_terms.values()),
            "capabilities": len(capabilities), "bundle_message_counts": [{"capabilities": list(c), "messages": counts[c]} for c in indices],
            "maximal_feasible_bundles": [list(indices[i]) for i in maximal_indices],
            "full_joint_messages": counts[full], "decision": expected_kind,
            "baseline_equivalence_partitions_examined": partition_count,
            "baseline_congruences": len(congruences), "baseline_proper_nonconstant_quotients": len(proper)}
