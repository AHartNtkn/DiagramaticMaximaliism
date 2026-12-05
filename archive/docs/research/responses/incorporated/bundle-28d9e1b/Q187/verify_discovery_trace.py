#!/usr/bin/env python3
"""Independently certify the discovery trace emitted by discover.py.

The original engine is left unchanged so that its use in the blind trial remains
frozen. This supplement reconstructs every canonical refinement partition from
the native tables. It checks complete consecutive stages, every newly separated
representative pair, inherited experiment dependencies, and the final quotient
and its distinguishing words. No construction counter or timing is certified.

The native-table parser and partition reconstruction below do not call the
engine. The CLI additionally invokes the engine's existing semantic/congruence
verifier before applying this supplement. audit_trace(native, result) itself
checks only the refinement and its connection to the final quotient witnesses.

Usage:
    python verify_discovery_trace.py NATIVE.json CERTIFICATE.json
    python verify_discovery_trace.py --self-test
"""
from __future__ import annotations

import argparse
from copy import deepcopy
import importlib.util
from itertools import combinations
import json
from pathlib import Path
import random
import sys
from typing import Any


class TraceCertificateError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if not condition:
        raise TraceCertificateError(message)


def same(left: Any, right: Any) -> bool:
    """Compare JSON values without identifying Boolean and integer labels."""
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same(left[k], right[k]) for k in left)
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(same(x, y) for x, y in zip(left, right))
    return left == right


def label(value: Any) -> tuple[str, Any]:
    if value is None:
        return ("null", "")
    if type(value) is bool:
        return ("bool", value)
    if type(value) is int:
        return ("int", value)
    if type(value) is str:
        return ("str", value)
    raise TraceCertificateError("Observation labels must be strings, integers, Booleans or null")


def parse_native(native: Any):
    require(type(native) is dict and set(native) == {"states", "actions", "observations"},
            "Native input must have exactly states, actions and observations")
    states = native["states"]
    require(type(states) is list and bool(states) and all(type(s) is str for s in states),
            "Native states must be a nonempty list of string IDs")
    require(len(set(states)) == len(states), "Native state IDs must be distinct")
    index = {s: i for i, s in enumerate(states)}
    actions, observations = {}, {}
    for field in ("actions", "observations"):
        raw = native[field]
        require(type(raw) is dict and all(type(name) is str for name in raw),
                "Native column names must be strings")
        for name in sorted(raw):
            values = raw[name]
            require(type(values) is list and len(values) == len(states),
                    "Native column has the wrong length: " + name)
            if field == "actions":
                require(all(type(s) is str and s in index for s in values),
                        "Native action names an unknown target state")
                actions[name] = tuple(index[s] for s in values)
            else:
                for value in values:
                    label(value)
                observations[name] = tuple(values)
    return tuple(states), actions, observations


def partition(signatures) -> tuple[int, ...]:
    """Number classes by the first native state with each exact signature."""
    ids = {}
    answer = []
    for signature in signatures:
        if signature not in ids:
            ids[signature] = len(ids)
        answer.append(ids[signature])
    return tuple(answer)


def blocks(part: tuple[int, ...]) -> list[list[int]]:
    answer = [[] for _ in range(1 + max(part))]
    for state, unit in enumerate(part):
        answer[unit].append(state)
    return answer


def pair(x: int, y: int) -> tuple[int, int]:
    return (x, y) if x < y else (y, x)


def endpoint(state: int, word, actions) -> int:
    for action in word:
        state = actions[action][state]
    return state


def valid_word(word: Any, actions) -> bool:
    return type(word) is list and all(type(a) is str and a in actions for a in word)


def audit_trace(native: Any, result: Any) -> dict[str, Any]:
    """Raise TraceCertificateError unless the complete refinement trace is valid.

    Initial observation-separated classes admit every empty-word reading that
    separates them: the engine's trace does not record a selected initial field.
    After a recorded split, only its recorded word/reading and their inherited
    copies count as available witnesses. A valid but unrecorded longer word is
    therefore insufficient evidence for a claimed prior dependency.
    """
    states, actions, observations = parse_native(native)
    n = len(states)
    require(type(result) is dict, "Discovery result must be a dictionary")
    require(same(result.get("native"), native), "Trace concerns another native model")
    trace = result.get("refinement")
    require(type(trace) is dict, "Missing refinement trace")
    require(same(trace.get("initial_experiment"), []), "Initial experiment is not the empty word")
    stages = trace.get("rounds")
    require(type(stages) is list, "Refinement rounds must be a list")

    current = partition(tuple(label(values[s]) for values in observations.values())
                        for s in range(n))
    current_blocks = blocks(current)
    require(same(trace.get("initial_blocks"), len(current_blocks)), "Incorrect initial block count")
    representatives = [b[0] for b in current_blocks]
    available = {}
    for i, j in combinations(range(len(current_blocks)), 2):
        x, y = representatives[i], representatives[j]
        available[(i, j)] = frozenset(
            ((), name) for name, values in observations.items()
            if label(values[x]) != label(values[y]))
        require(bool(available[(i, j)]), "Initial classes have no separating observation")

    stage_index = 0
    dependency_count = 0
    while True:
        successor = partition((current[s],) + tuple(current[col[s]] for col in actions.values())
                              for s in range(n))
        if successor == current:
            break
        require(stage_index < len(stages), "Trace omits a strict refinement stage")
        stage = stages[stage_index]
        require(type(stage) is dict, "Refinement stage must be a dictionary")
        next_blocks = blocks(successor)
        next_representatives = [b[0] for b in next_blocks]
        require(same(stage.get("round"), stage_index + 1), "Refinement stages are not consecutive")
        require(same(stage.get("before_blocks"), len(current_blocks)), "Incorrect pre-stage block count")
        require(same(stage.get("after_blocks"), len(next_blocks)), "Incorrect post-stage block count")

        recorded = stage.get("new_distinctions")
        require(type(recorded) is list, "Stage distinctions must be a list")
        by_pair = {}
        for witness in recorded:
            require(type(witness) is dict, "Split witness must be a dictionary")
            ids = witness.get("new_classes")
            require(type(ids) is list and len(ids) == 2
                    and all(type(i) is int for i in ids)
                    and 0 <= ids[0] < ids[1] < len(next_blocks),
                    "Split has invalid new class IDs")
            key = tuple(ids)
            require(key not in by_pair, "Stage repeats a newly separated pair")
            by_pair[key] = witness
        newly_separated = {
            (i, j) for i, j in combinations(range(len(next_blocks)), 2)
            if current[next_representatives[i]] == current[next_representatives[j]]}
        require(set(by_pair) == newly_separated,
                "Stage does not record exactly every newly separated representative pair")

        next_available = {}
        for i, j in combinations(range(len(next_blocks)), 2):
            x, y = next_representatives[i], next_representatives[j]
            old_x, old_y = current[x], current[y]
            if old_x != old_y:
                next_available[(i, j)] = available[pair(old_x, old_y)]
                continue

            witness = by_pair[(i, j)]
            require(same(witness.get("states"), [states[x], states[y]]),
                    "Split does not use the canonical new-class representatives")
            require(same(witness.get("old_class"), old_x), "Split names the wrong prior class")
            action = witness.get("first_action")
            require(type(action) is str and action in actions, "Split has an unknown first action")
            tail, word = witness.get("prior_word"), witness.get("word")
            require(valid_word(tail, actions) and valid_word(word, actions), "Split has an invalid native word")
            require(same(word, [action] + tail), "Split word is not its recorded composition")
            reading = witness.get("reading")
            require(type(reading) is str and reading in observations, "Split has an unknown observation field")
            x1, y1 = actions[action][x], actions[action][y]
            require(same(witness.get("successor_states"), [states[x1], states[y1]]),
                    "Split has incorrect successor state IDs")
            prior_classes = [current[x1], current[y1]]
            require(same(witness.get("prior_classes"), prior_classes), "Split has incorrect prior class IDs")
            require(prior_classes[0] != prior_classes[1], "First action does not separate the prior classes")
            prior_pair = pair(*prior_classes)
            require((tuple(tail), reading) in available[prior_pair],
                    "Split cites a word/reading not established for its prior class pair")
            values = observations[reading]
            end_x, end_y = endpoint(x, word, actions), endpoint(y, word, actions)
            require(label(values[end_x]) != label(values[end_y]),
                    "Recorded split word does not produce distinct native outcomes")
            # A new-class signature fixes the old class of every action image.
            # Hence a prefix of a previously class-constant word is constant
            # on this new class. This establishes the induction for inheritance.
            next_available[(i, j)] = frozenset({(tuple(word), reading)})
            dependency_count += 1

        current, current_blocks = successor, next_blocks
        available = next_available
        stage_index += 1

    require(stage_index == len(stages), "Trace adds stages after refinement is stable")
    require(same(trace.get("stable_blocks"), len(current_blocks)), "Incorrect stable block count")
    q = result.get("quotient")
    require(type(q) is dict, "Missing final quotient")
    expected_source = {s: current[i] for i, s in enumerate(states)}
    require(same(q.get("source_to_unit"), expected_source), "Final quotient differs from the traced stable partition")
    require(same(q.get("classes"), [[states[i] for i in b] for b in current_blocks]),
            "Final native classes differ from the traced partition")
    representatives = [b[0] for b in current_blocks]
    require(same(q.get("representatives"), [states[i] for i in representatives]),
            "Final representatives differ from the traced partition")

    final_witnesses = q.get("distinguishers")
    require(type(final_witnesses) is list, "Missing final distinguishing words")
    seen = set()
    for witness in final_witnesses:
        require(type(witness) is dict, "Final witness must be a dictionary")
        ids = witness.get("units")
        require(type(ids) is list and len(ids) == 2 and all(type(i) is int for i in ids)
                and 0 <= ids[0] < ids[1] < len(current_blocks), "Final witness has invalid unit IDs")
        key = tuple(ids)
        require(key not in seen, "Final witness repeats a pair")
        seen.add(key)
        word, reading = witness.get("word"), witness.get("reading")
        require(valid_word(word, actions) and type(reading) is str and reading in observations,
                "Final witness has an invalid experiment")
        require((tuple(word), reading) in available[key],
                "Final witness was not established by the recorded dependencies")
        outcomes = [observations[reading][endpoint(representatives[i], word, actions)] for i in ids]
        require(same(witness.get("values"), outcomes)
                and label(outcomes[0]) != label(outcomes[1]), "Final witness has incorrect native outcomes")
    require(seen == set(available), "Final witnesses do not cover every distinct final class pair")
    return {"status": "passed", "native_states": n,
            "initial_blocks": trace["initial_blocks"], "strict_refinement_rounds": stage_index,
            "recorded_split_dependencies": dependency_count,
            "stable_blocks": len(current_blocks), "final_pair_witnesses": len(seen),
            "scope": "Complete refinement trace, dependency provenance and final quotient witnesses; counters and timings are not certified."}


def load_engine():
    path = Path(__file__).with_name("discover.py")
    spec = importlib.util.spec_from_file_location("q187_frozen_discovery_engine", path)
    if spec is None or spec.loader is None:
        raise TraceCertificateError("Cannot load the frozen discovery engine")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def self_test() -> dict[str, Any]:
    engine = load_engine()
    chain = {"states": ["s0", "s1", "s2", "s3", "s4"],
             "actions": {"a": ["s1", "s2", "s3", "s4", "s4"]},
             "observations": {"o": [0, 0, 0, 0, 1]}}
    fixtures = [
        {"states": ["only"], "actions": {}, "observations": {}},
        {"states": ["s0", "s1"], "actions": {"a": ["s1", "s0"]}, "observations": {}},
        {"states": ["s0", "s1", "s2", "s3"], "actions": {},
         "observations": {"o": [False, 0, None, "0"]}},
        {"states": ["s0", "s1"], "actions": {"a": ["s1", "s0"]},
         "observations": {"o": [0, 1], "p": ["x", "y"]}},
        chain,
        {"states": ["s0", "s1", "s2", "s3"],
         "actions": {"a": ["s2", "s3", "s0", "s1"], "b": ["s1", "s0", "s3", "s2"]},
         "observations": {"o": [True, False, False, False]}}]
    rng = random.Random(1870201)
    for _ in range(24):
        n = rng.randrange(1, 7)
        states = ["s" + str(i) for i in range(n)]
        fixtures.append({"states": states,
                         "actions": {"a" + str(i): [rng.choice(states) for _ in states]
                                     for i in range(rng.randrange(4))},
                         "observations": {"o" + str(i): [rng.choice([None, False, True, -1, 0, 1, "x"])
                                                          for _ in states]
                                          for i in range(rng.randrange(3))}})
    for native in fixtures:
        audit_trace(native, engine.derive(native))

    original = engine.derive(chain)
    mutations = []

    def add(name, change):
        altered = deepcopy(original)
        change(altered)
        mutations.append((name, altered))

    add("missing_trace", lambda r: r.pop("refinement"))
    add("nonempty_initial_experiment", lambda r: r["refinement"].update(initial_experiment=["a"]))
    add("wrong_initial_count", lambda r: r["refinement"].update(initial_blocks=99))
    add("wrong_stable_count", lambda r: r["refinement"].update(stable_blocks=99))
    add("omitted_strict_stage", lambda r: r["refinement"]["rounds"].pop())
    add("extra_stage", lambda r: r["refinement"]["rounds"].append(deepcopy(r["refinement"]["rounds"][-1])))
    add("nonconsecutive_stage", lambda r: r["refinement"]["rounds"][0].update(round=2))
    add("wrong_before_count", lambda r: r["refinement"]["rounds"][0].update(before_blocks=99))
    add("wrong_after_count", lambda r: r["refinement"]["rounds"][0].update(after_blocks=99))
    add("missing_split_pair", lambda r: r["refinement"]["rounds"][0]["new_distinctions"].pop())
    add("duplicate_split_pair", lambda r: r["refinement"]["rounds"][0]["new_distinctions"].append(
        deepcopy(r["refinement"]["rounds"][0]["new_distinctions"][0])))
    add("wrong_old_class", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(old_class=99))
    add("wrong_new_classes", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(new_classes=[0, 0]))
    add("wrong_representatives", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0]["states"].reverse())
    add("unknown_first_action", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(first_action="unknown"))
    add("wrong_successors", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0]["successor_states"].reverse())
    add("wrong_prior_classes", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(prior_classes=[0, 0]))
    add("wrong_word_composition", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(word=[]))
    add("unknown_reading", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(reading="unknown"))
    add("unestablished_prior_word", lambda r: r["refinement"]["rounds"][0]["new_distinctions"][0].update(
        prior_word=["a"], word=["a", "a"]))
    add("wrong_final_partition", lambda r: r["quotient"]["source_to_unit"].update(s0=1))
    add("missing_final_witness", lambda r: r["quotient"]["distinguishers"].pop())
    add("wrong_final_outcomes", lambda r: r["quotient"]["distinguishers"][0].update(values=[99, 99]))

    def unestablished_final_word(result):
        witness = next(w for w in result["quotient"]["distinguishers"] if w["units"] == [0, 4])
        witness.update(word=["a"], values=[0, 1])

    add("unestablished_final_word", unestablished_final_word)
    add("boolean_unit_id", lambda r: r["quotient"]["distinguishers"][0].update(units=[False, True]))
    rejected = []
    for name, altered in mutations:
        try:
            audit_trace(chain, altered)
        except TraceCertificateError:
            rejected.append(name)
        else:
            raise TraceCertificateError("Trace mutation was accepted: " + name)

    # These mutations remain semantically valid in the original verifier. Their
    # rejection here specifically tests the additional provenance obligation.
    provenance_only = {"missing_trace", "unestablished_prior_word", "unestablished_final_word"}
    for name, altered in mutations:
        if name in provenance_only:
            engine.verify(chain, altered)
    return {"status": "passed", "seed": 1870201, "valid_models": len(fixtures),
            "trace_mutation_rejections": len(rejected), "rejected_mutations": rejected,
            "original_verifier_accepts_provenance_controls": sorted(provenance_only)}


def load_json(path: Path) -> Any:
    def unique_fields(entries):
        answer = {}
        for key, value in entries:
            require(key not in answer, "Duplicate JSON field: " + key)
            answer[key] = value
        return answer

    def reject_constant(value):
        raise TraceCertificateError("Nonfinite JSON constant: " + value)

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields,
                      parse_constant=reject_constant)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("native", nargs="?", type=Path)
    parser.add_argument("certificate", nargs="?", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        if args.native or args.certificate:
            parser.error("--self-test takes no paths")
        output = self_test()
    else:
        if args.native is None or args.certificate is None:
            parser.error("provide NATIVE.json CERTIFICATE.json or --self-test")
        try:
            native, result = load_json(args.native), load_json(args.certificate)
            load_engine().verify(native, result)
            output = audit_trace(native, result)
            output["core_semantic_and_congruence_certificate"] = "passed by discover.verify"
        except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
            print("error: " + str(error), file=sys.stderr)
            return 2
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
