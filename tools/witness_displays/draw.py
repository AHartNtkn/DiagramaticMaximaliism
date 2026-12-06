"""Synthesize a binary display for producing a native two-edge path witness."""
import argparse
from html import escape
import json
from pathlib import Path
import sys

ARCHIVE = (Path(__file__).resolve().parents[2] / "archive/docs/research"
           / "responses/incorporated/bundle-5d0d3e2/Q200")
sys.path.insert(0, str(ARCHIVE))
from coverage_synth import synthesize


def path_witnesses(source, all_paths):
    start, finish = source["start"], source["finish"]
    if not all(isinstance(v, str) and v for v in (start, finish)):
        raise ValueError("Supply nonempty endpoint names.")
    networks = source["networks"]
    if not isinstance(networks, dict) or not networks:
        raise ValueError("Supply named directed networks.")
    tasks = []
    for name, edges in networks.items():
        if not isinstance(edges, list) or not all(
            isinstance(edge, list) and len(edge) == 2
            and all(isinstance(v, str) and v for v in edge) for edge in edges
        ):
            raise ValueError(f"Invalid directed edges for {name}.")
        outgoing = {v for u, v in edges if u == start}
        incoming = {u for u, v in edges if v == finish}
        via = sorted(outgoing & incoming)
        if all_paths:
            tasks.append(frozenset([tuple(via)]))
        else:
            tasks.append(frozenset((v,) for v in via))
    return tasks


def instructions(tree, conditions=()):
    if tree[0] == "return":
        when = ", ".join(conditions) or "always"
        return [when + " → " + json.dumps(list(tree[1]), ensure_ascii=False)]
    site = tree[1] + 1
    return (instructions(tree[2], conditions + (f"{site} white",))
            + instructions(tree[3], conditions + (f"{site} black",)))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("output", type=Path)
    cli.add_argument("--sites", type=int, default=1)
    cli.add_argument("--case", required=True)
    cli.add_argument("--all-paths", action="store_true")
    args = cli.parse_args()
    try:
        if args.output.resolve() == args.source.resolve():
            raise ValueError("Use a distinct output file.")
        source = json.loads(args.source.read_text())
        valid = path_witnesses(source, args.all_paths)
        cases = list(source["networks"])
        case = cases.index(args.case)
        if args.sites < 0 or args.sites * len(cases) > 16:
            raise ValueError("This exhaustive tool supports at most 65,536 encodings.")
        result = synthesize(args.sites, (valid,))
        print(f"{result['adequate']} adequate maps of {result['examined']}.")
        if not result["example"]:
            body = "<p>No adequate display exists under this site and witness contract.</p>"
        else:
            costs, images, readers = result["example"]
            print(f"Minimum worst-case reads: {costs[0]}.")
            squares = "".join(
                f'<label><i style="background:{("black" if bit else "white")}"></i>{j}</label>'
                for j, bit in enumerate(images[case], 1))
            body = f'<section>{squares}</section><p>Decoder</p><ul>' + "".join(
                "<li>" + escape(row) + "</li>" for row in instructions(readers[0])) + "</ul>"
        task = "Return all intermediate vertices" if args.all_paths else "Return one intermediate vertex"
        title = escape(f'{task} for a two-edge walk from {source["start"]} to {source["finish"]}')
        args.output.write_text('<!doctype html><meta charset="utf-8"><title>Path witness</title>'
            '<style>body{font:1rem system-ui;max-width:46rem;margin:3rem auto;padding:0 1rem}'
            'section{display:flex;gap:1rem}label{display:grid;text-align:center;gap:.5rem}'
            'i{display:block;border:2px solid;width:2rem;height:2rem}li{margin:.6rem 0}</style>'
            + f'<h1>{title}</h1>' + body)
    except (ValueError, KeyError, TypeError, OSError) as error:
        cli.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
