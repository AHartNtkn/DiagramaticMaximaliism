"""Discover a global polynomial chart, then compare readings on its parameter box."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from engines.continuous_carrier_discovery.exact import Poly, rational

ENGINES = Path(__file__).resolve().parent / "engines"


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run_checked(engine, spec, directory, name):
    source = directory / f"{name}-input.json"
    result = directory / f"{name}-result.json"
    write(source, spec)
    subprocess.run([sys.executable, ENGINES / engine / "engine.py", source, "--output", result], check=True)
    subprocess.run([sys.executable, "-I", ENGINES / engine / "checker.py", source, result], check=True)
    return json.loads(result.read_text(encoding="utf-8"))


def source_window(brief):
    """Read closed source-coordinate bounds without discarding unrecognized restrictions."""
    variables = brief["subject"]["variables"]
    window = brief["window"]
    if not isinstance(window, dict):
        raise ValueError("window must map source coordinates to closed intervals")
    bounds = {}
    for name, endpoints in window.items():
        if name not in variables:
            raise ValueError(f"Unknown source coordinate {name!r} in window")
        if not isinstance(endpoints, list) or len(endpoints) != 2:
            raise ValueError(f"Window for {name} must be an array of two exact endpoints")
        lower, upper = map(rational, endpoints)
        if lower > upper:
            raise ValueError(f"Reversed window for {name}")
        bounds[name] = (lower, upper)
    return bounds


def chart_input(brief, carrier):
    """Pull each source observable back along the very same checked decoder."""
    subject_variables = brief["subject"]["variables"]
    if (carrier["kind"] not in {"polynomial_graph", "affine_space"}
            or not carrier["fully_verified"] or carrier["semantics"] != "states"
            or carrier["native"].get("kind") != "real"):
        return None
    dimension = carrier["native"]["dimension"]
    if dimension < 1:
        return None
    decoder = []
    for coordinate in carrier["maps"]["decode"]:
        denominator = Poly.from_json(coordinate["den"], dimension)
        if denominator.degree != 0:
            return None
        decoder.append(Poly.from_json(coordinate["num"], dimension) * (1 / denominator.constant_term))

    # Express the source window in native coordinates. A discovered chart may
    # reverse, rescale or permute axes; reusing the original endpoints is unsound.
    box = [None] * dimension
    for source, (lower, upper) in source_window(brief).items():
        coordinate = decoder[subject_variables.index(source)]
        nonzero = [(i, c) for i, c in enumerate(coordinate.linear_coefficients()) if c]
        if coordinate.degree != 1 or len(nonzero) != 1:
            return None
        axis, scale = nonzero[0]
        if box[axis] is not None:
            return None
        bounds = sorted((value - coordinate.constant_term) / scale for value in (lower, upper))
        box[axis] = [str(value) for value in bounds]
    if any(interval is None for interval in box):
        return None

    tasks = []
    for task in brief["tasks"]:
        polynomials = [Poly.from_json(p, len(subject_variables)) for p in task["observables"]]
        tasks.append({**task, "observables": [p.substitute(decoder).to_json() for p in polynomials]})

    variables = [f"t{i}" for i in range(dimension)]
    charts = [{"id": "full_parameter", "map": [Poly.variable(dimension, i).to_json()
                                                for i in range(dimension)]}]
    for index, coordinate in enumerate(decoder):
        charts.append({"id": f"source:{subject_variables[index]}", "map": [coordinate.to_json()]})
    return {"version": 1, "variables": variables,
            "domain": {"boxes": [box]},
            "tasks": tasks, "charts": charts, "profiles": brief["profiles"],
            "search": brief.get("search", {}), "atlas": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("out", type=Path, help="New directory for replayable input/answer pairs")
    args = parser.parse_args()
    brief = json.loads(args.brief.read_text(encoding="utf-8"))
    expected = {"subject", "window", "tasks", "profiles"}
    if not isinstance(brief, dict) or not expected <= brief.keys() <= expected | {"search"}:
        parser.error("expected subject, window, tasks, profiles, and optionally search")
    try:
        source_window(brief)
    except (KeyError, ValueError) as error:
        parser.error(str(error))
    args.out.mkdir(parents=True, exist_ok=False)
    result = run_checked("continuous_carrier_discovery", brief["subject"], args.out, "carrier")
    completed = []
    for index, carrier in enumerate(result["carriers"]):
        spec = chart_input(brief, carrier)
        if spec is None:
            continue
        answer = run_checked("continuous_task_charts", spec, args.out, f"readings-{index}")
        completed.append({"carrier": carrier["id"], "readings": f"readings-{index}-result.json",
                          "frontiers": answer["frontiers"]})
    summary = {"status": "CHECKED_CHART_REPORTS" if completed else "NO_SUPPORTED_HANDOFF",
               "carrier_status": result["status"], "comparisons": completed}
    write(args.out / "summary.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
