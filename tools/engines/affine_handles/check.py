#!/usr/bin/env python3
"""Independent exact checker for affine-handle constructions.

Usage: python check.py input.json certificate.json

Uses only the Python standard library. It does not import the synthesizer.
Inputs supply labels, observation rows, immutable indices, optional
lower_bounds/upper_bounds (null means unbounded), initial, and targets. A target
has values and may have a start; otherwise it uses initial.
"""

from __future__ import annotations

import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path


class CheckFailure(Exception):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def rational(value, context):
    require(isinstance(value, (str, int)) and not isinstance(value, bool),
            f"{context}: rational values must be strings or integers")
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise CheckFailure(f"{context}: invalid rational {value!r}") from error


def vector(values, width, context):
    require(isinstance(values, list) and len(values) == width,
            f"{context}: expected a vector of length {width}")
    return tuple(rational(value, f"{context}[{index}]") for index, value in enumerate(values))


def matrix(values, width, context, height=None):
    require(isinstance(values, list), f"{context}: expected a list of rows")
    if height is not None:
        require(len(values) == height, f"{context}: expected {height} rows")
    return tuple(vector(row, width, f"{context}[{index}]") for index, row in enumerate(values))


def dot(left, right):
    return sum((a * b for a, b in zip(left, right)), Fraction(0))


def matvec(rows, value):
    return tuple(dot(row, value) for row in rows)


def matmul(left, right):
    columns = tuple(zip(*right))
    return tuple(tuple(dot(row, column) for column in columns) for row in left)


def identity(width):
    return tuple(tuple(Fraction(i == j) for j in range(width)) for i in range(width))


def reduced_rows(rows, width):
    work = [list(row) for row in rows]
    pivot_columns = []
    active_row = 0
    for column in range(width):
        source = next((row for row in range(active_row, len(work)) if work[row][column]), None)
        if source is None:
            continue
        work[active_row], work[source] = work[source], work[active_row]
        divisor = work[active_row][column]
        work[active_row] = [value / divisor for value in work[active_row]]
        for row in range(len(work)):
            if row != active_row and work[row][column]:
                multiplier = work[row][column]
                work[row] = [a - multiplier * b for a, b in zip(work[row], work[active_row])]
        pivot_columns.append(column)
        active_row += 1
        if active_row == len(work):
            break
    return tuple(tuple(row) for row in work), tuple(pivot_columns)


def rank(rows, width):
    return len(reduced_rows(rows, width)[1])


def restrict_columns(rows, indices):
    return tuple(tuple(row[index] for index in indices) for row in rows)


def support(value):
    return tuple(index for index, entry in enumerate(value) if entry)


def primitive(values):
    multiple = math.lcm(*(value.denominator for value in values))
    integers = [int(multiple * value) for value in values]
    divisor = math.gcd(*integers)
    require(divisor != 0, "A circuit generator must be nonzero")
    integers = [value // divisor for value in integers]
    if next(value for value in integers if value) < 0:
        integers = [-value for value in integers]
    return tuple(Fraction(value) for value in integers)


def complete_circuit_catalog(observations, width, full_rank):
    """Find supports by independent column-subset ranks and exact kernels."""
    expected = {}
    considered = 0
    for size in range(1, min(width, full_rank + 1) + 1):
        for indices in itertools.combinations(range(width), size):
            considered += 1
            restricted = restrict_columns(observations, indices)
            reduced, pivots = reduced_rows(restricted, size)
            if len(pivots) != size - 1:
                continue
            # Minimal dependence: deleting any one column gives independent columns.
            if any(
                rank(restrict_columns(observations, indices[:k] + indices[k + 1:]), size - 1) != size - 1
                for k in range(size)
            ):
                continue
            free = next(index for index in range(size) if index not in pivots)
            local = [Fraction(0)] * size
            local[free] = Fraction(1)
            for row, pivot in enumerate(pivots):
                local[pivot] = -reduced[row][free]
            require(all(local), "Internal checker error: circuit kernel has a zero coordinate")
            extended = [Fraction(0)] * width
            for index, value in zip(indices, local):
                extended[index] = value
            expected[indices] = primitive(extended)
    return expected, considered


def parse_input(specification):
    require(isinstance(specification, dict), "Input must be a JSON object")
    instance = specification
    labels = instance["labels"]
    require(isinstance(labels, list) and labels and all(isinstance(label, str) for label in labels),
            "labels: expected a nonempty list of strings")
    require(len(set(labels)) == len(labels), "labels: identifiers must be distinct")
    width = len(labels)
    original_observations = matrix(instance["observations"], width, "observations")
    immutable_values = instance.get("immutable", [])
    require(isinstance(immutable_values, list), "immutable: expected a list of indices")
    require(all(isinstance(index, int) and not isinstance(index, bool) and 0 <= index < width
                for index in immutable_values), "immutable: an index is invalid")
    require(len(set(immutable_values)) == len(immutable_values), "immutable: duplicate index")
    immutable = tuple(immutable_values)
    initial = vector(instance["initial"], width, "initial")
    parsed_bounds = []
    for key in ("lower_bounds", "upper_bounds"):
        values = instance.get(key, [None] * width)
        require(isinstance(values, list) and len(values) == width,
                f"{key}: expected {width} rational values or nulls")
        parsed_bounds.append(tuple(None if value is None else rational(value, f"{key}[{index}]")
                                   for index, value in enumerate(values)))
    lower, upper = parsed_bounds
    requests_list = []
    named_requests = {}
    require(isinstance(instance["targets"], list), "targets: expected a list")
    for index, request in enumerate(instance["targets"]):
        require(isinstance(request, dict), f"targets[{index}]: expected an object")
        start = vector(request["start"], width, f"targets[{index}].start") if "start" in request else initial
        target = vector(request["values"], width, f"targets[{index}].values")
        name = request["name"]
        require(isinstance(name, str) and name not in named_requests, "Requests need distinct names")
        named_requests[name] = (start, target)
        requests_list.append((start, target))
    requests = tuple(requests_list)
    for index, (lo, hi) in enumerate(zip(lower, upper)):
        require(lo is None or hi is None or lo <= hi, f"Bounds are inconsistent at coordinate {index}")
    observations = original_observations + tuple(
        tuple(Fraction(column == selected) for column in range(width)) for selected in immutable
    )
    return {
        "labels": tuple(labels), "width": width, "matrix": observations,
        "original_observations": original_observations, "immutable": immutable,
        "lower": lower, "upper": upper, "initial": initial,
        "requests": requests, "named_requests": named_requests,
    }


def check_state(value, semantic, context):
    for index, (entry, lower, upper) in enumerate(zip(value, semantic["lower"], semantic["upper"])):
        require(lower is None or entry >= lower, f"{context}: lower bound violated at coordinate {index}")
        require(upper is None or entry <= upper, f"{context}: upper bound violated at coordinate {index}")


def exact_parameter_interval(state, direction, semantic, context):
    """Intersect original bounds for state + alpha * direction exactly."""
    check_state(state, semantic, context)
    lower_limits = []
    upper_limits = []
    for value, coefficient, lower, upper in zip(
        state, direction, semantic["lower"], semantic["upper"]
    ):
        if coefficient > 0:
            if lower is not None:
                lower_limits.append((lower - value) / coefficient)
            if upper is not None:
                upper_limits.append((upper - value) / coefficient)
        elif coefficient < 0:
            if upper is not None:
                lower_limits.append((upper - value) / coefficient)
            if lower is not None:
                upper_limits.append((lower - value) / coefficient)
        # A zero coefficient imposes no alpha restriction because check_state
        # has already verified the original bound on its constant quantity.
    lower = max(lower_limits) if lower_limits else None
    upper = min(upper_limits) if upper_limits else None
    require(lower is None or lower <= 0, f"{context}: the offered interval excludes its initial state")
    require(upper is None or 0 <= upper, f"{context}: the offered interval excludes its initial state")
    return lower, upper


def check_original_relation(start, target, semantic, context):
    check_state(start, semantic, f"{context}.start")
    check_state(target, semantic, f"{context}.target")
    rows = semantic["original_observations"]
    require(matvec(rows, start) == matvec(rows, target), f"{context}: original observables changed")
    for selected in semantic["immutable"]:
        require(start[selected] == target[selected], f"{context}: immutable quantity changed at coordinate {selected}")


def check(input_path, certificate_path):
    semantic = parse_input(json.loads(Path(input_path).read_text()))
    certificate = json.loads(Path(certificate_path).read_text())
    require(isinstance(certificate, dict), "Certificate must be a JSON object")
    require(certificate["format"] == "affine-handles/1", "Unrecognized result format")
    width = semantic["width"]
    rows = semantic["matrix"]
    require(certificate["labels"] == list(semantic["labels"]), "Certificate labels or their order differ from the input")
    require(matrix(certificate["matrix"], width, "certificate.matrix", len(rows)) == rows,
            "Certificate matrix differs from the original semantic observations")
    require(vector(certificate["initial"], width, "initial") == semantic["initial"], "Incorrect initial state")
    require(vector(certificate["initial_observations"], len(rows), "initial observations")
            == matvec(rows, semantic["initial"]), "Incorrect observations at the initial state")
    for key, source_key in (("lower_bounds", "lower"), ("upper_bounds", "upper")):
        bounds = tuple(None if x is None else rational(x, key) for x in certificate[key])
        require(bounds == semantic[source_key], f"Incorrect {key}")
    full_rank = rank(rows, width)
    nullity = width - full_rank
    require(certificate["rank"] == full_rank, "Incorrect matrix rank")
    require(certificate["nullity"] == nullity, "Incorrect kernel dimension")
    check_state(semantic["initial"], semantic, "input.initial")
    for index, (start, target) in enumerate(semantic["requests"]):
        check_original_relation(start, target, semantic, f"input.request[{index}]")

    expected, subsets_considered = complete_circuit_catalog(rows, width, full_rank)
    require(isinstance(certificate["circuits"], list), "circuits: expected a list")
    circuits = {}
    supplied_supports = set()
    for index, record in enumerate(certificate["circuits"]):
        context = f"circuits[{index}]"
        identifier = record["id"]
        require(isinstance(identifier, str) and identifier not in circuits, f"{context}: duplicate or invalid ID")
        value = vector(record["vector"], width, f"{context}.vector")
        indices = support(value)
        require(record["support"] == list(indices), f"{context}: support does not match the nonzero coordinates")
        require(indices in expected, f"{context}: support is not minimally dependent")
        require(indices not in supplied_supports, f"{context}: duplicate circuit support")
        require(value == expected[indices], f"{context}: generator is incorrect or not primitive/canonically oriented")
        require(matvec(rows, value) == (Fraction(0),) * len(rows), f"{context}: generator changes an original observation")
        offered = tuple(None if x is None else rational(x, context) for x in record["initial_parameter_interval"])
        require(offered == exact_parameter_interval(semantic["initial"], value, semantic, context),
                f"{context}: incorrect interval at initial state")
        circuits[identifier] = value
        supplied_supports.add(indices)
    require(supplied_supports == set(expected), "Circuit support catalog is incomplete")

    require(isinstance(certificate["charts"], list), "charts: expected a list")
    charts = {}
    supplied_pairs = set()
    eye = identity(width)
    for index, record in enumerate(certificate["charts"]):
        context = f"charts[{index}]"
        identifier = record["id"]
        require(isinstance(identifier, str) and identifier not in charts, f"{context}: duplicate or invalid ID")
        circuit_id = record["circuit"]
        require(circuit_id in circuits, f"{context}: unknown circuit")
        direction = circuits[circuit_id]
        pivot = record["pivot"]
        require(isinstance(pivot, int) and not isinstance(pivot, bool) and pivot in support(direction),
                f"{context}: pivot is outside the circuit support")
        pair = (circuit_id, pivot)
        require(pair not in supplied_pairs, f"{context}: duplicate circuit/pivot chart")
        transform = matrix(record["rows"], width, f"{context}.rows", width)
        inverse = matrix(record["inverse"], width, f"{context}.inverse", width)
        expected_transform = [list(row) for row in eye]
        expected_inverse = [list(row) for row in eye]
        for row in range(width):
            if row != pivot:
                expected_transform[row][pivot] -= direction[row] / direction[pivot]
                expected_inverse[row][pivot] += direction[row] / direction[pivot]
        require(transform == tuple(map(tuple, expected_transform)), f"{context}: incorrect linear denotations")
        require(inverse == tuple(map(tuple, expected_inverse)), f"{context}: incorrect inverse")
        require(matmul(transform, inverse) == eye and matmul(inverse, transform) == eye,
                f"{context}: matrices are not mutual inverses")
        image = matvec(transform, direction)
        require(image == tuple(direction[pivot] if row == pivot else Fraction(0) for row in range(width)),
                f"{context}: more than the pivot coordinate changes along its circuit")
        require(rational(record["amplification_linf"], context) == max(abs(v / direction[pivot]) for v in direction),
                f"{context}: incorrect displacement amplification")
        require(record["source_writes_per_nonzero_gesture"] == len(support(direction)),
                f"{context}: incorrect raw coordinate write count")
        require(record["changed_chart_marks_per_nonzero_gesture"] == 1, f"{context}: incorrect moving mark count")
        charts[identifier] = (circuit_id, pivot, transform, inverse)
        supplied_pairs.add(pair)
    expected_pairs = {(identifier, pivot) for identifier, value in circuits.items() for pivot in support(value)}
    require(supplied_pairs == expected_pairs, "Chart catalog omits a circuit/pivot pair")

    require(isinstance(certificate["traces"], list), "traces: expected a list")
    covered_pairs = set()
    trace_names = set()
    total_steps = 0
    max_steps = 0
    source_writes = 0
    for trace_index, trace in enumerate(certificate["traces"]):
        context = f"traces[{trace_index}]"
        name = trace["name"]
        require(isinstance(name, str) and name not in trace_names, f"{context}: duplicate or invalid trace name")
        trace_names.add(name)
        start = vector(trace["start"], width, f"{context}.start")
        target = vector(trace["target"], width, f"{context}.target")
        if name in semantic["named_requests"]:
            require(semantic["named_requests"][name] == (start, target), f"{context}: wrong endpoints for {name}")
        check_original_relation(start, target, semantic, context)
        require(isinstance(trace["steps"], list), f"{context}.steps: expected a list")
        require(len(trace["steps"]) <= nullity, f"{context}: gesture count exceeds nullity")
        current = start
        for step_index, step in enumerate(trace["steps"]):
            where = f"{context}.steps[{step_index}]"
            circuit_id = step["circuit"]
            chart_id = step["chart"]
            require(circuit_id in circuits and chart_id in charts, f"{where}: unknown circuit or chart")
            direction = circuits[circuit_id]
            chart_circuit, pivot, transform, inverse = charts[chart_id]
            require(chart_circuit == circuit_id and step["pivot"] == pivot,
                    f"{where}: chart, circuit and pivot disagree")
            chosen_pivot = min(support(direction), key=lambda index: (-abs(direction[index]), index))
            require(pivot == chosen_pivot, f"{where}: pivot does not minimize the displacement criterion")
            before = vector(step["before"], width, f"{where}.before")
            after = vector(step["after"], width, f"{where}.after")
            require(before == current, f"{where}: replay has a discontinuity")
            delta = rational(step["delta"], f"{where}.delta")
            require(delta != 0, f"{where}: zero-length steps are not permitted")
            parameter_step = delta / direction[pivot]
            if "parameter_step" in step:
                require(rational(step["parameter_step"], f"{where}.parameter_step") == parameter_step,
                        f"{where}: explanatory parameter_step is inconsistent")
            require(after == tuple(x + parameter_step * c for x, c in zip(before, direction)),
                    f"{where}: action does not follow its circuit")
            require("parameter_interval" in step, f"{where}: missing advertised parameter interval")
            supplied_interval = step["parameter_interval"]
            require(isinstance(supplied_interval, list) and len(supplied_interval) == 2,
                    f"{where}.parameter_interval: expected two rational bounds or nulls")
            advertised_interval = tuple(
                None if value is None else rational(value, f"{where}.parameter_interval[{index}]")
                for index, value in enumerate(supplied_interval)
            )
            allowed_interval = exact_parameter_interval(before, direction, semantic, f"{where}.before")
            require(advertised_interval == allowed_interval,
                    f"{where}: advertised parameter interval differs from the exact bound intersection")
            lower_parameter, upper_parameter = allowed_interval
            require((lower_parameter is None or lower_parameter <= parameter_step)
                    and (upper_parameter is None or parameter_step <= upper_parameter),
                    f"{where}: parameter step is outside its permitted interval")
            picture_before = vector(step["picture_before"], width, f"{where}.picture_before")
            picture_after = vector(step["picture_after"], width, f"{where}.picture_after")
            require(picture_before == matvec(transform, before) and picture_after == matvec(transform, after),
                    f"{where}: picture coordinates have incorrect denotations")
            require(matvec(inverse, picture_before) == before and matvec(inverse, picture_after) == after,
                    f"{where}: inverse interpretation is incorrect")
            require(picture_after[pivot] - picture_before[pivot] == delta,
                    f"{where}: delta is not the selected-coordinate displacement")
            require(all(picture_before[index] == picture_after[index] for index in range(width) if index != pivot),
                    f"{where}: a nonselected picture coordinate moved")
            check_original_relation(start, before, semantic, f"{where}.before")
            check_original_relation(start, after, semantic, f"{where}.after")
            require(all(min(x, goal) <= y <= max(x, goal) for x, y, goal in zip(before, after, target)),
                    f"{where}: step leaves the coordinatewise interval toward its goal")
            require(all(min(x, goal) <= y <= max(x, goal) for x, y, goal in zip(start, after, target)),
                    f"{where}: state leaves the start-to-target coordinatewise interval")
            residual_before = tuple(goal - value for value, goal in zip(before, target))
            residual_after = tuple(goal - value for value, goal in zip(after, target))
            before_support = support(residual_before)
            after_support = support(residual_after)
            dim_before = len(before_support) - rank(restrict_columns(rows, before_support), len(before_support))
            dim_after = len(after_support) - rank(restrict_columns(rows, after_support), len(after_support))
            require(dim_after < dim_before, f"{where}: step does not reduce the restricted kernel dimension")
            require(set(after_support) < set(before_support), f"{where}: step fails to eliminate a residual coordinate")
            current = after
            source_writes += len(support(direction))
        require(current == target, f"{context}: final state does not equal the requested target")
        covered_pairs.add((start, target))
        total_steps += len(trace["steps"])
        max_steps = max(max_steps, len(trace["steps"]))
    require(set(semantic["named_requests"]) <= trace_names, "Missing named request")
    requested_pairs = set(semantic["requests"])
    require(requested_pairs <= covered_pairs, "Certificate omits at least one supplied requested endpoint pair")
    return {
        "ok": True,
        "rank": full_rank,
        "nullity": nullity,
        "column_subsets_checked": subsets_considered,
        "circuits": len(circuits),
        "circuit_catalog_complete": True,
        "charts": len(charts),
        "chart_catalog_complete": True,
        "traces": len(certificate["traces"]),
        "requested_pairs": len(requested_pairs),
        "requested_pairs_covered": len(requested_pairs & covered_pairs),
        "steps": total_steps,
        "max_steps": max_steps,
        "original_source_coordinate_writes": source_writes,
        "changed_chart_marks_during_steps": total_steps,
        "offered_parameter_intervals": "Every exported interval equals the exact intersection of the original scalar bounds along its circuit; null denotes an unbounded endpoint.",
        "continuous_validity": "Certified for every real point of each affine segment by exact affine identities and convex closed coordinate bounds.",
        "selection": "Every immutable coordinate is checked directly against the trace start at every endpoint; affine interpolation preserves it throughout.",
        "completeness_scope": "The full circuit catalog is checked. Finite traces verify requested examples; the conformal circuit decomposition proof establishes all-pairs completeness.",
    }


def main():
    if len(sys.argv) != 3:
        print(json.dumps({"ok": False, "error": "Usage: python check.py input.json certificate.json"}))
        raise SystemExit(2)
    try:
        result = check(sys.argv[1], sys.argv[2])
    except (CheckFailure, KeyError, TypeError, ValueError, OSError) as error:
        print(json.dumps({"ok": False, "error": str(error)}, indent=2))
        raise SystemExit(1)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
