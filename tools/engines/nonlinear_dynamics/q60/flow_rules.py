"""Finite, equation-driven planar-flow searches and exact theorem witnesses.

The two accepted structural classes are disclosed in proofs/flow.md.  No title,
identifier, or example name participates in rule selection.
"""
from fractions import Fraction
from itertools import combinations

import sympy as sp

from kernel import Unsupported


def _strings(matrix, k):
    return [[k.s(value) for value in row] for row in sp.Matrix(matrix).tolist()]


def _variables(expressions, first=()):
    symbols = set().union(*(sp.sympify(e).free_symbols for e in expressions))
    return list(first) + sorted(symbols - set(first), key=str)


def _lie(expression, field, state, k):
    return k.normal(sum(k.differentiate(expression, z) * f for z, f in zip(state, field)))


def _columns_matrix(columns, state):
    """Coefficient map from a fixed finite ansatz to polynomial identities."""
    if not columns or not columns[0]:
        raise Unsupported('empty finite ansatz')
    rows = []
    for component in range(len(columns[0])):
        polynomials = [sp.Poly(sp.cancel(column[component]), *state) for column in columns]
        monomials = set().union(*(set(p.monoms()) for p in polynomials))
        for monomial in sorted(monomials, reverse=True):
            row = [p.coeff_monomial(monomial) for p in polynomials]
            if any(value != 0 for value in row):
                rows.append(row)
    if not rows:
        raise Unsupported('the coefficient map has no nonzero rows')
    return sp.Matrix(rows)


def _sign(expression, k, bounds):
    expression = k.normal(expression)
    if expression.is_positive is True:
        return 1
    if expression.is_negative is True:
        return -1
    try:
        lower, upper = k.interval(expression, bounds)
    except (ValueError, TypeError, KeyError):
        return None
    return 1 if lower > 0 else -1 if upper < 0 else None


def _minor(matrix, rank, k, bounds, nonzero_factor=sp.Integer(1)):
    """A verified nonzero minor closes the possible exceptional-rank gap."""
    if rank == 0:
        return {'rows': [], 'columns': [], 'determinant': '1',
                'nonzero_factor': '1', 'quotient': '1', 'quotient_sign': 1}
    for rows in combinations(range(matrix.rows), rank):
        for columns in combinations(range(matrix.cols), rank):
            determinant = k.normal(matrix.extract(rows, columns).det())
            if determinant == 0:
                continue
            quotient = k.normal(determinant / nonzero_factor)
            sign = _sign(quotient, k, bounds)
            if sign is not None:
                return {'rows': list(rows), 'columns': list(columns),
                        'determinant': k.s(determinant),
                        'nonzero_factor': k.s(nonzero_factor),
                        'quotient': k.s(quotient), 'quotient_sign': sign}
    raise Unsupported('no uniform nonzero rank minor in the finite sign vocabulary')


def _symmetry_matrix(field, state, k):
    x, y = state
    candidates = [(x, 0), (y, 0), (0, x), (0, y)]
    jacobian = sp.Matrix([[k.differentiate(f, z) for z in state] for f in field])
    columns = []
    for candidate in candidates:
        candidate = sp.Matrix(candidate)
        derivative = sp.Matrix([[k.differentiate(s, z) for z in state] for s in candidate])
        bracket = jacobian * candidate - derivative * sp.Matrix(field)
        columns.append(tuple(map(k.normal, bracket)))
    return _columns_matrix(columns, state)


def _symmetry_witness(field, state, k, bounds, anisotropy=None):
    matrix = _symmetry_matrix(field, state, k)
    strata = []
    if anisotropy is not None and anisotropy != 0 and anisotropy.free_symbols:
        parameters = _variables(list(matrix) + [anisotropy])
        ideal = k.groebner([anisotropy], parameters)
        reduced = matrix.applyfunc(lambda value: k.normal(ideal.reduce(sp.expand(value))[1]))
        basis = k.nullspace(reduced)
        strata.append({'relation': '=0', 'polynomial': k.s(anisotropy),
                       'dimension': len(basis),
                       'basis': [[k.s(v) for v in vector] for vector in basis],
                       'minor': _minor(reduced, 4-len(basis), k, bounds)})
        basis = k.nullspace(matrix)
        strata.append({'relation': '!=0', 'polynomial': k.s(anisotropy),
                       'dimension': len(basis),
                       'basis': [[k.s(v) for v in vector] for vector in basis],
                       'minor': _minor(matrix, 4-len(basis), k, bounds, anisotropy)})
    else:
        basis = k.nullspace(matrix)
        strata.append({'relation': 'all', 'polynomial': '0', 'dimension': len(basis),
                       'basis': [[k.s(v) for v in vector] for vector in basis],
                       'minor': _minor(matrix, 4-len(basis), k, bounds)})
    return {'coefficient_matrix': _strings(matrix, k), 'strata': strata}


def _view_parameters(spec, k, state):
    view = spec.get('view', {})
    parameters = view.get('parameters', {})
    needed = set().union(*(k.p(text).free_symbols for text in spec['equations'])) - set(state)
    if set(parameters) != {str(z) for z in needed}:
        raise Unsupported('the view must specialize every equation parameter exactly once')
    substitution = {}
    for name, text in parameters.items():
        value = k.p(text)
        if value.is_Rational is not True:
            raise Unsupported('view parameters must be exact rational numbers')
        symbol = k.symbols[name]
        for assumption, required in spec['symbols'][name].items():
            if getattr(value, 'is_'+assumption) is not required:
                raise Unsupported('view specialization violates a declared '+assumption+' assumption')
        if symbol.is_positive is True and value <= 0:
            raise Unsupported('view specialization violates a positive parameter assumption')
        if symbol.is_nonnegative is True and value < 0:
            raise Unsupported('view specialization violates a nonnegative parameter assumption')
        if symbol.is_negative is True and value >= 0:
            raise Unsupported('view specialization violates a negative parameter assumption')
        if symbol.is_nonzero is True and value == 0:
            raise Unsupported('view specialization violates a nonzero parameter assumption')
        if name in spec.get('parameter_bounds', {}):
            lower, upper = map(k.p, spec['parameter_bounds'][name])
            if not lower <= value <= upper:
                raise Unsupported('view specialization violates a parameter interval')
        substitution[symbol] = value
    return substitution


def _quadratic_darboux(spec, k, state, field, bounds):
    x, y = state
    if any(set(spec['symbols'][str(z)])-{'real'} or z.is_real is not True for z in state):
        raise Unsupported('the full-plane theorem requires unrestricted real state variables')
    radius = x*x + y*y
    origin = {x: 0, y: 0}
    if any(k.normal(f.subs(origin)) != 0 for f in field):
        raise Unsupported('the bounded quadratic search requires an equilibrium at the origin')
    jacobian = sp.Matrix([[k.differentiate(f, z).subs(origin) for z in state] for f in field])
    growth = k.normal(sp.trace(jacobian)/2)
    if (not growth.is_Symbol or set(spec['symbols'][str(growth)])-{'real'}
            or growth.is_real is not True or str(growth) in bounds):
        raise Unsupported('the growth stratum search requires one unrestricted real growth symbol')
    if k.normal(jacobian[0, 0]-growth) != 0 or k.normal(jacobian[1, 1]-growth) != 0:
        raise Unsupported('the finite quadratic rule requires equal diagonal linear growth')
    linear = jacobian * sp.Matrix(state)
    remainder = sp.Matrix(field) - linear
    damping = k.normal(-sum(z*r for z, r in zip(state, remainder))/radius**2)
    if damping.free_symbols & set(state) or _sign(damping, k, bounds) != 1:
        raise Unsupported('no positive cubic radial damping was discovered')
    for z, r in zip(state, remainder):
        k.identity(r, -damping*radius*z)
    a_rotation, b_rotation = -jacobian[0, 1], jacobian[1, 0]
    if _sign(a_rotation, k, bounds) != 1 or _sign(b_rotation, k, bounds) != 1:
        raise Unsupported('the angular coefficients do not have certified positive sign')

    basis = [x*x, x*y, y*y]
    columns = [(_lie(b, linear, state, k)-2*growth*b,) for b in basis]
    search_matrix = _columns_matrix(columns, state)
    nullspace = k.nullspace(search_matrix)
    candidates = []
    for vector in nullspace:
        denominator = sp.lcm([sp.denom(value) for value in vector])
        primitive = [k.normal(denominator*value) for value in vector]
        for sign in (1, -1):
            candidate = [sign*value for value in primitive]
            if candidate[1] != 0:
                continue
            first = k.interval(candidate[0], bounds)
            last = k.interval(candidate[2], bounds)
            if first[0] > 0 and last[0] > 0:
                candidates.append((candidate, first, last))
    if not candidates:
        raise Unsupported('no positive diagonal quadratic in the finite nullspace search')
    coefficients, first_interval, last_interval = candidates[0]
    quadratic = k.normal(sum(c*b for c, b in zip(coefficients, basis)))
    lower = min(first_interval[0], last_interval[0])
    upper = max(first_interval[1], last_interval[1])
    lower_expr, upper_expr = sp.Rational(str(lower)), sp.Rational(str(upper))
    lie_quadratic = _lie(quadratic, field, state, k)
    cofactor = 2*(growth-damping*radius)
    k.identity(lie_quadratic, quadratic*cofactor)

    wedge = k.normal(x*field[1]-y*field[0])
    ideal_scale = k.normal(quadratic/wedge)
    if ideal_scale.free_symbols & set(state) or _sign(ideal_scale, k, bounds) != 1:
        raise Unsupported('the positive quadratic is not a positive ideal angular witness')
    multipliers = [-ideal_scale*y, ideal_scale*x]
    k.identity(quadratic, sum(m*f for m, f in zip(multipliers, field)))
    variables = _variables(field, state)
    ideal = k.groebner(field, variables)
    remainder = k.normal(ideal.reduce(sp.expand(quadratic))[1])
    if remainder != 0:
        raise Unsupported('quadratic equilibrium witness is not in the polynomial ideal')

    lie_radius = _lie(radius, field, state, k)
    divergence = sum(k.differentiate(f, z) for f, z in zip(field, state))
    dulac_divergence = k.normal(divergence/quadratic-lie_quadratic/quadratic**2)
    k.identity(dulac_divergence, -2*damping*radius/quadratic)
    anisotropy = k.normal(a_rotation-b_rotation)
    symmetry = _symmetry_witness(field, state, k, bounds, anisotropy)
    frequency_squared = k.normal(a_rotation*b_rotation)
    frequency_interval = k.interval(frequency_squared, bounds)
    if frequency_interval[0] <= 0:
        raise Unsupported('the frequency-square interval does not exclude zero')
    k.identity(jacobian.det(), growth**2+frequency_squared)
    transversality = k.differentiate(growth, growth)
    k.identity(transversality, 1)
    _view_parameters(spec, k, state)

    lower_level = k.normal(lower_expr*growth/(2*damping))
    upper_level = k.normal(2*upper_expr*growth/damping)
    return {
        'rule': 'positive_quadratic_darboux_planar',
        'quadratic': k.s(quadratic), 'radius_squared': k.s(radius),
        'lie_quadratic': k.s(lie_quadratic), 'lie_radius': k.s(lie_radius),
        'cofactor': k.s(cofactor), 'growth': k.s(growth), 'damping': k.s(damping),
        'linear_part': _strings(jacobian, k),
        'frequency_squared': k.s(frequency_squared),
        'frequency_interval': list(map(str, frequency_interval)),
        'quadratic_search': {'basis': list(map(k.s, basis)),
                             'matrix': _strings(search_matrix, k),
                             'nullspace': [[k.s(v) for v in vector] for vector in nullspace],
                             'coefficients': list(map(k.s, coefficients))},
        'coercive_bounds': {'lower': str(lower), 'upper': str(upper),
                            'coefficient_intervals': [list(map(str, first_interval)),
                                                      list(map(str, last_interval))]},
        'equilibrium_ideal': {'point': ['0', '0'], 'target': k.s(quadratic),
                              'multipliers': list(map(k.s, multipliers)),
                              'variables': list(map(str, variables)),
                              'basis': [k.s(p.as_expr()) for p in ideal.polys],
                              'remainder': k.s(remainder), 'orientation_scale': k.s(ideal_scale)},
        'linear_symmetry': symmetry,
        'annulus': {'growth_sign': 1, 'lower_level': k.s(lower_level),
                    'upper_level': k.s(upper_level),
                    'inner_lie_lower': k.s(growth*lower_level),
                    'outer_lie_upper': k.s(-2*growth*upper_level)},
        'dulac': {'multiplier': k.s(1/quadratic), 'divergence': k.s(dulac_divergence),
                  'log_floquet_integrand': k.s(-2*damping*radius)},
        'circle': {'condition': k.s(anisotropy), 'relation': '=0',
                   'level': k.s(growth/damping), 'angular_speed': k.s(b_rotation),
                   'noncircular_obstruction': k.s(lie_radius-2*radius*(growth-damping*radius))},
        'bifurcation': {'parameter': k.s(growth), 'critical_value': '0',
                        'transversality': k.s(transversality),
                        'strata': [
                            {'sign': -1, 'origin': 'globally_asymptotically_stable', 'periodic_orbits': 0},
                            {'sign': 0, 'origin': 'nonhyperbolic_globally_asymptotically_stable', 'periodic_orbits': 0},
                            {'sign': 1, 'origin': 'unstable', 'periodic_orbits': 1}]}
    }


def _level_box(spec, k, state, equilibrium, weights):
    substitution = _view_parameters(spec, k, state)
    level = k.p(spec.get('view', {}).get('level', '1'))
    if level.is_Rational is not True or level <= 0:
        raise Unsupported('a level query must be a positive rational number')
    normalized, absolute, values = [], [], []
    for center, weight in zip(equilibrium, weights):
        center = k.normal(center.subs(substitution))
        weight = k.normal(weight.subs(substitution))
        if center.is_Rational is not True or center <= 0 or weight.is_Rational is not True or weight <= 0:
            raise Unsupported('the level-box view needs a positive rational equilibrium and weights')
        endpoints, endpoint_values = [], []
        for direction in (-1, 1):
            for exponent in range(1, 33):
                endpoint = sp.Rational(2)**(direction*exponent)
                expression = weight*(endpoint-1-sp.log(endpoint))
                interval = k.interval(expression)
                if interval[0] > Fraction(str(level)):
                    endpoints.append(endpoint)
                    endpoint_values.append({'expression': k.s(expression),
                                             'interval': list(map(str, interval))})
                    break
            else:
                raise Unsupported('the finite 32-step logarithmic level bracket budget was exhausted')
        normalized.append(list(map(k.s, endpoints)))
        absolute.append([k.s(center*endpoint) for endpoint in endpoints])
        values.append(endpoint_values)
    return {'level': k.s(level), 'normalized_bounds': normalized,
            'absolute_bounds': absolute, 'barrier_values': values}


def _separable_logarithmic(spec, k, state, field, bounds):
    x, y = state
    percap = [k.normal(f/z) for f, z in zip(field, state)]
    if any(sp.Poly(expression, *state).total_degree() > 1 for expression in percap):
        raise Unsupported('the finite logarithmic rule requires affine per-capita equations')
    b = k.normal(-k.differentiate(percap[0], y))
    c = k.normal(k.differentiate(percap[1], x))
    damping = k.normal(-k.differentiate(percap[0], x))
    d = k.normal(-percap[1].subs({x: 0, y: 0}))
    if k.differentiate(percap[1], y) != 0:
        raise Unsupported('the finite logarithmic rule has one logistic self-interaction')
    if damping != 0 and damping.is_nonnegative is not True:
        raise Unsupported('the logistic coefficient needs a nonnegative symbolic assumption')
    if any(_sign(value, k, bounds) != 1 for value in (b, c, d)):
        raise Unsupported('positive predator-prey cross-interaction signs were not proved')
    a = k.normal(percap[0].subs({x: 0, y: 0})-damping*d/c)
    if _sign(a, k, bounds) != 1:
        raise Unsupported('positive coexistence was not proved')
    equilibrium = [k.normal(d/c), k.normal(a/b)]
    substitution = dict(zip(state, equilibrium))
    k.identity(field[0], x*(a+damping*d/c-b*y-damping*x))
    k.identity(field[1], y*(c*x-d))
    for f in field:
        k.identity(f.subs(substitution), 0)

    inverses = [sp.Symbol('inv_state_0'), sp.Symbol('inv_state_1')]
    cleared = [sp.cancel(f).as_numer_denom() for f in field]
    for numerator, denominator in cleared:
        if denominator.free_symbols & set(state) or _sign(denominator, k, bounds) != 1:
            raise Unsupported('state-independent positive equation denominators are required')
    generators = [pair[0] for pair in cleared] + [inverse*z-1 for inverse, z in zip(inverses, state)]
    variables = _variables(generators, inverses+list(state))
    ideal = k.groebner(generators, variables)
    targets, prefactors = [], []
    denominator_product = sp.prod(pair[1] for pair in cleared)
    for z, center in zip(state, equilibrium):
        numerator, denominator = sp.cancel(z-center).as_numer_denom()
        for exponent in range(5):
            target = sp.expand(numerator*denominator_product**exponent)
            if k.normal(ideal.reduce(target)[1]) == 0:
                prefactor = k.normal(denominator*denominator_product**exponent)
                if _sign(prefactor, k, bounds) != 1:
                    raise Unsupported('an equilibrium saturation prefactor is not positive')
                targets.append(target)
                prefactors.append(prefactor)
                break
        else:
            raise Unsupported('the finite saturated-ideal membership search failed')
    relation_multipliers = [[sp.Integer(0), 1/y], [-1/x, -damping/(c*y)]]
    relations = [c*x-d, b*y-a]
    for relation, multipliers in zip(relations, relation_multipliers):
        k.identity(relation, sum(m*f for m, f in zip(multipliers, field)))

    basis = [x, y, sp.log(x), sp.log(y)]
    lie_basis = [_lie(expression, field, state, k) for expression in basis]
    columns = []
    for expression, derivative in zip(basis, lie_basis):
        columns.append((k.differentiate(derivative, y),
                        k.differentiate(expression, x).subs(substitution),
                        k.differentiate(expression, y).subs(substitution)))
    matrix = _columns_matrix(columns, state)
    nullspace = k.nullspace(matrix)
    if len(nullspace) != 1 or nullspace[0][0] == 0:
        raise Unsupported('no one-dimensional stationary separable-log ansatz was discovered')
    coefficients = [k.normal(value*c/nullspace[0][0]) for value in nullspace[0]]
    potential = k.normal(sum(coefficient*expression for coefficient, expression in zip(coefficients, basis)))
    lie_potential = _lie(potential, field, state, k)
    k.identity(lie_potential, -c*damping*(x-equilibrium[0])**2)
    centered = d*(x/equilibrium[0]-1-sp.log(x/equilibrium[0])) + a*(y/equilibrium[1]-1-sp.log(y/equilibrium[1]))
    k.identity(centered, potential-potential.subs(substitution))
    hessian = sp.Matrix([[k.differentiate(k.differentiate(potential, z), t) for t in state] for z in state])
    k.identity(hessian[0, 0], d/x**2)
    k.identity(hessian[1, 1], a/y**2)
    k.identity(hessian[0, 1], 0)
    invariant_restriction = k.normal(field[0].subs(x, equilibrium[0]))
    k.identity(invariant_restriction, b*equilibrium[0]*(equilibrium[1]-y))
    dulac_divergence = k.normal(sum(k.differentiate(f/(x*y), z) for f, z in zip(field, state)))
    k.identity(dulac_divergence, -damping/y)
    jacobian = sp.Matrix([[k.differentiate(f, z) for z in state] for f in field]).subs(substitution)
    trace, determinant = k.normal(sp.trace(jacobian)), k.normal(jacobian.det())
    discriminant = k.normal(trace**2-4*determinant)
    threshold = k.normal(2*c*sp.sqrt(a/d))
    k.identity(threshold**2*d*d/(c*c), 4*a*d)
    symmetry = _symmetry_witness(field, state, k, bounds)
    level_box = _level_box(spec, k, state, equilibrium, [d, a])
    return {
        'rule': 'separable_logarithmic_planar',
        'per_capita': list(map(k.s, percap)),
        'coefficients': {'growth_at_coexistence': k.s(a), 'prey_effect': k.s(b),
                         'predator_effect': k.s(c), 'predator_loss': k.s(d),
                         'damping': k.s(damping)},
        'equilibrium': list(map(k.s, equilibrium)),
        'equilibrium_ideal': {'inverse_symbols': list(map(str, inverses)),
                              'variables': list(map(str, variables)),
                              'generators': list(map(k.s, generators)),
                              'basis': [k.s(p.as_expr()) for p in ideal.polys],
                              'targets': list(map(k.s, targets)),
                              'positive_prefactors': list(map(k.s, prefactors)),
                              'relations': list(map(k.s, relations)),
                              'relation_multipliers': [[k.s(m) for m in row] for row in relation_multipliers]},
        'potential_search': {'basis': list(map(k.s, basis)), 'matrix': _strings(matrix, k),
                             'nullspace': [[k.s(v) for v in vector] for vector in nullspace],
                             'coefficient_vector': list(map(k.s, coefficients))},
        'potential': k.s(potential), 'centered_potential': k.s(centered),
        'lie_potential': k.s(lie_potential), 'hessian': _strings(hessian, k),
        'dissipation': {'coefficient': k.s(c*damping), 'square': k.s(x-equilibrium[0]),
                        'zero_set_coordinate': str(x), 'invariant_restriction': k.s(invariant_restriction),
                        'dulac_multiplier': k.s(1/(x*y)), 'dulac_divergence': k.s(dulac_divergence)},
        'linear_symmetry': symmetry,
        'spectral': {'trace': k.s(trace), 'determinant': k.s(determinant),
                     'discriminant': k.s(discriminant), 'positive_damping_transition': k.s(threshold)},
        'bifurcation': {'parameter_expression': k.s(damping), 'critical_value': '0',
                        'strata': ([{'sign': 0, 'type': 'center_with_periodic_regular_levels'}]
                                   if damping == 0 else
                                   [{'sign': 0, 'type': 'center_with_periodic_regular_levels'},
                                    {'sign': 1, 'type': 'globally_asymptotically_stable_no_cycles'}])},
        'level_box': level_box
    }


def derive_flow(spec, k):
    required = {'kind', 'symbols', 'state', 'equations', 'domain', 'parameter_bounds', 'queries', 'view'}
    optional = {'id', 'title', 'description'}
    if not isinstance(spec, dict) or not required <= set(spec) or set(spec)-required-optional:
        raise Unsupported('missing or unrecognized mathematical flow specification fields')
    if (not isinstance(spec['view'], dict) or 'parameters' not in spec['view']
            or set(spec['view'])-{'parameters', 'level', 'initial_points'}):
        raise Unsupported('missing or unrecognized flow view query fields')
    if not isinstance(spec['queries'], list) or not spec['queries'] or not all(isinstance(q, str) for q in spec['queries']):
        raise Unsupported('flow queries must be a nonempty list of mathematical query names')
    if (spec.get('kind') != 'flow' or not isinstance(spec['state'], list)
            or not isinstance(spec['equations'], list) or len(spec['state']) != 2 or len(spec['equations']) != 2):
        raise Unsupported('the flow rules require two state variables and two equations')
    state = [k.p(name) for name in spec['state']]
    if len(set(state)) != 2 or any(not z.is_Symbol for z in state):
        raise Unsupported('state variables must be distinct declared symbols')
    field = [k.p(expression) for expression in spec['equations']]
    bounds = spec.get('parameter_bounds', {})
    if not isinstance(bounds, dict):
        raise Unsupported('parameter bounds must be a mapping')
    for name, pair in bounds.items():
        if name not in k.symbols or k.symbols[name] in state or not isinstance(pair, list) or len(pair) != 2:
            raise Unsupported('invalid parameter interval declaration')
        lower, upper = map(k.p, pair)
        if not lower.is_Rational or not upper.is_Rational or lower > upper:
            raise Unsupported('parameter bounds must be ordered rational endpoints')
    allowed_queries = {'equilibria', 'linear_symmetries', 'lyapunov_or_integral',
                       'bifurcation', 'periodic_enclosure'}
    if set(spec.get('queries', [])) - allowed_queries:
        raise Unsupported('an unrecognized planar-flow query was requested')
    domain = spec.get('domain', [])
    if domain == []:
        return _quadratic_darboux(spec, k, state, field, bounds)
    expected = [{'expression': str(z), 'relation': '>0'} for z in state]
    if domain == expected and all(z.is_positive is True for z in state):
        return _separable_logarithmic(spec, k, state, field, bounds)
    raise Unsupported('only the full plane and the declared positive quadrant are in this finite flow scope')
