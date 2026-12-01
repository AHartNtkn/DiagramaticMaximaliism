#!/usr/bin/env python3
"""Q60 independent certificate checker. No generator/renderer/sibling imports.

This file is assembled before the freeze from reviewable source fragments.
It needs only Python and the pinned, externally installed SymPy dependency.
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path
from fractions import Fraction
from math import isqrt
from collections import Counter
import sympy as sp


def require(condition,message='certificate obligation failed'):
    if not condition:
        raise ValueError(message)


def keys(mapping,required,optional=()):
    require(isinstance(mapping,dict),'expected mapping')
    require(set(required)<=set(mapping),'missing witness fields: '+str(sorted(set(required)-set(mapping))))
    require(set(mapping)<=set(required)|set(optional),'unexpected witness fields: '+str(sorted(set(mapping)-set(required)-set(optional))))


def symbol_table(spec):
    decl=spec.get('symbols',{})
    require(isinstance(decl,dict) and len(decl)<=64,'invalid symbol declarations')
    table={}
    for name,attributes in decl.items():
        require(isinstance(name,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name),'invalid symbol')
        require(name not in {'log','exp','sin','cos','sqrt','Abs','Max','Min','pi','E','oo'},'reserved symbol')
        require(isinstance(attributes,dict),'invalid assumptions')
        require(set(attributes)<={'real','positive','nonnegative','negative','nonzero','integer'},'unsupported assumption')
        require(all(type(v) is bool for v in attributes.values()),'nonboolean assumption')
        require(attributes.get('real',True) is True,'non-real symbol in a real-continuous specification')
        table[name]=sp.Symbol(name,**({'real':True}|attributes))
    return table


class ArithmeticReader(ast.NodeVisitor):
    def __init__(self,names): self.names=names
    def generic_visit(self,node): raise ValueError('disallowed arithmetic syntax '+type(node).__name__)
    def visit_Expression(self,node): return self.visit(node.body)
    def visit_Constant(self,node):
        require(type(node.value) is int,'only exact integer literals are accepted')
        return sp.Integer(node.value)
    def visit_Name(self,node):
        constants={'pi':sp.pi,'E':sp.E,'oo':sp.oo}
        require(node.id in self.names or node.id in constants,'undeclared symbol '+node.id)
        return self.names[node.id] if node.id in self.names else constants[node.id]
    def visit_UnaryOp(self,node):
        require(type(node.op) in (ast.USub,ast.UAdd),'invalid unary operator')
        return self.visit(node.operand)*(-1 if type(node.op) is ast.USub else 1)
    def visit_BinOp(self,node):
        left,right=self.visit(node.left),self.visit(node.right)
        operators={ast.Add:lambda:left+right,ast.Sub:lambda:left-right,
                   ast.Mult:lambda:left*right,ast.Div:lambda:left/right,ast.Pow:lambda:left**right}
        require(type(node.op) in operators,'invalid binary operator')
        result=operators[type(node.op)]()
        require(not result.has(sp.zoo,sp.nan),'undefined arithmetic')
        return result
    def visit_Call(self,node):
        functions={'log':sp.log,'exp':sp.exp,'sin':sp.sin,'cos':sp.cos,'sqrt':sp.sqrt,'Abs':sp.Abs,'Max':sp.Max,'Min':sp.Min}
        require(isinstance(node.func,ast.Name) and node.func.id in functions and not node.keywords,'invalid function call')
        return functions[node.func.id](*[self.visit(arg) for arg in node.args])


def parse_expr(text,symbols):
    require(type(text) in (str,int),'expression must be string or integer')
    if type(text) is int: return sp.Integer(text)
    require(len(text)<=100000,'expression too long')
    tree=ast.parse(text,mode='eval')
    require(sum(1 for _ in ast.walk(tree))<=30000,'expression too complex')
    return ArithmeticReader(symbols).visit(tree)


def clean(expr): return sp.factor(sp.trigsimp(sp.simplify(expr)))


def equal(a,b):
    require(clean(a-b)==0,'symbolic equality failed: '+str(a)+' != '+str(b))


def check_raw_domains(spec):
    names=symbol_table(spec)
    p=lambda text:parse_expr(text,names)
    facts=[sp.Q.positive(p(text)) for text in spec.get('positive',[])]
    for item in spec.get('domain',[]):
        if isinstance(item,dict) and item.get('relation')=='>0':facts.append(sp.Q.positive(p(item['expression'])))
    bounds=dict(spec.get('parameter_bounds',{}))
    name=spec.get('variable') if spec.get('kind')=='convex' else spec.get('parameter')
    domain=spec.get('domain') if spec.get('kind')=='convex' else spec.get('parameter_domain')
    if name in names and isinstance(domain,list) and len(domain)==2 and all(not isinstance(x,dict) for x in domain):
        lo,hi=[None if x is None else p(x) for x in domain]
        if lo is not None:
            if lo.is_positive:facts.append(sp.Q.positive(names[name]))
            elif lo.is_nonnegative:facts.append(sp.Q.nonnegative(names[name]))
        if hi is not None:
            if hi.is_negative:facts.append(sp.Q.negative(names[name]))
            elif hi.is_nonpositive:facts.append(sp.Q.nonpositive(names[name]))
        if lo is not None and hi is not None and lo.is_Rational and hi.is_Rational:bounds[name]=[str(lo),str(hi)]
    def established(expression,kind):
        predicates={'positive':sp.Q.positive,'nonnegative':sp.Q.nonnegative,'nonzero':sp.Q.nonzero}
        try:
            if sp.ask(predicates[kind](expression),sp.And(*facts)) is True:return True
        except (ValueError,TypeError):pass
        try:
            low,high=rational_interval(expression,bounds)
            return (low>0 if kind=='positive' else low>=0 if kind=='nonnegative' else not low<=0<=high)
        except (ValueError,TypeError,KeyError):return False
    sources=[]
    for field in ['equations','curve','p']:sources.extend(spec.get(field,[]))
    sources.extend(spec.get('positive',[]))
    if 'expression' in spec:sources.append(spec['expression'])
    for source in sources:
        parsed=ast.parse(str(source),mode='eval')
        for node in ast.walk(parsed):
            if isinstance(node,ast.BinOp) and type(node.op) is ast.Div:
                require(established(p(ast.unparse(node.right)),'nonzero'),'raw denominator loses an unproved domain restriction')
            elif isinstance(node,ast.BinOp) and type(node.op) is ast.Pow:
                b,e=p(ast.unparse(node.left)),p(ast.unparse(node.right))
                if e.is_integer:
                    require(e.is_nonnegative is True or established(b,'nonzero'),'raw integer power has an unguarded pole')
                else:
                    require(established(b,'positive') or (established(b,'nonnegative') and established(e,'positive')),'raw real power has an unproved domain')
            elif isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('log','sqrt'):
                require(len(node.args)==1,'unary real analytic function required')
                require(established(p(ast.unparse(node.args[0])),'positive' if node.func.id=='log' else 'nonnegative'),'raw analytic argument outside real domain')


def _ilog(value,terms=48):
    value=Fraction(value)
    require(value>0,'logarithm domain violation')
    shift=0
    while value<1: value*=2; shift-=1
    while value>=2: value/=2; shift+=1
    def expansion(arg):
        z=(arg-1)/(arg+1)
        total=sum((2*z**(2*j+1)/Fraction(2*j+1) for j in range(terms)),Fraction(0))
        tail=2*z**(2*terms+1)/(Fraction(2*terms+1)*(1-z*z))
        return total,total+tail
    l,h=expansion(value)
    a,b=expansion(Fraction(2))
    return (l+shift*a,h+shift*b) if shift>=0 else (l+shift*b,h+shift*a)


def _iroot(value,degree,bits=80):
    value=Fraction(value)
    require(value>=0,'root domain violation')
    def floorroot(number):
        if degree==2:return isqrt(number)
        left,right=0,2**((number.bit_length()+degree-1)//degree)
        while left+1<right:
            middle=(left+right)//2
            if middle**degree<=number:left=middle
            else:right=middle
        return right if right**degree<=number else left
    a,b=floorroot(value.numerator),floorroot(value.denominator)
    if a**degree==value.numerator and b**degree==value.denominator:
        return Fraction(a,b),Fraction(a,b)
    denominator=2**bits
    lower=floorroot(value.numerator*denominator**degree//value.denominator)
    return Fraction(lower,denominator),Fraction(lower+1,denominator)


def rational_interval(expression,bounds=None):
    bounds=bounds or {}
    def product(left,right):
        values=[a*b for a in left for b in right]
        return min(values),max(values)
    def integral_power(interval,power):
        if power<0:
            low,high=integral_power(interval,-power)
            require(not low<=0<=high,'interval denominator meets zero')
            return 1/high,1/low
        if power==0:return Fraction(1),Fraction(1)
        candidates=[interval[0]**power,interval[1]**power]
        if power%2==0 and interval[0]<=0<=interval[1]:candidates.append(Fraction(0))
        return min(candidates),max(candidates)
    def rec(expr):
        if expr.is_Rational:
            r=Fraction(int(expr.p),int(expr.q));return r,r
        if expr.is_Symbol:
            require(str(expr) in bounds,'missing interval bound')
            l,h=(Fraction(x) for x in bounds[str(expr)])
            require(l<=h,'reversed bounds');return l,h
        if expr.func==sp.Add:
            values=[rec(x) for x in expr.args]
            return sum((x[0] for x in values),Fraction(0)),sum((x[1] for x in values),Fraction(0))
        if expr.func==sp.Mul:
            result=(Fraction(1),Fraction(1))
            for factor in expr.args:result=product(result,rec(factor))
            return result
        if expr.func==sp.Pow:
            interval=rec(expr.base);power=expr.exp
            if power.is_Integer:return integral_power(interval,int(power))
            require(power.is_Rational and interval[0]>=0,'unsupported interval exponent')
            root=(_iroot(interval[0],int(power.q))[0],_iroot(interval[1],int(power.q))[1])
            return integral_power(root,int(power.p))
        if expr.func==sp.log:
            low,high=rec(expr.args[0]);return _ilog(low)[0],_ilog(high)[1]
        if expr.func==sp.Abs:
            low,high=rec(expr.args[0]);values=[abs(low),abs(high)]
            if low<=0<=high:values.append(Fraction(0))
            return min(values),max(values)
        if expr.func in (sp.Min,sp.Max):
            values=[rec(x) for x in expr.args];op=min if expr.func==sp.Min else max
            return op(x[0] for x in values),op(x[1] for x in values)
        raise ValueError('unsupported interval expression '+str(expr))
    low,high=rec(expression)
    if low==high:return low,high
    scale=2**80
    floor=low.numerator*scale//low.denominator
    ceiling=-((-high.numerator*scale)//high.denominator)
    return Fraction(floor,scale),Fraction(ceiling,scale)


def check_trace(spec,trace):
    require(isinstance(trace,list) and trace,'empty primitive trace')
    table=symbol_table(spec)
    def p(value):return parse_expr(value,table)
    def matrix(rows):return sp.Matrix([[p(x) for x in row] for row in rows])
    for record in trace:
        require(isinstance(record,dict) and 'op' in record,'invalid primitive record')
        op=record['op']
        if op=='identity':
            keys(record,['op','lhs','rhs']);equal(p(record['lhs']),p(record['rhs']))
        elif op=='differentiate':
            keys(record,['op','expression','variable','result'])
            require(record['variable'] in table,'undeclared derivative variable')
            equal(sp.diff(p(record['expression']),table[record['variable']]),p(record['result']))
        elif op=='nullspace':
            keys(record,['op','matrix','basis','field_generators','specialization'])
            a=matrix(record['matrix'])
            parameters=sorted(set().union(*(e.free_symbols for e in a)),key=str)
            require(record['field_generators']==list(map(str,parameters)),'nullspace coefficient field mismatch')
            require(record['specialization']==('generic_only' if parameters else 'constant_matrix'),'generic nullspace cannot claim all parameter specializations')
            require(all(e.is_rational_function(*parameters) if parameters else e.is_Rational for e in a),'nonrational nullspace coefficients')
            vectors=[sp.Matrix([p(x) for x in row]) for row in record['basis']]
            require(all(v.rows==a.cols and v.cols==1 for v in vectors),'invalid nullspace vector size')
            for v in vectors:
                require(all(clean(x)==0 for x in a*v),'not a null vector')
            require(len(vectors)==a.cols-a.rank(),'incomplete nullspace')
            require(not vectors or sp.Matrix.hstack(*vectors).rank()==len(vectors),'dependent nullspace basis')
            expected=a.nullspace()
            require(len(expected)==len(vectors),'wrong canonical nullspace size')
            for u,v in zip(expected,vectors):
                for x,y in zip(u,v):equal(x,y)
        elif op=='eliminate':
            keys(record,['op','polynomials','variables','basis'])
            require(len(record['variables'])==len(set(record['variables'])),'duplicate polynomial variable')
            for name in record['variables']:
                if name not in table:
                    require(bool(re.fullmatch('[A-Za-z][A-Za-z0-9_]*',name)),'invalid auxiliary symbol')
                    require(name not in {'log','exp','sin','cos','sqrt','Abs','Max','Min','pi','E','oo'},'reserved auxiliary name')
                    table[name]=sp.Symbol(name,real=True)
            variables=[table[n] for n in record['variables']]
            polys=[p(x) for x in record['polynomials']]
            require(set().union(*(e.free_symbols for e in polys))<=set(variables),'missing polynomial parameter')
            expected=sp.groebner(polys,*variables,order='lex',domain=sp.QQ)
            require(len(expected.polys)==len(record['basis']),'wrong ideal basis length')
            for a,b in zip(expected.polys,record['basis']):equal(a.as_expr(),p(b))
        elif op=='interval':
            keys(record,['op','expression','bounds','result'])
            expected=rational_interval(p(record['expression']),record['bounds'])
            require([str(x) for x in expected]==record['result'],'noncanonical or incorrect rational interval')
        else:raise ValueError('unknown primitive '+str(op))
    return dict(sorted(Counter(r['op'] for r in trace).items()))


def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True)
def digest(value):return hashlib.sha256(canonical(value).encode()).hexdigest()


def _unique_pairs(pairs):
    result={}
    for name,value in pairs:
        require(name not in result,'duplicate JSON key')
        result[name]=value
    return result


def load_json(path):
    return json.loads(Path(path).read_text(),object_pairs_hook=_unique_pairs,
                      parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite JSON')))



# Independent planar-flow verifier.  This fragment imports no generator module.

def _flow_matrix(text, symbols):
    require(isinstance(text, list) and text and all(isinstance(row, list) for row in text),
            'flow matrix must have rows')
    require(len({len(row) for row in text}) == 1, 'flow matrix has unequal row lengths')
    return sp.Matrix([[parse_expr(value, symbols) for value in row] for row in text])


def _flow_equal_matrix(actual, expected):
    require(actual.shape == expected.shape, 'flow matrix shape differs')
    for a, b in zip(actual, expected):
        equal(a, b)


def _flow_variables(expressions, first=()):
    free = set().union(*(sp.sympify(e).free_symbols for e in expressions))
    return list(first) + sorted(free-set(first), key=str)


def _flow_columns(columns, state):
    rows = []
    for component in range(len(columns[0])):
        polynomials = [sp.Poly(sp.cancel(column[component]), *state) for column in columns]
        monomials = set().union(*(set(polynomial.monoms()) for polynomial in polynomials))
        for monomial in sorted(monomials, reverse=True):
            row = [polynomial.coeff_monomial(monomial) for polynomial in polynomials]
            if any(value != 0 for value in row):
                rows.append(row)
    require(bool(rows), 'empty flow coefficient map')
    return sp.Matrix(rows)


def _flow_lie(expression, field, state):
    return clean(sum(sp.diff(expression, z)*f for z, f in zip(state, field)))


def _flow_sign(expression, bounds):
    expression = clean(expression)
    if expression.is_positive is True:
        return 1
    if expression.is_negative is True:
        return -1
    try:
        lower, upper = rational_interval(expression, bounds)
    except (ValueError, TypeError, KeyError):
        return None
    return 1 if lower > 0 else -1 if upper < 0 else None


def _flow_generic_kernel(matrix, raw_basis, symbols):
    require(isinstance(raw_basis, list), 'kernel basis must be a list')
    vectors = []
    for row in raw_basis:
        require(isinstance(row, list) and len(row) == matrix.cols, 'kernel vector has wrong length')
        vector = sp.Matrix([parse_expr(value, symbols) for value in row])
        for value in matrix*vector:
            equal(value, 0)
        vectors.append(vector)
    canonical = matrix.nullspace()
    require(len(vectors) == len(canonical), 'generic kernel dimension differs')
    for supplied, expected in zip(vectors, canonical):
        for actual, truth in zip(supplied, expected):
            equal(actual, truth)
    if vectors:
        require(sp.Matrix.hstack(*vectors).rank() == len(vectors), 'kernel vectors are dependent')
    return vectors


def _flow_minor(matrix, witness, rank, factor, symbols, bounds):
    keys(witness, ['rows', 'columns', 'determinant', 'nonzero_factor', 'quotient', 'quotient_sign'])
    rows, columns = witness['rows'], witness['columns']
    require(isinstance(rows, list) and isinstance(columns, list), 'minor indices must be lists')
    require(len(rows) == len(columns) == rank, 'minor has wrong size')
    require(len(set(rows)) == rank and len(set(columns)) == rank, 'minor indices repeat')
    require(all(type(i) is int and 0 <= i < matrix.rows for i in rows), 'minor row out of range')
    require(all(type(i) is int and 0 <= i < matrix.cols for i in columns), 'minor column out of range')
    determinant = clean(matrix.extract(rows, columns).det()) if rank else sp.Integer(1)
    equal(parse_expr(witness['determinant'], symbols), determinant)
    equal(parse_expr(witness['nonzero_factor'], symbols), factor)
    quotient = parse_expr(witness['quotient'], symbols)
    equal(determinant, factor*quotient)
    require(witness['quotient_sign'] in [-1, 1], 'minor quotient sign must be strict')
    require(_flow_sign(quotient, bounds) == witness['quotient_sign'], 'minor quotient sign unproved')


def _flow_symmetry(field, state, witness, symbols, bounds, anisotropy=None):
    keys(witness, ['coefficient_matrix', 'strata'])
    x, y = state
    derivative = sp.Matrix(field).jacobian(state)
    candidates = [sp.Matrix([x, 0]), sp.Matrix([y, 0]), sp.Matrix([0, x]), sp.Matrix([0, y])]
    columns = [tuple(map(clean, derivative*candidate-candidate.jacobian(state)*sp.Matrix(field)))
               for candidate in candidates]
    matrix = _flow_columns(columns, state)
    _flow_equal_matrix(_flow_matrix(witness['coefficient_matrix'], symbols), matrix)
    if anisotropy is not None and anisotropy != 0 and anisotropy.free_symbols:
        variables = _flow_variables(list(matrix)+[anisotropy])
        ideal = sp.groebner([anisotropy], *variables, order='lex', domain=sp.QQ)
        reduced = matrix.applyfunc(lambda value: clean(ideal.reduce(sp.expand(value))[1]))
        expected = [('=0', anisotropy, reduced, sp.Integer(1)),
                    ('!=0', anisotropy, matrix, anisotropy)]
    else:
        expected = [('all', sp.Integer(0), matrix, sp.Integer(1))]
    require(isinstance(witness['strata'], list) and len(witness['strata']) == len(expected),
            'symmetry rank strata were erased or added')
    for stratum, (relation, polynomial, restricted, nonzero_factor) in zip(witness['strata'], expected):
        keys(stratum, ['relation', 'polynomial', 'dimension', 'basis', 'minor'])
        require(stratum['relation'] == relation, 'symmetry stratum relation differs')
        equal(parse_expr(stratum['polynomial'], symbols), polynomial)
        require(type(stratum['dimension']) is int and 0 <= stratum['dimension'] <= 4,
                'symmetry dimension is invalid')
        vectors = _flow_generic_kernel(restricted, stratum['basis'], symbols)
        require(len(vectors) == stratum['dimension'], 'symmetry dimension does not match its basis')
        # Canonical free-coordinate columns include an identity minor, so they
        # remain independent at every specialization where their entries exist.
        # A generic rank check alone would accept eps*J on the eps=0 stratum.
        for vector in vectors:
            for value in vector:
                denominator = sp.denom(sp.cancel(value))
                if relation == '=0':
                    denominator = clean(ideal.reduce(sp.expand(denominator))[1])
                require(_flow_sign(denominator, bounds) in [-1, 1],
                        'symmetry basis denominator may vanish on its parameter stratum')
        _flow_minor(restricted, stratum['minor'], 4-len(vectors), nonzero_factor, symbols, bounds)


def _flow_view(spec, symbols, state):
    view = spec.get('view', {})
    require(isinstance(view, dict), 'flow view query must be a mapping')
    values = view.get('parameters', {})
    require(isinstance(values, dict), 'view parameters must be a mapping')
    needed = set().union(*(parse_expr(expression, symbols).free_symbols for expression in spec['equations'])) - set(state)
    require(set(values) == {str(z) for z in needed}, 'flow view parameter specialization is incomplete')
    substitution = {}
    for name, text in values.items():
        value = parse_expr(text, symbols)
        require(value.is_Rational is True, 'flow view parameter is not rational')
        z = symbols[name]
        for assumption, required in spec['symbols'][name].items():
            require(getattr(value, 'is_'+assumption) is required,
                    'flow view violates a declared '+assumption+' assumption')
        require(not (z.is_positive is True and value <= 0), 'view violates positive parameter')
        require(not (z.is_nonnegative is True and value < 0), 'view violates nonnegative parameter')
        require(not (z.is_negative is True and value >= 0), 'view violates negative parameter')
        require(not (z.is_nonzero is True and value == 0), 'view violates nonzero parameter')
        if name in spec.get('parameter_bounds', {}):
            lower, upper = map(lambda t: parse_expr(t, symbols), spec['parameter_bounds'][name])
            require(lower <= value <= upper, 'flow view violates parameter bounds')
        substitution[z] = value
    return substitution


def _flow_quadratic(spec, w, symbols, state, field, bounds):
    keys(w, ['rule', 'quadratic', 'radius_squared', 'lie_quadratic', 'lie_radius', 'cofactor',
             'growth', 'damping', 'linear_part', 'frequency_squared', 'frequency_interval',
             'quadratic_search', 'coercive_bounds', 'equilibrium_ideal', 'linear_symmetry',
             'annulus', 'dulac', 'circle', 'bifurcation'])
    require(spec.get('domain', []) == [], 'quadratic full-plane theorem has the wrong domain')
    x, y = state
    require(all(not (set(spec['symbols'][str(z)])-{'real'}) and z.is_real is True for z in state),
            'full-plane state variables have additional domain assumptions')
    parse = lambda text: parse_expr(text, symbols)
    radius = x*x+y*y
    equal(parse(w['radius_squared']), radius)
    origin = {x: 0, y: 0}
    for f in field:
        equal(f.subs(origin), 0)
    jacobian = sp.Matrix(field).jacobian(state).subs(origin)
    _flow_equal_matrix(_flow_matrix(w['linear_part'], symbols), jacobian)
    growth = clean(sp.trace(jacobian)/2)
    require(growth.is_Symbol and not (set(spec['symbols'][str(growth)])-{'real'})
            and growth.is_real is True and str(growth) not in bounds,
            'growth classification is not over an unrestricted real symbol')
    equal(parse(w['growth']), growth)
    equal(jacobian[0, 0], growth)
    equal(jacobian[1, 1], growth)
    damping = parse(w['damping'])
    require(not damping.free_symbols & set(state), 'damping depends on the state')
    require(_flow_sign(damping, bounds) == 1, 'radial damping is not positive')
    linear = jacobian*sp.Matrix(state)
    for f, linear_f, z in zip(field, linear, state):
        equal(f, linear_f-damping*radius*z)
    angular_a, angular_b = -jacobian[0, 1], jacobian[1, 0]
    require(_flow_sign(angular_a, bounds) == 1 and _flow_sign(angular_b, bounds) == 1,
            'angular coefficients are not positive')
    frequency = clean(angular_a*angular_b)
    equal(parse(w['frequency_squared']), frequency)
    frequency_interval = rational_interval(frequency, bounds)
    require(w['frequency_interval'] == list(map(str, frequency_interval)), 'frequency interval differs')
    require(frequency_interval[0] > 0, 'frequency interval includes zero')
    equal(jacobian.det(), growth*growth+frequency)

    search = w['quadratic_search']
    keys(search, ['basis', 'matrix', 'nullspace', 'coefficients'])
    basis = [x*x, x*y, y*y]
    require(len(search['basis']) == len(search['coefficients']) == 3, 'quadratic ansatz has wrong size')
    for actual, expected in zip(search['basis'], basis):
        equal(parse(actual), expected)
    matrix = _flow_columns([(_flow_lie(b, linear, state)-2*growth*b,) for b in basis], state)
    _flow_equal_matrix(_flow_matrix(search['matrix'], symbols), matrix)
    vectors = _flow_generic_kernel(matrix, search['nullspace'], symbols)
    require(len(vectors) == 1, 'elliptic linear flow must have one quadratic invariant direction')
    coefficients = list(map(parse, search['coefficients']))
    for value in matrix*sp.Matrix(coefficients):
        equal(value, 0)
    equal(coefficients[1], 0)
    quadratic = parse(w['quadratic'])
    equal(quadratic, sum(c*b for c, b in zip(coefficients, basis)))
    coercive = w['coercive_bounds']
    keys(coercive, ['lower', 'upper', 'coefficient_intervals'])
    intervals = [rational_interval(coefficients[0], bounds), rational_interval(coefficients[2], bounds)]
    require(coercive['coefficient_intervals'] == [list(map(str, pair)) for pair in intervals],
            'quadratic coefficient intervals differ')
    lower, upper = min(pair[0] for pair in intervals), max(pair[1] for pair in intervals)
    require(lower > 0, 'quadratic witness is not positive definite')
    require(coercive['lower'] == str(lower) and coercive['upper'] == str(upper),
            'coercive quadratic bounds differ')
    m, big_m = sp.Rational(str(lower)), sp.Rational(str(upper))
    lie_quadratic = _flow_lie(quadratic, field, state)
    cofactor = 2*(growth-damping*radius)
    equal(parse(w['cofactor']), cofactor)
    equal(parse(w['lie_quadratic']), lie_quadratic)
    equal(lie_quadratic, cofactor*quadratic)
    lie_radius = _flow_lie(radius, field, state)
    equal(parse(w['lie_radius']), lie_radius)

    eq = w['equilibrium_ideal']
    keys(eq, ['point', 'target', 'multipliers', 'variables', 'basis', 'remainder', 'orientation_scale'])
    require(eq['point'] == ['0', '0'], 'the equilibrium witness point differs')
    equal(parse(eq['target']), quadratic)
    require(len(eq['multipliers']) == 2, 'equilibrium ideal multiplier count differs')
    scale = parse(eq['orientation_scale'])
    require(not scale.free_symbols & set(state) and _flow_sign(scale, bounds) == 1,
            'angular ideal multiplier is not strictly positive')
    multipliers = list(map(parse, eq['multipliers']))
    equal(multipliers[0], -scale*y)
    equal(multipliers[1], scale*x)
    equal(quadratic, sum(multiplier*f for multiplier, f in zip(multipliers, field)))
    variables = _flow_variables(field, state)
    require(eq['variables'] == list(map(str, variables)), 'ideal variable order differs')
    ideal = sp.groebner(field, *variables, order='lex', domain=sp.QQ)
    require(len(eq['basis']) == len(ideal.polys), 'equilibrium Groebner basis length differs')
    for actual, expected in zip(eq['basis'], ideal.polys):
        equal(parse(actual), expected.as_expr())
    equal(parse(eq['remainder']), 0)
    equal(ideal.reduce(sp.expand(quadratic))[1], 0)

    anisotropy = clean(angular_a-angular_b)
    _flow_symmetry(field, state, w['linear_symmetry'], symbols, bounds, anisotropy)
    annulus = w['annulus']
    keys(annulus, ['growth_sign', 'lower_level', 'upper_level', 'inner_lie_lower', 'outer_lie_upper'])
    require(annulus['growth_sign'] == 1, 'annulus requires the strictly positive growth stratum')
    lower_level, upper_level = m*growth/(2*damping), 2*big_m*growth/damping
    equal(parse(annulus['lower_level']), lower_level)
    equal(parse(annulus['upper_level']), upper_level)
    equal(parse(annulus['inner_lie_lower']), growth*lower_level)
    equal(parse(annulus['outer_lie_upper']), -2*growth*upper_level)
    # On Q=lower_level, R<=Q/m; on Q=upper_level, R>=Q/big_m.
    # The displayed lower and upper derivatives are therefore strict when growth>0.
    dulac = w['dulac']
    keys(dulac, ['multiplier', 'divergence', 'log_floquet_integrand'])
    equal(parse(dulac['multiplier']), 1/quadratic)
    divergence = clean(sum(sp.diff(f/quadratic, z) for f, z in zip(field, state)))
    equal(parse(dulac['divergence']), divergence)
    equal(divergence, -2*damping*radius/quadratic)
    equal(parse(dulac['log_floquet_integrand']), -2*damping*radius)
    equal(sum(sp.diff(f, z) for f, z in zip(field, state))-lie_quadratic/quadratic,
          -2*damping*radius)

    circle = w['circle']
    keys(circle, ['condition', 'relation', 'level', 'angular_speed', 'noncircular_obstruction'])
    equal(parse(circle['condition']), anisotropy)
    require(circle['relation'] == '=0', 'circularity equality stratum differs')
    equal(parse(circle['level']), growth/damping)
    equal(parse(circle['angular_speed']), angular_b)
    equal(parse(circle['noncircular_obstruction']), lie_radius-2*radius*(growth-damping*radius))
    equal(parse(circle['noncircular_obstruction']), -2*anisotropy*x*y)
    bifurcation = w['bifurcation']
    keys(bifurcation, ['parameter', 'critical_value', 'transversality', 'strata'])
    equal(parse(bifurcation['parameter']), growth)
    equal(parse(bifurcation['critical_value']), 0)
    equal(parse(bifurcation['transversality']), sp.diff(growth, growth))
    require(bifurcation['strata'] == [
        {'sign': -1, 'origin': 'globally_asymptotically_stable', 'periodic_orbits': 0},
        {'sign': 0, 'origin': 'nonhyperbolic_globally_asymptotically_stable', 'periodic_orbits': 0},
        {'sign': 1, 'origin': 'unstable', 'periodic_orbits': 1}],
        'growth classification strata were changed')
    _flow_view(spec, symbols, state)
    claims = ['unique_equilibrium', 'positive_quadratic_darboux_identity',
              'complete_homogeneous_linear_symmetry_strata', 'exact_growth_bifurcation_strata',
              'strict_invariant_annulus_when_growth_positive',
              'unique_attracting_periodic_orbit_when_growth_positive',
              'supercritical_cycle_birth_at_growth_zero']
    if anisotropy == 0:
        claims.append('exact_periodic_circle_when_growth_positive_and_anisotropy_zero')
    else:
        claims.extend(['noncircular_when_anisotropy_nonzero',
                       'exact_periodic_circle_when_growth_positive_and_anisotropy_zero'])
    return {'claims': claims,
            'data': {'equilibrium': ['0', '0'], 'quadratic': w['quadratic'],
                     'radius_squared': w['radius_squared'], 'lie_quadratic': w['lie_quadratic'],
                     'lie_radius': w['lie_radius'], 'annulus': annulus, 'circle': circle,
                     'bifurcation': bifurcation, 'linear_symmetry': w['linear_symmetry']}}


def _flow_level_box(spec, w, symbols, state, equilibrium, weights):
    keys(w, ['level', 'normalized_bounds', 'absolute_bounds', 'barrier_values'])
    substitution = _flow_view(spec, symbols, state)
    level = parse_expr(spec.get('view', {}).get('level', '1'), symbols)
    require(level.is_Rational is True and level > 0, 'level query must be positive rational')
    equal(parse_expr(w['level'], symbols), level)
    require(all(isinstance(w[name], list) and len(w[name]) == 2
                for name in ['normalized_bounds', 'absolute_bounds', 'barrier_values']),
            'logarithmic level box dimension differs')
    for i, (center, weight) in enumerate(zip(equilibrium, weights)):
        center, weight = clean(center.subs(substitution)), clean(weight.subs(substitution))
        require(center.is_Rational is True and center > 0 and weight.is_Rational is True and weight > 0,
                'level box center and weight are not positive rational')
        require(all(len(w[name][i]) == 2 for name in ['normalized_bounds', 'absolute_bounds', 'barrier_values']),
                'level box endpoint pair differs')
        endpoints = [parse_expr(text, symbols) for text in w['normalized_bounds'][i]]
        require(all(endpoint.is_Rational is True for endpoint in endpoints), 'level box endpoints are not rational')
        require(0 < endpoints[0] < 1 < endpoints[1], 'level box endpoints do not bracket the minimizer')
        for j, endpoint in enumerate(endpoints):
            equal(parse_expr(w['absolute_bounds'][i][j], symbols), center*endpoint)
            record = w['barrier_values'][i][j]
            keys(record, ['expression', 'interval'])
            expression = weight*(endpoint-1-sp.log(endpoint))
            equal(parse_expr(record['expression'], symbols), expression)
            interval = rational_interval(expression)
            require(record['interval'] == list(map(str, interval)), 'logarithmic barrier interval differs')
            require(interval[0] > Fraction(str(level)), 'the level box barrier is not strictly above the queried level')


def _flow_logarithmic(spec, w, symbols, state, field, bounds):
    keys(w, ['rule', 'per_capita', 'coefficients', 'equilibrium', 'equilibrium_ideal',
             'potential_search', 'potential', 'centered_potential', 'lie_potential', 'hessian',
             'dissipation', 'linear_symmetry', 'spectral', 'bifurcation', 'level_box'])
    x, y = state
    expected_domain = [{'expression': str(z), 'relation': '>0'} for z in state]
    require(spec.get('domain') == expected_domain and all(z.is_positive is True for z in state),
            'logarithmic theorem requires the declared positive quadrant')
    parse = lambda text: parse_expr(text, symbols)
    percap = [clean(f/z) for f, z in zip(field, state)]
    require(len(w['per_capita']) == 2, 'per-capita equation count differs')
    for actual, expected in zip(w['per_capita'], percap):
        equal(parse(actual), expected)
        require(sp.Poly(expected, *state).total_degree() <= 1, 'per-capita equation is not affine')
    b, c = clean(-sp.diff(percap[0], y)), clean(sp.diff(percap[1], x))
    damping = clean(-sp.diff(percap[0], x))
    d = clean(-percap[1].subs({x: 0, y: 0}))
    equal(sp.diff(percap[1], y), 0)
    require(damping == 0 or damping.is_nonnegative is True, 'logistic damping is not nonnegative')
    require(all(_flow_sign(value, bounds) == 1 for value in [b, c, d]),
            'predator-prey coefficient signs are not positive')
    a = clean(percap[0].subs({x: 0, y: 0})-damping*d/c)
    require(_flow_sign(a, bounds) == 1, 'coexistence growth is not positive')
    coefficient_names = ['growth_at_coexistence', 'prey_effect', 'predator_effect', 'predator_loss', 'damping']
    keys(w['coefficients'], coefficient_names)
    for name, value in zip(coefficient_names, [a, b, c, d, damping]):
        equal(parse(w['coefficients'][name]), value)
    equal(field[0], x*(a+damping*d/c-b*y-damping*x))
    equal(field[1], y*(c*x-d))
    equilibrium = [clean(d/c), clean(a/b)]
    require(len(w['equilibrium']) == 2, 'equilibrium has wrong dimension')
    for actual, expected in zip(w['equilibrium'], equilibrium):
        equal(parse(actual), expected)
    substitution = dict(zip(state, equilibrium))
    for f in field:
        equal(f.subs(substitution), 0)

    eq = w['equilibrium_ideal']
    keys(eq, ['inverse_symbols', 'variables', 'generators', 'basis', 'targets',
              'positive_prefactors', 'relations', 'relation_multipliers'])
    require(eq['inverse_symbols'] == ['inv_state_0', 'inv_state_1'], 'saturation inverse symbols differ')
    require(not set(eq['inverse_symbols']) & set(symbols), 'saturation names collide with input symbols')
    inverses = [sp.Symbol(name) for name in eq['inverse_symbols']]
    local_symbols = dict(symbols)
    local_symbols.update({str(z): z for z in inverses})
    local_parse = lambda text: parse_expr(text, local_symbols)
    cleared = [sp.cancel(f).as_numer_denom() for f in field]
    for numerator, denominator in cleared:
        require(not denominator.free_symbols & set(state) and _flow_sign(denominator, bounds) == 1,
                'raw equation denominator is not state independent and positive')
    generators = [pair[0] for pair in cleared]+[inverse*z-1 for inverse, z in zip(inverses, state)]
    require(len(eq['generators']) == len(generators), 'saturated ideal generator count differs')
    for actual, expected in zip(eq['generators'], generators):
        equal(local_parse(actual), expected)
    variables = _flow_variables(generators, inverses+list(state))
    require(eq['variables'] == list(map(str, variables)), 'saturated ideal variable order differs')
    ideal = sp.groebner(generators, *variables, order='lex', domain=sp.QQ)
    require(len(eq['basis']) == len(ideal.polys), 'saturated Groebner basis length differs')
    for actual, expected in zip(eq['basis'], ideal.polys):
        equal(local_parse(actual), expected.as_expr())
    require(len(eq['targets']) == len(eq['positive_prefactors']) == 2, 'equilibrium completeness targets differ')
    for target_text, prefactor_text, z, center in zip(eq['targets'], eq['positive_prefactors'], state, equilibrium):
        target, prefactor = local_parse(target_text), parse(prefactor_text)
        require(not prefactor.free_symbols & set(state) and _flow_sign(prefactor, bounds) == 1,
                'equilibrium target prefactor is not strictly positive')
        equal(target, prefactor*(z-center))
        equal(ideal.reduce(sp.expand(target))[1], 0)
    require(len(eq['relations']) == len(eq['relation_multipliers']) == 2, 'domain ideal relation count differs')
    for relation_text, multiplier_texts, expected in zip(eq['relations'], eq['relation_multipliers'], [c*x-d, b*y-a]):
        require(len(multiplier_texts) == 2, 'domain ideal multiplier count differs')
        relation, multipliers = parse(relation_text), list(map(parse, multiplier_texts))
        equal(relation, expected)
        equal(relation, sum(multiplier*f for multiplier, f in zip(multipliers, field)))
        for multiplier in multipliers:
            require(_flow_sign(sp.denom(sp.cancel(multiplier)), bounds) == 1,
                    'domain ideal multiplier has an unguarded denominator')

    search = w['potential_search']
    keys(search, ['basis', 'matrix', 'nullspace', 'coefficient_vector'])
    basis = [x, y, sp.log(x), sp.log(y)]
    require(len(search['basis']) == len(search['coefficient_vector']) == 4, 'logarithmic ansatz has wrong size')
    for actual, expected in zip(search['basis'], basis):
        equal(parse(actual), expected)
    columns = []
    for expression in basis:
        columns.append((sp.diff(_flow_lie(expression, field, state), y),
                        sp.diff(expression, x).subs(substitution),
                        sp.diff(expression, y).subs(substitution)))
    matrix = _flow_columns(columns, state)
    _flow_equal_matrix(_flow_matrix(search['matrix'], symbols), matrix)
    vectors = _flow_generic_kernel(matrix, search['nullspace'], symbols)
    require(len(vectors) == 1, 'stationary logarithmic ansatz kernel is not one dimensional')
    coefficients = list(map(parse, search['coefficient_vector']))
    for actual, expected in zip(coefficients, [c, b, -d, -a]):
        equal(actual, expected)
    for value in matrix*sp.Matrix(coefficients):
        equal(value, 0)
    potential = parse(w['potential'])
    equal(potential, sum(coefficient*expression for coefficient, expression in zip(coefficients, basis)))
    centered = d*(x/equilibrium[0]-1-sp.log(x/equilibrium[0]))+a*(y/equilibrium[1]-1-sp.log(y/equilibrium[1]))
    equal(parse(w['centered_potential']), centered)
    equal(centered, potential-potential.subs(substitution))
    lie_potential = _flow_lie(potential, field, state)
    equal(parse(w['lie_potential']), lie_potential)
    equal(lie_potential, -c*damping*(x-equilibrium[0])**2)
    hessian = sp.hessian(potential, state)
    _flow_equal_matrix(_flow_matrix(w['hessian'], symbols), hessian)
    _flow_equal_matrix(hessian, sp.diag(d/x**2, a/y**2))
    dissipation = w['dissipation']
    keys(dissipation, ['coefficient', 'square', 'zero_set_coordinate', 'invariant_restriction',
                       'dulac_multiplier', 'dulac_divergence'])
    equal(parse(dissipation['coefficient']), c*damping)
    equal(parse(dissipation['square']), x-equilibrium[0])
    require(dissipation['zero_set_coordinate'] == str(x), 'dissipation zero coordinate differs')
    restriction = clean(field[0].subs(x, equilibrium[0]))
    equal(parse(dissipation['invariant_restriction']), restriction)
    equal(restriction, b*equilibrium[0]*(equilibrium[1]-y))
    equal(parse(dissipation['dulac_multiplier']), 1/(x*y))
    dulac_divergence = clean(sum(sp.diff(f/(x*y), z) for f, z in zip(field, state)))
    equal(parse(dissipation['dulac_divergence']), dulac_divergence)
    equal(dulac_divergence, -damping/y)
    _flow_symmetry(field, state, w['linear_symmetry'], symbols, bounds)

    spectral = w['spectral']
    keys(spectral, ['trace', 'determinant', 'discriminant', 'positive_damping_transition'])
    jacobian = sp.Matrix(field).jacobian(state).subs(substitution)
    trace, determinant = clean(sp.trace(jacobian)), clean(jacobian.det())
    equal(parse(spectral['trace']), trace)
    equal(parse(spectral['determinant']), determinant)
    equal(parse(spectral['discriminant']), trace**2-4*determinant)
    equal(trace, -damping*d/c)
    equal(determinant, a*d)
    threshold = 2*c*sp.sqrt(a/d)
    equal(parse(spectral['positive_damping_transition']), threshold)
    require(_flow_sign(threshold, bounds) == 1, 'spectral threshold is not positive')
    equal(threshold**2*d*d/(c*c), 4*a*d)
    bifurcation = w['bifurcation']
    keys(bifurcation, ['parameter_expression', 'critical_value', 'strata'])
    equal(parse(bifurcation['parameter_expression']), damping)
    equal(parse(bifurcation['critical_value']), 0)
    expected_strata = ([{'sign': 0, 'type': 'center_with_periodic_regular_levels'}] if damping == 0 else
                       [{'sign': 0, 'type': 'center_with_periodic_regular_levels'},
                        {'sign': 1, 'type': 'globally_asymptotically_stable_no_cycles'}])
    require(bifurcation['strata'] == expected_strata, 'damping classification strata differ')
    _flow_level_box(spec, w['level_box'], symbols, state, equilibrium, [d, a])
    claims = ['unique_positive_equilibrium', 'complete_homogeneous_linear_symmetry_search',
              'strictly_convex_proper_logarithmic_potential', 'certified_logarithmic_level_box']
    if damping == 0:
        claims.extend(['exact_logarithmic_first_integral', 'every_positive_regular_level_is_periodic'])
    else:
        claims.extend(['exact_negative_square_dissipation',
                       'periodic_regular_levels_when_damping_zero',
                       'global_positive_quadrant_convergence_when_damping_positive',
                       'no_positive_quadrant_cycles_when_damping_positive',
                       'exact_center_to_damped_strata'])
    return {'claims': claims,
            'data': {'equilibrium': w['equilibrium'], 'potential': w['potential'],
                     'centered_potential': w['centered_potential'], 'lie_potential': w['lie_potential'],
                     'dissipation': dissipation, 'spectral': spectral, 'bifurcation': bifurcation,
                     'level_box': w['level_box'], 'linear_symmetry': w['linear_symmetry']}}


def check_flow(spec, w):
    keys(spec, ['kind', 'symbols', 'state', 'equations', 'domain', 'parameter_bounds', 'queries', 'view'],
         ['id', 'title', 'description'])
    keys(spec['view'], ['parameters'], ['level', 'initial_points'])
    require(isinstance(spec['queries'], list) and spec['queries']
            and all(isinstance(q, str) for q in spec['queries']), 'flow queries must be a nonempty list')
    require(spec.get('kind') == 'flow' and isinstance(spec['state'], list) and isinstance(spec['equations'], list)
            and len(spec['state']) == 2 and len(spec['equations']) == 2,
            'expected two-dimensional raw flow equations')
    symbols = symbol_table(spec)
    state = [parse_expr(text, symbols) for text in spec['state']]
    require(len(set(state)) == 2 and all(z.is_Symbol for z in state), 'flow state variables are invalid')
    field = [parse_expr(text, symbols) for text in spec['equations']]
    bounds = spec.get('parameter_bounds', {})
    require(isinstance(bounds, dict), 'parameter bounds must be a mapping')
    for name, pair in bounds.items():
        require(name in symbols and symbols[name] not in state and isinstance(pair, list) and len(pair) == 2,
                'invalid flow parameter interval')
        lower, upper = [parse_expr(text, symbols) for text in pair]
        require(lower.is_Rational and upper.is_Rational and lower <= upper, 'flow parameter endpoints are not rational and ordered')
    allowed = {'equilibria', 'linear_symmetries', 'lyapunov_or_integral', 'bifurcation', 'periodic_enclosure'}
    require(not set(spec.get('queries', []))-allowed, 'flow certificate omitted an unknown query')
    require(isinstance(w, dict), 'flow witness must be a mapping')
    if w.get('rule') == 'positive_quadratic_darboux_planar':
        return _flow_quadratic(spec, w, symbols, state, field, bounds)
    if w.get('rule') == 'separable_logarithmic_planar':
        return _flow_logarithmic(spec, w, symbols, state, field, bounds)
    raise ValueError('unknown mathematical flow proof rule')


# Independent convex and regular plane-curve checking. No sibling imports.

def _cg_schema(spec,kind):
    common=['kind','symbols','audit']
    optional=['id','title','description','positive','query']
    required=common+(['variable','dual_variable','expression','domain'] if kind=='convex'
                     else ['parameter','coordinates','curve','parameter_domain','periodic'])
    if kind=='curve':optional.append('circle_symbols')
    keys(spec,required,optional)
    require(spec['kind']==kind,'input mathematical kind differs')

def _cg_coordinate_domain(spec,name,allow_nonnegative=False):
    flags=spec['symbols'][name]
    allowed={'real','nonnegative'} if allow_nonnegative else {'real'}
    require(set(flags)<=allowed and all(value is True for value in flags.values()),
            'a coordinate assumption narrows the quantified input domain')

def _cg_positive(expression, premises):
    value = sp.factor(sp.simplify(expression))
    if value.is_positive is True:
        return True
    if any(sp.simplify(value-premise) == 0 for premise in premises):
        return True
    try:
        return sp.ask(sp.Q.positive(value), sp.And(*[sp.Q.positive(p) for p in premises])) is True
    except (ValueError, TypeError):
        return False


def _cg_sign(expression, premises):
    value = sp.factor(sp.simplify(expression))
    if value == 0:
        return 0
    if _cg_positive(value, premises):
        return 1
    if _cg_positive(-value, premises):
        return -1
    return None


def _cg_premises(spec, table, forbidden):
    require(isinstance(spec.get('positive', []), list), 'invalid positivity domain')
    premises = [parse_expr(value, table) for value in spec.get('positive', [])]
    require(all(symbol.is_real is True for value in premises for symbol in value.free_symbols),
            'positive parameter premises use non-real symbols')
    require(all(not (value.free_symbols & set(forbidden)) for value in premises),
            'parameter positivity may not restrict optimization or curve coordinates')
    return premises


def _cg_substitutions(spec, table, premises):
    keys(spec['audit'], ['substitutions'])
    raw = spec['audit']['substitutions']
    require(isinstance(raw, dict) and set(raw) <= set(table), 'invalid exact audit assignment')
    subs = {table[name]: parse_expr(value, table) for name,value in raw.items()}
    for symbol,value in subs.items():
        require(not value.free_symbols and value.is_real is True, 'audit values must be exact real constants')
        for attribute,claimed in spec['symbols'][str(symbol)].items():
            require(getattr(value,'is_'+attribute) is claimed,
                    'audit does not satisfy every explicit symbol assumption')
        for attribute,allowed in [('positive', (1,)), ('nonnegative', (0,1)),
                                  ('negative', (-1,)), ('nonzero', (-1,1))]:
            if getattr(symbol, 'is_'+attribute) is True:
                require(_cg_sign(value, []) in allowed, 'audit violates a declared symbol assumption')
    require(all(_cg_sign(value.subs(subs), []) == 1 for value in premises),
            'the audit fails to exhibit a point in the asserted parameter domain')
    return subs


def _cg_audit(spec, witness, expression, substitutions, table):
    keys(witness, ['expression', 'substitutions', 'interval'])
    require(witness['substitutions'] == spec['audit']['substitutions'], 'audit is not bound to the input query')
    value = clean(expression.subs(substitutions))
    require(not value.free_symbols, 'audit leaves parameters unspecified')
    equal(parse_expr(witness['expression'], table), value)
    bracket = rational_interval(value)
    require(witness['interval'] == [str(bound) for bound in bracket], 'wrong exact audit enclosure')


def _cg_expr_list(values, expected, table):
    require(isinstance(values, list) and len(values) == len(expected), 'wrong expression-list length')
    for supplied,truth in zip(values, expected):
        equal(parse_expr(supplied, table), truth)


def _cg_power(spec, w, table, x, y, f, premises):
    keys(w, ['rule','coefficient','exponent','derivative','second_derivative','dual_exponent',
             'dual_branches','support_positive','stationary_positive','contact','audit','absorptions'])
    require(w['rule'] == 'monotone_power_conjugacy', 'wrong mathematical rule')
    require(spec['domain'] == ['0', None], 'arbitrary real powers require the nonnegative primal domain')
    coefficient = parse_expr(w['coefficient'], table)
    exponent = parse_expr(w['exponent'], table)
    require(not ({x,y} & (coefficient.free_symbols | exponent.free_symbols)), 'invalid monomial parameters')
    equal(f, coefficient*x**exponent)
    require(_cg_positive(coefficient, premises), 'coefficient is not proved positive')
    require(_cg_positive(exponent-1, premises), 'exponent is not proved greater than one')
    # This inference rule is real-power calculus on positive bases: z^r is
    # strictly increasing for r>0, and d(z^r)/dz=r*z^(r-1). The value at zero
    # is checked by the r>1 limit, not by dividing by zero in an expression.
    derivative = sp.diff(f, x)
    second = sp.diff(f, x, 2)
    equal(parse_expr(w['derivative'], table), derivative)
    equal(parse_expr(w['second_derivative'], table), second)
    equal(derivative, coefficient*exponent*x**(exponent-1))
    equal(second, coefficient*exponent*(exponent-1)*x**(exponent-2))
    q = exponent/(exponent-1)
    inverse_exponent = 1/(exponent-1)
    equal(parse_expr(w['dual_exponent'], table), q)
    equal(q, 1+inverse_exponent)
    equal(inverse_exponent*(exponent-1), sp.Integer(1))
    optimizer = (y/(coefficient*exponent))**inverse_exponent
    conjugate = coefficient*(exponent-1)*(y/(coefficient*exponent))**q
    branches = w['dual_branches']
    require(isinstance(branches,list) and len(branches)==2, 'incomplete dual-domain partition')
    require(branches[0] == {'condition':'nonpositive','value':'0','optimizer':'0'},
            'missing nonpositive-slope boundary optimum')
    keys(branches[1], ['condition','value','optimizer'])
    require(branches[1]['condition']=='positive', 'wrong interior dual domain')
    equal(parse_expr(branches[1]['value'], table), conjugate)
    equal(parse_expr(branches[1]['optimizer'], table), optimizer)
    # For y>0, objective derivative y-c*r*x^(r-1) changes sign once at
    # optimizer; for y<=0 it is negative at every x>0. These signs prove a
    # global supremum, attainment, and the complete equality relation.
    equal(parse_expr(w['support_positive'],table), x*y-conjugate)
    equal(parse_expr(w['stationary_positive'],table), x-sp.diff(conjugate,y))
    keys(w['contact'], ['positive_primal_slope','zero_primal_dual_upper'])
    equal(parse_expr(w['contact']['positive_primal_slope'],table), derivative)
    equal(parse_expr(w['contact']['zero_primal_dual_upper'],table), sp.Integer(0))
    require(w['absorptions']==['fenchel_gap','support_contact','support_supremum'], 'unproved law-absorption claim')
    subs = _cg_substitutions(spec, table, premises)
    require(x in subs and y in subs and _cg_sign(subs[x],[]) in (0,1), 'invalid primal audit point')
    branch_value = conjugate if _cg_sign(subs[y],[])==1 else sp.Integer(0)
    _cg_audit(spec,w['audit'],f+branch_value-x*y,subs,table)
    return {'claims':['strict convexity on the stated half-line', 'full attained Legendre-Fenchel conjugate',
                      'complete supporting-line envelope and equality relation', 'exact rational Fenchel-gap audit'],
            'data':w}


def _cg_polyhedral(spec, w, table, x, y, f, premises):
    keys(w,['rule','clauses','pieces','vertices','dual_domain','dual_branches','contact_pieces',
            'contact_vertices','unbounded_rays','support_branches','audit','absorptions'])
    require(w['rule']=='max_affine_conjugacy', 'wrong mathematical rule')
    require(spec['domain']==[None,None], 'polyhedral rule requires the whole primal line')
    clauses = [f.args[0],-f.args[0]] if f.func==sp.Abs else list(f.args) if f.func==sp.Max else [f]
    raw_lines = []
    for clause in clauses:
        slope = sp.diff(clause,x)
        intercept = clean(clause-slope*x)
        require(slope.is_Rational and intercept.is_Rational, 'nonrational or nonaffine clause')
        equal(sp.diff(slope,x), sp.Integer(0))
        equal(clause,slope*x+intercept)
        raw_lines.append((slope,intercept))
    raw_lines = sorted(set(raw_lines))
    require(len(w['clauses'])==len(raw_lines), 'wrong affine-clause count')
    for item,(m,b) in zip(w['clauses'],raw_lines):
        keys(item,['slope','intercept'])
        equal(parse_expr(item['slope'],table),m)
        equal(parse_expr(item['intercept'],table),b)
    require(isinstance(w['pieces'],list) and w['pieces'], 'empty primal partition')
    pieces=[]
    for i,item in enumerate(w['pieces']):
        keys(item,['lower','upper','slope','intercept'])
        lo=None if item['lower'] is None else parse_expr(item['lower'],table)
        hi=None if item['upper'] is None else parse_expr(item['upper'],table)
        m,b=parse_expr(item['slope'],table),parse_expr(item['intercept'],table)
        require((m,b) in raw_lines, 'a claimed affine piece is absent from the raw maximum')
        require((lo is None or lo.is_Rational) and (hi is None or hi.is_Rational), 'nonrational breakpoint')
        require((lo is None)==(i==0) and (hi is None)==(i==len(w['pieces'])-1), 'primal rays do not cover the line')
        require(lo is None or hi is None or lo<hi, 'empty or reversed primal piece')
        if pieces:
            equal(lo,pieces[-1][1])
            require(m>pieces[-1][2], 'affine pieces are not maximally merged in convex order')
            equal(m*lo+b,pieces[-1][2]*lo+pieces[-1][3])
        # A linear difference is nonnegative throughout an interval iff its
        # finite endpoint values and its directions on unbounded rays are.
        for other_m,other_b in raw_lines:
            dm,db=m-other_m,b-other_b
            if lo is None:
                require(dm<=0, 'false domination on the left ray')
            else:
                require(dm*lo+db>=0, 'a raw affine clause exceeds the supplied envelope')
            if hi is None:
                require(dm>=0, 'false domination on the right ray')
            else:
                require(dm*hi+db>=0, 'a raw affine clause exceeds the supplied envelope')
            if lo is None and hi is None:
                require(db>=0, 'false global affine domination')
        pieces.append((lo,hi,m,b))
    vertices=[(pieces[i][1],pieces[i][2]*pieces[i][1]+pieces[i][3]) for i in range(len(pieces)-1)]
    require(len(w['vertices'])==len(vertices), 'missing or extraneous primal vertex')
    for item,(point,value) in zip(w['vertices'],vertices):
        keys(item,['x','value'])
        equal(parse_expr(item['x'],table),point)
        equal(parse_expr(item['value'],table),value)
    _cg_expr_list(w['dual_domain'],[pieces[0][2],pieces[-1][2]],table)
    expected_branches=[(pieces[i][2],pieces[i+1][2],y*point-value) for i,(point,value) in enumerate(vertices)]
    if not expected_branches:
        expected_branches=[(pieces[0][2],pieces[0][2],-pieces[0][3])]
    require(len(w['dual_branches'])==len(expected_branches), 'incomplete finite dual envelope')
    for item,(lo,hi,value) in zip(w['dual_branches'],expected_branches):
        keys(item,['lower','upper','value'])
        for name,truth in [('lower',lo),('upper',hi),('value',value)]:
            equal(parse_expr(item[name],table),truth)
    # Every affine primal interval contacts the support with its own slope;
    # every vertex contacts all slopes between its two adjacent slopes.
    require(len(w['contact_pieces'])==len(pieces), 'omitted affine contact interval or ray')
    for item,(lo,hi,m,b) in zip(w['contact_pieces'],pieces):
        keys(item,['lower','upper','slope'])
        for name,truth in [('lower',lo),('upper',hi)]:
            if truth is None:
                require(item[name] is None,'truncated unbounded contact ray')
            else:
                equal(parse_expr(item[name],table),truth)
        equal(parse_expr(item['slope'],table),m)
    require(len(w['contact_vertices'])==len(vertices), 'omitted vertex subdifferential')
    for i,(item,(point,value)) in enumerate(zip(w['contact_vertices'],vertices)):
        keys(item,['x','lower','upper'])
        for name,truth in [('x',point),('lower',pieces[i][2]),('upper',pieces[i+1][2])]:
            equal(parse_expr(item[name],table),truth)
    keys(w['unbounded_rays'],['below','above'])
    for name,coefficient,constant in [('below',pieces[0][2]-y,-pieces[0][3]),
                                      ('above',y-pieces[-1][2],-pieces[-1][3])]:
        ray=w['unbounded_rays'][name]
        keys(ray,['coefficient','constant'])
        equal(parse_expr(ray['coefficient'],table),coefficient)
        equal(parse_expr(ray['constant'],table),constant)
    _cg_expr_list(w['support_branches'],[x*y-value for lo,hi,value in expected_branches],table)
    require(w['absorptions']==['fenchel_gap','support_contact','support_supremum'], 'unproved law-absorption claim')
    subs=_cg_substitutions(spec,table,premises)
    require(x in subs and y in subs,'missing primal or dual audit coordinate')
    require(_cg_sign(subs[y]-pieces[0][2],[]) in (0,1) and
            _cg_sign(pieces[-1][2]-subs[y],[]) in (0,1),'finite audit lies outside the dual domain')
    candidate_values=[subs[y]*point-value for point,value in vertices]
    dual_value=max(candidate_values) if candidate_values else -pieces[0][3]
    _cg_audit(spec,w['audit'],f+dual_value-x*y,subs,table)
    return {'claims':['complete max-affine primal partition', 'exact extended-real convex conjugate',
                      'all affine and vertex contact relations', 'support envelope including boundary rays',
                      'exact rational Fenchel-gap audit'], 'data':w}


def check_convex(spec,w):
    _cg_schema(spec,'convex')
    queries=spec.get('query',[])
    require(isinstance(queries,list) and all(isinstance(query,str) and query in
            {'conjugate','support_envelope','equality','law_absorption'} for query in queries),
            'unimplemented convex query')
    table=symbol_table(spec)
    require(spec['kind']=='convex','input mathematical kind changed')
    x,y=table[spec['variable']],table[spec['dual_variable']]
    _cg_coordinate_domain(spec,spec['dual_variable'])
    _cg_coordinate_domain(spec,spec['variable'],allow_nonnegative=spec['domain']==['0',None])
    require(x!=y,'primal and dual variables must differ')
    f=parse_expr(spec['expression'],table)
    require(all(symbol.is_real is True for symbol in f.free_symbols),'convex function uses non-real parameters')
    require(y not in f.free_symbols,'the primal depends on the dual variable')
    premises=_cg_premises(spec,table,[x,y])
    if f.func in (sp.Max,sp.Abs) or clean(sp.diff(f,x,2))==0:
        return _cg_polyhedral(spec,w,table,x,y,f,premises)
    return _cg_power(spec,w,table,x,y,f,premises)


def _cg_curve_lift(spec,table,parameter,curve):
    if any(value.has(sp.sin,sp.cos) for value in curve):
        require(spec.get('periodic') is True and spec['parameter_domain']==['0','2*pi'],
                'the circle lift does not cover the input parameter domain')
        names=spec.get('circle_symbols')
        require(isinstance(names,list) and len(names)==2 and len(set(names))==2,'invalid circle coordinates')
        c,s=[table[name] for name in names]
        for name in names:
            _cg_coordinate_domain(spec,name)
        require(not ({c,s}&({parameter}|{table[name] for name in spec['coordinates']})),
                'circle coordinates alias curve or ambient coordinates')
        require(not ({c,s}&set().union(*(value.free_symbols for value in curve))), 'circle variables are not fresh')
        def lift(value):
            result=sp.expand_trig(value).subs({sp.cos(parameter):c,sp.sin(parameter):s})
            require(parameter not in result.free_symbols and not result.has(sp.sin,sp.cos),
                    'incomplete algebraization of the trigonometric parameter')
            return sp.factor(result)
        return [c,s],[c*c+s*s-1],lift
    require(spec.get('periodic') is False,'an ordinary rational parameter domain is required')
    require(all(value.is_rational_function(parameter) for value in curve),'unsupported curve-expression class')
    return [parameter],[],lambda value:sp.factor(value)


def _cg_critical_roots(spec,elimination,variables,relations,derivatives,lift,table,premises):
    keys(elimination,['variables','scales','polynomials','basis','solutions'])
    require(elimination['variables']==[str(v) for v in variables],'wrong critical elimination variables')
    require(len(elimination['scales'])==len(derivatives),'missing critical-equation witness')
    equations=list(relations)
    for record,derivative in zip(elimination['scales'],derivatives):
        keys(record,['numerator','denominator','scale','primitive'])
        actual_num,actual_den=sp.fraction(sp.cancel(lift(derivative)))
        numerator,denominator,scale,primitive=[parse_expr(record[key],table)
                                               for key in ['numerator','denominator','scale','primitive']]
        equal(numerator,actual_num)
        equal(denominator,actual_den)
        equal(numerator,scale*primitive)
        require(_cg_sign(scale,premises) in (-1,1),'a zero parameter factor was discarded')
        require(primitive.free_symbols<=set(variables),'parameter-dependent critical equation is outside the solver')
        sp.Poly(primitive,*variables,domain=sp.QQ)
        if primitive!=0:
            equations.append(primitive)
    _cg_expr_list(elimination['polynomials'],equations,table)
    ideal=sp.groebner(equations,*variables,order='lex',domain=sp.QQ)
    _cg_expr_list(elimination['basis'],[poly.as_expr() for poly in ideal.polys],table)
    if list(ideal)==[1]:
        roots=[]
    else:
        require(ideal.is_zero_dimensional,'unresolved nonisolated critical set')
        complete=sp.solve_poly_system([poly.as_expr() for poly in ideal.polys],*variables,strict=True) or []
        roots=[]
        for root in complete:
            if any(value.is_real is False for value in root):
                continue
            require(all(value.is_real is True for value in root),'unresolved algebraic root reality')
            if len(variables)==1:
                lower,upper=spec['parameter_domain']
                lo_sign=1 if lower is None else _cg_sign(root[0]-parse_expr(lower,table),[])
                hi_sign=1 if upper is None else _cg_sign(parse_expr(upper,table)-root[0],[])
                require(lo_sign is not None and hi_sign is not None,'undecided parameter-domain membership')
                if lo_sign<0 or hi_sign<0:
                    continue
            roots.append(root)
        roots.sort(key=lambda root:tuple(sp.default_sort_key(value) for value in root))
    require(len(elimination['solutions'])==len(roots),'incomplete real stationary set')
    for supplied,root in zip(elimination['solutions'],roots):
        _cg_expr_list(supplied,list(root),table)
    return roots


def check_curve(spec,w):
    _cg_schema(spec,'curve')
    queries=spec.get('query',[])
    require(isinstance(queries,list) and all(isinstance(query,str) and query in
            {'curvature','normal_envelope','singularities','curvature_extrema'} for query in queries),
            'unimplemented curve query')
    keys(w,['rule','orientation','velocity','acceleration','speed_squared','determinant',
            'phi','phi_t','phi_tt','phi_ttt','center','center_derivative','curvature','curvature_derivative',
            'curvature_second_derivative','critical_mode','elimination','singularities',
            'ordinary_cusp_count','curvature_range','audit'])
    require(spec['kind']=='curve' and w['rule']=='regular_normal_envelope','wrong mathematical rule')
    table=symbol_table(spec)
    parameter=table[spec['parameter']]
    require(len(spec['curve'])==2 and len(spec['coordinates'])==2,'not a plane-curve specification')
    coordinates=[table[name] for name in spec['coordinates']]
    for name in [spec['parameter']]+spec['coordinates']:
        _cg_coordinate_domain(spec,name)
    require(len(set([parameter]+coordinates))==3,'non-distinct parameter and ambient coordinates')
    curve=[parse_expr(value,table) for value in spec['curve']]
    require(all(symbol.is_real is True for value in curve for symbol in value.free_symbols),
            'plane curve uses non-real parameters')
    require(not (set(coordinates)&set().union(*(value.free_symbols for value in curve))),
            'raw curve depends on ambient query coordinates')
    premises=_cg_premises(spec,table,[parameter]+coordinates)
    for value in curve:
        require(_cg_sign(sp.denom(sp.together(value)),premises) in (-1,1), 'raw-curve denominator may vanish')
    velocity=[clean(sp.diff(value,parameter)) for value in curve]
    acceleration=[clean(sp.diff(value,parameter)) for value in velocity]
    speed=clean(sum(value**2 for value in velocity))
    determinant=clean(velocity[0]*acceleration[1]-velocity[1]*acceleration[0])
    orientation=_cg_sign(determinant,premises)
    require(orientation in (-1,1) and type(w['orientation']) is int and w['orientation']==orientation,
            'nonzero signed curvature has not been proved globally')
    _cg_expr_list(w['velocity'],velocity,table)
    _cg_expr_list(w['acceleration'],acceleration,table)
    equal(parse_expr(w['speed_squared'],table),speed)
    equal(parse_expr(w['determinant'],table),determinant)
    phi=sum((coordinates[i]-curve[i])*velocity[i] for i in range(2))
    phi_t=sp.diff(phi,parameter)
    phi_tt=sp.diff(phi,parameter,2)
    phi_ttt=sp.diff(phi,parameter,3)
    for name,value in [('phi',phi),('phi_t',phi_t),('phi_tt',phi_tt),('phi_ttt',phi_ttt)]:
        equal(parse_expr(w[name],table),value)
    # Cramer's rule independently eliminates the two ambient coordinates
    # from Phi=Phi_t=0. det[v;a]!=0 proves existence AND uniqueness.
    rhs0=sum(curve[i]*velocity[i] for i in range(2))
    rhs1=speed+sum(curve[i]*acceleration[i] for i in range(2))
    center=[clean((rhs0*acceleration[1]-velocity[1]*rhs1)/determinant),
            clean((velocity[0]*rhs1-rhs0*acceleration[0])/determinant)]
    _cg_expr_list(w['center'],center,table)
    normal_subs=dict(zip(coordinates,center))
    equal(phi.subs(normal_subs),sp.Integer(0))
    equal(phi_t.subs(normal_subs),sp.Integer(0))
    curvature=clean(orientation*determinant/speed**sp.Rational(3,2))
    curvature_first=clean(sp.diff(curvature,parameter))
    curvature_second=clean(sp.diff(curvature,parameter,2))
    for name,value in [('curvature',curvature),('curvature_derivative',curvature_first),
                       ('curvature_second_derivative',curvature_second)]:
        equal(parse_expr(w[name],table),value)
    first=[clean(sp.diff(value,parameter)) for value in center]
    second=[clean(sp.diff(value,parameter,2)) for value in center]
    third=[clean(sp.diff(value,parameter,3)) for value in center]
    _cg_expr_list(w['center_derivative'],first,table)
    normal=[-velocity[1],velocity[0]]
    for i in range(2):
        equal(first[i]+orientation*curvature_first*normal[i]/(curvature**2*sp.sqrt(speed)),sp.Integer(0))
    variables,relations,lift=_cg_curve_lift(spec,table,parameter,curve)
    require(all(not (value.free_symbols&set(variables)) for value in premises),
            'a parameter inequality restricts the algebraic circle')
    require(isinstance(w['singularities'],list),'invalid singularity list')
    if all(value==0 for value in first):
        require(w['critical_mode']=='all' and w['elimination'] is None and w['singularities']==[],
                'a constant envelope is not a finite set of ordinary cusps')
        equal(curvature_first,sp.Integer(0))
        expected_range=[curvature,curvature] if spec.get('periodic') else None
    else:
        require(w['critical_mode']=='finite','stationary set was not classified')
        roots=_cg_critical_roots(spec,w['elimination'],variables,relations,first,lift,table,premises)
        require(len(w['singularities'])==len(roots),'missing stationary parameter or added singularity')
        curvature_values=[]
        for item,root in zip(w['singularities'],roots):
            keys(item,['parameter_point','point','second','third','jet_determinant','kind',
                       'curvature','curvature_second','extremum'])
            keys(item['parameter_point'],[str(variable) for variable in variables])
            assignment=dict(zip(variables,root))
            ev=lambda value:clean(lift(value).subs(assignment))
            for variable,value in assignment.items():
                equal(parse_expr(item['parameter_point'][str(variable)],table),value)
            _cg_expr_list(item['point'],[ev(value) for value in center],table)
            _cg_expr_list(item['second'],[ev(value) for value in second],table)
            _cg_expr_list(item['third'],[ev(value) for value in third],table)
            for value in first:
                equal(ev(value),sp.Integer(0))
            equal(ev(curvature_first),sp.Integer(0))
            equal(ev(phi_tt.subs(normal_subs)),sp.Integer(0))
            jet=clean(ev(second[0])*ev(third[1])-ev(second[1])*ev(third[0]))
            equal(parse_expr(item['jet_determinant'],table),jet)
            jet_sign=_cg_sign(jet,premises)
            require(jet_sign is not None,'unproved jet nondegeneracy stratum')
            boundary=len(variables)==1 and any(endpoint is not None and clean(root[0]-parse_expr(endpoint,table))==0
                                               for endpoint in spec['parameter_domain'])
            expected_kind='boundary_stationary' if boundary else 'ordinary_cusp' if jet_sign else 'degenerate'
            require(item['kind']==expected_kind,'wrong stationary-parameter singularity type')
            if expected_kind=='ordinary_cusp':
                require(_cg_sign(ev(phi_ttt.subs(normal_subs)),premises) in (-1,1),
                        'ordinary envelope cusp has no nonzero third partial derivative')
            curvature_value=ev(curvature)
            second_value=ev(curvature_second)
            equal(parse_expr(item['curvature'],table),curvature_value)
            equal(parse_expr(item['curvature_second'],table),second_value)
            second_sign=_cg_sign(second_value,premises)
            require(second_sign is not None,'unclassified curvature critical point')
            require(item['extremum']=={-1:'maximum',0:'degenerate',1:'minimum'}[second_sign],
                    'wrong curvature-extremum classification')
            curvature_values.append(curvature_value)
        expected_range=None
        if spec.get('periodic'):
            require(curvature_values,'nonconstant periodic curvature lacks extrema')
            minimum=maximum=curvature_values[0]
            for value in curvature_values[1:]:
                low_sign,high_sign=_cg_sign(value-minimum,premises),_cg_sign(value-maximum,premises)
                require(low_sign is not None and high_sign is not None,'curvature range ordering is unproved')
                if low_sign<0:minimum=value
                if high_sign>0:maximum=value
            expected_range=[minimum,maximum]
    if expected_range is None:
        require(w['curvature_range'] is None,'unsupported global curvature-range claim')
    else:
        _cg_expr_list(w['curvature_range'],expected_range,table)
    ordinary=[item for item in w['singularities'] if item['kind']=='ordinary_cusp']
    require(type(w['ordinary_cusp_count']) is int and w['ordinary_cusp_count']==len(ordinary),'wrong ordinary-cusp count')
    for i,item in enumerate(ordinary):
        for other in ordinary[:i]:
            require(any(_cg_sign(parse_expr(a,table)-parse_expr(b,table),premises) in (-1,1)
                        for a,b in zip(item['point'],other['point'])), 'ordinary-cusp image distinctness is unproved')
    subs=_cg_substitutions(spec,table,premises)
    require(parameter in subs,'missing curve audit parameter')
    for endpoint,direction in zip(spec['parameter_domain'],[1,-1]):
        if endpoint is not None:
            require(_cg_sign(direction*(subs[parameter]-parse_expr(endpoint,table)),[]) in (0,1),
                    'curve audit is outside the parameter domain')
    _cg_audit(spec,w['audit'],curvature,subs,table)
    return {'claims':['globally regular curve with nonzero curvature', 'exact and complete normal-line envelope',
                      'complete stationary-parameter classification and ordinary-cusp jets',
                      'curvature extrema and constant-envelope degeneracy', 'exact rational curvature audit'], 'data':w}



# Binary probability certificates: independently reconstructed from raw p[8].
from itertools import combinations as _dc_combinations, product as _dc_product


def _dc_corners(box):
    names = sorted(box)
    endpoints = [tuple(sorted(set(box[name]))) for name in names]
    return [dict(zip(names, point)) for point in _dc_product(*endpoints)]


def _dc_round(pair):
    lower, upper = pair
    if lower == upper:
        return [str(lower), str(upper)]
    denominator = 1000000000000
    a = lower * denominator
    b = upper * denominator
    floor_value = a.numerator // a.denominator
    ceiling_value = -((-b.numerator) // b.denominator)
    return [str(Fraction(floor_value, denominator)), str(Fraction(ceiling_value, denominator))]


def check_distribution(spec, w):
    keys(spec, ['kind', 'symbols', 'p', 'parameter_bounds', 'queries'], ['id', 'title', 'description'])
    require(spec['kind'] == 'distribution', 'distribution kind mismatch')
    keys(w, ['rule', 'atom_order', 'atoms', 'parameter_bounds', 'atom_box_ranges', 'marginals',
             'projection_matrix', 'marginal_kernel', 'fiber', 'markov', 'independent_atoms',
             'independent_atom_ranges', 'entropy'])
    require(w['rule'] == 'binary-marginal-fiber-entropy', 'unknown distribution inference rule')
    table = symbol_table(spec)
    names = sorted(table)
    require(1 <= len(names) <= 6, 'unsupported number of continuous distribution parameters')
    variables = [table[name] for name in names]
    states = tuple(_dc_product((0, 1), repeat=3))
    require(w['atom_order'] == [''.join(str(bit) for bit in state) for state in states], 'atom order mismatch')
    require(isinstance(spec['p'], list) and len(spec['p']) == 8, 'eight atom expressions are required')
    p = [sp.expand(parse_expr(value, table)) for value in spec['p']]

    def number(value):
        expression = parse_expr(value, table)
        require(expression.is_Rational, 'a distribution audit coordinate is not rational')
        return expression

    def expr_list(actual, expected, label):
        require(isinstance(actual, list) and len(actual) == len(expected), label + ' has an incorrect length')
        for supplied, target in zip(actual, expected):
            equal(parse_expr(supplied, table), target)

    def at(expression, point):
        return sp.expand(expression.subs({table[name]: value for name, value in point.items()}))

    def ranges(expressions, box):
        corners = _dc_corners(box)
        result = []
        for expression in expressions:
            values = [at(expression, point) for point in corners]
            require(all(value.is_Rational for value in values), 'a distribution vertex value is not rational')
            result.append((min(values), max(values)))
        return result

    def encoded_ranges(values):
        return [[str(lower), str(upper)] for lower, upper in values]

    expr_list(w['atoms'], p, 'atom witness')
    equal(sum(p), sp.Integer(1))
    keys(spec['parameter_bounds'], names)
    box = {}
    for name in names:
        endpoints = spec['parameter_bounds'][name]
        require(isinstance(endpoints, list) and len(endpoints) == 2, 'invalid parameter interval')
        lower, upper = [number(value) for value in endpoints]
        require(lower < upper, 'main parameter intervals need positive width')
        box[name] = (lower, upper)
        attributes = spec['symbols'][name]
        require(not attributes.get('positive') or lower > 0, 'positive assumption is false on the parameter box')
        require(not attributes.get('nonnegative') or lower >= 0, 'nonnegative assumption is false on the parameter box')
        require(not attributes.get('negative') or upper < 0, 'negative assumption is false on the parameter box')
        require(not attributes.get('nonzero') or not lower <= 0 <= upper, 'nonzero assumption is false on the parameter box')
        require(not attributes.get('integer'), 'integer assumption is incompatible with a continuous interval')
        for attribute, all_false in [('positive', upper <= 0), ('nonnegative', upper < 0),
                                     ('negative', lower >= 0), ('nonzero', lower == upper == 0),
                                     ('integer', sp.ceiling(lower) > sp.floor(upper))]:
            require(attributes.get(attribute) is not False or bool(all_false),
                    'a false-valued parameter assumption contradicts the complete rational box')
    require(w['parameter_bounds'] == {name: [str(x) for x in box[name]] for name in names}, 'parameter box mismatch')
    for atom in p:
        try:
            polynomial = sp.Poly(atom, *variables, domain=sp.QQ)
        except (sp.PolynomialError, sp.CoercionFailed) as exc:
            raise ValueError('the distribution atom is not a rational polynomial') from exc
        require(all(polynomial.degree(variable) <= 1 for variable in variables), 'separate affinity is not valid')
    atom_ranges = ranges(p, box)
    require(w['atom_box_ranges'] == encoded_ranges(atom_ranges), 'incorrect complete atom ranges')
    require(all(lower >= 0 and upper <= 1 for lower, upper in atom_ranges), 'the box does not lie in the simplex')
    middle = {name: (box[name][0] + box[name][1]) / 2 for name in names}
    require(all(at(atom, middle) > 0 for atom in p), 'an atom lacks a positive relative interior')

    marginal_sets = [(axis,) for axis in range(3)] + list(_dc_combinations(range(3), 2))
    marginals = {}
    for axes in marginal_sets:
        values = []
        for outcome in _dc_product((0, 1), repeat=len(axes)):
            indices = [index for index, state in enumerate(states)
                       if all(state[axis] == bit for axis, bit in zip(axes, outcome))]
            values.append(sp.expand(sum(p[index] for index in indices)))
        marginals[''.join(str(axis) for axis in axes)] = values
    keys(w['marginals'], marginals.keys())
    for name, values in marginals.items():
        expr_list(w['marginals'][name], values, 'marginal ' + name)
    projection = [[int(all(state[axis] == bit for axis, bit in zip(axes, outcome))) for state in states]
                  for axes in _dc_combinations(range(3), 2) for outcome in _dc_product((0, 1), repeat=2)]
    require(w['projection_matrix'] == projection, 'projection incidence matrix is not derived from the binary states')
    require(all(type(value) is int for row in w['projection_matrix'] for value in row), 'projection weights must be integers')
    matrix = sp.Matrix(projection)
    null_vectors = matrix.nullspace()
    require(matrix.rank() == 7 and len(null_vectors) == 1, 'pairwise-marginal rank or nullity is incorrect')
    direction = null_vectors[0] / null_vectors[0][0]
    require(all(value in (-1, 1) for value in direction), 'unsupported null direction')
    expr_list(w['marginal_kernel'], list(direction), 'marginal kernel')
    derivatives = {name: [sp.diff(atom, table[name]) for atom in p] for name in names}
    for name in names:
        require(all(clean(sp.diff(first, table[name])) == 0 for first in derivatives[name]),
                'the atom entropy curvature premise is false')
    candidates = []
    for name in names:
        first = derivatives[name]
        if any(value != 0 for value in first) and all(value.is_Rational for value in first):
            if all(clean(sp.diff(value, table[name])) == 0
                   for axes in ('01', '02', '12') for value in marginals[axes]):
                candidates.append(name)
    require(len(candidates) == 1, 'unique invariant fiber coordinate was not established')
    coordinate = candidates[0]
    variable = table[coordinate]
    speed_vector = derivatives[coordinate]
    scale = speed_vector[0]
    require(scale != 0, 'the affine fiber has zero speed')
    for actual, expected in zip(speed_vector, direction):
        equal(actual, scale * expected)
    keys(w['fiber'], ['parameter', 'velocity', 'scale', 'feasible_lower', 'feasible_upper', 'independent_value'])
    require(w['fiber']['parameter'] == coordinate, 'fiber coordinate was not derived from fixed marginals')
    expr_list(w['fiber']['velocity'], speed_vector, 'fiber velocity')
    equal(parse_expr(w['fiber']['scale'], table), scale)
    offsets = [atom.subs(variable, 0) for atom in p]
    lower_bounds = [-offset / speed for offset, speed in zip(offsets, speed_vector) if speed > 0]
    upper_bounds = [-offset / speed for offset, speed in zip(offsets, speed_vector) if speed < 0]
    require(lower_bounds and upper_bounds, 'fiber is not bounded by nonnegativity')
    equal(parse_expr(w['fiber']['feasible_lower'], table), sp.Max(*lower_bounds))
    equal(parse_expr(w['fiber']['feasible_upper'], table), sp.Min(*upper_bounds))

    require(isinstance(w['markov'], list) and len(w['markov']) == 3, 'one conditional independence locus per conditioning axis is required')
    roots = []
    ideal_variables = [variable] + [other for other in variables if other != variable]
    for condition, record in enumerate(w['markov']):
        keys(record, ['conditioning_axis', 'residuals', 'basis', 'root', 'in_parameter_domain'])
        require(type(record['conditioning_axis']) is int and record['conditioning_axis'] == condition, 'conditioning axis mismatch')
        free_axes = [axis for axis in range(3) if axis != condition]
        residuals = []
        for index, state in enumerate(states):
            mass = sum(p[j] for j, candidate in enumerate(states) if candidate[condition] == state[condition])
            first = sum(p[j] for j, candidate in enumerate(states)
                        if candidate[condition] == state[condition] and candidate[free_axes[0]] == state[free_axes[0]])
            second = sum(p[j] for j, candidate in enumerate(states)
                         if candidate[condition] == state[condition] and candidate[free_axes[1]] == state[free_axes[1]])
            residuals.append(sp.expand(p[index] * mass - first * second))
        expr_list(record['residuals'], residuals, 'conditional independence residuals')
        ideal = sp.groebner(residuals, *ideal_variables, order='lex', domain=sp.QQ)
        basis = [polynomial.as_expr() for polynomial in ideal.polys]
        expr_list(record['basis'], basis, 'complete conditional independence ideal')
        require(len(basis) == 1, 'conditional independence ideal is not principal linear')
        polynomial = sp.Poly(basis[0], variable)
        require(polynomial.degree() == 1 and all(value.is_Rational for value in polynomial.all_coeffs()),
                'conditional independence root is not a constant rational')
        root = -polynomial.nth(0) / polynomial.nth(1)
        equal(parse_expr(record['root'], table), root)
        require(type(record['in_parameter_domain']) is bool and record['in_parameter_domain'] ==
                bool(box[coordinate][0] <= root <= box[coordinate][1]), 'ideal-root feasibility was not checked')
        roots.append(root)
    require(len(set(roots)) == 1, 'conditional independence roots disagree')
    independent_value = roots[0]
    equal(parse_expr(w['fiber']['independent_value'], table), independent_value)
    q = [sp.expand(atom.subs(variable, independent_value)) for atom in p]
    expr_list(w['independent_atoms'], q, 'independent atom formulas')
    singles = [marginals[str(axis)] for axis in range(3)]
    for index, state in enumerate(states):
        equal(q[index], sp.prod(singles[axis][state[axis]] for axis in range(3)))
    for axes in _dc_combinations(range(3), 2):
        values = marginals[''.join(str(axis) for axis in axes)]
        for value, outcome in zip(values, _dc_product((0, 1), repeat=2)):
            equal(value, sp.prod(singles[axis][bit] for axis, bit in zip(axes, outcome)))
    q_ranges = ranges(q, box)
    require(w['independent_atom_ranges'] == encoded_ranges(q_ranges), 'independent atom range mismatch')
    require(all(lower > 0 for lower, upper in q_ranges), 'reference distribution has a zero atom')

    entropy = w['entropy']
    keys(entropy, ['zero_convention', 'log_base', 'stationarity_polynomial', 'stationarity_constant',
                  'stationarity_constant_interval', 'entropy_curvature_squares', 'interaction_curvature_squares',
                  'global', 'points', 'boxes'])
    require(entropy['zero_convention'] == '0 log 0 = 0' and entropy['log_base'] == '2', 'entropy convention mismatch')
    positive_product = sp.prod(atom for atom, speed in zip(p, speed_vector) if speed > 0)
    negative_product = sp.prod(atom for atom, speed in zip(p, speed_vector) if speed < 0)
    stationary = positive_product - negative_product
    equal(parse_expr(entropy['stationarity_polynomial'], table), stationary)
    constant = sp.prod(value for marginal in singles for value in marginal)
    equal(parse_expr(entropy['stationarity_constant'], table), constant)
    factorization = abs(scale) * (variable - independent_value) * (
        scale**2 * (variable - independent_value)**2 + constant)
    equal(stationary, factorization)
    constant_bounds = rational_interval(constant, {name: [str(value) for value in box[name]] for name in names})
    require(constant_bounds[0] > 0, 'entropy critical factor is not strictly positive')
    require(entropy['stationarity_constant_interval'] == [str(value) for value in constant_bounds],
            'entropy critical-factor interval mismatch')
    keys(entropy['entropy_curvature_squares'], names)
    keys(entropy['interaction_curvature_squares'], names)
    for name in names:
        expr_list(entropy['entropy_curvature_squares'][name], derivatives[name], 'entropy curvature numerators')
        reference_first = [sp.diff(atom, table[name]) for atom in q]
        require(all(clean(sp.diff(value, table[name])) == 0 for value in reference_first),
                'relative entropy reference is not separately affine')
        differences = [first * base - atom * base_first for first, base, atom, base_first in
                       zip(derivatives[name], q, p, reference_first)]
        expr_list(entropy['interaction_curvature_squares'][name], differences, 'interaction curvature numerators')
    # For each coordinate s, the checked affine premises imply
    # H_ss = -sum(p_s^2/p)/log(2), and
    # I_ss = -sum((p_s*q-p*q_s)^2/(p*q^2))/log(2).
    # Interior p,q positivity establishes the signs. Continuity with 0 log 0=0
    # extends separate concavity to every closed face of the parameter box.
    # The checked product q and equal marginals establish I=-D(p||q)/log(2).

    interval_cache = {}

    def enclose(expression):
        cache_key = sp.sstr(expression)
        if cache_key not in interval_cache:
            interval_cache[cache_key] = _dc_round(rational_interval(expression))
        return interval_cache[cache_key]

    def h(values):
        return -sum((value * sp.expand_log(sp.log(value)) / sp.log(2)
                     for value in values if value != 0), sp.Integer(0))

    def i_value(values, reference):
        return -sum((value * sp.expand_log(sp.log(value / base)) / sp.log(2)
                     for value, base in zip(values, reference) if value != 0), sp.Integer(0))

    def check_point(record, point):
        keys(record, ['at', 'probabilities', 'H_expression', 'H_interval', 'I_expression', 'I_interval'])
        require(record['at'] == {name: str(point[name]) for name in names}, 'audit point mismatch')
        values = [at(atom, point) for atom in p]
        reference = [at(atom, point) for atom in q]
        require(all(value.is_Rational and value >= 0 for value in values), 'entropy point is infeasible')
        require(all(value > 0 for value in reference), 'entropy reference is not positive')
        require(record['probabilities'] == [str(value) for value in values], 'audit atom masses mismatch')
        entropy_value = h(values)
        interaction_value = i_value(values, reference)
        equal(parse_expr(record['H_expression'], table), entropy_value)
        equal(parse_expr(record['I_expression'], table), interaction_value)
        h_interval = enclose(entropy_value)
        i_interval = enclose(interaction_value)
        require(record['H_interval'] == h_interval, 'uncertified entropy point interval')
        require(record['I_interval'] == i_interval, 'uncertified interaction point interval')
        return h_interval, i_interval

    def upper_expected(point):
        values = [at(atom, point) for atom in p]
        reference = [at(atom, point) for atom in q]
        actual_point = {name: str(point[name]) for name in names}
        return (h(values), i_value(values, reference), actual_point)

    def check_upper(record, expression, attainment):
        keys(record, ['expression', 'interval', 'attainment'])
        equal(parse_expr(record['expression'], table), expression)
        require(record['interval'] == enclose(expression), 'incorrect entropy upper interval')
        require(record['attainment'] == attainment, 'upper bound attainment witness is incorrect')

    def check_box(record, bounds):
        keys(record, ['box', 'method', 'vertices', 'singleton_ranges', 'singleton_entropy_targets',
                      'H_min_interval', 'I_min_interval', 'H_upper', 'I_upper', 'H_range', 'I_range'])
        require(record['box'] == {name: [str(value) for value in bounds[name]] for name in names}, 'entropy subbox mismatch')
        corners = _dc_corners(bounds)
        require(isinstance(record['vertices'], list) and len(record['vertices']) == len(corners),
                'separate concavity requires every box vertex')
        certified_values = [check_point(item, point) for item, point in zip(record['vertices'], corners)]
        h_min = [str(min(Fraction(pair[0][end]) for pair in certified_values)) for end in (0, 1)]
        i_min = [str(min(Fraction(pair[1][end]) for pair in certified_values)) for end in (0, 1)]
        require(record['H_min_interval'] == h_min, 'entropy minimum does not use all vertices')
        require(record['I_min_interval'] == i_min, 'interaction minimum does not use all vertices')
        single_ranges = ranges([singles[axis][1] for axis in range(3)], bounds)
        require(record['singleton_ranges'] == encoded_ranges(single_ranges), 'singleton range mismatch')
        targets = [max(lower, min(sp.Rational(1, 2), upper)) for lower, upper in single_ranges]
        require(record['singleton_entropy_targets'] == [str(value) for value in targets], 'binary-entropy maxima mismatch')
        changing_biases = [name for name in names if name != coordinate and bounds[name][0] != bounds[name][1]]
        if not changing_biases:
            require(record['method'] == 'fiber-monotonicity', 'missing fiber monotonicity argument')
            point = {name: pair[0] for name, pair in bounds.items()}
            point[coordinate] = max(bounds[coordinate][0], min(independent_value, bounds[coordinate][1]))
            h_max, i_max, attainment = upper_expected(point)
            check_upper(record['H_upper'], h_max, attainment)
            check_upper(record['I_upper'], i_max, attainment)
        else:
            require(record['method'] == 'separate-concavity', 'missing separate concavity argument')
            h_max = sum((h([value, 1 - value]) for value in targets), sp.Integer(0))
            h_attainment = None
            i_attainment = None
            if bounds[coordinate][0] <= independent_value <= bounds[coordinate][1]:
                independent_box = dict(bounds)
                independent_box[coordinate] = (independent_value, independent_value)
                for point in _dc_corners(independent_box):
                    if all(at(singles[axis][1], point) == targets[axis] for axis in range(3)):
                        h_attainment = {name: str(point[name]) for name in names}
                        break
                point = {name: (pair[0] + pair[1]) / 2 for name, pair in bounds.items()}
                point[coordinate] = independent_value
                i_attainment = {name: str(point[name]) for name in names}
            check_upper(record['H_upper'], h_max, h_attainment)
            check_upper(record['I_upper'], sp.Integer(0), i_attainment)
        require(record['H_range'] == [h_min[0], record['H_upper']['interval'][1]], 'whole-box entropy range mismatch')
        require(record['I_range'] == [i_min[0], record['I_upper']['interval'][1]], 'whole-box interaction range mismatch')

    queries = spec['queries']
    keys(queries, ['entropy_points', 'entropy_boxes'])
    require(isinstance(queries['entropy_points'], list) and isinstance(queries['entropy_boxes'], list), 'entropy queries must be lists')
    require(len(queries['entropy_points']) <= 128 and len(queries['entropy_boxes']) <= 32, 'entropy query budget exceeded')
    require(isinstance(entropy['points'], list) and len(entropy['points']) == len(queries['entropy_points']), 'entropy point query was erased')
    require(isinstance(entropy['boxes'], list) and len(entropy['boxes']) == len(queries['entropy_boxes']), 'entropy subbox query was erased')
    for record, query in zip(entropy['points'], queries['entropy_points']):
        keys(query, names)
        point = {name: number(query[name]) for name in names}
        require(all(box[name][0] <= point[name] <= box[name][1] for name in names), 'entropy audit point leaves domain')
        check_point(record, point)
    for record, query in zip(entropy['boxes'], queries['entropy_boxes']):
        keys(query, names)
        bounds = {}
        for name in names:
            endpoints = query[name]
            require(isinstance(endpoints, list) and len(endpoints) == 2, 'invalid entropy subinterval')
            lower, upper = [number(value) for value in endpoints]
            require(box[name][0] <= lower <= upper <= box[name][1], 'entropy subbox leaves domain')
            bounds[name] = (lower, upper)
        check_box(record, bounds)
    check_box(entropy['global'], box)
    return {'claims': ['complete nonnegative pairwise-marginal fiber',
                       'all conditional-independence intersections with exact domain feasibility',
                       'entropy and interaction-information bounds on the entire parameter box',
                       'strict fiber entropy maximum at the independent reference',
                       'nonnegative linked marginal projections'],
            'data': {'fiber': w['fiber'],
                     'pairwise_marginals': {name: w['marginals'][name] for name in ('01', '02', '12')},
                     'entropy_bits': entropy['global']['H_range'],
                     'interaction_information_bits': entropy['global']['I_range'],
                     'zero_convention': entropy['zero_convention'],
                     'point_audits': len(entropy['points']), 'box_audits': len(entropy['boxes']),
                     'scope': 'every point in the declared rational parameter box'}}


CHECKERS={'flow':check_flow,'convex':check_convex,'curve':check_curve,'distribution':check_distribution}


def verify(spec,certificate):
    keys(certificate,['schema','input_sha256','status','witness','trace'])
    require(certificate['schema']=='q60-certificate-v1','unknown certificate schema')
    require(certificate['input_sha256']==digest(spec),'raw input digest mismatch')
    require(certificate['status']=='certified','no accepted witness for this input')
    require(spec.get('kind') in CHECKERS,'unsupported mathematical input type')
    check_raw_domains(spec)
    operations=check_trace(spec,certificate['trace'])
    summary=CHECKERS[spec['kind']](spec,certificate['witness'])
    keys(summary,['claims','data'])
    require(isinstance(summary['claims'],list) and summary['claims'],'no checked mathematical conclusions')
    return {'schema':'q60-verdict-v1','status':'Certified','input_sha256':digest(spec),
            'certificate_sha256':digest(certificate),'kind':spec['kind'],
            'operations':operations,'claims':summary['claims'],'data':summary['data']}


def main():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input');parser.add_argument('certificate');parser.add_argument('--out')
    args=parser.parse_args()
    try:
        spec,certificate=load_json(args.input),load_json(args.certificate)
        result=verify(spec,certificate)
        code=0
    except Exception as exc:
        result={'schema':'q60-verdict-v1','status':'Uncertified diagnostic','error':str(exc),'error_type':type(exc).__name__}
        code=1
    text=json.dumps(result,indent=2,sort_keys=True)
    if args.out:Path(args.out).write_text(text+'\n')
    print(json.dumps({'status':result['status'],'claims':len(result.get('claims',[])),
                      **({'error':result['error']} if 'error' in result else {})},sort_keys=True))
    return code


if __name__=='__main__':sys.exit(main())
