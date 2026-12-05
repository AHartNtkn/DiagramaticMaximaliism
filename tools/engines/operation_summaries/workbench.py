"""Build and check operation summaries, native realizations and joint readings."""
import argparse
import itertools
import json
from html import escape
from pathlib import Path

from evidence import audit
from summaries import checked_subject, discover


def labels(indices, subject):
    return ", ".join(subject["elements"][i] for i in indices)


def draw(view, subject, title):
    classes = view["classes"]
    cards = "".join(
        f'<li><strong>Mark {i}</strong> {escape(labels(members, subject))}</li>'
        for i, members in enumerate(classes)
    )
    evidence = []
    for realization in view["realizations"]:
        elements = realization["elements"]
        operations = []
        for op in realization["operations"]:
            for args, answer in zip(itertools.product(elements, repeat=op["arity"]), op["table"]):
                operations.append(f"<li>{escape(op['name'])} ({escape(labels(args, subject))})"
                                  f" → {escape(subject['elements'][answer])} → mark {view['partition'][answer]}</li>")
        evidence.append(f"<details><summary>Keep {escape(labels(elements, subject))}</summary>"
                        f"<ul>{''.join(operations)}</ul></details>")
    rows = []
    for op in view["operations"]:
        for args, answer in zip(itertools.product(range(len(classes)), repeat=op["arity"]), op["table"]):
            arg_text = ", ".join(str(x) for x in args)
            rows.append(f"<li>{escape(op['name'])} ({arg_text}) → mark {answer}</li>")
    return (f"<section><h2>{title}</h2><ul class=cards>{cards}</ul>"
            f"<p>{len(classes)} summary marks · {view['minimum_closure_size']} native states "
            f"in a smallest closed realization.</p>"
            f"<details><summary>Calculate on the marks</summary><ul>{''.join(rows)}</ul></details>"
            f"<h3>Run native operations within one chosen realization</h3>{''.join(evidence)}</section>")


def figure(report):
    subject = report["subject"]
    designs = [draw(view, subject, f"Summary {i + 1}") for i, view in enumerate(report["quotients"])]
    designs += [draw(view, subject, f"Joint reading {i + 1}")
                for i, view in enumerate(report["generated_joint_views"])]
    body = "".join(designs) or "<p>No proper nonconstant operation-preserving summary exists.</p>"
    return ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>Operation summaries</title><style>body{font:1rem system-ui;max-width:58rem;margin:2rem auto;'
            'padding:0 1rem}section{border-top:1px solid #888;margin:2rem 0}details{margin:.75rem 0}'
            '.cards{display:flex;flex-wrap:wrap;gap:1rem;padding:0;list-style:none}'
            '.cards li{border:2px solid #2d6771;border-radius:.5rem;padding:.65rem}'
            '.cards strong{display:block}</style>'
            f'<h1>{escape(subject["name"])}</h1>{body}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("build", "check"):
        command = commands.add_parser(action)
        command.add_argument("source", type=Path)
        command.add_argument("report", type=Path)
        if action == "build":
            command.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = checked_subject(json.loads(args.source.read_text()))
        if args.action == "build":
            report = discover(source)
            args.report.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
            if args.html:
                args.html.write_text(figure(report))
        else:
            report = json.loads(args.report.read_text())
            audit(source, report)
        print(f"{len(report['quotients'])} minimum summaries, {len(report['generated_joint_views'])} joint readings")
    except (ValueError, AssertionError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
