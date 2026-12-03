"""Compare readings of one derived action on three supplied displays."""

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "tools" / "dm.py"


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def toolkit(command, engine, *args):
    subprocess.run([sys.executable, CLI, command, engine, *args],
                   check=True, stdout=subprocess.DEVNULL)


def draw(table, display):
    incidence_rows = ["".join("1" if image == column else "0" for column in range(3))
                      for image in table]
    if display == "incidence":
        return incidence_rows
    if display == "first-row":
        return incidence_rows[:1]
    # At position i, pigment 1, 2 or 3 names the image of input i.
    return ["".join(str(image + 1) for image in table[:2])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="a fresh evidence directory")
    out = parser.parse_args().out.resolve()
    out.mkdir(parents=True, exist_ok=False)

    source = out / "commands.json"
    actions = out / "actions.json"
    write_json(source, {"states": ["A", "B", "C"],
                        "commands": [{"name": "s", "table": [1, 0, 2]},
                                     {"name": "t", "table": [0, 2, 1]}]})
    toolkit("run", "action_views", source, actions)
    toolkit("check", "action_views", source, actions)
    effects = json.loads(actions.read_text())["effects"]
    if len(effects) != 6:
        raise ValueError("Expected six reachable actions on the three positions")

    print("display       first image   full permutation")
    for display, expected in [("incidence", [2, 3]), ("color-pair", [1, 2]),
                              ("first-row", [2, "infinity"])]:
        costs = []
        for task in ("first", "full"):
            cases = []
            for effect in effects:
                table = effect["table"]
                answer = table[:1] if task == "first" else table
                cases.append({"source": str(effect["id"]), "layout": display, "answer": answer,
                              "renders": {"cells": draw(table, display)}})
            problem = out / f"{display}-{task}.json"
            report = out / f"{display}-{task}-report.json"
            write_json(problem, {"family": "explicit", "actual": 0, "pitches": {"cells": "1"},
                                 "cases": cases})
            svg = ["--svg", out / f"{display}.svg"] if task == "first" else []
            toolkit("run", "raster_evidence", problem, report, *svg)
            toolkit("check", "raster_evidence", problem, report)
            reader = json.loads(report.read_text())["modes"]["cells"]["reader"]
            costs.append(reader["cost"])
        if costs != expected:
            raise ValueError(f"{display}: expected {expected}, measured {costs}")
        print(f"{display:15} {costs[0]:7} {str(costs[1]):>16}")


if __name__ == "__main__":
    main()
