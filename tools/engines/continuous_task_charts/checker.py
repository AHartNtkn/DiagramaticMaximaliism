#!/usr/bin/env python3
"""Independent exact mathematical certificate checker for the Q111 engine.

This module deliberately imports no engine code. Polynomials, rational maps,
intervals, coefficient systems, and Pareto comparisons are rebuilt here.
Only Python's standard library is used; no floating point is accepted.
"""

from fractions import Fraction
from itertools import combinations, product
import argparse
import json
import math
import sys


class InvalidCertificate(ValueError):
    """A mathematical assertion in a certificate could not be verified."""


def require(condition, message):
    if not condition:
        raise InvalidCertificate(message)


def only_keys(record, allowed, context):
    require(isinstance(record, dict), context + " must be a mapping")
    require(set(record) <= set(allowed), "unsupported assertion in " + context)


def no_floats(value, path="root"):
    if isinstance(value, float):
        raise InvalidCertificate("floating point value at " + path)
    if isinstance(value, dict):
        for key, item in value.items():
            no_floats(item, path + "." + str(key))
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            no_floats(item, path + "[" + str(index) + "]")


def rational(value):
    require(not isinstance(value, bool), "boolean is not a rational")
    require(isinstance(value, (int, str, Fraction)), "invalid rational")
    try:
        result = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise InvalidCertificate("invalid rational: " + str(value)) from exc
    if isinstance(value, str):
        # Reject decimal and scientific notation, even though Fraction accepts it.
        parts = value.split("/")
        require(len(parts) in (1, 2), "invalid rational syntax")
        require(all(part and part.lstrip("+-").isdigit() for part in parts),
                "rational must use integer or p/q syntax")
    return result


def integer(value, minimum=0):
    require(isinstance(value, int) and not isinstance(value, bool)
            and value >= minimum, "invalid integer")
    return value


def poly(value, dimension):
    require(isinstance(value, list), "polynomial must be a term list")
    result = {}
    for term in value:
        require(isinstance(term, list) and len(term) == 2, "invalid polynomial term")
        coefficient, powers = term
        require(isinstance(powers, list) and len(powers) == dimension,
                "polynomial arity mismatch")
        exponent = tuple(integer(power) for power in powers)
        coefficient = rational(coefficient)
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
        if not result[exponent]:
            del result[exponent]
    return result


def constant(value, dimension):
    value = Fraction(value)
    return {(0,) * dimension: value} if value else {}


def variable(index, dimension):
    exponent = [0] * dimension
    exponent[index] = 1
    return {tuple(exponent): Fraction(1)}


def p_add(left, right):
    result = dict(left)
    for exponent, coefficient in right.items():
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
        if not result[exponent]:
            del result[exponent]
    return result


def p_scale(value, scalar):
    scalar = Fraction(scalar)
    return {exponent: coefficient * scalar for exponent, coefficient in value.items()
            if coefficient * scalar}


def p_mul(left, right):
    result = {}
    for a, x in left.items():
        for b, y in right.items():
            exponent = tuple(i + j for i, j in zip(a, b))
            result[exponent] = result.get(exponent, Fraction(0)) + x * y
    return {exponent: coefficient for exponent, coefficient in result.items() if coefficient}


def p_power(value, power, dimension):
    result = constant(1, dimension)
    while power:
        if power & 1:
            result = p_mul(result, value)
        value = p_mul(value, value)
        power //= 2
    return result


def p_derivative(value, coordinate):
    result = {}
    for exponent, coefficient in value.items():
        if exponent[coordinate]:
            target = list(exponent)
            target[coordinate] -= 1
            result[tuple(target)] = coefficient * exponent[coordinate]
    return result


def p_eval(value, point):
    total = Fraction(0)
    for exponent, coefficient in value.items():
        term = coefficient
        for entry, power in zip(point, exponent):
            term *= entry ** power
        total += term
    return total


def degree(value):
    return max((sum(exponent) for exponent in value), default=0)


def work(value):
    return sum(sum(exponent) for exponent in value)


def rf(num, den, dimension):
    require(bool(den), "identically zero rational denominator")
    if len(den) == 1 and (0,) * dimension in den:
        return p_scale(num, 1 / den[(0,) * dimension]), constant(1, dimension)
    return num, den


def coordinate(value, dimension):
    if isinstance(value, dict):
        only_keys(value, ("num", "den"), "rational coordinate")
        require("num" in value and "den" in value, "rational coordinate lacks num or den")
        return rf(poly(value["num"], dimension), poly(value["den"], dimension), dimension)
    return poly(value, dimension), constant(1, dimension)


def r_constant(value, dimension):
    return constant(value, dimension), constant(1, dimension)


def r_add(left, right, dimension):
    if left[1] == right[1]:
        return rf(p_add(left[0], right[0]), left[1], dimension)
    return rf(p_add(p_mul(left[0], right[1]), p_mul(right[0], left[1])),
              p_mul(left[1], right[1]), dimension)


def r_mul(left, right, dimension):
    return rf(p_mul(left[0], right[0]), p_mul(left[1], right[1]), dimension)


def r_power(value, power, dimension):
    return rf(p_power(value[0], power, dimension), p_power(value[1], power, dimension), dimension)


def r_equal(left, right):
    return p_mul(left[0], right[1]) == p_mul(right[0], left[1])


def p_compose(value, substitutions, dimension):
    result = r_constant(0, dimension)
    for exponent, coefficient in value.items():
        term = r_constant(coefficient, dimension)
        for replacement, power in zip(substitutions, exponent):
            if power:
                term = r_mul(term, r_power(replacement, power, dimension), dimension)
        result = r_add(result, term, dimension)
    return result


def r_compose(value, substitutions, dimension):
    numerator = p_compose(value[0], substitutions, dimension)
    denominator = p_compose(value[1], substitutions, dimension)
    return rf(p_mul(numerator[0], denominator[1]),
              p_mul(numerator[1], denominator[0]), dimension)


def r_eval(value, point):
    denominator = p_eval(value[1], point)
    require(denominator != 0, "rational map undefined at witness")
    return p_eval(value[0], point) / denominator


def i_add(left, right):
    return left[0] + right[0], left[1] + right[1]


def i_mul(left, right):
    possibilities = [a * b for a in left for b in right]
    return min(possibilities), max(possibilities)


def i_power(interval, power):
    low, high = interval
    if not power:
        return Fraction(1), Fraction(1)
    if power % 2:
        return low ** power, high ** power
    lower = Fraction(0) if low <= 0 <= high else min(low ** power, high ** power)
    return lower, max(low ** power, high ** power)


def p_interval(value, box):
    result = Fraction(0), Fraction(0)
    for exponent, coefficient in value.items():
        term = coefficient, coefficient
        for interval, power in zip(box, exponent):
            term = i_mul(term, i_power(interval, power))
        result = i_add(result, term)
    return result


def r_interval(value, box):
    numerator = p_interval(value[0], box)
    denominator = p_interval(value[1], box)
    require(not denominator[0] <= 0 <= denominator[1],
            "interval denominator safety is unproved")
    reciprocal = 1 / denominator[1], 1 / denominator[0]
    return i_mul(numerator, reciprocal)


def monomials(dimension, cap):
    if dimension == 0:
        return [()]
    result = []
    for total in range(cap + 1):
        def compositions(remaining, width, prefix):
            if width == 1:
                result.append(tuple(prefix + [remaining]))
            else:
                for entry in range(remaining + 1):
                    compositions(remaining - entry, width - 1, prefix + [entry])
        compositions(total, dimension, [])
    return result


def matrix_rank(rows):
    matrix = [list(row) for row in rows]
    if not matrix:
        return 0
    width = len(matrix[0])
    pivot_row = 0
    for col in range(width):
        candidate = next((i for i in range(pivot_row, len(matrix)) if matrix[i][col]), None)
        if candidate is None:
            continue
        matrix[pivot_row], matrix[candidate] = matrix[candidate], matrix[pivot_row]
        pivot = matrix[pivot_row][col]
        matrix[pivot_row] = [entry / pivot for entry in matrix[pivot_row]]
        for row in range(pivot_row + 1, len(matrix)):
            if matrix[row][col]:
                multiplier = matrix[row][col]
                matrix[row] = [x - multiplier * y for x, y in zip(matrix[row], matrix[pivot_row])]
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return pivot_row


def linear_solution(columns, target):
    keys = sorted(set(target).union(*(set(column) for column in columns)))
    matrix = [[column.get(key, Fraction(0)) for column in columns] +
              [target.get(key, Fraction(0))] for key in keys]
    width = len(columns)
    pivots = []
    row_index = 0
    for col in range(width):
        chosen = next((row for row in range(row_index, len(matrix)) if matrix[row][col]), None)
        if chosen is None:
            continue
        matrix[row_index], matrix[chosen] = matrix[chosen], matrix[row_index]
        leading = matrix[row_index][col]
        matrix[row_index] = [entry / leading for entry in matrix[row_index]]
        for row in range(len(matrix)):
            if row != row_index and matrix[row][col]:
                multiplier = matrix[row][col]
                matrix[row] = [a - multiplier * b for a, b in zip(matrix[row], matrix[row_index])]
        pivots.append((row_index, col))
        row_index += 1
        if row_index == len(matrix):
            break
    if any(not any(row[:width]) and row[width] for row in matrix):
        return None
    solution = [Fraction(0)] * width
    for row, col in pivots:
        solution[col] = matrix[row][width]
    return solution


def decoder_solution(mapping, observable, cap, source_dimension):
    """Solve the complete bounded-degree ambient rational identity system."""
    basis = monomials(len(mapping), cap)
    common = constant(1, source_dimension)
    for _, denominator in mapping:
        common = p_mul(common, p_power(denominator, cap, source_dimension))
    columns = []
    for exponent in basis:
        column = constant(1, source_dimension)
        for power, (numerator, denominator) in zip(exponent, mapping):
            column = p_mul(column, p_power(numerator, power, source_dimension))
            column = p_mul(column, p_power(denominator, cap - power, source_dimension))
        columns.append(column)
    coefficients = linear_solution(columns, p_mul(observable, common))
    if coefficients is None:
        return None
    return {exponent: coefficient for exponent, coefficient in zip(basis, coefficients) if coefficient}


def canonical_decoder(mapping, observable, cap, source_dimension):
    """Independently apply the declared degree/lexicographic/free-zero policy."""
    for candidate_degree in range(cap + 1):
        solution = decoder_solution(mapping, observable, candidate_degree, source_dimension)
        if solution is not None:
            return solution
    return None


def polynomial_rank(polynomials, remove_constant=False):
    keys = set().union(*(set(value) for value in polynomials))
    if remove_constant:
        keys = {key for key in keys if any(key)}
    return matrix_rank([[value.get(key, Fraction(0)) for key in sorted(keys)] for value in polynomials])


def relation_holds(value, relation, strict=False):
    if relation == "eq":
        return value == 0 and not strict
    if relation in ("ge", "gt"):
        return value > 0 if strict or relation == "gt" else value >= 0
    if relation in ("le", "lt"):
        return value < 0 if strict or relation == "lt" else value <= 0
    raise InvalidCertificate("unsupported domain relation")


def parse_input(data):
    require(data.get("version") == 1, "unsupported input version")
    variables = data.get("variables")
    require(isinstance(variables, list) and variables and all(isinstance(x, str) for x in variables),
            "variables must be a nonempty string list")
    require(len(set(variables)) == len(variables), "duplicate variable name")
    n = len(variables)
    raw_boxes = data.get("domain", {}).get("boxes")
    require(isinstance(raw_boxes, list) and raw_boxes, "domain needs at least one box")
    boxes = []
    for raw_box in raw_boxes:
        require(isinstance(raw_box, list) and len(raw_box) == n, "box arity mismatch")
        box = []
        for interval in raw_box:
            require(isinstance(interval, list) and len(interval) == 2, "invalid interval")
            low, high = map(rational, interval)
            require(low <= high, "reversed interval")
            box.append((low, high))
        boxes.append(box)
    constraints = []
    for item in data.get("domain", {}).get("constraints", []):
        value = poly(item["poly"], n)
        relation = item["relation"]
        require(relation in ("eq", "ge", "gt", "le", "lt"), "invalid relation")
        constraints.append((value, relation))
    tasks = {}
    for task in data.get("tasks", []):
        identifier = task["id"]
        require(isinstance(identifier, str) and identifier not in tasks, "invalid task id")
        observables = [poly(value, n) for value in task["observables"]]
        require(observables, "empty observable bundle")
        tolerance = rational(task["tolerance"])
        require(tolerance >= 0, "negative tolerance")
        tasks[identifier] = (observables, tolerance)
    require(tasks, "no tasks")
    profiles = {}
    for profile in data.get("profiles", []):
        identifier = profile["id"]
        require(isinstance(identifier, str) and identifier not in profiles, "invalid profile id")
        h = rational(profile["h"])
        switch = rational(profile.get("switch_cost", 0))
        require(h >= 0 and switch >= 0, "negative profile cost or resolution")
        sensor = profile.get("sensor", "identity")
        if sensor != "identity":
            require(isinstance(sensor, list) and sensor and all(isinstance(row, list) for row in sensor),
                    "sensor matrix must be nonempty")
            require(sensor[0] and all(len(row) == len(sensor[0]) for row in sensor),
                    "sensor matrix must be rectangular with positive width")
            for row in sensor:
                for entry in row:
                    rational(entry)
        profiles[identifier] = dict(profile, h=h, switch_cost=switch)
    require(profiles, "no reader profiles")
    search = data.get("search", {})
    caps = (integer(search.get("decoder_degree", 2)),
            integer(search.get("source_degree", 4)),
            integer(search.get("grid_steps", 8), 1))
    return n, boxes, constraints, tasks, profiles, caps


def point_in_domain(point, boxes, constraints):
    return (any(all(low <= x <= high for x, (low, high) in zip(point, box)) for box in boxes)
            and all(relation_holds(p_eval(value, point), relation) for value, relation in constraints))


def has_interior(boxes, constraints, steps):
    if any(value and relation == "eq" for value, relation in constraints):
        return False
    for box in boxes:
        if not all(low < high for low, high in box):
            continue
        grid = [[low + (high - low) * Fraction(i, steps + 1) for i in range(1, steps + 1)]
                for low, high in box]
        for point in product(*grid):
            if all((not value and relation in ("eq", "ge", "le")) or
                   relation_holds(p_eval(value, point), relation, strict=True)
                   for value, relation in constraints):
                return True
    return False


def sensor_map(mapping, profile, n):
    sensor = profile.get("sensor", "identity")
    if sensor == "identity":
        return mapping
    require(isinstance(sensor, list), "sensor must be identity or rational matrix")
    result = []
    for row in sensor:
        require(isinstance(row, list) and len(row) == len(mapping), "sensor matrix arity mismatch")
        value = r_constant(0, n)
        for entry, coordinate_value in zip(row, mapping):
            coefficient = rational(entry)
            if coefficient:
                value = r_add(value, r_mul(r_constant(coefficient, n), coordinate_value, n), n)
        result.append(value)
    return result


def canonical_map(mapping):
    return tuple(tuple(sorted(num.items())) + (("denominator",),) + tuple(sorted(den.items()))
                 for num, den in mapping)


def generated_charts(data, n):
    """Return declared/generator maps; identifiers for generated rows are checked separately."""
    explicit = []
    for chart in data.get("charts", []):
        explicit.append((chart["id"], [coordinate(value, n) for value in chart["map"]]))
    generated = []
    families = data.get("families", [])
    family_ids = [family.get("id", "family" + str(index)) for index, family in enumerate(families)]
    require(all(isinstance(identifier, str) and identifier for identifier in family_ids)
            and len(set(family_ids)) == len(family_ids), "family identifiers must be nonempty and unique")
    for index, family in enumerate(families):
        kind = family["kind"]
        if kind in ("coordinate_subsets", "feature_subsets"):
            features = ([(variable(i, n), constant(1, n)) for i in range(n)]
                        if kind == "coordinate_subsets"
                        else [coordinate(value, n) for value in family["features"]])
            for dimension in family["dimensions"]:
                dimension = integer(dimension, 1)
                require(dimension <= len(features), "subset dimension exceeds feature count")
                for indices in combinations(range(len(features)), dimension):
                    generated.append((index, indices, [features[i] for i in indices]))
        elif kind == "quadratic_shear":
            i, j = integer(family["i"]), integer(family["j"])
            require(i != j and i < n and j < n, "invalid shear axes")
            interval = family.get("interval")
            if interval is not None:
                require(isinstance(interval, list) and len(interval) == 2, "invalid shear interval")
                low, high = map(rational, interval)
                require(low < high, "shear interval endpoints must be distinct and ordered")
            for raw_parameter in family["parameters"]:
                parameter = rational(raw_parameter)
                if interval is not None:
                    require(low <= parameter <= high, "concrete shear parameter outside family interval")
                mapping = [(variable(k, n), constant(1, n)) for k in range(n)]
                mapping[j] = (p_add(variable(j, n), p_scale(p_power(variable(i, n), 2, n), -parameter)),
                              constant(1, n))
                generated.append((index, parameter, mapping))
        else:
            raise InvalidCertificate("unsupported chart generator")
    return explicit, generated


def parse_charts(data, output, n):
    explicit, generated = generated_charts(data, n)
    declared = dict(explicit)
    require(len(declared) == len(explicit), "duplicate declared chart id")
    charts = {}
    for chart in output.get("charts", []):
        only_keys(chart, ("id", "map"), "normalized chart")
        identifier = chart["id"]
        require(isinstance(identifier, str) and identifier not in charts, "duplicate normalized chart id")
        charts[identifier] = [coordinate(value, n) for value in chart["map"]]
    require(len(charts) == len(explicit) + len(generated), "wrong generated chart count")
    for identifier, mapping in explicit:
        require(identifier in charts, "missing declared chart")
        require(mapping == charts[identifier],
                "declared chart map changed")
    remaining = [mapping for identifier, mapping in charts.items() if identifier not in declared]
    for _, _, expected in generated:
        index = next((i for i, actual in enumerate(remaining)
                      if actual == expected), None)
        require(index is not None, "generated chart map missing or incorrect")
        remaining.pop(index)
    require(not remaining, "undeclared generated chart")
    require(charts, "no chart candidates")
    return charts


def bounds_for(mapping, boxes, h):
    bounds = []
    for value in mapping:
        intervals = [r_interval(value, box) for box in boxes]
        bounds.append((min(interval[0] for interval in intervals) - h / 2,
                       max(interval[1] for interval in intervals) + h / 2))
    return bounds


def parse_bounds(raw, dimension):
    require(isinstance(raw, list) and len(raw) == dimension, "bounds arity mismatch")
    result = []
    for interval in raw:
        require(isinstance(interval, list) and len(interval) == 2, "invalid output bound")
        low, high = map(rational, interval)
        require(low <= high, "reversed output bound")
        result.append((low, high))
    return result


def lipschitz_bound(decoder, bounds):
    total = Fraction(0)
    for coordinate_index in range(len(bounds)):
        low, high = p_interval(p_derivative(decoder, coordinate_index), bounds)
        total += max(abs(low), abs(high))
    return total


def check_collision(witness, mapping, observables, n, boxes, constraints, h=None, tolerance=None):
    require(isinstance(witness, dict), "missing collision witness")
    only_keys(witness, ("left", "right", "observable"), "collision witness")
    left, right = witness.get("left"), witness.get("right")
    require(isinstance(left, list) and isinstance(right, list) and len(left) == len(right) == n,
            "collision point arity mismatch")
    left, right = list(map(rational, left)), list(map(rational, right))
    require(point_in_domain(left, boxes, constraints) and point_in_domain(right, boxes, constraints),
            "collision witness outside source domain")
    observable = integer(witness["observable"])
    require(observable < len(observables), "collision observable index out of range")
    left_image = [r_eval(value, left) for value in mapping]
    right_image = [r_eval(value, right) for value in mapping]
    difference = abs(p_eval(observables[observable], left) - p_eval(observables[observable], right))
    if h is None:
        require(left_image == right_image, "claimed fibre images differ")
        require(difference > 0, "claimed fibre task values agree")
    else:
        require(h >= 0, "invalid collision grid")
        if h:
            left_bins = [math.floor(value / h + Fraction(1, 2)) for value in left_image]
            right_bins = [math.floor(value / h + Fraction(1, 2)) for value in right_image]
            require(left_bins == right_bins, "claimed quantization bins differ")
        else:
            require(left_image == right_image, "zero-resolution collision images differ")
        require(difference > 2 * tolerance, "quantization collision does not exceed twice tolerance")


def verify_two_sided(mapping, inverse, n):
    require(len(inverse) == n, "inverse source arity mismatch")
    for i, value in enumerate(inverse):
        require(r_equal(r_compose(value, mapping, n), (variable(i, n), constant(1, n))),
                "inverse-after-chart is not identity")
    k = len(mapping)
    for i, value in enumerate(mapping):
        require(r_equal(r_compose(value, inverse, k), (variable(i, k), constant(1, k))),
                "chart-after-inverse is not identity")


def compare_quality(left, right):
    return all(a <= b for a, b in zip(left, right)) and any(a < b for a, b in zip(left, right))


def source_degree(observables, mapping):
    return max([degree(value) for value in observables] +
               [degree(value) for pair in mapping for value in pair], default=0)


def interval_safe(mapping, boxes):
    try:
        bounds_for(mapping, boxes, Fraction(0))
        return True
    except InvalidCertificate:
        return False


def grid_has_collision(mapping, observables, boxes, constraints, steps):
    images = {}
    for box in boxes:
        axes = [[low + (high - low) * Fraction(i, steps) for i in range(steps + 1)]
                for low, high in box]
        for point in product(*axes):
            if not point_in_domain(point, boxes, constraints):
                continue
            try:
                observation = tuple(r_eval(value, point) for value in mapping)
            except InvalidCertificate:
                continue
            values = tuple(p_eval(value, point) for value in observables)
            if observation in images and images[observation] != values:
                return True
            images[observation] = values
    return False


def check_unknown_reason(record, raw_mapping, mapping, observables, n, boxes, constraints, caps):
    reason = record.get("reason")
    maps = [raw_mapping] + ([mapping] if mapping is not None else [])
    if reason == "source_degree_budget":
        require(any(source_degree(observables, value) > caps[1] for value in maps),
                "source degree is within the declared budget")
    elif reason == "denominator_nonvanishing_unproved":
        require(any(not interval_safe(value, boxes) for value in maps),
                "claimed denominator uncertainty has a valid interval proof")
    elif reason == "sensor_dimension_mismatch":
        require(mapping is None, "sensor dimensions are compatible")
    elif reason == "no_decoder_or_collision_within_budget":
        require(mapping is not None, "decoder search uses an incompatible sensor")
        require(all(source_degree(observables, value) <= caps[1] and interval_safe(value, boxes)
                    for value in maps), "decoder search prerequisite is unproved")
        require(any(decoder_solution(mapping, target, caps[0], n) is None for target in observables),
                "claimed failed bounded-degree search has a decoder")
        require(not grid_has_collision(mapping, observables, boxes, constraints, caps[2]),
                "claimed failed collision search has a grid witness")
    else:
        raise InvalidCertificate("unsupported inconclusive reason")


def raw_analysis(data, output, n, boxes, constraints, tasks, charts, caps):
    records = output.get("chart_analysis")
    require(isinstance(records, list), "missing chart analysis")
    seen = set()
    for record in records:
        only_keys(record, ("chart", "task", "status", "decoders", "collision", "reason"), "chart analysis")
        key = record.get("chart"), record.get("task")
        require(key[0] in charts and key[1] in tasks and key not in seen,
                "duplicate or invalid chart analysis")
        seen.add(key)
        mapping = charts[key[0]]
        observables, _ = tasks[key[1]]
        status = record.get("status")
        if status != "INCONCLUSIVE":
            require(source_degree(observables, mapping) <= caps[1],
                    "chart analysis exceeds the declared source-degree budget")
        evidence_fields = {"CERTIFIED": ("decoders",), "FIBRE_COLLISION": ("collision",),
                           "INCONCLUSIVE": ("reason",)}
        require(status in evidence_fields, "invalid chart analysis status")
        only_keys(record, ("chart", "task", "status") + evidence_fields[status], "chart analysis")
        if status == "CERTIFIED":
            bounds_for(mapping, boxes, Fraction(0))
            require(len(record.get("decoders", [])) == len(observables), "chart decoder count mismatch")
            for raw, target in zip(record["decoders"], observables):
                decoder = poly(raw, len(mapping))
                require(degree(decoder) <= caps[0], "chart decoder exceeds declared search degree")
                require(r_equal(p_compose(decoder, mapping, n), (target, constant(1, n))),
                        "chart factorization identity fails")
                require(decoder == canonical_decoder(mapping, target, caps[0], n),
                        "chart decoder differs from the declared canonical policy")
            require("collision" not in record, "certified chart asserts collision")
        elif status == "FIBRE_COLLISION":
            check_collision(record.get("collision"), mapping, observables, n, boxes, constraints)
            require("decoders" not in record, "colliding chart asserts a decoder")
        elif status == "INCONCLUSIVE":
            require("decoders" not in record and "collision" not in record,
                    "inconclusive chart asserts decided evidence")
            check_unknown_reason(record, mapping, mapping, observables, n, boxes, constraints, caps)
        else:
            raise InvalidCertificate("invalid chart analysis status")
    require(seen == set(product(charts, tasks)), "chart analysis omits a chart/task pair")


def expected_metrics(decoders, lipschitz, errors, tolerance, dimension, extra_work=0):
    maximum_degree = max(map(degree, decoders), default=0)
    total_work = sum(map(work, decoders), Fraction(0)) + extra_work
    margin = tolerance - max(errors, default=Fraction(0))
    quality = [Fraction(0), Fraction(0), Fraction(maximum_degree), total_work,
               Fraction(dimension), max(lipschitz, default=Fraction(0)), -margin]
    return {"degree": maximum_degree, "work": total_work, "dimension": dimension,
            "lipschitz": lipschitz, "errors": errors, "margin": margin, "quality": quality}


def verify_metrics(record, expected):
    for field in ("degree", "dimension"):
        require(integer(record.get(field)) == expected[field], "wrong " + field)
    for field in ("work", "margin"):
        require(rational(record.get(field)) == expected[field], "wrong " + field)
    for field in ("lipschitz", "errors", "quality"):
        require(isinstance(record.get(field), list), "missing " + field)
        require(list(map(rational, record[field])) == expected[field], "wrong " + field)


def verify_resolution(record, expected, mapping, observables, n, boxes, constraints, profile, tolerance):
    resolution = record.get("resolution")
    if resolution == "CERTIFIED":
        require(expected["margin"] >= 0, "negative certified resolution margin")
        require("quantization_collision" not in record, "certified resolution asserts collision")
    elif resolution == "IMPOSSIBLE":
        require(expected["margin"] < 0, "impossible resolution contradicts error certificate")
        check_collision(record.get("quantization_collision"), mapping, observables, n,
                        boxes, constraints, profile["h"], tolerance)
    elif resolution == "INCONCLUSIVE":
        require(expected["margin"] < 0, "nonnegative bound should certify resolution")
        require("quantization_collision" not in record, "inconclusive resolution asserts collision")
    else:
        raise InvalidCertificate("invalid resolution status")


def check_single(record, n, boxes, constraints, tasks, profiles, charts, caps, dense):
    chart = record.get("chart")
    require(chart in charts, "unknown row chart")
    raw_mapping = charts[chart]
    profile = profiles[record["profile"]]
    status = record.get("status")
    observables, tolerance = tasks[record["task"]]
    sensor = profile.get("sensor", "identity")
    if sensor != "identity" and any(len(row) != len(raw_mapping) for row in sensor):
        require(status == "INCONCLUSIVE", "sensor arity mismatch is not reported as inconclusive")
        check_unknown_reason(record, raw_mapping, None, observables, n, boxes, constraints, caps)
        require("decoders" not in record and "quality" not in record,
                "incompatible sensor carries certified metrics")
        return {"record": record, "mapping": None, "chart": chart, "eligible": False}
    mapping = sensor_map(raw_mapping, profile, n)
    observables, tolerance = tasks[record["task"]]
    model = {"record": record, "mapping": mapping, "chart": chart, "eligible": False}
    if status != "INCONCLUSIVE":
        require(max(source_degree(observables, raw_mapping),
                    source_degree(observables, mapping)) <= caps[1],
                "candidate row exceeds the declared source-degree budget")
    if status == "CERTIFIED":
        # Display coordinates must be defined even when the sensor cancels a pole.
        bounds_for(raw_mapping, boxes, Fraction(0))
        actual_bounds = bounds_for(mapping, boxes, profile["h"])
        require(parse_bounds(record.get("bounds"), len(mapping)) == actual_bounds,
                "incorrect noise-enlarged image bounds")
        raw_decoders = record.get("decoders")
        require(isinstance(raw_decoders, list) and len(raw_decoders) == len(observables),
                "row decoder count mismatch")
        decoders = [poly(value, len(mapping)) for value in raw_decoders]
        for decoder, target in zip(decoders, observables):
            require(degree(decoder) <= caps[0], "decoder exceeds declared search degree")
            require(r_equal(p_compose(decoder, mapping, n), (target, constant(1, n))),
                    "sensor factorization identity fails")
            require(decoder == canonical_decoder(mapping, target, caps[0], n),
                    "sensor decoder differs from the declared canonical policy")
        lipschitz = [lipschitz_bound(decoder, actual_bounds) for decoder in decoders]
        errors = [profile["h"] * value / 2 for value in lipschitz]
        expected = expected_metrics(decoders, lipschitz, errors, tolerance, len(raw_mapping))
        verify_metrics(record, expected)
        verify_resolution(record, expected, mapping, observables, n, boxes, constraints, profile, tolerance)
        require(isinstance(record.get("minimal_degree"), bool), "minimal_degree must be boolean")
        if record["minimal_degree"]:
            require(dense, "minimum degree on a nondense source is unproved")
            for decoder, target in zip(decoders, observables):
                if degree(decoder):
                    require(decoder_solution(mapping, target, degree(decoder) - 1, n) is None,
                            "claimed minimum decoder degree is not minimal")
        model.update(expected, decoders=decoders, bounds=actual_bounds,
                     eligible=record["resolution"] == "CERTIFIED")
    elif status == "FIBRE_COLLISION":
        check_collision(record.get("collision"), mapping, observables, n, boxes, constraints)
        require("decoders" not in record and "quality" not in record,
                "colliding row carries certified metrics")
        if "quantization_collision" in record:
            require(record.get("resolution") == "IMPOSSIBLE", "unlabelled quantization obstruction")
            check_collision(record["quantization_collision"], mapping, observables, n,
                            boxes, constraints, profile["h"], tolerance)
    elif status == "INCONCLUSIVE":
        check_unknown_reason(record, raw_mapping, mapping, observables, n, boxes, constraints, caps)
        require("decoders" not in record and "quality" not in record and "collision" not in record,
                "inconclusive row carries decided evidence")
        if "quantization_collision" in record:
            require(record.get("resolution") == "IMPOSSIBLE", "unlabelled quantization obstruction")
            check_collision(record["quantization_collision"], mapping, observables, n,
                            boxes, constraints, profile["h"], tolerance)
    else:
        raise InvalidCertificate("invalid single-row status")
    return model


def transition_denominator_safe(transition, source_chart, target_denominator, n, boxes):
    pulled = p_compose(transition[1], source_chart, n)
    # This identity proves inherited safety even when expansion makes a natural
    # interval enclosure unnecessarily wide. Every substitution denominator is
    # a product of denominators already certified for the source chart.
    inherited = r_equal(pulled, (target_denominator, constant(1, n)))
    for box in boxes:
        if inherited:
            low, high = p_interval(target_denominator, box)
        else:
            low, high = r_interval(pulled, box)
        require(not low <= 0 <= high, "transition denominator vanishes or is unproved on the overlap")


def check_atlas(record, n, boxes, constraints, tasks, profiles, charts, singles):
    require(record.get("status") == "CERTIFIED", "only certified linked atlases are generated")
    ids = record.get("charts")
    require(isinstance(ids, list) and len(ids) == 2 and ids[0] != ids[1]
            and all(identifier in charts for identifier in ids), "invalid atlas charts")
    key = record["task"], record["profile"]
    members = [singles[key + (identifier,)] for identifier in ids]
    require(all(member["record"]["status"] == "CERTIFIED" for member in members),
            "atlas has an uncertified single-chart member")
    require(record.get("members") == [member["record"]["candidate"] for member in members],
            "incorrect atlas member identifiers")
    observables, tolerance = tasks[record["task"]]
    profile = profiles[record["profile"]]
    routes = record.get("routes")
    require(isinstance(routes, list) and len(routes) == len(observables)
            and all(type(route) is int and route in (0, 1) for route in routes)
            and set(routes) == {0, 1}, "atlas route must use both charts")
    require(isinstance(record.get("bounds"), list) and len(record["bounds"]) == 2,
            "atlas needs both member noise bounds")
    for raw_bounds, member in zip(record["bounds"], members):
        require(parse_bounds(raw_bounds, len(member["mapping"])) == member["bounds"],
                "atlas bounds differ from member bounds")
    inverse_records = record.get("inverses")
    require(isinstance(inverse_records, list) and len(inverse_records) == 2,
            "atlas must provide two source inverse maps")
    inverses = []
    for identifier, inverse_record in zip(ids, inverse_records):
        inverse = [coordinate(value, len(charts[identifier])) for value in inverse_record]
        require(all(value[1] == constant(1, len(charts[identifier])) for value in inverse),
                "declared atlas class requires polynomial source inverses")
        verify_two_sided(charts[identifier], inverse, n)
        inverses.append(inverse)
    transitions = record.get("transitions")
    require(isinstance(transitions, dict) and "forward" in transitions and "backward" in transitions,
            "missing atlas transition maps")
    only_keys(transitions, ("forward", "backward"), "atlas transitions")
    forward = [coordinate(value, len(charts[ids[0]])) for value in transitions["forward"]]
    backward = [coordinate(value, len(charts[ids[1]])) for value in transitions["backward"]]
    require(len(forward) == len(charts[ids[1]]) and len(backward) == len(charts[ids[0]]),
            "transition arity mismatch")
    for target, transition in zip(charts[ids[1]], forward):
        require(r_equal(r_compose(target, inverses[0], len(charts[ids[0]])), transition),
                "forward transition does not match source charts")
        transition_denominator_safe(transition, charts[ids[0]], target[1], n, boxes)
    for target, transition in zip(charts[ids[0]], backward):
        require(r_equal(r_compose(target, inverses[1], len(charts[ids[1]])), transition),
                "backward transition does not match source charts")
        transition_denominator_safe(transition, charts[ids[1]], target[1], n, boxes)
    for i, value in enumerate(backward):
        require(r_equal(r_compose(value, forward, len(charts[ids[0]])),
                        (variable(i, len(charts[ids[0]])), constant(1, len(charts[ids[0]])))),
                "backward-forward transition is not identity")
    for i, value in enumerate(forward):
        require(r_equal(r_compose(value, backward, len(charts[ids[1]])),
                        (variable(i, len(charts[ids[1]])), constant(1, len(charts[ids[1]])))),
                "forward-backward transition is not identity")
    decoders = [members[route]["decoders"][index] for index, route in enumerate(routes)]
    lipschitz = [members[route]["lipschitz"][index] for index, route in enumerate(routes)]
    errors = [members[route]["errors"][index] for index, route in enumerate(routes)]
    expected = expected_metrics(decoders, lipschitz, errors, tolerance,
                                max(len(charts[identifier]) for identifier in ids), profile["switch_cost"])
    verify_metrics(record, expected)
    if "decoders" in record:
        require(len(record["decoders"]) == len(decoders), "atlas decoder count mismatch")
        for index, raw in enumerate(record["decoders"]):
            require(poly(raw, len(members[routes[index]]["mapping"])) == decoders[index],
                    "atlas decoder differs from routed member")
    if "minimal_degree" in record:
        require(record["minimal_degree"] == all(member["record"]["minimal_degree"] for member in members),
                "incorrect atlas minimum-degree flag")
    # All routed observations are read. A combined quantization witness must agree
    # in every active chart, not merely the chart used by the differing observable.
    mapping = members[0]["mapping"] + members[1]["mapping"]
    verify_resolution(record, expected, mapping, observables, n, boxes, constraints, profile, tolerance)
    return dict(expected, record=record, mapping=mapping, decoders=decoders,
                eligible=record["resolution"] == "CERTIFIED", charts=ids, routes=routes,
                inverses=inverses, transitions=(forward, backward))


def chart_has_inverse(mapping, decoder_cap, source_cap, n, boxes):
    if len(mapping) != n or max([1] + [degree(p) for pair in mapping for p in pair]) > source_cap:
        return False
    try:
        bounds_for(mapping, boxes, Fraction(0))
    except InvalidCertificate:
        return False
    inverse = []
    for i in range(n):
        found = decoder_solution(mapping, variable(i, n), decoder_cap, n)
        if found is None:
            return False
        inverse.append((found, constant(1, len(mapping))))
    try:
        verify_two_sided(mapping, inverse, n)
        return True
    except InvalidCertificate:
        return False


def check_rows(data, output, n, boxes, constraints, tasks, profiles, charts, caps):
    records = output.get("rows")
    require(isinstance(records, list), "missing rows")
    dense = not constraints and any(all(low < high for low, high in box) for box in boxes)
    singles = {}
    models = {}
    atlas_records = []
    descriptor_ids = {}
    id_descriptors = {}
    for record in records:
        base_fields = ("task", "profile", "candidate", "kind", "status")
        computed_fields = ("decoders", "bounds", "lipschitz", "errors", "margin", "degree", "work",
                           "dimension", "quality", "resolution", "minimal_degree", "quantization_collision")
        if record.get("kind") == "atlas":
            allowed = base_fields + computed_fields + ("charts", "routes", "members", "inverses", "transitions")
        elif record.get("status") == "CERTIFIED":
            allowed = base_fields + computed_fields + ("chart",)
        else:
            evidence = ("collision",) if record.get("status") == "FIBRE_COLLISION" else ("reason",)
            allowed = base_fields + ("chart", "resolution", "quantization_collision") + evidence
            if "resolution" in record:
                require(record["resolution"] == "IMPOSSIBLE" and "quantization_collision" in record,
                        "unranked resolution claim needs its own collision witness")
        only_keys(record, allowed, "candidate row")
        task, profile, identifier = record.get("task"), record.get("profile"), record.get("candidate")
        require(task in tasks and profile in profiles and isinstance(identifier, str), "invalid row identifiers")
        key = task, profile, identifier
        require(key not in models, "duplicate candidate row")
        models[key] = None
        if record.get("kind") == "single":
            single_key = task, profile, record.get("chart")
            require(single_key not in singles, "duplicate single chart row")
            model = check_single(record, n, boxes, constraints, tasks, profiles, charts, caps, dense)
            singles[single_key] = model
            models[key] = model
            descriptor = ("single", record["chart"])
        elif record.get("kind") == "atlas":
            atlas_records.append(record)
            require(isinstance(record.get("charts"), list) and isinstance(record.get("routes"), list),
                    "missing atlas descriptor")
            descriptor = ("atlas", tuple(record["charts"]), tuple(record["routes"]))
        else:
            raise InvalidCertificate("invalid candidate kind")
        require(descriptor_ids.get(descriptor, identifier) == identifier,
                "candidate identity changes across tasks/profiles")
        require(id_descriptors.get(identifier, descriptor) == descriptor,
                "candidate id denotes multiple chart choices")
        descriptor_ids[descriptor] = identifier
        id_descriptors[identifier] = descriptor
    require(set(singles) == set(product(tasks, profiles, charts)), "missing single chart row")
    actual_atlases = set()
    for record in atlas_records:
        model = check_atlas(record, n, boxes, constraints, tasks, profiles, charts, singles)
        models[(record["task"], record["profile"], record["candidate"])] = model
        key = record["task"], record["profile"], tuple(record["charts"]), tuple(record["routes"])
        require(key not in actual_atlases, "duplicate atlas route")
        actual_atlases.add(key)
    expected_atlases = set()
    if data.get("atlas", False):
        inverse_possible = {identifier: chart_has_inverse(mapping, caps[0], caps[1], n, boxes)
                            for identifier, mapping in charts.items()}
        for first, second in combinations(charts, 2):
            if not inverse_possible[first] or not inverse_possible[second]:
                continue
            for task, profile in product(tasks, profiles):
                if any(singles[(task, profile, identifier)]["record"]["status"] != "CERTIFIED"
                       for identifier in (first, second)):
                    continue
                for route in product((0, 1), repeat=len(tasks[task][0])):
                    if set(route) == {0, 1}:
                        expected_atlases.add((task, profile, (first, second), route))
    require(actual_atlases == expected_atlases, "atlas candidate enumeration is incomplete or undeclared")
    return models, singles, dense


def unique_records(records, key, message):
    require(isinstance(records, list), message)
    values = [key(record) for record in records]
    require(len(set(values)) == len(values), "duplicate " + message)
    return set(values)


def check_comparisons(output, tasks, profiles, models):
    expected_frontiers = {}
    expected_dominance = set()
    for task, profile in product(tasks, profiles):
        group = {candidate: model for (t, p, candidate), model in models.items() if (t, p) == (task, profile)}
        eligible = {candidate: model for candidate, model in group.items() if model["eligible"]}
        for better, worse in product(eligible, repeat=2):
            if compare_quality(eligible[better]["quality"], eligible[worse]["quality"]):
                expected_dominance.add((task, profile, better, worse))
        frontier = {candidate for candidate in eligible
                    if not any((task, profile, better, candidate) in expected_dominance for better in eligible)}
        complete = all(model["record"]["status"] != "INCONCLUSIVE" and
                       not (model["record"]["status"] == "CERTIFIED" and
                            model["record"]["resolution"] == "INCONCLUSIVE") for model in group.values())
        expected_frontiers[(task, profile)] = frontier, complete
    actual = {}
    for record in output.get("frontiers", []):
        only_keys(record, ("task", "profile", "candidates", "complete"), "frontier")
        key = record.get("task"), record.get("profile")
        require(key in expected_frontiers and key not in actual, "invalid or duplicate frontier")
        require(isinstance(record.get("candidates"), list)
                and len(set(record["candidates"])) == len(record["candidates"]), "invalid frontier candidate list")
        require(type(record.get("complete")) is bool, "frontier completeness must be boolean")
        actual[key] = set(record["candidates"]), record["complete"]
    require(actual == expected_frontiers, "incorrect Pareto frontier or completeness")
    for record in output.get("dominance", []):
        only_keys(record, ("task", "profile", "better", "worse"), "dominance")
    actual_dominance = unique_records(output.get("dominance"),
        lambda record: (record["task"], record["profile"], record["better"], record["worse"]), "dominance records")
    require(actual_dominance == expected_dominance, "incorrect strict Pareto dominance")
    expected_flips = set()
    for task in tasks:
        for first, second in combinations(profiles, 2):
            for t, p, better, worse in expected_dominance:
                if t == task and p == first and (task, second, worse, better) in expected_dominance:
                    expected_flips.add((task, first, second, better, worse))
    for record in output.get("flips", []):
        only_keys(record, ("task", "first_profile", "second_profile", "first_winner", "second_winner"), "flip")
    actual_flips = unique_records(output.get("flips"),
        lambda record: (record["task"], record["first_profile"], record["second_profile"],
                        record["first_winner"], record["second_winner"]), "flip records")
    require(actual_flips == expected_flips, "incorrect modality flip records")
    # The declared divergence compares all nonempty task frontiers per profile.
    expected_divergences = {}
    for profile in profiles:
        selected = [task for task in tasks if expected_frontiers[(task, profile)][0]]
        if len(selected) >= 2 and all(expected_frontiers[(task, profile)][1] for task in selected):
            common = set.intersection(*(expected_frontiers[(task, profile)][0] for task in selected))
            if not common:
                expected_divergences[profile] = selected
    actual_divergences = {}
    for record in output.get("task_divergences", []):
        only_keys(record, ("profile", "tasks", "frontiers", "common"), "task divergence")
        profile = record.get("profile")
        require(profile in expected_divergences and profile not in actual_divergences,
                "invalid or duplicate task divergence")
        require(record.get("tasks") == expected_divergences[profile], "incorrect divergence task list")
        require(record.get("common") == [], "false empty frontier intersection")
        require(isinstance(record.get("frontiers"), list)
                and len(record["frontiers"]) == len(record["tasks"]), "divergence frontier count mismatch")
        for task, candidates in zip(record["tasks"], record["frontiers"]):
            require(isinstance(candidates, list) and len(candidates) == len(set(candidates))
                    and set(candidates) == expected_frontiers[(task, profile)][0], "incorrect divergence frontier")
        actual_divergences[profile] = record["tasks"]
    require(actual_divergences == expected_divergences, "missing task divergence certificate")
    return expected_frontiers, expected_dominance


def verify_universal(data, output, n, boxes, constraints, tasks, profiles, charts, models, dense):
    records = output.get("universal")
    require(isinstance(records, list), "missing universal certificate list")
    seen = set()
    for record in records:
        kind = record.get("type")
        schemas = {
            "affine_decoder_rank": ("type", "tasks", "rank", "minimum_coordinates"),
            "task_jacobian_rank": ("type", "tasks", "point", "rank", "minimum_continuous_coordinates"),
            "shear_atlas_bound": ("type", "family", "task", "profile", "parameters", "radius",
                                  "single_degree_lower", "single_work_lower", "single_lipschitz_lower",
                                  "single_margin_upper", "atlas_candidate", "switch_cost"),
        }
        require(kind in schemas, "unsupported universal certificate type")
        only_keys(record, schemas[kind], "universal certificate")
        require(dense, "universal ambient lower bound needs a full-dimensional source rectangle")
        if kind in ("affine_decoder_rank", "task_jacobian_rank"):
            require(record.get("tasks") == list(tasks), "rank certificate task list differs from declared tasks")
            observables = [value for group, _ in tasks.values() for value in group]
            if kind == "affine_decoder_rank":
                rank = polynomial_rank([constant(1, n)] + observables)
                require(integer(record.get("rank")) == rank, "incorrect affine function-space rank")
                require(integer(record.get("minimum_coordinates")) == rank - 1,
                        "incorrect affine decoder dimension lower bound")
            else:
                raw_point = record.get("point")
                require(isinstance(raw_point, list) and len(raw_point) == n, "invalid Jacobian point")
                point = list(map(rational, raw_point))
                require(any(all(low < x < high for x, (low, high) in zip(point, box)) for box in boxes),
                        "Jacobian witness is not strictly interior to a source rectangle")
                require(point_in_domain(point, boxes, constraints), "Jacobian point is outside source")
                jacobian = [[p_eval(p_derivative(value, i), point) for i in range(n)] for value in observables]
                rank = matrix_rank(jacobian)
                require(integer(record.get("rank")) == rank, "incorrect evaluated task Jacobian rank")
                require(integer(record.get("minimum_continuous_coordinates")) == rank,
                        "incorrect continuous coordinate lower bound")
            identity = (kind,)
        elif kind == "shear_atlas_bound":
            require(n == 2 and len(boxes) == 1 and not constraints,
                    "shear universal bound needs one full rectangle in two variables")
            family_name = record.get("family")
            candidates = [family for index, family in enumerate(data.get("families", []))
                          if family.get("id", "family" + str(index)) == family_name]
            require(len(candidates) == 1, "unknown or ambiguous universal shear family")
            family = candidates[0]
            require(family.get("kind") == "quadratic_shear" and "interval" in family,
                    "universal shear certificate lacks a continuous parameter interval")
            i, j = integer(family["i"]), integer(family["j"])
            require(i != j and i < n and j < n, "invalid shear axes")
            interval = list(map(rational, family["interval"]))
            require(len(interval) == 2 and interval[0] < interval[1], "invalid continuous shear interval")
            b0, b1 = interval
            require(list(map(rational, record.get("parameters", []))) == interval,
                    "shear certificate parameter endpoints differ from family interval")
            parameters = list(map(rational, family["parameters"]))
            require(b0 in parameters and b1 in parameters, "endpoint charts are not declared candidates")
            radius = rational(record.get("radius"))
            require(radius > 0 and boxes[0][i] == (-radius, radius), "incorrect symmetric source radius")
            task, profile_id = record.get("task"), record.get("profile")
            require(task in tasks and profile_id in profiles, "unknown shear task or profile")
            observables, tolerance = tasks[task]
            expected_observables = [p_add(variable(j, n), p_scale(p_power(variable(i, n), 2, n), -b))
                                    for b in interval]
            require(observables == expected_observables, "task is not the declared pair of shear endpoint coordinates")
            profile = profiles[profile_id]
            require(profile.get("sensor", "identity") == "identity", "shear bound needs identity sensor")
            switch = profile["switch_cost"]
            require(switch <= 2 and rational(record.get("switch_cost")) == switch,
                    "switch cost exceeds the continuous dominance threshold")
            lower = 1 + (b1 - b0) * (radius + profile["h"] / 2)
            margin_upper = tolerance - profile["h"] * lower / 2
            require(integer(record.get("single_degree_lower")) == 2, "incorrect shear degree lower bound")
            require(rational(record.get("single_work_lower")) == 4, "incorrect shear work lower bound")
            require(rational(record.get("single_lipschitz_lower")) == lower,
                    "incorrect continuous shear conditioning bound")
            require(rational(record.get("single_margin_upper")) == margin_upper,
                    "incorrect continuous shear margin bound")
            key = task, profile_id, record.get("atlas_candidate")
            require(key in models, "universal atlas candidate is absent")
            atlas = models[key]
            require(atlas["record"]["kind"] == "atlas" and atlas["eligible"],
                    "universal atlas must be resolution-certified")
            require(atlas["degree"] == 1 and atlas["work"] == 2 + switch
                    and atlas["lipschitz"] == [Fraction(1), Fraction(1)],
                    "universal atlas has incorrect routed costs or conditioning")
            lower_quality = [Fraction(0), Fraction(0), Fraction(2), Fraction(4), Fraction(2),
                             lower, -margin_upper]
            require(compare_quality(atlas["quality"], lower_quality),
                    "atlas does not dominate the universal lower-quality bound")
            identity = kind, family_name, task, profile_id
        else:
            raise InvalidCertificate("unsupported universal certificate type")
        require(identity not in seen, "duplicate universal certificate")
        seen.add(identity)
    if dense:
        require(("affine_decoder_rank",) in seen and ("task_jacobian_rank",) in seen,
                "missing universal rank certificates for dense source")
    else:
        require(not records, "universal certificates unsupported for this constrained source")


def _check(data, certificate):
    require(isinstance(data, dict) and isinstance(certificate, dict), "input and certificate must be mappings")
    only_keys(certificate, ("version", "id", "scope", "charts", "chart_analysis", "rows", "frontiers",
                            "dominance", "flips", "task_divergences", "universal"), "output certificate")
    no_floats(data, "input")
    no_floats(certificate, "certificate")
    require(certificate.get("version") == 1, "unsupported certificate version")
    require(certificate.get("id") == data.get("id", ""), "certificate subject id mismatch")
    n, boxes, constraints, tasks, profiles, caps = parse_input(data)
    charts = parse_charts(data, certificate, n)
    raw_analysis(data, certificate, n, boxes, constraints, tasks, charts, caps)
    models, _, dense = check_rows(data, certificate, n, boxes, constraints, tasks, profiles, charts, caps)
    check_comparisons(certificate, tasks, profiles, models)
    verify_universal(data, certificate, n, boxes, constraints, tasks, profiles, charts, models, dense)
    return True


def check(data, certificate):
    """Return True iff every supplied exact mathematical certificate verifies.

    A failed bounded search is never promoted to an impossibility proof. Source
    membership, polynomial identities, natural interval enclosures, derivative
    bounds, work, chart transitions, and all reported Pareto comparisons are
    recomputed independently. Invalid data or an unverified assertion raises
    InvalidCertificate (a ValueError subclass).
    """
    try:
        return _check(data, certificate)
    except InvalidCertificate:
        raise
    except (KeyError, TypeError, IndexError, ZeroDivisionError, OverflowError) as exc:
        raise InvalidCertificate("malformed mathematical certificate: " + str(exc)) from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="input subject JSON")
    parser.add_argument("output", help="engine certificate JSON")
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as handle:
            data = json.load(handle)
        with open(args.output, encoding="utf-8") as handle:
            certificate = json.load(handle)
        check(data, certificate)
    except (OSError, ValueError) as exc:
        print("INVALID: " + str(exc), file=sys.stderr)
        return 1
    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
