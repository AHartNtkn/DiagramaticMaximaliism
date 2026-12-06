#!/usr/bin/env python3
"""Finite checks for ACCESS-AND-DESIGN.md; no participant data are generated.

Run:
    python3 q184v5/theory/verify_access_design.py

The script writes verification-results.json beside itself. It verifies finite
instances of the proved statements, not human behavior or infinite theorems.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json


@dataclass(frozen=True)
class Leaf:
    action: str


@dataclass(frozen=True)
class Ask:
    experiment: str
    branches: tuple[tuple[str, "Policy"], ...]


Policy = Leaf | Ask


@dataclass(frozen=True)
class Plan:
    cost: Fraction
    policy: Policy


def synthesize(
    worlds: tuple[str, ...],
    acceptable: dict[str, frozenset[str]],
    replies: dict[str, dict[str, str]],
    costs: dict[str, Fraction],
) -> Plan | None:
    """Construct the exact finite minimax policy of Theorem 6."""
    assert worlds and len(worlds) == len(set(worlds))
    assert set(acceptable) == set(worlds)
    assert all(acceptable[w] for w in worlds)
    assert set(replies) == set(costs)
    assert all(set(table) == set(worlds) for table in replies.values())
    assert all(cost > 0 for cost in costs.values())

    @lru_cache(maxsize=None)
    def solve(residual: tuple[str, ...]) -> Plan | None:
        safe = set(acceptable[residual[0]])
        for world in residual[1:]:
            safe.intersection_update(acceptable[world])
        if safe:
            return Plan(Fraction(0), Leaf(min(safe)))

        candidates: list[Plan] = []
        for experiment in sorted(replies):
            groups: dict[str, list[str]] = {}
            for world in residual:
                groups.setdefault(replies[experiment][world], []).append(world)
            if len(groups) < 2:
                continue
            children: list[tuple[str, Plan]] = []
            for reply, members in sorted(groups.items()):
                child = solve(tuple(members))
                if child is None:
                    break
                children.append((reply, child))
            else:
                candidate_cost = costs[experiment] + max(
                    child.cost for _, child in children
                )
                policy = Ask(
                    experiment,
                    tuple((reply, child.policy) for reply, child in children),
                )
                candidates.append(Plan(candidate_cost, policy))
        if not candidates:
            return None
        return min(candidates, key=lambda plan: (plan.cost, repr(plan.policy)))

    return solve(tuple(sorted(worlds)))


def execute(
    policy: Policy,
    world: str,
    replies: dict[str, dict[str, str]],
    costs: dict[str, Fraction],
) -> tuple[str, Fraction]:
    cost = Fraction(0)
    while isinstance(policy, Ask):
        experiment = policy.experiment
        cost += costs[experiment]
        reply = replies[experiment][world]
        policy = dict(policy.branches)[reply]
    return policy.action, cost


def all_partitions(items: tuple[str, ...]) -> set[tuple[tuple[str, ...], ...]]:
    """Enumerate unordered set partitions, each in a canonical order."""
    if not items:
        return {()}
    first, *tail = items
    result: set[tuple[tuple[str, ...], ...]] = set()
    for partition in all_partitions(tuple(tail)):
        result.add(tuple(sorted(((first,),) + partition)))
        for index, block in enumerate(partition):
            merged = tuple(sorted((first,) + block))
            replacement = partition[:index] + (merged,) + partition[index + 1 :]
            result.add(tuple(sorted(replacement)))
    return result


def adequate_partition(
    partition: tuple[tuple[str, ...], ...],
    acceptable: dict[str, frozenset[str]],
) -> bool:
    return all(
        set.intersection(*(set(acceptable[world]) for world in block))
        for block in partition
    )


def no_more_informative(
    coarse: tuple[tuple[str, ...], ...],
    fine: tuple[tuple[str, ...], ...],
) -> bool:
    return all(any(set(block) <= set(parent) for parent in coarse) for block in fine)


def independent_unit_budget_solver(
    worlds: tuple[str, ...],
    acceptable: dict[str, frozenset[str]],
    replies: dict[str, dict[str, str]],
    budget: int,
) -> bool:
    """Independent Boolean feasibility recursion for a fixed query budget."""
    safe = set.intersection(*(set(acceptable[world]) for world in worlds))
    if safe:
        return True
    if budget == 0:
        return False
    for table in replies.values():
        values = set(table[world] for world in worlds)
        if len(values) < 2:
            continue
        residuals = [tuple(world for world in worlds if table[world] == value) for value in values]
        if all(
            independent_unit_budget_solver(residual, acceptable, replies, budget - 1)
            for residual in residuals
        ):
            return True
    return False


def verify_plan(
    plan: Plan,
    worlds: tuple[str, ...],
    acceptable: dict[str, frozenset[str]],
    replies: dict[str, dict[str, str]],
    costs: dict[str, Fraction],
) -> None:
    actual_costs = []
    for world in worlds:
        action, cost = execute(plan.policy, world, replies, costs)
        assert action in acceptable[world]
        actual_costs.append(cost)
    assert max(actual_costs) == plan.cost


def main() -> None:
    worlds = ("u", "v", "w")
    acceptable = {
        "u": frozenset({"a"}),
        "v": frozenset({"a", "b"}),
        "w": frozenset({"b"}),
    }
    partitions = all_partitions(worlds)
    assert len(partitions) == 5
    sufficient = [p for p in partitions if adequate_partition(p, acceptable)]
    assert len(sufficient) == 3
    least = [p for p in sufficient if all(no_more_informative(p, q) for q in sufficient)]
    assert least == []

    replies = {
        "left": {"u": "uv", "v": "uv", "w": "w"},
        "right": {"u": "u", "v": "vw", "w": "vw"},
    }
    costs = {name: Fraction(1) for name in replies}
    plan = synthesize(worlds, acceptable, replies, costs)
    assert plan is not None and plan.cost == 1
    verify_plan(plan, worlds, acceptable, replies, costs)
    assert not independent_unit_budget_solver(worlds, acceptable, replies, 0)
    assert independent_unit_budget_solver(worlds, acceptable, replies, 1)

    triangle = {
        "u": frozenset({"a", "b"}),
        "v": frozenset({"b", "c"}),
        "w": frozenset({"a", "c"}),
    }
    assert all(triangle[a] & triangle[b] for a, b in combinations(worlds, 2))
    assert not set.intersection(*(set(triangle[world]) for world in worlds))
    assert synthesize(worlds, triangle, {}, {}) is None

    parity_worlds = tuple(f"{number:03b}" for number in range(8))
    parity_acceptable = {
        world: frozenset({str(sum(map(int, world)) % 2)})
        for world in parity_worlds
    }
    parity_replies = {
        f"coordinate-{index}": {world: world[index] for world in parity_worlds}
        for index in range(3)
    }
    parity_costs = {name: Fraction(1) for name in parity_replies}
    parity_plan = synthesize(parity_worlds, parity_acceptable, parity_replies, parity_costs)
    assert parity_plan is not None and parity_plan.cost == 3
    verify_plan(parity_plan, parity_worlds, parity_acceptable, parity_replies, parity_costs)
    assert not independent_unit_budget_solver(parity_worlds, parity_acceptable, parity_replies, 2)
    assert independent_unit_budget_solver(parity_worlds, parity_acceptable, parity_replies, 3)

    direct_replies = dict(parity_replies)
    direct_replies["reliable-direct-action-reply"] = {
        world: next(iter(parity_acceptable[world])) for world in parity_worlds
    }
    direct_costs = {name: Fraction(1) for name in direct_replies}
    direct_plan = synthesize(parity_worlds, parity_acceptable, direct_replies, direct_costs)
    assert direct_plan is not None and direct_plan.cost == 1
    verify_plan(direct_plan, parity_worlds, parity_acceptable, direct_replies, direct_costs)

    fixed_support = {0, 2, 5}
    missing_coordinate = next(index for index in range(7) if index not in fixed_support)
    x = [0] * 7
    y = x.copy()
    y[missing_coordinate] = 1
    assert tuple(x[index] for index in sorted(fixed_support)) == tuple(
        y[index] for index in sorted(fixed_support)
    )
    assert x[missing_coordinate] != y[missing_coordinate]

    finite_zero_witnesses = []
    for length in range(13):
        queried = set(range(length))
        missing = length
        assert missing not in queried
        zero_replies = {index: 0 for index in queried}
        singleton_replies = {index: int(index == missing) for index in queried}
        assert zero_replies == singleton_replies
        finite_zero_witnesses.append({"queried_count": length, "unqueried_one_at": missing})

    report = {
        "status": "passed",
        "scope": "Finite mathematical checks only; no participant or empirical encounter.",
        "least_sufficient_experiment": {
            "partitions_checked": len(partitions),
            "sufficient_partitions": len(sufficient),
            "least_sufficient_partitions": len(least),
        },
        "finite_policy": {
            "three_world_optimal_cost": str(plan.cost),
            "three_bit_parity_optimal_cost": str(parity_plan.cost),
            "with_reliable_direct_reply_cost": str(direct_plan.cost),
            "independent_budget_feasibility_checks": "passed",
        },
        "pairwise_intersections_do_not_suffice": True,
        "finite_menu_collision": {
            "fixed_coordinate_support": sorted(fixed_support),
            "separating_coordinate": missing_coordinate,
        },
        "zero_stream_finite_instances": finite_zero_witnesses,
    }
    output = Path(__file__).with_name("verification-results.json")
    output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
