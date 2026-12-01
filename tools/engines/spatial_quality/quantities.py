"""Exact signed-area polynomials and invariants derived from scene vertices.

Public entry point: ``quantity_report(family, quantities)``. ``family`` has the
same scene, primitives, rational interval, and optional gestures fields as a
one-parameter polynomial family. This module does not import a reader optimizer,
the continuous-cell analyzer, or its root-isolation code.

Every quantity is ``{"id": "name", "terms": [[coefficient, polygon_id], ...]}``.
Coefficients are exact integers or rational strings. A polygon's signed area is
one half of its cyclic shoelace sum, evaluated directly from its declared vertex
coordinates. It is ordinary area for the counterclockwise simple polygons in the
examples; for a general cycle the declared quantity remains signed shoelace area.
This module does not silently take an absolute value or assert polygon simplicity.

The report gives ascending rational polynomial coefficients, global constancy,
a constant value or two rational parameters with different values, and the same
invariance data for every declared gesture interval. A singleton interval makes
any quantity constant on that interval. ``polynomial_constant`` distinguishes
this case from an identity in the polynomial ring Q[t]. A nonconstant degree-d
polynomial is evaluated at d+1 distinct rational interpolation points to find a
variation witness; equal endpoint values cannot defeat this procedure.
"""

import sympy as sp

from geometry import compile_scene, rational


T = sp.Symbol('t')


def _interval(raw, description):
    if not isinstance(raw, (list, tuple)) or len(raw) != 2:
        raise ValueError(description + ' requires two rational endpoints')
    low, high = map(rational, raw)
    if low > high:
        raise ValueError(description + ' endpoints are reversed')
    return low, high


def _coefficients(poly):
    return [str(value) for value in reversed(poly.all_coeffs())]


def _variation(poly, low, high):
    """A complete rational witness search, used only for nonconstant intervals."""
    degree = int(poly.degree())
    start_value = poly.eval(low)
    for index in range(1, degree + 1):
        parameter = low + (high-low) * sp.Rational(index, degree)
        value = poly.eval(parameter)
        if value != start_value:
            return {'parameters': [str(low), str(parameter)],
                    'values': [str(start_value), str(value)]}
    raise ArithmeticError('a nonconstant degree-d polynomial agreed at d+1 distinct points')


def _on_interval(poly, low, high):
    constant = bool(low == high or poly.degree() <= 0)
    return {
        'invariant': constant,
        'constant_value': str(poly.eval(low)) if constant else None,
        'counterexample': None if constant else _variation(poly, low, high),
    }


def quantity_report(family, quantities):
    """Derive signed polygon-area identities and exact gesture invariants."""
    if not isinstance(family, dict):
        raise ValueError('family must be a dictionary')
    if not isinstance(quantities, list):
        raise ValueError('quantities must be a list')
    low, high = _interval(family.get('interval'), 'family interval')
    compiled = compile_scene(family.get('scene', {}), family.get('primitives', []), T)
    raw_gestures = family.get('gestures', [{'id': 'full', 'interval': [str(low), str(high)]}])
    if not isinstance(raw_gestures, list):
        raise ValueError('gestures must be a list')
    gestures, gesture_ids = [], set()
    for gesture in raw_gestures:
        if not isinstance(gesture, dict) or set(gesture) != {'id', 'interval'}:
            raise ValueError('gesture requires exactly id and interval')
        name = gesture['id']
        if not isinstance(name, str) or not name or name in gesture_ids:
            raise ValueError('gesture ids must be distinct nonempty strings')
        left, right = _interval(gesture['interval'], 'gesture interval')
        if left < low or right > high:
            raise ValueError('gesture interval extends beyond the family interval')
        gestures.append((name, left, right))
        gesture_ids.add(name)
    areas = {}
    for name, vertices in compiled.polygons.items():
        points = [compiled.points[vertex] for vertex in vertices]
        expression = sum(
            a[0]*b[1] - a[1]*b[0]
            for a, b in zip(points, points[1:] + points[:1])
        ) / 2
        areas[name] = sp.Poly(sp.expand(expression), T, domain=sp.QQ)
    reports, names = [], set()
    for quantity in quantities:
        if not isinstance(quantity, dict) or set(quantity) != {'id', 'terms'}:
            raise ValueError('quantity requires exactly id and terms')
        name = quantity['id']
        if not isinstance(name, str) or not name or name in names:
            raise ValueError('quantity ids must be distinct nonempty strings')
        names.add(name)
        if not isinstance(quantity['terms'], list):
            raise ValueError('quantity terms must be a list')
        terms, expression = [], sp.Rational(0)
        for term in quantity['terms']:
            if not isinstance(term, (list, tuple)) or len(term) != 2:
                raise ValueError('each term requires a rational coefficient and polygon id')
            coefficient, polygon = rational(term[0]), term[1]
            if not isinstance(polygon, str) or polygon not in areas:
                raise ValueError('quantity refers to an unknown polygon')
            terms.append([str(coefficient), polygon])
            expression += coefficient * areas[polygon].as_expr()
        poly = sp.Poly(sp.expand(expression), T, domain=sp.QQ)
        global_data = _on_interval(poly, low, high)
        gesture_data = [
            {'id': gesture_id, 'interval': [str(left), str(right)],
             **_on_interval(poly, left, right)}
            for gesture_id, left, right in gestures
        ]
        reports.append({
            'id': name, 'terms': terms, 'coefficients': _coefficients(poly),
            'polynomial_constant': bool(poly.degree() <= 0),
            'globally_constant': global_data['invariant'],
            'constant_value': global_data['constant_value'],
            'counterexample': global_data['counterexample'],
            'gestures': gesture_data,
            'gesture_invariant': all(record['invariant'] for record in gesture_data),
        })
    return {
        'schema': 'q58-quantities/1', 'parameter': 't', 'semantics': 'signed_shoelace_area',
        'interval': [str(low), str(high)],
        'polygon_areas': {name: _coefficients(poly) for name, poly in areas.items()},
        'quantities': reports,
    }
