"""Independent standard-library kernel for uniform counts and strip tilings.

This module is concatenated into checker.py.  It imports no proposer module.
Acceptance proves a declared local bijection schema or a complete finite
frontier language followed by an exact matrix induction.  It never substitutes
finite parameter samples for a universal theorem.
"""

from fractions import Fraction as _CCFraction
import re as _cc_re


def _cc_require(condition, message):
    if not condition:
        raise ValueError(message)


def _cc_int(value, lower=None, upper=None):
    _cc_require(type(value) is int, "an exact integer is required")
    _cc_require(lower is None or value >= lower, "integer is below its permitted bound")
    _cc_require(upper is None or value <= upper, "integer is above its permitted bound")
    return value


def _cc_number(value):
    if type(value) is int:
        return _CCFraction(value)
    if isinstance(value, str) and _cc_re.fullmatch(r"-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?", value, _cc_re.ASCII):
        return _CCFraction(value)
    raise ValueError("an ASCII exact rational with a positive denominator is required")


def _cc_name(value):
    return isinstance(value, str) and _cc_re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", value, _cc_re.ASCII) is not None


def _cc_list(value, length=None):
    _cc_require(isinstance(value, list) and (length is None or len(value) == length), "list dimension mismatch")
    return value


def _cc_fields(value, required, allowed=None):
    _cc_require(isinstance(value, dict), "a JSON dictionary is required")
    _cc_require(set(required).issubset(value), "a required field is missing")
    if allowed is not None:
        _cc_require(set(value).issubset(set(allowed)), "unsupported semantic field")
    return value


def _cc_domains(claim, kind):
    allowed = {"kind", "variables", "conclusion", "hypotheses", "title", "id", "metadata", "description"}
    if kind == "tiling_recurrence":
        allowed.add("board")
    _cc_fields(claim, ("kind", "variables", "conclusion"), allowed)
    _cc_require(claim["kind"] == kind, "wrong claim kind")
    _cc_require(claim.get("hypotheses", []) == [], "count hypotheses are outside this checked fragment")
    variables = claim["variables"]
    _cc_require(isinstance(variables, dict), "variable declarations must be a dictionary")
    for name, domain in variables.items():
        _cc_require(_cc_name(name), "invalid variable name or captured local binder")
        _cc_require(domain in ("positive_integer", "nonnegative_integer", "positive_real", "nonnegative_real"),
                    "unsupported count domain")
    return variables


def _cc_validate_expression(expression, variables, summations=True, depth=0):
    _cc_require(depth <= 128, "expression exceeds the checked syntax depth")
    if type(expression) is int:
        return
    if isinstance(expression, str):
        if expression in variables:
            return
        _cc_number(expression)
        return
    _cc_require(isinstance(expression, list) and bool(expression), "malformed count expression")
    operation, arguments = expression[0], expression[1:]
    if operation in ("add", "mul") and arguments:
        for argument in arguments:
            _cc_validate_expression(argument, variables, summations, depth + 1)
        return
    if operation == "pow" and len(arguments) == 2:
        _cc_int(arguments[1], 0, 32)
        _cc_validate_expression(arguments[0], variables, summations, depth + 1)
        return
    if operation == "sum" and len(arguments) == 4 and summations:
        index, lower, upper, body = arguments
        _cc_require(_cc_name(index), "invalid finite-sum binder")
        _cc_validate_expression(lower, variables, summations, depth + 1)
        _cc_validate_expression(upper, variables, summations, depth + 1)
        _cc_validate_expression(body, set(variables) | {index}, summations, depth + 1)
        return
    raise ValueError("expression is outside the declared count syntax")


def _cc_count_claim(claim):
    domains = _cc_domains(claim, "count")
    conclusion = _cc_fields(claim["conclusion"], ("rel", "left", "right"), ("rel", "left", "right"))
    _cc_require(conclusion["rel"] == "eq", "count proof requires an equality conclusion")
    for side in ("left", "right"):
        _cc_validate_expression(conclusion[side], set(domains))
    return domains, conclusion


def _cc_add(left, right):
    result = dict(left)
    for powers, coefficient in right.items():
        result[powers] = result.get(powers, _CCFraction(0)) + coefficient
        if result[powers] == 0:
            del result[powers]
    return result


def _cc_multiply(left, right):
    result = {}
    for first, a in left.items():
        for second, b in right.items():
            powers = tuple(sorted(first + second, key=repr))
            result[powers] = result.get(powers, _CCFraction(0)) + a * b
    return {powers: value for powers, value in result.items() if value}


def _cc_signature(polynomial):
    return tuple(sorted(((powers, value.numerator, value.denominator) for powers, value in polynomial.items()), key=repr))


def _cc_polynomial(expression, variables, divisors=(), depth=0):
    """Normalize polynomials, optionally treating certified Euclidean terms as atoms.

    A Euclidean divisor is allowed only when its exact polynomial belongs to
    the caller's proved-positive list.  This prevents cancellation from hiding
    a division by zero.  No algebraic identities about floor or mod are assumed.
    """
    _cc_require(depth <= 128, "expression exceeds the checked syntax depth")
    if isinstance(expression, str) and expression in variables:
        return {(("variable", expression),): _CCFraction(1)}
    if type(expression) is int or isinstance(expression, str):
        value = _cc_number(expression)
        return {(): value} if value else {}
    _cc_require(isinstance(expression, list) and bool(expression), "malformed polynomial")
    operation, arguments = expression[0], expression[1:]
    if operation in ("add", "mul") and arguments:
        result = {} if operation == "add" else {(): _CCFraction(1)}
        for argument in arguments:
            term = _cc_polynomial(argument, variables, divisors, depth + 1)
            result = _cc_add(result, term) if operation == "add" else _cc_multiply(result, term)
        return result
    if operation == "pow" and len(arguments) == 2:
        exponent = _cc_int(arguments[1], 0, 32)
        factor = _cc_polynomial(arguments[0], variables, divisors, depth + 1)
        result = {(): _CCFraction(1)}
        for _ in range(exponent):
            result = _cc_multiply(result, factor)
        return result
    if operation in ("floordiv", "mod") and len(arguments) == 2:
        numerator = _cc_polynomial(arguments[0], variables, (), depth + 1)
        denominator = _cc_polynomial(arguments[1], variables, (), depth + 1)
        _cc_require(all(value.denominator == 1 for value in numerator.values()), "Euclidean numerator is not integral")
        _cc_require(_cc_signature(denominator) in divisors, "Euclidean divisor is not certified positive")
        atom = (operation, _cc_signature(numerator), _cc_signature(denominator))
        return {(atom,): _CCFraction(1)}
    raise ValueError("a polynomial or a declared Euclidean map term is required")


def _cc_equal(actual, expected, variables, divisors=()):
    _cc_require(_cc_polynomial(actual, variables, divisors) == _cc_polynomial(expected, variables, divisors),
                "exact expression identity fails")


def _cc_vector_equal(actual, expected, variables, divisors=()):
    _cc_list(actual, len(expected))
    for first, second in zip(actual, expected):
        _cc_equal(first, second, variables, divisors)


def _cc_affine(expression, variable):
    polynomial = _cc_polynomial(expression, {variable})
    monomial = (("variable", variable),)
    _cc_require(set(polynomial).issubset({(), monomial}), "row count is not affine in its index")
    return polynomial.get(monomial, _CCFraction(0)), polynomial.get((), _CCFraction(0))


def _cc_sum_source(expression):
    pending = [expression]
    factors = []
    while pending:
        term = pending.pop()
        if isinstance(term, list) and term and term[0] == "mul":
            _cc_require(len(term) > 1, "empty multiplication is not a source sum")
            pending.extend(term[1:])
        else:
            factors.append(term)
    multiplicity, summation = 1, None
    for factor in factors:
        if isinstance(factor, list) and len(factor) == 5 and factor[0] == "sum":
            _cc_require(summation is None, "multiple source sums are outside the border grammar")
            summation = factor
        else:
            value = _cc_number(factor)
            _cc_require(value.denominator == 1 and value > 0, "invalid source copy multiplicity")
            multiplicity *= int(value)
    _cc_require(summation is not None, "border source lacks its finite sum")
    _, index, lower, parameter, body = summation
    _cc_require(_cc_name(index) and _cc_name(parameter) and index != parameter, "invalid border binders")
    _cc_require(_cc_number(lower) == 1, "border source must begin at one")
    return multiplicity, index, parameter, body


def _cc_border(claim, cert, domains, conclusion):
    side = cert.get("source_side")
    _cc_require(side in ("left", "right"), "missing border source side")
    other = "right" if side == "left" else "left"
    multiplicity, index, parameter, body = _cc_sum_source(conclusion[side])
    _cc_require(domains.get(parameter) in ("positive_integer", "nonnegative_integer"), "border width is not a legal integer parameter")
    _cc_require(cert.get("parameter") == parameter, "border parameter is not bound to the source")
    source = _cc_fields(cert.get("source"), ("multiplicity", "index", "lower", "upper", "body"))
    _cc_require(_cc_int(source["multiplicity"], 1) == multiplicity and source["index"] == index and
                _cc_int(source["lower"]) == 1 and source["upper"] == parameter, "border source metadata is unbound")
    _cc_equal(source["body"], body, {index})
    slope, intercept = _cc_affine(body, index)
    _cc_require(slope.denominator == intercept.denominator == 1 and slope >= 0 and slope + intercept >= 0,
                "source row lengths are not nonnegative integers on the whole scope")
    axes = _cc_list(cert.get("axes"), 2)
    first, second = _cc_list(axes[0], 2), _cc_list(axes[1], 2)
    a, b = _cc_int(first[0], 1), _cc_int(first[1], 0)
    c, d = _cc_int(second[0], 1), _cc_int(second[1], 0)
    _cc_require(b * d == 0, "the initial rectangle is not empty")
    length = ["add", ["mul", a, index], b]
    height = ["add", ["mul", c, index], d]
    previous_length = ["add", ["mul", a, ["add", index, -1]], b]
    previous_height = ["add", ["mul", c, ["add", index, -1]], d]
    border_area = ["add", ["mul", length, height], ["mul", -1, previous_length, previous_height]]
    _cc_equal(["mul", multiplicity, body], border_area, {index})
    _cc_equal(conclusion[other], ["mul", ["add", ["mul", a, parameter], b],
                                 ["add", ["mul", c, parameter], d]], set(domains))
    # Since a,c>0 and b,d>=0, the first border has ac+ad+bc>0.
    # Its equality to multiplicity*body proves every used divisor body(k)>0.
    _cc_require(slope + intercept > 0, "a nonempty border cannot have an empty source row")
    _cc_vector_equal(cert.get("base_rectangle"), [b, d], set())
    # These local maps depend on one integer row, not on unrelated ambient
    # real parameters.  Restricting the scope also validates integer division
    # before polynomial cancellation can discard a malformed subexpression.
    names = {index, "@x", "@y", "@z", "@copy", "@tile"}
    divisors = tuple(_cc_signature(_cc_polynomial(value, names)) for value in (a, c, body))
    cut = ["mul", a, height]
    remaining = ["add", "@z", ["mul", -1, cut]]
    _cc_equal(cert.get("cut"), cut, names)
    flatten = _cc_fields(cert.get("copy_flatten"), ("forward", "inverse", "empty_when_body_zero"))
    _cc_require(flatten["empty_when_body_zero"] is True, "missing empty-row convention")
    _cc_equal(flatten["forward"], ["add", ["mul", "@copy", body], "@tile"], names)
    _cc_vector_equal(flatten["inverse"], [["floordiv", "@z", body], ["mod", "@z", body]], names, divisors)
    expected = [
        {"size": [a, height], "offset": [previous_length, 0], "interval": [0, cut],
         "forward": [["add", previous_length, ["mod", "@z", a]], ["floordiv", "@z", a]],
         "inverse": ["add", ["mul", a, "@y"], "@x", ["mul", -1, previous_length]]},
        {"size": [previous_length, c], "offset": [0, previous_height],
         "interval": [cut, ["mul", multiplicity, body]],
         "forward": [["floordiv", remaining, c], ["add", previous_height, ["mod", remaining, c]]],
         "inverse": ["add", cut, ["mul", c, "@x"], "@y", ["mul", -1, previous_height]]},
    ]
    for actual, schema in zip(_cc_list(cert.get("pieces"), 2), expected):
        _cc_fields(actual, ("size", "offset", "interval", "forward", "inverse"))
        for field in ("size", "offset", "interval", "forward"):
            _cc_vector_equal(actual[field], schema[field], names, divisors if field == "forward" else ())
        _cc_equal(actual["inverse"], schema["inverse"], names)
    scope = _cc_fields(cert.get("scope"), ("parameter_lower_bound", "boundary_convention"))
    _cc_require(_cc_int(scope["parameter_lower_bound"]) == (0 if domains[parameter] == "nonnegative_integer" else 1),
                "border scope omits legal parameter values")
    _cc_require(scope["boundary_convention"] == "half_open_integer_cells", "wrong border boundary convention")


def _cc_axis_source(expression):
    _cc_require(isinstance(expression, list), "grid source must specify a product or square")
    if len(expression) == 3 and expression[0] == "pow" and type(expression[2]) is int and expression[2] == 2:
        return [expression[1], expression[1]]
    if len(expression) == 3 and expression[0] == "mul":
        return expression[1:]
    raise ValueError("grid source does not have two explicit factors")


def _cc_grid(claim, cert, domains, conclusion):
    side = cert.get("source_side")
    _cc_require(side in ("left", "right"), "missing grid source side")
    other = "right" if side == "left" else "left"
    factors = _cc_axis_source(conclusion[side])
    axes = _cc_list(cert.get("axes"), 2)
    cuts = _cc_list(cert.get("cuts"), 2)
    for axis_index in range(2):
        axis = _cc_list(axes[axis_index])
        _cc_require(1 <= len(axis) <= 64 and all(isinstance(name, str) and name in domains for name in axis),
                    "grid axis has unknown or too many intervals")
        _cc_equal(["add", *axis], factors[axis_index], set(domains))
        axis_cuts = _cc_list(cuts[axis_index], len(axis) + 1)
        _cc_equal(axis_cuts[0], 0, set(domains))
        for i, name in enumerate(axis):
            _cc_equal(axis_cuts[i + 1], ["add", axis_cuts[i], name], set(domains))
    _cc_equal(conclusion[side], conclusion[other], set(domains))
    multiplicities = {}
    for first in axes[0]:
        for second in axes[1]:
            pair = tuple(sorted((first, second)))
            multiplicities[pair] = multiplicities.get(pair, 0) + 1
    seen_cells, seen_targets = set(), set()
    names = set(domains) | {"@x", "@y", "@u", "@v"}
    pieces = _cc_list(cert.get("pieces"), len(axes[0]) * len(axes[1]))
    for piece in pieces:
        _cc_fields(piece, ("i", "j", "offset", "size", "target_variables", "target_copy", "swap", "forward", "inverse"))
        i, j = _cc_int(piece["i"], 0, len(axes[0]) - 1), _cc_int(piece["j"], 0, len(axes[1]) - 1)
        _cc_require((i, j) not in seen_cells, "a source grid tile is repeated")
        seen_cells.add((i, j))
        first, second = axes[0][i], axes[1][j]
        pair = tuple(sorted((first, second)))
        _cc_require(piece["size"] == [first, second] and piece["target_variables"] == list(pair), "grid tile dimensions are unbound")
        copy = _cc_int(piece["target_copy"], 0, multiplicities[pair] - 1)
        _cc_require((pair, copy) not in seen_targets, "two source tiles map to the same target copy")
        seen_targets.add((pair, copy))
        swap = first > second
        _cc_require(type(piece["swap"]) is bool and piece["swap"] == swap, "quarter-turn flag disagrees with target axes")
        _cc_vector_equal(piece["offset"], [cuts[0][i], cuts[1][j]], names)
        local = [["add", "@x", ["mul", -1, cuts[0][i]]], ["add", "@y", ["mul", -1, cuts[1][j]]]]
        _cc_vector_equal(piece["forward"], local[::-1] if swap else local, names)
        u, v = ("@v", "@u") if swap else ("@u", "@v")
        _cc_vector_equal(piece["inverse"], [["add", u, cuts[0][i]], ["add", v, cuts[1][j]]], names)
    expected_targets = {(pair, copy) for pair, count in multiplicities.items() for copy in range(count)}
    _cc_require(seen_targets == expected_targets, "grid target copies are not covered exactly once")
    supplied = {}
    for entry in _cc_list(cert.get("target_multiplicities"), len(multiplicities)):
        _cc_fields(entry, ("variables", "count"))
        pair = tuple(_cc_list(entry["variables"], 2))
        _cc_require(all(isinstance(name, str) and name in domains for name in pair) and pair == tuple(sorted(pair)),
                    "invalid target monomial")
        _cc_require(pair not in supplied, "duplicate target monomial")
        supplied[pair] = _cc_int(entry["count"], 1)
    _cc_require(supplied == multiplicities, "target multiplicities do not match the exact dissection")
    used_names = {name for axis in axes for name in axis}
    expected_measure = "cardinality" if all(domains[name].endswith("integer") for name in used_names) else "area"
    _cc_require(cert.get("measure") == expected_measure, "grid uses the wrong measure")
    scope = _cc_fields(cert.get("scope"), ("boundary_convention", "zero_length_segments"))
    _cc_require(scope["boundary_convention"] == "half_open" and scope["zero_length_segments"] == "empty",
                "grid fails to specify its boundary and zero-length cases")


def _cc_evaluate(expression, environment, depth=0):
    _cc_require(depth <= 128, "finite expression exceeds the checked syntax depth")
    if isinstance(expression, str) and expression in environment:
        return environment[expression]
    if type(expression) is int or isinstance(expression, str):
        return _cc_number(expression)
    _cc_require(isinstance(expression, list) and bool(expression), "malformed finite expression")
    operation, arguments = expression[0], expression[1:]
    if operation == "add" and arguments:
        return sum((_cc_evaluate(argument, environment, depth + 1) for argument in arguments), _CCFraction(0))
    if operation == "mul" and arguments:
        result = _CCFraction(1)
        for argument in arguments:
            result *= _cc_evaluate(argument, environment, depth + 1)
        return result
    if operation == "pow" and len(arguments) == 2:
        return _cc_evaluate(arguments[0], environment, depth + 1) ** _cc_int(arguments[1], 0, 32)
    if operation == "sum" and len(arguments) == 4:
        index, lower, upper, body = arguments
        start = _cc_evaluate(lower, environment, depth + 1)
        stop = _cc_evaluate(upper, environment, depth + 1)
        _cc_require(start.denominator == stop.denominator == 1, "finite sum endpoints are not integers")
        _cc_require(stop - start <= 10000, "finite sum exceeds the checked witness size")
        result = _CCFraction(0)
        for value in range(int(start), int(stop) + 1):
            scope = dict(environment)
            scope[index] = _CCFraction(value)
            result += _cc_evaluate(body, scope, depth + 1)
        return result
    raise ValueError("unsupported finite expression")


def _cc_leftover_geometry(cert, left, right, left_name, right_name):
    _cc_require(left >= 0 and right >= 0 and left != right, "unsigned leftover requires unequal nonnegative counts")
    matched = min(left, right)
    _cc_require(_cc_int(cert.get("matched_count"), 0) == matched, "incorrect number of matched tiles")
    unmatched = _cc_fields(cert.get("unmatched"), ("side", "first_cell", "cell_count"))
    _cc_require(unmatched["side"] == (left_name if left > right else right_name), "leftover is assigned to the wrong side")
    first = _cc_list(unmatched["first_cell"], 2)
    _cc_require([_cc_int(value, 0) for value in first] == [matched, 0], "leftover begins at the wrong cell")
    _cc_require(_cc_int(unmatched["cell_count"], 1) == abs(left - right), "leftover size is wrong")


def _cc_count_leftover(claim, cert, domains, conclusion):
    assignment = _cc_fields(cert.get("assignment"), set(domains), set(domains))
    values = {}
    for name, domain in domains.items():
        value = _cc_number(assignment[name])
        _cc_require(value > 0 if domain.startswith("positive") else value >= 0, "witness violates its sign domain")
        _cc_require(not domain.endswith("integer") or value.denominator == 1, "witness violates its integer domain")
        values[name] = value
    left = _cc_evaluate(conclusion["left"], values)
    right = _cc_evaluate(conclusion["right"], values)
    _cc_require(left.denominator == right.denominator == 1, "tile leftover requires integral counts")
    left, right = int(left), int(right)
    _cc_require(_cc_int(cert.get("left_count"), 0) == left and _cc_int(cert.get("right_count"), 0) == right,
                "displayed counts are not evaluations of the input")
    boards = _cc_fields(cert.get("boards"), ("left", "right"))
    for side, expected in (("left", left), ("right", right)):
        dimensions = _cc_list(boards[side], 2)
        _cc_require([_cc_int(value, 0) for value in dimensions] == [expected, 1], "strip geometry does not equal its count")
    _cc_leftover_geometry(cert, left, right, "left", "right")


def verify_count(claim, cert, status):
    """Check source-bound uniform border/grid bijections or finite leftovers."""
    domains, conclusion = _cc_count_claim(claim)
    _cc_fields(cert, ("type",))
    if cert["type"] == "tile_leftover":
        _cc_require(status == "counterexample", "a leftover cannot prove equality")
        _cc_count_leftover(claim, cert, domains, conclusion)
    elif cert["type"] == "lattice_border":
        _cc_require(status == "proved", "a border bijection proves equality")
        _cc_border(claim, cert, domains, conclusion)
    elif cert["type"] == "lattice_grid":
        _cc_require(status == "proved", "a Cartesian bijection proves equality")
        _cc_grid(claim, cert, domains, conclusion)
    else:
        raise ValueError("unknown count certificate constructor")


def verify_count_obstruction(claim, cert, status):
    """Exclude both declared count proof constructors by exact source degrees.

    The border constructor needs an explicit finite sum.  A grid constructor
    needs two linear factors and therefore has total degree two.  This checks
    only that two-constructor language, not mathematical truth or all geometry.
    """
    domains, conclusion = _cc_count_claim(claim)
    _cc_fields(cert, ("type", "degrees", "constructors"))
    _cc_require(status == "no_proof_in_grammar" and cert["type"] == "count_degree_obstruction", "wrong obstruction status or type")
    _cc_require(cert["constructors"] == ["lattice_border", "lattice_grid"], "obstruction does not cover the declared proof constructors")
    degrees = []
    for side in ("left", "right"):
        _cc_validate_expression(conclusion[side], set(domains), summations=False)
        polynomial = _cc_polynomial(conclusion[side], set(domains))
        degrees.append(max((len(powers) for powers in polynomial), default=0))
    given = [_cc_int(value, 0) for value in _cc_list(cert["degrees"], 2)]
    _cc_require(given == degrees and all(degree > 2 for degree in degrees), "degree obstruction is false")


def _cc_profile_source(claim):
    domains = _cc_domains(claim, "tiling_recurrence")
    board = _cc_fields(claim.get("board"), ("height", "length", "tiles"), ("height", "length", "tiles", "coloring"))
    height = _cc_int(board["height"], 1, 6)
    parameter = board["length"]
    _cc_require(_cc_name(parameter) and domains.get(parameter) == "nonnegative_integer", "board width must range over all nonnegative integers")
    _cc_require(board.get("coloring") in (None, "checkerboard"), "unsupported board-color semantics")
    shapes, unique = [], set()
    for raw_shape in _cc_list(board["tiles"]):
        _cc_list(raw_shape)
        _cc_require(bool(raw_shape), "empty tile shape")
        shape = []
        for raw_cell in raw_shape:
            _cc_list(raw_cell, 2)
            shape.append((_cc_int(raw_cell[0], 0, 1), _cc_int(raw_cell[1], 0, height - 1)))
        shape = tuple(sorted(shape))
        _cc_require((0, 0) in shape and len(set(shape)) == len(shape), "tile lacks its anchor or repeats a cell")
        _cc_require(shape not in unique, "duplicate tile shapes would duplicate the counted language")
        unique.add(shape)
        shapes.append(shape)
    _cc_require(bool(shapes), "no tile shapes were specified")
    conclusion = _cc_fields(claim["conclusion"], ("coefficients", "initial"), ("coefficients", "initial"))
    coefficients = [_cc_int(value) for value in _cc_list(conclusion["coefficients"])]
    _cc_require(1 <= len(coefficients) <= 16, "recurrence order is outside the checked grammar")
    initial = [_cc_int(value, 0) for value in _cc_list(conclusion["initial"], len(coefficients))]
    return height, shapes, parameter, coefficients, initial, board.get("coloring")


def _cc_profile_language(height, shapes):
    """Independent exact-cover enumeration of every legal column filling."""
    full = (1 << height) - 1
    placements = []
    for tile, shape in enumerate(shapes):
        for row in range(height):
            current, following = 0, 0
            if any(row + dy >= height for dx, dy in shape):
                continue
            for dx, dy in shape:
                if dx == 0:
                    current |= 1 << (row + dy)
                else:
                    following |= 1 << (row + dy)
            placements.append((tile, row, current, following))
    covering = {1 << row: [placement for placement in placements if placement[2] & (1 << row)]
                for row in range(height)}
    all_edges = set()
    for incoming in range(full + 1):
        def exact_cover(remaining, outgoing, chosen):
            if remaining == 0:
                ordered = tuple(sorted(chosen, key=lambda item: (item[1], item[0])))
                all_edges.add((incoming, outgoing, ordered))
                return
            first = remaining & -remaining
            for tile, row, current, following in covering[first]:
                if current & remaining == current and not following & outgoing:
                    exact_cover(remaining ^ current, outgoing | following, chosen + ((tile, row),))
        exact_cover(full ^ incoming, 0, ())
    forward = {state: set() for state in range(full + 1)}
    backward = {state: set() for state in range(full + 1)}
    for start, stop, placements in all_edges:
        forward[start].add(stop)
        backward[stop].add(start)
    def closure(graph):
        seen, pending = {0}, [0]
        while pending:
            source = pending.pop()
            for target in graph[source] - seen:
                seen.add(target)
                pending.append(target)
        return seen
    states = sorted(closure(forward) & closure(backward))
    active = set(states)
    edges = {edge for edge in all_edges if edge[0] in active and edge[1] in active}
    position = {state: i for i, state in enumerate(states)}
    matrix = [[0 for _ in states] for _ in states]
    for start, stop, placements in edges:
        matrix[position[start]][position[stop]] += 1
    return states, edges, matrix


def _cc_matrix(raw, size):
    return [[_cc_int(value) for value in _cc_list(row, size)] for row in _cc_list(raw, size)]


def _cc_matrix_product(left, right):
    size = len(left)
    result = [[0] * size for _ in range(size)]
    for i in range(size):
        for k in range(size):
            coefficient = left[i][k]
            if coefficient:
                for j in range(size):
                    result[i][j] += coefficient * right[k][j]
    return result


def _cc_profile_counts(states, matrix, width):
    zero = states.index(0)
    counts = []
    current = [int(i == zero) for i in range(len(states))]
    for n in range(width + 1):
        counts.append(current[zero])
        if n < width:
            current = [sum(current[i] * matrix[i][j] for i in range(len(states))) for j in range(len(states))]
    return counts


def _cc_profile_edges(raw, height, shapes):
    edges = []
    for edge in _cc_list(raw):
        _cc_fields(edge, ("from", "to", "placements"))
        start, stop = _cc_int(edge["from"], 0, (1 << height) - 1), _cc_int(edge["to"], 0, (1 << height) - 1)
        placements = []
        for placement in _cc_list(edge["placements"]):
            _cc_fields(placement, ("tile", "row"))
            placements.append((_cc_int(placement["tile"], 0, len(shapes) - 1), _cc_int(placement["row"], 0, height - 1)))
        edges.append((start, stop, tuple(sorted(placements, key=lambda item: (item[1], item[0])))))
    _cc_require(len(set(edges)) == len(edges), "duplicate transfer edges change the tiling count")
    return set(edges)


def _cc_profile_proof(cert, height, shapes, parameter, coefficients, initial, coloring, language):
    states, edges, matrix = language
    supplied_states = [_cc_int(value, 0, (1 << height) - 1) for value in _cc_list(cert.get("states"))]
    _cc_require(supplied_states == states, "frontier states are not exactly the useful source states")
    _cc_require(_cc_profile_edges(cert.get("edges"), height, shapes) == edges, "local edge set is incomplete or contains an illegal filling")
    size, order = len(states), len(coefficients)
    _cc_require(_cc_matrix(cert.get("adjacency"), size) == matrix, "adjacency does not count the verified local fillings")
    _cc_require(cert.get("parameter") == parameter and _cc_int(cert.get("order"), 1) == order, "recurrence parameter or order is unbound")
    _cc_require([_cc_int(value) for value in _cc_list(cert.get("coefficients"), order)] == coefficients, "recurrence coefficients differ from the claim")
    _cc_require([_cc_int(value, 0) for value in _cc_list(cert.get("initial"), order)] == initial, "initial values differ from the claim")
    identity = [[int(i == j) for j in range(size)] for i in range(size)]
    powers = [identity]
    for exponent in range(order):
        powers.append(_cc_matrix_product(powers[-1], matrix))
    supplied_powers = _cc_list(cert.get("matrix_powers"), order + 1)
    _cc_require([_cc_matrix(raw, size) for raw in supplied_powers] == powers, "matrix powers were forged")
    combination = [[sum(coefficients[i - 1] * powers[order - i][row][column] for i in range(1, order + 1))
                    for column in range(size)] for row in range(size)]
    _cc_require(_cc_matrix(cert.get("matrix_linear_combination"), size) == combination, "matrix polynomial is unbound")
    _cc_require(powers[order] == combination, "claimed recurrence does not annihilate the transfer matrix")
    zero = states.index(0)
    _cc_require([powers[i][zero][zero] for i in range(order)] == initial, "actual tiling bases differ from the claim")
    scope = _cc_fields(cert.get("scope"), ("width_lower_bound", "start_mask", "end_mask", "color_at"))
    _cc_require(all(_cc_int(scope[field]) == 0 for field in ("width_lower_bound", "start_mask", "end_mask")),
                "profile proof omits empty boards or accepts unfinished boundary tiles")
    expected_color = ["mod", ["add", "@x", "@y"], 2] if coloring == "checkerboard" else None
    _cc_require(scope["color_at"] == expected_color, "checkerboard color convention differs from the source")


def _cc_profile_leftover(cert, height, coefficients, initial, language):
    states, edges, matrix = language
    n = _cc_int(cert.get("n"), 0, 10000)
    actual = _cc_profile_counts(states, matrix, n)
    claimed, order = [], len(coefficients)
    for width in range(n + 1):
        claimed.append(initial[width] if width < order else
                       sum(coefficients[i - 1] * claimed[width - i] for i in range(1, order + 1)))
    _cc_require([_cc_int(value, 0) for value in _cc_list(cert.get("counts"), n + 1)] == actual, "actual finite tilings were miscounted")
    _cc_require([_cc_int(value) for value in _cc_list(cert.get("claimed_counts"), n + 1)] == claimed, "claimed recurrence was evaluated incorrectly")
    _cc_require(_cc_int(cert.get("actual_count"), 0) == actual[-1] and _cc_int(cert.get("claimed_count"), 0) == claimed[-1],
                "finite witness counts do not match their definitions")
    dimensions = [_cc_int(value, 0) for value in _cc_list(cert.get("board_size"), 2)]
    _cc_require(dimensions == [n, height], "finite board dimensions are unbound")
    _cc_leftover_geometry(cert, actual[-1], claimed[-1], "actual", "claimed")


def verify_profile(claim, cert, status):
    """Check an exhaustive frontier language and its uniform recurrence or witness."""
    height, shapes, parameter, coefficients, initial, coloring = _cc_profile_source(claim)
    _cc_fields(cert, ("type",))
    language = _cc_profile_language(height, shapes)
    if cert["type"] == "profile_recurrence":
        _cc_require(status == "proved", "a recurrence certificate proves the universal equality")
        _cc_profile_proof(cert, height, shapes, parameter, coefficients, initial, coloring, language)
    elif cert["type"] == "profile_leftover":
        _cc_require(status == "counterexample", "a finite leftover cannot prove a universal recurrence")
        _cc_profile_leftover(cert, height, coefficients, initial, language)
    else:
        raise ValueError("unknown profile certificate constructor")
