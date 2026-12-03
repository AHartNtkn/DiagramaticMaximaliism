#!/usr/bin/env python3
"""Exact history discovery from overlapping finite precedence observations.

Python 3.10+, standard library. No event-name interpretation, supplied global
history, or list of finished local diagrams is required. See README.md.
"""
from __future__ import annotations

import argparse
import heapq
import itertools
import json
from pathlib import Path
import sys


SAMPLE_POLICY = (
    "Choose the first currently available event in the supplied events order; "
    "this deterministic labeled sample is not canonical and is not an actual "
    "retained history unless explicitly selected."
)


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _names(value, where):
    _require(isinstance(value, list), f"{where} must be a list")
    _require(all(isinstance(x, str) and x for x in value),
             f"{where} must list nonempty string identities")
    _require(len(set(value)) == len(value), f"{where} has duplicate identities")
    return list(value)


def _rank_values(value, where):
    _require(isinstance(value, dict), f"{where} must be an event-to-rank dictionary")
    _names(list(value), f"{where} keys")
    _require(all(type(rank) is int for rank in value.values()),
             f"{where} positions must be exact integers")
    _require(set(value.values()) == set(range(len(value))),
             f"{where} must biject onto 0 through its size minus one")
    return dict(value)


def order_from_rank(rank: dict) -> list:
    """Interpret a bijective event-to-position function as an ordered list."""
    positions = _rank_values(rank, "rank")
    return sorted(positions, key=positions.__getitem__)


def rank_from_order(order: list) -> dict:
    """Interpret a distinct-event list as its bijective position function."""
    return {event: i for i, event in enumerate(_names(order, "order"))}


def restrict_order(order: list, events: list) -> list:
    """Forget events outside the supplied subset, preserving relative order."""
    source = _names(order, "order")
    target = set(_names(events, "restriction events"))
    _require(target <= set(source), "restriction events must belong to the order")
    return [event for event in source if event in target]


def restrict_rank(rank: dict, events: list) -> dict:
    """Restrict and renormalize: rho_A(x) = #{y in A : rho(y) < rho(x)}."""
    positions = _rank_values(rank, "rank")
    target = _names(events, "restriction events")
    _require(set(target) <= set(positions), "restriction events must belong to the rank domain")
    return {event: sum(positions[other] < positions[event] for other in target)
            for event in target}


def _normalize(case):
    _require(isinstance(case, dict), "history case must be a dictionary")
    _require("events" in case and "views" in case, "history case needs events and views")
    events = _names(case["events"], "events")
    universe = set(events)
    _require(isinstance(case["views"], list), "views must be a list")
    views, used_names = [], set()
    for position, view in enumerate(case["views"]):
        where = f"views[{position}]"
        _require(isinstance(view, dict), f"{where} must be a dictionary")
        name = view.get("name")
        _require(isinstance(name, str) and name and name not in used_names,
                 f"{where}.name must be a distinct nonempty string")
        used_names.add(name)
        local_events = _names(view.get("events"), f"{where}.events")
        local_set = set(local_events)
        _require(local_set <= universe, f"{where} refers to an undeclared event")
        encodings = [key for key in ("constraints", "total_order", "rank") if key in view]
        _require(len(encodings) == 1,
                 f"{where} needs exactly one of constraints, total_order, and rank")
        encoding = encodings[0]
        if encoding == "total_order":
            order = _names(view[encoding], f"{where}.total_order")
            _require(set(order) == local_set, f"{where}.total_order must permute its events")
            edges = list(zip(order, order[1:]))
        elif encoding == "rank":
            positions = _rank_values(view[encoding], f"{where}.rank")
            _require(set(positions) == local_set, f"{where}.rank domain must equal its events")
            order = order_from_rank(positions)
            edges = list(zip(order, order[1:]))
        else:
            rows = view[encoding]
            _require(isinstance(rows, list), f"{where}.constraints must be a list")
            edges = []
            for row in rows:
                _require(isinstance(row, (list, tuple)) and len(row) == 2,
                         f"{where}.constraints must list event pairs")
                _require(all(isinstance(x, str) and x in local_set for x in row),
                         f"{where}.constraint uses an event outside its view")
                edges.append(tuple(row))
        views.append({"name": name, "events": local_events,
                      "encoding": encoding, "edges": edges})
    if "selected_history" in case:
        _require(isinstance(case["selected_history"], list),
                 "selected_history must be a list")
    return events, views


def _predecessors(events, edges):
    index = {event: i for i, event in enumerate(events)}
    predecessors = [0] * len(events)
    for a, b in edges:
        predecessors[index[b]] |= 1 << index[a]
    return predecessors


def _available(predecessors, mask):
    return [i for i, required in enumerate(predecessors)
            if not (mask >> i & 1) and required & ~mask == 0]


def _topological_or_cycle(predecessors):
    """Kahn order, or a closed directed cycle using supplied graph edges."""
    n = len(predecessors)
    successors = [[] for _ in range(n)]
    degrees = [mask.bit_count() for mask in predecessors]
    for b, required in enumerate(predecessors):
        for a in range(n):
            if required >> a & 1:
                successors[a].append(b)
    ready = [i for i, degree in enumerate(degrees) if degree == 0]
    heapq.heapify(ready)
    order = []
    while ready:
        a = heapq.heappop(ready)
        order.append(a)
        for b in successors[a]:
            degrees[b] -= 1
            if degrees[b] == 0:
                heapq.heappush(ready, b)
    if len(order) == n:
        return order, None, successors
    remaining = sum(1 << i for i, degree in enumerate(degrees) if degree)
    current = (remaining & -remaining).bit_length() - 1
    seen, trail = {}, []
    while current not in seen:
        seen[current] = len(trail)
        trail.append(current)
        possible = predecessors[current] & remaining
        current = (possible & -possible).bit_length() - 1
    backwards = trail[seen[current]:] + [current]
    return None, list(reversed(backwards)), successors


def _count_extensions(predecessors):
    """Count legal prefixes by their event subset; use arbitrary-size integers.

    Each layer has subsets of one cardinality, so each legal edge is processed
    once. A history is counted once for its unique successive prefix subsets.
    """
    layer = {0: 1}
    visited = 1
    for _ in predecessors:
        following = {}
        for subset, multiplicity in layer.items():
            for event in _available(predecessors, subset):
                next_subset = subset | (1 << event)
                following[next_subset] = following.get(next_subset, 0) + multiplicity
        layer = following
        visited += len(layer)
        if not layer:
            break
    return layer.get((1 << len(predecessors)) - 1, 0), visited


def _graph_analysis(events, edges):
    predecessors = _predecessors(events, edges)
    order, cycle, successors = _topological_or_cycle(predecessors)
    if cycle is not None:
        return {"status": "impossible", "count": 0,
                "cycle": [events[i] for i in cycle], "sample": None,
                "pair_answers": [], "counting": {"method": "subset_dp",
                                                     "visited_downsets": 0}}
    count, visited = _count_extensions(predecessors)
    reachable = [0] * len(events)
    for a in reversed(order):
        for b in successors[a]:
            reachable[a] |= (1 << b) | reachable[b]
    answers = []
    for a, event_a in enumerate(events):
        for b, event_b in enumerate(events):
            if a == b:
                continue
            value = (True if reachable[a] >> b & 1 else
                     False if reachable[b] >> a & 1 else "unknown")
            answers.append({"a": event_a, "b": event_b, "value": value})
    return {"status": "unique" if count == 1 else "ambiguous", "count": count,
            "cycle": None, "sample": [events[i] for i in order],
            "pair_answers": answers,
            "counting": {"method": "subset_dp", "visited_downsets": visited}}


def _overlap_checks(events, local_views):
    """Check common extensions of each pair's restricted partial orders.

    Agreement of the known Boolean answers alone is a weaker condition when
    local observations are partial; both conditions are reported explicitly.
    """
    checks = []
    for left, right in itertools.combinations(local_views, 2):
        overlap = [x for x in events if x in left["events"] and x in right["events"]]
        left_answers = {(p["a"], p["b"]): p["value"] for p in left["pair_answers"]}
        right_answers = {(p["a"], p["b"]): p["value"] for p in right["pair_answers"]}
        if left["count"] == 0 or right["count"] == 0:
            checks.append({"left": left["name"], "right": right["name"],
                           "events": overlap, "consistent": False,
                           "known_answers_agree": None, "conflicts": [],
                           "cycle": None, "count": 0,
                           "reason": "A local view has no history to restrict."})
            continue
        conflicts = []
        for a, b in itertools.combinations(overlap, 2):
            lv, rv = left_answers[(a, b)], right_answers[(a, b)]
            if type(lv) is bool and type(rv) is bool and lv != rv:
                conflicts.append({"a": a, "b": b, "left_value": lv, "right_value": rv})
        restricted_edges = {(a, b) for a, b in itertools.permutations(overlap, 2)
                            if left_answers[(a, b)] is True or right_answers[(a, b)] is True}
        joint = _graph_analysis(overlap, restricted_edges)
        checks.append({"left": left["name"], "right": right["name"],
                       "events": overlap, "consistent": joint["count"] > 0,
                       "known_answers_agree": not conflicts, "conflicts": conflicts,
                       "cycle": joint["cycle"], "count": joint["count"]})
    return checks


def _alternative_history(events, predecessors, selected):
    """Return a different legal history if any; retain its first differing step."""
    index = {event: i for i, event in enumerate(events)}
    prefix, subset = [], 0
    for chosen in selected:
        alternatives = [i for i in _available(predecessors, subset) if i != index[chosen]]
        if alternatives:
            event = alternatives[0]
            result = prefix + [events[event]]
            remainder = subset | (1 << event)
            while len(result) < len(events):
                event = _available(predecessors, remainder)[0]
                result.append(events[event])
                remainder |= 1 << event
            return result
        prefix.append(chosen)
        subset |= 1 << index[chosen]
    return None


def _fiber(events, edges, projections, selected):
    constrained = set(edges)
    for projection in projections:
        order = projection["history"]
        constrained.update(zip(order, order[1:]))
    predecessors = _predecessors(events, constrained)
    count, visited = _count_extensions(predecessors)
    order, cycle, _ = _topological_or_cycle(predecessors)
    if cycle is not None or count == 0:
        raise AssertionError("A verified selected history must belong to its projection fiber")
    sample = [events[i] for i in order]
    return {"fiber_count": count, "sample": sample,
            "recoverable_from_projections": count == 1,
            "restored_from_projections": sample if count == 1 else None,
            "alternative_history": (_alternative_history(events, predecessors, selected)
                                    if count > 1 else None),
            "visited_downsets": visited}


def _retained_analysis(events, views, edges, selected):
    history = list(selected)
    shape_error = None
    if not all(isinstance(x, str) for x in history):
        shape_error = "History entries must be event identities."
    elif len(history) != len(events) or len(set(history)) != len(events) or set(history) != set(events):
        shape_error = "History must list each declared event exactly once."
    violations = []
    if shape_error is None:
        rank = {event: i for i, event in enumerate(history)}
        violations = [[a, b] for a, b in edges if rank[a] >= rank[b]]
    valid = shape_error is None and not violations
    retained = {"valid": valid, "history": history, "shape_error": shape_error,
                "violated_constraints": violations, "round_trip": None}
    if not valid:
        return retained
    projections = [{"view": view["name"],
                    "history": [event for event in history if event in view["events"]]}
                   for view in views]
    combined = _fiber(events, edges, projections, history)
    per_view = []
    for projection in projections:
        per_view.append({"view": projection["view"],
                         **_fiber(events, edges, [projection], history)})
    retained["round_trip"] = {
        "projection": "tuple of full local orders obtained from the selected history",
        "fiber_domain": "all global histories satisfying the original source constraints",
        "projected_orders": projections,
        **combined,
        "restored_with_retained_history": list(history),
        "per_view": per_view,
    }
    return retained


def analyze_history(case: dict) -> dict:
    """Derive global histories and their justified pair readings.

    Required input fields: events and views. A view has a distinct name, events,
    and exactly one of constraints (strict ordered pairs), total_order, or rank
    (an event-to-integer bijection onto 0 through the local size minus one).
    Optional selected_history is checked as an actual retained selection; it
    never replaces the possibility set or changes its count. Invalid input
    types raise ValueError; contradictory well-typed precedence is a result.
    """
    events, views = _normalize(case)
    event_position = {event: i for i, event in enumerate(events)}
    provenance = {}
    for view in views:
        for edge in view["edges"]:
            provenance.setdefault(edge, set()).add(view["name"])
    edges = sorted(provenance, key=lambda p: (event_position[p[0]], event_position[p[1]]))
    local_views = []
    for view in views:
        local_views.append({"name": view["name"], "events": list(view["events"]),
                            "encoding": view["encoding"],
                            **_graph_analysis(view["events"], set(view["edges"]))})
    overlaps = _overlap_checks(events, local_views)
    report = _graph_analysis(events, edges)
    report.update({
        "schema": "coherent.history-result/1",
        "events": list(events),
        "source_edges": [{"a": a, "b": b,
                          "views": [view["name"] for view in views
                                    if view["name"] in provenance[(a, b)]]}
                         for a, b in edges],
        "pair_answer_semantics": (
            "For distinct events: true in every compatible history, false in every "
            "compatible history, or unknown when both orders have realizations. "
            "No pair answers are returned if the compatible set is empty."
        ),
        "sample_policy": SAMPLE_POLICY,
        "local_views": local_views,
        "locally_realizable": all(view["count"] > 0 for view in local_views),
        "overlap_checks": overlaps,
        "pairwise_consistent": all(check["consistent"] for check in overlaps),
    })
    if "id" in case:
        report["id"] = case["id"]
    if "selected_history" in case:
        report["retained"] = _retained_analysis(events, views, edges, case["selected_history"])
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="One history case or a dictionary with cases")
    parser.add_argument("--output", type=Path, help="Write the full JSON report to this path")
    args = parser.parse_args(argv)
    try:
        source = json.loads(args.input.read_text(encoding="utf-8"))
        if isinstance(source, dict) and "cases" in source:
            _require(isinstance(source["cases"], list), "cases must be a list")
            result = {"schema": "coherent.histories-result/1",
                      "cases": [analyze_history(case) for case in source["cases"]]}
        else:
            result = analyze_history(source)
        encoded = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output is not None:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(encoded, encoding="utf-8")
        else:
            sys.stdout.write(encoded)
    except (ValueError, OSError) as exc:
        parser.exit(2, f"history: {exc}\n")


if __name__ == "__main__":
    main()
