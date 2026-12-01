#!/usr/bin/env python3
"""Q65 JSON evidence producer. Python standard library only."""
import argparse
import copy
import json
from pathlib import Path

import mll_engine
import sharing_engine
import rewrite_engine

ADAPTERS = {"mll": mll_engine, "sharing": sharing_engine, "rewrite": rewrite_engine}


def synthesize_bundle(specification):
    if not isinstance(specification, dict) or specification.get("schema") != "q65-input-v1":
        raise ValueError("expected q65-input-v1 input bundle")
    inputs = specification.get("inputs")
    if not isinstance(inputs, list) or not inputs:
        raise ValueError("input bundle must have at least one input")
    names = set()
    records = []
    for entry in inputs:
        name = entry.get("name")
        if not isinstance(name, str) or not name or name in names:
            raise ValueError("input names must be nonempty and distinct")
        names.add(name)
        kind = entry.get("kind")
        if kind not in ADAPTERS:
            raise ValueError("unsupported world: " + str(kind))
        result = ADAPTERS[kind].synthesize(copy.deepcopy(entry["input"]))
        result["name"] = name
        records.append(result)
    return {"schema": "q65-v1", "records": records,
            "comparisons": copy.deepcopy(specification.get("comparisons", []))}


def demo_specification():
    entries = []
    for kind, module in ADAPTERS.items():
        for name, value in module.demo_inputs().items():
            entries.append({"name": name, "kind": kind, "input": value})
    entries.append({"name":"mll_reversed_cycle", "kind":"mll", "input": {
        "nodes":{"a":{"op":"atom","name":"A","pol":"+"},
                 "an":{"op":"atom","name":"A","pol":"-"}},
        "axioms":{"AX":["a","an"]}, "cuts":{"K":["an","a"]}, "conclusions":[]}})
    names = {entry["name"] for entry in entries}
    comparisons = []
    if {"sharing-shared", "sharing-copied"} <= names:
        comparisons.append({"left": "sharing-shared", "right": "sharing-copied",
                            "same_unfolding": True, "same_normal_form": True,
                            "isomorphic": False})
    if {"sharing-shared", "sharing-copy-beta"} <= names:
        comparisons.append({"left":"sharing-shared", "right":"sharing-copy-beta",
                            "same_unfolding":True, "same_normal_form":True, "isomorphic":True})
    return {"schema": "q65-input-v1", "inputs": entries, "comparisons": comparisons}


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
                    encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--demo", metavar="DIRECTORY", help="generate the training inputs and evidence")
    group.add_argument("--input", metavar="JSON", help="q65-input-v1 bundle, or {kind,input} record")
    parser.add_argument("--output", metavar="JSON", help="output file (stdout by default)")
    args = parser.parse_args()
    if args.demo:
        spec = demo_specification()
        write_json(Path(args.demo) / "inputs.json", spec)
        result = synthesize_bundle(spec)
        write_json(Path(args.demo) / "evidence.json", result)
        print(json.dumps({"records": len(result["records"]), "directory": args.demo}))
        return
    specification = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if specification.get("schema") == "q65-input-v1":
        result = synthesize_bundle(specification)
    else:
        kind = specification.get("kind")
        if kind not in ADAPTERS:
            raise ValueError("unknown kind")
        result = ADAPTERS[kind].synthesize(specification["input"])
        if "name" in specification:
            result["name"] = specification["name"]
    if args.output:
        write_json(args.output, result)
    else:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
