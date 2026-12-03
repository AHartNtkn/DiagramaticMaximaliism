#!/usr/bin/env python3
"""Exact discovery of finite incidence records and transition coordinates. Python 3.10+, standard library.

The input describes finite tables, never auxiliary incidences. The output lists
all minimum-cardinality families, modulo permutation of their records, and all
minimum-data-cell families. These are different optimization problems.
"""
from __future__ import annotations

import argparse
import itertools as it
import json
import math
from functools import lru_cache
from fractions import Fraction
from pathlib import Path
from copy import deepcopy

from check import validate_spec


def subsets(xs, minimum=1):
    xs = tuple(xs)
    for size in range(minimum, len(xs) + 1):
        yield from it.combinations(xs, size)


def minimum_covers(masks, prices, count, exact=False):
    """All optimal covers; exact=True requires every obligation exactly once.

    Recurrence branches on one uncovered obligation and considers every eligible
    candidate covering it. Every branch strictly increases the covered mask.
    """
    if (type(count) is not int or count < 0 or type(exact) is not bool or len(masks) != len(prices)
            or any(type(p) is not int or p <= 0 for p in prices)
            or any(type(mask) is not int or mask < 0 or mask.bit_length() > count for mask in masks)):
        raise ValueError("Invalid cover masks, prices or obligation count")
    full = (1 << count) - 1
    by_bit = [[i for i, m in enumerate(masks) if m >> j & 1]
              for j in range(count)]

    if any(not options for options in by_bit):
        return {"value": None, "families": []}
    forced = sorted({options[0] for options in by_bit if len(options) == 1})
    covered_by_forced = 0
    for i in forced:
        if exact and covered_by_forced & masks[i]:
            return {"value": None, "families": []}
        covered_by_forced |= masks[i]

    @lru_cache(None)
    def solve(covered):
        if covered == full:
            return 0, ((),)
        choices = []
        for j in range(count):
            if not (covered >> j & 1):
                options = [i for i in by_bit[j]
                           if not exact or not (masks[i] & covered)]
                if not options:
                    return math.inf, ()
                choices.append(options)
        options = sorted(min(choices, key=len),
                         key=lambda i: (Fraction(prices[i], (masks[i] & ~covered).bit_count()),
                                        -(masks[i] & ~covered).bit_count(), i))
        best = math.inf
        answers = set()
        for i in options:
            remainder = full ^ (covered | masks[i])
            # A valid lower bound: each remaining candidate covers at most
            # max_gain currently uncovered obligations, and costs >= min_price.
            if best < math.inf and remainder:
                available = [j for j, m in enumerate(masks)
                             if m & remainder and
                             (not exact or not (m & (covered | masks[i])))]
                if not available:
                    continue
                gain = max((masks[j] & remainder).bit_count() for j in available)
                lower = max(((remainder.bit_count() + gain - 1) // gain) * min(prices[j] for j in available),
                            math.ceil(remainder.bit_count() * min(
                                Fraction(prices[j], (masks[j] & remainder).bit_count()) for j in available)))
                if prices[i] + lower > best:
                    continue
            tail_cost, tails = solve(covered | masks[i])
            cost = prices[i] + tail_cost
            if cost < best:
                best, answers = cost, set()
            if cost == best and cost < math.inf:
                for tail in tails:
                    answers.add(tuple(sorted((i,) + tail)))
        return best, tuple(sorted(answers))

    cost, families = solve(covered_by_forced)
    if cost == math.inf:
        return {"value": None, "families": []}
    return {"value": cost + sum(prices[i] for i in forced),
            "families": [sorted((*forced, *family)) for family in families]}


def quotient_graph(matrix):
    groups = {}
    for i, row in enumerate(matrix):
        groups.setdefault(tuple(row), []).append(i)
    blocks = list(groups.values())
    table = [[matrix[b[0]][c[0]] for c in blocks] for b in blocks]
    unequal = all(table[i][j] == (i != j) for i in range(len(blocks))
                  for j in range(len(blocks)))
    return {"blocks": blocks, "matrix": table, "inequality_decoder": unequal}


def graph_result(spec):
    matrix = spec["matrix"]
    n = len(spec["states"])
    edges = [(i, j) for i in range(n) for j in range(i + 1, n) if matrix[i][j]]
    index = {e: j for j, e in enumerate(edges)}
    records, masks = [], []
    for support in subsets(range(n), 2):
        pairs = tuple(it.combinations(support, 2))
        if all(matrix[i][j] for i, j in pairs):
            masks.append(sum(1 << index[p] for p in pairs))
            records.append({"support": list(support), "data_cells": 1 + len(support)})
    exact = spec.get("unique_evidence", False)
    return {"obligations": [list(e) for e in edges], "candidates": records,
            "minimum_records": minimum_covers(masks, [1] * len(masks), len(edges), exact),
            "minimum_data_cells": minimum_covers(masks, [r["data_cells"] for r in records], len(edges), exact),
            "quotient": quotient_graph(matrix),
            "baselines": {"dense_answer_cells": n * (n - 1) // 2,
                          "tuple_records": len(edges), "tuple_data_cells": 3 * len(edges)},
            "task": {"boolean_query_all_pairs": True, "diagonal_answer": False,
                     "quotient_requires_full_relation_factorization": True, "unique_evidence": exact}}


def relation_result(spec):
    """Independent role incidences: exact Boolean tensor factorization."""
    sizes = [len(s) for s in spec["sorts"]]
    positives = sorted(set(map(tuple, spec["true_tuples"])))
    index = {t: i for i, t in enumerate(positives)}
    records, masks = [], []
    for supports in it.product(*(tuple(subsets(range(n))) for n in sizes)):
        tuples = tuple(it.product(*supports))
        if all(t in index for t in tuples):
            records.append({"supports": [list(s) for s in supports],
                            "data_cells": 1 + sum(map(len, supports))})
            masks.append(sum(1 << index[t] for t in tuples))
    exact = spec.get("unique_evidence", False)
    return {"obligations": [list(t) for t in positives], "candidates": records,
            "minimum_records": minimum_covers(masks, [1] * len(masks), len(positives), exact),
            "minimum_data_cells": minimum_covers(masks, [r["data_cells"] for r in records], len(positives), exact),
            "baselines": {"dense_answer_cells": math.prod(sizes),
                          "tuple_records": len(positives),
                          "tuple_data_cells": (1 + len(sizes)) * len(positives)}}


PURE = [(0, 1), (None, 0), (1, None)]
ALL_BOOLEAN = list(it.product((None, 0, 1), repeat=2))


def behavioral_quotient(delta):
    """Coarsest equivalence preserving enabledness and all continuations."""
    n = len(delta)
    blocks = [0] * n
    while True:
        signatures = [tuple(None if t is None else blocks[t] for t in row)
                      for row in delta]
        keys = {}
        next_blocks = [keys.setdefault(sig, len(keys)) for sig in signatures]
        if next_blocks == blocks:
            groups = [[i for i in range(n) if blocks[i] == k] for k in range(len(keys))]
            return groups
        blocks = next_blocks


def transition_result(spec):
    delta = spec["delta"]
    n, a_count = len(spec["states"]), len(spec["commands"])
    alphabet = PURE if spec.get("alphabet", "pure") == "pure" else ALL_BOOLEAN
    quotient = behavioral_quotient(delta)
    cls = {s: i for i, block in enumerate(quotient) for s in block}
    distinguish = [(s, t) for s in range(n) for t in range(s + 1, n)
                   if spec.get("identify_state", True) or cls[s] != cls[t]]
    disabled = [(s, a) for s in range(n) for a in range(a_count) if delta[s][a] is None]
    obligations = [["separate", s, t] for s, t in distinguish] + [["block", s, a] for s, a in disabled]
    records, masks, valid_count = [], [], 0
    for bits in it.product((0, 1), repeat=n):
        options = []
        for a in range(a_count):
            options.append([op for op in alphabet
                            if all(delta[s][a] is None or op[bits[s]] == bits[delta[s][a]]
                                   for s in range(n))])
        for effects in it.product(*options):
            valid_count += 1
            covered = [bits[s] != bits[t] for s, t in distinguish]
            covered += [effects[a][bits[s]] is None for s, a in disabled]
            mask = sum((1 << i) for i, flag in enumerate(covered) if flag)
            if not mask:
                continue
            nontrivial = sum(op != (0, 1) for op in effects)
            records.append({"bits": list(bits), "effects": [list(op) for op in effects],
                            "state_incidences": sum(bits), "command_incidences": nontrivial,
                            "data_cells": 1 + sum(bits) + 2 * nontrivial})
            masks.append(mask)
    covered = 0
    for mask in masks:
        covered |= mask
    uncovered = [o for j, o in enumerate(obligations) if not (covered >> j & 1)]
    transitions = sum(t is not None for row in delta for t in row)
    return {"obligations": obligations, "candidates": records,
            "valid_probe_count": valid_count, "uncovered": uncovered,
            "minimum_records": minimum_covers(masks, [1] * len(masks), len(obligations)),
            "minimum_data_cells": minimum_covers(masks, [r["data_cells"] for r in records], len(obligations)),
            "behavioral_quotient": quotient,
            "task_quotient": [[s] for s in range(n)] if spec.get("identify_state", True) else quotient,
            "baselines": {"dense_answer_cells": n * a_count,
                          "transition_tuple_records": transitions,
                          "transition_tuple_data_cells": 4 * transitions}}


def synthesize(spec):
    validate_spec(spec)
    kind = spec["signature"]
    if kind == "symmetric_irreflexive_relation":
        result = graph_result(spec)
    elif kind == "finite_relation":
        result = relation_result(spec)
    elif kind == "partial_unary_operations":
        result = transition_result(spec)
    else:
        raise ValueError("Unsupported finite signature: " + kind)
    return {"name": spec["name"], "source": deepcopy(spec), **result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    from display_json import read, write
    try:
        subject = read(args.input)
        results = [synthesize(s) for s in subject] if isinstance(subject, list) else synthesize(subject)
        write(args.output, results)
    except (ValueError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    for result in results if isinstance(results, list) else [results]:
        print(json.dumps({"name": result["name"], "candidates": len(result["candidates"]),
                          "minimum_records": result["minimum_records"]["value"],
                          "record_optima": len(result["minimum_records"]["families"]),
                          "minimum_data_cells": result["minimum_data_cells"]["value"]}))


if __name__ == "__main__":
    main()
