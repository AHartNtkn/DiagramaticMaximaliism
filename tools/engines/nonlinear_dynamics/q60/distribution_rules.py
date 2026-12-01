"""Exact binary marginal fibers and entropy bounds from eight raw atom formulas.

The finite rule accepts a rational, separately affine parameterization on a
rational box, discovers its one marginal-invariant affine coordinate, and
checks that its conditional-independence ideal has a single rational root.
No input label, example name, or intended answer participates in inference.
"""

from fractions import Fraction
from itertools import combinations, product

import sympy as sp

from kernel import Unsupported


_STATES = tuple(product((0, 1), repeat=3))
_MARGINAL_SETS = tuple((j,) for j in range(3)) + tuple(combinations(range(3), 2))
_ROUND_DENOMINATOR = 10**12


def _need(condition, message):
    if not condition:
        raise Unsupported(message)


def _rational(value, k):
    result = k.p(value)
    _need(result.is_Rational, 'distribution bounds and audit coordinates must be rational')
    return result


def _fraction(value):
    return Fraction(int(value.p), int(value.q))


def _round_interval(interval):
    low, high = interval
    if low == high:
        return [str(low), str(high)]
    denominator = _ROUND_DENOMINATOR
    lower = Fraction((low * denominator).numerator // (low * denominator).denominator, denominator)
    upper = Fraction(-((-high * denominator).numerator // (-high * denominator).denominator), denominator)
    return [str(lower), str(upper)]


def _vertices(bounds):
    names = sorted(bounds)
    choices = [tuple(dict.fromkeys(bounds[name])) for name in names]
    return [dict(zip(names, values)) for values in product(*choices)]


def _substitute(expression, point, symbols):
    return sp.expand(expression.subs({symbols[name]: value for name, value in point.items()}))


def _marginal(probabilities, axes):
    return [sp.expand(sum(probabilities[i] for i, state in enumerate(_STATES)
                          if tuple(state[axis] for axis in axes) == outcome))
            for outcome in product((0, 1), repeat=len(axes))]


def _entropy(probabilities):
    return -sum((value * sp.expand_log(sp.log(value)) / sp.log(2)
                 for value in probabilities if value != 0), sp.Integer(0))


def _negative_relative_entropy(probabilities, independent):
    return -sum((value * sp.expand_log(sp.log(value / base)) / sp.log(2)
                 for value, base in zip(probabilities, independent) if value != 0), sp.Integer(0))


def _bound_values(expressions, bounds, symbols):
    points = _vertices(bounds)
    values = [[_substitute(expression, point, symbols) for point in points]
              for expression in expressions]
    _need(all(value.is_Rational for row in values for value in row),
          'nonrational vertex value in a distribution polynomial')
    return [(min(row), max(row)) for row in values]


def derive_distribution(spec, k):
    required = {'kind', 'symbols', 'p', 'parameter_bounds', 'queries'}
    _need(isinstance(spec, dict) and required <= set(spec), 'incomplete distribution input')
    _need(set(spec) <= required | {'id', 'title', 'description'}, 'unknown distribution input field')
    _need(spec['kind'] == 'distribution', 'incorrect mathematical input kind')
    _need(isinstance(spec['p'], list) and len(spec['p']) == 8, 'a binary triple needs eight atom expressions')
    symbols = k.symbols
    _need(1 <= len(symbols) <= 6, 'this finite distribution rule supports one through six parameters')
    names = sorted(symbols)
    variables = [symbols[name] for name in names]
    probabilities = [sp.expand(k.p(value)) for value in spec['p']]
    _need(isinstance(spec['parameter_bounds'], dict) and set(spec['parameter_bounds']) == set(names),
          'every declared parameter must have exactly one rational interval')
    bounds = {}
    for name in names:
        pair = spec['parameter_bounds'][name]
        _need(isinstance(pair, list) and len(pair) == 2, 'a parameter interval needs two endpoints')
        low, high = [_rational(value, k) for value in pair]
        _need(low < high, 'the main parameter box must have positive widths')
        bounds[name] = (low, high)
        assumptions = spec['symbols'][name]
        _need(not assumptions.get('positive') or low > 0, 'positive symbol assumption is not valid on its box')
        _need(not assumptions.get('nonnegative') or low >= 0, 'nonnegative symbol assumption is not valid on its box')
        _need(not assumptions.get('negative') or high < 0, 'negative symbol assumption is not valid on its box')
        _need(not assumptions.get('nonzero') or not low <= 0 <= high, 'nonzero symbol assumption is not valid on its box')
        _need(not assumptions.get('integer'), 'a continuous distribution parameter cannot carry an integer assumption')
        false_conditions = {'positive': high <= 0, 'nonnegative': high < 0,
                            'negative': low >= 0, 'nonzero': low == high == 0,
                            'integer': sp.ceiling(low) > sp.floor(high)}
        for attribute, condition in false_conditions.items():
            _need(assumptions.get(attribute) is not False or bool(condition),
                  'false-valued '+attribute+' assumption is not valid throughout the parameter box')
    for expression in probabilities:
        try:
            polynomial = sp.Poly(expression, *variables, domain=sp.QQ)
        except (sp.PolynomialError, sp.CoercionFailed) as exc:
            raise Unsupported('atom formulas must be rational polynomials') from exc
        _need(all(polynomial.degree(variable) <= 1 for variable in variables),
              'the entropy box rule requires separate affinity in each parameter')
    k.identity(sum(probabilities), sp.Integer(1))
    atom_ranges = _bound_values(probabilities, bounds, symbols)
    _need(all(low >= 0 and high <= 1 for low, high in atom_ranges),
          'the requested parameter box leaves the probability simplex')
    midpoint = {name: sum(bounds[name]) / 2 for name in names}
    _need(all(_substitute(expression, midpoint, symbols) > 0 for expression in probabilities),
          'the relative-interior entropy proof requires every atom to be positive in the box interior')

    marginals = {''.join(map(str, axes)): _marginal(probabilities, axes) for axes in _MARGINAL_SETS}
    projection = []
    for axes in combinations(range(3), 2):
        for outcome in product((0, 1), repeat=2):
            projection.append([int(tuple(state[axis] for axis in axes) == outcome) for state in _STATES])
    nullspace = k.nullspace(projection)
    _need(len(nullspace) == 1, 'pairwise marginal kernel does not have dimension one')
    kernel_vector = nullspace[0] / nullspace[0][0]
    _need(all(value in (-1, 1) for value in kernel_vector), 'unsupported marginal-kernel direction')
    derivatives = {name: [k.differentiate(expression, symbols[name]) for expression in probabilities]
                   for name in names}
    for name in names:
        for derivative in derivatives[name]:
            _need(k.differentiate(derivative, symbols[name]) == 0, 'failed separate-affinity derivative witness')
    candidates = []
    for name in names:
        velocity = derivatives[name]
        if not any(value != 0 for value in velocity) or not all(value.is_Rational for value in velocity):
            continue
        pair_derivatives = [k.differentiate(expression, symbols[name])
                            for axes in ('01', '02', '12') for expression in marginals[axes]]
        if all(value == 0 for value in pair_derivatives):
            candidates.append(name)
    _need(len(candidates) == 1, 'exactly one constant-velocity, pairwise-invariant parameter must be discoverable')
    fiber_name = candidates[0]
    fiber_variable = symbols[fiber_name]
    velocity = derivatives[fiber_name]
    scale = velocity[0]
    _need(scale != 0, 'vanishing fiber direction')
    for value, direction in zip(velocity, kernel_vector):
        k.identity(value, scale * direction)
    intercepts = [sp.expand(expression.subs(fiber_variable, 0)) for expression in probabilities]
    lower_candidates = [-intercept / slope for intercept, slope in zip(intercepts, velocity) if slope > 0]
    upper_candidates = [-intercept / slope for intercept, slope in zip(intercepts, velocity) if slope < 0]
    _need(lower_candidates and upper_candidates, 'bounded marginal fiber not established')
    feasible_lower = sp.Max(*lower_candidates)
    feasible_upper = sp.Min(*upper_candidates)

    markov = []
    independent_roots = []
    ordered_variables = [fiber_variable] + [variable for variable in variables if variable != fiber_variable]
    for condition in range(3):
        other = [axis for axis in range(3) if axis != condition]
        residuals = []
        for index, state in enumerate(_STATES):
            p_condition = sum(probabilities[j] for j, value in enumerate(_STATES)
                              if value[condition] == state[condition])
            p_first = sum(probabilities[j] for j, value in enumerate(_STATES)
                          if value[condition] == state[condition] and value[other[0]] == state[other[0]])
            p_second = sum(probabilities[j] for j, value in enumerate(_STATES)
                           if value[condition] == state[condition] and value[other[1]] == state[other[1]])
            residuals.append(sp.expand(probabilities[index] * p_condition - p_first * p_second))
        basis = k.groebner(residuals, ordered_variables)
        basis_values = [polynomial.as_expr() for polynomial in basis.polys]
        _need(len(basis_values) == 1, 'the conditional-independence locus is not a single complete linear ideal')
        polynomial = sp.Poly(basis_values[0], fiber_variable)
        _need(polynomial.degree() == 1 and all(value.is_Rational for value in polynomial.all_coeffs()),
              'this finite rule requires a rational constant conditional-independence root')
        root = -polynomial.nth(0) / polynomial.nth(1)
        independent_roots.append(root)
        markov.append({'conditioning_axis': condition, 'residuals': [k.s(value) for value in residuals],
                       'basis': [k.s(value) for value in basis_values], 'root': k.s(root),
                       'in_parameter_domain': bool(bounds[fiber_name][0] <= root <= bounds[fiber_name][1])})
    _need(len(set(independent_roots)) == 1, 'the three conditional-independence loci do not have one common root')
    independent_value = independent_roots[0]
    independent = [sp.expand(expression.subs(fiber_variable, independent_value)) for expression in probabilities]
    singleton = [marginals[str(axis)] for axis in range(3)]
    for index, state in enumerate(_STATES):
        k.identity(independent[index], sp.prod(singleton[axis][state[axis]] for axis in range(3)))
    for axes in combinations(range(3), 2):
        values = marginals[''.join(map(str, axes))]
        for index, outcome in enumerate(product((0, 1), repeat=2)):
            k.identity(values[index], sp.prod(singleton[axis][value] for axis, value in zip(axes, outcome)))
    independent_ranges = _bound_values(independent, bounds, symbols)
    _need(all(low > 0 for low, _ in independent_ranges),
          'the independent reference distribution must stay strictly positive')
    speed = abs(scale)
    positive = sp.prod(probabilities[i] for i, slope in enumerate(velocity) if slope > 0)
    negative = sp.prod(probabilities[i] for i, slope in enumerate(velocity) if slope < 0)
    stationary = sp.factor(positive - negative)
    stationary_constant = sp.prod(value for row in singleton for value in row)
    stationary_identity = speed * (fiber_variable - independent_value) * (
        speed**2 * (fiber_variable - independent_value)**2 + stationary_constant)
    k.identity(stationary, stationary_identity)
    constant_interval = k.interval(stationary_constant,
                                   {name: [k.s(value) for value in bounds[name]] for name in names})
    _need(constant_interval[0] > 0, 'positive entropy stationarity factor was not certified')
    relative_curvature = {}
    for name in names:
        base_derivatives = [k.differentiate(expression, symbols[name]) for expression in independent]
        for derivative in base_derivatives:
            _need(k.differentiate(derivative, symbols[name]) == 0, 'reference distribution is not separately affine')
        relative_curvature[name] = [sp.factor(first * base - value * base_first)
                                    for first, base, value, base_first in
                                    zip(derivatives[name], independent, probabilities, base_derivatives)]

    interval_cache = {}
    point_cache = {}

    def enclose(expression):
        key = k.s(expression)
        if key not in interval_cache:
            interval_cache[key] = _round_interval(k.interval(expression))
        return interval_cache[key]

    def evaluate_point(point):
        cache_key = tuple(point[name] for name in names)
        if cache_key in point_cache:
            return point_cache[cache_key]
        values = [_substitute(expression, point, symbols) for expression in probabilities]
        base = [_substitute(expression, point, symbols) for expression in independent]
        _need(all(value.is_Rational and value >= 0 for value in values), 'an entropy audit point is outside the simplex')
        _need(all(value > 0 for value in base), 'an entropy audit reference atom is not positive')
        entropy = _entropy(values)
        interaction = _negative_relative_entropy(values, base)
        result = {'at': {name: k.s(point[name]) for name in names},
                  'probabilities': [k.s(value) for value in values],
                  'H_expression': k.s(entropy), 'H_interval': enclose(entropy),
                  'I_expression': k.s(interaction), 'I_interval': enclose(interaction)}
        point_cache[cache_key] = result
        return result

    def analyze_box(box):
        vertices = [evaluate_point(point) for point in _vertices(box)]
        h_min = [str(min(Fraction(point['H_interval'][side]) for point in vertices)) for side in (0, 1)]
        i_min = [str(min(Fraction(point['I_interval'][side]) for point in vertices)) for side in (0, 1)]
        single_ranges = _bound_values([singleton[axis][1] for axis in range(3)], box, symbols)
        targets = [max(low, min(sp.Rational(1, 2), high)) for low, high in single_ranges]
        variable_biases = [name for name in names if name != fiber_name and box[name][0] != box[name][1]]
        if not variable_biases:
            upper_point = {name: pair[0] for name, pair in box.items()}
            upper_point[fiber_name] = max(box[fiber_name][0], min(independent_value, box[fiber_name][1]))
            evaluation = evaluate_point(upper_point)
            h_upper = {'expression': evaluation['H_expression'], 'interval': evaluation['H_interval'],
                       'attainment': evaluation['at']}
            i_upper = {'expression': evaluation['I_expression'], 'interval': evaluation['I_interval'],
                       'attainment': evaluation['at']}
            method = 'fiber-monotonicity'
        else:
            upper_entropy = sum((_entropy([target, 1 - target]) for target in targets), sp.Integer(0))
            attainment = None
            i_attainment = None
            if box[fiber_name][0] <= independent_value <= box[fiber_name][1]:
                base_box = dict(box)
                base_box[fiber_name] = (independent_value, independent_value)
                for point in _vertices(base_box):
                    if all(_substitute(singleton[axis][1], point, symbols) == targets[axis]
                           for axis in range(3)):
                        attainment = {name: k.s(point[name]) for name in names}
                        break
                independent_point = {name: sum(pair) / 2 for name, pair in box.items()}
                independent_point[fiber_name] = independent_value
                i_attainment = {name: k.s(independent_point[name]) for name in names}
            h_upper = {'expression': k.s(upper_entropy), 'interval': enclose(upper_entropy), 'attainment': attainment}
            i_upper = {'expression': '0', 'interval': ['0', '0'], 'attainment': i_attainment}
            method = 'separate-concavity'
        return {'box': {name: [k.s(value) for value in box[name]] for name in names},
                'method': method, 'vertices': vertices,
                'singleton_ranges': [[k.s(low), k.s(high)] for low, high in single_ranges],
                'singleton_entropy_targets': [k.s(value) for value in targets],
                'H_min_interval': h_min, 'I_min_interval': i_min,
                'H_upper': h_upper, 'I_upper': i_upper,
                'H_range': [h_min[0], h_upper['interval'][1]],
                'I_range': [i_min[0], i_upper['interval'][1]]}

    queries = spec['queries']
    _need(isinstance(queries, dict) and set(queries) == {'entropy_points', 'entropy_boxes'},
          'distribution queries must specify entropy_points and entropy_boxes')
    _need(isinstance(queries['entropy_points'], list) and isinstance(queries['entropy_boxes'], list),
          'entropy audit queries must be lists')
    _need(len(queries['entropy_points']) <= 128 and len(queries['entropy_boxes']) <= 32,
          'entropy audit exceeds the finite certificate budget')
    audit_points = []
    for query in queries['entropy_points']:
        _need(isinstance(query, dict) and set(query) == set(names), 'an entropy point must assign every parameter')
        point = {name: _rational(query[name], k) for name in names}
        _need(all(bounds[name][0] <= point[name] <= bounds[name][1] for name in names),
              'entropy point lies outside the declared parameter box')
        audit_points.append(evaluate_point(point))
    audit_boxes = []
    for query in queries['entropy_boxes']:
        _need(isinstance(query, dict) and set(query) == set(names), 'an entropy audit box must bound every parameter')
        box = {}
        for name in names:
            pair = query[name]
            _need(isinstance(pair, list) and len(pair) == 2, 'an entropy audit interval needs two endpoints')
            low, high = [_rational(value, k) for value in pair]
            _need(bounds[name][0] <= low <= high <= bounds[name][1], 'entropy box leaves the parameter domain')
            box[name] = (low, high)
        audit_boxes.append(analyze_box(box))
    whole_box = analyze_box(bounds)

    return {'rule': 'binary-marginal-fiber-entropy',
            'atom_order': [''.join(map(str, state)) for state in _STATES],
            'atoms': [k.s(expression) for expression in probabilities],
            'parameter_bounds': {name: [k.s(value) for value in bounds[name]] for name in names},
            'atom_box_ranges': [[k.s(low), k.s(high)] for low, high in atom_ranges],
            'marginals': {name: [k.s(expression) for expression in values] for name, values in marginals.items()},
            'projection_matrix': projection,
            'marginal_kernel': [k.s(value) for value in kernel_vector],
            'fiber': {'parameter': fiber_name, 'velocity': [k.s(value) for value in velocity],
                      'scale': k.s(scale), 'feasible_lower': k.s(feasible_lower),
                      'feasible_upper': k.s(feasible_upper), 'independent_value': k.s(independent_value)},
            'markov': markov,
            'independent_atoms': [k.s(expression) for expression in independent],
            'independent_atom_ranges': [[k.s(low), k.s(high)] for low, high in independent_ranges],
            'entropy': {'zero_convention': '0 log 0 = 0', 'log_base': '2',
                        'stationarity_polynomial': k.s(stationary),
                        'stationarity_constant': k.s(stationary_constant),
                        'stationarity_constant_interval': [str(value) for value in constant_interval],
                        'entropy_curvature_squares': {name: [k.s(value) for value in row] for name, row in derivatives.items()},
                        'interaction_curvature_squares': {name: [k.s(value) for value in row] for name, row in relative_curvature.items()},
                        'global': whole_box, 'points': audit_points, 'boxes': audit_boxes}}
