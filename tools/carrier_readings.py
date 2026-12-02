"""Discover a global polynomial chart, then compare readings on its parameter box."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from engines.continuous_carrier_discovery.exact import Poly, rational
from engines.continuous_task_charts.engine import normalize as normalize_reading_input

ENGINES = Path(__file__).resolve().parent / "engines"


def record_fields(record, required, optional, label):
    if not isinstance(record, dict):
        raise ValueError(f"{label} must be a JSON object")
    missing = required - record.keys()
    extra = record.keys() - required - optional
    if missing or extra:
        raise ValueError(f"{label}: missing {sorted(missing)}, unexpected {sorted(extra)}")


def records(items, label):
    if not isinstance(items, list):
        raise ValueError(f"{label} must be an array of objects")
    for index, item in enumerate(items):
        path = f"{label}[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"{path} must be an object")
        yield path, item


def validate_fields(brief):
    """Restrict the handoff to input fields that its two engines actually interpret."""
    record_fields(brief, {"subject", "window", "tasks", "profiles"}, {"search"}, "reading brief")
    subject = brief["subject"]
    groups = {
        "laws": {"constraint": {"constraint"}, "conservation": {"operation", "poly"},
                 "mixture": {"operation"}, "orbit_invariance": {"symmetry"}},
        "operations": {"mixture": set(), "vector_field": {"components"}, "polynomial_map": {"components"}},
        "symmetries": {"positive_scaling": set(), "linear_flow": {"generator"}},
    }
    record_fields(subject, {"schema", "variables"}, {"equations", "inequalities", "policy", *groups}, "subject")
    if subject["schema"] != "q110.spec.v1":
        raise ValueError("subject.schema must be q110.spec.v1")
    variables = subject["variables"]
    if not isinstance(variables, list) or not variables or not all(isinstance(v, str) and v for v in variables):
        raise ValueError("subject.variables must be a nonempty array of coordinate names")
    for group in ("equations", "inequalities"):
        for path, item in records(subject.get(group, []), "subject." + group):
            record_fields(item, {"id", "poly"}, set(), path)
    for group, kinds in groups.items():
        for path, item in records(subject.get(group, []), "subject." + group):
            kind = item.get("kind")
            if not isinstance(kind, str) or kind not in kinds:
                raise ValueError(f"{path}.kind must be one of {sorted(kinds)}")
            record_fields(item, {"id", "kind"} | kinds[kind], set(), path)
    record_fields(subject.get("policy", {}), set(), {"semantics", "families", "rational_point_bound"}, "subject.policy")
    for path, task in records(brief["tasks"], "task.tasks"):
        record_fields(task, {"id", "observables", "tolerance"}, set(), path)
        if not isinstance(task["observables"], list):
            raise ValueError(f"{path}.observables must be an array of sparse polynomials")
    for path, profile in records(brief["profiles"], "task.profiles"):
        record_fields(profile, {"id", "h"}, {"sensor", "switch_cost"}, path)
        sensor = profile.get("sensor", "identity")
        if sensor != "identity" and (not isinstance(sensor, list) or not all(isinstance(row, list) for row in sensor)):
            raise ValueError(f"{path}.sensor must be identity or an array of matrix rows")
    record_fields(brief.get("search", {}), set(), {"grid_steps", "decoder_degree", "source_degree"}, "task.search")


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run_checked(engine, spec, directory, name):
    source = directory / f"{name}-input.json"
    result = directory / f"{name}-result.json"
    write(source, spec)
    for command in ([sys.executable, "-B", ENGINES / engine / "engine.py", source, "--output", result],
                    [sys.executable, "-I", "-B", ENGINES / engine / "checker.py", source, result]):
        step = subprocess.run(command, capture_output=True, text=True)
        if step.returncode:
            raise ValueError(f"{engine}: {(step.stderr or step.stdout).strip()}")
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


def compare_readings(brief, out):
    """Write the two checked stages and their connection inside an owned output directory."""
    validate_fields(brief)
    source_window(brief)
    variables = brief["subject"]["variables"]
    # Parsing tasks and readers must also work on a subject that yields no
    # eligible chart. The point box is used only for schema validation.
    normalize_reading_input({"version": 1, "variables": variables, "domain": {"boxes": [[[0, 0]] * len(variables)]},
                             "tasks": brief["tasks"], "profiles": brief["profiles"], "search": brief.get("search", {})})
    result = run_checked("continuous_carrier_discovery", brief["subject"], out, "carrier")
    completed = []
    for index, carrier in enumerate(result["carriers"]):
        spec = chart_input(brief, carrier)
        if spec is None:
            continue
        answer = run_checked("continuous_task_charts", spec, out, f"readings-{index}")
        completed.append({"carrier": carrier["id"], "readings": f"readings-{index}-result.json",
                          "frontiers": answer["frontiers"]})
    summary = {"status": "CHECKED_CHART_REPORTS" if completed else "NO_SUPPORTED_HANDOFF",
               "carrier_status": result["status"], "comparisons": completed}
    write(out / "summary.json", summary)
    return summary


def main():
    from audit import load_exact_json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("out", type=Path, help="New directory for replayable input/answer pairs")
    args = parser.parse_args()
    try:
        brief = load_exact_json(args.brief)
        args.out.mkdir(parents=True, exist_ok=False)
        summary = compare_readings(brief, args.out)
    except (ValueError, TypeError, KeyError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
