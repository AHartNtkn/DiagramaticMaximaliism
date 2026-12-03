"""Compile the subject, depict the path segments and glue their proof diagrams."""
import argparse
import json
import sys
from pathlib import Path

from interface import as_record, legend, observe_difference, read_source
from render import render


def build(compiler, source):
    start = source["start"]
    pieces = []
    for word in source["parts"]:
        piece = compiler.depict(start, word)
        pieces.append(piece)
        start = piece.target
    result = pieces[0]
    for piece in pieces[1:]:
        result = compiler.compose(result, piece)
    report = {"phases": legend(compiler), "parts": [as_record(d) for d in pieces],
              "composite": as_record(result), "representative": list(compiler.decode(result))}
    panels = [("Composite", result)]
    if "compare" in source:
        other = compiler.depict(source["start"], source["compare"])
        report["comparison"] = as_record(other)
        report["difference"] = observe_difference(compiler, result, other)
        panels.append(("Comparison", other))
    return report, panels


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    if args.svg and args.svg.resolve() == args.output.resolve():
        parser.error("JSON and SVG require distinct output paths")
    if args.source.resolve() in {path.resolve() for path in (args.output, args.svg) if path}:
        parser.error("Choose output paths distinct from the source")
    try:
        compiler, source = read_source(args.source)
        report, panels = build(compiler, source)
        if args.svg:
            args.svg.write_text(render(compiler, panels), encoding="utf-8")
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Cannot build this proof diagram: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
