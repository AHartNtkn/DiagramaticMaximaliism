"""Derive visible guards for a native formula and read them on a specimen."""
import argparse
from html import escape
import json
from pathlib import Path

from observation_compiler import compile_spec
from access_runtime import run_reader


def load(path):
    return json.loads(path.read_text())


def check(spec, report):
    if report != compile_spec(spec):
        raise ValueError("The type calculation disagrees with the source and question")
    if report["consistent"]:
        for polarity, expected in (("true", True), ("false", False)):
            for clause in report["access_analysis"][polarity + "_certificates"]["clauses"]:
                candidates = [t for t in report["types"] if all(
                    t["feature_values"][lit["feature"]] == lit["value"] for lit in clause)]
                if not candidates or any(t["answer"] is not expected for t in candidates):
                    raise ValueError("An observation guard permits an incompatible answer")


def diagram(report):
    blocks = []
    features = {f["id"]: f["label"] for f in report.get("derived_features", [])}
    for name in ("true", "false"):
        items = []
        clauses = report.get("access_analysis", {}).get(name + "_certificates", {}).get("clauses", [])
        for clause in clauses:
            readings = ' ∧ '.join(('' if lit["value"] else '¬ ') + escape(features[lit["feature"]])
                                 for lit in clause)
            items.append('<li>' + (readings or 'Prior alone suffices') + '</li>')
        blocks.append(f'<section><h2>{name.capitalize()} when</h2><ul>'
                      + (''.join(items) if items else '<li>No sufficient guard under this access</li>') + '</ul></section>')
    return ('<!doctype html><meta charset="utf-8"><title>Guards for a native formula</title>'
            '<style>body{font:16px system-ui;max-width:70rem;margin:2rem auto}main{display:flex;flex-wrap:wrap}'
            'section{border:1px solid #368080;padding:.6rem 2rem;margin:.5rem}</style>'
            '<h1>Guards for a native formula</h1><p>Under the declared prior and access</p><main>'
            + ''.join(blocks) + '</main>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="mode", required=True)
    build = subs.add_parser("build")
    build.add_argument("--html", type=Path)
    for entry in (build, subs.add_parser("check")):
        entry.add_argument("spec", type=Path)
        entry.add_argument("report", type=Path)
    read = subs.add_parser("read")
    read.add_argument("report", type=Path)
    read.add_argument("native", type=Path)
    read.add_argument("--samples", type=Path, help="Finite prefix of the ambient supply")
    read.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "read":
            result = run_reader(load(args.report), load(args.native), load(args.samples) if args.samples else [])
            if args.output:
                args.output.write_text(json.dumps(result, indent=2) + "\n")
            print(json.dumps({"status": result["status"], "answer": result["answer"],
                              "scope": result.get("scope"), "observations": result.get("observations")}))
        else:
            spec = load(args.spec)
            if args.mode == "build":
                report = compile_spec(spec)
                args.report.write_text(json.dumps(report, indent=2) + "\n")
                if args.html:
                    args.html.write_text(diagram(report))
            else:
                report = load(args.report)
                check(spec, report)
            print("Prior is consistent" if report["consistent"] else "Inconsistent prior")
    except (KeyError, TypeError, ValueError, OSError, IndexError) as error:
        parser.exit(1, str(error) + "\n")


if __name__ == "__main__":
    main()
