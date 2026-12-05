"""Draw a native system or join two separately authored constructions."""
import argparse
import json
from pathlib import Path

from notation import Drawing, compile_family, compile_lattice, glue, interface_glue_check, render_svg, semantic_json


def lattice_table(elements, rows):
    if len(rows) != len(elements) or any(len(row) != len(elements) for row in rows):
        raise ValueError("Each operation needs one native result for every ordered pair.")
    return {(a, b): value for a, row in zip(elements, rows) for b, value in zip(elements, row)}


def read(path):
    source = json.loads(path.read_text())
    readback = None
    if "elements" in source:
        values = source["elements"]
        drawing, readback = compile_lattice(values, lattice_table(values, source["join"]),
                                            lattice_table(values, source["meet"]), source["bottom"], source["top"])
    else:
        family = compile_family(source["events"], source["states"]) if "states" in source else None
        if "edges" in source:
            drawing = Drawing(tuple(source["events"]), frozenset(tuple(edge) for edge in source["edges"]))
            if family is not None and not drawing.same_native_family(family):
                raise ValueError("The states and drawn prerequisites have different meanings.")
        elif family is not None:
            drawing = family
        else:
            raise ValueError("Supply native tables, a state family, or authored edges.")
    boundary = source.get("boundary", drawing.events)
    return drawing, drawing.trace(boundary), readback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build", help="Derive a diagram from an input.")
    build.add_argument("source", type=Path)
    join = commands.add_parser("join", help="Match the exposed identities of two independently authored inputs.")
    join.add_argument("left", type=Path)
    join.add_argument("right", type=Path)
    for command in (build, join):
        command.add_argument("out_dir", type=Path)
    try:
        args = parser.parse_args()
        input_paths = [args.source] if args.command == "build" else [args.left, args.right]
        output_paths = [args.out_dir / f"construction.{suffix}" for suffix in ("json", "svg")]
        if {p.resolve() for p in input_paths} & {p.resolve() for p in output_paths}:
            raise ValueError("Choose an output directory distinct from the input construction.")
        if args.command == "build":
            drawing, boundary, readback = read(args.source)
        else:
            left, lb, _ = read(args.left)
            right, rb, _ = read(args.right)
            boundary = interface_glue_check(lb, rb)
            drawing = glue(left, right, boundary.events)
            readback = None
        data = semantic_json(drawing, boundary.events)
        if readback is not None:
            data["native_readback"] = {name: sorted(state) for name, state in readback.items()}
        picture = render_svg(drawing, boundary.events, "Prerequisites and exposed observations")
        args.out_dir.mkdir(parents=True, exist_ok=True)
        output_paths[0].write_text(json.dumps(data, indent=2) + "\n")
        output_paths[1].write_text(picture)
        print(json.dumps({"events": drawing.events, "covers": sorted(drawing.covers()),
                          "native_state_count": len(data["states"]), "svg": str(output_paths[1])}))
    except (OSError, KeyError, ValueError, TypeError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
