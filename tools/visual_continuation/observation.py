#!/usr/bin/env python3
"""Synthesize an attainable observation policy from a finite native machine.

Only two decisions are available: READ the current native output, or APPLY one
allowed native action. APPLY changes the current state and provides no state
information; a later READ is a separate decision. Every decision costs one.
The planner preserves pairs (initial member, current member), so learning the
current state is not silently substituted for identifying the initial member.

Run without arguments for three complete examples. Run with --self-test to
check the examples, origin/current correlation, minimal ranks, and budget
failure. A JSON request has machine, query, allowed_actions, budget, and exactly
one of initial or configurations. initial is a list of native state IDs;
configurations is a list of [origin, current] pairs for a supplied uncertainty
about earlier native events. There is no operation that directly reads an ID.
"""
from __future__ import annotations

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
import heapq
from itertools import product
import json
from pathlib import Path
import sys
from time import perf_counter
from typing import Any, Iterable, Mapping

from state_trace import Machine, example_request, native_event


Config = tuple[str, str]
Belief = frozenset[Config]
MAX_BELIEFS = 100_000


def _symbol(value: Any) -> str:
    # JSON scalar syntax distinguishes the machine's outputs 0 and false.
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _answers(belief: Belief, query: str) -> tuple[str, ...]:
    column = 0 if query == "initial" else 1
    return tuple(sorted({config[column] for config in belief}))


class BudgetExceeded(RuntimeError):
    """An incomplete search; this exception is not an impossibility result."""

    def __init__(self, budget: int, discovered: int) -> None:
        self.budget = budget
        self.discovered = discovered
        super().__init__(f"Belief-state budget {budget} reached; search is incomplete")

    def to_dict(self) -> dict[str, Any]:
        return {"status": "incomplete", "reason": "belief_budget_exceeded",
                "budget": self.budget, "discovered_beliefs": self.discovered,
                "is_impossibility_result": False}


@dataclass(frozen=True)
class Branch:
    observation_key: str
    observation: dict[str, Any]
    target: int


@dataclass(frozen=True)
class Decision:
    kind: str
    action: str | None
    branches: tuple[Branch, ...]

    def description(self) -> dict[str, Any]:
        if self.kind == "READ":
            return {"kind": "READ"}
        return {"kind": "APPLY", "action": self.action}


@dataclass
class ObservationPlan:
    machine: Machine
    query: str
    allowed_actions: tuple[str, ...]
    beliefs: tuple[Belief, ...]
    decisions: tuple[tuple[Decision, ...], ...]
    ranks: dict[int, int]
    policy: dict[int, int]
    statistics: dict[str, Any]

    @property
    def resolved(self) -> bool:
        return 0 in self.ranks

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "status": "resolved" if self.resolved else "unresolvable",
            "query": self.query,
            "allowed_actions": list(self.allowed_actions),
            "unit_cost_decisions": ["READ", "APPLY"],
            "initial_configurations": [list(c) for c in sorted(self.beliefs[0])],
            "minimum_worst_case_decisions": self.ranks.get(0),
            "statistics": dict(self.statistics),
        }
        if self.resolved:
            todo = deque([0])
            seen = {0}
            nodes = []
            while todo:
                state = todo.popleft()
                node: dict[str, Any] = {
                    "id": f"B{state}",
                    "configurations": [list(c) for c in sorted(self.beliefs[state])],
                    "rank": self.ranks[state],
                    "possible_answers": list(_answers(self.beliefs[state], self.query)),
                }
                if self.ranks[state] == 0:
                    node["answer"] = _answers(self.beliefs[state], self.query)[0]
                else:
                    decision = self.decisions[state][self.policy[state]]
                    node["decision"] = decision.description()
                    node["branches"] = [
                        {"on": branch.observation, "next": f"B{branch.target}"}
                        for branch in decision.branches
                    ]
                    for branch in decision.branches:
                        if branch.target not in seen:
                            seen.add(branch.target)
                            todo.append(branch.target)
                nodes.append(node)
            result["policy"] = {"root": "B0", "nodes": nodes}
        else:
            losing = set(range(len(self.beliefs))) - self.ranks.keys()
            certificate = []
            for state in sorted(losing):
                witnesses = []
                for decision in self.decisions[state]:
                    branch = next(b for b in decision.branches if b.target in losing)
                    witnesses.append({"decision": decision.description(),
                                      "on": branch.observation,
                                      "next": f"B{branch.target}"})
                certificate.append({
                    "id": f"B{state}",
                    "configurations": [list(c) for c in sorted(self.beliefs[state])],
                    "possible_answers": list(_answers(self.beliefs[state], self.query)),
                    "nonwinning_successor_for_every_decision": witnesses,
                })
            result["obstruction"] = {
                "root": "B0",
                "meaning": "Every available decision has a feasible result remaining in this nonterminal set",
                "nodes": certificate,
            }
        return result


def plan_observations(
    machine: Machine,
    initial: Iterable[str] | None = None,
    *,
    configurations: Iterable[Config] | None = None,
    query: str = "initial",
    allowed_actions: Iterable[str] | None = None,
    budget: int = MAX_BELIEFS,
) -> ObservationPlan:
    """Return a minimum-worst-case guaranteed policy, or a checked obstruction.

    The decision graph stops at a singleton required-answer set: paying for
    further operations after success cannot improve a positive-cost policy.
    Outside those terminal beliefs, every available decision and feasible
    observation result is explored. Exhausting budget raises BudgetExceeded.
    """
    if query not in {"initial", "current"}:
        raise ValueError("query must be 'initial' or 'current'")
    if not isinstance(budget, int) or isinstance(budget, bool) or not 1 <= budget <= MAX_BELIEFS:
        raise ValueError(f"budget must be an integer from 1 to {MAX_BELIEFS}")
    if (initial is None) == (configurations is None):
        raise ValueError("Supply exactly one of initial and configurations")
    if initial is not None:
        members = tuple(initial)
        if any(not isinstance(s, str) for s in members):
            raise ValueError("Initial native IDs must be strings")
        if len(set(members)) != len(members):
            raise ValueError("Initial native IDs must be distinct")
        if not set(members) <= set(machine.states):
            raise ValueError("Every initial member must belong to the native machine")
        initial_belief: Belief = frozenset((s, s) for s in members)
    else:
        pairs = []
        for pair in configurations:  # type: ignore[union-attr]
            if not isinstance(pair, (tuple, list)) or len(pair) != 2:
                raise ValueError("Each configuration must be an [origin, current] pair")
            origin, current = pair
            if not isinstance(origin, str) or not isinstance(current, str):
                raise ValueError("Configuration IDs must be strings")
            if current not in machine.output:
                raise ValueError("Every current member must belong to the native machine")
            pairs.append((origin, current))
        initial_belief = frozenset(pairs)
    if not initial_belief:
        raise ValueError("A possible-member belief must be nonempty")
    actions = tuple(machine.transitions) if allowed_actions is None else tuple(allowed_actions)
    if any(not isinstance(a, str) for a in actions):
        raise ValueError("Allowed actions must be native action-symbol strings")
    if len(set(actions)) != len(actions) or not set(actions) <= set(machine.transitions):
        raise ValueError("Allowed actions must be distinct native action symbols")
    actions = tuple(sorted(actions))

    graph_start = perf_counter()
    beliefs = [initial_belief]
    indices = {initial_belief: 0}
    decisions: list[tuple[Decision, ...]] = []
    native_evaluations = 0

    def intern(belief: Belief) -> int:
        known = indices.get(belief)
        if known is not None:
            return known
        if len(beliefs) >= budget:
            raise BudgetExceeded(budget, len(beliefs))
        index = len(beliefs)
        beliefs.append(belief)
        indices[belief] = index
        return index

    state = 0
    while state < len(beliefs):
        belief = beliefs[state]
        if len(_answers(belief, query)) == 1:
            decisions.append(())
            state += 1
            continue
        groups: dict[str, set[Config]] = defaultdict(set)
        for config in belief:
            groups[_symbol(machine.output[config[1]])].add(config)
        read_branches = tuple(
            Branch(key, {"kind": "output", "value": json.loads(key)},
                   intern(frozenset(groups[key])))
            for key in sorted(groups)
        )
        choices = [Decision("READ", None, read_branches)]
        for action in actions:
            table = machine.transitions[action]
            next_belief = frozenset((origin, table[current]) for origin, current in belief)
            choices.append(Decision("APPLY", action, (
                Branch("applied", {"kind": "applied"}, intern(next_belief)),
            )))
        native_evaluations += len(belief) * (1 + len(actions))
        decisions.append(tuple(choices))
        state += 1
    graph_seconds = perf_counter() - graph_start

    solve_start = perf_counter()
    # Each decision is an AND edge: every feasible observation must resolve.
    # A state is an OR choice among its available decisions. Reverse counters
    # recognize an AND edge only after all successor ranks are finalized.
    incoming: dict[int, list[tuple[int, int]]] = defaultdict(list)
    remaining: dict[tuple[int, int], int] = {}
    max_rank: dict[tuple[int, int], int] = {}
    for source, choices in enumerate(decisions):
        for choice, decision in enumerate(choices):
            successors = {branch.target for branch in decision.branches}
            edge = (source, choice)
            remaining[edge] = len(successors)
            max_rank[edge] = 0
            for target in successors:
                incoming[target].append(edge)
    heap: list[tuple[int, int]] = []
    tentative: dict[int, int] = {}
    chosen: dict[int, int] = {}
    for state, belief in enumerate(beliefs):
        if len(_answers(belief, query)) == 1:
            tentative[state] = 0
            heapq.heappush(heap, (0, state))
    ranks: dict[int, int] = {}
    policy: dict[int, int] = {}
    while heap:
        rank, state = heapq.heappop(heap)
        if state in ranks or tentative[state] != rank:
            continue
        ranks[state] = rank
        if rank:
            policy[state] = chosen[state]
        for edge in incoming[state]:
            remaining[edge] -= 1
            max_rank[edge] = max(max_rank[edge], rank)
            if remaining[edge] != 0:
                continue
            source, choice = edge
            candidate = 1 + max_rank[edge]
            if source not in ranks and candidate < tentative.get(source, float("inf")):
                tentative[source] = candidate
                chosen[source] = choice
                heapq.heappush(heap, (candidate, source))
    solve_seconds = perf_counter() - solve_start
    stats = {
        "belief_states_until_goal": len(beliefs),
        "native_configuration_entries": sum(map(len, beliefs)),
        "native_output_or_transition_evaluations": native_evaluations,
        "decision_edges": sum(map(len, decisions)),
        "observation_branches": sum(len(d.branches) for choices in decisions for d in choices),
        "winning_beliefs": len(ranks),
        "nonwinning_beliefs": len(beliefs) - len(ranks),
        "graph_seconds": graph_seconds,
        "solve_seconds": solve_seconds,
        "belief_budget": budget,
        "search_complete": True,
    }
    return ObservationPlan(machine, query, actions, tuple(beliefs), tuple(decisions), ranks, policy, stats)


def verify_plan(plan: ObservationPlan) -> dict[str, Any]:
    """Check ranks/obstruction, then replay every possible native initial pair."""
    start = perf_counter()
    losing = set(range(len(plan.beliefs))) - plan.ranks.keys()
    for state, belief in enumerate(plan.beliefs):
        terminal = len(_answers(belief, plan.query)) == 1
        if terminal:
            assert plan.ranks.get(state) == 0
            continue
        if state in losing:
            assert all(any(b.target in losing for b in d.branches)
                       for d in plan.decisions[state])
        else:
            valid = [(1 + max(plan.ranks[b.target] for b in d.branches), choice)
                     for choice, d in enumerate(plan.decisions[state])
                     if all(b.target in plan.ranks for b in d.branches)]
            assert valid and plan.ranks[state] == min(rank for rank, _ in valid)
            chosen = plan.decisions[state][plan.policy[state]]
            assert all(plan.ranks[b.target] < plan.ranks[state] for b in chosen.branches)
    if not plan.resolved:
        return {"valid": True, "checked_nonwinning_beliefs": len(losing),
                "native_replays": [], "verification_seconds": perf_counter() - start}

    replays = []
    for initial_pair in sorted(plan.beliefs[0]):
        origin, current = initial_pair
        state = 0
        steps = []
        while plan.ranks[state]:
            decision = plan.decisions[state][plan.policy[state]]
            if decision.kind == "READ":
                observed = plan.machine.output[current]
                key = _symbol(observed)
                actual_observation = {"kind": "output", "value": observed}
            else:
                current = plan.machine.transitions[decision.action][current]
                key = "applied"
                actual_observation = {"kind": "applied"}
            branch = next(b for b in decision.branches if b.observation_key == key)
            assert (origin, current) in plan.beliefs[branch.target]
            assert plan.ranks[branch.target] < plan.ranks[state]
            steps.append({"decision": decision.description(), "observation": actual_observation,
                          "native_current": current})
            state = branch.target
        answer = _answers(plan.beliefs[state], plan.query)[0]
        assert answer == (origin if plan.query == "initial" else current)
        replays.append({"initial_configuration": list(initial_pair), "steps": steps,
                        "answer": answer, "decisions": len(steps)})
    worst = max(replay["decisions"] for replay in replays)
    assert worst == plan.ranks[0]
    return {"valid": True, "native_replays": replays,
            "attained_worst_case_decisions": worst,
            "verification_seconds": perf_counter() - start}


def _checked(plan: ObservationPlan) -> dict[str, Any]:
    result = plan.to_dict()
    result["verification"] = verify_plan(plan)
    return result


def demo() -> dict[str, Any]:
    m0 = Machine.from_dict(example_request()["machine"])
    m1, _ = native_event(m0, {"kind": "retune", "state": "2", "target": "2"})
    before = plan_observations(m0, ["1", "2"], query="initial")
    after = plan_observations(m1, ["1", "2"], query="initial")
    hidden = plan_observations(m0, configurations=[("1", "1"), ("1", "3")], query="current")
    assert not before.resolved
    assert after.ranks[0] == 2
    first = after.decisions[0][after.policy[0]]
    assert first.kind == "APPLY" and first.action == "tick"
    initial_read = next(d for d in after.decisions[0] if d.kind == "READ")
    assert len(initial_read.branches) == 1 and initial_read.branches[0].target == 0
    assert hidden.ranks[0] == 1
    assert hidden.decisions[0][hidden.policy[0]].kind == "READ"
    return {"M0_identify_initial_member": _checked(before),
            "M1_identify_initial_member": _checked(after),
            "M0_hidden_tick_identify_current_member": _checked(hidden)}


def _reference_ranks(plan: ObservationPlan) -> dict[int, int]:
    # Independent synchronous least-fixed-point implementation for self-tests.
    ranks = {i: 0 for i, belief in enumerate(plan.beliefs)
             if len(_answers(belief, plan.query)) == 1}
    while True:
        additions = {}
        for state, choices in enumerate(plan.decisions):
            if state in ranks:
                continue
            candidates = [1 + max(ranks[b.target] for b in decision.branches)
                          for decision in choices
                          if all(b.target in ranks for b in decision.branches)]
            if candidates:
                additions[state] = min(candidates)
        if not additions:
            return ranks
        ranks.update(additions)


def self_test() -> dict[str, Any]:
    start = perf_counter()
    examples = demo()
    erased = Machine(("1", "2"), {"1": 0, "2": 0}, {"reset": {"1": "1", "2": "1"}})
    initial = plan_observations(erased, ["1", "2"], query="initial")
    current = plan_observations(erased, ["1", "2"], query="current")
    assert not initial.resolved and current.ranks[0] == 1
    verify_plan(initial)
    verify_plan(current)
    known_origin = plan_observations(Machine.from_dict(example_request()["machine"]),
                                    configurations=[("1", "1"), ("1", "3")], query="initial")
    assert known_origin.ranks[0] == 0
    verify_plan(known_origin)
    typed = Machine(("a", "b"), {"a": False, "b": 0}, {})
    assert plan_observations(typed, ["a", "b"]).ranks[0] == 1
    m0 = Machine.from_dict(example_request()["machine"])
    m1, _ = native_event(m0, {"kind": "retune", "state": "2", "target": "2"})
    assert not plan_observations(m1, ["1", "2"], allowed_actions=[]).resolved
    try:
        plan_observations(m0, ["1", "2"], budget=1)
    except BudgetExceeded as error:
        assert error.to_dict()["is_impossibility_result"] is False
    else:
        raise AssertionError("Budget exhaustion must be reported as incomplete")

    count = 0
    states = ("a", "b")
    # All two-state, binary-output, one-action native machines; all nonempty
    # diagonal initial beliefs; both task queries and both allowed-action sets.
    for outputs in product((0, 1), repeat=2):
        for targets in product(states, repeat=2):
            machine = Machine(states, dict(zip(states, outputs)), {"step": dict(zip(states, targets))})
            for members in (("a",), ("b",), states):
                for query in ("initial", "current"):
                    for actions in ((), ("step",)):
                        plan = plan_observations(machine, members, query=query, allowed_actions=actions)
                        assert plan.ranks == _reference_ranks(plan)
                        verify_plan(plan)
                        count += 1
    return {"status": "passed", "exhaustive_small_native_cases": count,
            "examples": {name: {"status": result["status"],
                                "minimum_worst_case_decisions": result["minimum_worst_case_decisions"],
                                "belief_states_until_goal": result["statistics"]["belief_states_until_goal"]}
                         for name, result in examples.items()},
            "checks": ["native replay", "independent fixed-point ranks", "origin/current distinction",
                       "known origin with uncertain current state", "typed native outputs",
                       "restricted observation actions", "explicit incomplete budget result"],
            "seconds": perf_counter() - start}


def run_request(spec: Mapping[str, Any]) -> dict[str, Any]:
    allowed = {"machine", "initial", "configurations", "query", "allowed_actions", "budget"}
    extra = set(spec) - allowed
    if extra:
        raise ValueError(f"Unknown observation-request fields: {sorted(extra)}")
    if ("initial" in spec) == ("configurations" in spec):
        raise ValueError("Supply exactly one of initial and configurations")
    return _checked(plan_observations(
        Machine.from_dict(spec["machine"]), spec.get("initial"),
        configurations=spec.get("configurations"), query=spec.get("query", "initial"),
        allowed_actions=spec.get("allowed_actions"), budget=spec.get("budget", MAX_BELIEFS),
    ))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="JSON request; '-' reads stdin; omitted runs three examples")
    parser.add_argument("--self-test", action="store_true", help="Run native-replay and fixed-point checks")
    parser.add_argument("--compact", action="store_true", help="Emit compact JSON")
    args = parser.parse_args()
    if args.self_test and args.input:
        parser.error("--self-test does not accept an input request")
    exit_status = 0
    try:
        if args.self_test:
            result = self_test()
        elif args.input is None:
            result = demo()
        else:
            spec = json.load(sys.stdin) if args.input == "-" else json.loads(Path(args.input).read_text())
            result = run_request(spec)
    except BudgetExceeded as error:
        result = error.to_dict()
        exit_status = 2
    except (KeyError, TypeError, ValueError, OSError) as error:
        parser.error(str(error))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=None if args.compact else 2)
    sys.stdout.write("\n")
    if exit_status:
        raise SystemExit(exit_status)


if __name__ == "__main__":
    main()
