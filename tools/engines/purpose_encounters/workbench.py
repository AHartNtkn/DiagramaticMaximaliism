"""Find and demonstrate purposes grounded in bounded native constructions."""
import argparse
import json
from pathlib import Path

from audit import audit
from display import figure
from encounters import discover


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    build = sub.add_parser("build")
    build.add_argument("--calls", type=int, default=3)
    build.add_argument("--bits", type=int, default=3)
    build.add_argument("--html", type=Path)
    for command in (build, sub.add_parser("check")):
        command.add_argument("source", type=Path)
        command.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        subject = json.loads(args.source.read_text())
        if args.command == "build":
            report = discover(subject, args.calls, args.bits)
            audit(subject, report, args.calls, args.bits)
            args.report.write_text(json.dumps(report, indent=2) + "\n")
            if args.html is not None:
                args.html.write_text(figure(report))
        else:
            report = json.loads(args.report.read_text())
            audit(subject, report)
        print(report["decision"]["kind"])
    except (AssertionError, KeyError, TypeError, ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
