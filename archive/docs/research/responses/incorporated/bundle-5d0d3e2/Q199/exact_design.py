#!/usr/bin/env python3
"""Exact small finite diagram synthesis; Python 3, standard library only.

Run: python3 exact_design.py --out exact_results.json

The input of solve is an extensional native answer relation, an evidence map,
and an independently specified finite device (visible patterns and inspections).
Every encoder allowed by the evidence map is considered. Reader trees are
derived by minimax dynamic programming. This implementation optimizes worst
inspection cost, not human performance or total designer time. It makes no
universal claim outside finite, static, exact, nondestructive inspections.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import time
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Hashable


@dataclass(frozen=True)
class Probe:
    name: str
    responses: tuple[Hashable, ...]
    cost: int = 1


def reader_tree(encoding, probes, acceptable):
    """Minimum worst-path inspection cost and one complete successful tree.

    acceptable[i] is the finite set of native outputs accepted in world i.
    A leaf is allowed only if one output is accepted in *every* live world.
    """
    if len({p.name for p in probes}) != len(probes):
        raise ValueError("Probe names must be unique for executable reader trees")
    acceptable = tuple(frozenset(a) for a in acceptable)
    states_visited = 0

    @lru_cache(None)
    def visit(live):
        nonlocal states_visited
        states_visited += 1
        common = set(acceptable[live[0]])
        for i in live[1:]:
            common.intersection_update(acceptable[i])
        if common:
            answer = min(common, key=repr)
            return (0, {"answer": answer, "live_worlds": list(live)})
        best_cost, best_tree = math.inf, None
        for p in probes:
            groups = {}
            for i in live:
                r = p.responses[encoding[i]]
                groups.setdefault(r, []).append(i)
            if len(groups) <= 1:
                continue
            branches = []
            cost = 0
            for r, indices in sorted(groups.items(), key=lambda z: repr(z[0])):
                c, subtree = visit(tuple(indices))
                cost = max(cost, c)
                branches.append({"response": r, "tree": subtree})
            total = p.cost + cost
            if total < best_cost:
                best_cost = total
                best_tree = {"probe": p.name, "branches": branches}
        return (best_cost, best_tree)

    cost, tree = visit(tuple(range(len(encoding))))
    return cost, tree, states_visited


def replay(tree, pattern_index, probes):
    pmap = {p.name: p for p in probes}
    inspections = 0
    while "answer" not in tree:
        probe = pmap[tree["probe"]]
        r = probe.responses[pattern_index]
        inspections += probe.cost
        tree = next(b["tree"] for b in tree["branches"] if b["response"] == r)
    return tree["answer"], inspections


def solve(evidence, pattern_count, probes, tasks):
    """Search all evidence-respecting encoders; returns the exact optimum.

    evidence[i] is the producer's acquired evidence in native world i.
    Each task maps each world to the set of permissible native answers.
    Questions are chosen after the encoder has been fixed.
    """
    if not evidence or pattern_count < 1 or not tasks:
        raise ValueError("Nonempty evidence, patterns and tasks are required")
    if any(len(a) != len(evidence) for a in tasks.values()):
        raise ValueError("Every task must describe every world")
    if any(p.cost <= 0 or len(p.responses) != pattern_count for p in probes):
        raise ValueError("Probe costs must be positive; every pattern needs a response")
    classes = tuple(dict.fromkeys(evidence))
    class_index = {e: i for i, e in enumerate(classes)}
    best = math.inf
    optimal_count = 0
    representative = None
    tried = 0
    visited = 0
    start = time.perf_counter()
    for code in itertools.product(range(pattern_count), repeat=len(classes)):
        tried += 1
        encoding = tuple(code[class_index[e]] for e in evidence)
        trees = {}
        costs = {}
        for name, accepted in tasks.items():
            c, tree, count = reader_tree(encoding, probes, accepted)
            visited += count
            trees[name] = tree
            costs[name] = c
        score = max(costs.values())
        if score < best:
            best = score
            optimal_count = 1
            representative = {"encoding": list(encoding), "costs": costs, "readers": trees}
        elif score == best and score < math.inf:
            optimal_count += 1
    if representative is not None:
        for name, accepted in tasks.items():
            for i, pattern in enumerate(representative["encoding"]):
                ans, c = replay(representative["readers"][name], pattern, probes)
                assert ans in accepted[i]
                assert c <= representative["costs"][name]
    return {
        "feasible": best < math.inf,
        "optimum_worst_inspections": None if best == math.inf else best,
        "optimal_encoders": optimal_count,
        "encoders_examined": tried,
        "reader_subproblems": visited,
        "elapsed_seconds": time.perf_counter() - start,
        "representative": representative,
    }


def partitions(items):
    """Every set partition, once, in a deterministic order."""
    if not items:
        yield ()
        return
    first, rest = items[0], items[1:]
    for p in partitions(rest):
        yield ((first,),) + p
        for j in range(len(p)):
            yield p[:j] + ((first,) + p[j],) + p[j + 1:]


def common_answer(block, acceptable):
    common = set(acceptable[block[0]])
    for i in block[1:]:
        common.intersection_update(acceptable[i])
    return common


def all_demos():
    # Native worlds (a,b); source law and physical device are independent inputs.
    worlds = tuple(itertools.product((0, 1), repeat=2))
    patterns = tuple(itertools.product((0, 1), repeat=2))
    physical = (
        Probe("left_height", tuple(a for a, b in patterns)),
        Probe("right_height", tuple(b for a, b in patterns)),
    )
    q = {
        "first_native_bit": tuple({a} for a, b in worlds),
        "native_parity": tuple({a ^ b} for a, b in worlds),
    }
    synthesis = solve(tuple(range(4)), 4, physical, q)
    assert synthesis["optimum_worst_inspections"] == 1
    identity_costs = {
        name: reader_tree(tuple(range(4)), physical, accepted)[0]
        for name, accepted in q.items()
    }
    assert identity_costs == {"first_native_bit": 1, "native_parity": 2}
    q_and = {"first_native_bit": q["first_native_bit"],
             "native_conjunction": tuple({a & b} for a, b in worlds)}
    changed_law = solve(tuple(range(4)), 4, physical, q_and)
    assert changed_law["optimum_worst_inspections"] == 1
    encoded_old = tuple(synthesis["representative"]["encoding"])
    old_on_new = reader_tree(encoded_old, physical, q_and["native_conjunction"])[0]

    # Unobservable parity cannot be restored by any choice of marks or decoder.
    missing_access = solve(tuple(a for a, b in worlds), 4, physical, q)
    assert not missing_access["feasible"]

    # Pairwise compatibility is weaker than one common witness.
    acceptable = ({"red", "blue"}, {"blue", "green"}, {"red", "green"})
    assert all(acceptable[i] & acceptable[j] for i, j in itertools.combinations(range(3), 2))
    assert not set.intersection(*(set(x) for x in acceptable))
    valid = [p for p in partitions(tuple(range(3)))
             if all(common_answer(block, acceptable) for block in p)]
    minimum = min(map(len, valid))
    minimal = [p for p in valid if len(p) == minimum]
    assert minimum == 2 and len(minimal) == 3

    # Marginal answers do not ensure joint consistency for a retained witness.
    joint = ({(0, 0), (1, 1)}, {(0, 1), (1, 0)})
    marginal_ok = all(set(x[k] for x in joint[0]) & set(x[k] for x in joint[1])
                      for k in (0, 1))
    assert marginal_ok and not (joint[0] & joint[1])

    # Exact worst-case decision-tree lower bound for black-box parity, n<=7.
    parity_checks = []
    for n in range(1, 8):
        ws = tuple(itertools.product((0, 1), repeat=n))
        ps = tuple(Probe("bit_" + str(j), tuple(w[j] for w in ws)) for j in range(n))
        c, _, count = reader_tree(tuple(range(len(ws))), ps,
                                  tuple({sum(w) % 2} for w in ws))
        assert c == n
        parity_checks.append({"n": n, "minimum_probes": c, "subproblems": count})

    return {
        "scope": "finite static exact inspections; formal reader; no human timing claim",
        "native_worlds": worlds,
        "physical_patterns": patterns,
        "derived_encoding": synthesis,
        "identity_encoding_query_costs": identity_costs,
        "changed_law": changed_law,
        "old_encoding_cost_on_new_conjunction": old_on_new,
        "access_loss": missing_access,
        "witness_counterexample": {"accepted": [sorted(s) for s in acceptable],
            "minimum_messages": minimum, "incomparable_minimum_partitions": minimal},
        "joint_counterexample": {"accepted": [sorted(s) for s in joint],
            "all_marginals_feasible": marginal_ok, "joint_feasible": False},
        "black_box_parity": parity_checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    result = all_demos()
    text = json.dumps(result, indent=2, sort_keys=True)
    if args.out:
        args.out.write_text(text + "\n", encoding="utf-8")
        print(args.out)
    else:
        print(text)


if __name__ == "__main__":
    main()
