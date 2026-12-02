"""Unbounded mathematical obstructions for declared constructor policies.

The three recognizers are structural, never theorem-name dispatch. They are
sufficient tests, not a decision procedure for unbounded construction.
"""
from fractions import Fraction
from functools import reduce
from math import gcd, lcm

from geometry import (AND, NOT, RF, atom, implies, variables, formula_variables,
                      formula_value, rational, require, SIGNATURES)
from model import (Oracle, conjuncts, formula_substitution, check_context)

QUADRATIC = frozenset(('line_circle', 'circle_circle', 'line_conic'))
AFFINE = frozenset(('midpoint', 'affine', 'barycenter'))
PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)


def primitive(coefficients):
    values = [Fraction(x) for x in coefficients]
    while values and not values[-1]:
        values.pop()
    if not values:
        return []
    denominator = lcm(*(x.denominator for x in values))
    integers = [int(x * denominator) for x in values]
    common = reduce(gcd, (abs(x) for x in integers))
    integers = [x // common for x in integers]
    return integers if integers[-1] > 0 else [-x for x in integers]


def prime(n):
    return type(n) is int and n >= 2 and all(n % d for d in range(2, __import__('math').isqrt(n) + 1))


def eisenstein(coefficients, p):
    return (prime(p) and len(coefficients) >= 3 and coefficients[-1] % p != 0
            and all(x % p == 0 for x in coefficients[:-1]) and coefficients[0] % (p*p) != 0)


def coordinate(problem, output, index):
    ctx, names = problem.symbolic_outputs()
    require(output in ctx.bindings, 'obstruction refers to an unknown output')
    value = ctx.bindings[output]
    require(type(index) is int and 0 <= index < len(value.data), 'obstruction coordinate index')
    return ctx, value.data[index]


def univariate(poly, name):
    if variables(poly) - {name}:
        return None
    out = [Fraction(0)] * (1 + max((dict(m).get(name, 0) for m in poly), default=0))
    for mon, value in poly.items():
        out[dict(mon).get(name, 0)] += value
    return out


def legal_rational_instance(problem, instance):
    require(isinstance(instance, dict) and set(instance) == set(problem.parameters), 'instance parameter set')
    values = {name:rational(value) for name,value in instance.items()}
    require(formula_value(problem.base(), values), 'obstruction instance is not legal under active axioms')
    require(not problem.context.roots, 'rational specialization must have rational premise coordinates')
    for obligation in problem.context.obligations:
        require(formula_value(obligation['formula'], values), 'premise undefined at obstruction instance')
    for value in problem.context.premises.values():
        for entry in value.data:
            entry.evaluate(values)
    return values


def forced_polynomial(problem, record):
    values = legal_rational_instance(problem, record['instance'])
    ctx, value = coordinate(problem, record['output'], record['coordinate'])
    name = next(iter(variables(value.p)))
    target = formula_substitution(ctx.predicate(problem.raw_predicate), {k:RF(v) for k,v in values.items()})
    poly = record['polynomial']
    require(isinstance(poly, list) and all(type(x) is int for x in poly), 'integer polynomial required')
    require(primitive(poly) == poly, 'primitive positive-leading polynomial required')
    # A direct conjunct suffices and avoids needlessly expanding quantified CAD.
    for clause in conjuncts(target):
        if type(clause) is not bool and clause[0] == 'atom' and clause[1] == '=':
            coefficients = univariate(dict(clause[2]), name)
            if coefficients is not None and primitive(coefficients) == poly:
                return True
    expected = sum((c * value ** i for i,c in enumerate(poly)), RF(0))
    require(Oracle().valid(implies(target, atom(expected, '=')))['valid'], 'conclusion does not force certified polynomial')
    return True


def verify_obstruction(problem, record):
    require(isinstance(record, dict), 'obstruction must be a record')
    kind = record.get('kind')
    if kind == 'algebraic_degree':
        require(record.get('scope') == 'all-finite-covers', 'degree obstruction scope')
        require(set(problem.constructors) <= set(SIGNATURES) | {'barycenter'}, 'unknown degree bound for constructor')
        forced_polynomial(problem, record)
        poly = record['polynomial']
        degree = len(poly) - 1
        require(degree > 1 and degree & (degree-1) != 0, 'degree must not be a power of two')
        require(eisenstein(poly, record['prime']), 'Eisenstein irreducibility condition failed')
        return True
    if kind == 'rational_pole':
        require(len(problem.parameters) == 1 and record['parameter'] == problem.parameters[0], 'pole uses one free parameter')
        require(not (set(problem.constructors) & QUADRATIC) and not problem.context.roots,
                'pole obstruction requires rational constructors and premises')
        oracle = Oracle()
        require(oracle.valid(problem.base())['valid'], 'pole certificate requires the entire real parameter line')
        require(check_context(problem, problem.context, problem.active, oracle, predicate=True)['total'],
                'premises must be total on the parameter line')
        center, residue = rational(record['center']), rational(record['residue'])
        require(residue != 0, 'pole residue must be nonzero')
        t = RF.variable(record['parameter']) - center
        ctx, y = coordinate(problem, record['output'], record['coordinate'])
        goal = ctx.predicate(problem.raw_predicate)
        implication = implies(AND(atom(t, '!='), goal), atom(t*y-residue, '='))
        require(oracle.valid(implication)['valid'], 'conclusion does not force a pole away from center')
        if record.get('scope') == 'single-DAG-any-depth':
            require(problem.max_branches == 1, 'single-DAG certificate does not obstruct permitted covers')
        else:
            require(record.get('scope') == 'all-finite-covers', 'unknown pole scope')
            for guard in problem.guards.values():
                require(oracle.valid(guard)['valid'] or oracle.valid(NOT(guard))['valid'],
                        'this finite-cover pole certificate requires constant guard atoms')
        return True
    if kind == 'affine_degree':
        require(record.get('scope') == 'all-finite-covers', 'affine obstruction scope')
        require(set(problem.constructors) <= AFFINE, 'policy is not affine')
        require(len(problem.parameters) == 1 and record['parameter'] == problem.parameters[0], 'affine certificate parameter')
        tname = record['parameter']
        require(Oracle().valid(problem.base())['valid'], 'affine certificate requires the whole real parameter line')
        require(not problem.context.roots, 'affine seeds may not introduce algebraic roots')
        for obj in problem.context.premises.values():
            require(obj.sort == 'Point', 'affine certificate seeds must be points')
            for v in obj.data:
                coeffs = univariate(v.p, tname)
                require(coeffs is not None and len(coeffs) <= 2 and not variables(v.q), 'non-affine premise coordinate')
        ctx, y = coordinate(problem, record['output'], record['coordinate'])
        require(ctx.bindings[record['output']].sort == 'Point', 'affine output must be a point')
        coeffs = [rational(x) for x in record['polynomial']]
        require(len(coeffs) >= 3 and coeffs[-1] != 0, 'required coordinate must have degree at least two')
        t = RF.variable(tname)
        f = sum((a*t**i for i,a in enumerate(coeffs)), RF(0))
        require(Oracle().valid(implies(ctx.predicate(problem.raw_predicate), atom(y-f, '=')))['valid'],
                'conclusion does not force the non-affine polynomial coordinate')
        return True
    raise ValueError('unknown obstruction kind')


def discover(problem):
    """Recognize exact sufficient obstruction certificates, without a goal name."""
    ctx, unused = problem.symbolic_outputs()
    target = ctx.predicate(problem.raw_predicate)
    instance = {name:'0' for name in problem.parameters}
    try:
        values = legal_rational_instance(problem, instance)
    except (ValueError, ZeroDivisionError):
        values = None
    if values is not None:
        specialized = formula_substitution(target, {k:RF(v) for k,v in values.items()})
        for output, unused in problem.binders:
            for index, value in enumerate(ctx.bindings[output].data):
                name = next(iter(variables(value.p)))
                for clause in conjuncts(specialized):
                    if type(clause) is bool or clause[0] != 'atom' or clause[1] != '=':
                        continue
                    coeffs = univariate(dict(clause[2]), name)
                    poly = primitive(coeffs) if coeffs is not None else []
                    degree = len(poly)-1
                    if degree <= 1 or degree & (degree-1) == 0:
                        continue
                    p = next((p for p in PRIMES if eisenstein(poly,p)), None)
                    if p is not None:
                        record = {'kind':'algebraic_degree','scope':'all-finite-covers','instance':instance,
                                  'output':output,'coordinate':index,'polynomial':poly,'prime':p}
                        verify_obstruction(problem, record)
                        return record
    if len(problem.parameters) == 1 and set(problem.constructors) <= AFFINE:
        tname = problem.parameters[0]
        for output, unused in problem.binders:
            for index, value in enumerate(ctx.bindings[output].data):
                name = next(iter(variables(value.p)))
                for clause in conjuncts(target):
                    if type(clause) is bool or clause[0] != 'atom' or clause[1] != '=':
                        continue
                    poly = dict(clause[2])
                    c = poly.get(((name,1),), Fraction(0))
                    if not c:
                        continue
                    rest = dict(poly)
                    del rest[((name,1),)]
                    coeffs = univariate(rest, tname)
                    if coeffs is None or len(coeffs) < 3:
                        continue
                    record = {'kind':'affine_degree','scope':'all-finite-covers','parameter':tname,
                              'output':output,'coordinate':index,'polynomial':[str(-x/c) for x in coeffs]}
                    try:
                        verify_obstruction(problem, record)
                        return record
                    except ValueError:
                        pass
    if len(problem.parameters) == 1 and not (set(problem.constructors) & QUADRATIC):
        def equations(f):
            if type(f) is bool:
                return set()
            if f[0] == 'atom':
                return {f} if f[1] == '=' else set()
            if f[0] == 'not':
                return equations(f[1])
            return set().union(*(equations(a) for a in f[1]))
        target_equations = equations(target)
        t = RF.variable(problem.parameters[0])
        for output, unused in problem.binders:
            for index in range(len(ctx.bindings[output].data)):
                # This is only a discovery prefilter. The independent verifier
                # still checks the semantic implication. Avoid a high-dimensional
                # elimination query for unrelated homogeneous line coefficients.
                if atom(t*ctx.bindings[output].data[index]-1,'=') not in target_equations:
                    continue
                record = {'kind':'rational_pole',
                          'scope':'single-DAG-any-depth' if problem.max_branches == 1 else 'all-finite-covers',
                          'parameter':problem.parameters[0],'output':output,'coordinate':index,
                          'center':'0','residue':'1'}
                try:
                    verify_obstruction(problem, record)
                    return record
                except ValueError:
                    pass
    return None
