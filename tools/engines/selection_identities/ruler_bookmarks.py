"""Use a checked instance-language ruler as an observation on a native lattice."""
import argparse
import json
from pathlib import Path
import sys

from workbench import build, check, figure

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "instance_languages"))
from engine import derive, prepare, verify


def convert(source, axis, left, right):
    mode, lattice, labels = prepare(source)
    if mode not in ("meet", "join"):
        raise ValueError("Supply a finite lattice")
    diagram = derive(source)
    verify(source, diagram)
    if not 0 <= axis < len(diagram["rulers"]):
        raise ValueError("Choose an existing ruler")
    readings = [str(p[axis]) for p in diagram["coordinates"]]
    ops = [{"name": op, "inputs": ["Element", "Element"], "output": "Element",
            "values": [labels[x] for row in lattice[op] for x in row]} for op in ("meet", "join")]
    ops.append({"name":"read", "inputs":["Element"], "output":"Level", "values": readings})
    return {"sorts": {"Element":labels, "Level":sorted(set(readings))}, "observable":["Level"],
            "operations":ops, "compare":["Element", left, right]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("axis", type=int)
    parser.add_argument("left")
    parser.add_argument("right")
    parser.add_argument("--html", type=Path)
    args = parser.parse_args()
    try:
        spec = convert(json.loads(args.source.read_text()), args.axis, args.left, args.right)
        result = build(spec)
        check(spec, result)
        if args.html:
            args.html.write_text(figure(result))
        print(json.dumps(result, indent=2))
    except (KeyError, ValueError, TypeError, OSError) as err:
        parser.exit(1, f"{err}\n")


if __name__ == "__main__":
    main()
