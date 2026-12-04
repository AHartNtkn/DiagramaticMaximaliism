#!/usr/bin/env python3
"""Finite, adversarial continuation tracking. Python 3.10+, standard library.

The input graph is a permutation covering. Legal motion may additionally depend
on a public tick or on a distinguished physical driver's current sheet. Modes
observe edge events, with None denoting an unreported event. A mode spans a
positive number of ticks and reports the ordered word of its non-None events.
No physical move is selected by the observer. A finite horizon makes exhaustive
source-path expansion and optimal adaptive observation synthesis terminate.
"""
from __future__ import annotations

import json
from collections import defaultdict
from functools import lru_cache
from pathlib import Path


def load(path):
    def unique_fields(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Tracking JSON contains a duplicate field")
        return obj
    with open(path, encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=unique_fields)


def dump(value, path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def validate(raw):
    n, horizon = raw["degree"], raw["horizon"]
    assert isinstance(n, int) and n > 0
    assert isinstance(horizon, int) and horizon >= 0
    vertices = raw["vertices"]
    assert len(vertices) == len(set(vertices)) and vertices
    assert raw["initial_vertex"] in vertices
    assert raw["task"] in ("selected", "all")
    assert 0 <= raw.get("initial_sheet", 0) < n
    assert 0 <= raw.get("initial_driver", 0) < n
    assert set(raw["answer_times"]) <= set(range(horizon + 1))
    assert len(raw["answer_times"]) == len(set(raw["answer_times"]))
    assert horizon in raw["answer_times"]
    edge_ids = set()
    for edge in raw["edges"]:
        assert edge["id"] not in edge_ids
        edge_ids.add(edge["id"])
        assert edge["src"] in vertices and edge["dst"] in vertices
        assert sorted(edge["perm"]) == list(range(n)), edge["id"]
        assert all(0 <= s < n for s in edge.get("driver_guard", range(n)))
        assert all(0 <= t < horizon for t in edge.get("times", range(horizon)))
    connected = {raw["initial_vertex"]}
    while True:
        old_size = len(connected)
        for edge in raw["edges"]:
            if edge["src"] in connected or edge["dst"] in connected:
                connected.update((edge["src"],edge["dst"]))
        if len(connected) == old_size:
            break
    assert connected == set(vertices), "Disconnected control graph"
    mode_ids = set()
    for mode in raw["modes"]:
        assert mode["id"] not in mode_ids
        mode_ids.add(mode["id"])
        assert mode["span"] >= 1 and isinstance(mode["span"], int)
        assert mode["read_cost"] >= 0 and isinstance(mode["read_cost"], int)
        assert set(mode.get("emit", {})) <= edge_ids
        for options in list(mode.get("emit", {}).values()) + [mode.get("default", [None])]:
            assert options and all(x is None or isinstance(x, str) for x in options)
            assert len(options) == len(set(options))
    assert raw.get("retarget_cost", 0) >= 0
    return raw


class Model:
    def __init__(self, raw):
        self.raw = validate(raw)
        self.n, self.H = raw["degree"], raw["horizon"]
        self.edges = {edge["id"]: edge for edge in raw["edges"]}
        self.outgoing = defaultdict(list)
        for edge in raw["edges"]:
            self.outgoing[edge["src"]].append(edge)
        self.modes = {mode["id"]: mode for mode in raw["modes"]}
        self.queries = set(raw["answer_times"])
        tag = tuple(range(self.n)) if raw["task"] == "all" else (raw.get("initial_sheet", 0),)
        self.initial = (raw["initial_vertex"], tag, raw.get("initial_driver", 0))
        # Reject a source description in which an allowed prefix dies before
        # the declared horizon: dropping it would invent extra information.
        reachable = {self.initial}
        for tick in range(self.H):
            following = set()
            for state in reachable:
                steps = list(self.next_edges(state, tick))
                if not steps:
                    raise ValueError(f"Nonextendible source prefix at tick {tick}: {state!r}")
                following.update(target for _, target in steps)
            reachable = following
        decision_times = {0}
        for tick in range(self.H):
            if tick not in decision_times:
                continue
            choices = list(self.legal_modes(tick))
            if not choices:
                raise ValueError(f"No permitted interval starts at tick {tick}; supply a silent wait mode")
            decision_times.update(tick + mode["span"] for mode in choices)

    def answer(self, state):
        vertex, tag, _ = state
        return (vertex, tag)

    def next_edges(self, state, tick):
        vertex, tag, driver = state
        for edge in self.outgoing[vertex]:
            if "times" in edge and tick not in edge["times"]:
                continue
            if "driver_guard" in edge and driver not in edge["driver_guard"]:
                continue
            perm = edge["perm"]
            yield edge, (edge["dst"], tuple(perm[s] for s in tag), perm[driver])

    def legal_modes(self, tick):
        for mode in self.raw["modes"]:
            end = tick + mode["span"]
            if end > self.H or ("times" in mode and tick not in mode["times"]):
                continue
            if any(tick < q < end for q in self.queries):
                continue
            yield mode

    def config_after(self, previous, mode):
        return previous if mode.get("config", "keep") == "keep" else mode["config"]

    def action_cost(self, previous, mode):
        following = self.config_after(previous, mode)
        moved = previous != "unpositioned" and following != previous
        return mode["read_cost"] + int(moved) * self.raw.get("retarget_cost", 0)

    @lru_cache(None)
    def runs(self, tick, state, mode_id):
        """Every legal path and noise choice, not just arbitrary sheet pairs."""
        mode = self.modes[mode_id]
        rows = [(state, (), (), ())]
        for j in range(mode["span"]):
            following = []
            for current, observed, path, noise in rows:
                for edge, target in self.next_edges(current, tick + j):
                    for symbol in mode.get("emit", {}).get(edge["id"], mode.get("default", [None])):
                        word = observed + (() if symbol is None else (symbol,))
                        following.append((target, word, path + (edge["id"],), noise + (symbol,)))
            rows = following
        return tuple(rows)

    def branches(self, tick, belief, mode_id):
        branches = defaultdict(set)
        for state in belief:
            for target, word, _, _ in self.runs(tick, state, mode_id):
                branches[word].add(target)
        return {word: tuple(sorted(states)) for word, states in sorted(branches.items())}


def serialize_state(state):
    vertex, tag, driver = state
    return [vertex, list(tag), driver]


def solve(raw):
    model = Model(raw)
    records = {}

    def key(tick, belief, previous):
        return tick, belief, previous

    @lru_cache(None)
    def value(tick, belief, previous):
        node = {"time": tick, "belief": [serialize_state(s) for s in belief],
                "previous": previous, "value": None, "choice": None, "actions": []}
        records[key(tick, belief, previous)] = node
        answers = {model.answer(s) for s in belief}
        if tick in model.queries and len(answers) != 1:
            node["reason"] = "different required answers"
            return None
        if tick == model.H:
            node["value"] = 0
            node["reason"] = "complete"
            return 0
        best = None
        for mode in model.legal_modes(tick):
            branches = model.branches(tick, belief, mode["id"])
            children = []
            scores = []
            following = model.config_after(previous, mode)
            # Input class requires extendible motion. No path is a malformed
            # experiment, not a free successful answer.
            if not branches:
                raise ValueError("No legal source path from a reachable experiment state")
            for word, successor in branches.items():
                child_value = value(tick + mode["span"], successor, following)
                scores.append(child_value)
                children.append({"observation": list(word), "key": key(tick + mode["span"], successor, following)})
            cost = model.action_cost(previous, mode)
            score = None if any(s is None for s in scores) else cost + max(scores)
            node["actions"].append({"mode": mode["id"], "immediate_cost": cost,
                                    "value": score, "children": children})
            if score is not None and (best is None or score < best):
                best, node["choice"] = score, mode["id"]
        node["value"] = best
        if not node["actions"]:
            node["reason"] = "no permitted observation interval"
        return best

    root_key = key(0, (model.initial,), "unpositioned")
    optimum = value(*root_key)
    ordered = sorted(records, key=lambda k: (k[0], repr(k[1]), k[2]))
    ids = {k: i for i, k in enumerate(ordered)}
    nodes = []
    for k in ordered:
        node = records[k]
        node["id"] = ids[k]
        for action in node["actions"]:
            for child in action["children"]:
                child["node"] = ids[child.pop("key")]
        nodes.append(node)
    result = {"format": "selection-tracking-bellman-v1", "name": raw.get("name", "unnamed"),
              "root": ids[root_key], "optimal_cost": optimum, "nodes": nodes,
              "cost_convention": "worst-case read_cost plus changes of retained physical configuration"}
    result["example"] = example_trace(model, result)
    return result


def example_trace(model, certificate):
    """Reach a bad leaf for an impossible menu, otherwise one optimal leaf.

    For each current physical state retain a complete compatible source witness.
    A losing adaptive menu is certified by the whole Bellman graph, not by
    pretending that the one illustrated pair defeats every alternate policy.
    """
    nodes = {node["id"]: node for node in certificate["nodes"]}
    node = nodes[certificate["root"]]
    histories = {model.initial: {"edges": [], "noise": [], "modes": []}}
    transcript = []
    dag_states = [{"id": 0, "time": 0, "state": serialize_state(model.initial)}]
    dag_ids = {(0, model.initial): 0}
    dag_arcs = []
    while node["actions"]:
        if node["choice"] is not None:
            action = next(a for a in node["actions"] if a["mode"] == node["choice"])
            child = action["children"][0]
        else:
            action = node["actions"][0]
            child = next((c for c in action["children"] if nodes[c["node"]]["value"] is None), action["children"][0])
        word = tuple(child["observation"])
        updated = {}
        end = node["time"] + model.modes[action["mode"]]["span"]
        for state, history in sorted(histories.items()):
            for target, observed, path, noise in model.runs(node["time"], state, action["mode"]):
                if observed != word:
                    continue
                target_key = (end, target)
                if target_key not in dag_ids:
                    dag_ids[target_key] = len(dag_states)
                    dag_states.append({"id": dag_ids[target_key], "time": end, "state": serialize_state(target)})
                dag_arcs.append({"source": dag_ids[(node["time"], state)], "target": dag_ids[target_key],
                                 "mode": action["mode"], "edges": list(path), "noise": list(noise), "observation": list(word)})
                if target not in updated:
                    updated[target] = {"edges": history["edges"] + list(path),
                                       "noise": history["noise"] + list(noise),
                                       "modes": history["modes"] + [action["mode"]]}
        transcript.append({"time": node["time"], "mode": action["mode"], "observation": list(word)})
        histories = updated
        node = nodes[child["node"]]
    chosen = []
    answer_seen = set()
    for state, history in sorted(histories.items()):
        answer = model.answer(state)
        if answer not in answer_seen:
            chosen.append({"state": serialize_state(state), **history})
            answer_seen.add(answer)
    return {"transcript": transcript, "end_time": node["time"], "leaf": node["id"],
            "histories": chosen[:2], "alternatives": chosen,
            "source_dag": {"states": dag_states, "arcs": dag_arcs},
            "status": "ambiguous" if len(chosen) > 1 else "unique"}


def diamonds(r, sensing="mobile", remove_motion=None, remove_discrimination=None, heads=1):
    assert r >= 1 and sensing in ("mobile", "blind", "split_alpha")
    assert isinstance(heads, int) and heads >= 0
    n, H = 1 << (r + 1), 3 * r
    vertices = [f"c{i}" for i in range(r + 1)]
    edges, modes = [], []
    informative = [i for i in range(r) if i != remove_motion]
    prepositioned = informative[:heads]
    def head_configuration(i):
        if heads == 1:
            return f"site{i}"
        targets = list(prepositioned)
        if i not in prepositioned and targets:
            targets[0] = i
        return "bank:" + ",".join(map(str,targets))
    for i in range(r):
        for b in (0, 1):
            if remove_motion == i and b == 1:
                continue
            u, v = f"u{i}.{b}", f"v{i}.{b}"
            vertices += [u, v]
            edges += [
                {"id": f"f{i}.{b}", "src": f"c{i}", "dst": u, "perm": list(range(n)), "times": [3 * i]},
                {"id": f"a{i}.{b}", "src": u, "dst": v, "perm": [s ^ (b << (i + 1)) for s in range(n)], "times": [3 * i + 1]},
                {"id": f"b{i}.{b}", "src": v, "dst": f"c{i+1}", "perm": [s ^ b for s in range(n)], "times": [3 * i + 2]}]
        modes.append({"id": f"skip{i}", "span": 1, "read_cost": 0, "times": [3 * i], "default": [None]})
        if sensing == "mobile" and heads > 0 and remove_discrimination != i and remove_motion != i:
            modes.append({"id": f"probe{i}", "span": 1, "read_cost": 1, "times": [3 * i],
                          "config": head_configuration(i), "default": [None],
                          "emit": {e["id"]: [e["id"][-1]] for e in edges if e["id"].startswith(f"f{i}.")}})
        modes.append({"id": f"gate_a{i}", "span": 1, "read_cost": 1, "times": [3 * i + 1],
                      "emit": {e["id"]: [f"alpha{e['id'][-1]}" if sensing == "split_alpha" and remove_discrimination != i else "alpha"]
                               for e in edges if e["id"].startswith(f"a{i}.")}})
        modes.append({"id": f"gate_b{i}", "span": 1, "read_cost": 1, "times": [3 * i + 2],
                      "emit": {e["id"]: ["beta"] for e in edges if e["id"].startswith(f"b{i}.")}})
    return {"name": f"guarded-diamonds-r{r}-{sensing}" + (f"-heads{heads}" if heads != 1 else ""), "degree": n, "vertices": vertices,
            "edges": edges, "initial_vertex": "c0", "initial_sheet": 0,
            "task": "selected", "horizon": H,
            "answer_times": [0] + [t for t in range(1, H + 1) if t % 3 != 1],
            "modes": modes, "retarget_cost": 1,
            "interpretation": {"anchor_bit": 0, "stage_i_bit": "i+1", "physical_sensors": f"{heads} local branch probe head(s); first useful sites prepositioned, then move one head",
                               "prepositioned_sites": prepositioned,
                               "clock": "public fixed tick schedule; timer construction cost separate",
                               "reverse_edges": "the topological covering has inverse arcs; the forward motion protocol excludes them"}}
