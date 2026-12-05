#!/usr/bin/env python3
"""Exhaustively check author A's native states against the public export.

This checker reads only author-a.json and author-a-export.json next to itself.
Native validity is checked directly against the four triangle markings in the
public kit. Export validity is evaluated separately from the exposed equations.
No rank calculation or private reconstruction formula supplies the state count.
Run with Python 3: python3 author-a-check.py
"""

from collections import Counter
from itertools import product
import json
from pathlib import Path


ALLOWED_TRIANGLE_MARKINGS = {
    (0, 0, 0),
    (0, 1, 1),
    (1, 0, 1),
    (1, 1, 0),
}


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def distinct_names(value, label):
    require(isinstance(value, list), f"{label} must be a list")
    require(
        all(isinstance(name, str) and name for name in value),
        f"{label} must list nonempty string names",
    )
    require(len(value) == len(set(value)), f"{label} repeats a name")
    return value


def load_and_validate(directory):
    native = json.loads((directory / "author-a.json").read_text())
    exported = json.loads((directory / "author-a-export.json").read_text())
    require(
        set(native) == {"variables", "triangles", "boundary", "description"},
        "Unexpected native schema",
    )
    require(
        set(exported)
        == {"boundary", "equations", "fiber_exponent", "promised_uses"},
        "Unexpected export schema",
    )
    variables = distinct_names(native["variables"], "variables")
    boundary = distinct_names(native["boundary"], "native boundary")
    require(3 <= len(boundary) <= 5, "Expected three to five exposed names")
    require(len(variables) <= 9, "Expected at most nine observation names")
    require(set(boundary) <= set(variables), "Unknown exposed name")
    require(len(boundary) < len(variables), "Expected private observations")
    require(
        isinstance(native["description"], str) and native["description"],
        "Missing description",
    )
    triangles = native["triangles"]
    require(isinstance(triangles, list), "triangles must be a list")
    require(3 <= len(triangles) <= 6, "Expected three to six triangles")
    for number, triangle in enumerate(triangles):
        require(
            isinstance(triangle, list) and len(triangle) == 3,
            f"Triangle {number} must have three contacts",
        )
        require(
            all(isinstance(name, str) and name in variables for name in triangle),
            f"Triangle {number} uses an unknown observation",
        )
    require(
        set(name for triangle in triangles for name in triangle) == set(variables),
        "Every declared observation must be used by a triangle",
    )
    require(
        distinct_names(exported["boundary"], "export boundary") == boundary,
        "Export boundary differs from native boundary",
    )
    require(isinstance(exported["equations"], list), "equations must be a list")
    for number, equation in enumerate(exported["equations"]):
        distinct_names(equation, f"Export equation {number}")
        require(
            set(equation) <= set(boundary),
            f"Export equation {number} refers to a private or unknown name",
        )
    exponent = exported["fiber_exponent"]
    require(type(exponent) is int and exponent >= 0, "Invalid fiber exponent")
    require(
        exported["promised_uses"]
        == ["external_feasibility", "exact_private_assignment_counts"],
        "Expected feasibility and count promises only",
    )
    private = [name for name in variables if name not in boundary]
    export_text = json.dumps(exported)
    require(
        all(name not in export_text for name in private),
        "A private observation name leaked into the export",
    )
    return native, exported, private


def enumerate_native_states(native, private):
    variables = native["variables"]
    boundary = native["boundary"]
    states_by_boundary = {}
    candidate_count = 0
    native_count = 0
    for values in product((0, 1), repeat=len(variables)):
        candidate_count += 1
        state = dict(zip(variables, values))
        if all(
            tuple(state[name] for name in triangle) in ALLOWED_TRIANGLE_MARKINGS
            for triangle in native["triangles"]
        ):
            native_count += 1
            exposed_values = tuple(state[name] for name in boundary)
            private_values = tuple(state[name] for name in private)
            states_by_boundary.setdefault(exposed_values, set()).add(private_values)
    require(
        native_count == sum(len(states) for states in states_by_boundary.values()),
        "Full-state enumeration and distinct private-assignment counts disagree",
    )
    return candidate_count, native_count, states_by_boundary


def check_export(native, exported, states_by_boundary):
    boundary = native["boundary"]
    expected_fiber = 2 ** exported["fiber_exponent"]
    histogram = Counter()
    cases = []
    feasible_count = 0
    for values in product((0, 1), repeat=len(boundary)):
        exposed = dict(zip(boundary, values))
        exported_feasible = all(
            sum(exposed[name] for name in equation) % 2 == 0
            for equation in exported["equations"]
        )
        actual_private_count = len(states_by_boundary.get(values, set()))
        require(
            exported_feasible == (actual_private_count > 0),
            f"Feasibility mismatch for {exposed}",
        )
        promised_private_count = expected_fiber if exported_feasible else 0
        require(
            actual_private_count == promised_private_count,
            f"Private-assignment count mismatch for {exposed}: "
            f"actual={actual_private_count}, promised={promised_private_count}",
        )
        feasible_count += int(exported_feasible)
        histogram[actual_private_count] += 1
        cases.append(
            {
                "boundary_bits": "".join(map(str, values)),
                "exported_feasible": exported_feasible,
                "actual_private_assignments": actual_private_count,
            }
        )
    return feasible_count, histogram, cases


def main():
    directory = Path(__file__).resolve().parent
    native, exported, private = load_and_validate(directory)
    candidate_count, native_count, states_by_boundary = enumerate_native_states(
        native, private
    )
    feasible_count, histogram, cases = check_export(
        native, exported, states_by_boundary
    )
    report = {
        "status": "PASS",
        "triangle_count": len(native["triangles"]),
        "observation_count": len(native["variables"]),
        "private_observation_count": len(private),
        "candidate_full_assignments_checked": candidate_count,
        "native_states": native_count,
        "boundary_order": native["boundary"],
        "boundary_assignments_checked": len(cases),
        "feasible_boundary_assignments": feasible_count,
        "infeasible_boundary_assignments": len(cases) - feasible_count,
        "private_assignments_per_feasible_boundary": 2 ** exported["fiber_exponent"],
        "fiber_exponent": exported["fiber_exponent"],
        "private_count_histogram": dict(sorted(histogram.items())),
        "external_equations": exported["equations"],
        "boundary_cases": cases,
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
