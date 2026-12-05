#!/usr/bin/env python3
"""Synthesize a finite graphical convention from a blank calibrated strip.

This deliberately small demonstration language assigns one occupied cell to
each supplied native name. It does NOT receive a source-to-position mapping,
a source-to-pigment mapping, a primary reading rule, a feature list, a gap, or
a starting picture. All injections, pigments, and available primary commands
are searched. The independently stated device commands are:

* pigment: select every occupied cell with the tapped cell's pigment;
* flood: select every occupied cell reached by horizontal foreground steps,
  without regard to pigment.

The native task is exact physical selection of the equivalence class of a
queried name. Named-address registration is an output of synthesis. A reader
can locate the queried name using the resulting displayed labels; this script
counts the subsequent physical selection command. It does not measure human
label search, training, attention, or spontaneous choice of command.
One designated primary command must work for every queried name. A different
language permitting query-dependent primary commands has additional designs
and is not covered by this module's feasibility or optimum claims.

Risk uses a stated controller: a uniform query, the designated correct
primary command with probability 1-p, and a uniformly chosen other available
command with probability p. All commands use the same tapped native name.
The alternate-command error fraction is reported separately, so it is not
mistaken for a measured human error probability or a count of visual cues.

Usage:
    python3 token_synthesis.py --output token-results.json
    python3 token_synthesis.py
    python3 token_synthesis.py --partition '[["a","c"],["b","d"]]' \
        --widths 4,5,7 --pigments 2 --actions pigment,flood --p 1/2
    python3 token_synthesis.py --constructive \
        --partition '[["a","b"],["c"],["d"]]' --widths 4,5,6 --pigments 3

Only Python's standard library is needed. Importing this module performs no
search and produces no output. Functions accept arbitrary finite partitions;
exhaustive search grows as choose(W,n) * n! * pigments**n.
"""

from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
import json
from math import comb, factorial
from pathlib import Path


ACTIONS = ("pigment", "flood")


def normalize_partition(partition):
    """Validate native partition data, retaining no graphical information."""
    raw_blocks = tuple(tuple(block) for block in partition)
    if not raw_blocks or any(not block for block in raw_blocks):
        raise ValueError("A native partition must have nonempty blocks.")
    raw_names = tuple(name for block in raw_blocks for name in block)
    if any(not isinstance(name, str) or not name for name in raw_names):
        raise ValueError("Native names must be nonempty strings.")
    blocks = tuple(sorted(tuple(sorted(block)) for block in raw_blocks))
    names = tuple(sorted(raw_names))
    if len(set(names)) != len(names):
        raise ValueError("Native blocks must be disjoint, with no repeated name.")
    wanted = {name: frozenset(block) for block in blocks for name in block}
    return blocks, names, wanted


def blank_strip_candidates(names, width, pigments=2):
    """Enumerate every raw cell assignment in the declared language."""
    names = tuple(names)
    if width < 0 or pigments < 1:
        raise ValueError("Width must be nonnegative and pigments positive.")
    for positions in combinations(range(width), len(names)):
        for ordered_names in permutations(names):
            registration = dict(zip(positions, ordered_names))
            for values in product(range(pigments), repeat=len(names)):
                yield registration, dict(zip(positions, values))


def raw_selection(action, seed, pixels):
    """A source-independent device operation on raw occupied cells."""
    if seed not in pixels:
        raise ValueError("The seed must address an occupied cell.")
    if action == "pigment":
        return frozenset(x for x, value in pixels.items()
                         if value == pixels[seed])
    if action == "flood":
        reached = {seed}
        pending = [seed]
        while pending:
            x = pending.pop()
            for y in (x - 1, x + 1):
                if y in pixels and y not in reached:
                    reached.add(y)
                    pending.append(y)
        return frozenset(reached)
    raise ValueError("Unknown physical action: " + str(action))


def native_effects(registration, pixels, available=ACTIONS):
    """Interpret actual selected cells using the synthesized registration."""
    if set(registration) != set(pixels):
        raise ValueError("Every occupied cell needs exactly one registered name.")
    return {
        name: {
            action: frozenset(registration[x]
                              for x in raw_selection(action, seed, pixels))
            for action in available
        }
        for seed, name in registration.items()
    }


def canonical_key(registration, pixels, primary):
    """A deterministic tie rule without assigning mathematical preference."""
    return (
        tuple(sorted(registration)),
        tuple(registration[x] for x in sorted(registration)),
        tuple(pixels[x] for x in sorted(pixels)),
        ACTIONS.index(primary),
    )


def as_fraction_record(value):
    value = Fraction(value)
    return {"numerator": value.numerator, "denominator": value.denominator}


def describe_design(registration, pixels, primary, available, wanted,
                    width, p):
    effects = native_effects(registration, pixels, available)
    names = tuple(sorted(wanted))
    alternatives = tuple(action for action in available if action != primary)
    wrong = sum(effects[name][action] != wanted[name]
                for name in names for action in alternatives)
    trials = len(names) * len(alternatives)
    coefficient = Fraction(wrong, trials) if trials else Fraction(0)
    return {
        "canvas_width": width,
        "occupied_span": max(pixels) - min(pixels) + 1,
        "ink_cells": len(pixels),
        "registration": {name: x for x, name in sorted(registration.items())},
        "pixels": {str(x): pixels[x] for x in sorted(pixels)},
        "primary": primary,
        "available_actions": list(available),
        "primary_cost": 1,
        "alternate_wrong_queries": wrong,
        "alternate_query_action_pairs": trials,
        "alternate_error_fraction": as_fraction_record(coefficient),
        "p": as_fraction_record(p),
        "controller_error_probability": as_fraction_record(p * coefficient),
        "per_query": {
            name: {
                "required": sorted(wanted[name]),
                "returns": {action: sorted(effects[name][action])
                            for action in available},
                "valid": {action: effects[name][action] == wanted[name]
                          for action in available},
            }
            for name in names
        },
    }


def constructive_optimum(partition, width, pigments=2, available=ACTIONS,
                         p=Fraction(1, 2)):
    """Construct an exact optimum for one global primary command.

    The chosen primary command must work for every query; query-dependent
    primary-command tables are outside this demonstration language.

    Let n be the number of names, k the number of classes, r the pigment
    count, and g=W-n the available blank cells. When both commands exist:

    * If r>=k, give every class its own pigment. If g>=k-1, separate every
      class by a blank. Otherwise isolate the g largest classes, put all
      remaining k-g classes in one run, and separate the g+1 runs by g
      blanks. The error fraction is the sum of the k-g smallest sizes / n.
    * If r<k, a correct primary must be flood, requiring g>=k-1. Separate
      every class by a blank. Give the r-1 largest classes distinct pigments
      and give all remaining k-r+1 classes one final pigment. The alternate
      error fraction is the sum of those k-r+1 smallest sizes / n.

    Necessity: with a correct pigment primary, each class has one distinct
    pigment. An alternate flood is correct for a class exactly when that
    class occupies one exclusive run. At most g+1 foreground runs exist.
    If g<k-1, at least one run is not an exclusive class, leaving at most g
    correct classes. With a correct flood primary, alternate pigment is
    correct for a class exactly when that whole class has an exclusive
    pigment. If r<k, at least one pigment is needed for the remaining
    classes, leaving at most r-1 correct classes. Both weighted bounds are
    attained by protecting the largest classes.

    This optimizes the declared uniform-query controller. Other priors
    require corresponding class weights. It does not measure human error.
    """
    blocks, names, wanted = normalize_partition(partition)
    available = tuple(available)
    p = Fraction(p)
    if width < 0 or pigments < 1:
        raise ValueError("Width must be nonnegative and pigments positive.")
    if not available or len(set(available)) != len(available):
        raise ValueError("Available commands must be a nonempty distinct list.")
    if any(action not in ACTIONS for action in available):
        raise ValueError("Only the two calibrated commands are available.")
    if not 0 <= p <= 1:
        raise ValueError("The alternate-command probability must be in [0,1].")
    n, k, r, g = len(names), len(blocks), pigments, width - len(names)
    by_size = tuple(sorted(blocks, key=lambda block: (-len(block), block)))
    result = {
        "method": "constructive_optimum",
        "primary_scope": "one designated primary command for every native query",
        "partition": [list(block) for block in blocks],
        "canvas_width": width,
        "pigments": pigments,
        "available_actions": list(available),
        "p": as_fraction_record(p),
        "class_sizes_ascending": sorted(len(block) for block in blocks),
        "native_names": n,
        "native_classes": k,
        "blank_cell_capacity": g,
    }

    def impossible(reason, minimum_width=None, minimum_pigments=None):
        obstruction = {"reason": reason}
        if minimum_width is not None:
            obstruction["minimum_width"] = minimum_width
        if minimum_pigments is not None:
            obstruction["minimum_pigments"] = minimum_pigments
        return dict(result, feasible=False, design=None,
                    obstruction=obstruction)

    if width < n:
        return impossible("The interpretation requires one distinct cell per native name.",
                          minimum_width=n)

    color_of = {}
    protected = ()
    if available == ("pigment",):
        if r < k:
            return impossible("Exact pigment selection requires one distinct pigment per native class.",
                              minimum_pigments=k)
        for color, block in enumerate(blocks):
            color_of.update((name, color) for name in block)
        runs = (names,)
        primary, coefficient = "pigment", Fraction(0)
        regime = "pigment_only"
    elif available == ("flood",):
        if g < k - 1:
            return impossible("Exact foreground selection needs k class runs and at least k-1 blank separators.",
                              minimum_width=n + k - 1)
        color_of = {name: 0 for name in names}
        runs = blocks
        primary, coefficient = "flood", Fraction(0)
        regime = "flood_only"
    elif r >= k:
        primary = "pigment"
        for color, block in enumerate(blocks):
            color_of.update((name, color) for name in block)
        if g >= k - 1:
            runs = blocks
            coefficient = Fraction(0)
            protected = blocks
            regime = "both_commands_exact"
        else:
            protected = by_size[:g]
            remaining = by_size[g:]
            mixed_run = tuple(name for block in remaining for name in block)
            runs = tuple(protected) + (mixed_run,)
            coefficient = Fraction(sum(len(block) for block in remaining), n)
            regime = "insufficient_blank_separators"
    else:
        if g < k - 1:
            return impossible("Pigment count is below the number of native classes, and foreground class runs do not fit.",
                              minimum_width=n + k - 1)
        primary = "flood"
        runs = blocks
        protected = by_size[:r-1]
        remaining = by_size[r-1:]
        for color, block in enumerate(protected):
            color_of.update((name, color) for name in block)
        for block in remaining:
            color_of.update((name, r-1) for name in block)
        coefficient = Fraction(sum(len(block) for block in remaining), n)
        regime = "insufficient_pigments"

    registration, pixels, cursor = {}, {}, 0
    for run_index, run in enumerate(runs):
        if run_index:
            cursor += 1
        for name in run:
            registration[cursor] = name
            pixels[cursor] = color_of[name]
            cursor += 1
    assert cursor <= width
    design = describe_design(registration, pixels, primary, available,
                             wanted, width, p)
    assert all(info["valid"][primary] for info in design["per_query"].values())
    assert design["alternate_error_fraction"] == as_fraction_record(coefficient)
    return dict(
        result, feasible=True, design=design,
        optimum={
            "primary_cost": 1,
            "alternate_error_fraction": as_fraction_record(coefficient),
            "controller_error_probability": as_fraction_record(p * coefficient),
            "ink_cells": n,
        },
        certificate={
            "regime": regime,
            "classes_correct_under_alternate": [list(block) for block in protected],
            "maximum_correct_query_count": int(n * (1 - coefficient)) if len(available) > 1 else None,
            "proof": "exclusive foreground runs and exclusive monochromatic pigments; protect largest classes",
        })


def search_width(partition, width, pigments=2, available=ACTIONS,
                 p=Fraction(1, 2)):
    """Search all pictures and all globally correct primary conventions.

    At every retained design, the same primary command works for every query.
    Exact physical selection starts empty, and native classes are nonempty.
    Hence a correct retained design's optimum is exactly one command.
    No zero-command symbolic answer can replace the required physical action.
    """
    blocks, names, wanted = normalize_partition(partition)
    available = tuple(available)
    p = Fraction(p)
    if not available or len(set(available)) != len(available):
        raise ValueError("Available commands must be a nonempty distinct list.")
    if any(action not in ACTIONS for action in available):
        raise ValueError("Only the two calibrated commands are available.")
    if not 0 <= p <= 1:
        raise ValueError("The alternate-command probability must be in [0,1].")
    counts = Counter(raw_candidates=0, task_feasible_pictures=0,
                     all_actions_correct_pictures=0, feasible_conventions=0)
    for action in available:
        counts[action + "_correct_pictures"] = 0
    # Keep one deterministic witness per exact score and the number tied.
    score_witness = {}
    score_counts = Counter()
    score_keys = {}
    task_only_key = None
    task_only_choice = None
    for registration, pixels in blank_strip_candidates(names, width, pigments):
        counts["raw_candidates"] += 1
        effects = native_effects(registration, pixels, available)
        correct = tuple(action for action in available
                        if all(effects[name][action] == wanted[name]
                               for name in names))
        if correct:
            counts["task_feasible_pictures"] += 1
        if len(correct) == len(available):
            counts["all_actions_correct_pictures"] += 1
        for action in correct:
            counts[action + "_correct_pictures"] += 1
        for primary in correct:
            counts["feasible_conventions"] += 1
            alternatives = tuple(action for action in available
                                 if action != primary)
            wrong = sum(effects[name][action] != wanted[name]
                        for name in names for action in alternatives)
            trials = len(names) * len(alternatives)
            coefficient = Fraction(wrong, trials) if trials else Fraction(0)
            risk = p * coefficient
            score = (width, risk, len(names))
            key = canonical_key(registration, pixels, primary)
            if task_only_key is None or key < task_only_key:
                task_only_key = key
                task_only_choice = describe_design(
                    registration, pixels, primary, available, wanted, width, p)
            score_counts[score] += 1
            if score not in score_keys or key < score_keys[score]:
                score_keys[score] = key
                score_witness[score] = describe_design(
                    registration, pixels, primary, available, wanted, width, p)
    expected = (comb(width, len(names)) * factorial(len(names))
                * pigments ** len(names)) if width >= len(names) else 0
    assert counts["raw_candidates"] == expected
    scores = sorted(score_witness)
    return {
        "partition": [list(block) for block in blocks],
        "canvas_width": width,
        "pigments": pigments,
        "available_actions": list(available),
        "p": as_fraction_record(p),
        "primary_scope": "one designated primary command for every native query",
        "counts": dict(counts),
        "task_only_tie_choice": task_only_choice,
        "score_witnesses": [
            {"design": score_witness[score],
             "tied_conventions": score_counts[score]}
            for score in scores
        ],
    }


def design_score(design):
    risk = design["controller_error_probability"]
    return (design["canvas_width"],
            Fraction(risk["numerator"], risk["denominator"]),
            design["ink_cells"])


def dominates(left, right):
    return all(x <= y for x, y in zip(left, right)) and left != right


def pareto_frontier(searches):
    """Keep actual joint score witnesses; never combine incompatible minima."""
    entries = [entry for search in searches for entry in search["score_witnesses"]]
    retained = [entry for entry in entries
                if not any(dominates(design_score(other["design"]),
                                     design_score(entry["design"]))
                           for other in entries)]
    return sorted(retained, key=lambda entry: design_score(entry["design"]))


def solve(partition, widths=(4, 5, 7), pigments=2, available=ACTIONS,
          p=Fraction(1, 2)):
    widths = tuple(sorted(set(widths)))
    if not widths:
        raise ValueError("At least one canvas width must be supplied.")
    searches = [search_width(partition, width, pigments, available, p)
                for width in widths]
    return {"searches": searches, "pareto": pareto_frontier(searches)}


def theorem_counts(partition, width, pigments=2):
    """Independent closed form for pictures sound under BOTH commands.

    Each native class must be a monochromatic foreground interval; distinct
    classes need different pigments and at least one blank between intervals.
    The formula counts interval order, within-class name order, injective
    pigment assignment, and all blank distributions, including outer blanks.
    """
    blocks, names, _ = normalize_partition(partition)
    k, n = len(blocks), len(names)
    if pigments < k or width < n + k - 1:
        return 0
    within = 1
    for block in blocks:
        within *= factorial(len(block))
    pigment_injections = factorial(pigments) // factorial(pigments - k)
    return factorial(k) * within * pigment_injections * comb(width - n + 1, k)


def verify_output(result):
    """Native replay of every emitted score witness and Pareto membership."""
    for search in result["searches"]:
        blocks, names, wanted = normalize_partition(search["partition"])
        n = len(names)
        expected = (comb(search["canvas_width"], n) * factorial(n)
                    * search["pigments"] ** n) if search["canvas_width"] >= n else 0
        assert search["counts"]["raw_candidates"] == expected
        if set(search["available_actions"]) == set(ACTIONS):
            assert search["counts"]["all_actions_correct_pictures"] == (
                theorem_counts(blocks, search["canvas_width"], search["pigments"]))
        for entry in search["score_witnesses"]:
            design = entry["design"]
            registration = {x: name for name, x in design["registration"].items()}
            pixels = {int(x): color for x, color in design["pixels"].items()}
            effects = native_effects(registration, pixels, design["available_actions"])
            assert all(effects[name][design["primary"]] == wanted[name]
                       for name in names)
            assert design["primary_cost"] == 1
            for name in names:
                assert design["per_query"][name]["required"] == sorted(wanted[name])
                for action in design["available_actions"]:
                    assert design["per_query"][name]["returns"][action] == sorted(effects[name][action])
    all_entries = [entry for search in result["searches"]
                   for entry in search["score_witnesses"]]
    for entry in result["pareto"]:
        assert not any(dominates(design_score(other["design"]),
                                 design_score(entry["design"]))
                       for other in all_entries)


def verify_constructive_against_search(result):
    """Compare the proved constructive optimum with exhaustive score minima."""
    for search in result["searches"]:
        p_data = search["p"]
        p = Fraction(p_data["numerator"], p_data["denominator"])
        direct = constructive_optimum(
            search["partition"], search["canvas_width"], search["pigments"],
            search["available_actions"], p)
        feasible_scores = [design_score(entry["design"])
                           for entry in search["score_witnesses"]]
        assert direct["feasible"] == bool(feasible_scores)
        if feasible_scores:
            assert design_score(direct["design"]) == min(feasible_scores)
    return True


def demonstration():
    sources = {
        "ac_bd": (("a", "c"), ("b", "d")),
        "ad_bc": (("a", "d"), ("b", "c")),
        "ab_c_d": (("a", "b"), ("c",), ("d",)),
        "together": (("a", "b", "c", "d"),),
    }
    output = {
        "scope": {
            "cell_interpretation": "one occupied cell per native name; registration synthesized",
            "labels": "native names displayed at their synthesized addresses",
            "pigment_meanings": "none supplied; assignment synthesized",
            "available_operations": list(ACTIONS),
            "controller": "uniform query; correct primary with probability 1-p; alternate with probability p",
            "primary_scope": "one designated primary command for every native query",
            "p": as_fraction_record(Fraction(1, 2)),
            "cost": "physical selections after locating the queried name; empty initial selection",
            "human_error_measurement": False,
            "same_scene_ink": "four occupied cells; label and canvas calibration common",
            "tie_rule": "ascending occupied positions, names, pigment integers, then operation order",
        },
        "both_actions": {},
        "action_controls": {},
    }
    for name, partition in sources.items():
        result = solve(partition)
        verify_output(result)
        verify_constructive_against_search(result)
        output["both_actions"][name] = result
    for action in ACTIONS:
        result = solve(sources["ac_bd"], available=(action,))
        verify_output(result)
        verify_constructive_against_search(result)
        output["action_controls"][action + "_only"] = result
    # Width six is the exact native three-class threshold with four cells.
    result = solve(sources["ab_c_d"], widths=(6,))
    verify_output(result)
    verify_constructive_against_search(result)
    output["three_class_width_six"] = result
    # Independently exercise every nonzero residual in the space-limited
    # three-class example: W=4 gives 1, W=5 gives 1/2, W=6 gives 0.
    result = solve(sources["ab_c_d"], widths=(4, 5, 6), pigments=3)
    verify_output(result)
    verify_constructive_against_search(result)
    output["three_class_three_pigments"] = result
    assert [min(Fraction(entry["design"]["alternate_error_fraction"]["numerator"],
                         entry["design"]["alternate_error_fraction"]["denominator"])
                for entry in search["score_witnesses"])
            for search in result["searches"]] == [Fraction(1), Fraction(1, 2), Fraction(0)]
    baseline = output["both_actions"]["ac_bd"]
    assert baseline["searches"][2]["counts"] == {
        "raw_candidates": 13440,
        "task_feasible_pictures": 2352,
        "all_actions_correct_pictures": 96,
        "feasible_conventions": 2448,
        "pigment_correct_pictures": 1680,
        "flood_correct_pictures": 768,
    }
    assert [(entry["design"]["canvas_width"],
             entry["design"]["alternate_error_fraction"])
            for entry in baseline["pareto"]] == [
        (4, as_fraction_record(1)), (5, as_fraction_record(0))]
    three = output["both_actions"]["ab_c_d"]
    assert three["searches"][0]["counts"]["task_feasible_pictures"] == 0
    assert three["searches"][1]["counts"]["task_feasible_pictures"] == 0
    assert three["pareto"][0]["design"]["alternate_error_fraction"] == as_fraction_record(Fraction(1, 2))
    assert output["three_class_width_six"]["pareto"][0]["design"]["canvas_width"] == 6
    assert all(entry["design"]["primary"] == "flood"
               for entry in three["pareto"])
    together = output["both_actions"]["together"]
    assert len(together["pareto"]) == 1
    together_design = together["pareto"][0]["design"]
    assert together_design["canvas_width"] == 4
    assert together_design["alternate_error_fraction"] == as_fraction_record(0)
    assert len(set(together_design["pixels"].values())) == 1
    assert all(all(info["valid"].values())
               for info in together_design["per_query"].values())
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path,
                        help="write complete reproducible results to this JSON file")
    parser.add_argument("--partition",
                        help="JSON array of nonempty arrays of distinct native names; omitted: run checked demonstrations")
    parser.add_argument("--constructive", action="store_true",
                        help="construct the proved optimum for --partition at every width, avoiding exhaustive enumeration")
    parser.add_argument("--widths", default="4,5,7",
                        help="comma-separated canvas widths for a custom partition (default: 4,5,7)")
    parser.add_argument("--pigments", type=int, default=2,
                        help="number of calibrated pigments for a custom partition (default: 2)")
    parser.add_argument("--actions", default="pigment,flood",
                        help="comma-separated available physical commands for a custom partition")
    parser.add_argument("--p", default="1/2",
                        help="alternate-command probability as an exact fraction (default: 1/2)")
    args = parser.parse_args()
    if args.constructive and args.partition is None:
        parser.error("--constructive requires --partition.")
    if args.partition is None:
        result = demonstration()
        summary = {"mode": "demonstrations",
                   "sources": list(result["both_actions"]),
                   "main_widths": [4, 5, 7]}
    else:
        try:
            partition = json.loads(args.partition)
            if not isinstance(partition, list) or any(not isinstance(block, list)
                                                     for block in partition):
                raise ValueError("--partition must be a JSON array of arrays of native names.")
            widths = tuple(int(value.strip()) for value in args.widths.split(",")
                           if value.strip())
            available = tuple(value.strip() for value in args.actions.split(",")
                              if value.strip())
            p = Fraction(args.p)
            if not widths:
                raise ValueError("At least one canvas width must be supplied.")
            if args.constructive:
                constructed = [constructive_optimum(partition, width,
                               args.pigments, available, p)
                               for width in sorted(set(widths))]
                entries = [{"design": item["design"], "tied_conventions": None}
                           for item in constructed if item["feasible"]]
                frontier = [entry for entry in entries
                            if not any(dominates(design_score(other["design"]),
                                                 design_score(entry["design"]))
                                       for other in entries)]
                result = {"method": "constructive_optimum",
                          "constructions": constructed,
                          "pareto": sorted(frontier,
                                           key=lambda entry: design_score(entry["design"]))}
            else:
                result = solve(partition, widths, args.pigments, available, p)
                verify_output(result)
                verify_constructive_against_search(result)
        except (ValueError, TypeError, ZeroDivisionError) as error:
            parser.error(str(error))
        summary = {"mode": "constructive" if args.constructive else "custom_partition",
                   "partition": [list(block) for block in normalize_partition(partition)[0]],
                   "widths": list(sorted(set(widths))),
                   "pareto_scores": [
                       {"width": entry["design"]["canvas_width"],
                        "risk": entry["design"]["controller_error_probability"],
                        "ink_cells": entry["design"]["ink_cells"]}
                       for entry in result["pareto"]]}
    text = json.dumps(result, indent=2) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        args.output.write_text(text, encoding="utf-8")
        print(json.dumps(dict(output=str(args.output), checked=True, **summary)))


if __name__ == "__main__":
    main()
