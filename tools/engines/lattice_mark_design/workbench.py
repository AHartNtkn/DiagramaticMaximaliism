"""Discover thresholds, rail positions and interactions for two native lattice operations."""
import argparse
from html import escape
import json
from pathlib import Path

from organizer import compile_source


def read_operations(source, report):
    """Execute emitted latch rules against the source table, independently of the compiler."""
    encoding = report["available_encoding"]
    if encoding is None:
        return
    codes = encoding["state_codes"]
    if len(codes) != len(set(codes)):
        raise ValueError("Two native states have the same completed marks")
    prefixes = {}
    for rail in encoding["rails"]:
        for index, predicate in enumerate(rail):
            prefixes[predicate] = set(rail[:index + 1])
    facts = [{i for i, bit in enumerate(code) if bit == "1"} for code in codes]
    for x, left in enumerate(facts):
        for y, right in enumerate(facts):
            for op in ("meet", "join"):
                if op == report["retained_native_operation"]:
                    reached = left & right
                else:
                    reached = left | right
                    while True:
                        count = len(reached)
                        for rule in encoding["rules"]:
                            if reached.issuperset(rule["premises"]):
                                for index in rule["conclusions"]:
                                    reached.update(prefixes[index])
                        if count == len(reached):
                            break
                if reached != facts[source[op][x][y]]:
                    raise ValueError(f"Emitted {op} gives the wrong state for inputs {x}, {y}")


def figure(report):
    enc = report["available_encoding"] or report["base_encoding"]
    names = report["source_labels"]
    groups = ['<li>' + ' ≤ '.join(escape(names[x]) for x in rail) + '</li>'
              for rail in enc["rail_native_thresholds"]]
    rows = []
    for op in report["operation_traces"]:
        left, right = names[op["left"]], names[op["right"]]
        title = escape(f"{left} {op['operation']} {right}")
        if "result_label" not in op:
            rows.append(f"<h3>{title}</h3><p>Unreachable under the selected contact budget.</p>")
            continue
        steps = [f"<li>Raise {escape(names[step['raise_native_element']])} after observing "
                 + ", ".join(escape(names[i]) for i in step["premise_native_elements"]) + "</li>"
                 for step in op["trace"]]
        rows.append(f"<h3>{title} = {escape(op['result_label'])}</h3><p>"
                    f"{op['left_code']} and {op['right_code']} give {op['initial_code']} initially"
                    f" and {op['result_code']} after closure.</p><ol>{''.join(steps)}</ol>")
    return ('<!doctype html><meta charset="utf-8"><title>Native marks and contacts</title>'
            '<main><h1>Native marks and contacts</h1><p>Every threshold records whether the '
            'current state is at least that element in the oriented order. Each line below '
            'is one graduated rail.</p><ul>' + ''.join(groups) + '</ul>' + ''.join(rows) + '</main>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("build", "check"):
        cmd = commands.add_parser(name)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("report", type=Path)
        if name == "build":
            cmd.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        report = compile_source(source)
        if args.command == "check":
            if json.loads(args.report.read_text()) != report:
                raise ValueError("The reported construction differs from the native calculation")
        else:
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(report))
        read_operations(source, report)
        print(report["status"], "·", report["mandatory_predicate_count"], "mandatory thresholds ·",
              report["arity_analysis"]["minimum_closure_arity"], "inputs per contact without helpers")
    except (KeyError, ValueError, RuntimeError, TypeError, IndexError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
