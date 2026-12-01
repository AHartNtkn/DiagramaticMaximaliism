"""Finite geometric constructions for formal counts and local tiling rules.

The public entry point is ``discover(claim, disabled=frozenset())``.  No branch
reads a claim title, benchmark identifier, or sequence name.  Every successful
certificate is a finite dissection or a finite frontier graph with an exact
matrix identity.  Numerical instances are used only to find counterexamples.

Scalar expressions are integers, rational strings, variable names, or lists
``['add', ...]``, ``['mul', ...]``, ``['pow', expression, exponent]``, and
``['sum', index, lower, upper, expression]``.  Tiling shapes are lists of
integer ``[dx, dy]`` offsets.  The finite frontier grammar admits nonnegative
offsets in two consecutive columns, with the anchor ``[0, 0]`` present.
"""

from __future__ import annotations

from fractions import Fraction
from itertools import product
import json
from math import isqrt
import re
from typing import Any


RULES = ("R_NORMALIZE", "R_PARTITION", "R_INDUCTION")
MAX_PROFILE_HEIGHT = 6
MAX_AXIS_SEGMENTS = 64
MAX_COUNTEREXAMPLE_INSTANCES = 4096
_NUMBER = re.compile(r"^-?\d+(?:/\d+)?$")
_NAME = re.compile(r"[A-Za-z][A-Za-z0-9_]*\Z", re.ASCII)


class OutsideGrammar(ValueError):
    """The finite implemented grammar has no applicable construction."""


def _number(value: Any) -> Fraction | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, str) and _NUMBER.fullmatch(value):
        return Fraction(value)
    return None


def _clean(poly: dict[tuple, Fraction]) -> dict[tuple, Fraction]:
    return {monomial: value for monomial, value in poly.items() if value}


def _plus(a: dict, b: dict) -> dict:
    result = dict(a)
    for monomial, value in b.items():
        result[monomial] = result.get(monomial, Fraction(0)) + value
    return _clean(result)


def _times(a: dict, b: dict) -> dict:
    result: dict[tuple, Fraction] = {}
    for monomial_a, value_a in a.items():
        for monomial_b, value_b in b.items():
            exponents = dict(monomial_a)
            for variable, exponent in monomial_b:
                exponents[variable] = exponents.get(variable, 0) + exponent
            monomial = tuple(sorted(exponents.items()))
            result[monomial] = result.get(monomial, Fraction(0)) + value_a * value_b
    return _clean(result)


def _poly(expression: Any) -> dict[tuple, Fraction]:
    scalar = _number(expression)
    if scalar is not None:
        return {(): scalar} if scalar else {}
    if isinstance(expression, str):
        return {((expression, 1),): Fraction(1)}
    if not isinstance(expression, list) or not expression:
        raise OutsideGrammar("Malformed scalar expression.")
    operation, *arguments = expression
    if operation == "add" and arguments:
        result: dict = {}
        for argument in arguments:
            result = _plus(result, _poly(argument))
        return result
    if operation == "mul" and arguments:
        result = {(): Fraction(1)}
        for argument in arguments:
            result = _times(result, _poly(argument))
        return result
    if operation == "pow" and len(arguments) == 2:
        base, exponent = arguments
        if not isinstance(exponent, int) or isinstance(exponent, bool) or not 0 <= exponent <= 32:
            raise OutsideGrammar("Polynomial exponents must be integers from 0 through 32.")
        factor = _poly(base)
        result = {(): Fraction(1)}
        for _ in range(exponent):
            result = _times(result, factor)
        return result
    raise OutsideGrammar("This construction requires a polynomial scalar expression.")


def evaluate(expression: Any, assignment: dict[str, Any]) -> Fraction:
    """Evaluate a formal count exactly; sums use their explicitly finite range."""
    scalar = _number(expression)
    if scalar is not None:
        return scalar
    if isinstance(expression, str):
        if expression not in assignment:
            raise OutsideGrammar("Unbound count variable: " + expression)
        return Fraction(assignment[expression])
    if not isinstance(expression, list) or not expression:
        raise OutsideGrammar("Malformed count expression.")
    operation, *arguments = expression
    if operation == "add" and arguments:
        return sum((evaluate(argument, assignment) for argument in arguments), Fraction(0))
    if operation == "mul" and arguments:
        result = Fraction(1)
        for argument in arguments:
            result *= evaluate(argument, assignment)
        return result
    if operation == "pow" and len(arguments) == 2:
        base, exponent = arguments
        if not isinstance(exponent, int) or isinstance(exponent, bool) or not 0 <= exponent <= 32:
            raise OutsideGrammar("Unsupported count exponent.")
        return evaluate(base, assignment) ** exponent
    if operation == "sum" and len(arguments) == 4:
        index, lower, upper, body = arguments
        if not isinstance(index, str):
            raise OutsideGrammar("A sum index must be a variable name.")
        start, stop = evaluate(lower, assignment), evaluate(upper, assignment)
        if start.denominator != 1 or stop.denominator != 1:
            raise OutsideGrammar("A count sum needs integral endpoints.")
        if stop - start > 10000:
            raise OutsideGrammar("Finite witness evaluation exceeds the declared 10001-row limit.")
        return sum(
            (evaluate(body, dict(assignment, **{index: value})) for value in range(int(start), int(stop) + 1)),
            Fraction(0),
        )
    if operation in ("floordiv", "mod") and len(arguments) == 2:
        numerator, denominator = (evaluate(argument, assignment) for argument in arguments)
        if numerator.denominator != 1 or denominator.denominator != 1 or denominator <= 0:
            raise OutsideGrammar("Euclidean division needs integral arguments and a positive divisor.")
        quotient, remainder = divmod(int(numerator), int(denominator))
        return Fraction(quotient if operation == "floordiv" else remainder)
    raise OutsideGrammar("Unsupported count operation: " + str(operation))


def _linear(expression: Any, variable: str) -> tuple[Fraction, Fraction]:
    polynomial = _poly(expression)
    allowed = {(), ((variable, 1),)}
    if not set(polynomial).issubset(allowed):
        raise OutsideGrammar("A border row must have affine length in its row index.")
    return polynomial.get(((variable, 1),), Fraction(0)), polynomial.get((), Fraction(0))


def _validate_count_claim(claim: dict) -> None:
    domains = claim.get("variables", {})
    if not isinstance(domains, dict) or any(not isinstance(name, str) or not _NAME.fullmatch(name) for name in domains):
        raise OutsideGrammar("Input variables must match [A-Za-z][A-Za-z0-9_]*; @ names are reserved map binders.")

    def visit(expression: Any, bound: set[str]) -> None:
        if _number(expression) is not None:
            return
        if isinstance(expression, str):
            if not _NAME.fullmatch(expression) or expression not in bound:
                raise OutsideGrammar("Every input variable must be declared or bound by its finite sum.")
            return
        if not isinstance(expression, list) or not expression:
            raise OutsideGrammar("Malformed input count expression.")
        operation, *arguments = expression
        if operation in ("add", "mul") and arguments:
            for argument in arguments:
                visit(argument, bound)
            return
        if operation == "pow" and len(arguments) == 2:
            base, exponent = arguments
            if type(exponent) is not int or not 0 <= exponent <= 32:
                raise OutsideGrammar("Input count exponents must be integers from 0 through 32.")
            visit(base, bound)
            return
        if operation == "sum" and len(arguments) == 4:
            index, lower, upper, body = arguments
            if not isinstance(index, str) or not _NAME.fullmatch(index):
                raise OutsideGrammar("A sum index must match [A-Za-z][A-Za-z0-9_]*.")
            visit(lower, bound)
            visit(upper, bound)
            visit(body, bound | {index})
            return
        raise OutsideGrammar("Unsupported input count expression constructor.")

    for side in ("left", "right"):
        visit(claim["conclusion"][side], set(domains))


def _line(a: int, b: int, variable: Any) -> list:
    return ["add", ["mul", a, variable], b]


def _subtract(left: Any, right: Any) -> list:
    return ["add", left, ["mul", -1, right]]


def _prefix(variables: list[str], length: int) -> Any:
    if length == 0:
        return 0
    if length == 1:
        return variables[0]
    return ["add", *variables[:length]]


def _outcome(status: str, certificate: dict | None, trace: list, **extra: Any) -> dict:
    result = {"status": status, "certificate": certificate, "trace": trace,
              "rules_used": list(dict.fromkeys(step["rule"] for step in trace))}
    result.update(extra)
    return result


def _unknown(reason: str, trace: list | None = None) -> dict:
    return _outcome("unknown", None, trace or [], reason=reason,
                    diagnostic="No certificate was found in the enabled finite grammar; this is not a mathematical non-existence claim.")


def _extract_sum(expression: Any) -> tuple[int, str, str, Any]:
    factors: list[Any] = []

    def collect(term: Any) -> None:
        if isinstance(term, list) and term and term[0] == "mul":
            for factor in term[1:]:
                collect(factor)
        else:
            factors.append(term)

    collect(expression)
    multiplicity = 1
    summations = []
    for factor in factors:
        scalar = _number(factor)
        if scalar is not None:
            if scalar.denominator != 1 or scalar < 1:
                raise OutsideGrammar("Border copy multiplicity must be a positive integer.")
            multiplicity *= int(scalar)
        elif isinstance(factor, list) and len(factor) == 5 and factor[0] == "sum":
            summations.append(factor)
        else:
            raise OutsideGrammar("A border source must be a constant number of copies of one finite sum.")
    if len(summations) != 1:
        raise OutsideGrammar("A border source requires exactly one finite sum.")
    _, index, lower, parameter, body = summations[0]
    if type(lower) is not int or lower != 1 or not isinstance(index, str) or not isinstance(parameter, str) or index == parameter:
        raise OutsideGrammar("The border grammar requires sum(index, 1, parameter, body).")
    return multiplicity, index, parameter, body


def _rectangle_factors(expression: Any, variable: str) -> tuple[int, int, int, int]:
    polynomial = _poly(expression)
    if not set(polynomial).issubset({(), ((variable, 1),), ((variable, 2),)}):
        raise OutsideGrammar("A growing rectangle target must be univariate and quadratic.")
    q0 = polynomial.get((), Fraction(0))
    q1 = polynomial.get(((variable, 1),), Fraction(0))
    q2 = polynomial.get(((variable, 2),), Fraction(0))
    if q0 or q1 < 0 or q2 <= 0 or any(q.denominator != 1 for q in (q1, q2)):
        raise OutsideGrammar("The border grammar requires nonnegative integral affine sides and an empty initial rectangle.")
    linear, quadratic = int(q1), int(q2)
    candidates = []
    for a in range(1, isqrt(quadratic) + 1):
        if quadratic % a:
            continue
        for first in sorted({a, quadratic // a}):
            second = quadratic // first
            if linear % first == 0:
                candidates.append((first, 0, second, linear // first))
            if linear % second == 0:
                candidates.append((first, linear // second, second, 0))
    if not candidates:
        raise OutsideGrammar("No integral affine rectangle factorization was found.")
    return min(candidates, key=lambda sides: (sum(sides), sides[1], sides))


def _border(claim: dict, source_side: str) -> dict:
    conclusion = claim["conclusion"]
    target_side = "right" if source_side == "left" else "left"
    multiplicity, index, parameter, body = _extract_sum(conclusion[source_side])
    domains = claim.get("variables", {})
    if domains.get(parameter) not in ("positive_integer", "nonnegative_integer"):
        raise OutsideGrammar("Border sums require an integer parameter with lower bound zero or one.")
    slope, intercept = _linear(body, index)
    if slope.denominator != 1 or intercept.denominator != 1 or slope < 0 or slope + intercept < 0:
        raise OutsideGrammar("Every source row length must be a nonnegative integer for all positive row indices.")
    a, b, c, d = _rectangle_factors(conclusion[target_side], parameter)
    if multiplicity * slope != 2 * a * c or multiplicity * intercept != a * d + b * c - a * c:
        raise OutsideGrammar("The source row count does not equal the target rectangle's exact border difference.")
    previous = ["add", index, -1]
    length_now = _line(a, b, index)
    height_now = _line(c, d, index)
    length_previous = _line(a, b, previous)
    height_previous = _line(c, d, previous)
    cut = ["mul", a, height_now]
    remaining = _subtract("@z", cut)
    pieces = [
        {"name": "right", "size": [a, height_now], "offset": [length_previous, 0],
         "interval": [0, cut],
         "forward": [["add", length_previous, ["mod", "@z", a]], ["floordiv", "@z", a]],
         "inverse": ["add", ["mul", a, "@y"], _subtract("@x", length_previous)]},
        {"name": "top", "size": [length_previous, c], "offset": [0, height_previous],
         "interval": [cut, ["mul", multiplicity, body]],
         "forward": [["floordiv", remaining, c], ["add", height_previous, ["mod", remaining, c]]],
         "inverse": ["add", cut, ["mul", c, "@x"], _subtract("@y", height_previous)]},
    ]
    certificate = {
        "type": "lattice_border", "source_side": source_side, "parameter": parameter,
        "source": {"multiplicity": multiplicity, "index": index, "lower": 1, "upper": parameter, "body": body},
        "axes": [[a, b], [c, d]], "cut": cut,
        "copy_flatten": {
            "forward": ["add", ["mul", "@copy", body], "@tile"],
            "inverse": [["floordiv", "@z", body], ["mod", "@z", body]],
            "empty_when_body_zero": True,
        },
        "pieces": pieces,
        "base_rectangle": [b, d],
        "scope": {"parameter_lower_bound": 0 if domains[parameter] == "nonnegative_integer" else 1,
                  "boundary_convention": "half_open_integer_cells",
                  "induction": "R(k) is the disjoint union of R(k-1), the right strip, and the top strip."},
    }
    trace = [
        {"rule": "R_NORMALIZE", "trigger": "Compare one indexed source row with the exact forward area difference.",
         "derived": {"row_coefficients": [int(slope), int(intercept)], "rectangle_axes": certificate["axes"],
                     "border_coefficients": [2 * a * c, a * d + b * c - a * c]}},
        {"rule": "R_PARTITION", "trigger": "The border difference is the sum of two nonnegative strip areas.",
         "derived": {"cut": cut, "pieces": pieces, "copy_flatten": certificate["copy_flatten"]}},
        {"rule": "R_INDUCTION", "trigger": "The initial rectangle has zero area and each new row bijects to its new border.",
         "derived": {"base_rectangle": [b, d], "uniform_parameter": parameter}},
    ]
    return _outcome("proved", certificate, trace)


def border_forward(certificate: dict, k: int, copy: int, tile: int) -> tuple[int, int]:
    """Evaluate the certified uniform source-to-rectangle map."""
    source = certificate["source"]
    row_length = int(evaluate(source["body"], {source["index"]: k}))
    if k < 1 or not 0 <= copy < source["multiplicity"] or not 0 <= tile < row_length:
        raise ValueError("The source coordinates do not describe a source tile.")
    (a, b), (c, d) = certificate["axes"]
    z = copy * row_length + tile
    cut = a * (c * k + d)
    if z < cut:
        return a * (k - 1) + b + z % a, z // a
    z -= cut
    return z // c, c * (k - 1) + d + z % c


def border_inverse(certificate: dict, x: int, y: int) -> tuple[int, int, int]:
    """Evaluate the inverse without a search over rows or the parameter."""
    (a, b), (c, d) = certificate["axes"]
    if x < 0 or y < 0:
        raise ValueError("Rectangle coordinates must be nonnegative integers.")
    k = max(1, (x + 1 - b + a - 1) // a, (y + 1 - d + c - 1) // c)
    previous_length = a * (k - 1) + b
    previous_height = c * (k - 1) + d
    if x >= previous_length:
        z = a * y + x - previous_length
    else:
        z = a * (c * k + d) + c * x + y - previous_height
    source = certificate["source"]
    row_length = int(evaluate(source["body"], {source["index"]: k}))
    if row_length <= 0:
        raise ValueError("This rectangle coordinate has no source row.")
    copy, tile = divmod(z, row_length)
    return k, copy, tile


def _axis_variables(expression: Any, domains: dict[str, str]) -> list[str]:
    polynomial = _poly(expression)
    variables = []
    legal_domains = {"positive_integer", "nonnegative_integer", "positive_real", "nonnegative_real"}
    for monomial, coefficient in sorted(polynomial.items()):
        if len(monomial) != 1 or monomial[0][1] != 1 or coefficient.denominator != 1 or coefficient <= 0:
            raise OutsideGrammar("Grid axes must be positive integral combinations of nonnegative dimensions.")
        name = monomial[0][0]
        if domains.get(name) not in legal_domains:
            raise OutsideGrammar("Every grid dimension needs a declared nonnegative domain.")
        variables.extend([name] * int(coefficient))
        if len(variables) > MAX_AXIS_SEGMENTS:
            raise OutsideGrammar("The axis exceeds the declared 64-segment construction limit.")
    if not variables:
        raise OutsideGrammar("A grid axis must have at least one segment.")
    return variables


def _grid(claim: dict, source_side: str) -> dict:
    conclusion = claim["conclusion"]
    expression = conclusion[source_side]
    if not isinstance(expression, list):
        raise OutsideGrammar("The grid rule needs two explicit scalar factors.")
    if len(expression) == 3 and expression[0] == "pow" and expression[2] == 2:
        factors = [expression[1], expression[1]]
    elif len(expression) == 3 and expression[0] == "mul":
        factors = expression[1:]
    else:
        raise OutsideGrammar("The grid rule needs a square or a product of two linear forms.")
    domains = claim.get("variables", {})
    axes = [_axis_variables(factor, domains) for factor in factors]
    target_side = "right" if source_side == "left" else "left"
    if _poly(conclusion[target_side]) != _poly(expression):
        raise OutsideGrammar("The proposed dissection target has a nonzero area residual.")
    cuts = [[_prefix(axis, i) for i in range(len(axis) + 1)] for axis in axes]
    multiplicities: dict[tuple[str, str], int] = {}
    pieces = []
    for i, x_variable in enumerate(axes[0]):
        for j, y_variable in enumerate(axes[1]):
            pair = tuple(sorted((x_variable, y_variable)))
            target_copy = multiplicities.get(pair, 0)
            multiplicities[pair] = target_copy + 1
            swap = x_variable > y_variable
            local = [_subtract("@x", cuts[0][i]), _subtract("@y", cuts[1][j])]
            target_coordinates = ["@v", "@u"] if swap else ["@u", "@v"]
            pieces.append({
                "i": i, "j": j, "offset": [cuts[0][i], cuts[1][j]],
                "size": [x_variable, y_variable], "target_variables": list(pair),
                "target_copy": target_copy, "swap": swap,
                "forward": list(reversed(local)) if swap else local,
                "inverse": [["add", target_coordinates[0], cuts[0][i]],
                            ["add", target_coordinates[1], cuts[1][j]]],
            })
    target_multiplicities = [{"variables": list(pair), "count": count}
                             for pair, count in sorted(multiplicities.items())]
    discrete = all(domains[name].endswith("integer") for axis in axes for name in axis)
    certificate = {
        "type": "lattice_grid", "source_side": source_side, "axes": axes, "cuts": cuts,
        "pieces": pieces, "target_multiplicities": target_multiplicities,
        "measure": "cardinality" if discrete else "area",
        "scope": {"boundary_convention": "half_open", "zero_length_segments": "empty"},
    }
    trace = [
        {"rule": "R_NORMALIZE", "trigger": "Two nonnegative linear factors determine two lists of axis intervals.",
         "derived": {"axes": axes, "target_multiplicities": target_multiplicities}},
        {"rule": "R_PARTITION", "trigger": "Cartesian distributivity gives one rectangle for each pair of axis intervals.",
         "derived": {"cuts": cuts, "pieces": pieces}},
    ]
    return _outcome("proved", certificate, trace)


def _count_counterexample(claim: dict) -> dict | None:
    domains = claim.get("variables", {})
    if not isinstance(domains, dict) or not domains:
        return None
    names = sorted(domains)
    values = []
    for name in names:
        if domains[name] in ("positive_integer", "positive_real"):
            lower = 1
        elif domains[name] in ("nonnegative_integer", "nonnegative_real"):
            lower = 0
        else:
            return None
        values.append(range(lower, lower + 5))
    for attempt, coordinates in enumerate(product(*values)):
        if attempt >= MAX_COUNTEREXAMPLE_INSTANCES:
            break
        assignment = dict(zip(names, coordinates))
        try:
            left = evaluate(claim["conclusion"]["left"], assignment)
            right = evaluate(claim["conclusion"]["right"], assignment)
        except (OutsideGrammar, ZeroDivisionError, OverflowError):
            continue
        if left == right or min(left, right) < 0 or left.denominator != 1 or right.denominator != 1:
            continue
        left_count, right_count = int(left), int(right)
        matched = min(left_count, right_count)
        certificate = {
            "type": "tile_leftover", "assignment": assignment,
            "left_count": left_count, "right_count": right_count,
            "boards": {"left": [left_count, 1], "right": [right_count, 1]},
            "matched_count": matched,
            "unmatched": {"side": "left" if left_count > right_count else "right",
                          "first_cell": [matched, 0], "cell_count": abs(left_count - right_count)},
        }
        return _outcome("counterexample", certificate, [
            {"rule": "R_NORMALIZE", "trigger": "The exact two finite counts differ at a legal parameter assignment.",
             "derived": {"assignment": assignment, "left_count": left_count, "right_count": right_count}},
            {"rule": "R_PARTITION", "trigger": "Pair equal-position unit cells until the shorter strip ends.",
             "derived": certificate["unmatched"]},
        ])
    return None


def _validate_board(board: dict) -> tuple[int, list[list[tuple[int, int]]]]:
    height = board.get("height")
    if not isinstance(height, int) or isinstance(height, bool) or not 1 <= height <= MAX_PROFILE_HEIGHT:
        raise OutsideGrammar("The profile grammar admits board heights 1 through 6.")
    raw_tiles = board.get("tiles")
    if not isinstance(raw_tiles, list) or not raw_tiles:
        raise OutsideGrammar("A board needs at least one explicitly specified tile shape.")
    tiles = []
    seen_shapes = set()
    for raw_shape in raw_tiles:
        if not isinstance(raw_shape, list) or not raw_shape:
            raise OutsideGrammar("Every tile shape must have at least one cell.")
        shape = []
        for cell in raw_shape:
            if (not isinstance(cell, list) or len(cell) != 2 or
                any(not isinstance(coordinate, int) or isinstance(coordinate, bool) for coordinate in cell)):
                raise OutsideGrammar("Tile offsets must be integer pairs.")
            dx, dy = cell
            if dx not in (0, 1) or not 0 <= dy < height:
                raise OutsideGrammar("Tiles must fit two consecutive columns and use nonnegative vertical offsets.")
            shape.append((dx, dy))
        shape = sorted(shape)
        if (0, 0) not in shape or len(set(shape)) != len(shape) or tuple(shape) in seen_shapes:
            raise OutsideGrammar("Tile shapes need an anchor, distinct cells, and distinct shape definitions.")
        seen_shapes.add(tuple(shape))
        tiles.append(shape)
    if board.get("coloring") not in (None, "checkerboard"):
        raise OutsideGrammar("Only the explicit checkerboard rendering convention is supported.")
    return height, tiles


def profile_graph(board: dict) -> dict:
    """Enumerate all local first-empty-cell fillings, then retain useful states."""
    height, tiles = _validate_board(board)
    full = (1 << height) - 1
    all_edges = []
    for input_mask in range(1 << height):
        def fill(occupied: int, next_mask: int, placements: list[dict]) -> None:
            if occupied == full:
                all_edges.append({"from": input_mask, "to": next_mask, "placements": placements})
                return
            row = next(r for r in range(height) if not occupied & (1 << r))
            for tile_index, shape in enumerate(tiles):
                current_addition, next_addition = 0, 0
                legal = True
                for dx, dy in shape:
                    y = row + dy
                    if y >= height:
                        legal = False
                        break
                    bit = 1 << y
                    if dx == 0:
                        if occupied & bit:
                            legal = False
                            break
                        current_addition |= bit
                    else:
                        if next_mask & bit:
                            legal = False
                            break
                        next_addition |= bit
                if legal:
                    fill(occupied | current_addition, next_mask | next_addition,
                         placements + [{"tile": tile_index, "row": row}])

        fill(input_mask, 0, [])
    reachable, coreachable = {0}, {0}
    changed = True
    while changed:
        changed = False
        for edge in all_edges:
            if edge["from"] in reachable and edge["to"] not in reachable:
                reachable.add(edge["to"])
                changed = True
            if edge["to"] in coreachable and edge["from"] not in coreachable:
                coreachable.add(edge["from"])
                changed = True
    states = sorted(reachable & coreachable)
    active = set(states)
    edges = [edge for edge in all_edges if edge["from"] in active and edge["to"] in active]
    edges.sort(key=lambda edge: (edge["from"], edge["to"], json.dumps(edge["placements"], sort_keys=True)))
    indices = {state: index for index, state in enumerate(states)}
    adjacency = [[0 for _ in states] for _ in states]
    for edge in edges:
        adjacency[indices[edge["from"]]][indices[edge["to"]]] += 1
    return {"states": states, "edges": edges, "adjacency": adjacency}


def _identity(size: int) -> list[list[int]]:
    return [[int(i == j) for j in range(size)] for i in range(size)]


def _matmul(left: list[list[int]], right: list[list[int]]) -> list[list[int]]:
    size = len(left)
    return [[sum(left[i][k] * right[k][j] for k in range(size)) for j in range(size)] for i in range(size)]


def profile_counts(graph: dict, maximum_width: int) -> list[int]:
    """Exact finite counts; the universal theorem uses the matrix certificate."""
    if maximum_width < 0:
        return []
    states, matrix = graph["states"], graph["adjacency"]
    zero = states.index(0)
    vector = [int(i == zero) for i in range(len(states))]
    counts = []
    for width in range(maximum_width + 1):
        counts.append(vector[zero])
        if width < maximum_width:
            vector = [sum(vector[i] * matrix[i][j] for i in range(len(states))) for j in range(len(states))]
    return counts


def _profile_leftover(claim: dict, graph: dict, initial: list[int], coefficients: list[int]) -> dict | None:
    order, dimension = len(coefficients), len(graph["states"])
    maximum = order + dimension
    counts = profile_counts(graph, maximum)
    claimed = []
    for n in range(maximum + 1):
        claimed.append(initial[n] if n < order else sum(coefficients[i - 1] * claimed[n - i] for i in range(1, order + 1)))
        if counts[n] == claimed[n]:
            continue
        if claimed[n] < 0:
            return _unknown("At width " + str(n) + " the proposed recurrence count is " + str(claimed[n]) +
                            "; the unsigned leftover geometry does not support negative target counts.")
        matched = min(counts[n], claimed[n])
        certificate = {
            "type": "profile_leftover", "n": n, "actual_count": counts[n], "claimed_count": claimed[n],
            "counts": counts[:n + 1], "claimed_counts": claimed[:n + 1],
            "matched_count": max(0, matched),
            "unmatched": {"side": "actual" if counts[n] > claimed[n] else "claimed",
                          "first_cell": [max(0, matched), 0], "cell_count": abs(counts[n] - claimed[n])},
            "board_size": [n, claim["board"]["height"]],
        }
        return _outcome("counterexample", certificate, [
            {"rule": "R_PARTITION", "trigger": "Local exhaustive placements give a finite board count.",
             "derived": {"n": n, "actual_count": counts[n]}},
            {"rule": "R_NORMALIZE", "trigger": "The proposed initial value or recurrence gives a different exact count.",
             "derived": {"claimed_count": claimed[n], "unmatched": certificate["unmatched"]}},
        ])
    return None


def _tiling(claim: dict, disabled: frozenset[str]) -> dict:
    if "R_PARTITION" in disabled or "R_NORMALIZE" in disabled:
        return _unknown("The local profile partition or exact matrix rule is disabled.")
    board, conclusion = claim.get("board", {}), claim.get("conclusion", {})
    parameter = board.get("length")
    if not isinstance(parameter, str) or not _NAME.fullmatch(parameter) or claim.get("variables", {}).get(parameter) != "nonnegative_integer":
        raise OutsideGrammar("A tiling width requires a nonnegative integer parameter, including the empty board.")
    coefficients, initial = conclusion.get("coefficients"), conclusion.get("initial")
    if (not isinstance(coefficients, list) or not coefficients or not isinstance(initial, list) or
        len(initial) != len(coefficients) or
        any(not isinstance(value, int) or isinstance(value, bool) for value in coefficients + initial) or
        any(value < 0 for value in initial)):
        raise OutsideGrammar("A recurrence needs integer coefficients and one nonnegative initial count per coefficient.")
    if len(coefficients) > 16:
        raise OutsideGrammar("The matrix certificate grammar supports recurrence orders through 16.")
    graph = profile_graph(board)
    counterexample = _profile_leftover(claim, graph, initial, coefficients)
    if counterexample is not None:
        return counterexample
    if "R_INDUCTION" in disabled:
        return _unknown("The recurrence induction rule is disabled.", [
            {"rule": "R_PARTITION", "trigger": "Enumerate the first empty cell in every finite column profile.", "derived": graph},
        ])
    order, size = len(coefficients), len(graph["states"])
    powers = [_identity(size)]
    for _ in range(order):
        powers.append(_matmul(powers[-1], graph["adjacency"]))
    linear_combination = [[sum(coefficients[i - 1] * powers[order - i][r][s] for i in range(1, order + 1))
                           for s in range(size)] for r in range(size)]
    if powers[order] != linear_combination:
        return _unknown("The claimed scalar recurrence has no full transfer-matrix annihilator of the requested form; the implemented rule does not decide projected recurrences.", [
            {"rule": "R_PARTITION", "trigger": "Local placements determine the finite transfer graph.", "derived": graph},
        ])
    zero = graph["states"].index(0)
    derived_initial = [powers[i][zero][zero] for i in range(order)]
    if derived_initial != initial:
        raise AssertionError("A mismatching initial value should already have produced a finite witness.")
    certificate = {
        "type": "profile_recurrence", **graph, "parameter": parameter,
        "order": order, "coefficients": coefficients, "initial": derived_initial,
        "matrix_powers": powers, "matrix_linear_combination": linear_combination,
        "scope": {"width_lower_bound": 0, "start_mask": 0, "end_mask": 0,
                  "local_rule": "Fill the first unoccupied row of the current column.",
                  "color_at": ["mod", ["add", "@x", "@y"], 2] if board.get("coloring") == "checkerboard" else None},
    }
    return _outcome("proved", certificate, [
        {"rule": "R_PARTITION", "trigger": "The allowed local placements leave only a finite next-column occupancy mask.",
         "derived": graph},
        {"rule": "R_NORMALIZE", "trigger": "Count each distinct local filling as one transfer edge.",
         "derived": {"adjacency": graph["adjacency"], "matrix_powers": powers}},
        {"rule": "R_INDUCTION", "trigger": "The exact transfer-matrix polynomial is zero and the initial entries agree.",
         "derived": {"order": order, "coefficients": coefficients, "matrix_linear_combination": linear_combination,
                     "initial": derived_initial}},
    ])


def discover(claim: dict, disabled: frozenset[str] = frozenset()) -> dict:
    """Discover a finite certificate, a concrete counterexample, or an honest failure."""
    disabled = frozenset(disabled)
    try:
        if not isinstance(claim, dict):
            return _unknown("A claim must be a JSON dictionary.")
        if claim.get("hypotheses"):
            return _unknown("Additional hypotheses are outside the count and tiling construction grammar.")
        if claim.get("kind") == "tiling_recurrence":
            return _tiling(claim, disabled)
        if claim.get("kind") != "count":
            return _unknown("This module accepts count identities and local tiling recurrences.")
        conclusion = claim.get("conclusion", {})
        if conclusion.get("rel") != "eq" or "left" not in conclusion or "right" not in conclusion:
            return _unknown("The count construction grammar proves equality claims.")
        _validate_count_claim(claim)
        if "R_NORMALIZE" in disabled or "R_PARTITION" in disabled:
            return _unknown("The exact count normalization or dissection rule is disabled.")
        failures = []
        for source_side in ("left", "right"):
            if "R_INDUCTION" not in disabled:
                try:
                    return _border(claim, source_side)
                except OutsideGrammar as error:
                    failures.append(str(error))
            try:
                return _grid(claim, source_side)
            except OutsideGrammar as error:
                failures.append(str(error))
        witness = _count_counterexample(claim)
        if witness is not None:
            return witness
        result = _unknown("No enabled border or Cartesian grid certificate applies, and the finite witness search found no counterexample.")
        result["attempts"] = list(dict.fromkeys(failures))
        return result
    except (OutsideGrammar, KeyError, TypeError, ValueError, ZeroDivisionError, OverflowError) as error:
        return _unknown(str(error))

