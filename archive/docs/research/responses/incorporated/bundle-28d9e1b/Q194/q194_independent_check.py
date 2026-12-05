#!/usr/bin/env python3
"""Independent exhaustive check for the finite native token system in Q194.

No parent modules or third-party packages are imported.  An outcome is a tuple
of distinct token records.  Each token record gives the colors for which that
one token can be spent.  Tuple position is token identity within an outcome;
equal capability sets do not identify distinct tokens.  Each demanded color
must be matched to a distinct token.  The realized outcome is inspected before
the matching is chosen, so 'must' means forall outcomes, exists a matching.

Run: python3 q194_independent_check.py
The assertions verify all finite demands required for this native system and
the script prints a deterministic JSON report.
"""

from __future__ import annotations

import json
from itertools import product
from typing import FrozenSet, Optional, Tuple


COLORS = ("R", "B", "G")
PROGRAM_ORDER = ("u", "v", "w", "z", "p")
Token = FrozenSet[str]
Outcome = Tuple[Token, ...]
Demand = Tuple[int, int, int]
Matching = Tuple[int, ...]

SYSTEM: dict[str, tuple[Outcome, ...]] = {
    "u": ((frozenset("R"),), (frozenset("B"),)),
    "v": ((frozenset("RB"),),),
    "w": ((frozenset("RB"),), (frozenset("BG"),)),
    "z": ((frozenset("RG"),),),
    "p": ((frozenset("R"), frozenset("B")),),
}

ZERO: Demand = (0, 0, 0)
R: Demand = (1, 0, 0)
B: Demand = (0, 1, 0)
G: Demand = (0, 0, 1)
RB: Demand = (1, 1, 0)
MAX_TOKENS = max(len(outcome) for os in SYSTEM.values() for outcome in os)
DEMANDS: tuple[Demand, ...] = tuple(
    sorted(
        (d for d in product(range(MAX_TOKENS + 1), repeat=3)
         if sum(d) <= MAX_TOKENS),
        key=lambda d: (sum(d), d),
    )
)


def requested_colors(demand: Demand) -> tuple[str, ...]:
    assert len(demand) == 3 and all(n >= 0 for n in demand)
    return tuple(c for c, n in zip(COLORS, demand) for _ in range(n))


def consume(outcome: Outcome, demand: Demand) -> Optional[Matching]:
    """Find an injective assignment by explicitly consuming token identities."""
    requested = requested_colors(demand)
    if len(requested) > len(outcome):
        return None

    def dfs(i: int, available: tuple[int, ...]) -> Optional[Matching]:
        if i == len(requested):
            return ()
        wanted = requested[i]
        for token_id in available:
            if wanted in outcome[token_id]:
                remainder = tuple(j for j in available if j != token_id)
                tail = dfs(i + 1, remainder)
                if tail is not None:
                    return (token_id,) + tail
        return None

    matching = dfs(0, tuple(range(len(outcome))))
    if matching is not None:
        assert len(matching) == len(requested)
        assert len(set(matching)) == len(matching)
        assert all(c in outcome[t] for c, t in zip(requested, matching))
    return matching


def decision(program: str, demand: Demand, mode: str) -> bool:
    successes = tuple(consume(o, demand) is not None for o in SYSTEM[program])
    if mode == "may":
        return any(successes)
    if mode == "must":
        return all(successes)
    raise ValueError(f"Unknown mode: {mode}")


def below(left: Demand, right: Demand) -> bool:
    return all(x <= y for x, y in zip(left, right))


def frontier(feasible: frozenset[Demand]) -> frozenset[Demand]:
    return frozenset(d for d in feasible
                     if not any(d != e and below(d, e) for e in feasible))


def support(program: str, mode: str) -> frozenset[str]:
    return frozenset(c for c, d in zip(COLORS, (R, B, G))
                     if decision(program, d, mode))


def support_key(s: frozenset[str]) -> tuple[int, int]:
    return (len(s), sum(1 << i for i, c in enumerate(COLORS) if c in s))


def support_text(s: frozenset[str]) -> str:
    return "{" + ",".join(c for c in COLORS if c in s) + "}"


def demand_text(d: Demand) -> str:
    chars = requested_colors(d)
    return "+".join(chars) if chars else "empty"


def outcome_text(outcome: Outcome) -> str:
    return "+".join("[" + "".join(c for c in COLORS if c in t) + "]"
                    for t in outcome)


def quotient_report(mode: str) -> dict:
    profiles = {p: support(p, mode) for p in PROGRAM_ORDER}
    distinct = tuple(sorted(set(profiles.values()), key=support_key))
    blocks = {s: tuple(p for p in PROGRAM_ORDER if profiles[p] == s)
              for s in distinct}
    covers = tuple((s, t) for s in distinct for t in distinct
                   if s < t and not any(s < m < t for m in distinct))

    def reaches(s: frozenset[str], t: frozenset[str]) -> bool:
        pending = [s]
        seen = {s}
        while pending:
            current = pending.pop()
            for edge_start, edge_end in covers:
                if edge_start == current:
                    if edge_end == t:
                        return True
                    if edge_end not in seen:
                        seen.add(edge_end)
                        pending.append(edge_end)
        return False

    for s in distinct:
        for t in distinct:
            assert reaches(s, t) == (s < t)

    expected_blocks = {
        "may": {frozenset(("u", "v", "p")), frozenset(("w",)),
                frozenset(("z",))},
        "must": {frozenset(("u",)), frozenset(("v", "p")),
                 frozenset(("w",)), frozenset(("z",))},
    }
    expected_edges = {
        "may": {(frozenset("RB"), frozenset("RBG")),
                (frozenset("RG"), frozenset("RBG"))},
        "must": {(frozenset(), frozenset("B")),
                 (frozenset(), frozenset("RG")),
                 (frozenset("B"), frozenset("RB"))},
    }
    assert {frozenset(ps) for ps in blocks.values()} == expected_blocks[mode]
    assert set(covers) == expected_edges[mode]
    return {
        "profiles": {p: support_text(profiles[p]) for p in PROGRAM_ORDER},
        "quotient_vertices": [
            {"profile": support_text(s), "programs": list(blocks[s])}
            for s in distinct
        ],
        "cover_arrows": [[support_text(s), support_text(t)] for s, t in covers],
        "vertex_count": len(distinct),
        "arrow_count": len(covers),
        "path_relation_equals_strict_inclusion": True,
    }


def main() -> None:
    assert MAX_TOKENS == 2
    assert len(DEMANDS) == 10
    assert len(PROGRAM_ORDER) * len(DEMANDS) == 50
    assert all(len(o) <= MAX_TOKENS for os in SYSTEM.values() for o in os)

    expected_supports = {
        "may": {"u": frozenset("RB"), "v": frozenset("RB"),
                "w": frozenset("RBG"), "z": frozenset("RG"),
                "p": frozenset("RB")},
        "must": {"u": frozenset(), "v": frozenset("RB"),
                 "w": frozenset("B"), "z": frozenset("RG"),
                 "p": frozenset("RB")},
    }
    expected_frontiers = {
        "may": {"u": frozenset((R, B)), "v": frozenset((R, B)),
                "w": frozenset((R, B, G)), "z": frozenset((R, G)),
                "p": frozenset((RB,))},
        "must": {"u": frozenset((ZERO,)), "v": frozenset((R, B)),
                 "w": frozenset((B,)), "z": frozenset((R, G)),
                 "p": frozenset((RB,))},
    }

    profiles_report: dict[str, dict] = {}
    frontiers_report: dict[str, dict] = {}
    for mode in ("may", "must"):
        assert {p: support(p, mode) for p in PROGRAM_ORDER} == expected_supports[mode]
        profiles_report[mode] = quotient_report(mode)
        frontiers_report[mode] = {}
        for program in PROGRAM_ORDER:
            feasible = frozenset(d for d in DEMANDS if decision(program, d, mode))
            maximal = frontier(feasible)
            assert maximal == expected_frontiers[mode][program]
            for d in DEMANDS:
                assert (d in feasible) == any(below(d, f) for f in maximal)
            frontiers_report[mode][program] = {
                "maximal_demands": [demand_text(d) for d in sorted(maximal)],
                "all_feasible_demands": [demand_text(d) for d in DEMANDS
                                         if d in feasible],
                "downward_closure_verified": True,
            }

    # Concrete failures of tempting rival readings.
    assert decision("u", B, "may") and not decision("u", B, "must")
    assert consume(SYSTEM["u"][0], B) is None
    assert consume(SYSTEM["u"][1], B) == (0,)
    assert decision("u", R, "may") and not decision("u", R, "must")
    assert support("v", "may") == support("p", "may")
    assert support("v", "must") == support("p", "must")
    assert not decision("v", RB, "may")
    assert decision("p", RB, "must")
    assert consume(SYSTEM["v"][0], RB) is None
    assert consume(SYSTEM["p"][0], RB) == (0, 1)

    failures = [
        {"wrong_reading": "Use the may profile as a guarantee",
         "program": "u", "demand": "B", "wrong_answer": True,
         "correct_answer": False,
         "counterexample_outcome": outcome_text(SYSTEM["u"][0])},
        {"wrong_reading": "Use the must profile to deny every possibility",
         "program": "u", "demand": "R", "wrong_answer": False,
         "correct_answer": True,
         "witness_outcome": outcome_text(SYSTEM["u"][0])},
        {"wrong_reading": "Use singleton-profile equality for joint demand R+B",
         "equal_singleton_profiles": ["v", "p"],
         "joint_may_answers": {"v": False, "p": True},
         "joint_must_answers": {"v": False, "p": True}},
        {"wrong_reading": "Spend one [RB] token twice",
         "outcome": "[RB]", "demand": "R+B", "wrong_answer": True,
         "correct_answer": False},
    ]

    # Only these nine singleton inspections are available in the restricted
    # encounter.  Its eventual figure is nevertheless asked to cover all five
    # programs.  The two policies agree on every allowed inspection and disagree
    # on the larger advertised domain.
    allowed_programs = ("v", "z", "p")
    allowed_probes = tuple((p, d) for p in allowed_programs for d in (R, B, G))
    may_transcript = tuple(decision(p, d, "may") for p, d in allowed_probes)
    must_transcript = tuple(decision(p, d, "must") for p, d in allowed_probes)
    assert may_transcript == must_transcript
    separating = tuple((p, d) for p in PROGRAM_ORDER for d in (R, B, G)
                       if decision(p, d, "may") != decision(p, d, "must"))
    assert set(separating) == {("u", R), ("u", B), ("w", R), ("w", G)}
    assert ("u", B) in separating

    report = {
        "status": "all assertions passed",
        "native_system": {p: [outcome_text(o) for o in SYSTEM[p]]
                          for p in PROGRAM_ORDER},
        "token_identity": "distinct tuple positions, even for equal capabilities",
        "must_quantifiers": "for every realized outcome, some injective assignment",
        "singleton_program_color_pairs": 15,
        "finite_demands_per_program": len(DEMANDS),
        "finite_program_demand_pairs": len(PROGRAM_ORDER) * len(DEMANDS),
        "modes_checked_per_pair": ["may", "must"],
        "larger_demands": "impossible because every outcome has at most two tokens",
        "singleton_quotients": profiles_report,
        "multiset_frontiers": frontiers_report,
        "rival_figure_failures": failures,
        "restricted_encounter": {
            "allowed_singleton_probes": [
                [p, demand_text(d)] for p, d in allowed_probes
            ],
            "may_and_must_transcripts_identical": True,
            "full_scope_separating_probes": [
                [p, demand_text(d)] for p, d in separating
            ],
            "single_unlabelled_channel_for_both_possible": False,
            "reason": "The channel would need both values at u with demand B.",
            "two_labelled_channels_possible": True,
            "additional_separating_encounter": {
                "program": "u", "requested_color": "B",
                "inspected_outcome": "[R]",
                "may_policy_still_accepts_program": True,
                "must_policy_still_accepts_program": False,
            },
            "one_informative_binary_answer_separates_these_two_policies": True,
        },
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
