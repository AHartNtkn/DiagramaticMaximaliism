#!/usr/bin/env python3
"""Native finite sources; no actions, affine charts, or verdicts in the inputs."""
from __future__ import annotations

import argparse
import copy
import itertools
import json
from pathlib import Path


def pair(scored=False, identity_frame=False):
    result = {"name": "scored_pair" if scored else "unordered_pair",
              "tokens": ["amber", "birch"], "relations": {}, "scores": {},
              "witness": {"variables": ["mark"], "formula": True},
              "compatibility": {"mode": "identity_frame" if identity_frame else "all_renamings"}}
    if scored:
        result["scores"] = {"value": {"amber": "7/3", "birch": "2/3"}}
    if identity_frame:
        result["name"] += "_with_label_frame"
    return result


def colored_pairs():
    return {"name": "two_colored_pairs", "tokens": ["a", "b", "c", "d"],
            "relations": {"Left": {"arity": 1, "tuples": [["a"], ["b"]]},
                          "Right": {"arity": 1, "tuples": [["c"], ["d"]]}},
            "scores": {}, "witness": {"variables": ["mark"], "formula": True},
            "compatibility": {"mode": "all_renamings"}}


def single_edge_graph():
    """The two comparison classes must be derived from a binary relation."""
    return {"name": "single_edge_graph", "tokens": ["a", "b", "c", "d"],
            "relations": {"Edge": {"arity": 2, "tuples": [["a", "b"], ["b", "a"]]}},
            "scores": {}, "witness": {"variables": ["mark"], "formula": True},
            "compatibility": {"mode": "all_renamings"}}


def dependent_stage(prescribed=None):
    first = {"rel": ["Tag", "first"]}
    if prescribed is not None:
        if prescribed not in ("LeftTag", "RightTag"):
            raise ValueError("Unknown prescribed tag")
        first = {"and": [first, {"rel": [prescribed, "first"]}]}
    return {"name": "dependent_stage_" + (prescribed or "free"),
            "tokens": ["left-tag", "right-tag", "a", "b", "c", "d"],
            "relations": {
                "Tag": {"arity": 1, "tuples": [["left-tag"], ["right-tag"]]},
                "LeftTag": {"arity": 1, "tuples": [["left-tag"]]},
                "RightTag": {"arity": 1, "tuples": [["right-tag"]]},
                "Member": {"arity": 2, "tuples": [["left-tag", "a"], ["left-tag", "b"],
                                                   ["right-tag", "c"], ["right-tag", "d"]]},
                "DistinguishedC": {"arity": 1, "tuples": [["c"]]},
                "DistinguishedD": {"arity": 1, "tuples": [["d"]]},
            }, "scores": {},
            "witness": {"variables": ["first", "second"],
                        "stages": [first, {"rel": ["Member", "first", "second"]}]},
            "compatibility": {"mode": "all_renamings"}}


def affine_space(dimension=2, marked_origin=False):
    if type(dimension) is not int or dimension < 1:
        raise ValueError("Dimension must be a positive integer")
    points = list(itertools.product((0, 1), repeat=dimension))
    names = {p: "point-" + "".join(map(str, p)) for p in points}
    tuples = []
    for a, b, c in itertools.product(points, repeat=3):
        d = tuple(x ^ y ^ z for x, y, z in zip(a, b, c))
        tuples.append([names[a], names[b], names[c], names[d]])
    relations = {"Parallelogram": {"arity": 4, "tuples": tuples}}
    if marked_origin:
        relations["Origin"] = {"arity": 1, "tuples": [[names[(0,)*dimension]]]}
    return {"name": f"affine_space_{dimension}" + ("_origin" if marked_origin else ""),
            "tokens": [names[p] for p in points], "relations": relations, "scores": {},
            "witness": {"variables": ["mark"], "formula": True},
            "compatibility": {"mode": "all_renamings"}}


def rename(source, names=None):
    result = copy.deepcopy(source)
    if names is None:
        names = {token: f"renamed-{len(source['tokens'])-i}" for i, token in enumerate(source["tokens"])}
    if set(names) != set(source["tokens"]) or len(set(names.values())) != len(names):
        raise ValueError("The native relabeling must be a bijection")
    result["tokens"] = [names[t] for t in reversed(source["tokens"])]
    for relation in result.get("relations", {}).values():
        relation["tuples"] = [[names[t] for t in row] for row in relation["tuples"]]
    result["scores"] = {attribute: {names[t]: value for t, value in values.items()}
                        for attribute, values in source.get("scores", {}).items()}
    def change_constants(value):
        if isinstance(value, dict):
            if set(value) == {"token"}:
                return {"token": names[value["token"]]}
            return {key: change_constants(part) for key, part in value.items()}
        if isinstance(value, list):
            return [change_constants(part) for part in value]
        return value
    result["witness"] = change_constants(result["witness"])
    result["name"] += "_renamed"
    return result


def make_all():
    sources = [pair(), pair(True), rename(pair(True)), colored_pairs(),
               dependent_stage(), dependent_stage("LeftTag"), dependent_stage("RightTag"),
               pair(identity_frame=True), affine_space(2), affine_space(2, True)]
    return {source["name"]: source for source in sources}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", nargs="?", default="generated_discrete")
    parser.add_argument("--affine-dimension", type=int)
    args = parser.parse_args()
    destination = Path(args.destination)
    destination.mkdir(parents=True, exist_ok=True)
    sources = make_all()
    if args.affine_dimension is not None:
        for origin in (False, True):
            source = affine_space(args.affine_dimension, origin)
            sources[source["name"]] = source
    for name, source in sources.items():
        (destination/f"{name}.source.json").write_text(json.dumps(source, indent=2)+"\n")
    print(json.dumps({"sources": len(sources), "destination": str(destination.resolve())}))


if __name__ == "__main__":
    main()
