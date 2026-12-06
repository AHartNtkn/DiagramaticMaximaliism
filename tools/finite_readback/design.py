"""Draw a least worst-cost inspection tree for a finite native decision."""
import argparse
from html import escape
import json
from math import isinf
from pathlib import Path
import sys

ARCHIVE = (Path(__file__).resolve().parents[2] / "archive/docs/research/responses/"
           "incorporated/bundle-5d0d3e2/Q199")
sys.path.insert(0, str(ARCHIVE))
from exact_design import Probe, reader_tree, replay


def text(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use nonempty text for names, observed values and native answers.")
    return value


def branch(tree):
    if "answer" in tree:
        return "<strong>" + escape(tree["answer"]) + "</strong>"
    children = []
    for item in tree["branches"]:
        children.append("<li>" + escape(item["response"]) + " → " +
                        branch(item["tree"]) + "</li>")
    return escape(tree["probe"]) + "<ul>" + "".join(children) + "</ul>"


def draw(source, task):
    cases = source["cases"]
    if not isinstance(cases, list) or not cases:
        raise ValueError("Supply at least one possible case.")
    names = [text(c["name"]) for c in cases]
    if len(names) != len(set(names)):
        raise ValueError("Give each native case a distinct name.")
    probes = []
    for label, cost in source["observations"].items():
        if type(cost) is not int or cost <= 0:
            raise ValueError("Each inspection needs a positive integer cost.")
        values = tuple(text(c["observations"][label]) for c in cases)
        probes.append(Probe(text(label), values, cost))
    accepted = []
    for case in cases:
        answers = case["answers"][task]
        if not isinstance(answers, list):
            raise ValueError("Give each case a list of acceptable answers to the chosen task.")
        accepted.append({text(value) for value in answers})
    ids = list(range(len(cases)))
    cost, tree, _ = reader_tree(ids, probes, accepted)
    if isinf(cost):
        groups = {}
        for i in ids:
            groups.setdefault(tuple(p.responses[i] for p in probes), []).append(i)
        group = next(g for g in groups.values() if not set.intersection(*(accepted[i] for i in g)))
        body = ("These cases agree under every permitted inspection and have no common answer: " +
                ", ".join(escape(names[i]) for i in group) + ".")
    else:
        for i in ids:
            answer, price = replay(tree, i, probes)
            assert answer in accepted[i] and price <= cost
        body = f"<p>Minimum worst-case inspection cost: {cost}.</p><div>{branch(tree)}</div>"
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><title>' + escape(task) +
            '</title><style>body{max-width:62rem;margin:3rem auto;font:1.1rem/1.55 system-ui;'
            'padding:0 1rem;color:#152e35}ul{list-style:none;border-left:2px solid #76a6a0;'
            'padding-left:1.3rem}li{margin:.3rem 0}strong{color:#754718}</style><h1>' +
            escape(task) + '</h1>' + body + '</html>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("task")
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        if args.output.resolve() == args.source.resolve():
            raise ValueError("Choose an output separate from the native input.")
        args.output.write_text(draw(json.loads(args.source.read_text()), args.task))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    main()
