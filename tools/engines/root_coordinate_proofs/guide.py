"""Build a checked root-coordinate proof program and draw its source evidence."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from checker import check_program
from compiler import compile_program
from contract import load_json, parse_json
from engine import synthesize
from interact import execute, initial_state
from region import check_region, derive_region
from render import render_svg
from runtime import Session


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")


def build(request, directory, *, view="normalized", commands=(), inspect=False):
    """Write the atlas, compiled actions, checked verdict and optional replay into an owned directory."""
    directory = Path(directory)
    atlas = synthesize(request)
    program = compile_program(request, atlas)
    checked = check_program(request, program)
    write(directory / "source.json", request)
    write(directory / "atlas.json", atlas)
    write(directory / "program.json", program)
    write(directory / "verification.json", checked)

    session = Session(request, program, view)
    origin, start = initial_state(request, atlas)
    if start is not None:
        snapshot = session.set_state(start)
        write(directory / "snapshot.json", snapshot)
        render_svg(snapshot, directory / "diagram.svg")
    verdict = atlas["verdict"]
    for name in ("counterexample", "witness"):
        point = verdict.get(name)
        if point is not None and point != start:
            example = session.set_state(point)
            write(directory / (name + ".json"), example)
            render_svg(example, directory / (name + ".svg"))
            session.set_state(start)
    if atlas["problem"]["task"].get("select") is not None:
        region = derive_region(request, atlas)
        check_region(request, atlas, region)
        write(directory / "region.json", region)

    if commands:
        replay = []
        for i, command in enumerate(commands, 1):
            if isinstance(command, dict) and command.get("op") == "svg":
                raise ValueError(f"Command {i}: use interact.py to draw to a separate path. The replay writes after.svg.")
            try:
                result = execute(session, command, inspect=inspect)
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"Command {i}: {exc}") from exc
            replay.append({"command": command, "result": result})
        write(directory / "replay.json", replay)
        if session.point is not None:
            after = session.snapshot()
            write(directory / "after.json", after)
            render_svg(after, directory / "after.svg")

    return {"status": verdict["status"], "verified": True, "verdict": verdict, "view": view,
            "displayed_start": origin, "charts": len(atlas["charts"]), "edits": len(program["edits"]),
            "artifacts": sorted(p.name for p in directory.iterdir())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New output directory")
    parser.add_argument("--view", default="normalized", help="Name of the generated view to display")
    parser.add_argument("--commands", type=Path, help="Replay a file with one JSON command per line")
    parser.add_argument("--inspect", action="store_true", help="Permit explicit state or chart resets during replay")
    args = parser.parse_args()
    try:
        request = load_json(args.request)
        commands = [parse_json(line) for line in args.commands.read_text(encoding="utf-8").splitlines()
                    if line.strip()] if args.commands else []
        destination = args.out.resolve()
        if destination.exists():
            raise ValueError(f"Choose a new output directory. {destination} already exists.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".root-proof-", dir=destination.parent) as work:
            staged = Path(work) / "bundle"
            staged.mkdir()
            summary = build(request, staged, view=args.view, commands=commands, inspect=args.inspect)
            staged.rename(destination)
        print(json.dumps({**summary, "output": str(destination)}, indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, IndexError, ArithmeticError, OSError) as exc:
        parser.exit(2, f"root proof: {exc}\n")


if __name__ == "__main__":
    main()
