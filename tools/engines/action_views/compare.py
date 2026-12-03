"""Compare concrete storage and reading strategies for composition and exact undo."""

import argparse
from fractions import Fraction
import json

from discover import load_json, validate_source


def compare(source, streams, compositions, undos):
    n = validate_source(source)
    if any(type(k) is not int or k < 0 for k in (compositions, undos)):
        raise ValueError("Query counts must be nonnegative integers")
    commands = {command["name"]: command["table"] for command in source["commands"]}
    if not isinstance(streams, list) or len(streams) < 2:
        raise ValueError("Supply at least two separate histories")
    if not all(isinstance(w, list) and w and all(isinstance(c, str) and c in commands for c in w)
               for w in streams):
        raise ValueError("Each history must contain one or more declared command names")

    m = len(streams)
    length = sum(map(len, streams))
    mean = Fraction(length, m)
    pair_count = m * (m - 1)
    # Under uniform distinct history IDs each stream occurs equally often on each side.
    scan_f, scan_u = 6 + 2 * mean, 5 + mean
    source_pass = m + length
    joint_build = source_pass + 3 * m
    raw_cells = n * pair_count + 2 * m
    # Locate and load both cached effects per ordered pair, apply each effect
    # once per starting state and write one result per starting state.
    raw_build = joint_build + (4 + 3 * n) * pair_count
    plans = {
        "source": (0, 0, scan_f, scan_u),
        "effect": (source_pass + m, m, 10, scan_u),
        "undo": (source_pass + 2 * m, 2 * m, scan_f, 5),
        "effect_and_undo": (joint_build, 3 * m, 10, 5),
        "packed_effect_and_undo": (joint_build, 3 * m, 10, 5),
        "direct_answers": (raw_build, raw_cells, 5, 5),
    }
    totals = {name: build + compositions * f + undos * u for name, (build, _, f, u) in plans.items()}
    best = min(totals.values())
    # Changing any single letter to a different permutation changes the effect,
    # and composing on either side with a permutation preserves that distinction.
    transformations = {tuple(values) for values in commands.values()}
    read_all = len(transformations) > 1 and all(len(set(row)) == n for row in transformations)
    raw_lower = raw_cells + (length if read_all else 0)
    return {
        "source_states": n, "original_history_cells": length,
        "plans": {name: {"build": b, "additional_cells": cells, "read_composition": f,
                         "read_undo": u, "workload_total": totals[name]}
                  for name, (b, cells, f, u) in plans.items()},
        "winners_in_menu": [name for name in plans if totals[name] == best],
        "direct_answers_any_builder_lower_bound": raw_lower + 5 * (compositions + undos),
        "all_letters_needed_for_direct_table_by_permutation_argument": read_all,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source")
    parser.add_argument("streams")
    parser.add_argument("--compositions", type=int, required=True)
    parser.add_argument("--undos", type=int, required=True)
    args = parser.parse_args()
    try:
        result = compare(load_json(args.source), load_json(args.streams), args.compositions, args.undos)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    def exact(value):
        if value.denominator == 1:
            return value.numerator
        return str(value)

    print(json.dumps(result, default=exact, indent=2))


if __name__ == "__main__":
    main()
