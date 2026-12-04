#!/usr/bin/env python3
"""Exact joint register-state and observation-cost feasibility for a finite tracking device.

The task has a public clock and every observation mode has span one. M bounds
reachable retained register states at each tick, including sensor configuration
and persistent output. C bounds every run's cumulative read/retarget cost. This
program decides the supplied pair (M,C); it does not claim a global minimum.

A register stores a finite map from physical states to the maximum accumulated
cost among prefixes reaching that register/state pair. The maximum is exact:
future legal motion depends only on physical state and time, and future actions
depend only on register and time. Every future continuation can therefore be
appended to the prefix attaining that maximum. Merging registers takes the
pointwise maximum; equal beliefs with different cost maps are not identified.

Search enumerates all action choices and all next-register assignments modulo
register renaming. Positive certificates are checked by independent propagation
through raw edge and emission relations. Negative results are checked by rerun.
Python 3.10+, standard library only.
"""
from __future__ import annotations

import itertools
from collections import defaultdict
from functools import lru_cache

from checker import Checker, InvalidCertificate, require, same_json


def state_row(state):
    return [state[0], list(state[1]), state[2]]


def answer_row(answer):
    return [answer[0], list(answer[1])]


def canonical_costs(costs):
    return tuple(sorted(costs.items()))


def safe(model, tick, costs):
    return tick not in model.queries or len({model.answer(state) for state, _ in costs}) == 1


def serialize_slots(model, tick, slots):
    result = []
    for register, (costs, config) in enumerate(slots):
        answers = {model.answer(state) for state, _ in costs}
        result.append({"register": register, "config": config,
                       "belief": [state_row(state) for state, _ in costs],
                       "costs": [{"state": state_row(state), "max_cost": cost} for state, cost in costs],
                       "answer": answer_row(next(iter(answers)))
                       if tick in model.queries and len(answers) == 1 else None})
    return result


def partitions(model, tick, atoms, capacity):
    """All next-register maps, retaining complete cost maps in each signature."""
    equal = defaultdict(list)
    for source, word, costs, config in atoms:
        equal[(costs, config)].append((source, word))
    # Exactly equal maps and configurations can follow the same future policy.
    # Maps with equal domains but different cost values remain separate units.
    units = [(costs, config, tuple(keys)) for (costs, config), keys in
             sorted(equal.items(), key=lambda item: (item[0][1], repr(item[0][0])))]
    groups, assigned, seen = [], [], set()

    def visit(index):
        if index == len(units):
            signatures = [(canonical_costs(costs), config) for config, costs in groups]
            slots = tuple(sorted(set(signatures), key=lambda item: (item[1], repr(item[0]))))
            if slots in seen:
                return
            seen.add(slots)
            names = {signature: index for index, signature in enumerate(slots)}
            updates = {}
            for unit, group in zip(units, assigned):
                for source_word in unit[2]:
                    updates[source_word] = names[signatures[group]]
            yield slots, updates
            return
        costs, config, _ = units[index]
        if len(groups) < capacity and safe(model, tick, costs):
            groups.append((config, dict(costs)))
            assigned.append(len(groups) - 1)
            yield from visit(index + 1)
            assigned.pop()
            groups.pop()
        for destination in range(len(groups)):
            old_config, old_costs = groups[destination]
            if old_config != config:
                continue
            combined = dict(old_costs)
            for state, cost in costs:
                combined[state] = max(combined.get(state, -1), cost)
            if not safe(model, tick, canonical_costs(combined)):
                continue
            groups[destination] = (config, combined)
            assigned.append(destination)
            yield from visit(index + 1)
            assigned.pop()
            groups[destination] = (old_config, old_costs)

    yield from visit(0)


def decide(raw, capacity, budget):
    from producer import Model

    require(type(capacity) is int and capacity >= 1, "M must be a positive integer")
    require(type(budget) is int and budget >= 0, "C must be a nonnegative integer")
    model = Model(raw)
    require(all(mode["span"] == 1 for mode in raw["modes"]),
            "Joint register/cost synthesis requires span=1 for every mode")
    # Use the independent raw-input validator too, including physical
    # extendibility, connected control graph, and exact integer costs.
    independent = RawSemantics(raw)
    reachable = {model.initial}
    lower = len({model.answer(state) for state in reachable}) if 0 in model.queries else 0
    for tick in range(model.H):
        reachable = {target for state in reachable for _, target in model.next_edges(state, tick)}
        if tick + 1 in model.queries:
            lower = max(lower, len({model.answer(state) for state in reachable}))
    stats = {"configurations": 0, "action_assignments": 0, "successor_partitions": 0,
             "over_budget_assignments": 0}
    result = {"format": "selection-tracking-joint-register-cost-v1",
              "name": raw.get("name", "unnamed"), "capacity": capacity,
              "bits": (capacity - 1).bit_length(), "cost_bound": budget,
              "public_clock": True, "span_one": True, "retained_sensor_configuration": True,
              "persistent_output": True, "target_lower_bound": lower, "statistics": stats}
    if capacity < lower:
        result.update(feasible=False, layers=[],
                      reason="More distinct required answers than retained register states")
        return result

    @lru_cache(maxsize=None)
    def search(tick, slots):
        stats["configurations"] += 1
        if any(not safe(model, tick, costs) or any(cost > budget for _, cost in costs)
               for costs, _ in slots):
            return None
        layer = {"time": tick, "slots": serialize_slots(model, tick, slots), "actions": []}
        if tick == model.H:
            return (layer,)
        legal = tuple(model.legal_modes(tick))
        for chosen in itertools.product(legal, repeat=len(slots)):
            stats["action_assignments"] += 1
            atoms, increments = [], []
            exceeded = False
            for source, ((costs, config), action) in enumerate(zip(slots, chosen)):
                increment = model.action_cost(config, action)
                following = model.config_after(config, action)
                increments.append(increment)
                reports = defaultdict(dict)
                for state, prefix_cost in costs:
                    updated_cost = prefix_cost + increment
                    if updated_cost > budget:
                        exceeded = True
                        break
                    for edge, target in model.next_edges(state, tick):
                        emissions = action.get("emit", {}).get(edge["id"], action.get("default", [None]))
                        for symbol in emissions:
                            word = () if symbol is None else (symbol,)
                            reports[word][target] = max(reports[word].get(target, -1), updated_cost)
                if exceeded:
                    break
                for word, next_costs in sorted(reports.items()):
                    atoms.append((source, word, canonical_costs(next_costs), following))
            if exceeded:
                stats["over_budget_assignments"] += 1
                continue
            for next_slots, updates in partitions(model, tick + 1, atoms, capacity):
                stats["successor_partitions"] += 1
                suffix = search(tick + 1, next_slots)
                if suffix is None:
                    continue
                actions = []
                for source, action in enumerate(chosen):
                    changes = [{"observation": list(word), "register": destination}
                               for (origin, word), destination in sorted(updates.items()) if origin == source]
                    actions.append({"register": source, "mode": action["id"],
                                    "immediate_cost": increments[source], "next": changes})
                layer["actions"] = actions
                return (layer,) + suffix
        return None

    layers = search(0, ((((model.initial, 0),), "unpositioned"),))
    result.update(feasible=layers is not None, layers=list(layers) if layers is not None else [],
                  reason="Complete joint controller supplied" if layers is not None
                  else "Exhaustive finite joint register/cost search found no controller")
    if layers is not None:
        verify_positive(raw, result, independent)
    return result


class RawSemantics(Checker):
    """Independent raw edge, emission, and cost semantics; no producer import."""

    def __init__(self, raw):
        self.raw = raw
        self.validate_input()
        require(all(mode["span"] == 1 for mode in self.modes.values()),
                "Joint register/cost checking requires span=1 for every mode")


def validate_header(raw, certificate):
    require(isinstance(certificate, dict)
            and certificate["format"] == "selection-tracking-joint-register-cost-v1", "unknown joint certificate format")
    require(certificate["name"] == raw.get("name", "unnamed"), "input/certificate name mismatch")
    capacity, budget = certificate["capacity"], certificate["cost_bound"]
    require(type(capacity) is int and capacity >= 1, "invalid register capacity")
    require(type(budget) is int and budget >= 0, "invalid cost bound")
    require(type(certificate["bits"]) is int and certificate["bits"] == (capacity - 1).bit_length(),
            "incorrect register bit count")
    for flag in ("public_clock", "span_one", "retained_sensor_configuration", "persistent_output"):
        require(certificate[flag] is True, f"unsupported convention: {flag}")
    require(type(certificate["feasible"]) is bool, "feasible flag must be Boolean")
    return capacity, budget


def verify_positive(raw, certificate, semantics=None):
    capacity, budget = validate_header(raw, certificate)
    require(certificate["feasible"], "no positive controller in this certificate")
    plant = RawSemantics(raw) if semantics is None else semantics
    reachable = {plant.initial}
    target_lower = len({plant.answer(s) for s in reachable}) if 0 in plant.queries else 0
    for tick in range(plant.horizon):
        reachable = {target for state in reachable for _, target in plant.moves(state, tick)}
        if tick + 1 in plant.queries:
            target_lower = max(target_lower, len({plant.answer(state) for state in reachable}))
    require(type(certificate["target_lower_bound"]) is int
            and certificate["target_lower_bound"] == target_lower, "incorrect necessary target cardinality")
    layers = certificate["layers"]
    require(isinstance(layers, list) and len(layers) == plant.horizon + 1, "wrong controller layer count")
    # Mapping register -> physical state -> worst prefix cost. The following
    # propagation is direct from raw edges/emissions and never uses partitions,
    # search, a supplied cost map, or a producer belief transition.
    current = {0: {plant.initial: 0}}
    configs = {0: "unpositioned"}
    attained_worst, peak_width = 0, 1
    for tick, layer in enumerate(layers):
        require(type(layer["time"]) is int and layer["time"] == tick, "wrong public clock index")
        require(isinstance(layer["slots"], list), "slot records must be a list")
        declared = {}
        for row in layer["slots"]:
            register = row["register"]
            require(type(register) is int and 0 <= register < capacity and register not in declared,
                    "invalid or duplicate retained register")
            declared[register] = row
        require(set(declared) == set(current), "declared registers are not exactly the reachable registers")
        peak_width = max(peak_width, len(current))
        for register, actual_costs in current.items():
            row = declared[register]
            require(row["config"] == configs[register], "false retained sensor configuration")
            require(plant.decode_belief(row["belief"]) == tuple(sorted(actual_costs)), "false register belief")
            require(isinstance(row["costs"], list), "register cost map must be a list")
            claimed = {}
            for entry in row["costs"]:
                state = plant.decode_state(entry["state"])
                value = entry["max_cost"]
                require(type(value) is int and value >= 0 and state not in claimed,
                        "invalid or duplicate physical-state cost")
                claimed[state] = value
            require(claimed == actual_costs, "false per-physical-state maximum accumulated cost")
            require(all(value <= budget for value in actual_costs.values()), "some run exceeds the cost bound")
            attained_worst = max(attained_worst, max(actual_costs.values()))
            answers = {plant.answer(state) for state in actual_costs}
            if tick in plant.queries:
                require(len(answers) == 1 and same_json(row["answer"], answer_row(next(iter(answers)))),
                        "one register conflates different required answers")
            else:
                require(row["answer"] is None, "nonquery output convention differs")
        require(isinstance(layer["actions"], list), "controller actions must be a list")
        if tick == plant.horizon:
            require(not layer["actions"], "terminal controller performs another action")
            break
        actions = {}
        for action in layer["actions"]:
            source = action["register"]
            require(type(source) is int and source not in actions, "invalid or duplicate action register")
            actions[source] = action
        require(set(actions) == set(current), "missing or invented register action")
        next_costs, next_configs = defaultdict(dict), {}
        for register, physical in current.items():
            action = actions[register]
            mode_name = action["mode"]
            require(isinstance(mode_name, str) and mode_name in plant.modes, "unknown observation mode")
            mode = plant.modes[mode_name]
            require(plant.permitted(mode, tick), "controller uses an unavailable interval")
            configuration, increment = plant.configuration_and_cost(configs[register], mode)
            require(type(action["immediate_cost"]) is int and action["immediate_cost"] == increment,
                    "false immediate reading/retargeting cost")
            require(isinstance(action["next"], list), "register updates must be a list")
            updates = {}
            for change in action["next"]:
                word = change["observation"]
                destination = change["register"]
                require(isinstance(word, list) and all(isinstance(x, str) for x in word),
                        "invalid update observation word")
                require(tuple(word) not in updates, "duplicate update for one observation")
                require(type(destination) is int and 0 <= destination < capacity,
                        "register update exceeds the retained-state bound")
                updates[tuple(word)] = destination
            actual_words = set()
            for state, prefix_cost in physical.items():
                total = prefix_cost + increment
                require(total <= budget, "a source history exceeds the cumulative cost bound")
                for edge, target in plant.moves(state, tick):
                    options = mode.get("emit", {}).get(edge["id"], mode.get("default", [None]))
                    for symbol in options:
                        word = () if symbol is None else (symbol,)
                        actual_words.add(word)
                        require(word in updates, "missing update for a possible report")
                        destination = updates[word]
                        if destination in next_configs:
                            require(next_configs[destination] == configuration,
                                    "one retained register has two physical sensor configurations")
                        next_configs[destination] = configuration
                        next_costs[destination][target] = max(next_costs[destination].get(target, -1), total)
            require(set(updates) == actual_words, "controller invents an impossible observation update")
        current, configs = dict(next_costs), next_configs
    return {"verified": True, "feasible": True, "capacity": capacity, "cost_bound": budget,
            "attained_worst_cost": attained_worst, "peak_reachable_registers": peak_width,
            "layers": len(layers), "check": "independent raw plant/register/cost propagation"}


def verify(raw, certificate):
    capacity, budget = validate_header(raw, certificate)
    if certificate["feasible"]:
        return verify_positive(raw, certificate)
    require(certificate["layers"] == [], "negative certificate supplies controller layers")
    repeated = decide(raw, capacity, budget)
    require(not repeated["feasible"], "claimed infeasibility is false; exhaustive search found a controller")
    require(same_json(certificate["target_lower_bound"], repeated["target_lower_bound"]),
            "incorrect necessary target cardinality")
    return {"verified": True, "feasible": False, "capacity": capacity, "cost_bound": budget,
            "check": "exhaustive joint finite search rerun", "statistics": repeated["statistics"]}
