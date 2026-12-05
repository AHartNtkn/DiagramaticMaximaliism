"""Compile a term diagram for a class of models, check it, or read a specimen."""

import argparse
import json
from pathlib import Path

from check_proof import verify
from quotients import compile_brief
from specimen import read_native


def load(path):
    return json.loads(path.read_text())


def figure(report):
    """Send only the verified diagram, observations and native readings to the page."""
    data = {
        "worlds": [{key: world[key] for key in ("id", "display_values", "probe_values")}
                   for world in report["worlds"]],
        "candidates": [{key: rule[key] for key in ("display_left", "display_right", "relation", "positive_worlds")}
                       for rule in report["candidates"]],
        "probes": report["probes"],
    }
    script_data = json.dumps(data, ensure_ascii=True).replace("<", "\\u003c")
    return Path(__file__).with_name("diagram.html").read_text().replace("/* REPORT */", script_data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="action", required=True)
    for name in ("build", "check", "read"):
        sub = modes.add_parser(name)
        sub.add_argument("source", type=Path)
        sub.add_argument("report", type=Path)
        if name == "build":
            sub.add_argument("--html", type=Path)
        elif name == "read":
            sub.add_argument("specimen", type=Path)
    args = parser.parse_args()
    try:
        source = load(args.source)
        if args.action == "build":
            report = compile_brief(source)
            verify(source, report)
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html:
                args.html.write_text(figure(report))
            print(json.dumps(report["statistics"]))
        else:
            report = load(args.report)
            checks = verify(source, report)
            result = read_native(report, load(args.specimen)) if args.action == "read" else checks
            print(json.dumps(result, indent=2))
    except (KeyError, TypeError, IndexError, ValueError, OSError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
