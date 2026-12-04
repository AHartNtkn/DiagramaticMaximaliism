"""Read a symmetric relation back from SVG depictions of its derived witnesses."""

import argparse
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
DM = ROOT / "tools" / "dm.py"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def dm(*args):
    run = subprocess.run([sys.executable, str(DM), *map(str, args)], capture_output=True, text=True)
    if run.returncode:
        raise ValueError((run.stderr or run.stdout).strip())


def incidence(states, candidates, family):
    if not family:
        raise ValueError("The empty minimum witness family has no right axis in this renderer.")
    left = [f"s{i + 1}" for i in range(len(states))]
    right = [f"m{i + 1}" for i in range(len(family))]
    pairs = [[left[i], mark] for mark, index in zip(right, family)
             for i in candidates[index]["support"]]
    return {"kind": "relation", "left": left, "right": right, "pairs": pairs}


def native_readings(view, brief, matrix):
    cells = {tuple(pair) for pair in brief["pairs"]}
    checked = {row["id"] for row in view.get("readings", []) if row["ok"]}

    def known(state, mark):
        if f"{state} → {mark}" in checked:
            return (state, mark) in cells
        return None

    results = []
    for i, j in combinations(range(len(brief["left"])), 2):
        x, y = brief["left"][i], brief["left"][j]
        common, excluded = [], {}
        for mark in brief["right"]:
            xv, yv = known(x, mark), known(y, mark)
            if xv is True and yv is True:
                common.append(mark)
            elif xv is False or yv is False:
                excluded[mark] = x if xv is False else y
        value = True if common else (False if len(excluded) == len(brief["right"]) else None)
        if value is not None and value != bool(matrix[i][j]):
            raise ValueError(f"Rendered witness reading disagrees with source at {x}, {y}.")
        results.append({"states": [x, y], "related": value,
                        "visible_common_marks": common, "excluded_by": excluded})
    return {"source_pairs": results, "metrics": view.get("metrics"),
            "status": view["status"]}


def run(bundle, brief_path=None, resolution=2):
    design = bundle / "design"
    if brief_path is not None:
        subject = read(brief_path)
        if (subject.get("subject", {}).get("kind") != "symmetric_irreflexive_relation"
                or subject.get("task", {}).get("kind") != "derive_auxiliary_objects"):
            raise ValueError("Supply a symmetric_irreflexive_relation and derive_auxiliary_objects task.")
        dm("design", brief_path, "--out", design)
    dm("check", "auxiliary_objects", design / "brief.json", design)
    cert = read(design / "certificate.json")
    source = cert["source"]
    states = source["states"]
    result = {"state_legend": {f"s{i + 1}": name for i, name in enumerate(states)},
              "diagonal_rule": "A state is never related to itself.", "families": []}
    for index, family in enumerate(cert["minimum_records"]["families"], 1):
        base = bundle / f"family-{index}"
        gallery = base / "gallery"
        expected = incidence(states, cert["candidates"], family)
        if brief_path is not None:
            base.mkdir()
            write(base / "incidence.json", {**expected, "resolution": resolution})
            dm("compare", base / "incidence.json", "--out", gallery)
        replay = read(gallery / "replay.json")
        if any(replay.get(key) != value for key, value in expected.items()):
            raise ValueError(f"Family {index}: the displayed incidence differs from the derived family.")
        with TemporaryDirectory() as tmp:
            report = Path(tmp) / "audit"
            dm("compare", gallery / "replay.json", "--out", report)
            designs = read(report / "report.json")["designs"]
        result["families"].append({
            "gallery": f"family-{index}/gallery/index.html",
            "resolution": replay["resolution"],
            "designs": {name: native_readings(view, expected, source["matrix"])
                        for name, view in designs.items()}})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    build = commands.add_parser("build")
    build.add_argument("brief", type=Path)
    build.add_argument("output", type=Path)
    build.add_argument("--resolution", type=float, default=2)
    check = commands.add_parser("check")
    check.add_argument("output", type=Path)
    args = parser.parse_args()
    out = args.output.resolve()
    if args.command == "build":
        if out.exists():
            raise ValueError("Choose a new output directory.")
        out.parent.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=out.parent) as tmp:
            bundle = Path(tmp) / "result"
            bundle.mkdir()
            result = run(bundle, args.brief.resolve(), args.resolution)
            write(bundle / "readings.json", result)
            bundle.rename(out)
    else:
        result = run(out)
        if result != read(out / "readings.json"):
            raise ValueError("Current figures do not support the saved source readings or quality measurements.")
    for family in result["families"]:
        print(family["gallery"])
        for name, design in family["designs"].items():
            rows = design["source_pairs"]
            print(f"  {name}: {sum(r['related'] is not None for r in rows)}/{len(rows)} distinct pairs readable")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(str(exc))
