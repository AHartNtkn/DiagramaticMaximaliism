#!/usr/bin/env python3
"""Produce/check exact continuation evidence for an actual supplied transcript.

The transcript is a JSON list of {time, mode, observation: [symbols]} records.
It starts at time zero, uses consecutive permitted observation intervals, and
may stop before the horizon. Missing an answer deadline is reported as loss of
exact tracking; tracing continues so the remaining uncertainty is visible.

Production uses producer.Model. Checking never imports the producer: it uses
the independent checker's raw-input semantics and enumerates full source paths.
All reported histories are compatible witnesses, not claims about which hidden
motion physically occurred. Python 3.10+, standard library only.
"""
from __future__ import annotations


from checker import Checker, InvalidCertificate, natural, require, same_json


MEANING = ("Each listed history is a legal source path and noise assignment compatible "
           "with the supplied transcript. When several remain, the evidence does not "
           "identify which hidden motion physically occurred.")


def state_row(state):
    return [state[0], list(state[1]), state[2]]


def answers_for(states):
    return sorted({(state[0], state[1]) for state in states})


def answer_rows(states):
    return [[vertex, list(tag)] for vertex, tag in answers_for(states)]


def checkpoint(tick, states, queries, path_noise_count):
    states = sorted(states)
    answers = answer_rows(states)
    return {"time": tick, "required": tick in queries,
            "status": "unique" if len(answers) == 1 else "ambiguous",
            "belief": [state_row(state) for state in states], "answers": answers,
            "compatible_path_noise_count": path_noise_count}


def validate_transcript_item(item, tick, modes):
    require(isinstance(item, dict) and set(item) == {"time", "mode", "observation"},
            "each transcript record requires time, mode and observation")
    require(type(item["time"]) is int and item["time"] == tick,
            "transcript intervals must be consecutive, beginning at time zero")
    require(isinstance(item["mode"], str) and item["mode"] in modes,
            "transcript names an unknown mode")
    word = item["observation"]
    require(isinstance(word, list) and all(isinstance(symbol, str) for symbol in word),
            "a reported observation word must be a list of strings")
    return item["mode"], tuple(word)


def produce(raw, transcript):
    from producer import Model

    model = Model(raw)
    require(isinstance(transcript, list), "transcript must be a JSON list")
    initial = model.initial
    histories = {initial: {"edges": [], "noise": [], "modes": []}}
    counts = {initial: 1}
    states = [{"id": 0, "time": 0, "state": state_row(initial)}]
    state_ids = {(0, initial): 0}
    arcs = []
    tick, previous, cost = 0, "unpositioned", 0
    checkpoints = [checkpoint(0, histories, model.queries, 1)]
    for item in transcript:
        mode_name, word = validate_transcript_item(item, tick, model.modes)
        legal = {mode["id"] for mode in model.legal_modes(tick)}
        require(mode_name in legal, "transcript uses an unavailable interval or skips an answer deadline")
        mode = model.modes[mode_name]
        end = tick + mode["span"]
        following, new_counts = {}, {}
        for state, witness in sorted(histories.items()):
            for target, observed, path, noise in model.runs(tick, state, mode_name):
                if observed != word:
                    continue
                key = (end, target)
                if key not in state_ids:
                    state_ids[key] = len(states)
                    states.append({"id": state_ids[key], "time": end, "state": state_row(target)})
                arcs.append({"source": state_ids[(tick, state)], "target": state_ids[key],
                             "mode": mode_name, "edges": list(path), "noise": list(noise),
                             "observation": list(word)})
                if target not in following:
                    following[target] = {"edges": witness["edges"] + list(path),
                                         "noise": witness["noise"] + list(noise),
                                         "modes": witness["modes"] + [mode_name]}
                new_counts[target] = new_counts.get(target, 0) + counts[state]
        require(bool(following), f"reported observation is impossible at time {tick}")
        cost += model.action_cost(previous, mode)
        previous = model.config_after(previous, mode)
        tick, histories, counts = end, following, new_counts
        checkpoints.append(checkpoint(tick, histories, model.queries, sum(counts.values())))
    alternatives, seen_answers = [], set()
    for state, witness in sorted(histories.items()):
        answer = model.answer(state)
        if answer not in seen_answers:
            alternatives.append({"state": state_row(state), **witness})
            seen_answers.add(answer)
    failed = [point["time"] for point in checkpoints
              if point["required"] and point["status"] == "ambiguous"]
    return {"format": "selection-tracking-transcript-v1", "name": raw.get("name", "unnamed"),
            "meaning": MEANING, "transcript": transcript, "end_time": tick,
            "configuration": previous, "observation_cost": cost,
            "status": "unique" if len(alternatives) == 1 else "ambiguous",
            "required_checkpoints_exact": not failed,
            "first_unresolved_required_time": failed[0] if failed else None,
            "compatible_path_noise_count": sum(counts.values()),
            "belief": [state_row(state) for state in sorted(histories)],
            "answers": answer_rows(histories), "alternatives": alternatives,
            "checkpoints": checkpoints, "source_dag": {"states": states, "arcs": arcs}}


class TraceSemantics(Checker):
    """Use only the checker's independent raw-input validation and semantics."""

    def __init__(self, raw):
        self.raw = raw
        self.validate_input()


def check(raw, transcript, report):
    semantics = TraceSemantics(raw)
    require(isinstance(transcript, list), "transcript must be a JSON list")
    require(isinstance(report, dict) and report["format"] == "selection-tracking-transcript-v1",
            "unknown transcript report format")
    require(report["name"] == raw.get("name", "unnamed"), "input/report name mismatch")
    require(same_json(report["transcript"], transcript), "report substitutes a different transcript")
    require(report["meaning"] == MEANING, "report does not state the scope of its source witnesses")
    # Each tuple denotes a full legal prefix, not just an endpoint. Expanding
    # these tuples provides an independent exhaustive check of DAG completeness.
    paths = {(semantics.initial, (), (), ())}
    expected_states = {(0, semantics.initial)}
    expected_arcs = set()
    tick, previous, cost = 0, "unpositioned", 0
    expected_checkpoints = [checkpoint(0, [semantics.initial], semantics.queries, 1)]
    for item in transcript:
        mode_name, word = validate_transcript_item(item, tick, semantics.modes)
        mode = semantics.modes[mode_name]
        require(semantics.permitted(mode, tick), "transcript uses an unavailable interval or skips a deadline")
        end = tick + mode["span"]
        following = set()
        for state, edge_prefix, noise_prefix, mode_prefix in paths:
            for target, path, noise, observed in semantics.interval_source_paths(tick, state, mode_name):
                if observed != word:
                    continue
                following.add((target, edge_prefix + path, noise_prefix + noise,
                               mode_prefix + (mode_name,)))
                expected_states.add((end, target))
                expected_arcs.add((tick, state, end, target, mode_name, path, noise, word))
        require(bool(following), f"transcript has no compatible source history at time {tick}")
        previous, immediate = semantics.configuration_and_cost(previous, mode)
        cost += immediate
        tick, paths = end, following
        belief = {entry[0] for entry in paths}
        expected_checkpoints.append(checkpoint(tick, belief, semantics.queries, len(paths)))
    require(same_json(report["checkpoints"], expected_checkpoints),
            "a checkpoint omits uncertainty, source histories, or an answer deadline")
    belief = tuple(sorted({entry[0] for entry in paths}))
    require(semantics.decode_belief(report["belief"]) == belief, "wrong final belief")
    require(same_json(report["answers"], answer_rows(belief)), "wrong final answer set")
    require(type(report["end_time"]) is int and report["end_time"] == tick, "wrong final time")
    require(report["configuration"] == previous, "wrong retained sensor configuration")
    require(type(report["observation_cost"]) is int and report["observation_cost"] == cost,
            "wrong accumulated reading/retargeting cost")
    require(type(report["compatible_path_noise_count"]) is int
            and report["compatible_path_noise_count"] == len(paths),
            "wrong compatible path/noise count")
    failed = [point["time"] for point in expected_checkpoints
              if point["required"] and point["status"] == "ambiguous"]
    require(type(report["required_checkpoints_exact"]) is bool
            and report["required_checkpoints_exact"] == (not failed),
            "report conceals a failed required checkpoint")
    require(same_json(report["first_unresolved_required_time"], (failed[0] if failed else None)),
            "wrong first failed answer deadline")
    alternatives = report["alternatives"]
    require(isinstance(alternatives, list) and bool(alternatives), "no alternative source witnesses")
    seen = set()
    for witness in alternatives:
        state = semantics.decode_state(witness["state"])
        require(all(isinstance(witness[field], list) for field in ("edges", "noise", "modes")),
                "witness fields must be lists")
        encoded = (state, tuple(witness["edges"]), tuple(witness["noise"]), tuple(witness["modes"]))
        require(encoded in paths, "alternative witness is not a compatible legal source history")
        answer = semantics.answer(state)
        require(answer not in seen, "two alternative witnesses repeat one answer")
        seen.add(answer)
    require(seen == set(answers_for(belief)), "alternative witnesses omit a possible answer")
    require(report["status"] == ("unique" if len(seen) == 1 else "ambiguous"), "wrong final status")
    dag = report["source_dag"]
    require(isinstance(dag, dict) and isinstance(dag["states"], list)
            and isinstance(dag["arcs"], list), "malformed predecessor DAG")
    indexed, state_keys = {}, set()
    for record in dag["states"]:
        identity, time = record["id"], record["time"]
        natural(identity, "DAG state ID")
        natural(time, "DAG state time")
        require(identity not in indexed, "duplicate DAG state ID")
        key = (time, semantics.decode_state(record["state"]))
        require(key not in state_keys, "duplicate DAG state/time pair")
        indexed[identity] = key
        state_keys.add(key)
    require(state_keys == expected_states, "predecessor DAG omits or invents a time/state pair")
    arcs = set()
    for record in dag["arcs"]:
        source, target = record["source"], record["target"]
        require(type(source) is int and type(target) is int
                and source in indexed and target in indexed, "DAG arc names an unknown endpoint")
        start_time, start_state = indexed[source]
        end_time, end_state = indexed[target]
        require(isinstance(record["mode"], str), "DAG arc has an invalid mode")
        require(all(isinstance(record[field], list) for field in ("edges", "noise", "observation")),
                "DAG arc words must be lists")
        encoded = (start_time, start_state, end_time, end_state, record["mode"],
                   tuple(record["edges"]), tuple(record["noise"]), tuple(record["observation"]))
        require(encoded not in arcs, "duplicate predecessor arc")
        arcs.add(encoded)
    require(arcs == expected_arcs, "predecessor DAG omits or invents a compatible source path/noise assignment")
    return {"valid": True, "end_time": tick, "status": report["status"],
            "required_checkpoints_exact": not failed,
            "first_unresolved_required_time": failed[0] if failed else None,
            "compatible_path_noise_count": len(paths), "distinct_answers": len(seen),
            "verified_dag_arcs": len(arcs)}
