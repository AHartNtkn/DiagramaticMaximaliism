"""Finite, equation-driven convex and plane-curve inference.

Dispatch is by expression structure and mathematical domain, never by a title,
control identifier, or family name. The standalone checker rederives all proof
obligations without importing this module.
"""
from functools import cmp_to_key
import sympy as sp
from kernel import Unsupported


ABSORPTIONS = ['fenchel_gap', 'support_contact', 'support_supremum']


def _input_schema(spec, kind):
    common={'kind','symbols','audit'}
    optional={'id','title','description','positive','query'}
    required=common|({'variable','dual_variable','expression','domain'} if kind=='convex'
                     else {'parameter','coordinates','curve','parameter_domain','periodic'})
    if kind=='curve':
        optional.add('circle_symbols')
    if not isinstance(spec,dict) or set(spec)-required-optional or not required<=set(spec):
        raise Unsupported('missing or unrecognized mathematical specification fields')
    if spec['kind']!=kind:
        raise Unsupported('input mathematical kind differs from the requested inference rule')
    if not isinstance(spec.get('positive',[]),list):
        raise Unsupported('positive parameter premises must be a list')


def _real_coordinate(spec, name, nonnegative=False):
    flags=spec['symbols'][name]
    allowed={'real','nonnegative'} if nonnegative else {'real'}
    if set(flags)-allowed or any(value is not True for value in flags.values()):
        raise Unsupported('a quantified coordinate has assumptions narrower than its stated domain')


def _assumptions(spec, k, excluded=()):
    values = [k.p(value) for value in spec.get('positive', [])]
    if any(symbol.is_real is not True for value in values for symbol in value.free_symbols):
        raise Unsupported('parameter positivity premises require real parameter symbols')
    if any(value.free_symbols & set(excluded) for value in values):
        raise Unsupported('parameter positivity assumptions may not depend on optimization or curve coordinates')
    return values


def _positive(expr, assumptions):
    expr = sp.factor(sp.simplify(expr))
    if expr.is_positive is True:
        return True
    if any(sp.simplify(expr - value) == 0 for value in assumptions):
        return True
    hypothesis = sp.And(*[sp.Q.positive(value) for value in assumptions])
    try:
        return sp.ask(sp.Q.positive(expr), hypothesis) is True
    except (ValueError, TypeError):
        return False


def _sign(expr, assumptions):
    expr = sp.factor(sp.simplify(expr))
    if expr == 0:
        return 0
    if _positive(expr, assumptions):
        return 1
    if _positive(-expr, assumptions):
        return -1
    return None


def _audit_substitutions(spec, k, assumptions):
    audit = spec.get('audit')
    if not isinstance(audit, dict) or set(audit) != {'substitutions'}:
        raise Unsupported('an exact audit substitution is required')
    raw = audit['substitutions']
    if not isinstance(raw, dict) or set(raw) - set(k.symbols):
        raise Unsupported('invalid audit substitution symbols')
    values = {k.symbols[name]: k.p(value) for name, value in raw.items()}
    if any(value.free_symbols or value.is_real is not True for value in values.values()):
        raise Unsupported('audit substitutions must be exact real constants')
    for symbol, value in values.items():
        for flag,claimed in spec['symbols'][str(symbol)].items():
            if getattr(value,'is_'+flag) is not claimed:
                raise Unsupported('audit violates or does not prove a declared '+flag+' assumption')
        if symbol.is_positive is True and _sign(value, []) != 1:
            raise Unsupported('audit violates a positive symbol assumption')
        if symbol.is_nonnegative is True and _sign(value, []) not in (0, 1):
            raise Unsupported('audit violates a nonnegative symbol assumption')
        if symbol.is_negative is True and _sign(value, []) != -1:
            raise Unsupported('audit violates a negative symbol assumption')
        if symbol.is_nonzero is True and _sign(value, []) not in (-1, 1):
            raise Unsupported('audit violates a nonzero symbol assumption')
    for condition in assumptions:
        if _sign(condition.subs(values), []) != 1:
            raise Unsupported('audit does not exhibit a point in the parameter domain')
    return values


def _audit(spec, k, expression, substitutions):
    value = k.normal(expression.subs(substitutions))
    if value.free_symbols:
        raise Unsupported('the audit leaves an expression parameter unspecified')
    bracket = k.interval(value)
    return {'expression': k.s(value), 'substitutions': dict(spec['audit']['substitutions']),
            'interval': [str(bound) for bound in bracket]}


def _derive_power(spec, k, x, y, f, assumptions):
    if spec.get('domain') != ['0', None]:
        raise Unsupported('the real-power rule requires the closed primal domain [0,+infinity)')
    coefficient, exponent = f.as_coeff_exponent(x)
    if x in coefficient.free_symbols or x in exponent.free_symbols or y in f.free_symbols:
        raise Unsupported('the expression is not a parameterized positive monomial')
    if not _positive(exponent - 1, assumptions) or not _positive(coefficient, assumptions):
        raise Unsupported('the monomial rule requires a positive coefficient and exponent greater than one')
    k.identity(f, coefficient * x**exponent)
    derivative = k.differentiate(f, x)
    second = k.differentiate(derivative, x)
    inverse_exponent = k.normal(1 / (exponent - 1))
    dual_exponent = k.normal(exponent * inverse_exponent)
    k.identity((exponent - 1) * inverse_exponent, sp.Integer(1))
    k.identity(dual_exponent, 1 + inverse_exponent)
    k.identity(coefficient * exponent - coefficient, coefficient * (exponent - 1))
    # Powers here are interpreted only on the y > 0 branch. No force=True
    # transformation of a negative real base is used.
    stationary = (y / (coefficient * exponent))**inverse_exponent
    dual = coefficient * (exponent - 1) * (y / (coefficient * exponent))**dual_exponent
    dual = sp.factor(dual)
    support = x * y - dual
    slope_derivative = k.differentiate(dual, y)
    substitutions = _audit_substitutions(spec, k, assumptions)
    if x not in substitutions or y not in substitutions or _sign(substitutions[x], []) not in (0, 1):
        raise Unsupported('the audit must specify a nonnegative primal point and a real dual point')
    dual_at_audit = dual if _sign(substitutions[y], []) == 1 else sp.Integer(0)
    return {
        'rule': 'monotone_power_conjugacy',
        'coefficient': k.s(coefficient), 'exponent': k.s(exponent),
        'derivative': k.s(derivative), 'second_derivative': k.s(second),
        'dual_exponent': k.s(dual_exponent),
        'dual_branches': [
            {'condition': 'nonpositive', 'value': '0', 'optimizer': '0'},
            {'condition': 'positive', 'value': k.s(dual), 'optimizer': k.s(stationary)}],
        'support_positive': k.s(support),
        'stationary_positive': k.s(x - slope_derivative),
        'contact': {'positive_primal_slope': k.s(derivative), 'zero_primal_dual_upper': '0'},
        'audit': _audit(spec, k, f + dual_at_audit - x * y, substitutions),
        'absorptions': ABSORPTIONS[:]
    }


def _affine_partition(f, x, k):
    if f.func == sp.Abs:
        clauses = [f.args[0], -f.args[0]]
    elif f.func == sp.Max:
        clauses = list(f.args)
    else:
        clauses = [f]
    lines = []
    for clause in clauses:
        slope = k.differentiate(clause, x)
        if k.differentiate(slope, x) != 0:
            raise Unsupported('the finite polyhedral rule requires affine clauses')
        intercept = k.normal(clause - slope * x)
        if not slope.is_Rational or not intercept.is_Rational:
            raise Unsupported('polyhedral slopes and intercepts must be exact rationals')
        lines.append((slope, intercept))
    lines = sorted(set(lines))
    crossings = sorted(set((b2-b1)/(m1-m2) for m1,b1 in lines for m2,b2 in lines if m1 != m2))
    boundaries = [None] + crossings + [None]
    pieces = []
    for lower, upper in zip(boundaries, boundaries[1:]):
        if lower is None and upper is None:
            sample = sp.Integer(0)
        elif lower is None:
            sample = upper - 1
        elif upper is None:
            sample = lower + 1
        else:
            sample = (lower + upper) / 2
        slope, intercept = max(lines, key=lambda line: line[0] * sample + line[1])
        if pieces and (pieces[-1][2], pieces[-1][3]) == (slope, intercept):
            pieces[-1] = (pieces[-1][0], upper, slope, intercept)
        else:
            pieces.append((lower, upper, slope, intercept))
    return lines, pieces


def _derive_polyhedral(spec, k, x, y, f, assumptions):
    if spec.get('domain') != [None, None]:
        raise Unsupported('the finite max-affine rule currently uses the whole real primal line')
    if y in f.free_symbols:
        raise Unsupported('the primal expression may not depend on the dual variable')
    lines, pieces = _affine_partition(f, x, k)
    encode = lambda value: None if value is None else k.s(value)
    vertices = [(pieces[i][1], k.normal(pieces[i][2] * pieces[i][1] + pieces[i][3]))
                for i in range(len(pieces)-1)]
    if vertices:
        branches = [{'lower': k.s(pieces[i][2]), 'upper': k.s(pieces[i+1][2]),
                     'value': k.s(y*point-value)} for i,(point,value) in enumerate(vertices)]
    else:
        branches = [{'lower': k.s(pieces[0][2]), 'upper': k.s(pieces[0][2]),
                     'value': k.s(-pieces[0][3])}]
    substitutions = _audit_substitutions(spec, k, assumptions)
    if x not in substitutions or y not in substitutions:
        raise Unsupported('the audit must specify primal and dual points')
    dual_point = substitutions[y]
    if _sign(dual_point-pieces[0][2], []) not in (0,1) or _sign(pieces[-1][2]-dual_point, []) not in (0,1):
        raise Unsupported('the finite-gap audit must lie in the effective dual domain')
    dual_at_audit = max((dual_point*point-value for point,value in vertices), default=-pieces[0][3])
    return {
        'rule': 'max_affine_conjugacy',
        'clauses': [{'slope': k.s(m), 'intercept': k.s(b)} for m,b in lines],
        'pieces': [{'lower': encode(lo), 'upper': encode(hi), 'slope': k.s(m), 'intercept': k.s(b)}
                   for lo,hi,m,b in pieces],
        'vertices': [{'x': k.s(point), 'value': k.s(value)} for point,value in vertices],
        'dual_domain': [k.s(pieces[0][2]), k.s(pieces[-1][2])],
        'dual_branches': branches,
        'contact_pieces': [{'lower': encode(lo), 'upper': encode(hi), 'slope': k.s(m)} for lo,hi,m,b in pieces],
        'contact_vertices': [{'x': k.s(point), 'lower': k.s(pieces[i][2]), 'upper': k.s(pieces[i+1][2])}
                             for i,(point,value) in enumerate(vertices)],
        'unbounded_rays': {'below': {'coefficient': k.s(pieces[0][2]-y), 'constant': k.s(-pieces[0][3])},
                           'above': {'coefficient': k.s(y-pieces[-1][2]), 'constant': k.s(-pieces[-1][3])}},
        'support_branches': [k.s(x*y-k.p(branch['value'])) for branch in branches],
        'audit': _audit(spec, k, f + dual_at_audit - x*y, substitutions),
        'absorptions': ABSORPTIONS[:]
    }


def derive_convex(spec, k):
    _input_schema(spec,'convex')
    queries=spec.get('query',[])
    allowed={'conjugate','support_envelope','equality','law_absorption'}
    if not isinstance(queries,list) or any(not isinstance(query,str) or query not in allowed for query in queries):
        raise Unsupported('requested convex query is outside the finite inference vocabulary')
    x, y = k.symbols[spec['variable']], k.symbols[spec['dual_variable']]
    if x == y:
        raise Unsupported('primal and dual variables must be distinct')
    assumptions = _assumptions(spec, k, (x,y))
    _real_coordinate(spec, spec['dual_variable'])
    _real_coordinate(spec, spec['variable'], nonnegative=spec.get('domain')==['0',None])
    f = k.p(spec['expression'])
    if any(symbol.is_real is not True for symbol in f.free_symbols):
        raise Unsupported('a real convex function requires real parameter symbols')
    if f.func in (sp.Max, sp.Abs) or k.normal(sp.diff(f, x, 2)) == 0:
        return _derive_polyhedral(spec, k, x, y, f, assumptions)
    return _derive_power(spec, k, x, y, f, assumptions)


def _curve_lift(spec, k, parameter, expressions):
    trig = any(expr.has(sp.sin, sp.cos) for expr in expressions)
    if trig:
        if not spec.get('periodic') or spec.get('parameter_domain') != ['0','2*pi']:
            raise Unsupported('trigonometric algebraization requires one complete parameter circle [0,2*pi)')
        names = spec.get('circle_symbols')
        if not isinstance(names, list) or len(names) != 2 or len(set(names)) != 2:
            raise Unsupported('two declared real circle coordinates are required')
        c, s = [k.symbols[name] for name in names]
        for name in names:
            _real_coordinate(spec,name)
        if {c,s} & ({parameter} | {k.symbols[name] for name in spec['coordinates']}):
            raise Unsupported('algebraic circle coordinates must be distinct from the parameter and ambient coordinates')
        if {c,s} & set().union(*(expr.free_symbols for expr in expressions)):
            raise Unsupported('circle coordinate names must be fresh for the raw curve')
        def lift(expr):
            value = sp.expand_trig(expr).subs({sp.cos(parameter): c, sp.sin(parameter): s})
            if parameter in value.free_symbols or value.has(sp.sin, sp.cos):
                raise Unsupported('the trigonometric expression is outside the finite circle algebraization rule')
            return sp.factor(value)
        return [c,s], [c*c+s*s-1], lift
    if spec.get('periodic'):
        raise Unsupported('a nontrigonometric curve requires an explicit ordinary parameter interval')
    if not all(expr.is_rational_function(parameter) for expr in expressions):
        raise Unsupported('only rational or integer-harmonic trigonometric curves are supported')
    return [parameter], [], lambda expr: sp.factor(expr)


def _critical_elimination(spec, k, derivatives, variables, relations, lift, assumptions):
    records, equations = [], list(relations)
    for derivative in derivatives:
        numerator, denominator = sp.fraction(sp.cancel(lift(derivative)))
        if numerator == 0:
            content, primitive = sp.Integer(1), sp.Integer(0)
        else:
            poly = sp.Poly(numerator, *variables)
            content, prim = poly.primitive()
            primitive = prim.as_expr()
            if _sign(content, assumptions) not in (-1,1):
                raise Unsupported('a critical-equation parameter factor has an unresolved zero stratum')
            if primitive.free_symbols - set(variables):
                raise Unsupported('remaining parameter-dependent critical equations exceed this finite solver')
        records.append({'numerator': k.s(numerator), 'denominator': k.s(denominator),
                        'scale': k.s(content), 'primitive': k.s(primitive)})
        if primitive != 0:
            equations.append(primitive)
    gb = k.groebner(equations, variables)
    if list(gb) == [1]:
        roots = []
    else:
        if not gb.is_zero_dimensional:
            raise Unsupported('nonisolated stationary parameters require a further algebraic stratification')
        try:
            roots = sp.solve_poly_system([p.as_expr() for p in gb.polys], *variables, strict=True)
        except (NotImplementedError, sp.polys.polyerrors.UnsolvableFactorError) as exc:
            raise Unsupported('complete critical-root enumeration exceeds the finite radical solver') from exc
        if roots is None:
            roots = []
        accepted = []
        for root in roots:
            if any(value.is_real is False for value in root):
                continue
            if not all(value.is_real is True for value in root):
                raise Unsupported('the algebraic root reality test is undecided')
            for value in root:
                try:
                    k.p(k.s(value))
                except ValueError as exc:
                    raise Unsupported('the exact algebraic root is outside the serialized expression grammar') from exc
            if len(variables) == 1:
                lower, upper = spec['parameter_domain']
                if lower is not None and _sign(root[0]-k.p(lower), []) == -1:
                    continue
                if upper is not None and _sign(k.p(upper)-root[0], []) == -1:
                    continue
                if lower is not None and _sign(root[0]-k.p(lower), []) is None:
                    raise Unsupported('undecided lower endpoint comparison')
                if upper is not None and _sign(k.p(upper)-root[0], []) is None:
                    raise Unsupported('undecided upper endpoint comparison')
            accepted.append(root)
        roots = sorted(accepted, key=lambda root: tuple(sp.default_sort_key(value) for value in root))
    return {'variables': [str(variable) for variable in variables], 'scales': records,
            'polynomials': [k.s(expr) for expr in equations],
            'basis': [k.s(poly.as_expr()) for poly in gb.polys],
            'solutions': [[k.s(value) for value in root] for root in roots]}, roots


def derive_curve(spec, k):
    _input_schema(spec,'curve')
    queries=spec.get('query',[])
    allowed={'curvature','normal_envelope','singularities','curvature_extrema'}
    if not isinstance(queries,list) or any(not isinstance(query,str) or query not in allowed for query in queries):
        raise Unsupported('requested curve query is outside the finite inference vocabulary')
    parameter = k.symbols[spec['parameter']]
    if len(spec.get('curve', [])) != 2 or len(spec.get('coordinates', [])) != 2:
        raise Unsupported('a plane curve and two ambient coordinates are required')
    coordinates = [k.symbols[name] for name in spec['coordinates']]
    for name in [spec['parameter']]+spec['coordinates']:
        _real_coordinate(spec,name)
    if len(set([parameter]+coordinates)) != 3:
        raise Unsupported('parameter and ambient coordinates must be distinct')
    r = [k.p(value) for value in spec['curve']]
    if any(symbol.is_real is not True for value in r for symbol in value.free_symbols):
        raise Unsupported('a real plane curve requires real parameter symbols')
    if set(coordinates) & set().union(*(expr.free_symbols for expr in r)):
        raise Unsupported('the curve may not depend on ambient query coordinates')
    assumptions = _assumptions(spec, k, [parameter]+coordinates)
    for value in r:
        denominator = sp.factor(sp.denom(sp.together(value)))
        if _sign(denominator, assumptions) not in (-1,1):
            raise Unsupported('a raw-curve denominator is not certified nonzero throughout the parameter domain')
    velocity = [k.differentiate(value, parameter) for value in r]
    acceleration = [k.differentiate(value, parameter) for value in velocity]
    speed_squared = k.normal(sum(value**2 for value in velocity))
    determinant = k.normal(velocity[0]*acceleration[1]-velocity[1]*acceleration[0])
    orientation = _sign(determinant, assumptions)
    if orientation not in (-1,1):
        raise Unsupported('nonzero signed curvature is not certified on the entire curve domain')
    phi = sum((coordinates[i]-r[i])*velocity[i] for i in range(2))
    phi_t = k.differentiate(phi, parameter)
    phi_tt = k.differentiate(phi_t, parameter)
    phi_ttt = k.differentiate(phi_tt, parameter)
    normal = [-velocity[1], velocity[0]]
    center = [k.normal(r[i]+speed_squared*normal[i]/determinant) for i in range(2)]
    substitution = dict(zip(coordinates, center))
    k.identity(phi.subs(substitution), sp.Integer(0))
    k.identity(phi_t.subs(substitution), sp.Integer(0))
    curvature = k.normal(orientation*determinant/speed_squared**sp.Rational(3,2))
    curvature_first = k.differentiate(curvature, parameter)
    curvature_second = k.differentiate(curvature_first, parameter)
    first = [k.differentiate(value, parameter) for value in center]
    second = [k.differentiate(value, parameter) for value in first]
    third = [k.differentiate(value, parameter) for value in second]
    for i in range(2):
        k.identity(first[i] + orientation*curvature_first*normal[i]/
                   (curvature**2*sp.sqrt(speed_squared)), sp.Integer(0))
    variables, relations, lift = _curve_lift(spec, k, parameter, r)
    if any(condition.free_symbols & set(variables) for condition in assumptions):
        raise Unsupported('curve parameter conditions may not depend on algebraization coordinates')
    if all(value == 0 for value in first):
        critical_mode, elimination, singularities = 'all', None, []
        k.identity(curvature_first, sp.Integer(0))
        curvature_range = [k.s(curvature), k.s(curvature)] if spec.get('periodic') else None
    else:
        critical_mode = 'finite'
        elimination, roots = _critical_elimination(spec, k, first, variables, relations, lift, assumptions)
        singularities = []
        for root in roots:
            point_subs = dict(zip(variables, root))
            ev = lambda value: k.normal(lift(value).subs(point_subs))
            second_at, third_at = [ev(value) for value in second], [ev(value) for value in third]
            jet = k.normal(second_at[0]*third_at[1]-second_at[1]*third_at[0])
            jet_sign = _sign(jet, assumptions)
            if jet_sign is None:
                raise Unsupported('unresolved ordinary-cusp jet determinant stratum')
            for derivative in first:
                k.identity(ev(derivative), sp.Integer(0))
            k.identity(ev(curvature_first), sp.Integer(0))
            second_curvature = ev(curvature_second)
            second_sign = _sign(second_curvature, assumptions)
            if second_sign is None:
                raise Unsupported('unresolved curvature-extremum stratum')
            boundary = False
            if len(variables) == 1:
                boundary = any(endpoint is not None and k.normal(root[0]-k.p(endpoint)) == 0
                               for endpoint in spec['parameter_domain'])
            kind = 'boundary_stationary' if boundary else 'ordinary_cusp' if jet_sign else 'degenerate'
            singularities.append({'parameter_point': {str(v): k.s(value) for v,value in point_subs.items()},
                                  'point': [k.s(ev(value)) for value in center],
                                  'second': [k.s(value) for value in second_at],
                                  'third': [k.s(value) for value in third_at],
                                  'jet_determinant': k.s(jet), 'kind': kind,
                                  'curvature': k.s(ev(curvature)),
                                  'curvature_second': k.s(second_curvature),
                                  'extremum': {-1:'maximum',0:'degenerate',1:'minimum'}[second_sign]})
        curvature_range = None
        if spec.get('periodic'):
            values = [k.p(item['curvature']) for item in singularities]
            if not values:
                raise Unsupported('a nonconstant periodic curvature requires extrema')
            def compare(a,b):
                result = _sign(a-b, assumptions)
                if result is None:
                    raise Unsupported('undecided ordering of curvature critical values')
                return result
            ordered = sorted(values, key=cmp_to_key(compare))
            curvature_range = [k.s(ordered[0]), k.s(ordered[-1])]
    ordinary = [item for item in singularities if item['kind'] == 'ordinary_cusp']
    for i,item in enumerate(ordinary):
        for other in ordinary[:i]:
            if not any(_sign(k.p(a)-k.p(b), assumptions) in (-1,1)
                       for a,b in zip(item['point'],other['point'])):
                raise Unsupported('distinctness of the ordinary-cusp images is unresolved')
    substitutions = _audit_substitutions(spec, k, assumptions)
    if parameter not in substitutions:
        raise Unsupported('the curvature audit must specify a parameter value')
    lower, upper = spec['parameter_domain']
    if lower is not None and _sign(substitutions[parameter]-k.p(lower), []) not in (0,1):
        raise Unsupported('curvature audit precedes the parameter domain')
    if upper is not None and _sign(k.p(upper)-substitutions[parameter], []) not in (0,1):
        raise Unsupported('curvature audit exceeds the parameter domain')
    return {'rule': 'regular_normal_envelope', 'orientation': orientation,
            'velocity': [k.s(value) for value in velocity],
            'acceleration': [k.s(value) for value in acceleration],
            'speed_squared': k.s(speed_squared), 'determinant': k.s(determinant),
            'phi': k.s(phi), 'phi_t': k.s(phi_t), 'phi_tt': k.s(phi_tt), 'phi_ttt': k.s(phi_ttt),
            'center': [k.s(value) for value in center],
            'center_derivative': [k.s(value) for value in first],
            'curvature': k.s(curvature), 'curvature_derivative': k.s(curvature_first),
            'curvature_second_derivative': k.s(curvature_second),
            'critical_mode': critical_mode, 'elimination': elimination, 'singularities': singularities,
            'ordinary_cusp_count': len(ordinary), 'curvature_range': curvature_range,
            'audit': _audit(spec, k, curvature, substitutions)}
