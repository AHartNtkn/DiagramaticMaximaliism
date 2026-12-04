"""Compare readings of one derived action on three supplied displays."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "tools" / "dm.py"


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def toolkit(command, engine, *args):
    subprocess.run([sys.executable, CLI, command, engine, *args],
                   check=True, stdout=subprocess.DEVNULL)


def draw(table, display, row_order):
    size = len(table)
    if display == "color-pair":
        # Three inks and blank are the four symbols supported by this camera.
        # Reserve blank for the background. Encode a state in ternary ink digits.
        width = 1
        while 3 ** width < size:
            width += 1
        cells = []
        for row in row_order[:max(1, size - 1)]:
            value = table[row]
            digits = []
            for _ in range(width):
                value, digit = divmod(value, 3)
                digits.append(str(digit + 1))
            cells.extend(reversed(digits))
        return ["".join(cells)]
    rows = row_order[:1] if display == "first-row" else row_order
    return ["".join("1" if table[row] == col else "0" for col in range(size)) for row in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="a fresh evidence directory")
    parser.add_argument("--source", type=Path, help="native action_views JSON with states and total commands")
    parser.add_argument("--selected", help="initial state for the individual reading (default: first state)")
    args = parser.parse_args()
    data = (json.loads(args.source.read_text(encoding="utf-8")) if args.source else
            {"states": ["A", "B", "C"],
             "commands": [{"name": "s", "table": [1, 0, 2]}, {"name": "t", "table": [0, 2, 1]}]})
    out = args.out.resolve()
    if out.exists():
        parser.error(f"Choose a fresh evidence directory. {out} exists.")
    out.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=out.parent) as temporary:
        bundle = Path(temporary) / "evidence"
        bundle.mkdir()
        try:
            compare(bundle, data, args.selected)
        except ValueError as exc:
            parser.error(str(exc))
        bundle.rename(out)


def compare(out, data, selected):
    source = out / "commands.json"
    actions = out / "actions.json"
    write_json(source, data)
    toolkit("run", "action_views", source, actions)
    toolkit("check", "action_views", source, actions)
    states = data["states"]
    selected = selected if selected is not None else states[0]
    if selected not in states:
        raise ValueError(f"Unknown selected state {selected!r}. Choose one of {states}.")
    start = states.index(selected)
    row_order = [start] + [row for row in range(len(states)) if row != start]
    effects = json.loads(actions.read_text())["effects"]
    summary = {"selected": selected, "row_order": [states[i] for i in row_order],
               "source": source.name, "effects": actions.name, "comparisons": []}

    print("display       selected image   full action")
    for display in ("incidence", "color-pair", "first-row"):
        costs = []
        for task in ("first", "full"):
            cases = []
            for effect in effects:
                table = effect["table"]
                answer = [table[start]] if task == "first" else table
                cases.append({"source": str(effect["id"]), "layout": display, "answer": answer,
                              "renders": {"cells": draw(table, display, row_order)}})
            problem = out / f"{display}-{task}.json"
            report = out / f"{display}-{task}-report.json"
            write_json(problem, {"family": "explicit", "actual": 0, "pitches": {"cells": "1"},
                                 "cases": cases})
            svg = ["--svg", out / f"{display}.svg"] if task == "first" else []
            toolkit("run", "raster_evidence", problem, report, *svg)
            toolkit("check", "raster_evidence", problem, report)
            reader = json.loads(report.read_text())["modes"]["cells"]["reader"]
            entry = {"display": display, "reading": task, "cost": reader["cost"],
                     "experiment": problem.name, "certificate": report.name}
            if reader.get("ambiguity_pair"):
                entry["indistinguishable_actions"] = [
                    {"word": effects[i]["shortest_word"], "images": [states[j] for j in effects[i]["table"]]}
                    for i in reader["ambiguity_pair"]]
            summary["comparisons"].append(entry)
            costs.append(reader["cost"])
        print(f"{display:15} {costs[0]:7} {str(costs[1]):>16}")
    write_json(out / "comparison.json", summary)


if __name__ == "__main__":
    main()
