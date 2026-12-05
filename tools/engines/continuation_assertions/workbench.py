"""Compile, inspect and check the observable effects of native continuations."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from continuations import DerivedReading, FiniteModel, derive, verify
from native import graph_model, label_action, label_state, queue_model


def load_source(source):
    kind = source["kind"]
    if kind == "forest":
        if source["insertion"] not in {"distinct", "idempotent"}:
            raise ValueError("Choose distinct or idempotent edge insertion")
        if type(source["preserve_degrees"]) is not bool:
            raise ValueError("preserve_degrees must be a Boolean")
        model = graph_model(source["vertices"], source["preserve_degrees"],
                            source["insertion"] == "idempotent")
        return model, [label_state(s, "graph") for s in model.states], [
            label_action(a, "graph") for a in model.alphabet]
    if kind == "words":
        if source["removal"] not in {"head", "first-matching"}:
            raise ValueError("Choose head or first-matching removal")
        model = queue_model(source["alphabet"], source["bound"],
                            source["removal"] == "first-matching")
        return model, [label_state(s, "queue") for s in model.states], list(model.alphabet)
    if kind != "table":
        raise ValueError("Choose forest, words or table")
    states, actions = source["states"], source["actions"]
    if not all(isinstance(name, str) for name in states + actions + source["observations"]):
        raise ValueError("Table state, action and observation names must be strings")
    index = {name: i for i, name in enumerate(states)}
    model = FiniteModel(tuple(states), tuple(actions),
                        tuple(tuple(index[x] for x in row) for row in source["transitions"]),
                        tuple(source["observations"]))
    model.validate()
    return model, states, actions


def native_data(model, states, actions):
    return {"states": states, "actions": actions, "observations": model.observation,
            "transitions": model.transition}


def build(source):
    model, states, actions = load_source(source)
    reading = derive(model)
    proof = asdict(reading)
    proof["separators"] = [[left, right, word] for (left, right), word in reading.separators.items()]
    return json.loads(json.dumps({"native": native_data(model, states, actions), "reading": proof,
                                  "checks": verify(model, reading)}))


def check(source, report):
    model, states, actions = load_source(source)
    if report["native"] != json.loads(json.dumps(native_data(model, states, actions))):
        raise ValueError("Native actions, states or readings disagree with the source")
    p = report["reading"]
    separators = {(l, r): tuple(w) for l, r, w in p["separators"]}
    if len(separators) != len(p["separators"]):
        raise ValueError("A pair occurs twice")
    observations = tuple(model.observation[group[0]] for group in p["classes"])
    if json.loads(json.dumps(observations)) != p["observation"]:
        raise ValueError("A displayed observation has the wrong value")
    if p["initial_class_count"] != len(set(model.observation)):
        raise ValueError("Incorrect initial observation count")
    reading = DerivedReading(tuple(p["class_of"]), tuple(map(tuple, p["classes"])),
                             tuple(map(tuple, p["quotient"])), observations, separators,
                             p["proper_refinements"], p["initial_class_count"])
    if report["checks"] != verify(model, reading):
        raise ValueError("The stated counts disagree with the mathematical checks")


def trace(report, start, actions):
    native, reading = report["native"], report["reading"]
    initial = native["states"].index(start)
    obs = native["observations"]
    possible = {i for i, value in enumerate(obs) if value == obs[initial]}
    state = initial
    path = [start]
    for action in actions:
        column = native["actions"].index(action)
        state = native["transitions"][state][column]
        possible = {native["transitions"][i][column] for i in possible}
        path.append(native["states"][state])
    return {"path": path, "new_observation": obs[state],
            "old_possible_observations": [json.loads(x) for x in sorted(
                {json.dumps(obs[i]) for i in possible})],
            "final_class": reading["class_of"][state]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="mode", required=True)
    for mode in ("build", "check", "read"):
        cmd = sub.add_parser(mode)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("report", type=Path)
        if mode == "build":
            cmd.add_argument("--html", type=Path)
        if mode == "read":
            cmd.add_argument("query", type=Path)
    args = p.parse_args()
    try:
        source = json.loads(args.source.read_text())
        report = build(source) if args.mode == "build" else json.loads(args.report.read_text())
        check(source, report)
        if args.mode == "build":
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                template = Path(__file__).with_name("reader.html").read_text()
                encoded = json.dumps(report).replace("<", "\\u003c")
                args.html.write_text(template.replace("MODEL_DATA", encoded))
        elif args.mode == "read":
            query = json.loads(args.query.read_text())
            print(json.dumps(trace(report, query["start"], query["actions"]), indent=2))
            return
        print(f"{report['checks']['old_classes']} old readings, "
              f"{report['checks']['derived_classes']} continuation classes")
    except (AssertionError, IndexError, KeyError, TypeError, ValueError, OSError) as exc:
        p.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
