"""Derive or check bookmark identities for a finite typed subject."""
import argparse
from collections import deque
from html import escape
from itertools import combinations, product
import json
from pathlib import Path

from contextual import Apply, FiniteAlgebra, Hole, Literal, Operation, derive


def subject(spec):
    sorts = spec["sorts"]
    if not all(isinstance(v, list) and all(isinstance(x, str) for x in v) for v in sorts.values()):
        raise ValueError("Sorts must contain lists of native string names")
    operations = []
    for op in spec["operations"]:
        inputs = tuple(op["inputs"])
        args = list(product(*(sorts[s] for s in inputs)))
        if len(args) != len(op["values"]):
            raise ValueError(f"Wrong table length for {op['name']}")
        operations.append(Operation(op["name"], inputs, op["output"], dict(zip(args, op["values"]))))
    algebra = FiniteAlgebra(sorts, operations, spec["observable"])
    sort, left, right = spec["compare"]
    if left not in sorts[sort] or right not in sorts[sort]:
        raise ValueError("Comparison outside its native sort")
    return algebra, sort, left, right


def term_data(term):
    if isinstance(term, Hole):
        return {"hole": term.sort}
    if isinstance(term, Literal):
        return {"sort": term.sort, "value": term.value}
    return {"apply": term.operation, "arguments": [term_data(t) for t in term.arguments]}


def evaluate_term(data, algebra, hole_sort, value):
    if set(data) == {"hole"} and data["hole"] == hole_sort:
        return hole_sort, value
    if set(data) == {"sort", "value"} and data["value"] in algebra.sorts[data["sort"]]:
        return data["sort"], data["value"]
    op = algebra.operations[data["apply"]]
    args = [evaluate_term(a, algebra, hole_sort, value) for a in data["arguments"]]
    if tuple(s for s, _ in args) != op.inputs:
        raise ValueError("Wrong argument sorts in separating question")
    return op.output, op.table[tuple(v for _, v in args)]


def build(spec):
    algebra, sort, left, right = subject(spec)
    quotient = derive(algebra)
    term = quotient.witness(sort, left, right)
    return {"classes": {s: [list(block) for block in quotient.classes(s)] for s in algebra.sorts},
            "compare": [sort, left, right],
            "question": None if term is None else term_data(term),
            "answers": [] if term is None else [algebra.evaluate(term, v, sort) for v in (left, right)]}


def distinguishable(algebra):
    """Propagate observable differences backwards along all one-hole native operations."""
    parents = {}
    def pair(sort, a, b):
        return sort, frozenset((a, b))
    for op in algebra.operations.values():
        for slot, sort in enumerate(op.inputs):
            other = [algebra.sorts[s] for i, s in enumerate(op.inputs) if i != slot]
            for fixed in product(*other):
                for a, b in combinations(algebra.sorts[sort], 2):
                    l = fixed[:slot] + (a,) + fixed[slot:]
                    r = fixed[:slot] + (b,) + fixed[slot:]
                    if op.table[l] != op.table[r]:
                        key = pair(op.output, op.table[l], op.table[r])
                        parents.setdefault(key, set()).add(pair(sort, a, b))
    seen = {pair(s, a, b) for s in algebra.observable for a, b in combinations(algebra.sorts[s], 2)}
    todo = deque(seen)
    while todo:
        for parent in parents.get(todo.popleft(), ()):
            if parent not in seen:
                seen.add(parent)
                todo.append(parent)
    return seen


def check(spec, report):
    algebra, sort, left, right = subject(spec)
    differences = distinguishable(algebra)
    if set(report["classes"]) != set(algebra.sorts) or report["compare"] != [sort, left, right]:
        raise ValueError("Result refers to different sorts or records")
    for s, names in algebra.sorts.items():
        blocks = report["classes"][s]
        if any(not isinstance(b, list) or not b for b in blocks):
            raise ValueError("Invalid bookmark fibre")
        flat = [x for b in blocks for x in b]
        if sorted(flat) != sorted(names):
            raise ValueError("Bookmark fibres must partition the native records")
        index = {x: i for i, b in enumerate(blocks) for x in b}
        for a, b in combinations(names, 2):
            if (index[a] != index[b]) != ((s, frozenset((a, b))) in differences):
                raise ValueError("Claimed identity disagrees with native uses")
    if (sort, frozenset((left, right))) in differences:
        answers = [evaluate_term(report["question"], algebra, sort, v) for v in (left, right)]
        if (answers[0][0] not in algebra.observable or answers[0] == answers[1]
                or report["answers"] != [v for _, v in answers]):
            raise ValueError("Question does not exhibit the claimed observable distinction")
    elif report["question"] is not None or report["answers"] != []:
        raise ValueError("Equivalent records have no separating question")


def figure(report):
    groups = []
    for sort, blocks in report["classes"].items():
        cells = ['<li>{}</li>'.format(' · '.join(escape(x) for x in b)) for b in blocks]
        groups.append(f'<h2>{escape(sort)}</h2><ul>{"".join(cells)}</ul>')
    return ('<!doctype html><meta charset="utf-8"><title>Bookmark identities</title>'
            '<style>body{font:1.1rem system-ui;max-width:55rem;margin:3rem auto}ul{display:flex;'
            'flex-wrap:wrap;gap:1rem}li{display:block;padding:.6rem;border:1px solid}</style>'
            '<h1>Records with the same future readings</h1><p>Each box is one selectable identity.</p>'
            + ''.join(groups) + '<h2>Selected comparison</h2><pre>'
            + escape(json.dumps({k:v for k,v in report.items() if k != "classes"},indent=2)) + '</pre>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["build", "check"])
    parser.add_argument("source", type=Path)
    parser.add_argument("result", type=Path)
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        spec = json.loads(args.source.read_text())
        result = build(spec) if args.mode == "build" else json.loads(args.result.read_text())
        check(spec, result)
        if args.mode == "build":
            args.result.write_text(json.dumps(result, indent=2) + "\n")
        if args.html:
            args.html.write_text(figure(result))
        print("Checked bookmark identities and selected comparison.")
    except (KeyError, TypeError, ValueError, OSError, AttributeError) as err:
        parser.exit(1, f"{err}\n")


if __name__ == "__main__":
    main()
