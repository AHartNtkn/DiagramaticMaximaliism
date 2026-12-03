#!/usr/bin/env python3
"""Build and check independent registered drawings for a finite compatibility relation."""

import argparse
import json
from pathlib import Path
import sys
import unittest

from case_check import check_case
from source import parse


def build(spec):
    if spec["mode"] == "fanout":
        import sequence
        return list(sequence.run(spec).values())
    from static_scene import run
    return [run(spec, name="scene-000")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="draw the layers and trace the requested questions")
    run.add_argument("source", type=Path)
    run.add_argument("-o", "--output", type=Path, required=True, help="write scenes to a JSON file")
    run.add_argument("--svg", type=Path, help="render one scene's full grids and first find transcript")
    run.add_argument("--scene", type=int, default=0, help="index of the scene to render (default 0)")
    check = commands.add_parser("check", help="audit the saved scenes against the source")
    check.add_argument("source", type=Path)
    check.add_argument("result", type=Path)
    commands.add_parser("test", help="run the native mathematical checks")
    args = parser.parse_args()
    if args.command == "test":
        suite = unittest.defaultTestLoader.discover(str(Path(__file__).resolve().parent))
        return int(not unittest.TextTestRunner().run(suite).wasSuccessful())
    try:
        spec = parse(json.loads(args.source.read_text()))
        if args.command == "check":
            scenes = json.loads(args.result.read_text())["scenes"]
            report = check_case(spec, scenes)
            print(json.dumps({k: v for k, v in report.items() if k != "scenes"}, indent=2))
        else:
            scenes = build(spec)
            check_case(spec, scenes)
            if args.svg:
                from render import render_svg
                if not 0 <= args.scene < len(scenes):
                    raise ValueError("scene index must identify one of the output scenes")
                args.svg.parent.mkdir(parents=True, exist_ok=True)
                render_svg(scenes[args.scene], args.svg)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps({"scenes": scenes}, indent=2) + "\n")
            for scene in scenes:
                for op in scene["operations"]:
                    print(f"{scene['name']} {op['task']} {op['result']} ({op['new_probes']} new probes)")
    except (ValueError, KeyError, IndexError, TypeError, OSError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
