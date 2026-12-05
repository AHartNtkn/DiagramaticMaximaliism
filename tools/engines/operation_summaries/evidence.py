"""Independent checks by partition enumeration and closed-subset search."""
from __future__ import annotations

import itertools
from typing import Any, Hashable, Iterable, Iterator, Sequence





def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def canonical_partition(values: Sequence[Hashable]) -> tuple[int, ...]:
    labels: dict[Hashable, int] = {}
    answer: list[int] = []
    for value in values:
        if value not in labels:
            labels[value] = len(labels)
        answer.append(labels[value])
    return tuple(answer)


def partitions(n: int) -> Iterator[tuple[int, ...]]:
    """Restricted-growth strings; every partition appears exactly once."""
    if n == 0:
        yield ()
        return

    def extend(prefix: list[int], maximum: int) -> Iterator[tuple[int, ...]]:
        if len(prefix) == n:
            yield tuple(prefix)
            return
        for value in range(maximum + 2):
            prefix.append(value)
            yield from extend(prefix, max(maximum, value))
            prefix.pop()

    yield from extend([0], 0)


def elements_of(mask: int, n: int) -> tuple[int, ...]:
    return tuple(i for i in range(n) if mask & (1 << i))


def mask_of(values: Iterable[int]) -> int:
    mask = 0
    for value in values:
        mask |= 1 << value
    return mask


def apply_operation(operation: dict[str, Any], arguments: Sequence[int], n: int) -> int:
    index = 0
    for argument in arguments:
        index = n * index + argument
    return operation["table"][index]


def validate_subject(subject: dict[str, Any]) -> tuple[int, list[dict[str, Any]]]:
    require(isinstance(subject, dict), "subject must be a JSON object")
    labels = subject.get("elements")
    require(isinstance(labels, list) and labels, "elements must be a nonempty list")
    require(all(isinstance(label, str) for label in labels), "element labels must be strings")
    require(len(set(labels)) == len(labels), "element labels must be distinct")
    n = len(labels)
    require(n <= 16, "this exhaustive checker supports at most 16 native elements")
    operations = subject.get("operations")
    require(isinstance(operations, list), "operations must be a list")
    for oi, operation in enumerate(operations):
        require(isinstance(operation, dict), f"operation {oi} must be an object")
        arity = operation.get("arity")
        table = operation.get("table")
        require(type(arity) is int and arity >= 0, f"invalid arity in operation {oi}")
        require(isinstance(operation.get("name"), str), f"operation {oi} lacks a name")
        require(isinstance(table, list) and len(table) == n**arity, f"wrong table size in operation {oi}")
        require(all(type(x) is int and 0 <= x < n for x in table), f"invalid table entry in operation {oi}")
    return n, operations


def operation_graphs(n: int, operations: Sequence[dict[str, Any]]) -> list[list[tuple[tuple[int, ...], int]]]:
    return [
        list(zip(itertools.product(range(n), repeat=operation["arity"]), operation["table"]))
        for operation in operations
    ]


def respects_partition(partition: Sequence[int], graphs: Sequence[Sequence[tuple[tuple[int, ...], int]]]) -> bool:
    for graph in graphs:
        seen: dict[tuple[int, ...], int] = {}
        for arguments, result in graph:
            abstract_arguments = tuple(partition[x] for x in arguments)
            abstract_result = partition[result]
            previous = seen.get(abstract_arguments)
            if previous is not None and previous != abstract_result:
                return False
            seen[abstract_arguments] = abstract_result
    return True


def closed_subsets(n: int, operations: Sequence[dict[str, Any]]) -> list[int]:
    """Every subset is tested directly against the supplied operation tables."""
    nullary_mask = mask_of(operation["table"][0] for operation in operations if operation["arity"] == 0)
    nonnullary = [operation for operation in operations if operation["arity"] != 0]
    answer: list[int] = []
    for mask in range(1 << n):
        if (mask & nullary_mask) != nullary_mask:
            continue
        members = elements_of(mask, n)
        closed = True
        for operation in nonnullary:
            for arguments in itertools.product(members, repeat=operation["arity"]):
                if not (mask & (1 << apply_operation(operation, arguments, n))):
                    closed = False
                    break
            if not closed:
                break
        if closed:
            answer.append(mask)
    require((1 << n) - 1 in answer, "the full algebra must be closed")
    return answer


def group_operation(n: int, operations: Sequence[dict[str, Any]]) -> tuple[dict[str, Any], int, list[int]] | None:
    """Recognize a group using its entire multiplication table, without names."""
    for operation in operations:
        if operation["arity"] != 2:
            continue
        table = operation["table"]

        def multiply(x: int, y: int) -> int:
            return table[n * x + y]

        identities = [e for e in range(n) if all(multiply(e, x) == x == multiply(x, e) for x in range(n))]
        if len(identities) != 1:
            continue
        identity = identities[0]
        inverse: list[int] = []
        for x in range(n):
            choices = [y for y in range(n) if multiply(x, y) == identity == multiply(y, x)]
            if len(choices) != 1:
                break
            inverse.append(choices[0])
        if len(inverse) != n:
            continue
        if not all(
            multiply(multiply(x, y), z) == multiply(x, multiply(y, z))
            for x, y, z in itertools.product(range(n), repeat=3)
        ):
            continue
        return operation, identity, inverse
    return None


def exact_congruences(n: int, operations: Sequence[dict[str, Any]]) -> tuple[set[tuple[int, ...]], dict[str, int | str]]:
    graphs = operation_graphs(n, operations)
    if n <= 8:
        result: set[tuple[int, ...]] = set()
        visited = 0
        for partition in partitions(n):
            visited += 1
            if respects_partition(partition, graphs):
                result.add(partition)
        return result, {"method": "all_set_partitions", "candidate_partitions": visited}

    recognized = group_operation(n, operations)
    require(recognized is not None, "complete congruence checking above 8 elements requires a verified native group operation")
    operation, identity, inverse = recognized
    table = operation["table"]

    def multiply(x: int, y: int) -> int:
        return table[n * x + y]

    subgroups = closed_subsets(n, [{"name": "verified_identity", "arity": 0, "table": [identity]}, operation])
    result = set()
    normal_count = 0
    for subgroup in subgroups:
        members = elements_of(subgroup, n)
        if not all(
            subgroup & (1 << multiply(multiply(g, h), inverse[g]))
            for g in range(n)
            for h in members
        ):
            continue
        normal_count += 1
        cosets = [mask_of(multiply(g, h) for h in members) for g in range(n)]
        partition = canonical_partition(cosets)
        if respects_partition(partition, graphs):
            result.add(partition)
    return result, {
        "method": "all_subsets_then_verified_group_cosets",
        "candidate_subsets": 1 << n,
        "subgroups": len(subgroups),
        "normal_subgroups": normal_count,
    }


def validate_partition(value: Any, n: int, where: str) -> tuple[int, ...]:
    require(isinstance(value, list) and len(value) == n, f"{where}: wrong partition length")
    require(all(type(x) is int and x >= 0 for x in value), f"{where}: invalid class indices")
    require(set(value) == set(range(len(set(value)))), f"{where}: class indices must be consecutive")
    return tuple(value)


def closure_from_closed_sets(seeds: Iterable[int], subalgebras: Sequence[int], n: int) -> int:
    seed_mask = mask_of(seeds)
    intersection = (1 << n) - 1
    found = False
    for subalgebra in subalgebras:
        if (subalgebra & seed_mask) == seed_mask:
            intersection &= subalgebra
            found = True
    require(found, "no closed superset of the chosen native values")
    return intersection


def inspect_quotient(
    subject: dict[str, Any],
    quotient: dict[str, Any],
    subalgebras: Sequence[int],
) -> dict[str, Any]:
    n, operations = validate_subject(subject)
    partition = validate_partition(quotient.get("partition"), n, "quotient")
    k = len(set(partition))
    expected_classes = [[x for x in range(n) if partition[x] == c] for c in range(k)]
    require(quotient.get("classes") == expected_classes, "quotient classes do not match its partition")
    qoperations = quotient.get("operations")
    require(isinstance(qoperations, list) and len(qoperations) == len(operations), "wrong quotient operation list")
    for oi, (operation, qoperation) in enumerate(zip(operations, qoperations)):
        require(qoperation.get("name") == operation["name"], f"quotient operation {oi} name mismatch")
        require(qoperation.get("arity") == operation["arity"], f"quotient operation {oi} arity mismatch")
        expected_table = [
            partition[apply_operation(operation, [expected_classes[c][0] for c in arguments], n)]
            for arguments in itertools.product(range(k), repeat=operation["arity"])
        ]
        require(qoperation.get("table") == expected_table, f"wrong quotient table for operation {oi}")

    transversals = quotient.get("transversals")
    require(isinstance(transversals, list), "transversals must be a list")
    expected_transversals = set(itertools.product(*expected_classes))
    listed_transversals: set[tuple[int, ...]] = set()
    closures: list[int] = []
    sections: list[int] = []
    constant_preserving_count = 0
    equation_instances_checked = 0
    for ti, transversal in enumerate(transversals):
        reps = transversal.get("representatives")
        require(isinstance(reps, list) and len(reps) == k, f"transversal {ti}: wrong representative count")
        require(all(type(x) is int and 0 <= x < n and partition[x] == c for c, x in enumerate(reps)), f"transversal {ti}: representative in wrong class")
        require(tuple(reps) not in listed_transversals, f"duplicate transversal {ti}")
        listed_transversals.add(tuple(reps))
        closure = closure_from_closed_sets(reps, subalgebras, n)
        require(transversal.get("closure") == list(elements_of(closure, n)), f"transversal {ti}: wrong generated subalgebra")
        closures.append(closure)

        constant_preserving = all(
            reps[partition[operation["table"][0]]] == operation["table"][0]
            for operation in operations
            if operation["arity"] == 0
        )
        require(transversal.get("constant_preserving") is constant_preserving, f"transversal {ti}: wrong constant-preservation flag")
        constant_preserving_count += int(constant_preserving)

        failures: list[dict[str, Any]] = []
        for oi, (operation, qoperation) in enumerate(zip(operations, qoperations)):
            for arguments in itertools.product(range(k), repeat=operation["arity"]):
                equation_instances_checked += 1
                source_result = apply_operation(operation, [reps[c] for c in arguments], n)
                selected_result = reps[apply_operation(qoperation, arguments, k)]
                if source_result != selected_result:
                    failures.append({
                        "operation_index": oi,
                        "arguments": list(arguments),
                        "source_result": source_result,
                        "selected_result": selected_result,
                    })
        is_section = not failures
        require(transversal.get("is_section") is is_section, f"transversal {ti}: wrong section flag")
        obstruction = transversal.get("obstruction")
        if is_section:
            sections.append(ti)
            require(obstruction is None, f"transversal {ti}: a section has an obstruction")
        else:
            require(isinstance(obstruction, dict), f"transversal {ti}: missing section obstruction")
            require(any(all(obstruction.get(key) == value for key, value in failure.items()) for failure in failures), f"transversal {ti}: obstruction is not a violated native equation")

    require(listed_transversals == expected_transversals, "transversal enumeration is incomplete")
    require(closures, "a nonempty quotient must have a transversal")
    minimum = min(mask.bit_count() for mask in closures)
    require(quotient.get("minimum_closure_size") == minimum, "wrong minimum generated-subalgebra size")
    minimum_indices = [i for i, mask in enumerate(closures) if mask.bit_count() == minimum]
    require(quotient.get("minimum_transversal_indices") == minimum_indices, "wrong list of minimum transversals")
    require(quotient.get("section_indices") == sections, "wrong list of sections")

    surjective_subalgebras = [
        mask for mask in subalgebras
        if {partition[x] for x in elements_of(mask, n)} == set(range(k))
    ]
    independent_minimum = min(mask.bit_count() for mask in surjective_subalgebras)
    require(minimum == independent_minimum, "transversal minimum disagrees with independent surjective-subalgebra minimum")
    minimum_subalgebras = {mask for mask in surjective_subalgebras if mask.bit_count() == minimum}
    require({closures[i] for i in minimum_indices} == minimum_subalgebras, "minimum transversals omit a minimum surjective subalgebra")

    realizations = quotient.get("realizations")
    require(isinstance(realizations, list), "realizations must be a list")
    observed_realizations: set[int] = set()
    for ri, realization in enumerate(realizations):
        members = realization.get("elements")
        require(isinstance(members, list) and members == sorted(set(members)), f"realization {ri}: invalid native element list")
        require(all(type(x) is int and 0 <= x < n for x in members), f"realization {ri}: invalid native element index")
        mask = mask_of(members)
        require(mask not in observed_realizations, "duplicate minimum realization")
        observed_realizations.add(mask)
        require(realization.get("quotient_projection") == [partition[x] for x in members], f"realization {ri}: wrong quotient projection")
        roperations = realization.get("operations")
        require(isinstance(roperations, list) and len(roperations) == len(operations), f"realization {ri}: wrong operation count")
        for oi, (operation, roperation) in enumerate(zip(operations, roperations)):
            require(roperation.get("name") == operation["name"] and roperation.get("arity") == operation["arity"], f"realization {ri}: operation metadata mismatch")
            expected = [apply_operation(operation, arguments, n) for arguments in itertools.product(members, repeat=operation["arity"])]
            require(roperation.get("table") == expected, f"realization {ri}: wrong native operation table {oi}")
            require(all(x in members for x in expected), f"realization {ri}: operation not closed")
    require(observed_realizations == minimum_subalgebras, "realization list is not exactly the set of minimum surjective subalgebras")
    return {
        "partition": list(partition),
        "classes": k,
        "transversals": len(transversals),
        "constant_preserving_transversals": constant_preserving_count,
        "minimum_closure_size": minimum,
        "minimum_transversals": len(minimum_indices),
        "sections": len(sections),
        "minimum_realizations": len(realizations),
        "section_equations_checked": equation_instances_checked,
    }


def audit(subject: dict[str, Any], output: dict[str, Any]) -> dict[str, Any]:
    n, operations = validate_subject(subject)
    require(output.get("schema_version") == 1, "unknown producer schema version")
    require(output.get("subject") == subject, "output does not identify the exact input subject")
    expected_congruences, congruence_method = exact_congruences(n, operations)
    actual = output.get("congruences")
    require(isinstance(actual, list), "congruences must be a list")
    listed = [canonical_partition(validate_partition(p, n, "congruence")) for p in actual]
    require(len(set(listed)) == len(listed), "duplicate congruence")
    require(set(listed) == expected_congruences, "congruence enumeration is incomplete or incorrect")
    proper = [p for p in expected_congruences if 1 < len(set(p)) < n]
    minimum_quotient_size = min((len(set(p)) for p in proper), default=None)
    require(output.get("minimum_quotient_size") == minimum_quotient_size, "wrong minimum proper nonconstant quotient size")
    expected_selected = {p for p in proper if len(set(p)) == minimum_quotient_size}
    quotients = output.get("quotients")
    require(isinstance(quotients, list), "quotients must be a list")
    selected = [canonical_partition(validate_partition(q.get("partition"), n, "selected quotient")) for q in quotients]
    require(len(set(selected)) == len(selected), "duplicate selected quotient")
    require(set(selected) == expected_selected, "selected quotients are not exactly the smallest proper nonconstant quotients")
    subalgebras = closed_subsets(n, operations)
    reports = [inspect_quotient(subject, quotient, subalgebras) for quotient in quotients]
    expected_joints: dict[tuple[int, ...], list[list[int]]] = {}
    for i, j in itertools.combinations(range(len(quotients)), 2):
        paired = list(zip(quotients[i]["partition"], quotients[j]["partition"]))
        joint_partition = canonical_partition(paired)
        expected_joints.setdefault(joint_partition, []).append([i, j])
    joints = output.get("generated_joint_views")
    require(isinstance(joints, list), "generated_joint_views must be a list")
    listed_joints = [canonical_partition(validate_partition(q.get("partition"), n, "joint quotient")) for q in joints]
    require(len(set(listed_joints)) == len(listed_joints), "duplicate generated joint view")
    require(set(listed_joints) == set(expected_joints), "generated joint views are not exactly the distinct pairwise intersections")
    joint_reports = []
    for joint in joints:
        joint_partition = tuple(joint["partition"])
        canonical = canonical_partition(joint_partition)
        pairs = joint.get("source_quotient_pairs")
        require(pairs == expected_joints[canonical], "joint view has incorrect source quotient pairs")
        k_joint = len(set(joint_partition))
        expected_factors = []
        for qi, quotient in enumerate(quotients):
            projection: list[int] = []
            factors = True
            for c in range(k_joint):
                values = {quotient["partition"][x] for x in range(n) if joint_partition[x] == c}
                if len(values) != 1:
                    factors = False
                    break
                projection.append(next(iter(values)))
            if factors:
                expected_factors.append({"quotient_index": qi, "projection": projection})
        require(joint.get("factor_projections") == expected_factors, "joint view has incorrect or incomplete factor projections")
        checked = inspect_quotient(subject, joint, subalgebras)
        checked["source_quotient_pairs"] = pairs
        checked["factor_count"] = len(expected_factors)
        joint_reports.append(checked)
    return {
        "name": subject.get("name", ""),
        "native_elements": n,
        "congruence_count": len(expected_congruences),
        "congruence_audit": congruence_method,
        "subalgebra_candidate_subsets": 1 << n,
        "subalgebra_count": len(subalgebras),
        "minimum_quotient_size": minimum_quotient_size,
        "selected_quotient_count": len(quotients),
        "quotients": reports,
        "generated_joint_view_count": len(joints),
        "generated_joint_views": joint_reports,
        "status": "passed",
    }
