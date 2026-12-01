"""Affine multivariate scene fragment with exact scalar-reading certificates.

An affine coordinate [c,b1,...,bd] denotes c+sum bi*xi. The domain is an
open box. A reflection has an explicitly declared point permutation; interval
certificates prove that no other marked point can be the image. Equality of the
derived affine rows with the query row space proves the geometric equivalence.
The unmarked finite-point-set predicate is therefore checked, not assumed.
"""


import sympy as sp


from geometry import rational


from specification import digest


def linear_model(spec):
    names = spec['variables']
    d = len(names)
    if len(set(names)) != d or any(not isinstance(x, str) for x in names):
        raise ValueError('variables must be distinct strings')

    def vector(values, length):
        if not isinstance(values, list) or len(values) != length:
            raise ValueError('incorrect affine vector length')
        return [rational(x) for x in values]

    center = vector(spec['center'], d)
    radius = vector(spec['radius'], d)
    if any(x <= 0 for x in radius):
        raise ValueError('open-box radii must be positive')
    points = {}
    for name, xy in spec.get('points', {}).items():
        if not isinstance(name, str) or len(xy) != 2:
            raise ValueError('invalid affine point')
        points[name] = [vector(v, d + 1) for v in xy]
    symbols = {name: vector(form, d + 1) for name, form in spec.get('symbols', {}).items()}
    site_forms = []
    for selector in spec.get('site_selectors', []):
        if selector['kind'] == 'coordinate':
            if type(selector['axis']) is not int or selector['axis'] not in (0, 1):
                raise ValueError('axis must be 0 or 1')
            form = points[selector['point']][selector['axis']]
        elif selector['kind'] == 'symbol':
            form = symbols[selector['name']]
        else:
            raise ValueError('invalid affine site kind')
        site_forms.append({'id': 'site:' + selector['id'], 'constant': str(form[0]),
                           'coefficients': [str(x) for x in form[1:]]})
    query_rows = [vector(row, d) for row in spec['query_rows']]

    def rank(rows):
        return sp.Matrix(rows).rank() if rows else 0

    def midpoint(form):
        return form[0] + sum((a * b for a, b in zip(form[1:], center)), sp.Rational(0))

    def interval(form):
        middle = midpoint(form)
        deviation = sum((abs(a) * b for a, b in zip(form[1:], radius)), sp.Rational(0))
        return middle - deviation, middle + deviation, bool(any(form[1:]))

    query_rank = rank(query_rows)
    reflection = spec.get('reflection')
    if reflection is None:
        if any(any(form[1:]) for xy in points.values() for form in xy):
            raise ValueError('the table fragment requires fixed geometric coordinates')
        geometry = {'kind': 'fixed_geometry', 'equivalent_to_query': query_rank == 0,
                    'query_rank': query_rank}
    else:
        matrix = sp.Matrix([vector(row, 2) for row in reflection['matrix']])
        offset = vector(reflection.get('offset', [0, 0]), 2)
        if matrix.shape != (2, 2) or matrix.T * matrix != sp.eye(2) or matrix.det() != -1:
            raise ValueError('a rational reflection matrix is required')
        if matrix * sp.Matrix(offset) + sp.Matrix(offset) != sp.zeros(2, 1):
            raise ValueError('glide reflections are outside this reflection fragment')
        chosen = reflection['points']
        permutation = reflection['permutation']
        if (len(set(chosen)) != len(chosen) or not set(chosen) <= set(points)
                or set(permutation) != set(chosen) or set(permutation.values()) != set(chosen)
                or any(permutation[permutation[p]] != p for p in chosen)):
            raise ValueError('point permutation must be an involutive bijection')
        equation_rows, exclusions = [], []
        for point in chosen:
            transformed = [[sum((matrix[axis, k] * points[point][k][i] for k in range(2)), sp.Rational(0))
                            + (offset[axis] if i == 0 else 0) for i in range(d + 1)] for axis in range(2)]
            partner = permutation[point]
            for axis in range(2):
                difference = [a - b for a, b in zip(transformed[axis], points[partner][axis])]
                if midpoint(difference) != 0:
                    raise ValueError('declared reflection does not hold at the query-true center')
                if any(difference[1:]):
                    equation_rows.append(difference[1:])
            for other in chosen:
                if other == partner:
                    continue
                certificate = None
                for axis in range(2):
                    difference = [a - b for a, b in zip(transformed[axis], points[other][axis])]
                    lower, upper, nonconstant = interval(difference)
                    excludes_zero = lower > 0 or upper < 0 or (nonconstant and (lower == 0 or upper == 0))
                    if excludes_zero:
                        certificate = {'point': point, 'excluded_target': other, 'axis': axis,
                                       'difference': [str(x) for x in difference],
                                       'lower': str(lower), 'upper': str(upper), 'open_range': nonconstant}
                        break
                if certificate is None:
                    raise ValueError('cannot certify the declared unique reflection partner on this open box')
                exclusions.append(certificate)
        if rank(equation_rows) != query_rank or rank(equation_rows + query_rows) != query_rank:
            raise ValueError('geometric reflection equations are not equivalent to the mathematical query')
        geometry = {'kind': 'reflection', 'primitive': 'geom:' + reflection['id'],
                    'equivalent_to_query': True, 'query_rank': query_rank,
                    'equation_rows': [[str(x) for x in row] for row in equation_rows],
                    'partner_exclusions': exclusions}
    model = {'variables': names, 'center': [str(x) for x in center], 'radius': [str(x) for x in radius],
             'site_forms': site_forms, 'query_rows': [[str(x) for x in row] for row in query_rows]}
    return model, geometry

