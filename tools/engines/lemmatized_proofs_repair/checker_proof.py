"""Independent mathematical verification of proof certificates.

This module imports only the independent checker arithmetic, never a solver.
It reconstructs every constructor and proves the universal quadratic identity
by coefficient equality. No geometric theorem name is a dispatch key.
"""
from fractions import Fraction
from itertools import combinations, permutations
try:
    from . import checker_math as cm
except ImportError:
    import checker_math as cm


def need(test, message):
    if not test:
        raise ValueError(message)


class F:
    """Independent rational-function arithmetic without solver normalization."""
    __slots__ = ('p', 'q', 'names')

    def __init__(self, raw, names, pair=None):
        self.names = names
        if isinstance(raw, F):
            self.p, self.q = raw.p, raw.q
        elif pair is not None:
            self.p, self.q = pair
        else:
            self.p, self.q = cm.expression(raw, names)
        need(bool(self.q), 'zero rational-function denominator')

    def cast(self, value):
        return value if isinstance(value, F) else F(value, self.names)

    def __add__(self, other):
        other = self.cast(other)
        if self.q == other.q:
            return F(0, self.names, (cm.ma(self.p, other.p), self.q))
        return F(0, self.names, (cm.ma(cm.mm(self.p, other.q), cm.mm(other.p, self.q)), cm.mm(self.q, other.q)))

    __radd__ = __add__

    def __neg__(self):
        return F(0, self.names, ({m: -c for m, c in self.p.items()}, self.q))

    def __sub__(self, other):
        return self+-self.cast(other)

    def __rsub__(self, other):
        return self.cast(other)+-self

    def __mul__(self, other):
        other = self.cast(other)
        return F(0, self.names, (cm.mm(self.p, other.p), cm.mm(self.q, other.q)))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = self.cast(other)
        need(bool(other.p), 'identically zero divisor')
        return F(0, self.names, (cm.mm(self.p, other.q), cm.mm(self.q, other.p)))

    def __rtruediv__(self, other):
        return self.cast(other)/self

    def __pow__(self, exponent):
        need(type(exponent) is int and exponent >= 0, 'invalid exact power')
        return F(0, self.names, (cm.mp(self.p, exponent, len(self.names)), cm.mp(self.q, exponent, len(self.names))))

    def __bool__(self):
        return bool(self.p)

    def __eq__(self, other):
        return not (self-self.cast(other))


def same(a, b):
    if isinstance(a, F) or isinstance(b, F):
        return a == b
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return set(a) == set(b) and all(same(a[k], b[k]) for k in a)
    return a == b


def dot(a, b):
    need(len(a) == len(b) and bool(a), 'dot product shape mismatch')
    return sum((x*y for x, y in zip(a, b)), a[0].cast(0))


def cross(a, b):
    need(len(a) == len(b) == 3, 'cross product requires three coordinates')
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def det(a):
    total = a[0][0].cast(0)
    for p in permutations(range(len(a))):
        term = a[0][0].cast((-1)**sum(p[i] > p[j] for i in range(len(a)) for j in range(i+1, len(a))))
        for i, j in enumerate(p):
            term *= a[i][j]
        total += term
    return total


def minors(a, k):
    return [det([[a[i][j] for j in cols] for i in rows])
            for rows in combinations(range(len(a)), k)
            for cols in combinations(range(len(a[0])), k)]


def sphere_matrix(center, radius):
    f = center[0].cast
    q = [[f(1 if i == j and i < 3 else 0) for j in range(4)] for i in range(4)]
    for i in range(3):
        q[i][3] = q[3][i] = -center[i]
    q[3][3] = dot(center, center)-radius
    return q


def cone_matrix(vertex, axis, opening):
    f, aa = axis[0].cast, dot(axis, axis)
    m = [[(aa if i == j else f(0))-(1+opening)*axis[i]*axis[j] for j in range(3)] for i in range(3)]
    linear = [-dot(row, vertex) for row in m]
    return [row+[linear[i]] for i, row in enumerate(m)]+[linear+[-dot(vertex, linear)]]


CAPS = {
    **{op: ['spatial_incidence'] for op in ('base_plane', 'apex_above', 'lift', 'perpendicular3', 'join3',
                                         'meet_line_line3', 'join_plane', 'restrict_plane')},
    **{op: ['spatial_metric'] for op in ('axis_extract', 'axis_offset', 'orthogonal_foot', 'meet_plane_plane')},
    **{op: ['spatial_metric', 'quadric_tangency'] for op in ('sphere', 'cone', 'plane_sphere_circle',
                   'tangent_plane', 'sphere_sphere_circle', 'line_quadric', 'polar_contact_plane')},
    'quadratic_root': [], 'metric_ratio_witness': [],
}


class Check:
    def __init__(self, spec, result):
        self.spec, self.result = spec, result
        self.names = spec.get('variables', [])
        need(len(set(self.names)) == len(self.names), 'duplicate variables')
        self.f = lambda x: F(x, self.names)
        self.one = {(0,)*len(self.names): Fraction(1)}
        self.assumptions = spec.get('assumptions', [])
        self.nz_vars = {a['expression'] for a in self.assumptions
                        if isinstance(a.get('expression'), str) and a['expression'] in self.names
                        and a.get('relation') in ('nonzero', 'positive')}
        self.obligations = result['certificate']['obligations']
        self.nz, self.pos = [], []
        self.nodes, self.values, self.refs, self.raw_denominators = {}, {}, {}, []
        for assumption in self.assumptions:
            need(set(assumption) == {'relation', 'expression'} and assumption['relation'] in ('nonzero', 'positive'), 'invalid assumption record')
            self.polynomial_guard_syntax(assumption['expression'])
            self.read(assumption['expression'])
        # A rational-function normal form forgets the evaluation domain of
        # reciprocal subexpressions and bases raised to exponent zero. Scan
        # the actual scalar positions before any cancellation. Geometric
        # identifiers may themselves be arithmetic operator names.
        self.scan_request_scalars()
        for item in self.obligations:
            self.obligation(item)

    def polynomial_guard_syntax(self, raw):
        if isinstance(raw, dict):
            need(len(raw) == 1, 'invalid polynomial assumption expression')
            op, args = next(iter(raw.items()))
            need(op in ('add', 'mul', 'sub', 'neg', 'pow'), 'assumptions require division-free polynomial syntax')
            if op == 'pow':
                need(isinstance(args, list) and len(args) == 2 and type(args[1]) is int and args[1] >= 0,
                     'polynomial assumption exponent must be nonnegative')
                self.polynomial_guard_syntax(args[0])
            elif op == 'neg':
                self.polynomial_guard_syntax(args)
            else:
                need(isinstance(args, list), 'polynomial operator arguments must be a list')
                for arg in args:
                    self.polynomial_guard_syntax(arg)

    def divisor_domains(self, raw):
        if not isinstance(raw, dict):
            return
        need(len(raw) == 1, 'invalid scalar expression')
        op, args = next(iter(raw.items()))
        if op in ('add', 'mul', 'sub', 'div'):
            need(isinstance(args, list), 'scalar operator arguments must be a list')
            for arg in args:
                self.divisor_domains(arg)
            if op == 'div':
                need(len(args) == 2, 'division takes two arguments')
                self.raw_denominators.append(self.f(args[1]))
        elif op == 'neg':
            self.divisor_domains(args)
        elif op == 'pow':
            need(isinstance(args, list) and len(args) == 2 and type(args[1]) is int and args[1] >= 0,
                 'scalar exponent must be nonnegative')
            # Even exponent zero requires the base AST to be defined.
            self.divisor_domains(args[0])
        else:
            raise ValueError('unknown scalar expression operator')

    def scan_request_scalars(self):
        # Read every declared premise, including an unused one whose node
        # could otherwise be absent from the submitted proof DAG.
        for section in ('points', 'planes'):
            for coordinates in self.spec.get(section, {}).values():
                self.vector(coordinates)
        for matrix in self.spec.get('quadrics', {}).values():
            self.matrix(matrix)
        claim = self.spec['claim']
        if claim.get('relation') == 'construct':
            operation = claim.get('operation')
            if operation == 'sphere':
                self.read(claim['radius_squared'])
            elif operation == 'cone':
                self.vector(claim['axis'])
                self.read(claim['opening_squared'])
            elif operation == 'line_quadric':
                self.vector(claim['direction'])

    def read(self, raw):
        self.divisor_domains(raw)
        val = self.f(raw)
        self.raw_denominators.append(F(0, self.names, (val.q, self.one)))
        return val

    def vector(self, raw):
        need(isinstance(raw, list), 'coordinate list required')
        return [self.read(x) for x in raw]

    def matrix(self, raw):
        need(isinstance(raw, list) and len(raw) == 4 and all(len(r) == 4 for r in raw), 'quadric matrix shape')
        return [self.vector(row) for row in raw]

    def constant_nonzero(self, value):
        return bool(value.p) and all(not any(m) for m in value.p)

    def even_positive(self, p):
        return (bool(p) and all(c > 0 and all(e % 2 == 0 for e in m) for m, c in p.items())
                and any(all(not e or self.names[i] in self.nz_vars for i, e in enumerate(m)) for m in p))

    def nonzero_scalar_proof(self, value, proof):
        method = proof.get('method')
        if method == 'constant':
            need(self.constant_nonzero(value), 'invalid constant nonzero proof')
        elif method in ('assumption_multiple', 'assumption_factor'):
            index = proof['assumption']
            need(type(index) is int and 0 <= index < len(self.assumptions), 'unknown assumption')
            assumption = self.assumptions[index]
            need(assumption['relation'] in ('nonzero', 'positive'), 'assumption is not nonzero')
            guard, quotient = self.read(assumption['expression']), self.read(proof['quotient'])
            need(all(not any(m) for m in quotient.q), 'nonzero multiplier proof must be polynomial')
            need(not cm.ms(value.p, cm.mm(guard.p, quotient.p)), 'assumption factor identity fails')
            if method == 'assumption_multiple':
                need(self.constant_nonzero(quotient), 'assumption multiplier is not a nonzero constant')
            else:
                self.nonzero_scalar_proof(quotient, proof['proof'])
        elif method == 'signed_even_sum':
            sign = proof['sign']
            need(sign in (-1, 1), 'invalid polynomial sign')
            p = {m: sign*c for m, c in value.p.items()}
            need(self.even_positive(p), 'even monomial sum does not certify positivity')
            powers = [0]*len(self.names)
            for name, exponent in proof['witness']:
                need(name in self.names and name in self.nz_vars and exponent > 0 and exponent % 2 == 0, 'invalid positive monomial witness')
                powers[self.names.index(name)] += exponent
            need(tuple(powers) in p, 'positive witness monomial is absent')
        else:
            raise ValueError('unsupported nonzero scalar proof')

    def obligation(self, item):
        if item['relation'] == 'nonzero_vector':
            values = [self.read(v) for v in item['values']]
            proof = item['proof']
            if proof['method'] == 'entry':
                need(type(proof['entry']) is int and 0 <= proof['entry'] < len(values), 'nonzero entry index')
                self.nonzero_scalar_proof(values[proof['entry']], proof['proof'])
            elif proof['method'] == 'unit_combination':
                coefficients = [self.read(c) for c in proof['coefficients']]
                need(len(coefficients) == len(values) and all(all(not any(m) for m in c.q) for c in coefficients),
                     'Bezout coefficients must be polynomials')
                need(dot(coefficients, values) == 1, 'Bezout unit identity fails')
            else:
                raise ValueError('unknown vector nonzero proof')
            self.nz.append(values)
        elif item['relation'] == 'positive':
            value = self.read(item['value'])
            p = cm.mm(value.p, value.q)
            method = item['proof']['method']
            if method == 'constant_positive':
                need(bool(p) and all(not any(m) for m in p) and sum(p.values()) > 0, 'invalid positive constant')
            elif method == 'signed_even_sum':
                need(item['proof']['sign'] == 1, 'negative sign cannot prove positivity')
                self.nonzero_scalar_proof(F(0, self.names, (p, self.one)), item['proof'])
            elif method == 'positive_assumption':
                a = self.assumptions[item['proof']['assumption']]
                need(a['relation'] == 'positive' and self.read(a['expression']) == value, 'wrong positive assumption')
            else:
                raise ValueError('unknown positivity proof')
            self.pos.append(value)
        else:
            raise ValueError('unknown proof obligation')

    def nonzero(self, values):
        if any(self.constant_nonzero(v) for v in values):
            return
        square = dot(values, values)
        if self.even_positive(cm.mm(square.p, square.q)):
            return
        if any(same(values, row) or square == dot(row, row) for row in self.nz):
            return
        if any(len(values) == 1 and values[0] == p for p in self.pos):
            return
        raise ValueError('a required nondegeneracy lacks a certificate')

    def positive(self, value):
        if self.even_positive(cm.mm(value.p, value.q)) or any(value == p for p in self.pos):
            return
        raise ValueError('a required positivity lacks a certificate')

    def sphere(self, q):
        coefficient = q[0][0]
        self.nonzero([coefficient])
        need(all(q[i][j] == (coefficient if i == j else 0) for i in range(3) for j in range(3)), 'not a spherical quadric')
        center = [-q[i][3]/coefficient for i in range(3)]
        radius = dot(center, center)-q[3][3]/coefficient
        return center, radius

    def circle(self, q, plane):
        center, radius = self.sphere(q)
        n, d = plane[:3], plane[3]
        nn, b = dot(n, n), dot(n, center)+d
        self.positive(nn)
        rr = radius-b*b/nn
        if rr:
            self.positive(rr)
        return {'center': [x-b*y/nn for x, y in zip(center, n)], 'normal': n, 'radius_squared': rr}

    def verify_node(self, node):
        name, op, args = node['id'], node['op'], node['args']
        need(name not in self.nodes and all(arg in self.nodes for arg in args), 'DAG identifiers or order invalid')
        depth = 0 if op.startswith('premise_') or op == 'base_plane' else 1+max((self.nodes[a]['depth'] for a in args), default=-1)
        need(type(node['depth']) is int and node['depth'] == depth, 'incorrect construction depth')
        operands = [self.values[arg] for arg in args]
        raw = node['value']
        if op.startswith('premise_'):
            section = {'premise_point': 'points', 'premise_plane': 'planes', 'premise_quadric': 'quadrics'}.get(op)
            need(section is not None and not args and node['reference'] in self.spec.get(section, {}), 'unknown premise')
            reader = self.matrix if op == 'premise_quadric' else self.vector
            value, expected = reader(raw), reader(self.spec[section][node['reference']])
            if op == 'premise_point':
                need(len(value) in (2, 3), 'point premise must have two or three affine coordinates')
            elif op == 'premise_plane':
                need(len(value) == 4, 'plane premise must have four coefficients')
            if op == 'premise_quadric':
                need(all(value[i][j] == value[j][i] for i in range(4) for j in range(4)),
                     'quadric premise matrix must be symmetric')
            need(node['reference'] not in self.refs, 'duplicate premise binding')
            self.refs[node['reference']] = name
        elif op == 'base_plane':
            need(not args, 'base plane takes no arguments')
            value, expected = self.vector(raw), self.vector([0, 0, 1, 0])
        elif op == 'apex_above':
            need(len(args) == 1 and len(operands[0]) == 2, 'apex needs a planar point')
            value, expected = self.vector(raw), operands[0]+[self.f(1), self.f(1)]
        elif op == 'lift':
            need(len(args) == 1 and len(operands[0]) == 2, 'lift needs a planar point')
            value, expected = self.vector(raw), operands[0]+[self.f(0), self.f(1)]
        elif op == 'perpendicular3':
            need(len(args) == 2 and same(operands[1], self.vector([0, 0, 1, 0])), 'vertical lift uses the base plane')
            value = [self.vector(row) for row in raw]
            expected = [operands[0], self.vector([0, 0, 1, 0])]
        elif op == 'join3':
            need(len(args) == 2, 'line join arity')
            value, expected = [self.vector(row) for row in raw], operands
            self.nonzero(minors(operands, 2))
        elif op == 'meet_line_line3':
            need(len(args) == 2, 'line meet arity')
            a, b = operands[0]
            c, d = operands[1]
            self.nonzero(minors([a, b], 2))
            self.nonzero(minors([c, d], 2))
            mat = [[a[i], b[i], -c[i], -d[i]] for i in range(4)]
            omitted = node['omitted_row']
            need(type(omitted) is int and 0 <= omitted < 4, 'line-meet row index')
            sub = [row for i, row in enumerate(mat) if i != omitted]
            kernel = [(-1)**j*det([[row[k] for k in range(4) if k != j] for row in sub]) for j in range(4)]
            need(same(self.vector(node['kernel']), kernel) and all(not dot(row, kernel) for row in mat), 'line intersection kernel fails')
            value, expected = self.vector(raw), [kernel[0]*a[i]+kernel[1]*b[i] for i in range(4)]
            self.nonzero(value)
        elif op == 'join_plane':
            need(len(args) == 3, 'plane join arity')
            expected = [(-1)**j*det([[row[k] for k in range(4) if k != j] for row in operands]) for j in range(4)]
            value = self.vector(raw)
            self.nonzero(value)
        elif op == 'restrict_plane':
            need(len(args) == 1, 'plane restriction arity')
            value, expected = self.vector(raw), [operands[0][i] for i in (0, 1, 3)]
            self.nonzero(value)
        elif op == 'axis_extract':
            need(len(args) == 2, 'axis extraction arity')
            q, vertex = operands
            value = {'axis': self.vector(raw['axis']), 'transverse': self.read(raw['transverse']), 'axial': self.read(raw['axial'])}
            w, lam, mu = value['axis'], value['transverse'], value['axial']
            ww = dot(w, w)
            self.positive(ww)
            self.positive(lam)
            self.positive(-mu)
            need(all(not (dot(row[:3], vertex)+row[3]) for row in q), 'vertex is not in the quadric radical')
            need(all(q[i][j] == (lam if i == j else self.f(0))+(mu-lam)*w[i]*w[j]/ww
                     for i in range(3) for j in range(3)), 'axial eigenspace identity fails')
            expected = value
        elif op == 'quadratic_root':
            need(len(args) == 3 and self.nodes[args[0]]['op'] == 'axis_extract', 'sphere tangency root operands')
            axis, plane, vertex = operands
            w, n = axis['axis'], plane[:3]
            sigma = -axis['axial']/(axis['transverse']-axis['axial'])
            d, nw, nn, ww = dot(n, vertex)+plane[3], dot(n, w), dot(n, n), dot(w, w)
            coefficients = [d*d, 2*d*nw, nw*nw-ww*sigma*nn]
            need(same(self.vector(node['coefficients']), coefficients), 'tangency polynomial coefficients')
            value = self.read(raw)
            need(not (coefficients[0]+coefficients[1]*value+coefficients[2]*value*value), 'tangency root equation fails')
            expected = value
        elif op == 'axis_offset':
            need(len(args) == 3 and self.nodes[args[1]]['op'] == 'axis_extract' and self.nodes[args[2]]['op'] == 'quadratic_root', 'axis offset operands')
            vertex, axis, parameter = operands
            value, expected = self.vector(raw), [x+parameter*w for x, w in zip(vertex, axis['axis'])]
        elif op == 'sphere':
            need(len(args) in (1, 3), 'sphere constructor arity')
            radius = self.read(node['radius_squared'])
            if len(args) == 3:
                axis, t = operands[1:]
                need(self.nodes[args[1]]['op'] == 'axis_extract' and self.nodes[args[2]]['op'] == 'quadratic_root', 'sphere discovery operands')
                sigma = -axis['axial']/(axis['transverse']-axis['axial'])
                need(radius == t*t*dot(axis['axis'], axis['axis'])*sigma, 'sphere radius equation')
            else:
                need(self.spec['claim'].get('operation') == 'sphere' and radius == self.read(self.spec['claim']['radius_squared']), 'sphere literal parameter is not requested')
            self.positive(radius)
            value, expected = self.matrix(raw), sphere_matrix(operands[0], radius)
        elif op == 'cone':
            need(len(args) in (1, 2), 'cone constructor arity')
            axis, opening = self.vector(node['axis']), self.read(node['opening_squared'])
            if len(args) == 2:
                center, radius = self.sphere(operands[1])
                a = [x-y for x, y in zip(center, operands[0])]
                k = dot(a, a)-radius
                need(same(axis, a) and opening == radius/k, 'cone is not the sphere discriminant cone')
            else:
                need(self.spec['claim'].get('operation') == 'cone' and same(axis, self.vector(self.spec['claim']['axis']))
                     and opening == self.read(self.spec['claim']['opening_squared']), 'cone literal parameters are not requested')
            self.positive(dot(axis, axis))
            self.positive(opening)
            value, expected = self.matrix(raw), cone_matrix(operands[0], axis, opening)
        elif op == 'orthogonal_foot':
            need(len(args) == 2, 'orthogonal foot arity')
            center, unused = self.sphere(operands[0])
            n, d = operands[1][:3], operands[1][3]
            nn, b = dot(n, n), dot(n, center)+d
            self.positive(nn)
            value, expected = self.vector(raw), [x-b*y/nn for x, y in zip(center, n)]
        elif op == 'polar_contact_plane':
            need(len(args) == 2, 'sphere polar arity')
            center, radius = self.sphere(operands[0])
            a = [x-y for x, y in zip(center, operands[1])]
            k = dot(a, a)-radius
            self.positive(k)
            value, expected = self.vector(raw), a+[-dot(a, operands[1])-k]
        elif op == 'plane_sphere_circle':
            need(len(args) == 2, 'plane sphere intersection arity')
            value = {'center': self.vector(raw['center']), 'normal': self.vector(raw['normal']), 'radius_squared': self.read(raw['radius_squared'])}
            expected = self.circle(operands[0], operands[1])
        elif op == 'tangent_plane':
            need(len(args) == 2, 'tangent plane arity')
            point = operands[1]+[self.f(1)]
            expected = [dot(row, point) for row in operands[0]]
            need(not dot(point, expected), 'tangency point is not on the quadric')
            value = self.vector(raw)
            self.nonzero(value[:3])
        elif op == 'sphere_sphere_circle':
            need(len(args) == 2, 'sphere intersection arity')
            c, r = self.sphere(operands[0])
            d, s = self.sphere(operands[1])
            plane = [2*(y-x) for x, y in zip(c, d)]+[dot(c, c)-r-dot(d, d)+s]
            expected = self.circle(operands[0], plane)
            expected['radical_plane'] = plane
            value = {'center': self.vector(raw['center']), 'normal': self.vector(raw['normal']),
                     'radius_squared': self.read(raw['radius_squared']), 'radical_plane': self.vector(raw['radical_plane'])}
        elif op == 'meet_plane_plane':
            need(len(args) == 2, 'plane meet arity')
            direction = cross(operands[0][:3], operands[1][:3])
            self.nonzero(direction)
            expected = {'planes': operands, 'direction': direction}
            value = {'planes': [self.vector(p) for p in raw['planes']], 'direction': self.vector(raw['direction'])}
        elif op == 'metric_ratio_witness':
            need(len(args) == 6, 'metric witness arity')
            value = {'focus': self.vector(raw['focus']), 'directrix_planes': [self.vector(p) for p in raw['directrix_planes']],
                     'ratio_squared': self.read(raw['ratio_squared'])}
            need(same(value['focus'], operands[0]) and same(value['directrix_planes'], operands[1]['planes']), 'metric witness references disagree')
            expected = value
        elif op == 'line_quadric':
            need(len(args) == 2, 'line quadric arity')
            q, point = operands
            direction = self.vector(node['direction'])
            need(same(direction, self.vector(self.spec['claim']['direction'])), 'line direction differs from request')
            self.nonzero(direction)
            p, v = point+[self.f(1)], direction+[self.f(0)]
            coefficients = [dot(p, [dot(row, p) for row in q]), 2*dot(p, [dot(row, v) for row in q]), dot(v, [dot(row, v) for row in q])]
            value = {'point': self.vector(raw['point']), 'direction': self.vector(raw['direction']),
                     'coefficients': self.vector(raw['coefficients']), 'roots': raw['roots']}
            expected = {'point': point, 'direction': direction, 'coefficients': coefficients, 'roots': raw['roots']}
            self.verify_roots(coefficients, raw['roots'])
        else:
            raise ValueError('unknown constructor in proof DAG')
        need(same(value, expected), 'constructor value mismatch: '+op)
        self.nodes[name], self.values[name] = node, value

    def verify_roots(self, coefficients, roots):
        c, b, a = coefficients
        if a:
            self.nonzero([a])
        elif b:
            self.nonzero([b])
        else:
            self.nonzero([c])
            need(not roots, 'constant nonzero polynomial has no roots')
            return
        if roots and all(set(root) == {'rational'} for root in roots):
            values = [self.read(root['rational']) for root in roots]
            if not a:
                need(len(values) == 1 and not c+b*values[0], 'linear root certificate')
            elif len(values) == 1:
                need(b == -2*a*values[0] and c == a*values[0]*values[0], 'double root factorization')
            else:
                need(len(values) == 2 and b == -a*(values[0]+values[1]) and c == a*values[0]*values[1], 'quadratic root factorization')
            return
        numbers = []
        for val in coefficients:
            need(all(not any(m) for m in val.p) and all(not any(m) for m in val.q), 'isolated roots require rational coefficients')
            numbers.append(sum(val.p.values())/sum(val.q.values()))
        expected_count = (2 if numbers[1]**2-4*numbers[2]*numbers[0] > 0 else
                          1 if numbers[1]**2-4*numbers[2]*numbers[0] == 0 else 0) if a else 1
        intervals = []
        for root in roots:
            need(set(root) == {'polynomial', 'interval'} and [cm.q(x) for x in root['polynomial']] == numbers, 'root polynomial differs from line restriction')
            lo, hi = [cm.q(x) for x in root['interval']]
            need(cm.count_roots(numbers, lo, hi) == 1, 'root interval does not isolate exactly one root')
            intervals.append((lo, hi))
        intervals.sort()
        need(len(intervals) == expected_count and all(intervals[i][1] <= intervals[i+1][0] for i in range(len(intervals)-1)), 'root intervals do not enumerate the real roots')

    def metric_identity(self, identity):
        get = lambda key: self.values[identity[key]]
        q, s, h, v, focus, polar = [get(k) for k in ('surface', 'sphere', 'section', 'vertex', 'focus', 'polar')]
        center, radius = self.sphere(s)
        self.positive(radius)
        a, n = [x-y for x, y in zip(center, v)], h[:3]
        k, nn, b = dot(a, a)-radius, dot(n, n), dot(n, center)+h[3]
        mm = dot(a, a)-dot(a, n)**2/nn
        self.positive(k)
        self.positive(nn)
        self.positive(mm)
        scale = self.read(identity['quadric_scale'])
        self.nonzero([scale])
        for key, val in [('k', k), ('normal_norm_squared', nn), ('plane_center_value', b), ('projected_normal_norm_squared', mm)]:
            need(self.read(identity[key]) == val, 'metric identity scalar disagrees with geometry')
        need(b*b == radius*nn, 'section is not tangent to the synthesized sphere')
        expected_polar = a+[-dot(a, v)-k]
        need(same(polar, expected_polar), 'incorrect contact plane')
        # Q/scale = k*S_normalized - K^2 proves contact and tangent-plane
        # proportionality on S=K=0 by formal differentiation.
        normalized_s = [[entry/s[0][0] for entry in row] for row in s]
        for i in range(4):
            for j in range(4):
                need(q[i][j]/scale == k*normalized_s[i][j]-polar[i]*polar[j], 'sphere-cone contact identity fails')
        # k*|X-F|^2 - K(X)^2 = Q(X)/scale + 2*k*b*H(X)/|n|^2.
        distance = sphere_matrix(focus, self.f(0))
        for i in range(4):
            for j in range(4):
                plane_term = (k*b/nn)*(h[i] if j == 3 else 0)+(k*b/nn)*(h[j] if i == 3 else 0)
                need(k*distance[i][j]-polar[i]*polar[j] == q[i][j]/scale+plane_term, 'universal focus-directrix identity fails')
        return mm/k

    def goal(self):
        claim, certificate = self.spec['claim'], self.result['certificate']
        out = certificate['claim']
        need(claim['relation'] == out['relation'], 'certificate proves a different relation')
        if claim['relation'] == 'collinear':
            axis = self.values[out['axis']]
            need(out['axis'] == certificate['output'] and self.nodes[out['axis']]['op'] == 'restrict_plane', 'collinearity output is not the spatial trace')
            self.nonzero(axis)
            points = []
            for pair in claim['intersections']:
                lines = []
                for edge in pair:
                    p, q = [self.values[self.refs[name]]+[self.f(1)] for name in edge]
                    lines.append(cross(p, q))
                p = cross(*lines)
                self.nonzero(p)
                need(not dot(axis, p), 'claimed side intersection is not on the axis')
                points.append(p)
            need(same([self.vector(p) for p in out['intersections']], points), 'incorrect target intersections')
            need(len(certificate['identities']) == len(points), 'incidence identity count')
            for identity, point in zip(certificate['identities'], points):
                need(identity['kind'] == 'dot_zero' and identity['left'] == out['axis']
                     and same(self.vector(identity['right']), point), 'incidence identity does not match the verified target')
            for premise in self.spec.get('premises', []):
                if premise.get('relation') == 'collinear':
                    need(not det([self.values[self.refs[name]]+[self.f(1)] for name in premise['points']]), 'incidence premise is not an identity')
            lemmas = certificate['lemmas']
            need(len(lemmas) == 2 and lemmas[0]['rule'] == 'central_pair_lift' and lemmas[1]['rule'] == 'common_plane_trace', 'incidence lemma trace')
            first = lemmas[0]
            need(len(first['pairs']) == len(first['premise_indices']) == 3, 'incidence matching arity')
            for pair, index in zip(first['pairs'], first['premise_indices']):
                premise = self.spec['premises'][index]
                need(premise['relation'] == 'collinear' and set(premise['points']) == set(pair+[first['center']]), 'subgoal matching uses a nonpremise relation')
            target_edges = {frozenset((frozenset(pair[0]), frozenset(pair[1]))) for pair in claim['intersections']}
            generated_edges = {frozenset((frozenset((first['pairs'][i][0], first['pairs'][j][0])),
                                         frozenset((first['pairs'][i][1], first['pairs'][j][1])))) for i, j in combinations(range(3), 2)}
            need(target_edges == generated_edges, 'subgoal incidence graph differs from claim')
            vertices = first['lifted_vertices']
            need(len(vertices) == 3, 'wrong number of lifted vertices')
            for vertex, pair in zip(vertices, first['pairs']):
                meet = self.nodes[vertex]
                need(meet['op'] == 'meet_line_line3', 'lifted vertex has wrong constructor')
                vertical, ray = [self.nodes[name] for name in meet['args']]
                need(vertical['op'] == 'perpendicular3' and ray['op'] == 'join3', 'lifted vertex lines have wrong constructors')
                first_lift = self.nodes[vertical['args'][0]]
                apex, second_lift = [self.nodes[name] for name in ray['args']]
                need(first_lift['op'] == second_lift['op'] == 'lift'
                     and first_lift['args'] == [self.refs[pair[0]]] and second_lift['args'] == [self.refs[pair[1]]]
                     and apex['op'] == 'apex_above' and apex['args'] == [self.refs[first['center']]], 'lift lemma uses different premise operands')
            carrier = lemmas[1]['carrier']
            need(self.nodes[carrier]['op'] == 'join_plane' and self.nodes[carrier]['args'] == vertices
                 and lemmas[1]['axis'] == out['axis'] and self.nodes[out['axis']]['args'] == [carrier], 'carrier lemma does not compose the lifted subgoals')
        elif claim['relation'] == 'squared_distance_ratio':
            identities = certificate['identities']
            need(len(identities) == 1 and identities[0]['kind'] == 'tangent_cone_metric_identity', 'metric identity certificate missing')
            identity = identities[0]
            for input_key, identity_key in [('quadric', 'surface'), ('plane', 'section'), ('vertex', 'vertex')]:
                need(identity[identity_key] == self.refs[claim[input_key]], 'metric certificate references different input geometry')
            lemmas = certificate['lemmas']
            need(len(lemmas) == 3 and lemmas[1]['rule'] == 'polar_contact_circle'
                 and lemmas[2]['rule'] == 'power_and_projected_normal', 'metric lemma trace is invalid')
            discovery = lemmas[0]
            need(discovery['sphere'] == identity['sphere'], 'sphere lemma references a different sphere')
            if 'sphere' in claim:
                need(discovery['rule'] == 'given_spherical_quadric' and identity['sphere'] == self.refs[claim['sphere']], 'given sphere differs from premise')
            else:
                sphere_node = self.nodes[identity['sphere']]
                need(discovery['rule'] == 'axial_tangency_equation' and sphere_node['op'] == 'sphere'
                     and len(sphere_node['args']) == 3 and sphere_node['args'][1:] == [discovery['axis'], discovery['parameter']],
                     'sphere was not synthesized by the tangency subgoal')
                need(self.nodes[discovery['axis']]['args'] == [identity['surface'], identity['vertex']]
                     and self.nodes[discovery['parameter']]['args'] == [discovery['axis'], identity['section'], identity['vertex']],
                     'sphere discovery depends on different premises')
            need(lemmas[1]['sphere'] == identity['sphere'] and self.nodes[lemmas[1]['cone']]['args'] == [identity['vertex'], identity['sphere']]
                 and self.nodes[lemmas[1]['circle']]['args'] == [identity['sphere'], identity['polar']], 'contact-circle lemma operands differ')
            ratio = self.metric_identity(identity)
            need(self.read(out['ratio_squared']) == ratio and out['focus'] == identity['focus'], 'metric conclusion ratio or focus differs')
            witness = self.values[certificate['output']]
            need(self.nodes[certificate['output']]['op'] == 'metric_ratio_witness' and witness['ratio_squared'] == ratio
                 and same(witness['focus'], self.values[out['focus']])
                 and same(witness['directrix_planes'], self.values[out['directrix']]['planes']), 'metric output witness mismatch')
            need(self.nodes[out['directrix']]['args'] == [identity['section'], identity['polar']], 'directrix is not the section-contact meet')
            need(lemmas[2]['focus'] == out['focus'] and lemmas[2]['directrix'] == out['directrix'], 'metric lemma output differs')
        elif claim['relation'] == 'construct':
            node = self.nodes[certificate['output']]
            need(node['op'] == claim['operation'] == out['operation'] and out['value'] == node['id'], 'primitive output differs from request')
            reference_keys = {'sphere': ['center'], 'cone': ['vertex'], 'plane_sphere_circle': ['sphere', 'plane'],
                              'tangent_plane': ['quadric', 'point'], 'sphere_sphere_circle': ['first', 'second'],
                              'line_quadric': ['quadric', 'point']}
            need(node['args'] == [self.refs[claim[k]] for k in reference_keys[node['op']]], 'primitive operands differ from request')
        else:
            raise ValueError('unimplemented certified claim relation')

    def support(self):
        certificate = self.result['certificate']
        support, output = certificate['support'], certificate['output']
        ancestors = set()
        def visit(name):
            if name not in ancestors:
                ancestors.add(name)
                for arg in self.nodes[name]['args']:
                    visit(arg)
        visit(output)
        need(all(name in ancestors or node['op'].startswith('premise_') for name, node in self.nodes.items()), 'unused constructed steps cannot pad a proof')
        seeds = sorted(name for name in ancestors if self.nodes[name]['op'].startswith('premise_'))+['verified_identities']
        rules = [{'premises': node['args'], 'requires': CAPS[node['op']], 'conclusion': name}
                 for name, node in self.nodes.items() if name in ancestors and not node['op'].startswith('premise_')]
        rules.append({'premises': [output, 'verified_identities'], 'requires': [], 'conclusion': 'claim'})
        caps = sorted({c for rule in rules for c in rule['requires']})
        need(support['scope'] == 'replay_of_this_pruned_visual_DAG' and support['capabilities'] == caps
             and support['seed_facts'] == seeds and support['rules'] == rules, 'visual support calculus is not induced by the actual constructors')
        rows, successes = [], []
        for size in range(len(caps)+1):
            for subset in combinations(caps, size):
                facts = set(seeds)
                previous = None
                while previous != facts:
                    previous = set(facts)
                    for rule in rules:
                        if set(rule['premises']) <= facts and set(rule['requires']) <= set(subset):
                            facts.add(rule['conclusion'])
                rows.append({'support': list(subset), 'closure': sorted(facts)})
                if 'claim' in facts:
                    successes.append(set(subset))
        minimal = [sorted(s) for s in successes if not any(t < s for t in successes)]
        need(support['all_closures'] == rows and support['minimal_supports'] == minimal, 'exhaustive support closure or minimality fails')


def check_proof(spec, result):
    """Return None iff this positive certificate passes independent verification."""
    need(result.get('status') == 'PROVED' and spec.get('kind') == 'proof', 'positive proof certificate required')
    need(set(spec) <= {'kind', 'variables', 'points', 'planes', 'quadrics', 'premises', 'assumptions', 'claim', 'label'},
         'proof request has undeclared fields')
    identifiers = [name for section in ('points', 'planes', 'quadrics') for name in spec.get(section, {})]
    need(len(identifiers) == len(set(identifiers)), 'ambiguous geometric reference')
    def exact(value):
        need(not isinstance(value, (float, bool)), 'inexact or Boolean scalar forbidden')
        if isinstance(value, dict):
            for item in value.values():
                exact(item)
        elif isinstance(value, list):
            for item in value:
                exact(item)
    exact(spec)
    exact(result)
    check = Check(spec, result)
    for node in result['certificate']['nodes']:
        check.verify_node(node)
    check.goal()
    check.support()
    for denominator in check.raw_denominators:
        check.nonzero([denominator])
    need(result['depth'] == check.nodes[result['certificate']['output']]['depth'], 'reported proof depth is incorrect')
    need(result['ambient_logical_minimum'] == [], 'coordinate identities need no extra ambient axiom')
