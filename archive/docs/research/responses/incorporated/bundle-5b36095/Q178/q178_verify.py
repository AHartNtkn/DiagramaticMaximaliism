#!/usr/bin/env python3
"""Q178: task-derived supports, truthful continuations, and native edit scripts.

Run with Python 3.10 or later; only the standard library is used:
    python3 q178_verify.py
The exact trace and finite verification counts are written to verification.json
beside this program. Enumeration order is for reproducible presentation only;
no function chooses one eligible feature or one eligible edit script.
"""

from dataclasses import dataclass
from itertools import combinations, permutations, product
from pathlib import Path
import json


def powerset(values):
    values = tuple(values)
    if len(set(values)) != len(values):
        raise ValueError("The native identifier sequence repeats an identifier")
    return tuple(frozenset(xs) for n in range(len(values) + 1)
                 for xs in combinations(values, n))


def support_synthesis(native_ids, native_test, extremality):
    """All subsets are candidates; the task provides tests and an extremality law."""
    if extremality not in ("all", "inclusion_minimal", "inclusion_maximal"):
        raise ValueError("An explicit, recognized extremality law is required")
    sound = tuple(s for s in powerset(native_ids) if native_test(s))
    if extremality == "all":
        return frozenset(sound)
    if extremality == "inclusion_minimal":
        return frozenset(s for s in sound if not any(t < s for t in sound))
    return frozenset(s for s in sound if not any(s < t for t in sound))


def edge(a, b):
    if type(a) is not str or type(b) is not str or a == b:
        raise ValueError("A simple edge needs two distinct string identifiers")
    return tuple(sorted((a, b)))


@dataclass(frozen=True)
class Graph:
    vertices: tuple
    edges: frozenset

    def __post_init__(self):
        if any(type(v) is not str for v in self.vertices):
            raise ValueError("Vertex identifiers must be strings")
        if len(set(self.vertices)) != len(self.vertices):
            raise ValueError("Repeated vertex identifier")
        for a, b in self.edges:
            if edge(a, b) != (a, b) or a not in self.vertices or b not in self.vertices:
                raise ValueError("Invalid edge in the native graph")

    def without(self, deleted):
        deleted = frozenset(deleted)
        if not deleted <= self.edges:
            raise ValueError("Deletion names an absent native edge")
        return Graph(self.vertices, self.edges - deleted)

    def compatible(self, support):
        if not set(support) <= set(self.vertices):
            raise ValueError("Support names an unknown native vertex")
        return bool(support) and all(edge(a, b) in self.edges
                                     for a, b in combinations(support, 2))

    def features(self):
        return support_synthesis(self.vertices, self.compatible, "inclusion_maximal")


def bron_kerbosch(graph):
    """Independent graph-specific oracle for the generic support synthesizer."""
    neighbors = {v: {w for w in graph.vertices if v != w and edge(v, w) in graph.edges}
                 for v in graph.vertices}
    answer = set()

    def search(selected, possible, excluded):
        if not possible and not excluded:
            if selected:
                answer.add(frozenset(selected))
            return
        for vertex in sorted(possible):
            search(selected | {vertex}, possible & neighbors[vertex],
                   excluded & neighbors[vertex])
            possible.remove(vertex)
            excluded.add(vertex)

    search(set(), set(graph.vertices), set())
    return frozenset(answer)


def no_new_members_successors(previous_support, next_features, retained=()):
    """Derived from native-use clauses: global qualification, no new IDs, retain A."""
    previous_support, retained = frozenset(previous_support), frozenset(retained)
    if not retained <= previous_support:
        raise ValueError("A retained previous member was not a previous member")
    return frozenset(s for s in next_features if s <= previous_support and retained <= s)


def support_histories(initial_support, successive_feature_sets, retained=()):
    histories = {(frozenset(initial_support),)}
    for features in successive_feature_sets:
        histories = {history + (following,)
                     for history in histories
                     for following in no_new_members_successors(history[-1], features, retained)}
    return frozenset(histories)


def rename_graph(graph, naming):
    return Graph(tuple(naming[v] for v in graph.vertices),
                 frozenset(edge(naming[a], naming[b]) for a, b in graph.edges))


def rename_support(support, naming):
    return frozenset(naming[v] for v in support)


def control_stabilizer(graph, selected, deleted, anchor=()):
    answer = []
    for images in permutations(graph.vertices):
        naming = dict(zip(graph.vertices, images))
        if (rename_graph(graph, naming).edges == graph.edges
                and rename_support(selected, naming) == frozenset(selected)
                and frozenset(edge(naming[a], naming[b]) for a, b in deleted) == frozenset(deleted)
                and all(naming[a] == a for a in anchor)):
            answer.append(naming)
    return answer


@dataclass(frozen=True)
class Row:
    identifier: str
    coefficients: tuple
    rhs: int


@dataclass(frozen=True)
class EquationSystem:
    variables: tuple
    rows: tuple

    def __post_init__(self):
        if any(type(v) is not str for v in self.variables):
            raise ValueError("Variables have string native identifiers")
        if len(set(self.variables)) != len(self.variables):
            raise ValueError("Repeated variable identifier")
        if len({r.identifier for r in self.rows}) != len(self.rows):
            raise ValueError("Repeated row identifier")
        for row in self.rows:
            if type(row.identifier) is not str or not row.identifier:
                raise ValueError("A row needs a nonempty string identifier")
            if len(row.coefficients) != len(self.variables):
                raise ValueError("Wrong coefficient arity")
            if (type(row.rhs) is not int or row.rhs not in (0, 1)
                    or any(type(a) is not int or a not in (0, 1) for a in row.coefficients)):
                raise ValueError("Equation fields must be integer field elements, not Boolean values")

    @property
    def identifiers(self):
        return tuple(row.identifier for row in self.rows)

    def model_table(self):
        return tuple(product((0, 1), repeat=len(self.variables)))

    def models(self, selected):
        selected = frozenset(selected)
        if not selected <= set(self.identifiers):
            raise ValueError("Selection names an unknown native row")
        return tuple(values for values in self.model_table()
                     if all(sum(a * x for a, x in zip(row.coefficients, values)) % 2 == row.rhs
                            for row in self.rows if row.identifier in selected))

    def features(self):
        return support_synthesis(self.identifiers, lambda s: not self.models(s), "inclusion_minimal")

    def gaussian_consistent(self, selected):
        """An independent native satisfiability oracle by row elimination over F2."""
        matrix = [list(row.coefficients) + [row.rhs]
                  for row in self.rows if row.identifier in selected]
        pivot_row = 0
        for column in range(len(self.variables)):
            pivot = next((i for i in range(pivot_row, len(matrix)) if matrix[i][column]), None)
            if pivot is None:
                continue
            matrix[pivot_row], matrix[pivot] = matrix[pivot], matrix[pivot_row]
            for i in range(len(matrix)):
                if i != pivot_row and matrix[i][column]:
                    matrix[i] = [a ^ b for a, b in zip(matrix[i], matrix[pivot_row])]
            pivot_row += 1
        return not any(not any(row[:-1]) and row[-1] for row in matrix)


@dataclass(frozen=True)
class Plan:
    actions: tuple
    states: tuple


def deletion_plans(native_ids, authorized_ids, budget, requested_effect, prefix_safe=lambda state: True):
    """Enumerate every legal primitive-deletion script of length at most budget.

    The source transition is deletion of one present authorized native ID.
    requested_effect and prefix_safe refer to native states. No derived edit or
    preassigned target projection is passed to this procedure.
    """
    order = tuple(native_ids)
    if len(set(order)) != len(order):
        raise ValueError("Repeated native identifier")
    start, authority = frozenset(order), frozenset(authorized_ids)
    if not authority <= start:
        raise ValueError("Authority names an unknown native identifier")
    if type(budget) is not int or budget < 0:
        raise ValueError("The primitive-action budget must be a nonnegative integer")
    result = []
    if not prefix_safe(start):
        return tuple(result)

    def visit(state, actions, states):
        if requested_effect(state):
            result.append(Plan(actions, states))
        if len(actions) == budget:
            return
        for identifier in order:
            if identifier in state and identifier in authority:
                following = state - {identifier}
                if prefix_safe(following):
                    visit(following, actions + (identifier,), states + (following,))

    visit(start, (), (start,))
    return tuple(result)


def check_plan(plan, native_ids, authorized_ids, budget, requested_effect, prefix_safe=lambda state: True):
    state, authority = frozenset(native_ids), frozenset(authorized_ids)
    if len(plan.actions) > budget or plan.states[0] != state or not prefix_safe(state):
        return False
    if len(plan.states) != len(plan.actions) + 1:
        return False
    for index, action in enumerate(plan.actions):
        if action not in state or action not in authority:
            return False
        state = state - {action}
        if plan.states[index + 1] != state or not prefix_safe(state):
            return False
    return requested_effect(state)


def validate_response_table(states, responses):
    states = tuple(states)
    if len(set(states)) != len(states) or set(responses) != set(states):
        raise ValueError("A finite response table must have exactly one row per distinct state")
    for state in states:
        for successors in responses[state].values():
            if not set(successors) <= set(states):
                raise ValueError("A legal response names a state outside the table")


def safety_kernel(states, safe_states, responses):
    """Greatest safe set closed under every offered request and some legal reply.

    responses[s][e] is the complete set of legal next selection states after the
    environment request e at s. Missing e means the request is not offered.
    An explicit empty set means it is offered but has no legal reply. A source
    compiler must already have checked native acts, authority and task clauses
    when computing this table. Symmetry obligations must likewise have been
    incorporated before using existential response selection here.
    """
    states = tuple(states)
    validate_response_table(states, responses)
    winning = frozenset(safe_states)
    if not winning <= set(states):
        raise ValueError("A safe-state identifier is outside the response table")
    losses = [{"state": state, "rank": 0, "reason": "native task safety fails"}
              for state in states if state not in winning]
    rank = 0
    while True:
        removed = {state for state in winning
                   if any(not (set(options) & winning) for options in responses[state].values())}
        if not removed:
            return winning, tuple(losses)
        rank += 1
        for state in states:
            if state in removed:
                request = next(request for request, options in responses[state].items()
                               if not (set(options) & winning))
                losses.append({"state": state, "rank": rank, "request": request,
                               "all_response_states": list(responses[state][request])})
        winning -= removed


def typed_observation(value):
    """Preserve native scalar types, including the distinction between True and 1."""
    if value is None:
        return ("null",)
    if type(value) is bool:
        return ("boolean", value)
    if type(value) is int:
        return ("integer", value)
    if type(value) is str:
        return ("text", value)
    if type(value) is tuple:
        return ("tuple", tuple(typed_observation(x) for x in value))
    if type(value) is frozenset:
        return ("set", frozenset(typed_observation(x) for x in value))
    raise ValueError("Task observations must use typed finite scalar, tuple or frozen-set values")


def task_bisimulation(states, observations, responses):
    """Coarsest strong bisimulation preserving declared observations and offers.

    This quotients auxiliary selection states only. Native source identities
    are untouched. If exact member identity is a promised observation, put it
    in observations. The result is a partition, not a chosen native member.
    """
    states = tuple(states)
    validate_response_table(states, responses)
    if set(observations) != set(states):
        raise ValueError("Each state needs its declared task-observation value")
    observed = {state: typed_observation(observations[state]) for state in states}

    def group(signatures):
        classes = {}
        for state in states:
            classes.setdefault(signatures[state], []).append(state)
        return tuple(frozenset(group) for group in classes.values())

    partition = group({state: (observed[state], frozenset(responses[state])) for state in states})
    while True:
        index = {state: number for number, block in enumerate(partition) for state in block}
        signatures = {
            state: (observed[state], frozenset(responses[state]),
                    frozenset((request, frozenset(index[target] for target in targets))
                              for request, targets in responses[state].items()))
            for state in states}
        refined = group(signatures)
        if frozenset(refined) == frozenset(partition):
            return refined
        partition = refined


def policy_oracle(states, safe_states, responses):
    """Independent finite oracle: enumerate replies and inspect reachable states."""
    entries = [(state, request) for state in states for request in responses[state]]
    missing_reply = object()
    choices = [tuple(responses[state][request]) or (missing_reply,) for state, request in entries]
    answer = set()
    for replies in product(*choices):
        policy = dict(zip(entries, replies))
        for start in states:
            pending, visited, valid = [start], set(), True
            while pending and valid:
                state = pending.pop()
                if state in visited:
                    continue
                visited.add(state)
                if state not in safe_states:
                    valid = False
                    break
                for request in responses[state]:
                    following = policy[(state, request)]
                    if following is missing_reply:
                        valid = False
                        break
                    pending.append(following)
            if valid:
                answer.add(start)
    return frozenset(answer)


def is_task_bisimulation(partition, observations, responses):
    """Pairwise back-and-forth oracle, independently of partition refinement."""
    index = {state: number for number, block in enumerate(partition) for state in block}
    for block in partition:
        for left in block:
            for right in block:
                if (typed_observation(observations[left]) != typed_observation(observations[right])
                        or set(responses[left]) != set(responses[right])):
                    return False
                for request in responses[left]:
                    for a, b in ((left, right), (right, left)):
                        for target in responses[a][request]:
                            if not any(index[target] == index[alternative]
                                       for alternative in responses[b][request]):
                                return False
    return True


def supports_json(supports):
    return sorted((sorted(support) for support in supports), key=lambda xs: (len(xs), xs))


def graph_json(graph):
    return {"vertices": list(graph.vertices), "edges": sorted(graph.edges),
            "features": supports_json(graph.features())}


def plan_json(plan, system=None):
    result = {"actions": plan.actions, "states": [sorted(state) for state in plan.states]}
    if system is not None:
        result["final_models"] = system.models(plan.states[-1])
    return result


def core_certificates(system):
    result = []
    for support in sorted(system.features(), key=lambda s: (len(s), sorted(s))):
        rows = [row for row in system.rows if row.identifier in support]
        parity = tuple(sum(row.coefficients[i] for row in rows) % 2
                       for i in range(len(system.variables)))
        rhs = sum(row.rhs for row in rows) % 2
        assert parity == (0,) * len(system.variables) and rhs == 1
        result.append({"support": sorted(support), "xor_coefficients": parity, "xor_rhs": rhs,
                       "models_after_omitting": {
                           name: system.models(support - {name}) for name in sorted(support)}})
    return result


def equation_fixture(changed=False):
    return EquationSystem(("x", "y", "z"), (
        Row("a", (1, 0, 0), 0),
        Row("b", (1, 1, 0) if changed else (1, 0, 0), 1),
        Row("c", (0, 1, 0), 0),
        Row("d", (0, 0, 1), 0),
        Row("e", (0, 1, 1), 0)))


def examples():
    complete = Graph(("u", "v", "w", "z"),
                     frozenset(edge(a, b) for a, b in combinations(("u", "v", "w", "z"), 2)))
    selected, deleted = frozenset(complete.vertices), frozenset({edge("u", "v")})
    changed = complete.without(deleted)
    assert changed.features() == frozenset({frozenset("uwz"), frozenset("vwz")})
    anchor_cases = {}
    for anchor in ((), ("u",), ("w",)):
        options = no_new_members_successors(selected, changed.features(), anchor)
        symmetry = control_stabilizer(complete, selected, deleted, anchor)
        fixed = frozenset(s for s in options if all(rename_support(s, g) == s for g in symmetry))
        anchor_cases["none" if not anchor else anchor[0]] = {
            "alternatives": supports_json(options), "stabilizer_size": len(symmetry),
            "fixed_alternatives": supports_json(fixed)}
    assert anchor_cases["none"]["fixed_alternatives"] == []
    assert anchor_cases["u"]["fixed_alternatives"] == [["u", "w", "z"]]
    assert anchor_cases["w"]["fixed_alternatives"] == []

    triangle = frozenset("uwz")
    internal = frozenset(edge(a, b) for a, b in combinations(triangle, 2))
    outside = changed.edges - internal
    exact_effect = lambda state: state == changed.edges - internal
    preserve_outside = lambda state: outside <= state
    erase_internal = deletion_plans(sorted(changed.edges), changed.edges, 3, exact_effect, preserve_outside)
    assert len(erase_internal) == 6
    assert all(check_plan(p, changed.edges, changed.edges, 3, exact_effect, preserve_outside)
               for p in erase_internal)
    other_triangle = frozenset(edge(a, b) for a, b in combinations("vwz", 2))
    keep_other = lambda state: other_triangle <= state
    assert not deletion_plans(sorted(changed.edges), changed.edges, len(changed.edges), exact_effect, keep_other)
    break_feature = lambda state: not internal <= state
    break_scripts = deletion_plans(sorted(changed.edges), changed.edges, 1, break_feature, preserve_outside)
    preserved_breaks = deletion_plans(sorted(changed.edges), changed.edges, 1, break_feature,
                                     lambda state: preserve_outside(state) and keep_other(state))
    assert len(break_scripts) == 3 and len(preserved_breaks) == 2
    vertex_deletion = deletion_plans(sorted(changed.edges), changed.edges, len(changed.edges),
                                    lambda state: frozenset(changed.vertices) == selected - triangle)
    assert vertex_deletion == ()
    all_six = deletion_plans(sorted(complete.edges), complete.edges, 6, lambda state: not state)
    assert len(all_six) == 720
    assert all(check_plan(p, complete.edges, complete.edges, 6, lambda state: not state) for p in all_six)
    assert not deletion_plans(sorted(complete.edges), complete.edges, 5, lambda state: not state)

    next_graph = changed.without({edge("u", "w")})
    histories = support_histories(selected, (changed.features(), next_graph.features()))
    assert len(histories) == 2
    retained_u = support_histories(selected, (changed.features(), next_graph.features()), ("u",))
    assert len(retained_u) == 1

    unfamiliar = Graph(tuple("12345"), frozenset(edge(*name) for name in ("12", "13", "23", "24", "34", "45")))
    unfamiliar_changed = unfamiliar.without({edge("2", "3")})
    unfamiliar_old = frozenset("123")
    unfamiliar_next = no_new_members_successors(unfamiliar_old, unfamiliar_changed.features())
    assert unfamiliar.features() == frozenset({frozenset("123"), frozenset("234"), frozenset("45")})
    assert unfamiliar_next == frozenset({frozenset("12"), frozenset("13")})
    unfamiliar_delete_12 = unfamiliar.without({edge("1", "2")})
    after_12_next = no_new_members_successors(unfamiliar_old, unfamiliar_delete_12.features())
    assert unfamiliar_delete_12.features() == frozenset({frozenset("13"), frozenset("234"), frozenset("45")})
    assert after_12_next == frozenset({frozenset("13")})
    assert no_new_members_successors(unfamiliar_old, unfamiliar_delete_12.features(), ("2",)) == frozenset()

    obstruction = Graph(tuple("uvwxy"), frozenset(edge(*name) for name in ("uv", "uw", "vw", "ux", "wx", "vy", "wy")))
    obstacle_states = [obstruction]
    for deletion in (edge("u", "v"), edge("u", "x"), edge("v", "y")):
        obstacle_states.append(obstacle_states[-1].without({deletion}))
    obstacle_old = frozenset("uvw")
    sequential = support_histories(obstacle_old, [g.features() for g in obstacle_states[1:]])
    endpoint = no_new_members_successors(obstacle_old, obstacle_states[-1].features())
    assert sequential == frozenset()
    assert endpoint == frozenset({frozenset("uw"), frozenset("vw")})

    original, equations = equation_fixture(), equation_fixture(True)
    assert original.features() == frozenset({frozenset("ab")})
    assert equations.features() == frozenset({frozenset("abc"), frozenset("abde")})
    repair = lambda state: bool(equations.models(state))
    authority = frozenset("cde")
    one = deletion_plans(equations.identifiers, authority, 1, repair)
    two = deletion_plans(equations.identifiers, authority, 2, repair)
    keep_d = lambda state: "d" in state
    keeping_d = deletion_plans(equations.identifiers, authority, 2, repair, keep_d)
    assert not one and len(two) == 4 and len(keeping_d) == 2
    assert {frozenset(p.actions) for p in two} == {frozenset("cd"), frozenset("ce")}
    assert {frozenset(p.actions) for p in keeping_d} == {frozenset("ce")}
    assert all(check_plan(p, equations.identifiers, authority, 2, repair, keep_d) for p in keeping_d)
    assert all(equations.models(p.states[-1]) == ((0, 1, 0),) for p in keeping_d)
    protect_a = deletion_plans(equations.identifiers, set(equations.identifiers) - {"a"}, 1, repair)
    assert [p.actions for p in protect_a] == [("b",)]

    equal_rows = EquationSystem(("x",), (Row("p", (1,), 0), Row("q", (1,), 0), Row("r", (1,), 1)))
    assert equal_rows.features() == frozenset({frozenset("pr"), frozenset("qr")})
    assert not equal_rows.models(frozenset("qr"))

    doomed_responses = {"q0": {"change": frozenset({"q1"})}, "q1": {"change": frozenset()}}
    doomed_kernel, doomed_losses = safety_kernel(("q0", "q1"), {"q0", "q1"}, doomed_responses)
    cyclic_responses = {"q0": {"change": frozenset({"q1"})}, "q1": {"change": frozenset({"q0"})}}
    cyclic_kernel, _ = safety_kernel(("q0", "q1"), {"q0", "q1"}, cyclic_responses)
    future_responses = {"a": {"change": frozenset({"c"})}, "b": {"change": frozenset({"b"})}, "c": {}}
    future_partition = task_bisimulation(("a", "b", "c"), {"a": 0, "b": 0, "c": 1}, future_responses)
    typed_partition = task_bisimulation(("a", "b"), {"a": True, "b": 1}, {"a": {}, "b": {}})
    assert not doomed_kernel and cyclic_kernel == frozenset({"q0", "q1"})
    assert len(future_partition) == 3 and len(typed_partition) == 2

    return {
        "graph_control": {
            "before": graph_json(complete), "after_delete_uv": graph_json(changed),
            "selected": sorted(selected), "anchor_cases": anchor_cases,
            "selected_after_choice_u": sorted(triangle),
            "delete_internal_edges": [plan_json(p) for p in erase_internal],
            "break_selected_feature_one_step": [plan_json(p) for p in break_scripts],
            "break_selected_preserve_vwz": [plan_json(p) for p in preserved_breaks],
            "delete_internal_preserve_vwz": [],
            "required_delete_and_protected_conflict": sorted(internal & other_triangle),
            "delete_vertices_by_edge_deletion": [],
            "native_vertex_invariant": list(changed.vertices),
            "whole_K4_delete_six_edges": {"minimum_primitive_steps": 6, "legal_orders": len(all_six),
                                         "budget_five_orders": 0, "scripts_checked_without_dumping": len(all_six)},
            "after_further_delete_uw": graph_json(next_graph),
            "complete_histories": sorted([[sorted(s) for s in h] for h in histories]),
            "retain_u_histories": sorted([[sorted(s) for s in h] for h in retained_u])},
        "unfamiliar_graph": {
            "before": graph_json(unfamiliar), "selected": sorted(unfamiliar_old),
            "after_delete_23": graph_json(unfamiliar_changed),
            "alternatives": supports_json(unfamiliar_next),
            "retain_1": supports_json(no_new_members_successors(unfamiliar_old, unfamiliar_changed.features(), ("1",))),
            "retain_2": supports_json(no_new_members_successors(unfamiliar_old, unfamiliar_changed.features(), ("2",))),
            "after_delete_12_instead": graph_json(unfamiliar_delete_12),
            "after_delete_12_alternatives": supports_json(after_12_next),
            "after_delete_12_retain_2": [],
            "why_23_is_rejected": "It extends to the native clique 234 and is not globally maximal."},
        "global_maximality_noncomposition": {
            "states": [graph_json(g) for g in obstacle_states],
            "selected": sorted(obstacle_old), "complete_histories": [],
            "endpoint_recomputation": supports_json(endpoint)},
        "equations": {
            "variables": list(equations.variables),
            "before_rows": [{"id": r.identifier, "coefficients": r.coefficients, "rhs": r.rhs} for r in original.rows],
            "after_rows": [{"id": r.identifier, "coefficients": r.coefficients, "rhs": r.rhs} for r in equations.rows],
            "before_features": supports_json(original.features()),
            "after_features": supports_json(equations.features()),
            "retain_a_b": supports_json(s for s in equations.features() if frozenset("ab") <= s),
            "retain_a_b_c": supports_json(s for s in equations.features() if frozenset("abc") <= s),
            "certificates": core_certificates(equations),
            "delete_c_remaining_features": supports_json(s for s in equations.features() if "c" not in s),
            "protected_a_budget_one": [plan_json(p, equations) for p in protect_a],
            "protected_a_b_budget_one": [],
            "protected_a_b_budget_two": [plan_json(p, equations) for p in two],
            "also_preserve_d": [plan_json(p, equations) for p in keeping_d]},
        "equal_equations_distinct_native_rows": {
            "rows": [{"id": r.identifier, "coefficients": r.coefficients, "rhs": r.rhs} for r in equal_rows.rows],
            "features": supports_json(equal_rows.features()),
            "after_delete_p_remaining_feature": ["q", "r"],
            "after_delete_p_models": equal_rows.models(frozenset("qr"))},
        "generic_finite_tables": {
            "doomed_selection": {"responses": {s: {e: sorted(t) for e, t in es.items()} for s, es in doomed_responses.items()},
                                 "winning_states": sorted(doomed_kernel), "loss_certificates": doomed_losses},
            "safe_cycle": {"responses": {s: {e: sorted(t) for e, t in es.items()} for s, es in cyclic_responses.items()},
                           "winning_states": sorted(cyclic_kernel)},
            "same_current_reading_different_future": {
                "observations": {"a": 0, "b": 0, "c": 1},
                "responses": {s: {e: sorted(t) for e, t in es.items()} for s, es in future_responses.items()},
                "bisimulation_classes": supports_json(future_partition)},
            "typed_observations": {"observations": {"a": True, "b": 1},
                                   "bisimulation_classes": supports_json(typed_partition)}}}


def finite_checks():
    counts = {"graphs_through_four_vertices": 0, "graph_subset_readings": 0,
              "graph_renamings": 0, "graph_edge_deletion_continuations": 0,
              "two_variable_equation_systems_through_three_rows": 0,
              "equation_subset_model_checks": 0, "hitting_set_cases": 0,
              "authority_budget_plan_queries": 0, "checked_primitive_scripts": 0,
              "two_state_safety_games": 0, "two_state_bisimulation_tables": 0,
              "malformed_inputs_rejected": 0}
    for n in range(5):
        vertices = tuple(str(i) for i in range(n))
        all_edges = tuple(edge(a, b) for a, b in combinations(vertices, 2))
        for present in powerset(all_edges):
            graph = Graph(vertices, present)
            features = graph.features()
            assert features == bron_kerbosch(graph)
            counts["graphs_through_four_vertices"] += 1
            for support in powerset(vertices):
                # A separately expressed extension test checks every selectable reading.
                pairwise = bool(support) and all(edge(a, b) in present for a, b in combinations(support, 2))
                maximal = pairwise and not any(all(edge(v, w) in present for w in support)
                                              for v in set(vertices) - support)
                assert (support in features) == maximal
                counts["graph_subset_readings"] += 1
            for images in permutations(vertices):
                naming = dict(zip(vertices, images))
                renamed = rename_graph(graph, naming)
                assert renamed.features() == frozenset(rename_support(s, naming) for s in features)
                counts["graph_renamings"] += 1
            for deleted in present:
                following = graph.without({deleted})
                for selected in features:
                    for retained in powerset(tuple(sorted(selected))):
                        actual = no_new_members_successors(selected, following.features(), retained)
                        oracle = frozenset(s for s in bron_kerbosch(following)
                                           if not (s - selected) and not (retained - s))
                        assert actual == oracle
                        counts["graph_edge_deletion_continuations"] += 1

    choices = tuple((coefficients, rhs) for coefficients in product((0, 1), repeat=2) for rhs in (0, 1))
    for nrows in range(4):
        identifiers = tuple("r" + str(i) for i in range(nrows))
        for data in product(choices, repeat=nrows):
            system = EquationSystem(("x", "y"), tuple(Row(name, coefficients, rhs)
                                   for name, (coefficients, rhs) in zip(identifiers, data)))
            features = system.features()
            counts["two_variable_equation_systems_through_three_rows"] += 1
            for selected in powerset(identifiers):
                assert bool(system.models(selected)) == system.gaussian_consistent(selected)
                counts["equation_subset_model_checks"] += 1
                remaining = frozenset(identifiers) - selected
                assert bool(system.models(remaining)) == all(bool(selected & core) for core in features)
                counts["hitting_set_cases"] += 1
            effect = lambda state, current=system: bool(current.models(state))
            for authority in powerset(identifiers):
                for budget in range(nrows + 1):
                    actual = deletion_plans(identifiers, authority, budget, effect)
                    expected = {script
                                for deleted in powerset(tuple(sorted(authority))) if len(deleted) <= budget
                                and system.gaussian_consistent(frozenset(identifiers) - deleted)
                                for script in permutations(sorted(deleted))}
                    assert {p.actions for p in actual} == expected
                    for plan in actual:
                        assert check_plan(plan, identifiers, authority, budget, effect)
                    counts["authority_budget_plan_queries"] += 1
                    counts["checked_primitive_scripts"] += len(actual)

    states, request_names = (0, 1), ("request_a", "request_b")
    response_options = (None, frozenset(), frozenset({0}), frozenset({1}), frozenset({0, 1}))
    partitions = ((frozenset({0, 1}),), (frozenset({0}), frozenset({1})))
    for row_codes in product(response_options, repeat=4):
        table = {state: {} for state in states}
        for (state, request), targets in zip(product(states, request_names), row_codes):
            if targets is not None:
                table[state][request] = targets
        for safe in powerset(states):
            kernel, losses = safety_kernel(states, safe, table)
            assert kernel == policy_oracle(states, safe, table)
            assert {loss["state"] for loss in losses} == set(states) - kernel
            rank = {loss["state"]: loss["rank"] for loss in losses}
            for loss in losses:
                if loss["rank"]:
                    assert all(rank[target] < loss["rank"]
                               for target in table[loss["state"]][loss["request"]])
            counts["two_state_safety_games"] += 1
        for outputs in product((0, 1), repeat=2):
            observations = dict(zip(states, outputs))
            quotient = task_bisimulation(states, observations, table)
            valid = [p for p in partitions if is_task_bisimulation(p, observations, table)]
            coarsest = min(valid, key=len)
            assert frozenset(quotient) == frozenset(coarsest)
            counts["two_state_bisimulation_tables"] += 1

    malformed = (
        lambda: EquationSystem(("x",), (Row("p", (1,), 0), Row("p", (1,), 1))),
        lambda: EquationSystem(("x",), (Row("p", (True,), 0),)),
        lambda: EquationSystem(("x",), (Row("p", (1,), False),)),
        lambda: EquationSystem(("x",), (Row("p", (1, 0), 0),)),
        lambda: powerset(("p", "p")),
        lambda: support_synthesis(("p",), lambda s: True, "secret_default"),
        lambda: deletion_plans(("p",), ("unknown",), 1, lambda s: True),
        lambda: deletion_plans(("p",), ("p",), True, lambda s: True),
        lambda: no_new_members_successors(frozenset("uv"), {frozenset("uv")}, "w"),
    )
    for call in malformed:
        try:
            call()
        except ValueError:
            counts["malformed_inputs_rejected"] += 1
        else:
            raise AssertionError("A malformed input was accepted")
    return counts


def main():
    result = {"status": "passed", "scope": "Finite executable checks; general claims require the report's proofs.",
              "verification_counts": finite_checks(), "examples": examples()}
    destination = Path(__file__).resolve().with_name("verification.json")
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "verification_counts": result["verification_counts"],
                      "trace_file": str(destination)}, indent=2))


if __name__ == "__main__":
    main()
