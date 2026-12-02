#!/usr/bin/env python3
"""Replay the two independent checks performed during the Q97 review.

This file reconstructs the previously executed inline checks. It loads the
reviewed engine and checker from the surrounding bundle and compares their
results with direct finite enumeration. It does not construct a holdout.
"""

import importlib.util
import itertools
import json
from pathlib import Path
import random
import sys


BASE = Path(__file__).resolve().parents[1]


class ReviewFailure(Exception):
    """An independently computed result disagrees with an implementation."""


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def load_module(name):
    specification = importlib.util.spec_from_file_location(
        "q97_review_" + name, BASE / (name + ".py"))
    if specification is None or specification.loader is None:
        raise ReviewFailure("could not load reviewed module: " + name)
    module = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(module)
    return module


def check_native_functions(engine, checker):
    """Enumerate exactly the same truth functions as the original inline run."""
    counts = {profile: 0 for profile in engine.PROFILES}
    total = 0
    for arity in range(5):
        rows = list(itertools.product((0, 1), repeat=arity))
        literals = {tuple([bit] * len(rows)) for bit in (0, 1)} | {
            tuple(row[index] ^ flip for row in rows)
            for index in range(arity) for flip in (0, 1)
        }
        parity = {
            tuple(bit ^ (sum(row[index] for index in range(arity)
                             if mask >> index & 1) % 2) for row in rows)
            for bit in (0, 1) for mask in range(1 << arity)
        }
        for truth in itertools.product((0, 1), repeat=len(rows)):
            total += 1
            monotone = all(
                not truth[first] or truth[second]
                for first, left in enumerate(rows)
                for second, right in enumerate(rows)
                if all(a <= b for a, b in zip(left, right))
            )
            expected = {
                "affine": truth in literals,
                "euclidean": truth in literals,
                "order": monotone,
                "wiring": truth in parity,
            }
            programs = engine.native_programs(arity, truth)
            for profile in engine.PROFILES:
                program = checker.native_program(profile, arity, truth)
                if ((programs[profile] is not None) != expected[profile]
                        or program != programs[profile]):
                    raise ReviewFailure(canonical({
                        "check": "membership", "arity": arity,
                        "truth": truth, "profile": profile,
                        "expected": expected[profile],
                        "engine": programs[profile], "checker": program,
                    }))
                if program is not None:
                    counts[profile] += 1
                    values = [checker.native_evaluate(program, row) for row in rows]
                    if values != list(truth):
                        raise ReviewFailure(canonical({
                            "check": "evaluation", "arity": arity,
                            "truth": truth, "profile": profile,
                            "program": program,
                        }))
    return {
        "all_boolean_functions_through_arity": 4,
        "functions": total,
        "admitted_counts": counts,
        "ok": True,
    }


def check_pareto_frontiers(engine, checker):
    """Replay the original seeded instances and exhaustive subset comparison."""
    generator = random.Random(971903)
    for test in range(2000):
        obligation_count = generator.randrange(1, 9)
        candidate_count = generator.randrange(1, 14)
        observations = []
        for index in range(candidate_count):
            mask = generator.randrange(1 << obligation_count)
            vector = generator.choice([(1, 0, 0), (0, 1, 0), (0, 0, 4)])
            observations.append({
                "id": f"{index:03}",
                "covers": [position for position in range(obligation_count)
                           if mask >> position & 1],
                "cost": list(vector),
            })
        best = {}
        for flags in range(1 << candidate_count):
            mask = 0
            vector = [0, 0, 0]
            identifiers = []
            for index, observation in enumerate(observations):
                if flags >> index & 1:
                    for position in observation["covers"]:
                        mask |= 1 << position
                    vector = [first + second for first, second
                              in zip(vector, observation["cost"])]
                    identifiers.append(observation["id"])
            if mask == (1 << obligation_count) - 1:
                vector = tuple(vector)
                identifiers = tuple(identifiers)
                if vector not in best or identifiers < best[vector]:
                    best[vector] = identifiers
        costs = [
            vector for vector in best
            if not any(other != vector
                       and all(first <= second for first, second in zip(other, vector))
                       for other in best)
        ]
        expected = [
            {"cost": list(vector), "observation_ids": list(best[vector]),
             "absorption": []}
            for vector in sorted(costs)
        ]
        engine_result = engine.pareto_frontier(observations, obligation_count, [])
        checker_result = checker.exact_frontier(observations, obligation_count, [])
        if expected != engine_result or expected != checker_result:
            raise ReviewFailure(canonical({
                "case": test, "m": obligation_count,
                "obs": observations, "want": expected,
                "engine": engine_result, "checker": checker_result,
            }))
    return {
        "ok": True,
        "exhaustive_subset_comparisons": 2000,
        "max_candidates": 13,
        "max_obligations": 8,
        "seed": 971903,
    }


def main():
    try:
        engine = load_module("engine")
        checker = load_module("checker")
        native = check_native_functions(engine, checker)
        pareto = check_pareto_frontiers(engine, checker)
        print(canonical({
            "schema": "q97.review-receipt/1", "ok": True,
            "native_functions": native, "pareto_frontiers": pareto,
        }))
        return 0
    except (ReviewFailure, OSError, ValueError) as error:
        print(canonical({"ok": False, "error": str(error)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
