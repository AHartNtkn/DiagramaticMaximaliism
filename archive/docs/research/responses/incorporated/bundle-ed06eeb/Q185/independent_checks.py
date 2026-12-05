#!/usr/bin/env python3
"""Independent finite checks for the three native systems in Q185.

This file does not import the diagram synthesizer.  The transition functions
below state the native laws directly.  Reachability is checked two ways:
work-list closure and exhaustive evaluation of every action word of length at
most |D|-1, where D is a proved finite invariant domain.  Removing repetitions
from a reachable path proves that this word bound suffices for reachability.

Run: python3 independent_checks.py
The only output is the JSON verification record.  No third-party packages are
required.
"""

from collections import deque
from itertools import product
import json
from typing import Callable, Hashable, Iterable, Optional


State = Hashable
Step = Callable[[State, str], Optional[State]]
ACTIONS = ("r", "s")


def persistent_step(state: int, action: str) -> Optional[int]:
    """Bits a,b,c,d; discard precisely those steps that add no new fact."""
    if action == "r":
        return state | 4 if state & 1 and not state & 4 else None
    if action == "s":
        return state | 8 if state & 3 == 3 and not state & 8 else None
    raise ValueError(action)


def consuming_step(state: tuple[int, ...], action: str) -> Optional[State]:
    """Integer multiplicities: r consumes a; s consumes a and b."""
    a, b, c, d = state
    if action == "r":
        return (a - 1, b, c + 1, d) if a >= 1 else None
    if action == "s":
        return (a - 1, b - 1, c, d + 1) if a >= 1 and b >= 1 else None
    raise ValueError(action)


def multiplicity_step(state: tuple[int, ...], action: str) -> Optional[State]:
    """r replaces one a by two b; s replaces one b by one c."""
    a, b, c = state
    if action == "r":
        return (a - 1, b + 2, c) if a >= 1 else None
    if action == "s":
        return (a, b - 1, c + 1) if b >= 1 else None
    raise ValueError(action)


def fact_names(state: int) -> list[str]:
    return [name for i, name in enumerate("abcd") if state & (1 << i)]


def token_names(state: tuple[int, ...]) -> list[str]:
    return [name for name, count in zip("abcd", state) for _ in range(count)]


def closure(initial: State, step: Step) -> tuple[set[State], dict[State, tuple[str, ...]]]:
    reached = {initial}
    words = {initial: ()}
    queue = deque([initial])
    while queue:
        state = queue.popleft()
        for action in ACTIONS:
            successor = step(state, action)
            if successor is not None and successor not in reached:
                reached.add(successor)
                words[successor] = words[state] + (action,)
                queue.append(successor)
    return reached, words


def execute(initial: State, word: tuple[str, ...], step: Step) -> Optional[tuple[State, ...]]:
    path = [initial]
    for action in word:
        successor = step(path[-1], action)
        if successor is None:
            return None
        path.append(successor)
    return tuple(path)


def verify_system(
    *,
    name: str,
    domain: Iterable[State],
    initial: State,
    step: Step,
    goal: Callable[[State], bool],
    expected: set[State],
    encode: Callable[[State], list[str]],
    domain_justification: str,
    goal_description: str,
) -> dict:
    domain = tuple(domain)
    domain_set = set(domain)
    assert len(domain) == len(domain_set)
    assert initial in domain_set

    invariant_transition_count = 0
    for state in domain:
        for action in ACTIONS:
            successor = step(state, action)
            if successor is not None:
                invariant_transition_count += 1
                assert successor in domain_set, (name, "domain not invariant", state, action, successor)

    reached, shortest = closure(initial, step)
    assert reached == expected, (name, "incorrect native reachable set", reached, expected)

    # Independent path search: evaluate all words, rather than expanding a graph.
    # A shortest path to any reachable state has no repeated states, and hence
    # at most |D|-1 edges.  We also record all legal simple words in this range.
    word_bound = len(domain) - 1
    exhaustive_reached = set()
    examined_count = 0
    legal_count = 0
    simple_words = []
    goal_words = []
    for length in range(word_bound + 1):
        for word in product(ACTIONS, repeat=length):
            examined_count += 1
            path = execute(initial, word, step)
            if path is None:
                continue
            legal_count += 1
            exhaustive_reached.update(path)
            if len(set(path)) == len(path):
                simple_words.append(list(word))
                if goal(path[-1]):
                    goal_words.append(list(word))
    assert exhaustive_reached == reached
    assert examined_count == sum(len(ACTIONS) ** n for n in range(word_bound + 1))

    goal_states = [state for state in reached if goal(state)]
    assert bool(goal_states) == bool(goal_words)
    witness_word = min((shortest[state] for state in goal_states), key=lambda word: (len(word), word), default=None)
    witness_path = execute(initial, witness_word, step) if witness_word is not None else None

    # A negative certificate is an explicit finite set R with initial in R,
    # every legal successor in R, and no state in R satisfying the goal.
    all_successors_accounted = all(
        successor is None or successor in reached
        for state in reached
        for action in ACTIONS
        for successor in [step(state, action)]
    )
    assert all_successors_accounted

    stable_states = sorted(reached, key=lambda state: (len(shortest[state]), shortest[state]))
    edges = [
        {"from": encode(state), "action": action, "to": encode(successor)}
        for state in stable_states
        for action in ACTIONS
        for successor in [step(state, action)]
        if successor is not None
    ]
    rows = [
        {
            "state": encode(state),
            "successors": {
                action: None if step(state, action) is None else encode(step(state, action))
                for action in ACTIONS
            },
            "goal": goal(state),
        }
        for state in stable_states
    ]

    return {
        "name": name,
        "initial": encode(initial),
        "goal": goal_description,
        "domain_size": len(domain),
        "domain_justification": domain_justification,
        "domain_transition_count": invariant_transition_count,
        "reachable_count": len(reached),
        "reachable_states": [encode(state) for state in stable_states],
        "reachable_transition_count": len(edges),
        "transitions": edges,
        "goal_reachable": bool(goal_states),
        "goal_states": [encode(state) for state in stable_states if goal(state)],
        "shortest_goal_word": list(witness_word) if witness_word is not None else None,
        "shortest_goal_path": [encode(state) for state in witness_path] if witness_path is not None else None,
        "word_length_bound": word_bound,
        "action_words_examined": examined_count,
        "legal_action_words_within_bound": legal_count,
        "simple_action_words": simple_words,
        "simple_goal_words": goal_words,
        "exhaustive_words_agree_with_closure": True,
        "successor_closed": all_successors_accounted,
        "closed_set_rows": rows if not goal_states else None,
    }


def run() -> dict:
    persistent_domain = tuple(range(16))
    consuming_domain = tuple(state for state in product(range(3), repeat=4) if sum(state) <= 2)
    multiplicity_domain = tuple(
        state for state in product(range(3), repeat=3)
        if 2 * state[0] + state[1] + state[2] <= 2
    )

    persistent = verify_system(
        name="persistent_facts",
        domain=persistent_domain,
        initial=3,
        step=persistent_step,
        goal=lambda state: state & 12 == 12,
        expected={3, 7, 11, 15},
        encode=fact_names,
        domain_justification="Four Boolean facts give 16 states. Union updates preserve this domain. No-change updates are omitted.",
        goal_description="c and d hold in the same state",
    )
    consuming = verify_system(
        name="consuming_tokens",
        domain=consuming_domain,
        initial=(1, 1, 0, 0),
        step=consuming_step,
        goal=lambda state: state[2] >= 1 and state[3] >= 1,
        expected={(1, 1, 0, 0), (0, 1, 1, 0), (0, 0, 0, 1)},
        encode=token_names,
        domain_justification="Nonnegative integer counts with a+b+c+d <= 2. r preserves total count; s decreases it by one.",
        goal_description="at least one c and at least one d are simultaneously available",
    )
    multiplicity = verify_system(
        name="multiplicity_required",
        domain=multiplicity_domain,
        initial=(1, 0, 0),
        step=multiplicity_step,
        goal=lambda state: state[1] >= 1 and state[2] >= 1,
        expected={(1, 0, 0), (0, 2, 0), (0, 1, 1), (0, 0, 2)},
        encode=token_names,
        domain_justification="Nonnegative integer counts with 2a+b+c <= 2. Both r:a->2b and s:b->c preserve 2a+b+c.",
        goal_description="at least one b and at least one c are simultaneously available",
    )

    # These target laws have precisely the same atomic input/output syntax.
    # The reduct omits the enabling/update law, which is the consequential data.
    persistent_reduct = {
        "species": list("abcd"),
        "initial_presence": list("ab"),
        "rules": [
            {"name": "r", "premises": ["a"], "outputs": ["c"]},
            {"name": "s", "premises": ["a", "b"], "outputs": ["d"]},
        ],
        "goal_presence": list("cd"),
    }
    consuming_reduct = {
        "species": list("abcd"),
        "initial_presence": list("ab"),
        "rules": [
            {"name": "r", "premises": ["a"], "outputs": ["c"]},
            {"name": "s", "premises": ["a", "b"], "outputs": ["d"]},
        ],
        "goal_presence": list("cd"),
    }
    assert persistent_reduct == consuming_reduct
    p_reached, _ = closure(3, persistent_step)
    c_reached, _ = closure((1, 1, 0, 0), consuming_step)
    p_unary = {name: any(state & (1 << i) for state in p_reached) for i, name in enumerate("abcd")}
    c_unary = {name: any(state[i] >= 1 for state in c_reached) for i, name in enumerate("abcd")}
    assert p_unary == c_unary == dict.fromkeys("abcd", True)
    assert persistent["goal_reachable"] and not consuming["goal_reachable"]
    persistent_after_r = persistent_step(3, "r")
    consuming_after_r = consuming_step((1, 1, 0, 0), "r")
    assert persistent_after_r is not None and consuming_after_r is not None
    assert persistent_after_r & 1 and consuming_after_r[0] == 0

    # A conjunctive rule and a disjunctive rule have the same pairwise
    # premise/conclusion incidences, but different one-step enablement.
    premise_presence = {"a", "b"}
    initial_presence = {"a"}
    and_enabled = premise_presence <= initial_presence
    or_enabled = bool(premise_presence & initial_presence)
    and_edges = sorted((premise, "d") for premise in premise_presence)
    or_edges = sorted((premise, "d") for premise in premise_presence)
    assert and_edges == or_edges and not and_enabled and or_enabled

    # A presence-only consuming model changes r:a->2b into a->b.
    # Its native reachable sets do not include simultaneous b and c.
    def boolean_multiplicity_step(state: frozenset[str], action: str) -> Optional[State]:
        if action == "r":
            return (state - {"a"}) | {"b"} if "a" in state else None
        if action == "s":
            return (state - {"b"}) | {"c"} if "b" in state else None
        raise ValueError(action)

    boolean_reached, _ = closure(frozenset({"a"}), boolean_multiplicity_step)
    boolean_goal = any({"b", "c"} <= state for state in boolean_reached)
    assert boolean_reached == {frozenset({"a"}), frozenset({"b"}), frozenset({"c"})}
    assert not boolean_goal and multiplicity["goal_reachable"]
    one_b, two_b = (0, 1, 0), (0, 2, 0)
    assert tuple(x > 0 for x in one_b) == tuple(x > 0 for x in two_b)
    assert multiplicity_step(one_b, "s") == (0, 0, 1)
    assert multiplicity_step(two_b, "s") == (0, 1, 1)

    return {
        "verification": "all assertions passed",
        "systems": [persistent, consuming, multiplicity],
        "total_action_words_examined": sum(
            system["action_words_examined"] for system in (persistent, consuming, multiplicity)
        ),
        "atomic_reduct_comparison": {
            "identical": True,
            "reduct": persistent_reduct,
            "persistent_unary_attainability": p_unary,
            "consuming_unary_attainability": c_unary,
            "joint_goal_differs": True,
            "separating_observation": {
                "action": "r from initial a+b; observe whether a remains",
                "persistent_result": fact_names(persistent_after_r),
                "consuming_result": token_names(consuming_after_r),
            },
        },
        "and_or_comparison": {
            "initial": ["a"],
            "same_atomic_edges": and_edges,
            "and_enabled": and_enabled,
            "or_enabled": or_enabled,
            "separating_observation": "attempt the rule from the state with a alone",
        },
        "multiplicity_comparison": {
            "integer_goal_reachable": multiplicity["goal_reachable"],
            "presence_only_goal_reachable": boolean_goal,
            "presence_only_reachable_states": sorted([sorted(state) for state in boolean_reached]),
            "same_presence_states": [list(one_b), list(two_b)],
            "different_s_successors": [list(multiplicity_step(one_b, "s")), list(multiplicity_step(two_b, "s"))],
            "separating_observation": "count b before applying s",
        },
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
