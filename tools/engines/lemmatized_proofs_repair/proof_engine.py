"""Finite structural lemma synthesis over exact rational-function coordinates.

Input supplies geometric premises and a claim, never auxiliary proof steps.
The implementation uses no theorem/example labels to select a computation.
"""
from fractions import Fraction
from itertools import combinations, permutations
from functools import reduce
from math import isqrt
import re


def require(test, message):
    if not test:
        raise ValueError(message)


def exact(value):
    if isinstance(value, float) or isinstance(value, bool):
        raise ValueError('use integers or rational strings, never floats or booleans')
    if isinstance(value, dict):
        for key, val in value.items():
            require(isinstance(key, str), 'record keys must be strings')
            exact(val)
    elif isinstance(value, list):
        for val in value:
            exact(val)


def clean(p):
    return {m: Fraction(c) for m, c in p.items() if c}


def pc(c):
    c = Fraction(c)
    return {(): c} if c else {}


def pa(a, b):
    out = dict(a)
    for m, c in b.items():
        out[m] = out.get(m, Fraction(0)) + c
    return clean(out)


def ps(a, c):
    return clean({m: v*c for m, v in a.items()})


def pm(a, b):
    out = {}
    for m, c in a.items():
        for n, d in b.items():
            e = dict(m)
            for v, k in n:
                e[v] = e.get(v, 0)+k
            t = tuple(sorted(e.items()))
            out[t] = out.get(t, Fraction(0))+c*d
    return clean(out)


def pvars(p):
    return {v for m in p for v, unused in m}


def pdiv(a, b):
    """Multivariate exact quotient, or None when the remainder is nonzero."""
    require(bool(b), 'zero polynomial divisor')
    order = sorted(pvars(a) | pvars(b))
    key = lambda m: tuple(dict(m).get(v, 0) for v in order)
    lead = max(b, key=key)
    out, rest = {}, dict(a)
    while rest:
        top = max(rest, key=key)
        degrees = {v: dict(top).get(v, 0)-dict(lead).get(v, 0) for v in order}
        if any(e < 0 for e in degrees.values()):
            return None
        m = tuple((v, e) for v, e in degrees.items() if e)
        c = rest[top]/b[lead]
        out[m] = out.get(m, 0)+c
        rest = pa(rest, ps(pm({m: c}, b), -1))
    return clean(out)


def pdense(p, name):
    out = [Fraction(0)]*(1+max((dict(m).get(name, 0) for m in p), default=0))
    for m, c in p.items():
        out[dict(m).get(name, 0)] += c
    return trim(out)


def trim(p):
    p = list(p)
    while len(p) > 1 and not p[-1]:
        p.pop()
    return p or [Fraction(0)]


def ua(a, b):
    return trim([(a[i] if i < len(a) else 0)+(b[i] if i < len(b) else 0)
                 for i in range(max(len(a), len(b)))])


def um(a, b):
    out = [Fraction(0)]*(len(a)+len(b)-1)
    for i, c in enumerate(a):
        for j, d in enumerate(b):
            out[i+j] += c*d
    return trim(out)


def ud(a, b):
    a, b = trim(a), trim(b)
    require(any(b), 'zero univariate divisor')
    out = [Fraction(0)]*max(1, len(a)-len(b)+1)
    while any(a) and len(a) >= len(b):
        k, c = len(a)-len(b), a[-1]/b[-1]
        out[k] += c
        for i, d in enumerate(b):
            a[i+k] -= c*d
        a = trim(a)
    return trim(out), a


def uxgcd(a, b):
    old_r, r, old_s, s, old_t, t = a, b, [Fraction(1)], [Fraction(0)], [Fraction(0)], [Fraction(1)]
    while any(r):
        q, rem = ud(old_r, r)
        old_r, r = r, rem
        old_s, s = s, ua(old_s, [-x for x in um(q, s)])
        old_t, t = t, ua(old_t, [-x for x in um(q, t)])
    if not any(old_r):
        return old_r, old_s, old_t
    c = old_r[-1]
    return [x/c for x in old_r], [x/c for x in old_s], [x/c for x in old_t]


def sparse(p, name):
    return {(() if i == 0 else ((name, i),)): c for i, c in enumerate(p) if c}


def pexpr(p):
    terms = []
    for monomial, c in sorted(p.items()):
        factors = [] if c == 1 and monomial else [str(c)]
        factors += [v if e == 1 else {'pow': [v, e]} for v, e in monomial]
        terms.append(factors[0] if len(factors) == 1 else {'mul': factors})
    return 0 if not terms else terms[0] if len(terms) == 1 else {'add': terms}


class R:
    __slots__ = ('p', 'q')

    def __init__(self, value=0, denominator=None):
        if isinstance(value, R) and denominator is None:
            self.p, self.q = value.p, value.q
            return
        p = clean(value) if isinstance(value, dict) else pc(value)
        q = pc(1) if denominator is None else clean(denominator) if isinstance(denominator, dict) else pc(denominator)
        require(bool(q), 'identically zero rational-function denominator')
        if not p:
            self.p, self.q = {}, pc(1)
            return
        all_monomials = list(p)+list(q)
        common = {v: min(dict(m).get(v, 0) for m in all_monomials) for v in pvars(p) | pvars(q)}
        if any(common.values()):
            def cancel(poly):
                return {tuple((v, e-common.get(v, 0)) for v, e in m if e-common.get(v, 0)): c
                        for m, c in poly.items()}
            p, q = cancel(p), cancel(q)
        quotient = pdiv(p, q)
        if quotient is not None:
            self.p, self.q = quotient, pc(1)
            return
        names = pvars(p) | pvars(q)
        if len(names) == 1:
            name = next(iter(names))
            g, unused, unused2 = uxgcd(pdense(p, name), pdense(q, name))
            if len(g) > 1:
                p = sparse(ud(pdense(p, name), g)[0], name)
                q = sparse(ud(pdense(q, name), g)[0], name)
        c = q[max(q)]
        self.p, self.q = ps(p, 1/c), ps(q, 1/c)

    def __add__(self, other):
        other = R(other)
        if self.q == other.q:
            return R(pa(self.p, other.p), self.q)
        return R(pa(pm(self.p, other.q), pm(other.p, self.q)), pm(self.q, other.q))

    __radd__ = __add__

    def __neg__(self):
        return R(ps(self.p, -1), self.q)

    def __sub__(self, other):
        return self+-R(other)

    def __rsub__(self, other):
        return R(other)+-self

    def __mul__(self, other):
        other = R(other)
        return R(pm(self.p, other.p), pm(self.q, other.q))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = R(other)
        return R(pm(self.p, other.q), pm(self.q, other.p))

    def __rtruediv__(self, other):
        return R(other)/self

    def __pow__(self, exponent):
        require(type(exponent) is int and exponent >= 0, 'nonnegative power required')
        out = R(1)
        for unused in range(exponent):
            out = out*self
        return out

    def __bool__(self):
        return bool(self.p)

    def __eq__(self, other):
        return not (self-R(other))

    def dump(self):
        return pexpr(self.p) if self.q == pc(1) else {'div': [pexpr(self.p), pexpr(self.q)]}


def parse(raw, names):
    if isinstance(raw, str) and raw in names:
        return R({((raw, 1),): Fraction(1)})
    if isinstance(raw, (int, str)) and not isinstance(raw, bool):
        require(not isinstance(raw, str) or re.fullmatch(r'-?\d+(/[1-9]\d*)?', raw), 'unknown scalar variable')
        return R(Fraction(raw))
    require(isinstance(raw, dict) and len(raw) == 1, 'scalar expression required')
    op, args = next(iter(raw.items()))
    if op in ('add', 'mul'):
        require(isinstance(args, list), 'expression argument list required')
        out = R(0 if op == 'add' else 1)
        for item in args:
            out = out+parse(item, names) if op == 'add' else out*parse(item, names)
        return out
    if op in ('sub', 'div'):
        require(isinstance(args, list) and len(args) == 2, 'binary arithmetic required')
        a, b = [parse(v, names) for v in args]
        return a-b if op == 'sub' else a/b
    if op == 'neg':
        return -parse(args, names)
    if op == 'pow':
        return parse(args[0], names)**args[1]
    raise ValueError('unknown arithmetic operator')


def dump(value):
    if isinstance(value, R):
        return value.dump()
    if isinstance(value, (tuple, list)):
        return [dump(v) for v in value]
    if isinstance(value, dict):
        return {k: dump(v) for k, v in value.items()}
    return value


def dot(a, b):
    return sum((x*y for x, y in zip(a, b)), R(0))


def cross(a, b):
    return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def det(matrix):
    n = len(matrix)
    result = R(0)
    for p in permutations(range(n)):
        sign = (-1)**sum(p[i] > p[j] for i in range(n) for j in range(i+1, n))
        result += sign*reduce(lambda a, b: a*b, (matrix[i][p[i]] for i in range(n)), R(1))
    return result


def minors(rows, size):
    return [det([[rows[i][j] for j in cols] for i in rr])
            for rr in combinations(range(len(rows)), size)
            for cols in combinations(range(len(rows[0])), size)]


def quad_value(q, point):
    return sum((point[i]*q[i][j]*point[j] for i in range(4) for j in range(4)), R(0))


def sphere_matrix(center, radius_squared):
    matrix = [[R(i == j) if i < 3 and j < 3 else R(0) for j in range(4)] for i in range(4)]
    for i in range(3):
        matrix[i][3] = matrix[3][i] = -center[i]
    matrix[3][3] = dot(center, center)-radius_squared
    return matrix


def cone_matrix(vertex, axis, opening_squared):
    # |axis|^2 |u|^2 -(1+s^2)(axis.u)^2=0, s=tan(half angle).
    aa = dot(axis, axis)
    block = [[(aa if i == j else R(0))-(1+opening_squared)*axis[i]*axis[j]
              for j in range(3)] for i in range(3)]
    linear = [-dot(row, vertex) for row in block]
    return [row+[linear[i]] for i, row in enumerate(block)]+[linear+[dot(vertex, [-x for x in linear])]]


class Undecided(Exception):
    pass


class Context:
    def __init__(self, spec):
        self.spec, self.names = spec, spec.get('variables', [])
        require(isinstance(self.names, list) and len(set(self.names)) == len(self.names), 'distinct variable names required')
        require(all(isinstance(x, str) and re.fullmatch('[A-Za-z_][A-Za-z_0-9]*', x) for x in self.names), 'invalid variable name')
        self.nodes, self.values, self.depths, self.references = [], {}, {}, {}
        self.obligations, self.assumptions = [], spec.get('assumptions', [])
        self.nz_variables = set()
        all_references = [name for section in ('points', 'planes', 'quadrics') for name in spec.get(section, {})]
        require(len(set(all_references)) == len(all_references), 'geometric premise identifiers must be globally unique')
        require(all(isinstance(name, str) and name not in self.names for name in all_references), 'invalid geometric premise identifier')
        def polynomial_guard_syntax(value):
            if isinstance(value, dict):
                require('div' not in value, 'assumptions require division-free polynomial syntax; use rational-string constants')
                for child in value.values():
                    polynomial_guard_syntax(child)
            elif isinstance(value, list):
                for child in value:
                    polynomial_guard_syntax(child)
        for item in self.assumptions:
            require(set(item) == {'relation', 'expression'} and item['relation'] in ('nonzero', 'positive'), 'invalid assumption')
            polynomial_guard_syntax(item['expression'])
            expr = parse(item['expression'], self.names)
            require(expr.q == pc(1), 'assumption expressions must be polynomials')
            if isinstance(item['expression'], str) and item['expression'] in self.names:
                self.nz_variables.add(item['expression'])
        for name, values in spec.get('points', {}).items():
            require(len(values) in (2, 3), 'point coordinates must have length 2 or 3')
            self.references[name] = self.node('premise_point', [], [parse(v, self.names) for v in values], {'reference': name}, seed=True)
        for name, values in spec.get('planes', {}).items():
            require(len(values) == 4, 'plane needs four coefficients')
            self.references[name] = self.node('premise_plane', [], [parse(v, self.names) for v in values], {'reference': name}, seed=True)
        for name, values in spec.get('quadrics', {}).items():
            require(len(values) == 4 and all(len(row) == 4 for row in values), 'quadric needs a 4 by 4 matrix')
            q = [[parse(v, self.names) for v in row] for row in values]
            require(all(q[i][j] == q[j][i] for i in range(4) for j in range(4)), 'symmetric quadric matrix required')
            self.references[name] = self.node('premise_quadric', [], q, {'reference': name}, seed=True)
        def input_domains(value):
            if isinstance(value, dict):
                if set(value) == {'div'}:
                    self.nonzero([parse(value['div'][1], self.names)], 'input expression denominator before cancellation')
                for child in value.values():
                    input_domains(child)
            elif isinstance(value, list):
                for child in value:
                    input_domains(child)
        # Traverse scalar positions, not identifier-keyed premise tables:
        # a point, plane or quadric may legitimately be named "div".
        for section in ('points', 'planes'):
            for coordinates in spec.get(section, {}).values():
                for scalar in coordinates:
                    input_domains(scalar)
        for matrix in spec.get('quadrics', {}).values():
            for row in matrix:
                for scalar in row:
                    input_domains(scalar)
        for assumption in self.assumptions:
            input_domains(assumption['expression'])
        claim = spec['claim']
        if claim.get('relation') == 'construct':
            operation = claim.get('operation')
            if operation == 'sphere':
                input_domains(claim['radius_squared'])
            elif operation == 'cone':
                for scalar in claim['axis']:
                    input_domains(scalar)
                input_domains(claim['opening_squared'])
            elif operation == 'line_quadric':
                for scalar in claim['direction']:
                    input_domains(scalar)

    def node(self, op, args, value, extra=None, seed=False):
        name = 'n'+str(len(self.nodes))
        depth = 0 if seed else 1+max((self.depths[a] for a in args), default=-1)
        record = {'id': name, 'op': op, 'args': list(args), 'value': dump(value), 'depth': depth}
        if extra:
            record.update(dump(extra))
        self.nodes.append(record)
        self.values[name], self.depths[name] = value, depth
        return name

    def scalar_nonzero(self, value, budget=6):
        value = R(value)
        if not value:
            return None
        p = value.p
        if not pvars(p):
            return {'method': 'constant'}
        for i, a in enumerate(self.assumptions):
            other = parse(a['expression'], self.names)
            quotient = pdiv(p, other.p) if other.p else None
            if quotient is not None:
                if not pvars(quotient):
                    return {'method': 'assumption_multiple', 'assumption': i, 'quotient': pexpr(quotient)}
                if budget:
                    sub = self.scalar_nonzero(R(quotient), budget-1)
                    if sub:
                        return {'method': 'assumption_factor', 'assumption': i, 'quotient': pexpr(quotient), 'proof': sub}
        for sign in (1, -1):
            terms = ps(p, sign)
            if all(c > 0 and all(e % 2 == 0 for unused, e in m) for m, c in terms.items()):
                witness = next((m for m in terms if all(v in self.nz_variables for v, unused in m)), None)
                if witness is not None:
                    return {'method': 'signed_even_sum', 'sign': sign, 'witness': [[v, e] for v, e in witness]}
        return None

    def nonzero(self, values, reason):
        values = [R(v) for v in values]
        for i, value in enumerate(values):
            proof = self.scalar_nonzero(value)
            if proof:
                result = {'method': 'entry', 'entry': i, 'proof': proof}
                break
        else:
            names = set().union(*(pvars(v.p) for v in values))
            result = None
            if len(names) == 1:
                name = next(iter(names))
                g, multipliers = [Fraction(0)], []
                for value in values:
                    g, a, b = uxgcd(g, pdense(value.p, name))
                    multipliers = [um(m, a) for m in multipliers]+[b]
                if len(g) == 1 and g[0]:
                    coefficients = [R(sparse(m, name))*R(v.q) for m, v in zip(multipliers, values)]
                    result = {'method': 'unit_combination', 'coefficients': dump(coefficients)}
            if result is None:
                raise Undecided('a required nondegeneracy has no proof in the exact guard fragment: '+reason)
        self.obligations.append({'relation': 'nonzero_vector', 'values': dump(values), 'reason': reason, 'proof': result})
        return result

    def positive(self, value, reason):
        value = R(value)
        p = pm(value.p, value.q)
        witness = next((m for m in p if all(v in self.nz_variables for v, unused in m)), None)
        proof = ({'method': 'signed_even_sum', 'sign': 1, 'witness': [[v, e] for v, e in witness]}
                 if p and witness is not None and
                 all(c > 0 and all(e % 2 == 0 for unused, e in m) for m, c in p.items()) else None)
        # Positivity needs a sign certificate, not only a nonzero factorization.
        if p and not pvars(p) and p.get((), 0) > 0:
            proof = {'method': 'constant_positive'}
        elif proof is None or proof.get('method') != 'signed_even_sum' or proof['sign'] != 1:
            direct = next((i for i, a in enumerate(self.assumptions)
                           if a['relation'] == 'positive' and parse(a['expression'], self.names) == value), None)
            if direct is None:
                raise Undecided('a required positivity has no proof in the exact guard fragment: '+reason)
            proof = {'method': 'positive_assumption', 'assumption': direct}
        self.obligations.append({'relation': 'positive', 'value': value.dump(), 'reason': reason, 'proof': proof})

    def finish_denominators(self):
        seen = set()
        def visit(value):
            if isinstance(value, R):
                key = repr(value.q)
                if key not in seen:
                    seen.add(key)
                    self.nonzero([R(value.q)], 'rational-function denominator')
            elif isinstance(value, (tuple, list)):
                for item in value:
                    visit(item)
            elif isinstance(value, dict):
                for item in value.values():
                    visit(item)
        for value in self.values.values():
            visit(value)
        # Guard and operation metadata also denote exact scalars. Preserve
        # their denominator domains even when their scalar is not an output
        # coordinate (for example a normalized quadric multiplier).
        def serialized(value):
            if isinstance(value, dict):
                if len(value) == 1 and next(iter(value)) in ('add', 'mul', 'sub', 'div', 'neg', 'pow'):
                    visit(parse(value, self.names))
                else:
                    for item in value.values():
                        serialized(item)
            elif isinstance(value, list):
                for item in value:
                    serialized(item)
            elif type(value) is int or isinstance(value, str) and (value in self.names or re.fullmatch(r'-?\d+(/[1-9]\d*)?', value)):
                visit(parse(value, self.names))
        serialized(self.nodes)
        serialized(list(self.obligations))


OP_CAPABILITIES = {
    **{op: ['spatial_incidence'] for op in ('base_plane', 'apex_above', 'lift', 'perpendicular3', 'join3',
                                         'meet_line_line3', 'join_plane', 'restrict_plane')},
    **{op: ['spatial_metric'] for op in ('axis_extract', 'axis_offset', 'orthogonal_foot', 'meet_plane_plane')},
    **{op: ['spatial_metric', 'quadric_tangency'] for op in ('sphere', 'cone', 'plane_sphere_circle',
                   'tangent_plane', 'sphere_sphere_circle', 'line_quadric', 'polar_contact_plane')},
    'quadratic_root': [], 'metric_ratio_witness': [],
}


def support_certificate(nodes, output):
    """Exhaustive reachability in the explicitly declared visual rule calculus."""
    records = {n['id']: n for n in nodes}
    ancestors = set()
    def reach(name):
        if name not in ancestors:
            ancestors.add(name)
            for arg in records[name]['args']:
                reach(arg)
    reach(output)
    seeds = sorted(name for name in ancestors if records[name]['op'].startswith('premise_'))+['verified_identities']
    rules = [{'premises': n['args'], 'requires': OP_CAPABILITIES[n['op']], 'conclusion': n['id']}
             for n in nodes if n['id'] in ancestors and not n['op'].startswith('premise_')]
    rules.append({'premises': [output, 'verified_identities'], 'requires': [], 'conclusion': 'claim'})
    capabilities = sorted(set(c for rule in rules for c in rule['requires']))
    table, successes = [], []
    for size in range(len(capabilities)+1):
        for subset in combinations(capabilities, size):
            facts = set(seeds)
            changed = True
            while changed:
                changed = False
                for rule in rules:
                    if set(rule['premises']) <= facts and set(rule['requires']) <= set(subset) and rule['conclusion'] not in facts:
                        facts.add(rule['conclusion'])
                        changed = True
            table.append({'support': list(subset), 'closure': sorted(facts)})
            if 'claim' in facts:
                successes.append(set(subset))
    minimal = [sorted(s) for s in successes if not any(t < s for t in successes)]
    return {'scope': 'replay_of_this_pruned_visual_DAG', 'capabilities': capabilities, 'seed_facts': seeds,
            'rules': rules, 'all_closures': table, 'minimal_supports': minimal}


def projective_line_meet(ctx, first, second):
    a, b = ctx.values[first]
    c, d = ctx.values[second]
    ctx.nonzero(minors([a, b], 2), 'first line has rank two')
    ctx.nonzero(minors([c, d], 2), 'second line has rank two')
    matrix = [[a[i], b[i], -c[i], -d[i]] for i in range(4)]
    for omitted in range(4):
        selected = [row for i, row in enumerate(matrix) if i != omitted]
        kernel = [(-1)**j*det([[row[k] for k in range(4) if k != j] for row in selected]) for j in range(4)]
        if any(dot(row, kernel) for row in matrix):
            continue
        value = [kernel[0]*a[i]+kernel[1]*b[i] for i in range(4)]
        checkpoint = len(ctx.obligations)
        try:
            ctx.nonzero(value, 'line intersection is a projective point')
        except Undecided:
            del ctx.obligations[checkpoint:]
            continue
        return ctx.node('meet_line_line3', [first, second], value, {'kernel': kernel, 'omitted_row': omitted})
    raise Undecided('no certified unique projective line intersection')


def synthesize_incidence(ctx):
    claim = ctx.spec['claim']
    pairs = claim.get('intersections')
    require(isinstance(pairs, list) and len(pairs) == 3, 'three side-intersection specifications required')
    require(all(len(pair) == 2 and all(len(line) == 2 for line in pair) for pair in pairs), 'invalid intersection specification')
    requested_edges = {frozenset((frozenset(p[0]), frozenset(p[1]))) for p in pairs}
    points = ctx.spec.get('points', {})
    triples = []
    for i, p in enumerate(ctx.spec.get('premises', [])):
        if p.get('relation') != 'collinear' or len(p.get('points', [])) != 3:
            continue
        ids = p['points']
        if not all(x in points and len(points[x]) == 2 for x in ids):
            continue
        vectors = [ctx.values[ctx.references[x]]+[R(1)] for x in ids]
        if det(vectors):
            raise Undecided('a stated incidence is not a polynomial identity on the supplied family')
        triples.append((i, ids))
    match = None
    for center in points:
        choices = [(i, [x for x in ids if x != center]) for i, ids in triples if center in ids and len(set(ids)) == 3]
        for selected in combinations(choices, 3):
            for flips in range(8):
                paired = [edge[::-1] if flips & (1 << j) else edge for j, (unused, edge) in enumerate(selected)]
                if len({x for edge in paired for x in edge}) != 6:
                    continue
                edges = {frozenset((frozenset((paired[i][0], paired[j][0])), frozenset((paired[i][1], paired[j][1]))))
                         for i, j in combinations(range(3), 2)}
                if edges == requested_edges:
                    match = center, paired, [i for i, unused in selected]
                    break
            if match:
                break
        if match:
            break
    if match is None:
        raise Undecided('no central incidence subgoal matches the requested side intersections')
    center, paired, premise_indices = match
    base = ctx.node('base_plane', [], [R(0), R(0), R(1), R(0)], seed=True)
    origin = ctx.values[ctx.references[center]]
    apex = ctx.node('apex_above', [ctx.references[center]], origin+[R(1), R(1)])
    lifted = {}
    for edge in paired:
        for name in edge:
            lifted[name] = ctx.node('lift', [ctx.references[name]], ctx.values[ctx.references[name]]+[R(0), R(1)])
    vertices = []
    for a, b in paired:
        vertical = ctx.node('perpendicular3', [lifted[a], base], [ctx.values[lifted[a]], [R(0), R(0), R(1), R(0)]])
        ray = ctx.node('join3', [apex, lifted[b]], [ctx.values[apex], ctx.values[lifted[b]]])
        vertices.append(projective_line_meet(ctx, vertical, ray))
    rows = [ctx.values[x] for x in vertices]
    plane = [(-1)**j*det([[row[k] for k in range(4) if k != j] for row in rows]) for j in range(4)]
    ctx.nonzero(plane, 'lifted triangle spans a plane')
    carrier = ctx.node('join_plane', vertices, plane)
    axis_value = [plane[0], plane[1], plane[3]]
    ctx.nonzero(axis_value, 'carrier has a projective line as its base trace')
    axis = ctx.node('restrict_plane', [carrier], axis_value)
    intersections, identities = [], []
    for first, second in pairs:
        p, q = [ctx.values[ctx.references[x]]+[R(1)] for x in first]
        r, s = [ctx.values[ctx.references[x]]+[R(1)] for x in second]
        point = cross(cross(p, q), cross(r, s))
        ctx.nonzero(point, 'requested side intersection exists uniquely')
        require(not dot(axis_value, point), 'internal incidence verification failed')
        intersections.append(dump(point))
        identities.append({'kind': 'dot_zero', 'left': axis, 'right': dump(point)})
    ctx.finish_denominators()
    return complete(ctx, axis, {'relation': 'collinear', 'axis': axis, 'intersections': intersections},
                    [{'rule': 'central_pair_lift', 'premise_indices': premise_indices, 'center': center, 'pairs': paired,
                      'lifted_vertices': vertices}, {'rule': 'common_plane_trace', 'carrier': carrier, 'axis': axis}],
                    identities, ['spatial_incidence'])


def complete(ctx, output, claim, lemmas, identities, capabilities):
    return {'status': 'PROVED', 'depth': ctx.depths[output], 'ambient_logical_minimum': [],
            'certificate': {'nodes': ctx.nodes, 'output': output, 'claim': claim,
                            'lemmas': lemmas, 'identities': identities, 'obligations': ctx.obligations,
                            'support': support_certificate(ctx.nodes, output)},
            'scope': 'universal rational-function family under the input assumptions; finite structural visual calculus'}


def square_root_polynomial(p):
    """Exact perfect-square recognition by cancelling the leading term."""
    if not p:
        return {}
    order = sorted(pvars(p))
    key = lambda m: tuple(dict(m).get(v, 0) for v in order)
    leading = max(p, key=key)
    c = p[leading]
    if c < 0 or any(e % 2 for unused, e in leading):
        return None
    a, b = isqrt(c.numerator), isqrt(c.denominator)
    if a*a != c.numerator or b*b != c.denominator:
        return None
    top = tuple((v, e//2) for v, e in leading if e)
    coeff = Fraction(a, b)
    root = {top: coeff}
    rest = pa(p, ps(pm(root, root), -1))
    for unused in range(len(p)*4+8):
        if not rest:
            return root
        mon = max(rest, key=key)
        diff = {v: dict(mon).get(v, 0)-dict(top).get(v, 0) for v in order}
        if any(e < 0 for e in diff.values()):
            return None
        term = tuple((v, e) for v, e in diff.items() if e)
        if key(term) >= key(top):
            return None
        root = pa(root, {term: rest[mon]/(2*coeff)})
        rest = pa(p, ps(pm(root, root), -1))
    return None


def rational_square_root(value):
    value = R(value)
    p, q = square_root_polynomial(value.p), square_root_polynomial(value.q)
    return None if p is None or q is None else R(p, q)


def rational_roots(coefficients):
    c, b, a = [R(v) for v in coefficients]
    if not a:
        return [] if not b else [-c/b]
    root = rational_square_root(b*b-4*a*c)
    if root is None:
        return []
    candidates = [(-b-root)/(2*a), (-b+root)/(2*a)]
    return candidates[:1] if candidates[0] == candidates[1] else candidates


def sphere_data(matrix):
    coefficient = matrix[0][0]
    if not coefficient or any(matrix[i][j] != (coefficient if i == j else R(0))
                              for i in range(3) for j in range(3)):
        raise Undecided('quadric does not have a scalar Euclidean quadratic part')
    center = [-matrix[i][3]/coefficient for i in range(3)]
    return center, dot(center, center)-matrix[3][3]/coefficient


def plane_sphere_value(ctx, matrix, plane):
    ctx.nonzero([matrix[0][0]], 'spherical quadric normalization coefficient')
    center, radius_squared = sphere_data(matrix)
    normal, h = plane[:3], plane[3]
    nn, b = dot(normal, normal), dot(normal, center)+h
    ctx.positive(nn, 'plane normal has positive squared norm')
    foot = [x-b*n/nn for x, n in zip(center, normal)]
    circle_radius_squared = radius_squared-b*b/nn
    if circle_radius_squared:
        ctx.positive(circle_radius_squared, 'sphere-plane intersection has positive circle radius')
    return {'center': foot, 'normal': normal, 'radius_squared': circle_radius_squared}


def polynomial_gcd_field(first, second):
    def field_trim(v):
        v = list(v)
        while len(v) > 1 and not v[-1]:
            v.pop()
        return v
    a, b = field_trim(first), field_trim(second)
    while any(b):
        rest = list(a)
        while any(rest) and len(rest) >= len(b):
            k, c = len(rest)-len(b), rest[-1]/b[-1]
            for i, val in enumerate(b):
                rest[i+k] -= c*val
            rest = field_trim(rest)
        a, b = b, rest
    return [v/a[-1] for v in a]


def discover_tangent_sphere(ctx, surface, section, vertex):
    q, plane, v = ctx.values[surface], ctx.values[section], ctx.values[vertex]
    require(len(v) == 3, 'spatial vertex required')
    if any(dot(q[i][:3], v)+q[i][3] for i in range(4)):
        raise Undecided('the supplied vertex is not in the radical of the homogeneous quadric')
    block = [row[:3] for row in q[:3]]
    trace = sum((block[i][i] for i in range(3)), R(0))
    second = sum((block[i][i]*block[j][j]-block[i][j]*block[j][i] for i, j in combinations(range(3), 2)), R(0))
    characteristic = [-det(block), second, -trace, R(1)]
    repeated = polynomial_gcd_field(characteristic, [second, -2*trace, R(3)])
    if len(repeated) != 2:
        raise Undecided('no unique repeated rational-function eigenvalue gives an axial tangency subgoal')
    transverse = -repeated[0]/repeated[1]
    axial = trace-2*transverse
    ctx.positive(transverse, 'transverse quadric eigenvalue is positive')
    ctx.positive(-axial, 'axial quadric eigenvalue is negative')
    rows = [[block[i][j]-(transverse if i == j else R(0)) for j in range(3)] for i in range(3)]
    axis = next((row for row in rows if any(row)), None)
    if axis is None:
        raise Undecided('axial eigendirection is unavailable')
    ctx.positive(dot(axis, axis), 'axial direction is nonzero')
    if any(cross(axis, row)[i] for row in rows for i in range(3)):
        raise Undecided('quadric is outside the rank-one axial class')
    axis_node = ctx.node('axis_extract', [surface, vertex],
                         {'axis': axis, 'transverse': transverse, 'axial': axial})
    sigma = -axial/(transverse-axial)
    n, h = plane[:3], plane[3]
    nn, nw, d = dot(n, n), dot(n, axis), dot(n, v)+h
    ctx.positive(nn, 'section plane is nondegenerate')
    aa = dot(axis, axis)
    coefficients = [d*d, 2*d*nw, nw*nw-aa*sigma*nn]
    candidates = rational_roots(coefficients)
    if not candidates:
        raise Undecided('sphere-center tangency polynomial has no rational-function root in the implemented class')
    chosen = None
    for candidate in candidates:
        radius_squared = candidate*candidate*aa*sigma
        old = len(ctx.obligations)
        try:
            ctx.positive(radius_squared, 'discovered sphere has positive squared radius')
            chosen = candidate, radius_squared
            break
        except Undecided:
            del ctx.obligations[old:]
    if chosen is None:
        raise Undecided('no discovered sphere has a certified positive radius')
    parameter, radius_squared = chosen
    parameter_node = ctx.node('quadratic_root', [axis_node, section, vertex], parameter,
                              {'coefficients': coefficients})
    center = [x+parameter*w for x, w in zip(v, axis)]
    center_node = ctx.node('axis_offset', [vertex, axis_node, parameter_node], center)
    sphere = ctx.node('sphere', [center_node, axis_node, parameter_node], sphere_matrix(center, radius_squared),
                      {'radius_squared': radius_squared})
    return sphere, {'rule': 'axial_tangency_equation', 'axis': axis_node, 'parameter': parameter_node,
                    'sphere': sphere}


def synthesize_metric_section(ctx):
    claim = ctx.spec['claim']
    surface, section, vertex = [ctx.references[claim[key]] for key in ('quadric', 'plane', 'vertex')]
    q, h, v = ctx.values[surface], ctx.values[section], ctx.values[vertex]
    if 'sphere' in claim:
        sphere = ctx.references[claim['sphere']]
        discovery = {'rule': 'given_spherical_quadric', 'sphere': sphere}
    else:
        sphere, discovery = discover_tangent_sphere(ctx, surface, section, vertex)
    center, radius_squared = sphere_data(ctx.values[sphere])
    ctx.nonzero([ctx.values[sphere][0][0]], 'spherical quadric normalization coefficient')
    ctx.positive(radius_squared, 'sphere radius is positive')
    a = [x-y for x, y in zip(center, v)]
    aa, k = dot(a, a), dot(a, a)-radius_squared
    ctx.positive(k, 'vertex is strictly outside the sphere')
    ctx.positive(aa, 'cone axis has positive squared norm')
    ctx.positive(radius_squared/k, 'derived cone opening squared is positive')
    tangent_q = cone_matrix(v, a, radius_squared/k)
    # cone_matrix = (|a|^2/k) times the tangent discriminant form.
    canonical_q = [[entry*k/aa for entry in row] for row in tangent_q]
    pivot = next(((i, j) for i in range(4) for j in range(4) if canonical_q[i][j]), None)
    if pivot is None:
        raise Undecided('zero tangent discriminant quadric')
    scale = q[pivot[0]][pivot[1]]/canonical_q[pivot[0]][pivot[1]]
    if not scale or any(q[i][j] != scale*canonical_q[i][j] for i in range(4) for j in range(4)):
        raise Undecided('quadric is not the tangent discriminant of the selected sphere and vertex')
    ctx.nonzero([scale], 'input quadric is a nonzero multiple of the tangent cone')
    ctx.nonzero([R(scale.q)], 'quadric normalization multiplier denominator')
    generated = ctx.node('cone', [vertex, sphere], tangent_q,
                         {'axis': a, 'opening_squared': radius_squared/k})
    n, offset = h[:3], h[3]
    nn, b = dot(n, n), dot(n, center)+offset
    ctx.positive(nn, 'section plane has nonzero normal')
    if b*b != radius_squared*nn:
        raise Undecided('section plane is not tangent to the sphere')
    focus_value = [x-b*y/nn for x, y in zip(center, n)]
    focus = ctx.node('orthogonal_foot', [sphere, section], focus_value)
    section_circle = ctx.node('plane_sphere_circle', [sphere, section], plane_sphere_value(ctx, ctx.values[sphere], h))
    tangent_plane_value = [dot(row, focus_value+[R(1)]) for row in ctx.values[sphere]]
    ctx.nonzero(tangent_plane_value[:3], 'sphere tangent plane has nonzero spatial normal')
    tangent = ctx.node('tangent_plane', [sphere, focus], tangent_plane_value)
    polar_value = a+[-dot(a, v)-k]
    polar = ctx.node('polar_contact_plane', [sphere, vertex], polar_value)
    contact_circle = ctx.node('plane_sphere_circle', [sphere, polar], plane_sphere_value(ctx, ctx.values[sphere], polar_value))
    projected_normal = [a[i]-dot(a, n)*n[i]/nn for i in range(3)]
    mm = dot(projected_normal, projected_normal)
    ctx.positive(mm, 'section and contact planes meet in a finite line')
    ctx.nonzero(cross(n, a), 'directrix line direction is nonzero')
    directrix = ctx.node('meet_plane_plane', [section, polar], {'planes': [h, polar_value], 'direction': cross(n, a)})
    ratio = mm/k
    result = ctx.node('metric_ratio_witness', [focus, directrix, generated, contact_circle, tangent, section_circle],
                      {'focus': focus_value, 'directrix_planes': [h, polar_value], 'ratio_squared': ratio})
    # The universal identity is stored as geometric coefficient data. Its
    # verifier introduces three fresh point indeterminates independently.
    identities = [{'kind': 'tangent_cone_metric_identity', 'surface': surface, 'sphere': sphere,
                   'section': section, 'vertex': vertex, 'focus': focus, 'polar': polar,
                   'quadric_scale': scale.dump(), 'k': k.dump(), 'normal_norm_squared': nn.dump(),
                   'plane_center_value': b.dump(), 'projected_normal_norm_squared': mm.dump()}]
    ctx.finish_denominators()
    return complete(ctx, result,
                    {'relation': 'squared_distance_ratio', 'focus': focus, 'directrix': directrix,
                     'ratio_squared': ratio.dump(), 'surface': surface, 'section': section},
                    [discovery, {'rule': 'polar_contact_circle', 'sphere': sphere, 'cone': generated, 'circle': contact_circle},
                     {'rule': 'power_and_projected_normal', 'focus': focus, 'directrix': directrix}],
                    identities, ['spatial_metric', 'quadric_tangency'])


def synthesize_primitive(ctx):
    claim = ctx.spec['claim']
    operation = claim.get('operation')
    args, extra, identities = [], {}, []
    ref = lambda key: ctx.references[claim[key]]
    if operation == 'sphere':
        args = [ref('center')]
        center = ctx.values[args[0]]
        require(len(center) == 3, 'spatial center required')
        radius_squared = parse(claim['radius_squared'], ctx.names)
        ctx.positive(radius_squared, 'sphere radius is positive')
        value, extra = sphere_matrix(center, radius_squared), {'radius_squared': radius_squared}
    elif operation == 'cone':
        args = [ref('vertex')]
        vertex = ctx.values[args[0]]
        axis = [parse(x, ctx.names) for x in claim['axis']]
        require(len(vertex) == len(axis) == 3, 'spatial vertex and axis required')
        opening = parse(claim['opening_squared'], ctx.names)
        ctx.positive(dot(axis, axis), 'cone axis is nonzero')
        ctx.positive(opening, 'cone opening squared is positive')
        value, extra = cone_matrix(vertex, axis, opening), {'axis': axis, 'opening_squared': opening}
    elif operation == 'plane_sphere_circle':
        args = [ref('sphere'), ref('plane')]
        value = plane_sphere_value(ctx, ctx.values[args[0]], ctx.values[args[1]])
    elif operation == 'tangent_plane':
        args = [ref('quadric'), ref('point')]
        q, point = ctx.values[args[0]], ctx.values[args[1]]+[R(1)]
        if quad_value(q, point):
            raise Undecided('requested tangency point is not on the quadric')
        value = [dot(row, point) for row in q]
        ctx.nonzero(value[:3], 'quadric gradient at the tangency point is nonzero')
    elif operation == 'sphere_sphere_circle':
        args = [ref('first'), ref('second')]
        first, second = ctx.values[args[0]], ctx.values[args[1]]
        ctx.nonzero([first[0][0]], 'first spherical quadric normalization coefficient')
        ctx.nonzero([second[0][0]], 'second spherical quadric normalization coefficient')
        c, r = sphere_data(first)
        d, s = sphere_data(second)
        plane = [2*(y-x) for x, y in zip(c, d)]+[dot(c, c)-r-dot(d, d)+s]
        value = plane_sphere_value(ctx, first, plane)
        value['radical_plane'] = plane
    elif operation == 'line_quadric':
        args = [ref('quadric'), ref('point')]
        q, point = ctx.values[args[0]], ctx.values[args[1]]
        direction = [parse(v, ctx.names) for v in claim['direction']]
        require(len(point) == len(direction) == 3, 'spatial line required')
        ctx.nonzero(direction, 'line direction is nonzero')
        p, v = point+[R(1)], direction+[R(0)]
        coefficients = [quad_value(q, p), 2*sum((p[i]*q[i][j]*v[j] for i in range(4) for j in range(4)), R(0)), quad_value(q, v)]
        leading = next((entry for entry in reversed(coefficients) if entry), None)
        if leading is None:
            raise Undecided('line is wholly incident with the quadric; the intersection is not zero dimensional')
        ctx.nonzero([leading], 'line-restriction degree is constant on the stated domain')
        roots = rational_roots(coefficients)
        root_values = [{'rational': root.dump()} for root in roots]
        if not root_values:
            if any(pvars(x.p) | pvars(x.q) for x in coefficients):
                raise Undecided('nonrational symbolic line-quadric roots require a larger ordered extension')
            try:
                from .algebra import isolate_roots
            except ImportError:
                from algebra import isolate_roots
            rational_coefficients = [x.p.get((), 0)/x.q[()] for x in coefficients]
            if not any(rational_coefficients):
                raise Undecided('line is wholly incident with the quadric; the intersection is not zero dimensional')
            intervals = isolate_roots(rational_coefficients)
            root_values = [{'polynomial': [str(x) for x in rational_coefficients], 'interval': [str(x) for x in interval]}
                           for interval in intervals]
        value = {'point': point, 'direction': direction, 'coefficients': coefficients, 'roots': root_values}
        extra = {'direction': direction}
    else:
        raise Undecided('unimplemented geometric constructor')
    node = ctx.node(operation, args, value, extra)
    ctx.finish_denominators()
    result = complete(ctx, node, {'relation': 'construct', 'operation': operation, 'value': node},
                    [{'rule': 'typed_primitive', 'operation': operation}], identities,
                    ['spatial_metric', 'quadric_tangency'])
    result['scope'] = 'primitive_evaluation; literal constructor parameters are request data, not premise-only theorem synthesis'
    return result


def solve(spec):
    require(isinstance(spec, dict), 'proof request must be a record')
    exact(spec)
    allowed = {'kind', 'variables', 'points', 'planes', 'quadrics', 'premises', 'assumptions', 'claim', 'label'}
    require(set(spec) <= allowed, 'unknown proof input fields; supplied proof DAGs are forbidden')
    require(spec.get('kind') == 'proof' and isinstance(spec.get('claim'), dict), 'proof kind and claim required')
    relation = spec['claim'].get('relation')
    if relation == 'collinear':
        require(set(spec['claim']) == {'relation', 'intersections'}, 'collinearity claim has undeclared fields')
    elif relation == 'squared_distance_ratio':
        require({'relation', 'quadric', 'plane', 'vertex'} <= set(spec['claim']) <= {'relation', 'quadric', 'plane', 'vertex', 'sphere'},
                'metric-section claim has undeclared fields')
    try:
        ctx = Context(spec)
        if relation == 'collinear':
            return synthesize_incidence(ctx)
        if relation == 'squared_distance_ratio':
            return synthesize_metric_section(ctx)
        if relation == 'construct':
            return synthesize_primitive(ctx)
        return {'status': 'INCONCLUSIVE', 'reason': 'no implemented structural lemma matches this claim relation'}
    except Undecided as error:
        return {'status': 'INCONCLUSIVE', 'reason': str(error)}
