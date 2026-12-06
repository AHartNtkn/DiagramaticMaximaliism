"""Draw the native steps of a generated named-schedule panel using Graphviz."""
import argparse
import json
from pathlib import Path
import subprocess


def draw(panel):
    if panel["format"] != "named-schedule-panel-v1":
        raise ValueError("Expected a named schedule panel")
    lines = ["digraph schedule {", "rankdir=LR;", "node [shape=box];"]
    if panel["inconsistent"]:
        lines.append('conflict [label="No legal order"];')
    for i, state in enumerate(panel["states"]):
        label = ", ".join(state) or "Start"
        lines.append(f"n{i} [label={json.dumps(label)}];")
    for a, job, b in panel["steps"]:
        lines.append(f"n{a} -> n{b} [label={json.dumps(job)}];")
    lines.append("}")
    return subprocess.run(["dot", "-Tsvg"], input="\n".join(lines),
                          text=True, capture_output=True, check=True).stdout


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.panel.resolve():
        parser.error("Choose an output different from the input panel.")
    try:
        args.output.write_text(draw(json.loads(args.panel.read_text())))
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as err:
        parser.exit(1, f"{err}\n")
