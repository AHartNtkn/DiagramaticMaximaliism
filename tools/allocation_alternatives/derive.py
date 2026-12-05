#!/usr/bin/env python3
"""Derive exact no-worse allocation alternatives from a native allocation brief.

This module uses only Python's standard library.  It accepts no precomputed
cycles, comparison axes, alternatives, or drawing coordinates.  All utility
comparisons use fractions; floating-point inputs are deliberately rejected.

Public API: derive(source: dict, pinned=()) -> dict.
CLI: python derive.py source.json derivation.json [--pin PERSON ...]

The three edge relations in the result have different meanings:
  pareto_covers: strict Pareto domination with no intermediate alternative;
  extension_covers: inclusion covers of new assignment-edge sets;
  exchange_edges: undirected pairs differing by one alternating cycle.
Only the first two relations are directed.  No edge denotes elapsed time.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import json
from pathlib import Path
import re
from typing import Iterable


_RATIONAL = re.compile(r"[+-]?\d+(?:/[+-]?\d+)?\Z")


def _identities(value: object, field: str) -> list[str]:
    if not isinstance(value, list):
        raise ValueError(f"{field} must be a list of string identities")
    if any(not isinstance(item, str) or not item.strip() for item in value):
        raise ValueError(f"{field} must use nonempty string identities")
    if len(set(value)) != len(value):
        raise ValueError(f"{field} identities must be distinct")
    return list(value)


def _fraction(value: object, location: str) -> Fraction:
    if isinstance(value, bool):
        raise ValueError(f"{location}: booleans are not utilities")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str) and _RATIONAL.fullmatch(value.strip()):
        try:
            return Fraction(value.strip())
        except (ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"{location}: invalid rational {value!r}") from exc
    raise ValueError(f"{location}: expected an integer or rational string")


def _json_fraction(value: Fraction) -> int | str:
    return value.numerator if value.denominator == 1 else str(value)


def _validate(source: dict, pinned: Iterable[str]):
    if not isinstance(source, dict):
        raise ValueError("source must be a JSON object")
    supported = {"persons", "tasks", "baseline", "utilities", "allowed", "title", "question"}
    unknown = set(source) - supported
    if unknown:
        fields = ", ".join(sorted(repr(field) for field in unknown))
        raise ValueError(f"unsupported source fields: {fields}; coupled constraints require another derivation")
    for field in ("title", "question"):
        if field in source and not isinstance(source[field], str):
            raise ValueError(f"{field} must be textual metadata, not an executable condition")
    for field in ("persons", "tasks", "baseline", "utilities"):
        if field not in source:
            raise ValueError(f"source is missing {field!r}")
    persons = _identities(source["persons"], "persons")
    tasks = _identities(source["tasks"], "tasks")
    baseline = _identities(source["baseline"], "baseline")
    n = len(persons)
    if len(tasks) != n or len(baseline) != n or set(baseline) != set(tasks):
        raise ValueError("baseline must be a bijection from persons to tasks")
    raw_utilities = source["utilities"]
    if not isinstance(raw_utilities, list) or len(raw_utilities) != n:
        raise ValueError("utilities must have one row per person")
    utilities = []
    for i, row in enumerate(raw_utilities):
        if not isinstance(row, list) or len(row) != n:
            raise ValueError(f"utilities[{i}] must have one entry per task")
        utilities.append(tuple(_fraction(x, f"utilities[{i}][{j}]")
                               for j, x in enumerate(row)))
    raw_allowed = source.get("allowed", [[True] * n for _ in range(n)])
    if not isinstance(raw_allowed, list) or len(raw_allowed) != n:
        raise ValueError("allowed must have one row per person")
    allowed = []
    for i, row in enumerate(raw_allowed):
        if (not isinstance(row, list) or len(row) != n
                or any(type(x) is not bool for x in row)):
            raise ValueError(f"allowed[{i}] must be a boolean row of length {n}")
        allowed.append(tuple(row))
    task_index = {task: j for j, task in enumerate(tasks)}
    baseline_indices = tuple(task_index[task] for task in baseline)
    if any(not allowed[i][baseline_indices[i]] for i in range(n)):
        raise ValueError("the baseline uses a forbidden assignment")
    if isinstance(pinned, (str, bytes)):
        raise ValueError("pinned must be an iterable of person identities")
    try:
        pinned_list = list(pinned)
    except TypeError as exc:
        raise ValueError("pinned must be an iterable of person identities") from exc
    if any(not isinstance(p, str) or p not in persons for p in pinned_list):
        raise ValueError("every pinned identity must name a person in source")
    person_index = {person: i for i, person in enumerate(persons)}
    pinned_indices = {person_index[p] for p in pinned_list}
    return (persons, tasks, baseline, tuple(utilities), tuple(allowed),
            baseline_indices, pinned_indices)


def _essential_arcs(n: int, arcs: set[tuple[int, int]]):
    """Retain precisely arcs with a return path, by n iterative searches."""
    neighbours = [[] for _ in range(n)]
    for i, j in sorted(arcs):
        neighbours[i].append(j)
    reachable = []
    for start in range(n):
        seen = {start}
        pending = [start]
        while pending:
            current = pending.pop()
            for successor in neighbours[current]:
                if successor not in seen:
                    seen.add(successor)
                    pending.append(successor)
        reachable.append(seen)
    return {(i, j) for i, j in arcs if i in reachable[j]}


def _simple_cycles(n: int, arcs: set[tuple[int, int]]):
    """Enumerate directed simple cycles once, starting at their least index.

    Cyclic rotations are identified; reversing orientation is not an extra
    identification.  Explicit stacks avoid imposing a Python recursion bound.
    """
    neighbours = [[] for _ in range(n)]
    for i, j in sorted(arcs):
        neighbours[i].append(j)
    cycles = []
    for start in range(n):
        pending = [((start,), 1 << start)]
        while pending:
            path, used = pending.pop()
            for successor in reversed(neighbours[path[-1]]):
                if successor == start and len(path) >= 2:
                    cycles.append(path)
                elif successor > start and not (used & (1 << successor)):
                    pending.append((path + (successor,), used | (1 << successor)))
    return sorted(cycles)


def _compatible_sets(cycles: list[tuple[int, tuple[int, ...]]]):
    """Generate only compatible cycle sets, with each subset generated once."""
    masks = [sum(1 << p for p in cycle) for _, cycle in cycles]
    selections = [()]
    pending = [(0, (), 0)]
    while pending:
        first, selected, used = pending.pop()
        for position in range(first, len(cycles)):
            if not (used & masks[position]):
                extended = selected + (cycles[position][0],)
                selections.append(extended)
                pending.append((position + 1, extended, used | masks[position]))
    return sorted(selections, key=lambda choice: (len(choice), choice))


def _covers(relation: list[list[bool]]) -> list[list[str]]:
    """Covers of a strict transitive relation, tested with exact integer masks."""
    size = len(relation)
    outgoing = [sum(1 << j for j in range(size) if relation[i][j])
                for i in range(size)]
    incoming = [sum(1 << i for i in range(size) if relation[i][j])
                for j in range(size)]
    return [[f"m{i}", f"m{j}"] for i in range(size) for j in range(size)
            if relation[i][j] and not (outgoing[i] & incoming[j])]


def _one_cycle_apart(first: tuple[int, ...], second: tuple[int, ...]) -> bool:
    inverse = {task: person for person, task in enumerate(first)}
    permutation = tuple(inverse[task] for task in second)
    seen = set()
    count = 0
    for start in range(len(permutation)):
        if start in seen or permutation[start] == start:
            continue
        count += 1
        if count > 1:
            return False
        current = start
        while current not in seen:
            seen.add(current)
            current = permutation[current]
    return count == 1


def derive(source: dict, pinned: Iterable[str] = ()) -> dict:
    """Return all exact admissible alternatives and three distinct relations.

    Pinning a person reserves both their baseline task and their assignment.
    eligible_arcs therefore excludes self-loops and every arc incident to a
    pinned person.  discarded_arcs means eligible arcs with no cyclic use.

    Cycle IDs and labels are assigned by the source's unpinned enumeration,
    then retained unchanged in pinned views.  They are naming conventions,
    not native identities under arbitrary re-description of the source.
    """
    (persons, tasks, baseline, utilities, allowed, baseline_indices,
     pinned_indices) = _validate(source, pinned)
    n = len(persons)
    baseline_utilities = tuple(utilities[i][baseline_indices[i]] for i in range(n))
    unpinned_eligible = {
        (i, j) for i in range(n) for j in range(n)
        if i != j and allowed[i][baseline_indices[j]]
        and utilities[i][baseline_indices[j]] >= baseline_utilities[i]
    }
    unpinned_essential = _essential_arcs(n, unpinned_eligible)
    base_cycles = _simple_cycles(n, unpinned_essential)
    active_cycles = [(index, cycle) for index, cycle in enumerate(base_cycles)
                     if pinned_indices.isdisjoint(cycle)]
    eligible = {(i, j) for i, j in unpinned_eligible
                if i not in pinned_indices and j not in pinned_indices}
    essential = _essential_arcs(n, eligible)
    labels = {index: ("XYZ"[index] if index < 3 else f"C{index + 1}")
              for index in range(len(base_cycles))}
    cycle_records = []
    for index, cycle in active_cycles:
        pairs = [[persons[person], baseline[cycle[(offset + 1) % len(cycle)]]]
                 for offset, person in enumerate(cycle)]
        cycle_records.append({"id": f"c{index}", "label": labels[index],
                              "persons": [persons[i] for i in cycle],
                              "new_pairs": pairs})
    selections = _compatible_sets(active_cycles)
    assignments = []
    values = []
    deltas = []
    states = []
    for state_index, selected in enumerate(selections):
        assignment = list(baseline_indices)
        for cycle_index in selected:
            cycle = base_cycles[cycle_index]
            for offset, person in enumerate(cycle):
                assignment[person] = baseline_indices[cycle[(offset + 1) % len(cycle)]]
        assignment = tuple(assignment)
        value = tuple(utilities[i][assignment[i]] for i in range(n))
        changed = [i for i in range(n) if assignment[i] != baseline_indices[i]]
        assignments.append(assignment)
        values.append(value)
        deltas.append(frozenset((i, assignment[i]) for i in changed))
        states.append({
            "id": f"m{state_index}",
            "label": "+".join(labels[index] for index in selected) if selected else "M",
            "cycle_ids": [f"c{index}" for index in selected],
            "assignment": [tasks[j] for j in assignment],
            "utilities": [_json_fraction(x) for x in value],
            "gains": [_json_fraction(value[i] - baseline_utilities[i]) for i in range(n)],
            "changed_persons": [persons[i] for i in changed],
            "new_pairs": [[persons[i], tasks[assignment[i]]] for i in changed],
        })
    size = len(states)
    pareto = [[values[i] != values[j]
               and all(x <= y for x, y in zip(values[i], values[j]))
               for j in range(size)] for i in range(size)]
    extension = [[deltas[i] < deltas[j] for j in range(size)] for i in range(size)]
    pareto_covers = _covers(pareto)
    extension_covers = _covers(extension)
    exchange_edges = [[f"m{i}", f"m{j}"] for i in range(size) for j in range(i + 1, size)
                      if _one_cycle_apart(assignments[i], assignments[j])]
    frontier = [f"m{i}" for i in range(size) if not any(pareto[i])]
    variable_persons = {p for _, cycle in active_cycles for p in cycle}

    def named_arcs(arcs):
        return [[persons[i], persons[j]] for i, j in sorted(arcs)]

    result = {
        "persons": persons,
        "tasks": tasks,
        "baseline": baseline,
        "baseline_utilities": [_json_fraction(x) for x in baseline_utilities],
        "pinned_persons": [persons[i] for i in range(n) if i in pinned_indices],
        "eligible_arcs": named_arcs(eligible),
        "essential_arcs": named_arcs(essential),
        "discarded_arcs": named_arcs(eligible - essential),
        "fixed_persons": [persons[i] for i in range(n) if i not in variable_persons],
        "cycles": cycle_records,
        "states": states,
        "pareto_covers": pareto_covers,
        "extension_covers": extension_covers,
        "exchange_edges": exchange_edges,
        "frontier": frontier,
    }
    result["counts"] = {
        "persons": n,
        "task_pairs": n * n,
        "allowed_pairs": sum(sum(row) for row in allowed),
        "unpinned_cycles": len(base_cycles),
        **{field: len(result[field]) for field in (
            "eligible_arcs", "essential_arcs", "discarded_arcs", "fixed_persons",
            "cycles", "states", "pareto_covers", "extension_covers",
            "exchange_edges", "frontier")},
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="native JSON source")
    parser.add_argument("output", type=Path, help="derived JSON destination")
    parser.add_argument("--pin", action="append", default=[], metavar="PERSON",
                        help="reserve this person's baseline task; repeat as needed")
    args = parser.parse_args()
    try:
        source = json.loads(args.input.read_text(encoding="utf-8"))
        result = derive(source, pinned=args.pin)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                           encoding="utf-8")
    print(json.dumps({"output": str(args.output), "counts": result["counts"]},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
