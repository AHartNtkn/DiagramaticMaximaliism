#!/usr/bin/env python3
"""Independent exact mathematical verifier for Q114 reports.

The verifier imports neither the auditor nor its geometry module.  It decides
finite support languages with paired subset automata and exact probabilistic
equivalence with an invariant row space.  LP claims require primal/dual or
Farkas certificates, checked against equations reconstructed from the input.
"""

from collections import deque
from fractions import Fraction
from itertools import combinations, product
import json
import re
import sys


class Invalid(ValueError):
    """A malformed input or mathematically false certificate."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def rational(value, location="rational"):
    """Read a JSON integer or an integer/rational string, never float/bool."""
    if type(value) is int:
        return Fraction(value)
    require(type(value) is str and
            re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value) is not None,
            location + ": expected integer or rational string")
    try:
        if "/" in value:
            numerator, denominator = value.split("/")
            return Fraction(int(numerator), int(denominator))
        return Fraction(int(value))
    except (ZeroDivisionError, ValueError) as exc:
        raise Invalid(location + ": invalid rational") from exc


def integers(value, location="integer"):
    require(type(value) is int, location + ": expected integer")
    return value


def list_of(value, location):
    require(type(value) is list, location + ": expected list")
    return value


def mapping(value, location):
    require(type(value) is dict, location + ": expected mapping")
    return value


def fields(value, required, optional=(), location="record"):
    mapping(value, location)
    required, optional = set(required), set(optional)
    require(required <= set(value), location + ": missing fields " +
            ", ".join(sorted(required - set(value))))
    require(set(value) <= required | optional,
            location + ": unrecognized fields " +
            ", ".join(sorted(set(value) - required - optional)))


def numeric_list(values, length=None, location="vector"):
    list_of(values, location)
    if length is not None:
        require(len(values) == length, location + ": wrong length")
    return [rational(x, location) for x in values]


def stochastic_matrix(raw, n, location="kernel"):
    list_of(raw, location)
    require(len(raw) == n, location + ": wrong row count")
    rows = [numeric_list(row, n, location) for row in raw]
    for i, row in enumerate(rows):
        require(all(q >= 0 for q in row), location + ": negative entry")
        require(sum(row) == 1,
                location + ": row " + str(i) + " does not sum to one")
    return rows


def partition_indices(raw, names, location="partition"):
    list_of(raw, location)
    name_to_index = {name: i for i, name in enumerate(names)}
    require(len(name_to_index) == len(names), "state names must be distinct")
    blocks, used = [], set()
    for block in raw:
        list_of(block, location)
        require(block, location + ": empty block")
        current = []
        for name in block:
            require(name in name_to_index, location + ": unknown state")
            i = name_to_index[name]
            require(i not in used, location + ": repeated state")
            used.add(i)
            current.append(i)
        blocks.append(frozenset(current))
    require(used == set(range(len(names))), location + ": states omitted")
    return frozenset(blocks)


def group_equal(values):
    """Partition indices by equality, without depending on hashable labels."""
    blocks = []
    for i, value in enumerate(values):
        for block in blocks:
            if value == values[next(iter(block))]:
                block.add(i)
                break
        else:
            blocks.append({i})
    return frozenset(map(frozenset, blocks))


def apply_row(row, matrix):
    return [sum(row[i] * matrix[i][j] for i in range(len(row)))
            for j in range(len(row))]


def insert_basis(row, basis):
    """Independent row reduction; basis maps leading coordinate to row."""
    reduced = list(row)
    for pivot in sorted(basis):
        multiplier = reduced[pivot]
        if multiplier:
            reduced = [a - multiplier * b
                       for a, b in zip(reduced, basis[pivot])]
    for pivot, entry in enumerate(reduced):
        if entry:
            basis[pivot] = [x / entry for x in reduced]
            return True
    return False


def observation_operators(kernels, observations):
    alphabet = []
    distinct = []
    for value in observations:
        if value not in distinct:
            distinct.append(value)
    for action in kernels:
        matrix = kernels[action]
        for label in distinct:
            operator = [[entry if observations[j] == label else Fraction(0)
                         for j, entry in enumerate(row)] for row in matrix]
            alphabet.append((action, label, operator))
    return alphabet


def probabilistic_equal(i, j, observations, kernels):
    """All finite action/observation word probabilities agree."""
    if observations[i] != observations[j]:
        return False
    n = len(observations)
    initial = [Fraction(int(k == i) - int(k == j)) for k in range(n)]
    queue, basis = deque([initial]), {}
    alphabet = observation_operators(kernels, observations)
    while queue:
        row = queue.popleft()
        if sum(row):
            return False
        if insert_basis(row, basis):
            for _, _, matrix in alphabet:
                queue.append(apply_row(row, matrix))
    return True


def support_equal(i, j, observations, relations):
    """Exact equality of finite observation languages by paired subsets."""
    if observations[i] != observations[j]:
        return False
    labels = []
    for label in observations:
        if label not in labels:
            labels.append(label)
    start = (frozenset([i]), frozenset([j]))
    queue, seen = deque([start]), {start}
    while queue:
        left, right = queue.popleft()
        for relation in relations.values():
            left_next = set().union(*(relation[s] for s in left)) if left else set()
            right_next = set().union(*(relation[s] for s in right)) if right else set()
            for label in labels:
                pair = (frozenset(s for s in left_next if observations[s] == label),
                        frozenset(s for s in right_next if observations[s] == label))
                if bool(pair[0]) != bool(pair[1]):
                    return False
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
    return True


def equivalence_partition(n, equal):
    blocks = []
    for i in range(n):
        for block in blocks:
            if equal(i, next(iter(block))):
                block.add(i)
                break
        else:
            blocks.append({i})
    return frozenset(map(frozenset, blocks))


def kernel_support(kernels):
    return {name: [frozenset(j for j, p in enumerate(row) if p > 0)
                   for row in matrix] for name, matrix in kernels.items()}


def stable_refinement(initial, kernels=(), relations=()):
    """Least refinement stable under all specified transition signatures."""
    blocks = frozenset(map(frozenset, initial))
    while True:
        refined = refinement_round(blocks, kernels, relations)
        if refined == blocks:
            return blocks
        blocks = refined


def refinement_round(blocks, kernels=(), relations=()):
    ordered = sorted(blocks, key=lambda b: min(b))
    signatures = {}
    for block_number, block in enumerate(ordered):
        for state in block:
            signature = [block_number]
            for matrix in kernels:
                signature.extend(sum(matrix[state][j] for j in target)
                                 for target in ordered)
            for relation in relations:
                signature.extend(bool(relation[state] & target)
                                 for target in ordered)
            signatures[state] = tuple(signature)
    return group_equal([signatures[i] for i in range(len(signatures))])


def is_stable(blocks, kernels=(), relations=()):
    return stable_refinement(blocks, kernels, relations) == blocks


def trace_probability(state, observations, kernels, initial_label, word):
    if observations[state] != initial_label:
        return Fraction(0)
    row = [Fraction(int(i == state)) for i in range(len(observations))]
    for action, label in word:
        require(action in kernels, "trace uses an unknown action")
        row = apply_row(row, kernels[action])
        row = [x if observations[i] == label else Fraction(0)
               for i, x in enumerate(row)]
    return sum(row)


def trace_possible(state, observations, relations, initial_label, word):
    current = {state} if observations[state] == initial_label else set()
    for action, label in word:
        require(action in relations, "trace uses an unknown action")
        reached = set().union(*(relations[action][s] for s in current)) if current else set()
        current = {s for s in reached if observations[s] == label}
    return bool(current)


def read_box(raw, dimension=None, location="box"):
    fields(raw, ["lo", "hi"], ["lo_closed", "hi_closed"], location)
    lo = numeric_list(raw["lo"], dimension, location + ".lo")
    require(lo, location + ": zero dimension")
    hi = numeric_list(raw["hi"], len(lo), location + ".hi")
    low_flags = raw.get("lo_closed", [True] * len(lo))
    high_flags = raw.get("hi_closed", [True] * len(lo))
    require(type(low_flags) is list and len(low_flags) == len(lo), location + ": invalid lo_closed")
    require(type(high_flags) is list and len(high_flags) == len(lo), location + ": invalid hi_closed")
    require(all(type(flag) is bool for flag in low_flags + high_flags),
            location + ": endpoint flags must be booleans")
    result = []
    for a, b, ac, bc in zip(lo, hi, low_flags, high_flags):
        require(a <= b and (a < b or (ac and bc)), location + ": empty interval")
        result.append((a, b, ac, bc))
    return tuple(result)


def point_in_box(point, box):
    return len(point) == len(box) and all(
        (a < x or (ac and a == x)) and (x < b or (bc and x == b))
        for x, (a, b, ac, bc) in zip(point, box))


def interval_gap(first, second):
    a, b, ac, bc = first
    c, d, cc, dc = second
    if b <= c:
        return c - b, bool(bc and cc)
    if d <= a:
        return a - d, bool(dc and ac)
    return Fraction(0), True


def box_distance(first, second, metric):
    require(len(first) == len(second), "box dimensions differ")
    require(metric in ("linf", "l2_squared"), "unknown metric")
    distances = [interval_gap(a, b) for a, b in zip(first, second)]
    if metric == "linf":
        value = max(gap for gap, _ in distances)
        attained = all(attained for gap, attained in distances if gap == value)
    else:
        value = sum(gap * gap for gap, _ in distances)
        attained = all(attained for _, attained in distances)
    return value, attained


def union_distance(first, second, metric):
    best, attained = None, False
    for a in first:
        for b in second:
            value, achieved = box_distance(a, b, metric)
            if best is None or value < best:
                best, attained = value, achieved
            elif value == best:
                attained = attained or achieved
    return best, attained


def point_distance(first, second, metric):
    require(len(first) == len(second) and first, "point dimensions differ or are zero")
    if metric == "linf":
        return max(abs(a - b) for a, b in zip(first, second))
    require(metric == "l2_squared", "unknown metric")
    return sum((a - b) ** 2 for a, b in zip(first, second))


def balls_meet(distance, attained, threshold):
    return distance is not None and (distance < threshold or
                                    (distance == threshold and attained))


def boxes_intersect(first, second):
    return box_distance(first, second, "linf") == (Fraction(0), True)


def region_atoms(regions):
    """Independent endpoint-grid decomposition of a finite box arrangement.

    Every generated cell is a product of singleton endpoints and open
    intervals between consecutive endpoints.  Membership in each input box
    is constant on such a cell.  The iterator omits the unbounded exterior,
    which is irrelevant for inclusion between finite unions of bounded boxes.
    """
    boxes = [box for region in regions for box in region]
    if not boxes:
        return
    dimension = len(boxes[0])
    axes = []
    for coordinate in range(dimension):
        values = sorted({x for box in boxes for x in box[coordinate][:2]})
        cells = []
        for i, value in enumerate(values):
            cells.append((value, value, True, True))
            if i + 1 < len(values):
                cells.append((value, values[i + 1], False, False))
        axes.append(cells)
    yield from product(*axes)


def midpoint(box):
    return tuple((a + b) / 2 for a, b, _, _ in box)


def union_covers_box(region, target):
    for atom in region_atoms([region, [target]]):
        sample = midpoint(atom)
        if point_in_box(sample, target) and not any(point_in_box(sample, box) for box in region):
            return False
    return True


def region_equal(first, second):
    for atom in region_atoms([first, second]):
        sample = midpoint(atom)
        if any(point_in_box(sample, box) for box in first) != \
                any(point_in_box(sample, box) for box in second):
            return False
    return True


def check_distance_record(raw, expected, location):
    fields(raw, ["value", "attained", "endpoint_safe"], location=location)
    value, attained = expected
    require(type(raw["attained"]) is bool and type(raw["endpoint_safe"]) is bool,
            location + ": flags must be boolean")
    if value is None:
        require(raw["value"] == "infinity" and raw["attained"] is False and
                raw["endpoint_safe"] is True, location + ": incorrect infinite threshold")
    else:
        require(rational(raw["value"], location) == value,
                location + ": incorrect distance infimum")
        require(raw["attained"] == attained,
                location + ": incorrect endpoint attainment")
        require(raw["endpoint_safe"] == (not attained),
                location + ": incorrect endpoint safety")


def check_boolean(raw, expected, location):
    require(type(raw) is bool and raw == expected, location + ": incorrect boolean claim")


def named_list(raw, length=None, location="names"):
    list_of(raw, location)
    require(all(type(x) is str for x in raw), location + ": names must be strings")
    if length is not None:
        require(len(raw) == length, location + ": wrong number of names")
    return list(raw)


def parse_system(raw):
    fields(raw, ["kind", "states", "observations", "transitions", "base_actions"],
           ["coupled_actions", "coupled_observations", "views",
            "repair_requests", "channel_requests", "tasks"], "system")
    require(raw["kind"] in ("markov", "relation"), "system: unknown kind")
    states = named_list(raw["states"], location="states")
    require(states and len(set(states)) == len(states), "states must be nonempty and distinct")
    n = len(states)
    observations = named_list(raw["observations"], n, "observations")
    transitions = mapping(raw["transitions"], "transitions")
    require(all(type(name) is str for name in transitions), "transition names must be strings")
    kernels, relations = {}, {}
    if raw["kind"] == "markov":
        kernels = {name: stochastic_matrix(rows, n, "transition " + name)
                   for name, rows in transitions.items()}
        relations = kernel_support(kernels)
    else:
        indices = {name: i for i, name in enumerate(states)}
        for name, rows in transitions.items():
            list_of(rows, "transition " + name)
            require(len(rows) == n, "relation row count differs from state count")
            relation = []
            for row in rows:
                named_list(row, location="relation row")
                require(len(set(row)) == len(row), "relation row repeats a destination")
                require(all(x in indices for x in row), "relation has unknown destination")
                relation.append(frozenset(indices[x] for x in row))
            relations[name] = relation
    base_actions = named_list(raw.get("base_actions", list(transitions)), location="base_actions")
    coupled_actions = named_list(raw.get("coupled_actions", []), location="coupled_actions")
    require(len(set(base_actions)) == len(base_actions) and
            len(set(coupled_actions)) == len(coupled_actions), "action lists contain duplicates")
    require(all(a in transitions for a in base_actions + coupled_actions), "unknown protocol action")
    extended_actions = list(dict.fromkeys(base_actions + coupled_actions))
    extended_observations = observations
    if "coupled_observations" in raw:
        coupled = named_list(raw["coupled_observations"], n, "coupled_observations")
        extended_observations = [json.dumps([a, b], separators=(",", ":"), ensure_ascii=False)
                                 for a, b in zip(observations, coupled)]
    views = mapping(raw.get("views", {}), "views")
    views = {name: named_list(labels, n, "view " + name) for name, labels in views.items()}
    list_of(raw.get("repair_requests", []), "repair_requests")
    list_of(raw.get("channel_requests", []), "channel_requests")
    return {"raw": raw, "kind": raw["kind"], "states": states, "n": n,
            "observations": observations, "extended_observations": extended_observations,
            "kernels": kernels, "relations": relations, "base_actions": base_actions,
            "extended_actions": extended_actions, "views": views}


def ordered_partition(raw, names, location):
    partition_indices(raw, names, location)
    lookup = {name: i for i, name in enumerate(names)}
    return [frozenset(lookup[name] for name in block) for block in raw]


def check_refinement_steps(raw, initial, final, names, kernels, relations, location):
    list_of(raw, location)
    require(raw, location + ": stages omitted")
    stages = [partition_indices(stage, names, location) for stage in raw]
    require(stages[0] == initial, location + ": wrong initial partition")
    for previous, current in zip(stages, stages[1:]):
        require(current != previous, location + ": repeated stage")
        require(current == refinement_round(previous, kernels, relations),
                location + ": stage is not one exact signature refinement")
    require(stages[-1] == final and is_stable(final, kernels, relations),
            location + ": final stage is not the stable refinement")


def check_views(context, report):
    fields(report, context["views"], location="view reports")
    names = context["states"]
    for view, labels in context["views"].items():
        entry = report[view]
        fields(entry, ["base_partition", "transitions", "simultaneous_refinement", "simultaneous_steps"],
               location="view " + view)
        base = group_equal(labels)
        require(partition_indices(entry["base_partition"], names) == base, "view base partition is incorrect")
        fields(entry["transitions"], context["relations"], location="view transitions")
        for action in context["relations"]:
            audit = entry["transitions"][action]
            fields(audit, ["commutes", "counterexample", "refinement", "refinement_steps", "quotient"],
                   location="transition view audit")
            kernels = [context["kernels"][action]] if context["kind"] == "markov" else []
            relations = [context["relations"][action]] if context["kind"] == "relation" else []
            expected = stable_refinement(base, kernels, relations)
            commuting = is_stable(base, kernels, relations)
            check_boolean(audit["commutes"], commuting, "commutation")
            final = partition_indices(audit["refinement"], names)
            require(final == expected, "reported enrichment is not the least stable refinement")
            check_refinement_steps(audit["refinement_steps"], base, final, names,
                                   kernels, relations, "refinement stages")
            if commuting:
                require(audit["counterexample"] is None, "commuting view has a counterexample")
            else:
                witness = audit["counterexample"]
                fields(witness, ["states", "target_block", "left", "right"], location="commutation counterexample")
                pair = named_list(witness["states"], 2, "counterexample states")
                require(pair[0] in names and pair[1] in names and pair[0] != pair[1], "invalid counterexample pair")
                i, j = map(names.index, pair)
                require(labels[i] == labels[j], "counterexample states have different view labels")
                target_names = named_list(witness["target_block"], location="target block")
                require(len(set(target_names)) == len(target_names) and all(x in names for x in target_names),
                        "invalid counterexample target block")
                target = frozenset(names.index(name) for name in target_names)
                require(target in base, "counterexample target is not an original view fibre")
                if kernels:
                    left = sum(kernels[0][i][t] for t in target)
                    right = sum(kernels[0][j][t] for t in target)
                    require(rational(witness["left"]) == left and rational(witness["right"]) == right,
                            "counterexample block masses are incorrect")
                else:
                    left = bool(relations[0][i] & target)
                    right = bool(relations[0][j] & target)
                    check_boolean(witness["left"], left, "counterexample left reachability")
                    check_boolean(witness["right"], right, "counterexample right reachability")
                require(left != right, "commutation counterexample does not separate")
            ordered = ordered_partition(audit["refinement"], names, "refined partition")
            if kernels:
                quotient = stochastic_matrix(audit["quotient"], len(ordered), "quotient")
                for b, block in enumerate(ordered):
                    for state in block:
                        require(quotient[b] == [sum(kernels[0][state][j] for j in target) for target in ordered],
                                "quotient does not satisfy pushforward commutation")
            else:
                quotient = list_of(audit["quotient"], "relation quotient")
                require(len(quotient) == len(ordered), "wrong relation quotient row count")
                for b, block in enumerate(ordered):
                    list_of(quotient[b], "relation quotient row")
                    require(all(type(j) is int and 0 <= j < len(ordered) for j in quotient[b]) and
                            len(set(quotient[b])) == len(quotient[b]), "invalid relation quotient row")
                    for state in block:
                        expected_row = {j for j, target in enumerate(ordered) if relations[0][state] & target}
                        require(set(quotient[b]) == expected_row, "relation quotient does not commute")
        kernels = list(context["kernels"].values())
        relations = list(context["relations"].values()) if context["kind"] == "relation" else []
        final = partition_indices(entry["simultaneous_refinement"], names)
        require(final == stable_refinement(base, kernels, relations), "simultaneous enrichment is not least")
        check_refinement_steps(entry["simultaneous_steps"], base, final, names,
                               kernels, relations, "simultaneous stages")


def reachable_features(observations, relations, actions):
    features = []
    for start in range(len(observations)):
        reached, queue = {start}, deque([start])
        while queue:
            state = queue.popleft()
            for action in actions:
                for target in relations[action][state]:
                    if target not in reached:
                        reached.add(target)
                        queue.append(target)
        features.append((observations[start], frozenset(observations[i] for i in reached)))
    return features


def parse_word(raw, actions, observations, location):
    word_actions = named_list(raw["actions"], location=location + ".actions")
    word_observations = named_list(raw["observations"], len(word_actions) + 1, location + ".observations")
    require(all(action in actions for action in word_actions), location + ": unavailable action")
    require(all(label in observations for label in word_observations), location + ": unknown observation label")
    return word_observations[0], list(zip(word_actions, word_observations[1:]))


def check_separators(raw, partition, names, observations, transitions, probabilistic):
    list_of(raw, "separators")
    block_of = {i: block for block in partition for i in block}
    required_pairs = {(i, j) for i, j in combinations(range(len(names)), 2) if block_of[i] != block_of[j]}
    seen = set()
    for separator in raw:
        fields(separator, ["states", "actions", "observations", "left", "right"], location="separator")
        pair = named_list(separator["states"], 2, "separator states")
        require(all(name in names for name in pair), "separator names unknown state")
        i, j = map(names.index, pair)
        require(i < j and (i, j) in required_pairs and (i, j) not in seen,
                "separator pair is repeated, reversed, or not separated by the partition")
        seen.add((i, j))
        initial, word = parse_word(separator, transitions, observations, "separator")
        if probabilistic:
            left = trace_probability(i, observations, transitions, initial, word)
            right = trace_probability(j, observations, transitions, initial, word)
            require(rational(separator["left"]) == left and rational(separator["right"]) == right,
                    "separator probabilities are incorrect")
        else:
            left = trace_possible(i, observations, transitions, initial, word)
            right = trace_possible(j, observations, transitions, initial, word)
            check_boolean(separator["left"], left, "separator left support")
            check_boolean(separator["right"], right, "separator right support")
        require(left != right, "trace does not separate the states")
    require(seen == required_pairs, "separators omitted for distinct equivalence classes")


def is_in_span(vector, basis):
    temporary = {key: list(row) for key, row in basis.items()}
    return not insert_basis(vector, temporary)


def check_trace_basis(raw, observations, kernels):
    list_of(raw, "trace basis")
    n, basis = len(observations), {}
    for witness in raw:
        fields(witness, ["actions", "observations", "values"], location="trace basis vector")
        initial, word = parse_word(witness, kernels, observations, "basis word")
        expected = [trace_probability(i, observations, kernels, initial, word) for i in range(n)]
        values = numeric_list(witness["values"], n, "trace basis values")
        require(values == expected, "trace basis values do not equal word probabilities")
        require(insert_basis(values, basis), "reported trace basis is linearly dependent")
    for label in dict.fromkeys(observations):
        require(is_in_span([Fraction(int(o == label)) for o in observations], basis),
                "trace basis omits an initial-observation vector")
    vectors = list(basis.values())
    for vector in vectors:
        for matrix in kernels.values():
            preceding = [sum(row[j] * vector[j] for j in range(n)) for row in matrix]
            for label in dict.fromkeys(observations):
                masked = [value if observations[i] == label else Fraction(0)
                          for i, value in enumerate(preceding)]
                require(is_in_span(masked, basis), "trace basis is not invariant under an observation/action step")


def check_epistemic(context, report):
    fields(report, ["possibilistic", "distributional"], location="epistemic report")
    observations, names = context["observations"], context["states"]
    features = reachable_features(observations, context["relations"], context["base_actions"])
    expected_e0, expected_e1 = group_equal(observations), group_equal(features)
    for mode in ["possibilistic", "distributional"]:
        if mode == "distributional" and context["kind"] == "relation":
            require(report[mode] is None, "relational system has no distributional protocol")
            continue
        levels = report[mode]
        fields(levels, ["E0", "E1", "E2", "E3"], location=mode)
        fields(levels["E0"], ["partition"], location=mode + ".E0")
        fields(levels["E1"], ["partition", "features"], location=mode + ".E1")
        require(partition_indices(levels["E0"]["partition"], names) == expected_e0, "E0 partition incorrect")
        require(partition_indices(levels["E1"]["partition"], names) == expected_e1, "E1 partition incorrect")
        raw_features = list_of(levels["E1"]["features"], "E1 features")
        require(len(raw_features) == len(names), "E1 feature count is incorrect")
        seen = set()
        for feature in raw_features:
            fields(feature, ["state", "initial", "reachable"], location="E1 feature")
            require(feature["state"] in names and feature["state"] not in seen, "invalid E1 feature state")
            seen.add(feature["state"])
            i = names.index(feature["state"])
            reached = named_list(feature["reachable"], location="reachable labels")
            require(len(set(reached)) == len(reached), "reachable label set repeats a label")
            require((feature["initial"], frozenset(reached)) == features[i], "E1 reachability feature incorrect")
        for level in ["E2", "E3"]:
            obs = observations if level == "E2" else context["extended_observations"]
            actions = context["base_actions"] if level == "E2" else context["extended_actions"]
            probabilistic = mode == "distributional"
            transitions = {a: (context["kernels"] if probabilistic else context["relations"])[a]
                           for a in actions}
            entry = levels[level]
            fields(entry, ["partition", "separators"] + (["basis"] if probabilistic else []), location=mode + "." + level)
            equal = probabilistic_equal if probabilistic else support_equal
            expected = equivalence_partition(context["n"], lambda i, j: equal(i, j, obs, transitions))
            actual = partition_indices(entry["partition"], names)
            require(actual == expected, mode + " " + level + " partition incorrect")
            check_separators(entry["separators"], actual, names, obs, transitions, probabilistic)
            if probabilistic:
                check_trace_basis(entry["basis"], obs, transitions)


def zeros(length):
    return [Fraction(0) for _ in range(length)]


def linear_law(raw, length):
    fields(raw, ["coefficients", "sense", "rhs"], ["name"], "linear law")
    coefficients = numeric_list(raw["coefficients"], length, "law coefficients")
    require(raw["sense"] in ("eq", "le", "ge"), "unknown law comparison")
    return coefficients, raw["sense"], rational(raw["rhs"], "law rhs")


def law_holds(value, sense, rhs):
    return value == rhs if sense == "eq" else value <= rhs if sense == "le" else value >= rhs


def build_kernel_problem(context, request):
    fields(request, ["transition", "view"],
           ["laws", "stationary", "preserve_support", "retract_to"], "kernel repair request")
    require(context["kind"] == "markov", "kernel repair requires Markov input")
    require(request["transition"] in context["kernels"] and request["view"] in context["views"],
            "kernel repair names unknown transition or view")
    n, original = context["n"], context["kernels"][request["transition"]]
    entries, variables = n * n, 2 * n * n
    a, b, e, f = [], [], [], []
    for index in range(variables):
        row = zeros(variables)
        row[index] = Fraction(1)
        a.append(row)
        b.append(Fraction(1))
    for index, probability in enumerate(x for row in original for x in row):
        row = zeros(variables)
        row[index], row[entries + index] = Fraction(1), Fraction(-1)
        a.append(row)
        b.append(probability)
        row = zeros(variables)
        row[index], row[entries + index] = Fraction(-1), Fraction(-1)
        a.append(row)
        b.append(-probability)
    laws = [linear_law(raw, entries) for raw in list_of(request.get("laws", []), "repair laws")]
    for coefficients, sense, rhs in laws:
        if sense != "eq":
            sign = Fraction(1) if sense == "le" else Fraction(-1)
            a.append([sign * q for q in coefficients] + zeros(entries))
            b.append(sign * rhs)
    for source in range(n):
        row = zeros(variables)
        for target in range(n):
            row[n * source + target] = Fraction(1)
        e.append(row)
        f.append(Fraction(1))
    base = sorted(group_equal(context["views"][request["view"]]), key=min)
    for block in base:
        first = min(block)
        for source in sorted(block - {first}):
            for target_block in base:
                row = zeros(variables)
                for target in target_block:
                    row[n * source + target] += 1
                    row[n * first + target] -= 1
                e.append(row)
                f.append(Fraction(0))
    for coefficients, sense, rhs in laws:
        if sense == "eq":
            e.append(coefficients + zeros(entries))
            f.append(rhs)
    stationary = None
    if "stationary" in request:
        stationary = numeric_list(request["stationary"], n, "stationary distribution")
        require(all(q >= 0 for q in stationary) and sum(stationary) == 1,
                "stationary distribution is not a probability vector")
        for target in range(n):
            row = zeros(variables)
            for source in range(n):
                row[n * source + target] = stationary[source]
            e.append(row)
            f.append(stationary[target])
    preserve = request.get("preserve_support", False)
    require(type(preserve) is bool, "preserve_support must be boolean")
    if preserve:
        for source in range(n):
            for target in range(n):
                if original[source][target] == 0:
                    row = zeros(variables)
                    row[n * source + target] = Fraction(1)
                    e.append(row)
                    f.append(Fraction(0))
    allowed = None
    if "retract_to" in request:
        targets = named_list(request["retract_to"], location="retract_to")
        require(len(set(targets)) == len(targets) and all(x in context["states"] for x in targets),
                "invalid retraction state set")
        allowed = {context["states"].index(name) for name in targets}
        for source in range(n):
            for target in range(n):
                if target not in allowed:
                    row = zeros(variables)
                    row[n * source + target] = Fraction(1)
                    e.append(row)
                    f.append(Fraction(0))
        for name in targets:
            source = context["states"].index(name)
            for target in range(n):
                row = zeros(variables)
                row[n * source + target] = Fraction(1)
                e.append(row)
                f.append(Fraction(int(source == target)))
    flat = [q for row in original for q in row]
    original_law_feasible = all(law_holds(sum(a * x for a, x in zip(coefficients, flat)), sense, rhs)
                                for coefficients, sense, rhs in laws)
    if stationary is not None:
        original_law_feasible = original_law_feasible and apply_row(stationary, original) == stationary
    if allowed is not None:
        original_law_feasible = original_law_feasible and all(
            (target in allowed or original[source][target] == 0) and
            (source not in allowed or original[source][target] == int(source == target))
            for source in range(n) for target in range(n))
    return {"A": a, "b": b, "E": e, "f": f, "c": zeros(entries) + [Fraction(1)] * entries}, original_law_feasible


def read_rectangular(raw, rows, columns, location):
    list_of(raw, location)
    require(len(raw) == rows, location + ": wrong row count")
    return [numeric_list(row, columns, location) for row in raw]


def compare_lp(raw, expected):
    fields(raw, ["A", "b", "E", "f", "c"], location="LP formulation")
    n = len(expected["c"])
    for key in ["A", "E"]:
        actual = read_rectangular(raw[key], len(expected[key]), n, "LP " + key)
        require(actual == expected[key], "LP " + key + " does not encode the requested constraints")
    for key in ["b", "f", "c"]:
        require(numeric_list(raw[key], len(expected[key]), "LP " + key) == expected[key],
                "LP " + key + " differs from the requested problem")


def verify_lp(problem, certificate):
    a, b, e, f, c = [problem[key] for key in ["A", "b", "E", "f", "c"]]
    fields(certificate, ["status"], ["x", "value", "lambda", "eta", "ray"], "LP certificate")
    status = certificate["status"]
    if status == "optimal":
        fields(certificate, ["status", "x", "value", "lambda", "eta"], location="optimal certificate")
        x = numeric_list(certificate["x"], len(c), "LP primal")
        require(all(q >= 0 for q in x), "LP primal has a negative variable")
        require(all(sum(p * q for p, q in zip(row, x)) <= rhs for row, rhs in zip(a, b)),
                "LP primal violates an inequality")
        require(all(sum(p * q for p, q in zip(row, x)) == rhs for row, rhs in zip(e, f)),
                "LP primal violates an equality")
    elif status == "infeasible":
        fields(certificate, ["status", "lambda", "eta"], location="infeasibility certificate")
        x = None
    else:
        raise Invalid("kernel/channel LP reports an unsupported status")
    lam = numeric_list(certificate["lambda"], len(a), "LP inequality multipliers")
    eta = numeric_list(certificate["eta"], len(e), "LP equality multipliers")
    require(all(q >= 0 for q in lam), "LP inequality multiplier is negative")
    gradient = [sum(a[i][j] * lam[i] for i in range(len(a))) +
                sum(e[i][j] * eta[i] for i in range(len(e))) for j in range(len(c))]
    bound = sum(rhs * y for rhs, y in zip(b, lam)) + sum(rhs * y for rhs, y in zip(f, eta))
    if status == "optimal":
        require(all(c[j] + gradient[j] >= 0 for j in range(len(c))), "LP dual inequality is false")
        objective = sum(p * q for p, q in zip(c, x))
        require(objective == -bound, "LP primal and dual objective values differ")
        require(rational(certificate["value"], "LP value") == objective, "LP reported value is incorrect")
        return x, objective
    require(all(q >= 0 for q in gradient), "Farkas multipliers have a negative variable coefficient")
    require(bound < 0, "Farkas multipliers do not prove an impossible inequality")
    return None, None


def check_repairs(context, reports):
    requests = context["raw"].get("repair_requests", [])
    list_of(reports, "repair reports")
    require(len(reports) == len(requests), "kernel repair reports are missing or excessive")
    for request, report in zip(requests, reports):
        fields(report, ["transition", "view", "status", "lp", "certificate", "kernel", "l1", "candidates", "pareto_ids"],
               location="kernel repair report")
        expected, original_feasible = build_kernel_problem(context, request)
        require(report["transition"] == request["transition"] and report["view"] == request["view"],
                "repair report names a different request")
        compare_lp(report["lp"], expected)
        x, objective = verify_lp(expected, report["certificate"])
        require(report["status"] == report["certificate"]["status"], "repair status disagrees with certificate")
        original = context["kernels"][request["transition"]]
        n = context["n"]
        base = group_equal(context["views"][request["view"]])
        refined = stable_refinement(base, [original])
        expected_candidates = {"enrich": (len(refined) - len(base), Fraction(0), original_feasible)}
        if x is None:
            require(report["kernel"] is None and report["l1"] is None, "infeasible repair has a kernel or cost")
        else:
            kernel = stochastic_matrix(report["kernel"], n, "repaired kernel")
            require([q for row in kernel for q in row] == x[:n * n], "repaired kernel differs from LP primal")
            require(is_stable(base, [kernel]), "repaired kernel is not lumpable")
            cost = sum(abs(kernel[i][j] - original[i][j]) for i in range(n) for j in range(n))
            require(rational(report["l1"], "repair L1") == cost == objective,
                    "repair L1 does not equal the certified optimum")
            expected_candidates["kernel"] = (0, cost, True)
        candidates = list_of(report["candidates"], "repair candidates")
        seen = set()
        for candidate in candidates:
            fields(candidate, ["id", "extra_blocks", "l1", "law_feasible"], location="repair candidate")
            identity = candidate["id"]
            require(identity in expected_candidates and identity not in seen, "unknown or repeated repair candidate")
            seen.add(identity)
            extra, cost, feasible = expected_candidates[identity]
            require(integers(candidate["extra_blocks"]) == extra and rational(candidate["l1"]) == cost,
                    "repair candidate costs are incorrect")
            check_boolean(candidate["law_feasible"], feasible, "repair candidate law feasibility")
        require(seen == set(expected_candidates), "repair candidates omitted")
        frontier = {name for name, (extra, cost, feasible) in expected_candidates.items() if feasible and not any(
            other_feasible and other_extra <= extra and other_cost <= cost and
            (other_extra < extra or other_cost < cost)
            for other_name, (other_extra, other_cost, other_feasible) in expected_candidates.items()
            if other_name != name)}
        ids = named_list(report["pareto_ids"], location="repair Pareto ids")
        require(len(set(ids)) == len(ids) and set(ids) == frontier, "repair Pareto frontier is incorrect")


def check_channels(context, reports):
    requests = context["raw"].get("channel_requests", [])
    list_of(reports, "channel reports")
    require(len(reports) == len(requests), "channel reports are missing or excessive")
    for request, report in zip(requests, reports):
        fields(request, ["transition", "channel"], location="channel request")
        require(context["kind"] == "markov" and request["transition"] in context["kernels"],
                "channel request requires a known Markov transition")
        raw_channel = list_of(request["channel"], "channel")
        require(raw_channel and type(raw_channel[0]) is list and raw_channel[0], "channel must have positive dimensions")
        n, k = context["n"], len(raw_channel[0])
        channel = read_rectangular(raw_channel, n, k, "channel")
        require(all(all(q >= 0 for q in row) and sum(row) == 1 for row in channel), "channel is not row-stochastic")
        a, b, e, f = [], [], [], []
        for index in range(k * k):
            row = zeros(k * k)
            row[index] = Fraction(1)
            a.append(row)
            b.append(Fraction(1))
        for source in range(k):
            row = zeros(k * k)
            for target in range(k):
                row[k * source + target] = Fraction(1)
            e.append(row)
            f.append(Fraction(1))
        matrix = context["kernels"][request["transition"]]
        for source in range(n):
            for target in range(k):
                row = zeros(k * k)
                for middle in range(k):
                    row[k * middle + target] = channel[source][middle]
                e.append(row)
                f.append(sum(matrix[source][middle] * channel[middle][target] for middle in range(n)))
        problem = {"A": a, "b": b, "E": e, "f": f, "c": zeros(k * k)}
        fields(report, ["transition", "channel", "status", "lp", "certificate", "quotient"], location="channel report")
        require(report["transition"] == request["transition"], "channel report names a different transition")
        require(read_rectangular(report["channel"], n, k, "reported channel") == channel, "reported channel differs from input")
        compare_lp(report["lp"], problem)
        x, _ = verify_lp(problem, report["certificate"])
        require(report["status"] == report["certificate"]["status"], "channel status disagrees with its certificate")
        if x is None:
            require(report["quotient"] is None, "infeasible channel has a quotient")
        else:
            quotient = stochastic_matrix(report["quotient"], k, "channel quotient")
            require([q for row in quotient for q in row] == x, "channel quotient differs from LP primal")


def check_system(spec, report):
    context = parse_system(spec)
    fields(report, ["kind", "states", "views", "epistemic", "repairs", "channels"] +
           (["task_decidability"] if "tasks" in spec else []), location="system report")
    require(report["kind"] == context["kind"] and report["states"] == context["states"],
            "system report changes kind or state order")
    check_views(context, report["views"])
    check_epistemic(context, report["epistemic"])
    check_repairs(context, report["repairs"])
    check_channels(context, report["channels"])
    if "tasks" in spec:
        tasks = mapping(spec["tasks"], "tasks")
        tasks = {name: named_list(values, context["n"], "task labels") for name, values in tasks.items()}
        protocols = [name for name, hierarchy in report["epistemic"].items() if hierarchy is not None]
        fields(report["task_decidability"], protocols, location="task decidability")
        for protocol in protocols:
            fields(report["task_decidability"][protocol], ["E0", "E1", "E2", "E3"], location="task hierarchy")
            for level in ["E0", "E1", "E2", "E3"]:
                fields(report["task_decidability"][protocol][level], tasks, location="task decisions")
                blocks = partition_indices(report["epistemic"][protocol][level]["partition"], context["states"])
                for name, values in tasks.items():
                    decidable = all(len({values[i] for i in block}) == 1 for block in blocks)
                    check_boolean(report["task_decidability"][protocol][level][name], decidable, "task decidability")


def check_law_catalogs(specs, reports):
    list_of(specs, "law catalogs")
    list_of(reports, "law catalog reports")
    require(len(specs) == len(reports), "law catalog reports are missing or excessive")
    for spec, report in zip(specs, reports):
        fields(spec, ["name", "distributions", "summary", "laws"],
               ["local_repairs", "external_repairs"], "law catalog")
        require(type(spec["name"]) is str, "catalog name must be a string")
        distributions_raw = list_of(spec["distributions"], "catalog distributions")
        require(distributions_raw and type(distributions_raw[0]) is list and distributions_raw[0],
                "catalog must have at least one nonempty distribution")
        count, outcomes = len(distributions_raw), len(distributions_raw[0])
        distributions = read_rectangular(distributions_raw, count, outcomes, "catalog distributions")
        require(all(all(q >= 0 for q in row) and sum(row) == 1 for row in distributions),
                "catalog distributions must be probability vectors")
        summary_raw = list_of(spec["summary"], "summary functionals")
        summary = read_rectangular(summary_raw, len(summary_raw), outcomes, "summary functionals")
        summaries = [[sum(a * p for a, p in zip(row, distribution)) for row in summary]
                     for distribution in distributions]
        partition = group_equal(summaries)
        laws = list_of(spec["laws"], "catalog laws")
        law_names = []
        parsed = []
        for law in laws:
            mapping(law, "catalog law")
            require(type(law.get("name")) is str and law["name"] not in law_names,
                    "catalog laws need distinct string names")
            law_names.append(law["name"])
            parsed.append(linear_law(law, outcomes))
        protocols = {}
        for label in ["local_repairs", "external_repairs"]:
            protocols[label] = mapping(spec.get(label, {}), label)
            require(set(protocols[label]) <= set(law_names), label + ": unknown law name")
        fields(report, ["name", "summaries", "summary_partition", "laws", "tier_scope", "locality_verified"],
               location="catalog report")
        require(report["name"] == spec["name"], "catalog report names a different catalog")
        require(report["tier_scope"] == "finite_catalog_declared_protocols",
                "catalog tier scope exceeds the verified finite declared protocols")
        check_boolean(report["locality_verified"], False, "catalog syntactic locality verification")
        require(read_rectangular(report["summaries"], count, len(summary), "reported summaries") == summaries,
                "catalog summaries are incorrect")
        require(all(type(i) is int for block in list_of(report["summary_partition"], "summary partition")
                    for i in list_of(block, "summary block")), "catalog partition indices must be integers")
        require(partition_indices(report["summary_partition"], list(range(count))) == partition,
                "catalog summary quotient is incorrect")
        law_reports = list_of(report["laws"], "catalog law reports")
        require(len(law_reports) == len(laws), "law reports are missing or excessive")
        for name, (coefficients, sense, rhs), law_report in zip(law_names, parsed, law_reports):
            values = [sum(a * p for a, p in zip(coefficients, distribution)) for distribution in distributions]
            truth = [law_holds(value, sense, rhs) for value in values]
            ambient = all(truth)
            descends = all(len({truth[i] for i in block}) == 1 for block in partition)
            for label, repairs in protocols.items():
                if name in repairs:
                    matrix = stochastic_matrix(repairs[name], count, label + " " + name)
                    require(all(matrix[i][j] == 0 or truth[j] for i in range(count) for j in range(count)),
                            "law repair reaches a false catalog index")
                    require(all(not truth[i] or matrix[i][j] == int(i == j)
                                for i in range(count) for j in range(count)),
                            "law repair does not fix every true catalog index")
            tier = "A" if ambient else "L" if name in protocols["local_repairs"] else \
                "E" if name in protocols["external_repairs"] else "U"
            fields(law_report, ["name", "values", "truth", "ambient", "descends", "witness", "tier"],
                   location="catalog law report")
            require(law_report["name"] == name, "catalog law order/name differs")
            require(numeric_list(law_report["values"], count, "law values") == values, "law values are incorrect")
            raw_truth = list_of(law_report["truth"], "law truth values")
            require(len(raw_truth) == count and all(type(x) is bool for x in raw_truth) and raw_truth == truth,
                    "law truth values are incorrect")
            check_boolean(law_report["ambient"], ambient, "ambient absorption")
            check_boolean(law_report["descends"], descends, "summary descent")
            require(law_report["tier"] == tier, "finite-family law tier is incorrect")
            witness = law_report["witness"]
            if descends:
                require(witness is None, "descending law has a non-descent witness")
            else:
                fields(witness, ["indices", "summary", "truth"], location="law non-descent witness")
                indices = list_of(witness["indices"], "witness indices")
                require(len(indices) == 2 and all(type(i) is int and 0 <= i < count for i in indices),
                        "law witness indices are invalid")
                i, j = indices
                require(i != j and summaries[i] == summaries[j] and truth[i] != truth[j],
                        "law witness does not prove loss under the summary quotient")
                require(numeric_list(witness["summary"], len(summary), "witness summary") == summaries[i],
                        "law witness summary is incorrect")
                require(type(witness["truth"]) is list and len(witness["truth"]) == 2 and
                        all(type(x) is bool for x in witness["truth"]) and
                        witness["truth"] == [truth[i], truth[j]], "law witness truth values are incorrect")


def boxes_list(raw, dimension=None, location="boxes"):
    return [read_box(item, dimension, location) for item in list_of(raw, location)]


def checked_index(raw, length, location):
    index = integers(raw, location)
    require(0 <= index < length, location + ": index out of range")
    return index


def check_member_point(raw, box, location):
    point = numeric_list(raw, len(box), location)
    require(point_in_box(point, box), location + ": point is not a member of the asserted box")
    return point


def check_cue_warrant(cue, negative, metric, epsilon, report):
    fields(report, ["sound_zero", "epsilon_safe", "threshold", "fragile", "violation", "fragility_certificate"],
           location="cue warrant")
    distance = union_distance(cue, negative, metric)
    sound = not balls_meet(*distance, Fraction(0))
    safe = not balls_meet(*distance, epsilon)
    fragile = sound and distance[0] == 0
    check_distance_record(report["threshold"], distance, "cue threshold")
    check_boolean(report["sound_zero"], sound, "zero-tolerance cue soundness")
    check_boolean(report["epsilon_safe"], safe, "epsilon cue safety")
    check_boolean(report["fragile"], fragile, "cue fragility")
    violation = report["violation"]
    if safe:
        require(violation is None, "safe cue has a violation")
    else:
        fields(violation, ["cue_index", "negative_index", "cue_point", "negative_point", "distance"],
               location="cue violation")
        i = checked_index(violation["cue_index"], len(cue), "cue index")
        j = checked_index(violation["negative_index"], len(negative), "negative index")
        p = check_member_point(violation["cue_point"], cue[i], "cue point")
        q = check_member_point(violation["negative_point"], negative[j], "negative point")
        actual = point_distance(p, q, metric)
        require(rational(violation["distance"]) == actual <= epsilon,
                "cue violation is not within the declared closed ball")
    certificate = report["fragility_certificate"]
    if not fragile:
        require(certificate is None, "nonfragile cue has a fragility certificate")
    else:
        fields(certificate, ["cue_index", "negative_index", "limit", "cue_anchor", "negative_anchor",
                             "anchor_distance", "power", "sequence", "n_min"], location="fragility certificate")
        i = checked_index(certificate["cue_index"], len(cue), "fragility cue index")
        j = checked_index(certificate["negative_index"], len(negative), "fragility negative index")
        limit = numeric_list(certificate["limit"], len(cue[i]), "fragility limit")
        require(all(a <= x <= b for x, (a, b, _, _) in zip(limit, cue[i])) and
                all(a <= x <= b for x, (a, b, _, _) in zip(limit, negative[j])),
                "fragility limit is not in both closures")
        p = check_member_point(certificate["cue_anchor"], cue[i], "fragility cue anchor")
        q = check_member_point(certificate["negative_anchor"], negative[j], "fragility negative anchor")
        anchor_distance = point_distance(p, q, metric)
        require(rational(certificate["anchor_distance"]) == anchor_distance > 0,
                "fragility anchor distance is incorrect")
        require(integers(certificate["power"]) == (1 if metric == "linf" else 2), "fragility scaling power is incorrect")
        require(certificate["sequence"] == "limit+(anchor-limit)/(n+1)" and
                integers(certificate["n_min"]) == 1, "fragility sequence is not specified")


def check_binary(positive, negative, metric, epsilon, viewport, report):
    fields(report, ["possible", "separation", "radius_factor", "obstruction", "any_layout_viewport_obstruction"], location="binary decoder")
    factor = 2 if metric == "linf" else 4
    separation = union_distance(positive, negative, metric)
    possible = not balls_meet(*separation, factor * epsilon)
    check_boolean(report["possible"], possible, "total binary decoder possibility")
    check_distance_record(report["separation"], separation, "binary source separation")
    require(rational(report["radius_factor"]) == factor, "binary source/radius factor incorrect")
    witness = report["obstruction"]
    if possible:
        require(witness is None, "possible binary decoder has an obstruction")
    else:
        fields(witness, ["positive_index", "negative_index", "positive_point", "negative_point", "observation",
                         "source_distance", "positive_noise", "negative_noise"], location="binary obstruction")
        i = checked_index(witness["positive_index"], len(positive), "binary positive index")
        j = checked_index(witness["negative_index"], len(negative), "binary negative index")
        p = check_member_point(witness["positive_point"], positive[i], "binary positive point")
        q = check_member_point(witness["negative_point"], negative[j], "binary negative point")
        observation = numeric_list(witness["observation"], len(p), "ambiguous observation")
        source, first, second = (point_distance(p, q, metric), point_distance(p, observation, metric),
                                 point_distance(q, observation, metric))
        require(rational(witness["source_distance"]) == source, "binary source distance is incorrect")
        require(rational(witness["positive_noise"]) == first <= epsilon and
                rational(witness["negative_noise"]) == second <= epsilon,
                "binary obstruction observation is not reachable from both meanings")
    diameter = None
    if viewport is not None and positive and negative:
        widths = [b - a for a, b, _, _ in viewport]
        diameter = max(widths) if metric == "linf" else sum(width * width for width in widths)
    universal = report["any_layout_viewport_obstruction"]
    if diameter is None or diameter > factor * epsilon:
        require(universal is None, "viewport diameter does not prove the asserted universal obstruction")
    else:
        fields(universal, ["diameter_bound", "radius_factor", "resolution_bound", "scope"], location="viewport obstruction")
        require(rational(universal["diameter_bound"]) == diameter and
                rational(universal["radius_factor"]) == factor and
                rational(universal["resolution_bound"]) == factor * epsilon,
                "viewport diameter obstruction has incorrect bounds")
        require(universal["scope"] == "every placement retaining at least one positive and one negative display point within this viewport; no total correct robust binary decoder exists",
                "viewport obstruction has an unsupported scope")


def transform_box(box, scale, translation):
    return tuple((scale * a + t, scale * b + t, ac, bc)
                 for (a, b, ac, bc), t in zip(box, translation))


def source_envelope(boxes):
    if not boxes:
        return None
    result = []
    for axis in range(len(boxes[0])):
        low = min(box[axis][0] for box in boxes)
        high = max(box[axis][1] for box in boxes)
        low_closed = any(box[axis][0] == low and box[axis][2] for box in boxes)
        high_closed = any(box[axis][1] == high and box[axis][3] for box in boxes)
        result.append((low, high, low_closed, high_closed))
    return tuple(result)


def centered_translation(envelope, viewport, scale, dimension):
    if envelope is None or viewport is None:
        return tuple(Fraction(0) for _ in range(dimension))
    return tuple((low + high - scale * (a + b)) / 2
                 for (a, b, _, _), (low, high, _, _) in zip(envelope, viewport))


def display_fits(boxes, viewport):
    return viewport is None or all(union_covers_box([viewport], box) for box in boxes)


def check_scale_bound(boxes, viewport, dimension, raw):
    fields(raw, ["value", "attained", "envelope", "limiting_axes", "family_empty", "translation_at_bound", "reason"],
           location="scale bound")
    envelope = source_envelope(boxes)
    if envelope is None:
        require(raw["envelope"] is None, "empty source has an envelope")
    else:
        require(read_box(raw["envelope"], dimension, "source envelope") == envelope, "source envelope is incorrect")
    ratios = [] if envelope is None or viewport is None else [
        (axis, (viewport[axis][1] - viewport[axis][0]) / (interval[1] - interval[0]))
        for axis, interval in enumerate(envelope) if interval[1] > interval[0]]
    if not ratios:
        require(raw["value"] == "infinity", "unbounded scale family has a finite bound")
        check_boolean(raw["attained"], False, "infinite scale attainment")
        check_boolean(raw["family_empty"], False, "scale family emptiness")
        require(raw["limiting_axes"] == [] and raw["translation_at_bound"] is None,
                "unbounded scale record has finite-bound data")
        expected_reason = "no finite viewport bound" if viewport is None or envelope is None else \
            "the source envelope has zero width on every axis"
        require(raw["reason"] == expected_reason, "scale-bound reason incorrect")
        return None, False, envelope
    value = min(ratio for _, ratio in ratios)
    axes = [axis for axis, ratio in ratios if ratio == value]
    translation = centered_translation(envelope, viewport, value, dimension)
    attained = value > 0 and display_fits([transform_box(box, value, translation) for box in boxes], viewport)
    require(rational(raw["value"]) == value, "uniform-scale supremum is incorrect")
    require(raw["limiting_axes"] == axes and all(type(axis) is int for axis in raw["limiting_axes"]),
            "scale limiting axes are incorrect")
    check_boolean(raw["attained"], attained, "scale bound attainment")
    check_boolean(raw["family_empty"], value == 0, "scale family emptiness")
    if attained:
        require(tuple(numeric_list(raw["translation_at_bound"], dimension)) == translation,
                "scale-bound centering translation is incorrect")
    else:
        require(raw["translation_at_bound"] is None, "unattained scale bound has a translation witness")
    require(raw["reason"] == "width ratios with exact endpoint inclusion", "scale-bound reason incorrect")
    return value, attained, envelope


def check_erosion(region, cue, negative, epsilon):
    expanded = [tuple((a - epsilon, b + epsilon, ac, bc) for a, b, ac, bc in box) for box in negative]
    for atom in region_atoms([region, cue, expanded]):
        point = midpoint(atom)
        expected = any(point_in_box(point, box) for box in cue) and not any(
            point_in_box(point, box) for box in expanded)
        actual = any(point_in_box(point, box) for box in region)
        require(actual == expected, "erosion region differs from cue minus the negative closed-ball neighborhood")


def check_index_list(raw, expected, location):
    list_of(raw, location)
    require(all(type(i) is int for i in raw) and len(set(raw)) == len(raw) and set(raw) == set(expected),
            location + ": certified index set is incorrect")


def check_geometry_repairs(positive, negative, cue, metric, epsilon, viewport, scales, dimension, report):
    fields(report, ["candidates", "pareto_ids", "candidate_scales", "scale_bound", "objective_directions", "family_scope",
                   "coverage_definition", "complexity_definition", "erosion_supported", "erosion_note"], location="geometry repairs")
    source = positive + negative + cue
    bound, bound_attained, envelope = check_scale_bound(source, viewport, dimension, report["scale_bound"])
    chosen = list(dict.fromkeys(scales))
    if bound is not None and bound > 0:
        candidate_bound = bound if bound_attained else bound / 2
        if candidate_bound not in chosen:
            chosen.append(candidate_bound)
    expected_scales = list(dict.fromkeys([Fraction(1)] + chosen))
    require(numeric_list(report["candidate_scales"]) == expected_scales, "candidate scale family is incomplete or incorrect")
    zero = tuple(Fraction(0) for _ in range(dimension))
    transforms = [("", Fraction(1), zero)]
    for index, scale in enumerate(chosen):
        translation = centered_translation(envelope, viewport, scale, dimension)
        if (scale, translation) not in [(s, t) for _, s, t in transforms]:
            transforms.append(("scale_" + str(index) + "_", scale, translation))
    expected_ids = {}
    for prefix, scale, translation in transforms:
        kinds = [("original" if not prefix else "cue", "cue")]
        if metric == "linf":
            kinds.append(("erosion", "erosion"))
        kinds += [("uncertainty", "uncertainty_band"), ("binary_total", "binary_total")]
        for suffix, kind in kinds:
            expected_ids[prefix + suffix] = (kind, scale, translation)
    candidates = list_of(report["candidates"], "geometry candidates")
    seen, scores = set(), {}
    for candidate in candidates:
        fields(candidate, ["id", "kind", "transform", "viewport_feasible", "safe", "feasible", "region", "margin", "rule",
                           "certified_records", "complexity_breakdown", "objectives"], location="geometry candidate")
        identity = candidate["id"]
        require(identity in expected_ids and identity not in seen, "unknown or repeated geometry candidate")
        seen.add(identity)
        kind, scale, translation = expected_ids[identity]
        require(candidate["kind"] == kind, "geometry candidate has an incorrect kind")
        fields(candidate["transform"], ["scale", "translation"], location="candidate transform")
        require(rational(candidate["transform"]["scale"]) == scale and
                tuple(numeric_list(candidate["transform"]["translation"], dimension)) == translation,
                "candidate transform differs from its family member")
        p = [transform_box(box, scale, translation) for box in positive]
        n = [transform_box(box, scale, translation) for box in negative]
        q = [transform_box(box, scale, translation) for box in cue]
        fits = display_fits(p + n + q, viewport)
        region = None if candidate["region"] is None else boxes_list(candidate["region"], dimension, "candidate region")
        if kind in ("cue", "erosion"):
            require(region is not None, "one-sided cue candidate lacks its exact region")
            if kind == "cue":
                require(region_equal(region, q), "transformed cue region is incorrect")
                rule = "certain_true on region; no assertion elsewhere"
            else:
                check_erosion(region, q, n, epsilon)
                rule = "certain_true on cue minus the closed-ball neighborhood of negative; no assertion elsewhere"
            margin = union_distance(region, n, metric)
            safe = not balls_meet(*margin, epsilon)
            if kind == "erosion":
                require(safe, "negative-aware erosion failed its safety condition")
            positive_records = [i for i, box in enumerate(p) if union_covers_box(region, box)] if safe else []
            negative_records = []
            region_tests, visual_labels = len(region), 2
            check_distance_record(candidate["margin"], margin, "candidate margin")
        elif kind == "uncertainty_band":
            require(region is None and candidate["margin"] is None, "uncertainty channel is not specified by a finite cue region")
            safe = True
            positive_records = [i for i, box in enumerate(p) if not balls_meet(*union_distance([box], n, metric), epsilon)]
            negative_records = [i for i, box in enumerate(n) if not balls_meet(*union_distance([box], p, metric), epsilon)]
            region_tests, visual_labels = len(p) + len(n), 3
            rule = "possible_meanings(y)={true if a positive point is within epsilon; false if a negative point is within epsilon}; singleton=true/false, both=uncertain, empty=unreachable"
        else:
            require(region is None and candidate["margin"] is None, "total binary rule has an unexpected region")
            safe = not balls_meet(*union_distance(p, n, metric), (2 if metric == "linf" else 4) * epsilon)
            positive_records = list(range(len(p))) if safe else []
            negative_records = list(range(len(n))) if safe else []
            region_tests, visual_labels = len(p), 2
            rule = "true on the closed-ball neighborhood of positive; false elsewhere; required correct for every reachable observation"
        require(candidate["rule"] == rule, "candidate rule differs from its mathematical semantics")
        check_boolean(candidate["viewport_feasible"], fits, "candidate viewport inclusion")
        check_boolean(candidate["safe"], safe, "candidate safety")
        check_boolean(candidate["feasible"], fits and safe, "candidate feasibility")
        fields(candidate["certified_records"], ["positive", "negative"], location="candidate certified records")
        check_index_list(candidate["certified_records"]["positive"], positive_records, "positive certified records")
        check_index_list(candidate["certified_records"]["negative"], negative_records, "negative certified records")
        affine = 0 if scale == 1 and translation == zero else dimension + 1
        parts = {"region_tests": region_tests, "visual_labels": visual_labels, "affine_parameters": affine}
        fields(candidate["complexity_breakdown"], parts, location="candidate complexity")
        for key, value in parts.items():
            require(integers(candidate["complexity_breakdown"][key]) == value, "candidate complexity count is incorrect")
        coverage, complexity = len(positive_records) + len(negative_records), sum(parts.values())
        fields(candidate["objectives"], ["information_coverage", "complexity"], location="candidate objectives")
        require(integers(candidate["objectives"]["information_coverage"]) == coverage and
                integers(candidate["objectives"]["complexity"]) == complexity, "candidate objective value is incorrect")
        if fits and safe:
            scores[identity] = coverage, complexity
    require(seen == set(expected_ids), "finite geometry repair family is incomplete")
    frontier = {name for name, (coverage, complexity) in scores.items() if not any(
        other_coverage >= coverage and other_complexity <= complexity and
        (other_coverage > coverage or other_complexity < complexity)
        for other_coverage, other_complexity in scores.values())}
    ids = named_list(report["pareto_ids"], location="geometry Pareto ids")
    require(len(set(ids)) == len(ids) and set(ids) == frontier, "geometry Pareto frontier is incorrect")
    require(report["objective_directions"] == {"information_coverage": "maximize", "complexity": "minimize"},
            "geometry objective directions are incorrect")
    check_boolean(report["erosion_supported"], metric == "linf", "erosion support")
    expected_note = "exact cue minus union of expanded negative boxes" if metric == "linf" else \
        "Euclidean-ball erosion is not generally a finite axis-box union; no finite-box erosion candidate is claimed"
    require(report["erosion_note"] == expected_note, "erosion scope note is incorrect")
    require(report["family_scope"] == "identity and the listed positive uniform scales, with centered translation when a viewport is given, applied to the entire input display before cue repair; each transform has original cue, L-infinity negative-aware erosion when supported, possible-meaning uncertainty channel, and total binary decoder; Pareto claims concern only these finite candidates",
            "geometry report does not state the certified finite-family scope")
    require(report["coverage_definition"] == "number of entire truth-labelled input box records whose every nominal point receives a correct singleton assertion; a one-sided cue certifies only positive records; unsafe candidates certify zero records",
            "geometry report changes the certified coverage objective")
    require(report["complexity_definition"] == "region predicate count plus number of visual labels plus d+1 affine parameters for a nonidentity transform",
            "geometry report changes the certified complexity objective")


def check_geometry(spec, report):
    fields(spec, [], ["metric", "epsilon", "positive", "negative", "cue", "viewport", "scales"], "geometry input")
    metric = spec.get("metric", "linf")
    require(metric in ("linf", "l2_squared"), "unknown geometry metric")
    epsilon = rational(spec.get("epsilon", "0"), "geometry epsilon")
    require(epsilon >= 0, "geometry epsilon must be nonnegative")
    positive = boxes_list(spec.get("positive", []), location="positive boxes")
    negative = boxes_list(spec.get("negative", []), location="negative boxes")
    cue = boxes_list(spec.get("cue", []), location="cue boxes")
    viewport = None if spec.get("viewport") is None else read_box(spec["viewport"], location="viewport")
    dimensions = {len(box) for box in positive + negative + cue + ([] if viewport is None else [viewport])}
    require(len(dimensions) <= 1, "geometry dimensions differ")
    dimension = next(iter(dimensions), 0)
    scales = numeric_list(spec.get("scales", ["1"]), location="uniform scales")
    require(all(scale > 0 for scale in scales), "uniform scales must be positive")
    fields(report, ["metric", "epsilon", "dimension", "convention", "cue_warrant", "semantic_ambiguity", "binary_decoder", "repairs"],
           location="geometry report")
    require(report["metric"] == metric and rational(report["epsilon"]) == epsilon and
            integers(report["dimension"]) == dimension, "geometry report changes its metric, radius, or dimension")
    convention = "epsilon is an L-infinity radius" if metric == "linf" else \
        "epsilon is a squared Euclidean radius; l2_squared is not a metric"
    require(report["convention"] == convention, "geometry radius convention is incorrect")
    check_cue_warrant(cue, negative, metric, epsilon, report["cue_warrant"])
    ambiguous = any(boxes_intersect(p, n) for p in positive for n in negative)
    witness = report["semantic_ambiguity"]
    if not ambiguous:
        require(witness is None, "disjoint truth sets have a semantic-ambiguity witness")
    else:
        fields(witness, ["positive_index", "negative_index", "point"], location="semantic ambiguity")
        i = checked_index(witness["positive_index"], len(positive), "ambiguity positive index")
        j = checked_index(witness["negative_index"], len(negative), "ambiguity negative index")
        point = check_member_point(witness["point"], positive[i], "ambiguity point")
        require(point_in_box(point, negative[j]), "ambiguity point is not in the negative truth set")
    check_binary(positive, negative, metric, epsilon, viewport, report["binary_decoder"])
    check_geometry_repairs(positive, negative, cue, metric, epsilon, viewport, scales, dimension, report["repairs"])


def no_json_floats(value):
    if type(value) is float:
        raise Invalid("JSON floating-point numbers are not permitted")
    if type(value) is dict:
        for child in value.values():
            no_json_floats(child)
    elif type(value) is list:
        for child in value:
            no_json_floats(child)


def verify(spec, report):
    """Return mathematical validation errors; [] means every claim checked.

    Malformed specifications are rejected as well as false report claims.
    Section checks are independent, so errors in one section do not conceal
    an error in another section whose envelope remains well formed.
    """
    errors = []
    try:
        no_json_floats(spec)
        no_json_floats(report)
        fields(spec, ["version"], ["system", "geometry", "law_catalogs", "name", "description"], "specification")
        require(type(spec["version"]) is int and spec["version"] == 1, "unsupported specification version")
        for key in ["name", "description"]:
            if key in spec:
                require(type(spec[key]) is str, key + " must be a string")
        section_keys = set(spec) & {"system", "geometry", "law_catalogs"}
        require(section_keys, "specification has no mathematical section")
        fields(report, section_keys | {"version"}, location="report")
        require(type(report["version"]) is int and report["version"] == 1, "unsupported report version")
    except (Invalid, TypeError, ValueError, KeyError, IndexError, ZeroDivisionError) as exc:
        return [str(exc)]
    checks = [("system", check_system), ("geometry", check_geometry), ("law_catalogs", check_law_catalogs)]
    for section, check in checks:
        if section in spec:
            try:
                check(spec[section], report[section])
            except (Invalid, TypeError, ValueError, KeyError, IndexError, ZeroDivisionError) as exc:
                errors.append(section + ": " + str(exc))
    return errors


def unique_json_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key: " + key)
        result[key] = value
    return result


def read_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle, object_pairs_hook=unique_json_keys,
                         parse_constant=lambda value: (_ for _ in ()).throw(Invalid("nonfinite JSON number: " + value)))


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else argv
    if len(arguments) != 2:
        print("usage: python checker.py spec.json report.json", file=sys.stderr)
        return 2
    try:
        spec, report = read_json(arguments[0]), read_json(arguments[1])
        errors = verify(spec, report)
    except (OSError, Invalid, ValueError) as exc:
        errors = [str(exc)]
    print(json.dumps({"accepted": not errors, "errors": errors}, indent=2, ensure_ascii=False))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
