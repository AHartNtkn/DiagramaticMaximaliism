#!/usr/bin/env python3
"""Infer observable classes and transport exact selections in finite Moore machines.

No cross-instance class correspondence is accepted as input. Native state names,
the output law, action tables, and the event word determine every correspondence.
Run `python state_trace.py --help` for the JSON interface. Standard library only.
"""
from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
import json
import math
from pathlib import Path
import sys
from typing import Any, Iterable, Mapping


def _key(value: Any) -> str:
    if not (value is None or isinstance(value, (str, bool, int, float))):
        raise ValueError("Output symbols must be JSON scalars")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("Output symbols must be finite")
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _fields(data: Mapping[str, Any], allowed: set[str], context: str) -> None:
    if not isinstance(data, Mapping):
        raise ValueError(f"The {context} must be a JSON dictionary")
    extra = set(data) - allowed
    if extra:
        raise ValueError(f"Unknown {context} fields: {sorted(extra)}")


@dataclass(frozen=True)
class Machine:
    states: tuple[str, ...]
    output: dict[str, Any]
    transitions: dict[str, dict[str, str]]

    def __post_init__(self) -> None:
        if any(not isinstance(q, str) for q in self.states):
            raise ValueError("Native state IDs must be strings")
        if len(set(self.states)) != len(self.states):
            raise ValueError("Native state IDs must be distinct")
        states = set(self.states)
        if set(self.output) != states:
            raise ValueError("The output law must have exactly one entry per state")
        for value in self.output.values():
            _key(value)
        for action, table in self.transitions.items():
            if not isinstance(action, str) or not action:
                raise ValueError("Action symbols must be nonempty strings")
            if set(table) != states or not set(table.values()) <= states:
                raise ValueError(f"Action {action!r} must be total on the native states")

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "Machine":
        _fields(data, {"states", "output", "transitions", "tick"}, "machine")
        if not isinstance(data["states"], list) or not isinstance(data["output"], dict):
            raise ValueError("Machine states must be a JSON array and output a JSON dictionary")
        if ("transitions" in data) == ("tick" in data):
            raise ValueError("Supply exactly one of transitions and tick")
        transitions = data.get("transitions", {"tick": data.get("tick", {})})
        if not isinstance(transitions, dict) or any(not isinstance(table, dict) for table in transitions.values()):
            raise ValueError("Transition laws must be dictionaries of native action tables")
        return cls(tuple(data["states"]), dict(data["output"]),
                   {a: dict(table) for a, table in transitions.items()})

    def to_dict(self) -> dict[str, Any]:
        return {"states": list(self.states), "output": dict(self.output),
                "transitions": {a: dict(t) for a, t in self.transitions.items()}}


def task_actions(machine: Machine, use: Any) -> tuple[str, ...]:
    if use == "now":
        return ()
    if use == "trace":
        return tuple(sorted(machine.transitions))
    if not isinstance(use, dict):
        raise ValueError("Use must be 'now', 'trace', or an actions/tests dictionary")
    _fields(use, {"actions", "tests"}, "use")
    if use.get("tests", "all finite words") != "all finite words":
        raise ValueError("The supported test contract is all finite words")
    if not isinstance(use["actions"], list):
        raise ValueError("Use actions must be a JSON array")
    actions = tuple(use["actions"])
    if len(set(actions)) != len(actions) or not set(actions) <= set(machine.transitions):
        raise ValueError("Use actions must be distinct native action symbols")
    return tuple(sorted(actions))


def _labels(keys: dict[str, Any]) -> dict[str, int]:
    distinct = {key: i for i, key in enumerate(sorted(set(keys.values())))}
    return {q: distinct[key] for q, key in keys.items()}


def partition(machine: Machine, use: Any = "trace") -> tuple[tuple[tuple[str, ...], ...], int]:
    """Greatest output-preserving congruence for the requested action alphabet.

    The returned horizon is the greatest word length needed by refinement, not
    the number of actions in an update path. Sorting names only prints members;
    names never decide observational equivalence or class correspondence.
    """
    actions = task_actions(machine, use)
    labels = _labels({q: _key(machine.output[q]) for q in machine.states})
    horizon = 0
    while actions:
        refined = _labels({q: (_key(machine.output[q]),
                               tuple(labels[machine.transitions[a][q]] for a in actions))
                           for q in machine.states})
        if len(set(refined.values())) == len(set(labels.values())):
            break
        labels = refined
        horizon += 1
    groups = tuple(tuple(sorted(q for q in machine.states if labels[q] == i))
                   for i in sorted(set(labels.values())))
    return groups, horizon


def evaluate(machine: Machine, state: str, word: Iterable[str]) -> Any:
    for action in word:
        state = machine.transitions[action][state]
    return machine.output[state]


def distinguishing_word(machine: Machine, left: str, right: str,
                        actions: Iterable[str]) -> tuple[str, ...] | None:
    """Shortest output-separating word, by reachability in the pair graph."""
    return cross_distinguishing_word(machine, left, machine, right, actions)


def cross_distinguishing_word(left_machine: Machine, left: str,
                              right_machine: Machine, right: str,
                              actions: Iterable[str]) -> tuple[str, ...] | None:
    """Compare native states of different laws using the same admitted tests."""
    actions = tuple(sorted(actions))
    todo = deque([(left, right, ())])
    seen = {(left, right)}
    while todo:
        p, q, word = todo.popleft()
        if _key(left_machine.output[p]) != _key(right_machine.output[q]):
            return word
        for action in actions:
            pair = (left_machine.transitions[action][p], right_machine.transitions[action][q])
            if pair not in seen:
                seen.add(pair)
                todo.append((*pair, word + (action,)))
    return None


def analyze(machine: Machine, use: Any = "trace") -> dict[str, Any]:
    groups, horizon = partition(machine, use)
    actions = task_actions(machine, use)
    witnesses = []
    words = {()}
    for i, left in enumerate(groups):
        for j in range(i + 1, len(groups)):
            word = distinguishing_word(machine, left[0], groups[j][0], actions)
            if word is None:
                raise AssertionError("Distinct inferred classes have no separating test")
            words.add(word)
            witnesses.append((i, j, word))
    words = sorted(words, key=lambda word: (len(word), word))
    signatures = [tuple(_key(evaluate(machine, g[0], word)) for word in words) for g in groups]
    order = sorted(range(len(groups)), key=lambda i: signatures[i])
    old_to_new = {old: new for new, old in enumerate(order)}
    groups = tuple(groups[old] for old in order)
    class_of = {q: f"C{i}" for i, group in enumerate(groups) for q in group}
    blocks = []
    for i, group in enumerate(groups):
        targets = {a: sorted({class_of[t[q]] for q in group})
                   for a, t in sorted(machine.transitions.items())}
        block = {"id": f"C{i}", "members": list(group),
                 "output": machine.output[group[0]],
                 "signature": [evaluate(machine, group[0], word) for word in words],
                 "transitions": targets}
        if "tick" in targets and len(targets["tick"]) == 1:
            block["tick"] = targets["tick"][0]
        blocks.append(block)
    tests = [{"left": f"C{old_to_new[i]}", "right": f"C{old_to_new[j]}",
              "word": list(word),
              "left_output": evaluate(machine, groups[old_to_new[i]][0], word),
              "right_output": evaluate(machine, groups[old_to_new[j]][0], word)}
             for i, j, word in witnesses]
    return {"use": use, "actions": list(actions), "horizon": horizon,
            "words": [list(word) for word in words], "blocks": blocks,
            "distinguishing_tests": tests}


def behavior_matches(before: Machine, after: Machine, use: Any = "trace") -> dict[str, str | None]:
    """Follow an equal response function, a different use from following a cohort.

    Keys and values are the panel-local class IDs returned by analyze. None means
    that this old response function is absent from the new law. This function
    does not inspect or receive a native state correspondence.
    """
    actions = task_actions(before, use)
    if actions != task_actions(after, use):
        raise ValueError("Behavior matching requires one common admitted action alphabet")
    old, new = analyze(before, use), analyze(after, use)
    result = {}
    for source in old["blocks"]:
        matches = [target["id"] for target in new["blocks"]
                   if cross_distinguishing_word(before, source["members"][0],
                                                after, target["members"][0], actions) is None]
        if len(matches) > 1:
            raise AssertionError("Equal-response target classes must be identical")
        result[source["id"]] = matches[0] if matches else None
    return result


def _class_of(analysis: dict[str, Any]) -> dict[str, str]:
    return {q: block["id"] for block in analysis["blocks"] for q in block["members"]}


def incidence(before: dict[str, Any], after: dict[str, Any],
              native_map: Mapping[str, str | None]) -> list[dict[str, Any]]:
    src, dst = _class_of(before), _class_of(after)
    counts: dict[tuple[str, str | None], list[str]] = {}
    for q, target in native_map.items():
        key = (src[q], None if target is None else dst[target])
        counts.setdefault(key, []).append(q)
    return [{"source": a, "target": b, "count": len(qs), "native_sources": sorted(qs)}
            for (a, b), qs in sorted(counts.items(), key=lambda item: (item[0][0], str(item[0][1])))]


def _action(machine: Machine, event: Mapping[str, Any]) -> str:
    action = event.get("action", "tick")
    if action not in machine.transitions:
        raise ValueError(f"Unknown native action {action!r}")
    return action


def native_event(machine: Machine, event: Mapping[str, Any]) -> tuple[Machine, dict[str, str | None]]:
    kind = event["kind"]
    identity = {q: q for q in machine.states}
    if kind == "identity":
        _fields(event, {"kind"}, "identity event")
        return machine, identity
    if kind in ("tick", "act"):
        _fields(event, {"kind", "action"}, "action event")
        return machine, dict(machine.transitions[_action(machine, event)])
    if kind == "retune":
        _fields(event, {"kind", "action", "state", "target"}, "retune event")
        action, state, target = _action(machine, event), event["state"], event["target"]
        if state not in identity or target not in identity:
            raise ValueError("Retuning requires existing source and target states")
        tables = {a: dict(t) for a, t in machine.transitions.items()}
        tables[action][state] = target
        return Machine(machine.states, dict(machine.output), tables), identity
    if kind == "set_output":
        _fields(event, {"kind", "state", "output"}, "output event")
        if event["state"] not in identity:
            raise ValueError("Output edits require an existing state")
        output = dict(machine.output)
        output[event["state"]] = event["output"]
        return Machine(machine.states, output, {a: dict(t) for a, t in machine.transitions.items()}), identity
    if kind == "rename":
        _fields(event, {"kind", "mapping"}, "rename event")
        if not isinstance(event["mapping"], dict):
            raise ValueError("A presentation rename mapping must be a JSON dictionary")
        mapping = dict(event["mapping"])
        if set(mapping) != set(machine.states) or len(set(mapping.values())) != len(machine.states):
            raise ValueError("A presentation rename must be a bijection on native IDs")
        new = Machine(tuple(mapping[q] for q in machine.states),
                      {mapping[q]: value for q, value in machine.output.items()},
                      {a: {mapping[q]: mapping[r] for q, r in t.items()}
                       for a, t in machine.transitions.items()})
        return new, mapping
    if kind == "delete":
        _fields(event, {"kind", "states", "redirect"}, "delete event")
        if not isinstance(event["states"], list):
            raise ValueError("Deleted state IDs must be a JSON array")
        removed = set(event["states"])
        if not removed <= set(machine.states):
            raise ValueError("Deletion names a nonexistent native state")
        states = tuple(q for q in machine.states if q not in removed)
        redirect = event.get("redirect")
        if redirect is not None and redirect not in states:
            raise ValueError("The redirect target must survive deletion")
        tables = {}
        for a, table in machine.transitions.items():
            reduced = {}
            for q in states:
                target = table[q]
                if target in removed:
                    if redirect is None:
                        raise ValueError("Deleting a transition target requires a surviving redirect")
                    target = redirect
                reduced[q] = target
            tables[a] = reduced
        new = Machine(states, {q: machine.output[q] for q in states}, tables)
        return new, {q: None if q in removed else q for q in machine.states}
    raise ValueError(f"Unknown native event {kind!r}")


@dataclass(frozen=True)
class World:
    lineage: dict[str, str | None]
    choices: dict[str, int]
    origin_epoch: int = 0

    def selected(self) -> set[str]:
        return {q for q in self.lineage.values() if q is not None}

    def mapped(self, native_map: Mapping[str, str | None]) -> "World":
        return World({origin: None if q is None else native_map[q]
                      for origin, q in self.lineage.items()}, dict(self.choices), self.origin_epoch)


def _snapshot(machine: Machine, use: Any, worlds: list[World]) -> dict[str, Any]:
    analysis = analyze(machine, use)
    shown = []
    for world in worlds:
        selected = world.selected()
        branches = []
        for block in analysis["blocks"]:
            members = selected.intersection(block["members"])
            if members:
                branches.append({"block": block["id"], "members": sorted(members),
                                 "selected_count": len(members), "class_count": len(block["members"]),
                                 "origins": sorted(origin for origin, q in world.lineage.items() if q in members)})
        shown.append({"lineage": dict(world.lineage), "choices": dict(world.choices),
                      "origin_epoch": world.origin_epoch, "selected": sorted(selected),
                      "selected_blocks": branches,
                      "dead_origins": sorted(origin for origin, q in world.lineage.items() if q is None)})
    # Each item is a simultaneous cohort outcome. Different items are alternatives.
    history_outcomes = {}
    current_outcomes = {}
    answer_outcomes = {}
    for world in shown:
        answer = {"selected": world["selected"], "selected_blocks": world["selected_blocks"],
                  "dead_origins": world["dead_origins"], "origin_epoch": world["origin_epoch"]}
        history_outcomes[json.dumps(answer, sort_keys=True)] = answer
        current = {"selected": world["selected"],
                   "selected_blocks": [{key: value for key, value in branch.items() if key != "origins"}
                                       for branch in world["selected_blocks"]],
                   "dead_count": len(world["dead_origins"])}
        current_outcomes[json.dumps(current, sort_keys=True)] = current
        observable_answer = {
            "classes": [{"block": branch["block"], "selected_count": branch["selected_count"],
                         "class_count": branch["class_count"], "origin_count": len(branch["origins"])}
                        for branch in world["selected_blocks"]],
            "dead_count": len(world["dead_origins"])}
        answer_outcomes[json.dumps(observable_answer, sort_keys=True)] = observable_answer
    return {"machine": machine.to_dict(), "partition": analysis, "worlds": shown,
            "outcomes": list(current_outcomes.values()), "current_outcomes": list(current_outcomes.values()),
            "history_outcomes": list(history_outcomes.values()),
            "current_certain": len(current_outcomes) == 1,
            "answer_outcomes": list(answer_outcomes.values()),
            "answer_certain": len(answer_outcomes) == 1, "consistent": bool(worlds)}


def run_request(spec: Mapping[str, Any]) -> dict[str, Any]:
    _fields(spec, {"machine", "use", "selection", "events"}, "request")
    machine = Machine.from_dict(spec["machine"])
    use = spec.get("use", "trace")
    selection = spec["selection"]
    _fields(selection, {"members", "block", "mode"}, "selection")
    if ("members" in selection) == ("block" in selection):
        raise ValueError("Select exactly one of members and an initial local block ID")
    if "block" in selection:
        blocks = {b["id"]: b for b in analyze(machine, use)["blocks"]}
        if selection["block"] not in blocks:
            raise ValueError("Selection names no initial class")
        members = blocks[selection["block"]]["members"]
    else:
        members = selection["members"]
    if not isinstance(members, list):
        raise ValueError("Selection members must be a JSON array")
    if len(set(members)) != len(members) or not set(members) <= set(machine.states):
        raise ValueError("Selection members must be distinct existing native states")
    mode = selection.get("mode", "cohort")
    if mode == "cohort":
        worlds = [World({q: q for q in members}, {})]
    elif mode == "individual":
        if not members:
            raise ValueError("An unknown individual needs at least one possible native state")
        worlds = [World({q: q}, {}) for q in members]
    else:
        raise ValueError("Selection mode must be cohort or individual")
    result = {"selection_mode": mode, "initial": _snapshot(machine, use, worlds), "steps": []}
    events = spec.get("events", [])
    if not isinstance(events, list):
        raise ValueError("An event word must be a JSON array")
    for step_number, event in enumerate(events, 1):
        if not isinstance(event, dict):
            raise ValueError("Each event must be a JSON dictionary")
        before = analyze(machine, use)
        kind = event["kind"]
        alternatives = []
        if kind == "hidden_tick":
            _fields(event, {"kind", "action", "coin"}, "hidden tick event")
            action, coin = _action(machine, event), event["coin"]
            if not isinstance(coin, str) or not coin:
                raise ValueError("A hidden choice needs a nonempty event-key string")
            maps = [{q: q for q in machine.states}, dict(machine.transitions[action])]
            expanded = []
            for world in worlds:
                values = (world.choices[coin],) if coin in world.choices else (0, 1)
                for value in values:
                    choices = dict(world.choices)
                    choices[coin] = value
                    chosen = World(dict(world.lineage), choices, world.origin_epoch).mapped(maps[value])
                    expanded.append(chosen)
            worlds = expanded
            feasible = {world.choices[coin] for world in worlds}
            alternatives = [{"condition": {coin: bit}, "native_map": mapping,
                             "incidence": incidence(before, before, mapping)}
                            for bit, mapping in enumerate(maps) if bit in feasible]
        elif kind == "observe":
            _fields(event, {"kind", "observable", "value"}, "observation event")
            if event["observable"] != "output":
                raise ValueError("The available observation is output of one selected current state")
            if any(len(world.selected()) != 1 for world in worlds):
                raise ValueError("Output observation requires exactly one current state in every possible world")
            wanted = _key(event["value"])
            worlds = [world for world in worlds
                      if _key(machine.output[next(iter(world.selected()))]) == wanted]
        elif kind == "adopt_current_classes":
            _fields(event, {"kind"}, "selection policy event")
            expanded = []
            for world in worlds:
                selected = world.selected()
                adopted = {q for b in before["blocks"] if selected.intersection(b["members"])
                           for q in b["members"]}
                expanded.append(World({q: q for q in sorted(adopted)}, dict(world.choices), step_number))
            worlds = expanded
        else:
            machine, mapping = native_event(machine, event)
            after = analyze(machine, use)
            worlds = [world.mapped(mapping) for world in worlds]
            alternatives = [{"condition": {}, "native_map": mapping,
                             "incidence": incidence(before, after, mapping)}]
        snapshot = _snapshot(machine, use, worlds)
        snapshot.update({"event": dict(event), "native_alternatives": alternatives,
                         "selection_reset": kind == "adopt_current_classes"})
        result["steps"].append(snapshot)
    return result


def example_request() -> dict[str, Any]:
    return {"machine": {"states": ["1", "2", "3", "4"],
                        "output": {"1": 0, "2": 0, "3": 1, "4": 1},
                        "tick": {"1": "3", "2": "4", "3": "1", "4": "2"}},
            "use": "trace", "selection": {"members": ["1", "2"], "mode": "cohort"},
            "events": [{"kind": "retune", "state": "2", "target": "2"},
                       {"kind": "tick"},
                       {"kind": "retune", "state": "2", "target": "4"},
                       {"kind": "retune", "state": "2", "target": "2"},
                       {"kind": "delete", "states": ["3"], "redirect": "1"}]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", nargs="?", help="JSON request file; '-' reads stdin; omitted runs the complete demonstration")
    parser.add_argument("--compact", action="store_true", help="Emit compact JSON")
    args = parser.parse_args()
    try:
        spec = (example_request() if args.input is None else
                json.load(sys.stdin) if args.input == "-" else json.loads(Path(args.input).read_text()))
        result = run_request(spec)
    except (KeyError, TypeError, ValueError) as error:
        parser.error(str(error))
    json.dump(result, sys.stdout, ensure_ascii=False, indent=None if args.compact else 2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
