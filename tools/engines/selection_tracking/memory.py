#!/usr/bin/env python3
"""Exact register-state synthesis for finite clocked, span-one devices.

The public tick is supplied by the input contract. The reported register count
includes the retained sensor configuration and the persistent displayed answer.
This program optimizes feasibility and memory, not read/retarget cost. It shares
the plant parser with producer.py but does not call its optimizer.
"""
from __future__ import annotations

import itertools
from collections import defaultdict
from functools import lru_cache

from checker import same_json
from producer import Model, serialize_state


def checked_model(raw):
    model = Model(raw)
    if any(mode["span"] != 1 for mode in raw["modes"]):
        raise ValueError("Register synthesis requires every permitted mode to have span=1")
    # Do not silently delete a dead physical prefix when later reports arrive.
    front = {model.initial}
    reachable = [frozenset(front)]
    for tick in range(model.H):
        following = set()
        for state in front:
            transitions = list(model.next_edges(state, tick))
            if not transitions:
                raise ValueError(f"A legal source prefix dies before the horizon at tick {tick}: {state}")
            following.update(target for _, target in transitions)
        front = following
        reachable.append(frozenset(front))
    return model, reachable


def answer_json(answer):
    return [answer[0], list(answer[1])]


def safe(model, tick, belief):
    return tick not in model.queries or len({model.answer(s) for s in belief}) == 1


def slot_records(model, tick, slots):
    rows = []
    for index, (belief, config) in enumerate(slots):
        answers = {model.answer(s) for s in belief}
        rows.append({"register": index, "belief": [serialize_state(s) for s in belief],
                     "config": config,
                     "answer": answer_json(next(iter(answers))) if tick in model.queries and len(answers) == 1 else None})
    return rows


def successor_partitions(model, tick, atoms, capacity):
    """Every successor register assignment, modulo harmless renamings.

    An atom is (source register, report word, next belief, next configuration).
    Identical belief/configuration atoms can be merged without loss: choose one
    of their successful future strategies for both, removing states rather than
    adding them. Distinct atoms may also merge; their beliefs must be unioned.
    """
    same = defaultdict(list)
    for source, word, belief, config in atoms:
        same[(belief, config)].append((source, word))
    units = [(belief, config, tuple(keys)) for (belief, config), keys in
             sorted(same.items(), key=lambda item: (str(item[0][1]), repr(item[0][0])))]
    groups = []
    assignment = []
    seen = set()

    def generate(index):
        if index == len(units):
            # Several different unions can coincide. Coalesce equal final
            # unions, and give the resulting register states canonical names.
            signatures = [(tuple(sorted(states)), config) for config, states in groups]
            slots = tuple(sorted(set(signatures), key=lambda item: (str(item[1]), repr(item[0]))))
            if slots in seen:
                return
            seen.add(slots)
            ids = {signature: j for j, signature in enumerate(slots)}
            updates = {}
            for unit, group in zip(units, assignment):
                for key in unit[2]:
                    updates[key] = ids[signatures[group]]
            yield slots, updates
            return
        belief, config, _ = units[index]
        states = set(belief)
        # Try preserving a distinction first; this improves successful searches
        # without omitting any compressed assignment. Restricted-growth order
        # removes permutations of register names.
        if len(groups) < capacity and safe(model, tick, states):
            groups.append((config, states))
            assignment.append(len(groups) - 1)
            yield from generate(index + 1)
            assignment.pop()
            groups.pop()
        # Joining an old group enumerates every nontrivial memory compression.
        for j in range(len(groups)):
            old_config, old_states = groups[j]
            if old_config != config:
                continue
            combined = old_states | states
            if not safe(model, tick, combined):
                continue
            groups[j] = (config, combined)
            assignment.append(j)
            yield from generate(index + 1)
            assignment.pop()
            groups[j] = (old_config, old_states)

    yield from generate(0)


def decide(raw, capacity):
    if not isinstance(capacity, int) or capacity < 1:
        raise ValueError("capacity must be a positive integer")
    model, reachable = checked_model(raw)
    target_lower_bound = max(len({model.answer(s) for s in reachable[t]}) for t in model.queries)
    stats = {"configurations": 0, "action_assignments": 0, "successor_partitions": 0}
    result = {"format": "selection-tracking-register-v1",
              "name": raw.get("name", "unnamed"), "capacity": capacity,
              "bits": (capacity - 1).bit_length(), "public_clock": True,
              "retained_sensor_configuration": True, "persistent_output": True,
              "target_lower_bound": target_lower_bound, "statistics": stats}
    if capacity < target_lower_bound:
        result.update(feasible=False, reason="More distinct required answers than retained register states", layers=[])
        return result

    @lru_cache(None)
    def search(tick, slots):
        stats["configurations"] += 1
        if any(not safe(model, tick, belief) for belief, _ in slots):
            return None
        here = {"time": tick, "slots": slot_records(model, tick, slots), "actions": []}
        if tick == model.H:
            return (here,)
        legal = tuple(model.legal_modes(tick))
        if not legal:
            return None
        for actions in itertools.product(legal, repeat=len(slots)):
            stats["action_assignments"] += 1
            atoms = []
            for source, ((belief, config), action) in enumerate(zip(slots, actions)):
                following = model.config_after(config, action)
                for word, successor in model.branches(tick, belief, action["id"]).items():
                    atoms.append((source, word, successor, following))
            for next_slots, updates in successor_partitions(model, tick + 1, atoms, capacity):
                stats["successor_partitions"] += 1
                continuation = search(tick + 1, next_slots)
                if continuation is None:
                    continue
                rows = []
                for source, action in enumerate(actions):
                    changes = [{"observation": list(word), "register": target}
                               for (origin, word), target in sorted(updates.items()) if origin == source]
                    rows.append({"register": source, "mode": action["id"], "next": changes})
                here["actions"] = rows
                return (here,) + continuation
        return None

    layers = search(0, (((model.initial,), "unpositioned"),))
    result.update(feasible=layers is not None, layers=[] if layers is None else list(layers))
    result["reason"] = "Complete controller supplied" if layers is not None else "Exhaustive finite transducer search found no controller"
    if layers is not None:
        verify(raw, result)
    return result


def belief_upper_bound(raw):
    """Return an attainable width, or None if arbitrary memory cannot help."""
    model, _ = checked_model(raw)
    choices = {}

    @lru_cache(None)
    def winning(tick, belief, config):
        if not safe(model, tick, belief):
            return False
        if tick == model.H:
            choices[(tick, belief, config)] = ()
            return True
        for action in model.legal_modes(tick):
            next_config = model.config_after(config, action)
            children = tuple((tick + 1, successor, next_config)
                             for successor in model.branches(tick, belief, action["id"]).values())
            if children and all(winning(*child) for child in children):
                choices[(tick, belief, config)] = children
                return True
        return False

    initial = (0, (model.initial,), "unpositioned")
    if not winning(*initial):
        return None
    seen = set()
    pending = [initial]
    widths = defaultdict(int)
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        seen.add(node)
        widths[node[0]] += 1
        pending.extend(choices[node])
    return max(widths.values())


def minimum(raw, max_states=None):
    model, reachable = checked_model(raw)
    lower = max(len({model.answer(s) for s in reachable[t]}) for t in model.queries)
    upper = belief_upper_bound(raw)
    if upper is None:
        return {"format": "selection-tracking-minimum-register-v1",
                "minimum_states": None, "reason": "No arbitrary-memory policy is feasible", "controller": None}
    if max_states is not None and (not isinstance(max_states, int) or max_states < 1):
        raise ValueError("max_states must be a positive integer")
    limit = upper if max_states is None else min(upper, max_states)
    trials = []
    for capacity in range(lower, limit + 1):
        result = decide(raw, capacity)
        trials.append({"capacity": capacity, "feasible": result["feasible"], "statistics": result["statistics"]})
        if result["feasible"]:
            return {"format": "selection-tracking-minimum-register-v1",
                    "minimum_states": capacity, "minimum_bits": (capacity - 1).bit_length(),
                    "target_lower_bound": lower, "attainable_upper_bound": upper,
                    "controller": result, "trials": trials}
    return {"format": "selection-tracking-minimum-register-v1",
            "minimum_states": None, "reason": "No controller within the supplied state limit",
            "strict_lower_bound": limit, "target_lower_bound": lower,
            "attainable_upper_bound": upper, "controller": None, "trials": trials}


def verify(raw, certificate):
    """Independent forward plant/register check of a supplied controller.

    This uses next_edges and the mode's emission sets directly, not the search,
    partition enumerator, belief updater, or producer's Bellman solver.
    """
    if certificate.get("format") == "selection-tracking-minimum-register-v1":
        certificate = certificate.get("controller")
        if certificate is None:
            raise ValueError("No positive controller to verify")
    if certificate.get("feasible") is not True:
        raise ValueError("A negative search result has no controller; reproduce its exhaustive search")
    model, reachable = checked_model(raw)
    capacity = certificate["capacity"]
    if type(capacity) is not int or capacity < 1:
        raise ValueError("Invalid capacity")
    lower = max(len({model.answer(s) for s in reachable[t]}) for t in model.queries)
    for key, expected in {"format": "selection-tracking-register-v1", "name": raw.get("name", "unnamed"),
                          "public_clock": True, "retained_sensor_configuration": True, "persistent_output": True,
                          "bits": (capacity - 1).bit_length(), "target_lower_bound": lower}.items():
        if not same_json(certificate[key], expected):
            raise ValueError(f"Invalid controller contract field {key}")
    layers = certificate["layers"]
    if not isinstance(layers, list) or len(layers) != model.H + 1:
        raise ValueError("Wrong number of controller layers")
    physical = {0: {model.initial}}
    configs = {0: "unpositioned"}
    for tick, layer in enumerate(layers):
        if type(layer["time"]) is not int or layer["time"] != tick:
            raise ValueError("Incorrect public clock index")
        if not isinstance(layer["slots"], list) or any(type(row["register"]) is not int for row in layer["slots"]):
            raise ValueError("Invalid register slot")
        if not isinstance(layer["actions"], list) or any(type(row["register"]) is not int for row in layer["actions"]):
            raise ValueError("Invalid action register")
        declared = {row["register"]: row for row in layer["slots"]}
        if len(declared) != len(layer["slots"]) or set(declared) != set(physical):
            raise ValueError("Declared reachable register states disagree")
        for register, states in physical.items():
            if not 0 <= register < capacity:
                raise ValueError("Register bound exceeded")
            row = declared[register]
            actual_belief = [serialize_state(s) for s in sorted(states)]
            if not same_json(row["belief"], actual_belief) or row["config"] != configs[register]:
                raise ValueError("The listed register belief/configuration is incorrect")
            if tick in model.queries:
                answers = {model.answer(s) for s in states}
                if len(answers) != 1 or not same_json(row["answer"], answer_json(next(iter(answers)))):
                    raise ValueError("An output register conflates required answers")
            elif row["answer"] is not None:
                raise ValueError("A nonquery register claims a displayed answer")
        if tick == model.H:
            if layer["actions"]:
                raise ValueError("Terminal controller must not perform another action")
            break
        actions = {row["register"]: row for row in layer["actions"]}
        if len(actions) != len(layer["actions"]) or set(actions) != set(physical):
            raise ValueError("Missing or duplicate controller action")
        permitted = {mode["id"] for mode in model.legal_modes(tick)}
        next_physical = defaultdict(set)
        next_configs = {}
        for register, states in physical.items():
            row = actions[register]
            if row["mode"] not in permitted:
                raise ValueError("The controller uses an unavailable action")
            mode = model.modes[row["mode"]]
            if not isinstance(row["next"], list):
                raise ValueError("Updates must be a list")
            for change in row["next"]:
                word = change["observation"]
                if (not isinstance(word, list) or not all(isinstance(symbol, str) for symbol in word)
                        or type(change["register"]) is not int):
                    raise ValueError("An update requires an observation word and an integer register")
            updates = {tuple(change["observation"]): change["register"] for change in row["next"]}
            if len(updates) != len(row["next"]):
                raise ValueError("Two updates for one report")
            reports = defaultdict(set)
            for state in states:
                for edge, target in model.next_edges(state, tick):
                    for symbol in mode.get("emit", {}).get(edge["id"], mode.get("default", [None])):
                        reports[() if symbol is None else (symbol,)].add(target)
            if set(reports) != set(updates):
                raise ValueError("Updates do not equal the feasible reports")
            retained = model.config_after(configs[register], mode)
            for word, targets in reports.items():
                destination = updates[word]
                if not 0 <= destination < capacity:
                    raise ValueError("An update exceeds the register bound")
                if destination in next_configs and next_configs[destination] != retained:
                    raise ValueError("One register would have two retained sensor configurations")
                next_configs[destination] = retained
                next_physical[destination].update(targets)
        physical, configs = dict(next_physical), next_configs
    return {"verified": True, "capacity": capacity, "bits": (capacity - 1).bit_length(),
            "layers": len(layers), "clock_convention": "public tick, persistent output and sensor mode counted"}
