"""Synthesize a public page convention, compose inscriptions and read the result."""
import argparse
from html import escape
import json
import sys
from pathlib import Path

from finite_synthesis import Medium, Native, synthesize, verify_solution
import networks
import signs


def load(path):
    return json.loads(Path(path).read_text())


def finite_spec(source):
    return Native.from_data(source["native"]), Medium.from_data(source["medium"])


def derive(source):
    native, medium = finite_spec(source)
    return synthesize(native, medium, required_legal=source.get("required_legal", []),
                      budget=source.get("budget"))


def check(source, report):
    if report != derive(source):
        raise ValueError("The reported convention or minimum differs from the finite search")
    if report["solution"] is None:
        return report["counterexample"]
    native, medium = finite_spec(source)
    return verify_solution(native, medium, report, required_legal=source.get("required_legal", []),
                           budget=source.get("budget"))


def read(source, report, page):
    native, medium = finite_spec(source)
    index = medium.pages.index(page)
    solution = report["solution"]
    if solution is None or index not in solution["legal_pages"]:
        raise ValueError("No accepted reading for that page")
    row = next(item for item in solution["readback"] if item["page"] == index)
    return {"page": page, "readings": row["answers"], "representative": native.states[row["native_witness"]],
            "compatible_states": [native.states[j] for j in report["congruence"]["classes"][row["class"]]]}


def apply(source, report, operation, pages):
    medium = Medium.from_data(source["medium"])
    inputs = [medium.pages.index(p) for p in pages]
    solution = report["solution"]
    if solution is None:
        raise ValueError("No feasible convention")
    rows = solution["policies"][operation]
    row = next((item for item in rows if item["inputs"] == inputs), None)
    if row is None:
        raise ValueError("Wrong number of arguments or an unaccepted input page")
    if row["refuse"]:
        return {"refused": True}
    page = medium.pages[row["output"]]
    return {"physical_action": row["name"], "received": read(source, report, page)}


def figure(source, report):
    solution = report["solution"]
    if solution is None:
        content = '<pre>' + escape(json.dumps(report["counterexample"], indent=2)) + '</pre>'
    else:
        cells = []
        for i in solution["legal_pages"]:
            page = source["medium"]["pages"][i]
            entry = read(source, report, page)
            cells.append(f'<tr><td>{escape(page)}</td><td>{escape(", ".join(entry["compatible_states"]))}</td>'
                         f'<td>{escape(json.dumps(entry["readings"], ensure_ascii=False))}</td></tr>')
        content = ('<table><tr><th>Public page</th><th>Compatible native states</th><th>Readings</th></tr>'
                   + ''.join(cells) + '</table>')
    return ('<!doctype html><meta charset="utf-8"><title>Public notation</title>'
            '<style>body{font:18px system-ui;margin:3em}td,th{padding:1em;border:1px solid silver}</style>'
            '<h1>Public notation</h1>' + content)


def picture(path, result):
    grid = signs.load_pbm(path)
    height, width = len(grid), len(grid[0])
    strokes = []
    for y, row in enumerate(grid):
        start = None
        for x, bit in enumerate(row + [0]):
            if bit and start is None:
                start = x
            elif not bit and start is not None:
                strokes.append(f'M{start} {y}h{x - start}v1H{start}z')
                start = None
    summary = {key: value for key, value in result.items() if key in
               ("value", "values", "coefficients", "witness_text", "partition",
                "pins", "feasible", "boundary_witness", "conflict_ports", "conflict_path")}
    return (f'<!doctype html><meta charset="utf-8"><title>Received inscription</title>'
            f'<style>body{{font:17px system-ui;max-width:52em;margin:2em auto}}'
            f'svg{{width:min(100%,34em);max-height:22em;border:1px solid silver}}'
            f'pre{{white-space:pre-wrap}}</style><h1>Received inscription</h1>'
            f'<svg viewBox="0 0 {width} {height}" shape-rendering="crispEdges" role="img" '
            f'aria-label="The {width} by {height} cells of the received page">'
            f'<rect width="{width}" height="{height}" fill="white"/>'
            f'<path d="{"".join(strokes)}"/></svg><h2>Native reading</h2>'
            f'<pre>{escape(json.dumps(summary, indent=2))}</pre>')


def main():
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)  # Native decimal integers may use every visible magnitude row.
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("build", "check", "read", "apply"):
        sub = commands.add_parser(cmd)
        sub.add_argument("source", type=Path)
        sub.add_argument("report", type=Path)
        if cmd == "build":
            sub.add_argument("--html", type=Path)
        if cmd == "read":
            sub.add_argument("page")
        if cmd == "apply":
            sub.add_argument("operation")
            sub.add_argument("pages", nargs="*")

    for cmd in ("strip-read", "strip-compose", "strip-replace"):
        sub = commands.add_parser(cmd)
        sub.add_argument("page")
        sub.add_argument("--mode", choices=("sub", "add"), default="sub")
        if cmd == "strip-compose":
            sub.add_argument("right")
            sub.add_argument("output")
        if cmd == "strip-replace":
            sub.add_argument("index", type=int, help="zero-based operand index")
            sub.add_argument("value", type=int)
            sub.add_argument("output")
        if cmd == "strip-read":
            sub.add_argument("--html", type=Path)
    writer = commands.add_parser("strip-write")
    writer.add_argument("value", type=int)
    writer.add_argument("output")
    writer = commands.add_parser("network-write")
    writer.add_argument("source", type=Path)
    writer.add_argument("output")
    net_read = commands.add_parser("network-read")
    net_read.add_argument("page")
    net_read.add_argument("--html", type=Path)
    net_compose = commands.add_parser("network-compose")
    net_compose.add_argument("request", type=Path)
    net_compose.add_argument("output")
    net_compose.add_argument("pages", nargs="*")
    args = parser.parse_args()
    try:
        if args.command in {"build", "check", "read", "apply"}:
            source = load(args.source)
            if args.command == "build":
                report = derive(source)
                args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n")
                if args.html:
                    args.html.write_text(figure(source, report))
                result = {key: report[key] for key in ("status", "assignments_examined", "optimal_decoder_count")}
            else:
                report = load(args.report)
                if args.command == "check":
                    result = check(source, report)
                elif args.command == "read":
                    result = read(source, report, args.page)
                else:
                    result = apply(source, report, args.operation, args.pages)
        elif args.command == "strip-write":
            signs.save_pbm(args.output, signs.make_grid([args.value], [1], max(1, abs(args.value).bit_length())))
            result = signs.read_page(args.output)
        elif args.command == "network-write":
            source = load(args.source)
            page = networks.partition_board(source["equal_groups"], source["ports"])
            for port, value in source.get("pins", {}).items():
                page = networks.repin(page, networks.parse_port(port), value)
            networks.write_board(args.output, page)
            result = networks.inspect_file(args.output, False)
        elif args.command == "strip-read":
            result = signs.read_page(args.page, args.mode)
        elif args.command == "strip-compose":
            signs.combine(args.page, args.right, args.output, args.mode)
            result = signs.read_page(args.output, args.mode)
        elif args.command == "strip-replace":
            signs.replace_page(args.page, args.index, args.value, args.output, args.mode)
            result = signs.read_page(args.output, args.mode)
        elif args.command == "network-read":
            result = networks.inspect_file(args.page, False)
        else:
            result = networks.compose_files(args.pages, args.output, load(args.request))
        if args.command in ("network-read", "strip-read") and args.html:
            args.html.write_text(picture(args.page, result))
        print(json.dumps(result, ensure_ascii=False))
    except (KeyError, ValueError, IndexError, TypeError, OSError) as error:
        parser.exit(1, str(error)+"\n")


if __name__ == "__main__":
    main()
