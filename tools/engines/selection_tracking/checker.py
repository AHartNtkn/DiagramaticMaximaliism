#!/usr/bin/env python3
"""Independently check a finite observation-synthesis certificate.

This program does not import the producer. It reconstructs the finite motion
relations from the input, checks every Bellman equation (including every legal
alternative observation mode), and replays the supplied source histories.
Python 3.10 or later; standard library only.
"""
from __future__ import annotations

from functools import lru_cache
import json


class InvalidCertificate(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def same_json(actual, expected):
    """Differentiate Boolean flags, integer indices and floating-point numbers in evidence."""
    return json.dumps(actual, sort_keys=True) == json.dumps(expected, sort_keys=True)


def natural(value, name, positive=False):
    require(type(value) is int and value >= int(positive),
            f"{name} must be an {'positive' if positive else 'nonnegative'} integer")


def unique_strings(values, name, nonempty=False):
    require(isinstance(values, list), f"{name} must be a list")
    require(all(isinstance(x, str) for x in values), f"{name} entries must be strings")
    require(len(values) == len(set(values)), f"{name} has duplicate entries")
    if nonempty:
        require(bool(values), f"{name} must be nonempty")


class Checker:
    def __init__(self, raw, certificate):
        self.raw, self.report = raw, certificate
        self.validate_input()
        self.validate_report_index()
        self.visited = set()
        self.computed = {}
        self.total_relation_pairs = 0

    def validate_input(self):
        raw = self.raw
        require(isinstance(raw, dict), "input must be a JSON object")
        allowed = {"name", "degree", "vertices", "edges", "initial_vertex", "initial_sheet",
                   "initial_driver", "task", "horizon", "answer_times", "modes", "retarget_cost",
                   "sheet_names", "interpretation"}
        require(not set(raw) - allowed, f"Unknown source fields: {sorted(set(raw) - allowed)}")
        self.n, self.horizon = raw["degree"], raw["horizon"]
        natural(self.n, "degree", positive=True)
        natural(self.horizon, "horizon")
        if "sheet_names" in raw:
            unique_strings(raw["sheet_names"], "sheet_names")
            require(len(raw["sheet_names"]) == self.n, "Supply exactly one name per sheet")
        if "name" in raw:
            require(isinstance(raw["name"], str), "The subject name must be a string")
        unique_strings(raw["vertices"], "vertices", nonempty=True)
        self.vertices = set(raw["vertices"])
        require(raw["initial_vertex"] in self.vertices, "unknown initial vertex")
        require(raw["task"] in ("selected", "all"), "unknown task")
        for field in ("initial_sheet", "initial_driver"):
            value = raw.get(field, 0)
            require(type(value) is int and 0 <= value < self.n, f"invalid {field}")
        queries = raw["answer_times"]
        require(isinstance(queries, list), "answer_times must be a list")
        require(all(type(t) is int and 0 <= t <= self.horizon for t in queries),
                "answer time outside the horizon")
        require(len(queries) == len(set(queries)), "duplicate answer time")
        self.queries = set(queries)
        require(self.horizon in self.queries, "the horizon must be an answer time")
        natural(raw.get("retarget_cost", 0), "retarget_cost")
        self.retarget_cost = raw.get("retarget_cost", 0)
        require(isinstance(raw["edges"], list), "edges must be a list")
        self.edges = {}
        for edge in raw["edges"]:
            require(isinstance(edge, dict), "an edge must be a JSON object")
            require(set(edge) <= {"id", "src", "dst", "perm", "driver_guard", "times"}, "Unknown edge field")
            name = edge["id"]
            require(isinstance(name, str) and name not in self.edges,
                    f"invalid or duplicate edge ID {name!r}")
            require(edge["src"] in self.vertices and edge["dst"] in self.vertices,
                    f"edge {name} has unknown endpoint")
            permutation = edge["perm"]
            require(isinstance(permutation, list)
                    and all(type(x) is int for x in permutation)
                    and sorted(permutation) == list(range(self.n)),
                    f"edge {name} is not a permutation")
            if "driver_guard" in edge:
                guard = edge["driver_guard"]
                require(isinstance(guard, list)
                        and all(type(x) is int and 0 <= x < self.n for x in guard),
                        f"invalid driver guard on edge {name}")
                require(len(guard) == len(set(guard)), f"duplicate guard value on edge {name}")
            if "times" in edge:
                times = edge["times"]
                require(isinstance(times, list)
                        and all(type(t) is int and 0 <= t < self.horizon for t in times),
                        f"invalid times on edge {name}")
                require(len(times) == len(set(times)), f"duplicate time on edge {name}")
            self.edges[name] = edge
        # A connected control graph is part of the declared regular input class.
        reached = {raw["initial_vertex"]}
        while True:
            old_size = len(reached)
            for edge in self.edges.values():
                if edge["src"] in reached or edge["dst"] in reached:
                    reached.update((edge["src"], edge["dst"]))
            if len(reached) == old_size:
                break
        require(reached == self.vertices, "the underlying control graph is disconnected")
        require(isinstance(raw["modes"], list), "modes must be a list")
        self.modes = {}
        self.configurations = {"unpositioned"}
        for mode in raw["modes"]:
            require(isinstance(mode, dict) and set(mode) <=
                    {"id", "span", "read_cost", "emit", "times", "config", "default"}, "Unknown or malformed mode")
            name = mode["id"]
            require(isinstance(name, str) and name not in self.modes,
                    f"invalid or duplicate mode ID {name!r}")
            natural(mode["span"], f"span of mode {name}", positive=True)
            natural(mode["read_cost"], f"read_cost of mode {name}")
            if "times" in mode:
                times = mode["times"]
                require(isinstance(times, list)
                        and all(type(t) is int and 0 <= t < self.horizon for t in times),
                        f"invalid start times on mode {name}")
                require(len(times) == len(set(times)), f"duplicate start time on mode {name}")
            config = mode.get("config", "keep")
            require(isinstance(config, str), f"configuration of mode {name} must be a string")
            require(config != "unpositioned", "unpositioned names the initial sensor state only")
            if config != "keep":
                self.configurations.add(config)
            emissions = mode.get("emit", {})
            require(isinstance(emissions, dict) and set(emissions) <= set(self.edges),
                    f"mode {name} names an unknown edge")
            for options in list(emissions.values()) + [mode.get("default", [None])]:
                require(isinstance(options, list) and bool(options),
                        f"mode {name} has an empty/non-list emission relation")
                require(all(x is None or isinstance(x, str) for x in options),
                        f"mode {name} has an invalid observation")
                require(len(options) == len(set(options)), f"mode {name} repeats an emission")
            self.modes[name] = mode
        tag = tuple(range(self.n)) if raw["task"] == "all" else (raw.get("initial_sheet", 0),)
        self.initial = (raw["initial_vertex"], tag, raw.get("initial_driver", 0))
        # Dead-ending physical executions are excluded rather than silently
        # discarded as if the absent future were an informative observation.
        physical = {self.initial}
        for tick in range(self.horizon):
            following = set()
            for state in physical:
                successors = list(self.moves(state, tick))
                require(bool(successors), f"physical run dead-ends at time {tick}: {state!r}")
                following.update(target for _, target in successors)
            physical = following
        decisions, pending = {0}, [0]
        while pending:
            tick = pending.pop()
            if tick == self.horizon:
                continue
            intervals = [mode for mode in self.modes.values() if self.permitted(mode, tick)]
            require(bool(intervals), f"no permitted observation interval starts at reachable time {tick}")
            for mode in intervals:
                end = tick + mode["span"]
                if end not in decisions:
                    decisions.add(end)
                    pending.append(end)

    def decode_state(self, row):
        require(isinstance(row, list) and len(row) == 3, "malformed serialized state")
        vertex, tag, driver = row
        require(isinstance(vertex, str) and vertex in self.vertices, "state has unknown control")
        expected_length = self.n if self.raw["task"] == "all" else 1
        require(isinstance(tag, list) and len(tag) == expected_length
                and all(type(x) is int and 0 <= x < self.n for x in tag),
                "state has invalid sheet tag")
        if self.raw["task"] == "all":
            require(sorted(tag) == list(range(self.n)), "all-sheet tag is not a permutation")
        require(type(driver) is int and 0 <= driver < self.n, "state has invalid driver")
        return vertex, tuple(tag), driver

    def decode_belief(self, rows):
        require(isinstance(rows, list) and bool(rows), "belief must be a nonempty list")
        states = [self.decode_state(row) for row in rows]
        require(len(states) == len(set(states)), "belief repeats a physical state")
        return tuple(sorted(states))

    def validate_report_index(self):
        report = self.report
        require(isinstance(report, dict), "report must be a JSON object")
        require(report["format"] == "selection-tracking-bellman-v1", "unknown certificate format")
        require(report.get("name") == self.raw.get("name", "unnamed"), "input/report name mismatch")
        require(report.get("cost_convention") ==
                "worst-case read_cost plus changes of retained physical configuration",
                "unknown cost convention")
        require(isinstance(report["nodes"], list) and bool(report["nodes"]), "certificate has no nodes")
        self.nodes, self.keys = {}, {}
        for node in report["nodes"]:
            identity = node["id"]
            natural(identity, "node ID")
            require(identity not in self.nodes, f"duplicate node ID {identity}")
            tick = node["time"]
            natural(tick, f"time of node {identity}")
            require(tick <= self.horizon, f"node {identity} is beyond the horizon")
            previous = node["previous"]
            require(isinstance(previous, str) and previous in self.configurations,
                    f"node {identity} has an unknown retained configuration")
            belief = self.decode_belief(node["belief"])
            key = (tick, belief, previous)
            require(key not in self.keys, f"duplicate Bellman state at node {identity}")
            require(node["value"] is None or type(node["value"]) is int and node["value"] >= 0,
                    f"invalid value at node {identity}")
            require(node["choice"] is None or isinstance(node["choice"], str),
                    f"invalid chosen mode at node {identity}")
            require(isinstance(node["actions"], list), f"node {identity} actions must be a list")
            self.nodes[identity] = node
            self.keys[key] = identity
        require(type(report["root"]) is int and report["root"] in self.nodes, "unknown root node")

    def moves(self, state, tick):
        vertex, tag, driver = state
        for edge in self.edges.values():
            if edge["src"] != vertex:
                continue
            if "times" in edge and tick not in edge["times"]:
                continue
            if "driver_guard" in edge and driver not in edge["driver_guard"]:
                continue
            permutation = edge["perm"]
            target = (edge["dst"], tuple(permutation[x] for x in tag), permutation[driver])
            yield edge, target

    def permitted(self, mode, tick):
        end = tick + mode["span"]
        return (end <= self.horizon
                and ("times" not in mode or tick in mode["times"])
                and not any(tick < query < end for query in self.queries))

    def configuration_and_cost(self, previous, mode):
        supplied = mode.get("config", "keep")
        following = previous if supplied == "keep" else supplied
        changed = previous != "unpositioned" and following != previous
        return following, mode["read_cost"] + (self.retarget_cost if changed else 0)

    @lru_cache(maxsize=None)
    def interval_relation(self, tick, state, mode_name):
        """Enumerate legal source paths and adversarial emissions independently."""
        mode = self.modes[mode_name]
        pending = [(tick, state, ())]
        endpoint = tick + mode["span"]
        result = set()
        while pending:
            position, current, emitted = pending.pop()
            if position == endpoint:
                result.add((emitted, current))
                continue
            for edge, target in self.moves(current, position):
                options = mode.get("emit", {}).get(edge["id"], mode.get("default", [None]))
                for symbol in options:
                    word = emitted if symbol is None else emitted + (symbol,)
                    pending.append((position + 1, target, word))
        self.total_relation_pairs += len(result)
        return tuple(sorted(result))

    def interval_source_paths(self, tick, state, mode_name):
        """Full paths used only to check provenance, independently of the DAG."""
        mode = self.modes[mode_name]
        end = tick + mode["span"]
        pending = [(tick, state, (), (), ())]
        while pending:
            position, current, path, noise, word = pending.pop()
            if position == end:
                yield current, path, noise, word
                continue
            for edge, target in self.moves(current, position):
                options = mode.get("emit", {}).get(edge["id"], mode.get("default", [None]))
                for symbol in options:
                    observed = word if symbol is None else word + (symbol,)
                    pending.append((position + 1, target, path + (edge["id"],),
                                    noise + (symbol,), observed))

    def expected_branches(self, tick, belief, mode_name):
        result = {}
        for state in belief:
            transitions = self.interval_relation(tick, state, mode_name)
            require(bool(transitions), "an observation interval discards a dead-ending source history")
            for word, target in transitions:
                result.setdefault(word, set()).add(target)
        return {word: tuple(sorted(states)) for word, states in result.items()}

    @staticmethod
    def answer(state):
        return state[0], state[1]

    def check_node(self, identity, expected_key):
        require(identity in self.nodes, f"unknown child node {identity}")
        node = self.nodes[identity]
        actual_key = (node["time"], self.decode_belief(node["belief"]), node["previous"])
        require(actual_key == expected_key, f"node {identity} has the wrong time, belief, or configuration")
        if identity in self.computed:
            return self.computed[identity]
        self.visited.add(identity)
        tick, belief, previous = actual_key
        answers = {self.answer(state) for state in belief}
        if tick in self.queries and len(answers) != 1:
            require(node["value"] is None and node["choice"] is None and not node["actions"],
                    f"node {identity} claims to continue past an ambiguous answer deadline")
            require(node.get("reason") == "different required answers", f"wrong failure reason at node {identity}")
            self.computed[identity] = None
            return None
        if tick == self.horizon:
            require(node["value"] == 0 and node["choice"] is None and not node["actions"],
                    f"terminal node {identity} has invalid value or actions")
            require(node.get("reason") == "complete", f"wrong terminal reason at node {identity}")
            self.computed[identity] = 0
            return 0
        legal = {name: mode for name, mode in self.modes.items() if self.permitted(mode, tick)}
        actions = {}
        for action in node["actions"]:
            name = action["mode"]
            require(isinstance(name, str) and name not in actions, f"duplicate action at node {identity}")
            actions[name] = action
        require(set(actions) == set(legal), f"node {identity} omits or invents a permitted observation mode")
        scores = {}
        for name, mode in legal.items():
            action = actions[name]
            following, cost = self.configuration_and_cost(previous, mode)
            require(type(action["immediate_cost"]) is int and action["immediate_cost"] == cost,
                    f"wrong immediate cost for mode {name} at node {identity}")
            expected = self.expected_branches(tick, belief, name)
            require(isinstance(action["children"], list), f"invalid child list at node {identity}")
            children = {}
            for child in action["children"]:
                observation = child["observation"]
                require(isinstance(observation, list) and all(isinstance(x, str) for x in observation),
                        f"invalid reported word at node {identity}")
                word = tuple(observation)
                require(word not in children, f"duplicate observation branch at node {identity}")
                require(type(child["node"]) is int, f"invalid child node ID at node {identity}")
                children[word] = child["node"]
            require(set(children) == set(expected), f"mode {name} omits or invents an observation branch at node {identity}")
            future = []
            for word, successor in expected.items():
                next_key = (tick + mode["span"], successor, following)
                future.append(self.check_node(children[word], next_key))
            require(bool(future), f"mode {name} has no legal source histories")
            score = None if any(value is None for value in future) else cost + max(future)
            require(action["value"] is None or type(action["value"]) is int,
                    f"invalid action value for {name} at node {identity}")
            require(action["value"] == score, f"wrong Bellman action value for {name} at node {identity}")
            scores[name] = score
        possible = [score for score in scores.values() if score is not None]
        optimum = min(possible) if possible else None
        require(node["value"] == optimum, f"wrong Bellman minimum at node {identity}")
        if optimum is None:
            require(node["choice"] is None, f"losing node {identity} claims a successful choice")
        else:
            require(node["choice"] in scores and scores[node["choice"]] == optimum,
                    f"node {identity} does not choose an optimal mode")
        if not legal:
            require(node.get("reason") == "no permitted observation interval", f"wrong blocked reason at node {identity}")
        self.computed[identity] = optimum
        return optimum

    def check_example(self):
        example = self.report["example"]
        require(isinstance(example, dict), "example must be a JSON object")
        transcript = example["transcript"]
        require(isinstance(transcript, list), "example transcript must be a list")
        node_id = self.report["root"]
        route = []
        for item in transcript:
            node = self.nodes[node_id]
            require(type(item["time"]) is int and item["time"] == node["time"],
                    "example skips or repeats a time interval")
            name = item["mode"]
            action = next((a for a in node["actions"] if a["mode"] == name), None)
            require(action is not None, "example uses an unavailable observation mode")
            if node["value"] is not None:
                require(name == node["choice"], "successful example does not follow the certified policy")
            observation = item["observation"]
            require(isinstance(observation, list) and all(isinstance(x, str) for x in observation),
                    "example has an invalid observation word")
            child = next((c for c in action["children"] if c["observation"] == observation), None)
            require(child is not None, "example reports an impossible observation word")
            following = self.nodes[child["node"]]
            if node["value"] is None:
                require(following["value"] is None, "failure example leaves the losing branch")
            route.append((node_id, name, tuple(observation), child["node"]))
            node_id = child["node"]
        leaf = self.nodes[node_id]
        require(not leaf["actions"], "example stops before a leaf")
        require(type(example["leaf"]) is int and example["leaf"] == node_id, "wrong example leaf")
        require(type(example["end_time"]) is int and example["end_time"] == leaf["time"], "wrong example end time")
        histories = example["histories"]
        require(isinstance(histories, list) and 1 <= len(histories) <= 2,
                "example must supply one or two source histories")
        actual_answers = []
        alternatives = example.get("alternatives")
        require(isinstance(alternatives, list) and bool(alternatives),
                "example must supply a source witness for every possible answer")
        all_histories = histories + alternatives
        for index, history in enumerate(all_histories):
            edge_word, noise_word = history["edges"], history["noise"]
            require(isinstance(edge_word, list) and isinstance(noise_word, list), "history words must be lists")
            require(len(edge_word) == len(noise_word) == leaf["time"], "history has wrong microstep length")
            require(history["modes"] == [step[1] for step in route], "history disagrees with observation schedule")
            state, tick = self.initial, 0
            for start_id, name, word, end_id in route:
                require(state in self.decode_belief(self.nodes[start_id]["belief"]), "history leaves the certified belief")
                mode = self.modes[name]
                require(self.permitted(mode, tick), "history skips an answer deadline")
                received = []
                for _ in range(mode["span"]):
                    name_edge = edge_word[tick]
                    require(isinstance(name_edge, str) and name_edge in self.edges,
                            f"history {index} uses an unknown edge")
                    target = next((target for edge, target in self.moves(state, tick)
                                   if edge["id"] == name_edge), None)
                    require(target is not None,
                            f"history {index} violates edge incidence, a time guard, or a driver guard at tick {tick}")
                    options = mode.get("emit", {}).get(name_edge, mode.get("default", [None]))
                    symbol = noise_word[tick]
                    require(symbol in options, f"history {index} uses impossible noise at tick {tick}")
                    if symbol is not None:
                        received.append(symbol)
                    state, tick = target, tick + 1
                require(tuple(received) == word, f"history {index} does not yield the reported transcript")
                require(state in self.decode_belief(self.nodes[end_id]["belief"]), "history reaches an uncertified state")
            require(tick == leaf["time"], "history length does not match the transcript")
            claimed = self.decode_state(history["state"])
            require(state == claimed, f"history {index} has a false claimed endpoint")
            require(state in self.decode_belief(leaf["belief"]), f"history {index} is outside the leaf belief")
            actual_answers.append(self.answer(state))
        alternative_answers = actual_answers[len(histories):]
        possible_answers = {self.answer(s) for s in self.decode_belief(leaf["belief"])}
        require(len(alternative_answers) == len(set(alternative_answers))
                and set(alternative_answers) == possible_answers,
                "alternative witnesses omit or repeat a possible required answer")
        require(histories == alternatives[:2], "illustrated witnesses disagree with the alternatives")
        status = example["status"]
        if status == "ambiguous":
            require(len(histories) == 2 and actual_answers[0] != actual_answers[1],
                    "ambiguous example does not give two different answers")
            require(leaf["time"] in self.queries and leaf["value"] is None,
                    "ambiguous witness is not at a required-answer deadline")
        elif status == "unique":
            require(len(histories) == 1, "unique example supplies multiple histories")
            require(len({self.answer(s) for s in self.decode_belief(leaf["belief"])}) == 1,
                    "unique example hides a second possible answer")
        else:
            require(False, "unknown example status")
        self.check_source_dag(example.get("source_dag"), route)
        return len(alternatives)

    def check_source_dag(self, dag, route):
        require(isinstance(dag, dict), "example must supply its complete source-history DAG")
        require(isinstance(dag.get("states"), list) and isinstance(dag.get("arcs"), list),
                "malformed source-history DAG")
        states, state_keys = {}, set()
        for row in dag["states"]:
            identity, tick = row["id"], row["time"]
            natural(identity, "source-DAG state ID")
            natural(tick, "source-DAG time")
            require(identity not in states, "duplicate source-DAG state ID")
            state = self.decode_state(row["state"])
            key = (tick, state)
            require(key not in state_keys, "duplicate source-DAG time/state pair")
            states[identity] = key
            state_keys.add(key)
        expected_states = {(0, self.initial)}
        expected_arcs = set()
        current = {self.initial}
        for start_id, name, word, end_id in route:
            tick = self.nodes[start_id]["time"]
            end = self.nodes[end_id]["time"]
            following = set()
            for state in current:
                for target, path, noise, observed in self.interval_source_paths(tick, state, name):
                    if observed != word:
                        continue
                    expected_states.add((end, target))
                    expected_arcs.add((tick, state, end, target, name, path, noise, observed))
                    following.add(target)
            current = following
        require(state_keys == expected_states, "source DAG omits or invents a reachable time/state pair")
        actual_arcs = set()
        for row in dag["arcs"]:
            source, target = row["source"], row["target"]
            require(type(source) is int and type(target) is int
                    and source in states and target in states, "source DAG names an unknown endpoint")
            require(isinstance(row["mode"], str), "source-DAG arc has invalid mode")
            require(isinstance(row["edges"], list) and all(isinstance(x, str) for x in row["edges"]),
                    "source-DAG arc has invalid edge list")
            require(isinstance(row["noise"], list)
                    and all(x is None or isinstance(x, str) for x in row["noise"]),
                    "source-DAG arc has invalid noise list")
            require(isinstance(row["observation"], list)
                    and all(isinstance(x, str) for x in row["observation"]),
                    "source-DAG arc has invalid reported word")
            start_time, start_state = states[source]
            end_time, end_state = states[target]
            arc = (start_time, start_state, end_time, end_state, row["mode"],
                   tuple(row["edges"]), tuple(row["noise"]), tuple(row["observation"]))
            require(arc not in actual_arcs, "source DAG repeats an arc")
            actual_arcs.add(arc)
        require(actual_arcs == expected_arcs,
                "source DAG omits or invents a compatible source path/noise assignment")

    def check(self):
        initial_key = (0, (self.initial,), "unpositioned")
        optimum = self.check_node(self.report["root"], initial_key)
        require(self.visited == set(self.nodes), "certificate has unreachable or unverified extra nodes")
        require(self.report["optimal_cost"] is None or type(self.report["optimal_cost"]) is int,
                "invalid reported optimal cost")
        require(self.report["optimal_cost"] == optimum, "reported root optimum is wrong")
        witnesses = self.check_example()
        return {"valid": True, "name": self.raw.get("name", "unnamed"),
                "optimal_cost": optimum, "verified_nodes": len(self.visited),
                "verified_interval_relation_pairs": self.total_relation_pairs,
                "verified_source_histories": witnesses,
                "example_status": self.report["example"]["status"]}


def verify(raw, report):
    return Checker(raw, report).check()
