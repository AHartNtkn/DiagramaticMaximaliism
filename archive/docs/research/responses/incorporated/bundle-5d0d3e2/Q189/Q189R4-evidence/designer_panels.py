#!/usr/bin/env python3
"""Explicit schedule-state panels and local synchronized import; stdlib only."""
from __future__ import annotations

import argparse
from dataclasses import dataclass
from fractions import Fraction
import itertools
import json
from pathlib import Path
import sys

import designer_engine as native

FORMAT = "named-schedule-panel-v1"


@dataclass(frozen=True)
class Panel:
    jobs: tuple[str, ...]
    states: frozenset
    steps: frozenset
    inconsistent: bool = False


def state_key(state):
    return len(state), tuple(sorted(state))


def zero(jobs):
    jobs = tuple(sorted({native.require_identifier(j) for j in jobs}))
    if not jobs:
        raise ValueError("An inconsistent panel requires a nonempty declared roster")
    return Panel(jobs, frozenset(), frozenset(), True)


def expand(drawing):
    if drawing.inconsistent:
        return zero(drawing.jobs)
    reader = native.Reader(drawing)
    by_mask = {mask: frozenset(j for i, j in enumerate(drawing.jobs) if mask & (1 << i))
               for mask in reader.forward}
    steps = frozenset((state, drawing.jobs[i], by_mask[mask | (1 << i)])
                      for mask, state in by_mask.items() for i in reader.eligible(mask))
    return Panel(drawing.jobs, frozenset(by_mask.values()), steps)


def productive(jobs, states, steps):
    jobs = tuple(sorted(jobs))
    start, finish = frozenset(), frozenset(jobs)
    forward = {state: [] for state in states}
    backward = {state: [] for state in states}
    for source, job, target in steps:
        forward[source].append(target)
        backward[target].append(source)

    def reachable(seed, adjacency):
        visited, todo = {seed}, [seed]
        while todo:
            state = todo.pop()
            for target in adjacency.get(state, ()):
                if target not in visited:
                    visited.add(target)
                    todo.append(target)
        return visited

    from_start = reachable(start, forward)
    if finish not in from_start:
        return zero(jobs)
    to_finish = reachable(finish, backward)
    kept = frozenset(from_start & to_finish)
    return Panel(jobs, kept, frozenset((a, j, b) for a, j, b in steps if a in kept and b in kept))


def join(left, right):
    roster = tuple(sorted(set(left.jobs) | set(right.jobs)))
    if left.inconsistent or right.inconsistent:
        return zero(roster)
    common = set(left.jobs) & set(right.jobs)
    left_jobs, right_jobs = set(left.jobs), set(right.jobs)
    left_steps = {(source, job): target for source, job, target in left.steps}
    right_steps = {(source, job): target for source, job, target in right.steps}
    states, steps = set(), set()
    for a in left.states:
        for b in right.states:
            if a & common != b & common:
                continue
            source = a | b
            states.add(source)
            for job in roster:
                left_target = left_steps.get((a, job))
                right_target = right_steps.get((b, job))
                if job in common:
                    permitted = left_target is not None and right_target is not None
                elif job in left_jobs:
                    permitted = left_target is not None
                else:
                    permitted = right_target is not None
                if permitted:
                    steps.add((source, job, source | {job}))
    return productive(roster, states, steps)


def assemble(*panels):
    result = expand(native.make([]))
    for panel in panels:
        result = join(result, panel)
    return result


def rename(panel, mapping):
    if not isinstance(mapping, dict) or set(mapping) != set(panel.jobs):
        raise ValueError("A renaming must assign every declared job exactly once")
    names = [native.require_identifier(mapping[j]) for j in panel.jobs]
    if len(set(names)) != len(names):
        raise ValueError("A renaming must be injective")
    if panel.inconsistent:
        return zero(names)
    translated = {state: frozenset(mapping[j] for j in state) for state in panel.states}
    return Panel(tuple(sorted(names)), frozenset(translated.values()),
                 frozenset((translated[a], mapping[j], translated[b]) for a, j, b in panel.steps))


def decode(panel):
    if panel.inconsistent:
        return native.make(panel.jobs, inconsistent=True)
    forced = [(u, v) for u in panel.jobs for v in panel.jobs if u != v
              and not any(v in state and u not in state for state in panel.states)]
    return native.make(panel.jobs, forced)


def export(panel):
    states = sorted(panel.states, key=state_key)
    index = {state: i for i, state in enumerate(states)}
    steps = sorted([[index[a], j, index[b]] for a, j, b in panel.steps])
    return {"format": FORMAT, "jobs": list(panel.jobs), "inconsistent": panel.inconsistent,
            "states": [sorted(state) for state in states], "steps": steps}


def load_panel(document):
    if not isinstance(document, dict) or document.get("format") != FORMAT:
        raise ValueError(f"Expected panel format {FORMAT}")
    jobs = document.get("jobs")
    if not isinstance(jobs, list):
        raise ValueError("jobs must be an array")
    names = tuple(sorted({native.require_identifier(j) for j in jobs}))
    if len(names) != len(jobs):
        raise ValueError("A panel roster must not repeat an identifier")
    inconsistent = document.get("inconsistent", False)
    if not isinstance(inconsistent, bool):
        raise ValueError("inconsistent must be Boolean")
    raw_states, raw_steps = document.get("states"), document.get("steps")
    if not isinstance(raw_states, list) or not isinstance(raw_steps, list):
        raise ValueError("states and steps must be arrays")
    if inconsistent:
        if raw_states or raw_steps:
            raise ValueError("An inconsistent panel has no productive states or steps")
        return zero(names)
    states = []
    for raw in raw_states:
        if not isinstance(raw, list):
            raise ValueError("Each state must be an array of identifiers")
        state = frozenset(native.require_identifier(j) for j in raw)
        if len(state) != len(raw) or not state.issubset(names):
            raise ValueError("State identifiers must be distinct declared jobs")
        states.append(state)
    if len(set(states)) != len(states):
        raise ValueError("Repeated state vertices are not canonical")
    steps = set()
    for raw in raw_steps:
        if not isinstance(raw, list) or len(raw) != 3:
            raise ValueError("Each step must be [source_index, job, target_index]")
        a, job, b = raw
        if not isinstance(a, int) or isinstance(a, bool) or not 0 <= a < len(states):
            raise ValueError("Invalid source state index")
        if not isinstance(b, int) or isinstance(b, bool) or not 0 <= b < len(states):
            raise ValueError("Invalid target state index")
        native.require_identifier(job)
        if job not in names or job in states[a] or states[b] != states[a] | {job}:
            raise ValueError("A step must perform exactly one previously unperformed declared job")
        steps.add((states[a], job, states[b]))
    panel = Panel(names, frozenset(states), frozenset(steps))
    if panel != productive(names, panel.states, panel.steps):
        raise ValueError("Panel must list exactly its productive states and steps")
    if panel != expand(decode(panel)):
        raise ValueError("Panel path restrictions are not exactly those of finite prerequisites")
    return panel


def analyze(panel, observations=()):
    n = len(panel.jobs)
    if panel.inconsistent:
        return native.Reader(native.make(panel.jobs, inconsistent=True)).result(observations)
    states = sorted(panel.states, key=state_key)
    outgoing = {state: [] for state in states}
    for a, job, b in panel.steps:
        outgoing[a].append((job, b))
    for state in outgoing:
        outgoing[state].sort(key=lambda item: item[0])
    start, finish = frozenset(), frozenset(panel.jobs)
    prefix = {state: 0 for state in states}
    prefix[start] = 1
    for state in states:
        for job, target in outgoing[state]:
            prefix[target] += prefix[state]
    suffix = {state: 0 for state in states}
    suffix[finish] = 1
    for state in reversed(states):
        if state != finish:
            suffix[state] = sum(suffix[target] for job, target in outgoing[state])
    total = prefix[finish]

    def extreme(largest=False):
        state, order = start, []
        while state != finish:
            options = [(j, t) for j, t in outgoing[state] if suffix[t]]
            job, target = options[-1] if largest else options[0]
            order.append(job)
            state = target
        return order

    result = {"distinct_job_count": n, "legal_order_count": total,
              "lexicographically_first_order": extreme(),
              "lexicographically_last_order": extreme(True), "observations": []}
    for observation in observations:
        job, deadline = observation["job"], observation["deadline"]
        if job not in panel.jobs:
            raise ValueError(f"Requested job is undeclared: {job}")
        if not isinstance(deadline, int) or isinstance(deadline, bool):
            raise ValueError("A deadline must be an integer")
        hist = [0] * n
        for source, label, target in panel.steps:
            if label == job:
                hist[len(source)] += prefix[source] * suffix[target]
        count = sum(hist[:max(0, min(n, deadline))])
        ratio = Fraction(count, total)
        support = [k + 1 for k, value in enumerate(hist) if value]
        result["observations"].append({"job": job, "deadline": deadline,
            "full_rank_histogram": hist, "deadline_count": count,
            "reduced_deadline_fraction_or_null": f"{ratio.numerator}/{ratio.denominator}",
            "earliest_rank_or_null": min(support), "latest_rank_or_null": max(support)})
    return result


def selftest(source=None):
    unique = set()
    for n in range(4):
        for jobs in itertools.combinations("ABC", n):
            arrows = list(itertools.product(jobs, repeat=2))
            for mask in range(1 << len(arrows)):
                unique.add(native.make(jobs, [pair for i, pair in enumerate(arrows) if mask & (1 << i)]))
    drawings = sorted(unique, key=lambda d: (d.jobs, d.inconsistent, d.predecessors))
    panels = [expand(drawing) for drawing in drawings]
    assertions = 0
    joins = 0
    for drawing, panel in zip(drawings, panels):
        assert decode(panel) == drawing
        assert load_panel(export(panel)) == panel
        assert analyze(panel) == native.Reader(drawing).result()
        assertions += 3
    for i, left in enumerate(drawings):
        for j, right in enumerate(drawings):
            joined = join(panels[i], panels[j])
            expected = expand(native.assemble(left, right))
            assert joined == expected
            assertions += 1
            joins += 1
    packet_count = 0
    if source is not None:
        cards = {name: expand(native.make(card["jobs"], card["before"]))
                 for name, card in source["cards"].items()}
        panel_cases = {}
        expected, drawing_cases = native.solve_packet(source)
        for case in source["cases"]:
            inputs = []
            for item in case["inputs"]:
                panel = cards[item["card"]] if "card" in item else panel_cases[item["case"]]
                if "rename" in item:
                    panel = rename(panel, item["rename"])
                inputs.append(panel)
            panel = assemble(*inputs)
            panel_cases[case["id"]] = panel
            assert panel == expand(drawing_cases[case["id"]])
            target = next(answer for answer in expected["cases"] if answer["id"] == case["id"])
            assert analyze(panel, case["observations"]) == {k: v for k, v in target.items() if k != "id"}
            assertions += 2
            packet_count += 1
    return {"status": "passed", "distinct_native_exercises_on_subsets_of_ABC": len(drawings),
            "local_joins_checked": joins, "packet_cases_constructed_by_local_panel_join": packet_count,
            "assertions": assertions}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    expand_parser = commands.add_parser("expand")
    expand_parser.add_argument("drawing")
    expand_parser.add_argument("--out")
    decode_parser = commands.add_parser("decode")
    decode_parser.add_argument("panel")
    decode_parser.add_argument("--out")
    join_parser = commands.add_parser("join")
    join_parser.add_argument("panels", nargs="*")
    join_parser.add_argument("--out")
    rename_parser = commands.add_parser("rename")
    rename_parser.add_argument("panel")
    rename_parser.add_argument("mapping")
    rename_parser.add_argument("--out")
    analyze_parser = commands.add_parser("analyze")
    analyze_parser.add_argument("panel")
    analyze_parser.add_argument("--observe", action="append", nargs=2, default=[], metavar=("JOB", "DEADLINE"))
    analyze_parser.add_argument("--out")
    test_parser = commands.add_parser("selftest")
    test_parser.add_argument("--source")
    test_parser.add_argument("--out")
    args = parser.parse_args(argv)
    if args.command == "expand":
        result = export(expand(native.load_drawing(native.read_json(args.drawing))))
    elif args.command == "decode":
        result = native.export(decode(load_panel(native.read_json(args.panel))))
    elif args.command == "join":
        result = export(assemble(*(load_panel(native.read_json(path)) for path in args.panels)))
    elif args.command == "rename":
        result = export(rename(load_panel(native.read_json(args.panel)), native.read_json(args.mapping)))
    elif args.command == "analyze":
        result = analyze(load_panel(native.read_json(args.panel)),
                         [{"job": j, "deadline": int(d)} for j, d in args.observe])
    elif args.command == "selftest":
        result = selftest(native.read_json(args.source) if args.source else None)
    else:
        raise AssertionError("Unreachable command")
    native.write_json(result, args.out)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        raise SystemExit(2)
