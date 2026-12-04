"""Build, check and follow a joint circle selection on a native cyclic cell complex."""
import argparse
from fractions import Fraction
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from cells import (check_certificate, native_readback, solve, trace_selected_mark,
                   _edge_increment, _section_context, _vertex_phase)


def display_data(source, certificate):
    context = _section_context(source, certificate)
    native = context["native"]
    k = context["k"]
    angles, moves = {}, {}
    for vertex in source["vertices"]:
        phases = sorted(((_vertex_phase(context, vertex) + j) / k) % 1 for j in range(k))
        angles[vertex] = phases
        moves[vertex] = []

    def move(src, dst, step, label):
        landing = (angles[src][0] + step) % 1
        moves[src].append({"label": label, "to": dst, "offset": angles[dst].index(landing)})

    for edge in source["edges"]:
        step = _edge_increment(context, edge["id"]) / k
        move(edge["src"], edge["dst"], step, "Follow " + edge["id"])
        move(edge["dst"], edge["src"], -step, "Reverse " + edge["id"])
    for v, w in native["action"]["vertices"].items():
        step = Fraction(native["r"], native["m"])
        move(v, w, step, "Rename forward")
        move(w, v, -step, "Rename backward")
    return {"k": k, "start": source["vertices"][0], "moves": moves,
            "angles": {v: [str(a) for a in row] for v, row in angles.items()},
            "faces": certificate["quotient"]["faces"], "c": certificate["quotient"]["c"],
            "dual": certificate["dual_characters"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="mode", required=True)
    for name in ("build", "check", "read", "trace"):
        cmd = commands.add_parser(name)
        cmd.add_argument("source", type=Path)
        cmd.add_argument("output", type=Path)
        if name == "read":
            cmd.add_argument("kind", choices=("vertex","edge","face"))
            cmd.add_argument("cell")
            cmd.add_argument("coordinates", nargs="*")
        elif name == "trace":
            cmd.add_argument("query", type=Path)
    args = parser.parse_args()
    try:
        source = json.loads(args.source.read_text())
        output = args.output
        if args.mode == "build":
            if output.exists():
                raise ValueError("Choose a new output directory")
            certificate = solve(source)
            display = display_data(source, certificate)
            template = Path(__file__).with_name("viewer.html").read_text()
            html = template.replace("__MODEL__", json.dumps(display, ensure_ascii=True).replace("<", r"\u003c"))
            output.parent.mkdir(parents=True, exist_ok=True)
            with TemporaryDirectory(dir=output.parent) as tmp:
                stage = Path(tmp) / "design"
                stage.mkdir()
                (stage / "certificate.json").write_text(json.dumps(certificate, indent=2) + "\n")
                (stage / "diagram.html").write_text(html)
                stage.rename(output)
            print(f"{certificate['minimum_distinct_marks']} persistent mark(s). Open {output / 'diagram.html'}")
            return
        certificate = json.loads((output / "certificate.json").read_text())
        result = check_certificate(source, certificate)
        if args.mode == "read":
            result = native_readback(source, certificate, args.kind, args.cell, args.coordinates)
        elif args.mode == "trace":
            q = json.loads(args.query.read_text())
            result = trace_selected_mark(source, certificate, q["start_vertex"], q["mark_index"], q["operations"])
        print(json.dumps(result, indent=2))
    except (ValueError, KeyError, TypeError, OSError, ZeroDivisionError, AttributeError) as error:
        parser.exit(2, f"{error}\n")


if __name__ == "__main__":
    main()
