"""A proof brief supplies a presentation, a starting state and composable paths."""
import json
from pathlib import Path

from orders import Compiler, Diagram


def read_source(path):
    source = json.loads(Path(path).read_text(encoding="utf-8"))
    compiler = Compiler(source)
    start = source["start"]
    if start not in compiler.states:
        raise ValueError("Unrecognized start state")
    parts = source["parts"]
    if not isinstance(parts, list) or not parts:
        raise ValueError("parts must contain at least one path; use [[]] for an identity")
    for word in parts + ([source["compare"]] if "compare" in source else []):
        if not isinstance(word, list) or not all(isinstance(a, str) for a in word):
            raise ValueError("Each path must be a list of action names")
    return compiler, source


def legend(compiler):
    return [
        {"states": list(states), "expansions": {a: list(word) for a, word in sorted(compiler.expansions[i].items())},
         "exchanges": sorted(map(list, compiler.independence[i]))}
        for i, states in enumerate(compiler.sccs)
    ]


def as_record(diagram):
    return {"source": diagram.source, "target": diagram.target,
            "labels": list(map(list, diagram.labels)), "edges": sorted(map(list, diagram.edges))}


def read_diagram(compiler, record):
    diagram = Diagram(compiler.policy, record["source"], record["target"],
                      tuple(map(tuple, record["labels"])), frozenset(map(tuple, record["edges"])))
    compiler.verify(diagram)
    return diagram


def observe_difference(compiler, left, right):
    """Give a boundary, label count or dependence-order difference a reader can inspect."""
    if (left.source, left.target) != (right.source, right.target):
        return {"kind": "boundary", "left": [left.source, left.target], "right": [right.source, right.target]}
    left_key, right_key = compiler.key(left), compiler.key(right)
    for i, kind in ((3, "occurrence"), (4, "precedence")):
        sides = [set(left_key[i]), set(right_key[i])]
        for n, name in enumerate(("left", "right")):
            differences = sides[n] - sides[1 - n]
            if differences:
                return {"kind": kind, "only_in": name, "observation": min(differences)}
    return None
