#!/usr/bin/env python3
"""Standalone exact checker for cg/1; its only nonstdlib dependency is SymPy.

No generator, plotting module, numerical solver, eval, or string sympify is used.
Acceptance establishes the explicitly returned obligations, including conditional
parameter partitions; it does not assert every requested inequality is true.
"""
from __future__ import annotations

import ast
import hashlib
import itertools
import json
import keyword
import re
import sys

import sympy as S


from fractions import Fraction as _AF
from functools import lru_cache as _acache
import sympy as _AS


def _an(condition,message):
    if not condition:raise ValueError('analytic certificate: '+message)


def _ak(value,required,optional=()):
    _an(isinstance(value,dict),'expected record')
    _an(set(required)<=set(value)<=set(required)|set(optional),'wrong fields')


def _aeq(a,b):
    return _AS.cancel(_AS.expand(a-b))==0 or _AS.simplify(a-b)==0


def _acontinuous_interior(expression):
    replacements={node:node.args[0]*_AS.log(node.args[0]) for node in
                  _AS.preorder_traversal(expression)
                  if getattr(node.func,'__name__','') in ('XLogX','xlogx')}
    return expression.xreplace(replacements)


@_acache(maxsize=8192)
def _aln(x):
    x=_AF(x);_an(x>0,'logarithm domain')
    exponent=0
    while x>=2:x/=2;exponent+=1
    while x<1:x*=2;exponent-=1
    def part(y):
        r=(y-1)/(y+1)
        a=sum((_AF(2)*r**(2*j+1)/(2*j+1) for j in range(40)),_AF(0))
        return a,a+_AF(2)*r**81/(_AF(81)*(1-r*r))
    lo,hi=part(x);a,b=part(_AF(2))
    return (lo+exponent*a,hi+exponent*b) if exponent>=0 else (lo+exponent*b,hi+exponent*a)


def _amul(x,y):
    products=[a*b for a in x for b in y]
    return min(products),max(products)


def _aval(expression):
    if expression.is_Rational:
        a=_AF(int(expression.p),int(expression.q));return a,a
    if expression.func is _AS.Add:
        pieces=[_aval(v) for v in expression.args]
        return sum((v[0] for v in pieces),_AF(0)),sum((v[1] for v in pieces),_AF(0))
    if expression.func is _AS.Mul:
        ans=(_AF(1),_AF(1))
        for v in expression.args:ans=_amul(ans,_aval(v))
        return ans
    if expression.func is _AS.Pow and expression.exp.is_Integer:
        n=int(expression.exp);ans=(_AF(1),_AF(1));base=_aval(expression.base)
        if n<0:
            _an(not(base[0]<=0<=base[1]),'interval denominator crosses zero')
            base=1/base[1],1/base[0];n=-n
        for _ in range(n):ans=_amul(ans,base)
        return ans
    if expression.func is _AS.log:
        a=expression.args[0];_an(a.is_Rational,'logarithm argument is not a positive rational')
        return _aln(_AF(int(a.p),int(a.q)))
    if getattr(expression.func,'__name__','') in ('XLogX','xlogx'):
        a=expression.args[0];_an(a.is_Rational,'closed entropy argument expected')
        if a==0:return _AF(0),_AF(0)
        v=_AF(int(a.p),int(a.q));return _amul((v,v),_aln(v))
    raise ValueError('analytic certificate: unsupported closed expression')


def _asign_chart(record,polynomial,variables,parse):
    _ak(record,{'variables','degree','polynomial','coefficients'})
    _an(record['variables']==[str(x) for x in variables],'chart variable mismatch')
    poly=_AS.Poly(polynomial,*variables)
    degree=max(0,poly.total_degree())
    _an(type(record['degree']) is int and record['degree']==degree,'homogenization degree mismatch')
    zs=[_AS.Symbol('z'+str(i),real=True) for i in range(len(variables))]
    total=1+sum(zs)
    expected=0
    for powers,coefficient in poly.terms():
        expected+=coefficient*total**(degree-sum(powers))*_AS.prod(z**p for z,p in zip(zs,powers))
    expected=_AS.Poly(_AS.expand(expected),*zs)
    env={str(z):z for z in zs}
    _an(_aeq(parse(record['polynomial'],env),expected.as_expr()),'wrong polynomial chart')
    _an(isinstance(record['coefficients'],list),'coefficient list required')
    supplied={}
    for c in record['coefficients']:
        _ak(c,{'powers','coefficient'})
        powers=c['powers'];_an(isinstance(powers,list) and len(powers)==len(zs)
                             and all(type(p) is int and p>=0 for p in powers),'invalid monomial')
        _an(tuple(powers) not in supplied,'duplicate monomial')
        value=parse(c['coefficient'],{})
        _an(value.is_Rational,'coefficient not rational')
        supplied[tuple(powers)]=value
    _an(supplied==dict(expected.terms()),'wrong coefficient enumeration')
    values=list(supplied.values())
    if all(c>=0 for c in values) and any(c>0 for c in values):return 1
    if all(c<=0 for c in values) and any(c<0 for c in values):return -1
    if all(c==0 for c in values):return 0
    return None


def _adirection(record,expression,variable,variables,parse):
    _ak(record,{'variable','multiple','factors','ratio','numerator','denominator','positive_chart'})
    _an(record['variable']==str(variable),'derivative variable mismatch')
    multiple=record['multiple'];_an(type(multiple) is int and 0<multiple<=10000,'invalid derivative multiplier')
    env={str(v):v for v in variables}
    derivative=_AS.expand(_AS.diff(_acontinuous_interior(expression),variable)*_AS.log(2))
    observed={};constant=derivative
    for term in derivative.atoms(_AS.log):
        coefficient=derivative.coeff(term)
        _an(coefficient.is_Rational,'derivative is outside constant-log-linear rule')
        base=_AS.expand(term.args[0]);observed[base]=observed.get(base,0)+coefficient
        constant-=coefficient*term
    _an(_AS.simplify(constant)==0,'unverified additive derivative term')
    asserted={};prod_num=_AS.S.One;prod_den=_AS.S.One
    for factor in record['factors']:
        _ak(factor,{'base','power'});power=factor['power']
        _an(type(power) is int and power!=0,'invalid logarithm factor power')
        base=_AS.expand(parse(factor['base'],env));poly=_AS.Poly(base,*variables)
        _an(poly.total_degree()<=1,'log argument must be affine on simplex')
        vertex_values=[base.subs(dict.fromkeys(variables,0))]
        for variable_at_one in variables:
            vertex_values.append(base.subs({v:int(v==variable_at_one) for v in variables}))
        _an(all(v.is_Rational and v>=0 for v in vertex_values) and any(v>0 for v in vertex_values),
            'log argument not positive on open simplex')
        asserted[base]=asserted.get(base,0)+_AS.Rational(power,multiple)
        if power>0:prod_num*=base**power
        else:prod_den*=base**(-power)
    observed={b:c for b,c in observed.items() if c};asserted={b:c for b,c in asserted.items() if c}
    _an(observed==asserted,'wrong logarithmic derivative identity')
    numerator=parse(record['numerator'],env);denominator=parse(record['denominator'],env)
    scale_num=_AS.cancel(numerator/prod_num);scale_den=_AS.cancel(denominator/prod_den)
    _an(scale_num.is_Rational and scale_num>0 and scale_num==scale_den,'numerator/denominator lost positive product meaning')
    _an(_aeq(parse(record['ratio'],env),numerator/denominator),'wrong log ratio')
    return _asign_chart(record['positive_chart'],numerator-denominator,variables,parse)


def verify_slice_analytic(record,expression,parameter_names,parse):
    """Verify algebraic derivative signs and isolated entropy roots independently.

    parse(source, extra_names_to_symbols) is the caller's isolated safe parser.
    No display title, sign assertion, or generator code is accepted as evidence.
    """
    _ak(record,{'directions','edges'})
    variables=[_AS.Symbol(n,real=True) for n in parameter_names]
    env=dict(zip(parameter_names,variables))
    _an(isinstance(record['directions'],list) and len(record['directions'])==len(variables),'directional coverage missing')
    direction_results=[]
    for rec,var in zip(record['directions'],variables):
        direction_results.append({'variable':str(var),'sign':_adirection(rec,expression,var,variables,parse)})
    if len(variables)==1:expected_edges=[(variables[0],{})]
    elif len(variables)==2:
        x,y=variables;expected_edges=[(y,{x:_AS.S.Zero}),(x,{y:_AS.S.Zero}),(y,{x:1-y})]
    else:raise ValueError('analytic certificate: at most two slice parameters are supported')
    _an(len(record['edges'])==len(expected_edges),'edge coverage missing')
    edge_results=[]
    for rec,(parameter,mapping) in zip(record['edges'],expected_edges):
        _ak(rec,{'parameter','map','interaction','direction','endpoint_values'}, {'root_bracket','endpoint_intervals'})
        _an(rec['parameter']==str(parameter) and set(rec['map'])=={str(v) for v in mapping},'invalid edge restriction')
        for v,value in mapping.items():_an(_aeq(parse(rec['map'][str(v)],env),value),'wrong edge map')
        restricted=_AS.expand(expression.subs(mapping,simultaneous=True))
        actual=parse(rec['interaction'],env)
        _an(_aeq(actual,restricted),'wrong restricted entropy')
        sign=_adirection(rec['direction'],restricted,parameter,[parameter],parse)
        _an(isinstance(rec['endpoint_values'],list) and len(rec['endpoint_values'])==2,'need both closed edge endpoints')
        endpoints=[]
        for src,x in zip(rec['endpoint_values'],[0,1]):
            value=_AS.expand_log(restricted.subs(parameter,x),force=True)
            _an(_aeq(parse(src,env),value),'wrong continuous endpoint value')
            endpoints.append(_aval(value))
        crosses=(endpoints[0][1]<0<endpoints[1][0]) or (endpoints[1][1]<0<endpoints[0][0])
        result={'parameter':str(parameter),'map':rec['map'],'derivative_sign':sign}
        if sign in (-1,1) and crosses:
            _an('root_bracket' in rec and 'endpoint_intervals' in rec,'unique root lacks a certified bracket')
        if 'root_bracket' in rec or 'endpoint_intervals' in rec:
            _an(sign in (-1,1) and crosses,'root uniqueness hypotheses missing')
            _an(len(rec.get('root_bracket',[]))==2 and len(rec.get('endpoint_intervals',[]))==2,'invalid root certificate')
            left,right=[parse(v,env) for v in rec['root_bracket']]
            _an(left.is_Rational and right.is_Rational and 0<left<right<1,'root bracket must be a proper interior rational interval')
            intervals=[]
            for q,bounds in zip([left,right],rec['endpoint_intervals']):
                value=_AS.expand_log(restricted.subs(parameter,q),force=True);computed=_aval(value)
                _an(isinstance(bounds,list) and len(bounds)==2,'interval endpoints required')
                lo,hi=map(_AF,bounds)
                _an(lo<=computed[0]<=computed[1]<=hi,'claimed logarithm enclosure is too narrow or incorrect')
                intervals.append((lo,hi))
            _an((intervals[0][1]<0<intervals[1][0] if sign==1 else intervals[1][1]<0<intervals[0][0]),'root bracket has no certified sign change')
            result['unique_root_bracket']=rec['root_bracket']
        edge_results.append(result)
    return {'directions':direction_results,'edges':edge_results}


class CheckError(ValueError):
    """The input or certificate does not establish its required obligations."""


def require(condition, message):
    if not condition:
        raise CheckError(message)


def fields(value, required, optional=(), where="record"):
    require(isinstance(value, dict), f"{where}: expected a dictionary")
    require(set(required) <= value.keys(), f"{where}: missing fields {sorted(set(required)-value.keys())}")
    require(value.keys() <= set(required) | set(optional),
            f"{where}: unknown fields {sorted(value.keys()-set(required)-set(optional))}")


def names(value, where, nonempty=False):
    require(isinstance(value, list) and all(isinstance(x, str) for x in value), f"{where}: expected names")
    require(len(set(value)) == len(value), f"{where}: duplicate names")
    require(not nonempty or bool(value), f"{where}: empty name list")
    for name in value:
        require(name.isidentifier() and not keyword.iskeyword(name) and not name.startswith("_")
                and name not in {"sqrt", "log", "sin", "cos", "H", "xlogx"}, f"{where}: invalid name {name!r}")
    return value


def same(a, b):
    try:
        return S.cancel(S.expand(a - b)) == 0 or S.simplify(a - b) == 0
    except (TypeError, ValueError, NotImplementedError):
        return False


class XLogX(S.Function):
    """The continuous extension of x log x at zero, on x >= 0."""
    @classmethod
    def eval(cls, arg):
        if arg == 0 or arg == 1:
            return S.Integer(0)
        if arg.is_Rational and arg > 0:
            return arg * S.log(arg)


class Reader:
    def __init__(self, spec):
        fields(spec, {"schema", "name", "states", "parameters", "domain", "equations", "functionals", "fields", "tasks"},
               {"probability", "points", "slices", "display"}, "spec")
        require(spec["schema"] == "cg/1" and isinstance(spec["name"], str), "spec: unsupported schema or name")
        self.spec = spec
        self.raw_preconditions = []
        self.state_names = names(spec["states"], "states", True)
        self.parameter_names = names(spec["parameters"], "parameters")
        require(not set(self.state_names) & set(self.parameter_names), "states and parameters must be disjoint")
        self.symbols = {n: S.Symbol(n, real=True) for n in self.state_names + self.parameter_names}
        self.states = [self.symbols[n] for n in self.state_names]
        self.parameters = [self.symbols[n] for n in self.parameter_names]
        self.axes = []
        if "probability" in spec:
            fields(spec["probability"], {"axes", "shape", "coordinates"}, where="probability")
            self.axes = names(spec["probability"]["axes"], "probability.axes", True)
            require(len(self.axes) == 3 and spec["probability"]["shape"] == [2, 2, 2],
                    "probability theorem supports exactly three binary axes")
            require(not set(self.axes) & set(self.symbols), "probability axes must differ from scalar names")
        require(isinstance(spec["functionals"], dict), "functionals: expected dictionary")
        names(list(spec["functionals"]), "functionals")
        require(not set(spec["functionals"]) & (set(self.symbols) | set(self.axes)), "functional name collision")
        self.raw_functionals = spec["functionals"]
        self.functionals = {}
        self.expanding = set()
        for n in self.raw_functionals:
            self.functional(n)
        require(isinstance(spec["domain"], list), "domain: expected list")
        self.domain = [self.comparison(x) for x in spec["domain"]]
        require(isinstance(spec["equations"], list), "equations: expected list")
        self.equations = [self.expr(x) for x in spec["equations"]]
        require(isinstance(spec["fields"], dict), "fields: expected dictionary")
        names(list(spec["fields"]), "field names")
        self.vectors = {}
        for n, vector in spec["fields"].items():
            require(isinstance(vector, dict) and set(vector) == set(self.state_names), f"field {n}: state keys differ")
            self.vectors[n] = [self.expr(vector[s]) for s in self.state_names]
        require(isinstance(spec["tasks"], list) and spec["tasks"], "tasks: nonempty task coverage is required")
        for task in spec["tasks"]:
            require(isinstance(task, dict) and isinstance(task.get("kind"), str), "invalid task")
            if task["kind"] == "inequality":
                fields(task, {"kind", "lhs", "rhs", "relation"}, {"variables"}, "inequality task")
                require(task["relation"] in {"<=", ">="}, "inequality relation must be <= or >=")
                self.expr(task["lhs"]); self.expr(task["rhs"])
                if "variables" in task:
                    require(isinstance(task["variables"], list) and len(task["variables"]) == 2
                            and len(set(task["variables"])) == 2
                            and set(task["variables"]) <= set(self.state_names), "invalid inequality variables")
            elif task["kind"] == "obstruction":
                fields(task, {"kind", "substrate", "axes"}, where="obstruction task")
                require(task["substrate"] == "nonnegative_union_measure" and task["axes"] == self.axes,
                        "unsupported geometric substrate or axes")
            elif task["kind"] == "decompose":
                fields(task, {"kind", "functionals", "fields"}, where="decompose task")
                require(isinstance(task["functionals"], list) and task["functionals"]
                        and len(task["functionals"]) == len(set(task["functionals"]))
                        and set(task["functionals"]) <= self.functionals.keys(), "unknown or empty decomposition functionals")
                require(isinstance(task["fields"], list) and (task["fields"] or "probability" in spec)
                        and len(task["fields"]) == len(set(task["fields"]))
                        and set(task["fields"]) <= self.vectors.keys(), "unknown or empty decomposition fields")
            else:
                raise CheckError(f"unsupported task kind {task['kind']!r}")
        self.validate_auxiliary()
        for expression,relation in self.raw_preconditions:
            require(prove(expression,relation,self.domain),
                    f"raw expression domain is unproved: {expression} {relation} 0")

    def functional(self, name):
        if name not in self.functionals:
            require(name not in self.expanding, f"cyclic functional definition {name}")
            self.expanding.add(name)
            self.functionals[name] = self.expr(self.raw_functionals[name])
            self.expanding.remove(name)
        return self.functionals[name]

    def parse_tree(self, value):
        if type(value) is int:
            return ast.Constant(value=value)
        require(isinstance(value, str) and 0 < len(value) <= 100000, "expression: expected bounded text or integer")
        value = re.sub(r"\blambda\b", "__characteristic_lambda", value)
        try:
            tree = ast.parse(value, mode="eval").body
        except (SyntaxError, RecursionError) as exc:
            raise CheckError("invalid expression syntax") from exc
        require(sum(1 for _ in ast.walk(tree)) <= 20000, "expression is too large")
        return tree

    def expr(self, value, extra=None, output=False, allow_poles=False, extra_domain=(), simplex=None):
        env = dict(self.symbols)
        if extra:
            env.update(extra)
        preconditions=[]
        def visit(node):
            if isinstance(node, ast.Constant):
                require(type(node.value) is int and len(str(abs(node.value))) <= 1000, "only exact integer literals are allowed")
                return S.Integer(node.value)
            if isinstance(node, ast.Name):
                if node.id in env:
                    return env[node.id]
                if node.id in self.raw_functionals:
                    return self.functional(node.id)
                raise CheckError(f"undeclared symbol {node.id!r}")
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                result = visit(node.operand)
                return result if isinstance(node.op, ast.UAdd) else -result
            if isinstance(node, ast.BinOp):
                left, right = visit(node.left), visit(node.right)
                if isinstance(node.op, ast.Add): return left + right
                if isinstance(node.op, ast.Sub): return left - right
                if isinstance(node.op, ast.Mult): return left * right
                if isinstance(node.op, ast.Div):
                    require(right != 0, "division by zero")
                    preconditions.append((right,"!="))
                    return left / right
                if isinstance(node.op, ast.Pow):
                    require(right.is_Rational and abs(right) <= 64, "exponent must be a bounded rational constant")
                    if right<0:preconditions.append((left,"!="))
                    if not right.is_Integer:preconditions.append((left,">="))
                    result=left**right
                    require(result.is_real is not False,"non-real power")
                    return result
                raise CheckError("unsupported binary operator")
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
                fn = node.func.id
                if fn == "H":
                    require(self.axes and node.args and all(isinstance(a, ast.Name) for a in node.args), "H requires declared probability axes")
                    axs = [a.id for a in node.args]
                    require(len(set(axs)) == len(axs) and set(axs) <= set(self.axes), "invalid entropy subset")
                    mask = sum(1 << self.axes.index(a) for a in axs)
                    return S.Function("_entropy")(S.Integer(mask))
                allowed = {"sqrt": S.sqrt, "log": S.log, "sin": S.sin, "cos": S.cos}
                if output: allowed["xlogx"] = XLogX
                require(fn in allowed and len(node.args) == 1, "unsupported function or arity")
                argument=visit(node.args[0])
                if fn=="log":preconditions.append((argument,">"))
                if fn in {"sqrt","xlogx"}:preconditions.append((argument,">="))
                result=allowed[fn](argument)
                require(result.is_real is not False,"non-real elementary function")
                return result
            raise CheckError(f"forbidden expression syntax {type(node).__name__}")
        try:
            result = visit(self.parse_tree(value))
        except (ZeroDivisionError, OverflowError, RecursionError) as exc:
            raise CheckError("invalid exact arithmetic expression") from exc
        require(result.is_real is not False and not result.has(S.zoo, S.oo, -S.oo, S.nan, S.I), "non-real or undefined expression")
        if not output:self.raw_preconditions.extend(preconditions)
        else:
            for expression,relation in preconditions:
                justified=simplex_guard(expression,relation,*simplex) if simplex else False
                if not justified and relation=="!=" and callable(allow_poles):justified=allow_poles(expression)
                if not justified:justified=prove(expression,relation,self.domain+list(extra_domain))
                require(justified,
                        f"certificate expression domain is unproved: {expression} {relation} 0")
        return result

    def comparison(self, value, extra=None, output=False):
        tree = self.parse_tree(value)
        require(isinstance(tree, ast.Compare) and len(tree.ops) == 1, "domain requires one comparison")
        symbols = {ast.Gt: ">", ast.GtE: ">=", ast.Lt: "<", ast.LtE: "<=", ast.Eq: "=="}
        if output: symbols[ast.NotEq] = "!="
        require(type(tree.ops[0]) in symbols, "unsupported comparison operator")
        return symbols[type(tree.ops[0])], self.expr(ast.unparse(tree.left), extra, output), self.expr(ast.unparse(tree.comparators[0]), extra, output)

    def validate_auxiliary(self):
        require(isinstance(self.spec.get("points", []), list), "points must be a list")
        self.points = {}
        for point in self.spec.get("points", []):
            fields(point, {"name", "values"}, where="point")
            require(isinstance(point["name"], str) and point["name"] not in self.points, "duplicate or invalid point name")
            require(isinstance(point["values"], dict) and set(point["values"]) <= set(self.symbols), "point has unknown coordinates")
            values = {n: self.expr(v) for n, v in point["values"].items()}
            require(all(v.is_Rational for v in values.values()), "input points require exact rational coordinates")
            self.points[point["name"]] = values
        require(isinstance(self.spec.get("slices", []), list), "slices must be a list")
        self.slices = {}
        for sl in self.spec.get("slices", []):
            fields(sl, {"name", "parameters", "vertices"}, where="slice")
            require(isinstance(sl["name"], str) and sl["name"] not in self.slices, "duplicate or invalid slice name")
            ps = names(sl["parameters"], "slice.parameters", True)
            require(not set(ps) & (set(self.symbols) | set(self.axes) | set(self.functionals)), "slice parameter collision")
            require(isinstance(sl["vertices"], list) and len(sl["vertices"]) == len(ps) + 1
                    and len(set(sl["vertices"])) == len(sl["vertices"])
                    and set(sl["vertices"]) <= self.points.keys(), "slice vertices are invalid")
            self.slices[sl["name"]] = sl


def canonical_condition(cond):
    op, a, b = cond
    if op == "<": return ">", S.expand(b - a)
    if op == "<=": return ">=", S.expand(b - a)
    return op, S.expand(a - b)


def condition_truth(cond):
    op, a, b = cond
    z = S.simplify(a - b)
    if op == "==": return True if z == 0 else False if z.is_zero is False else None
    if op == "!=": return False if z == 0 else True if z.is_zero is False else None
    if op in {"<", "<="}: return condition_truth(({"<": ">", "<=": ">="}[op], b, a))
    if op == ">": return True if z.is_positive is True else False if z.is_nonpositive is True else None
    if op == ">=": return True if z.is_nonnegative is True else False if z.is_negative is True else None
    return None


def sign_set(expr, domain, depth=0):
    expr = S.factor(expr)
    if expr == 0: return {0}
    if expr.is_positive is True: return {1}
    if expr.is_negative is True: return {-1}
    possible = {-1, 0, 1}
    if expr.is_nonnegative is True: possible &= {0, 1}
    if expr.is_nonpositive is True: possible &= {-1, 0}
    for cond in domain:
        op, z = canonical_condition(cond)
        if expr.free_symbols and z.free_symbols and expr.free_symbols.isdisjoint(z.free_symbols):continue
        for orientation in (1, -1):
            match=same(expr,orientation*z)
            if not match and z!=0 and expr.free_symbols==z.free_symbols and len(expr.free_symbols)==1:
                ratio=S.cancel(expr/(orientation*z))
                match=bool(ratio.is_Rational and ratio>0)
            if match:
                signs = {">": {1}, ">=": {0, 1}, "==": {0}, "!=": {-1, 1}}.get(op, possible)
                possible &= {orientation * s for s in signs}
    if depth < 8 and expr.is_Mul:
        product = {1}
        for factor in expr.args:
            product = {a * b for a in product for b in sign_set(factor, domain, depth + 1)}
        possible &= product
    if depth < 8 and expr.is_Add:
        signs=[sign_set(term,domain,depth+1) for term in expr.args]
        if all(ss and ss<={0,1} for ss in signs):possible &= {1} if any(ss=={1} for ss in signs) else {0,1}
        if all(ss and ss<={-1,0} for ss in signs):possible &= {-1} if any(ss=={-1} for ss in signs) else {-1,0}
    if depth < 8 and expr.is_Pow and expr.exp.is_Integer:
        ss = sign_set(expr.base, domain, depth + 1)
        if expr.exp % 2 == 0:
            possible &= ({0} if ss == {0} else {0, 1} if 0 in ss else {1})
        else:
            possible &= ss
    return possible


def prove(expr, relation, domain):
    ss = sign_set(expr, domain)
    target = {">": {1}, ">=": {0, 1}, "!=": {-1, 1}, "==": {0}, "<": {-1}, "<=": {-1, 0}}[relation]
    return bool(ss) and ss <= target


def simplex_guard(expression,relation,variables,interior=False):
    """Exact affine extrema at all vertices of a standard simplex."""
    if not expression.free_symbols<=set(variables):return False
    try:poly=S.Poly(expression,*variables)
    except S.PolynomialError:return False
    if poly.total_degree()>1 or not all(c.is_Rational for c in poly.coeffs()):return False
    values=[expression.subs(dict.fromkeys(variables,0))]
    values.extend(expression.subs({v:int(v==chosen) for v in variables}) for chosen in variables)
    nonnegative=all(v>=0 for v in values);nonpositive=all(v<=0 for v in values)
    if relation==">=":return nonnegative
    if relation==">":return all(v>0 for v in values) or interior and nonnegative and any(v>0 for v in values)
    if relation=="!=":return all(v>0 for v in values) or all(v<0 for v in values) or interior and ((nonnegative and any(v>0 for v in values)) or (nonpositive and any(v<0 for v in values)))
    if relation=="==":return all(v==0 for v in values)
    return False


class Proof:
    def __init__(self, spec, cert):
        self.r = Reader(spec)
        self.spec = spec
        fields(cert, {"schema", "spec_sha256", "quadratics", "probabilities", "flows", "algebraic", "stage_trace"}, where="certificate")
        require(cert["schema"] == "cg-proof/1", "unsupported proof schema")
        digest = hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()
        require(cert["spec_sha256"] == digest, "specification hash mismatch")
        for section in ("quadratics", "probabilities", "flows", "algebraic"):
            require(isinstance(cert[section], list), f"{section}: expected list")
        require(cert["algebraic"] == [], "cg-proof/1 algebraic extension has no agreed schema; use flow records")
        require(isinstance(cert["stage_trace"], dict), "stage_trace must be a dictionary")
        self.cert = cert
        self.covered = set()
        self.obligations = []
        self.guard_domain=[]
        self.aux = {n: S.Symbol(n, real=True) for n in ("m", "d", "t", "s", "r", "E", "u", "v")}
        self.aux["__characteristic_lambda"] = S.Symbol("lambda", real=True)

    def out(self, value, extra=None):
        env = dict(self.aux)
        if extra: env.update(extra)
        simplex=None
        if extra and any(set(extra)==set(sl["parameters"]) for sl in self.r.slices.values()):simplex=(list(extra.values()),False)
        return self.r.expr(value, env, True,extra_domain=self.guard_domain,simplex=simplex)

    def equal(self, actual, expected, where, extra=None):
        require(same(self.out(actual, extra), expected), f"{where}: exact identity failed")

    def vector(self, actual, expected, where, extra=None):
        require(isinstance(actual, list) and len(actual) == len(expected), f"{where}: vector length mismatch")
        for i, (a, e) in enumerate(zip(actual, expected)):
            self.equal(a, e, f"{where}[{i}]", extra)

    def matrix(self, actual, expected, where):
        require(isinstance(actual, list) and len(actual) == expected.rows, f"{where}: matrix row mismatch")
        for i in range(expected.rows):
            self.vector(actual[i], list(expected.row(i)), f"{where}[{i}]")

    def conditions(self, actual, expected, where, extra=None):
        require(isinstance(actual, list) and len(actual) == len(expected), f"{where}: condition count mismatch")
        for a, e in zip(actual, expected):
            ca = canonical_condition(self.r.comparison(a, extra or self.aux, True))
            ce = canonical_condition(e)
            require(ca[0] == ce[0] and same(ca[1], ce[1]), f"{where}: condition identity failed")

    def branch_conditions(self, actual, expected):
        require(isinstance(actual,list),"equilibrium conditions must be a list")
        def equivalent(a,b):
            if a[0]!=b[0]:return False
            if same(a[1],b[1]):return True
            if a[1]==0 or b[1]==0:return False
            ratio=S.cancel(a[1]/b[1])
            return bool(ratio.is_Rational and (ratio!=0 if a[0] in {"==","!="} else ratio>0))
        def reduced(conditions):
            result=[]
            for cond in conditions:
                op,expression=canonical_condition(cond)
                require(expression.free_symbols<=set(self.r.parameters),"equilibrium condition uses undeclared parameters")
                if prove(expression,op,self.r.domain):continue
                normalized=(op,expression)
                if not any(equivalent(normalized,e) for e in result):result.append(normalized)
            return result
        supplied=reduced([self.r.comparison(v,self.aux,True) for v in actual]);required=reduced(expected)
        require(len(supplied)==len(required),"equilibrium branch condition coverage mismatch")
        for cond in supplied:
            match=next((i for i,candidate in enumerate(required) if equivalent(cond,candidate)),None)
            require(match is not None,"equilibrium reality condition is not equivalent to the complete root branch")
            required.pop(match)

    def analytic_denominator(self, expression, env, simplex_names):
        """Prove rational denominators nonzero on the analytic rule's interior."""
        variables=list(env.values())
        if not expression.free_symbols<=set(variables):return False
        if not variables:return expression.is_Rational and expression!=0
        simplex=set(env)<=set(simplex_names) and not any(re.fullmatch(r"z\d+",n) for n in env)
        for piece in S.fraction(S.cancel(expression)):
            try:content,factors=S.factor_list(piece,*variables)
            except S.PolynomialError:return False
            if not content.is_Rational or content==0:return False
            for factor,_ in factors:
                poly=S.Poly(factor,*variables);coeff=poly.coeffs()
                if not all(c.is_Rational for c in coeff):return False
                if all(c>=0 for c in coeff) or all(c<=0 for c in coeff):continue
                if not simplex or poly.total_degree()>1:return False
                values=[factor.subs(dict.fromkeys(variables,0))]
                values.extend(factor.subs({v:int(v==chosen) for v in variables}) for chosen in variables)
                if not ((all(v>=0 for v in values) and any(v>0 for v in values)) or
                        (all(v<=0 for v in values) and any(v<0 for v in values))):return False
        return True

    def quadratic(self, rec):
        required = {"task", "variables", "height", "radicand", "target", "exchange_residual", "homogeneity_residual", "matrix", "exchange_matrix", "exchange_eigenvectors", "pullback", "reduced", "level_equation", "target_reduced", "coefficients", "domain_pullback", "comparison", "comparison_reduced", "equality", "boundary"}
        fields(rec, required, {"symmetric", "variance"}, "quadratic")
        i = rec["task"]
        require(type(i) is int and 0 <= i < len(self.spec["tasks"]) and i not in self.covered, "invalid or duplicate quadratic task")
        task = self.spec["tasks"][i]
        require(task["kind"] == "inequality" and task.get("variables") == rec["variables"], "quadratic task mismatch")
        require(len(rec["variables"]) == 2, "quadratic requires two variables")
        a, b = [self.r.symbols[n] for n in rec["variables"]]
        require(not set(self.aux) & set(self.r.symbols), "quadratic source names collide with reduction coordinates")
        h = self.out(rec["height"])
        require(h in self.r.states and h not in {a, b}, "height must be a distinct state")
        require(same(self.r.expr(task["lhs"]), h), "quadratic lhs is not the height")
        Q, L = self.out(rec["radicand"]), self.r.expr(task["rhs"])
        self.equal(rec["target"], L, "quadratic target")
        require(Q.free_symbols <= {a, b} | set(self.r.parameters), "radicand has unsupported variables")
        try:
            poly = S.Poly(Q, a, b)
        except S.PolynomialError as exc:
            raise CheckError("radicand is not polynomial") from exc
        require(poly.total_degree() <= 2 and same(a*S.diff(Q, a)+b*S.diff(Q, b), 2*Q), "radicand is not homogeneous quadratic")
        supported_equation = False
        for equation in self.r.equations:
            try:
                ep = S.Poly(equation, h)
                coefficient = ep.coeff_monomial(h**2)
                if coefficient != 0 and not coefficient.free_symbols and same(equation, coefficient*(h**2-Q)):
                    supported_equation = True
            except S.PolynomialError:
                pass
        require(supported_equation, "raw equations do not establish h**2=Q")
        require(prove(a, ">", self.r.domain) and prove(b, ">", self.r.domain) and prove(h, ">=", self.r.domain), "quadratic domain needs a,b>0 and h>=0")
        for cond in self.r.domain:
            op,z=canonical_condition(cond)
            if z.free_symbols & {a,b,h}:
                require(any(op==eo and same(z,ez) for eo,ez in [(">",a),(">",b),(">=",h)]),
                        "quadratic domain has a state constraint omitted by the declared pullback")
        for equation in self.r.equations:
            if same(equation,0):continue
            ratio=S.cancel(equation/(h**2-Q))
            require(ratio.is_Rational and ratio!=0,
                    "quadratic equations have an additional constraint omitted by the conic certificate")
        m, d, t = [self.aux[n] for n in ("m", "d", "t")]
        pullback = {a: m+d, b: m-d}
        fields(rec["pullback"], set(rec["variables"]), where="quadratic pullback")
        for v, e in pullback.items(): self.equal(rec["pullback"][str(v)], e, "quadratic pullback")
        exchange = S.expand(Q.xreplace({a:b,b:a})-Q)
        self.equal(rec["exchange_residual"], exchange, "exchange residual")
        self.equal(rec["homogeneity_residual"], a*S.diff(Q,a)+b*S.diff(Q,b)-2*Q, "homogeneity residual")
        self.matrix(rec["matrix"], S.hessian(Q,(a,b))/2, "quadratic matrix")
        self.matrix(rec["exchange_matrix"], S.Matrix([[0,1],[1,0]]), "exchange matrix")
        self.matrix(rec["exchange_eigenvectors"], S.Matrix([[1,1],[1,-1]]), "exchange eigenvectors")
        reduced, target = S.expand(Q.subs(pullback, simultaneous=True)), S.expand(L.subs(pullback, simultaneous=True))
        self.equal(rec["reduced"], reduced, "reduced conic")
        self.equal(rec["level_equation"],h**2-reduced,"reduced level equation")
        self.equal(rec["target_reduced"], target, "reduced target")
        coefficients = [S.expand(reduced).coeff(m,2), S.expand(reduced).coeff(m,1).coeff(d,1), S.expand(reduced).coeff(d,2)]
        self.vector(rec["coefficients"], coefficients, "reduced coefficients")
        self.conditions(rec["domain_pullback"], [(">",m+d,0),(">",m-d,0),(">=",h,0)], "pulled-back domain")
        comparison = S.expand(Q-L**2)
        self.equal(rec["comparison"], comparison, "squared comparison")
        self.equal(rec["comparison_reduced"], comparison.subs(pullback, simultaneous=True), "reduced comparison")
        self.equal(rec["equality"], comparison, "equality locus")
        self.vector(rec["boundary"], [a,b,Q,comparison], "boundary loci")
        details = {"task":i,"rule":"homogeneous_quadratic_pullback","equality":[str(comparison),str(h-L)],
                   "open_domain":[str(m+d)+">0",str(m-d)+">0"],"parameter_conditions":{}}
        if exchange == 0 and same(L,(a+b)/2):
            require("symmetric" in rec, "symmetric parameter partition missing")
            sr = rec["symmetric"]
            fields(sr, {"A","B","normalized","t_domain","parameter_boundaries","equality_polynomial","global_real_conditions","global_upper_conditions","global_lower_conditions"}, where="symmetric")
            A,B=coefficients[0],coefficients[2]
            require(coefficients[1] == 0, "exchange eigenbasis did not diagonalize the quadratic")
            self.equal(sr["A"],A,"symmetric A"); self.equal(sr["B"],B,"symmetric B")
            self.equal(sr["normalized"],A+B*t,"normalized radicand")
            self.conditions(sr["t_domain"],[(">=",t,0),("<",t,1)],"normalized domain")
            self.vector(sr["parameter_boundaries"],[A,B,A+B,A-1,A+B-1],"parameter boundaries")
            self.equal(sr["equality_polynomial"],A+B*t-1,"normalized equality")
            real=[(">=",A,0),(">=",A+B,0)]
            upper=[("<=",A,1),("<=",A+B,1)]
            lower=[(">=",A,1),(">=",A+B,1)]
            self.conditions(sr["global_real_conditions"],real,"global reality")
            self.conditions(sr["global_upper_conditions"],upper,"global upper bound")
            self.conditions(sr["global_lower_conditions"],lower,"global lower bound")
            details["parameter_conditions"]={"everywhere_real":[str(A)+">=0",str(A+B)+">=0"],
                "upper_on_everywhere_real_cone":[str(A)+"<=1",str(A+B)+"<=1"],
                "lower_on_everywhere_real_cone":[str(A)+">=1",str(A+B)+">=1"],
                "legal_normalized_domain":f"0<=t<1 and {A+B*t}>=0",
                "equality":str(A+B*t-1)+"=0","fixed_height_conic_discriminant":str(-4*A*B),
                "fixed_mean_conic_discriminant":str(4*B)}
            global_real=prove(A,">=",self.r.domain) and prove(A+B,">=",self.r.domain)
            sign="<=" if task["relation"]=="<=" else ">="
            holds=global_real and prove(A-1,sign,self.r.domain) and prove(A+B-1,sign,self.r.domain)
            details["requested_inequality"]="proved_on_full_positive_domain" if holds else "exact_parameter_partition"
        else:
            require("symmetric" not in rec, "inapplicable symmetry theorem")
            require("variance" in rec, "asymmetric comparison requires weighted variance certificate")
        if "variance" in rec:
            vr=rec["variance"]
            fields(vr,{"weights","factor","pullback","reduced","target","open_bounds","exchange_parameter_locus"},where="variance")
            require(isinstance(vr["weights"],list) and len(vr["weights"])==2,"variance weights")
            u,v=map(self.out,vr["weights"]); K=self.out(vr["factor"])
            require(not (u.free_symbols|v.free_symbols|K.free_symbols)&{a,b,h},"variance coefficients depend on states")
            require(same(u+v,1) and same(L,u*a+v*b),"weighted target mismatch")
            require(prove(u,">",self.r.domain) and prove(v,">",self.r.domain),"strictly positive weights not proved")
            require(same(comparison,K*(a-b)**2),"variance decomposition failed")
            require(prove(K,">=",self.r.domain),"nonnegative variance coefficient not proved")
            s,r=self.aux["s"],self.aux["r"]
            fields(vr["pullback"],set(rec["variables"]),where="variance pullback")
            self.equal(vr["pullback"][str(a)],s+v*r,"weighted a map")
            self.equal(vr["pullback"][str(b)],s-u*r,"weighted b map")
            self.equal(vr["reduced"],s**2+K*r**2,"weighted reduced conic")
            require(same(Q.subs({a:s+v*r,b:s-u*r},simultaneous=True),s**2+K*r**2),"weighted pullback identity")
            self.equal(vr["target"],s,"weighted target")
            self.conditions(vr["open_bounds"],[(">",r,-s/v),("<",r,s/u)],"weighted open bounds")
            self.equal(vr["exchange_parameter_locus"],S.Poly(exchange,a,b).coeff_monomial(a**2),"exchange parameter locus")
            details["variance"]={"coefficient":str(K),"equality":f"{K}*({a}-{b})**2=0", "relation":"h>=weighted_target"}
            details["requested_inequality"]="proved_on_full_positive_domain" if task["relation"]==">=" or same(K,0) else "reversed_off_equality_locus"
        self.covered.add(i); self.obligations.append(details)

    def probability(self, rec):
        required={"axes","coordinates","marginals","entropy_incidence","atom_inverse","interaction_coefficients","conditional_minors","independence_equations","q_numerators","q_denominators","unconditional_q","witnesses","slices","geometry"}
        fields(rec,required,where="probability certificate")
        require("probability" in self.spec,"probability certificate without probability specification")
        pr=self.spec["probability"]; axes=self.r.axes
        require(rec["axes"]==axes and rec["coordinates"]==pr["coordinates"],"probability axes or coordinates mismatch")
        coords=names(pr["coordinates"],"probability.coordinates",True)
        require(len(coords)==8 and set(coords)<=set(self.r.state_names),"probability tensor requires eight declared coordinates")
        p=[self.r.symbols[c] for c in coords]
        require(all(prove(x,">=",self.r.domain) for x in p),"simplex nonnegativity premises missing")
        require(any(op=="==" and same(a-b,sum(p)-1) or op=="==" and same(b-a,sum(p)-1)
                    for op,a,b in self.r.domain),"simplex normalization premise missing")
        outcomes=list(itertools.product(range(2),repeat=3))
        subsets=[tuple(axes.index(n) for n in subset) for k in (1,2,3) for subset in itertools.combinations(sorted(axes),k)]
        keys=[",".join(axes[i] for i in sub) for sub in subsets]
        groups={key:[[j for j,o in enumerate(outcomes) if tuple(o[i] for i in sub)==out]
                     for out in itertools.product(range(2),repeat=len(sub))] for key,sub in zip(keys,subsets)}
        require(rec["marginals"]==groups,"marginal incidence groups mismatch")
        marg={sub:[sum(p[j] for j,o in enumerate(outcomes) if tuple(o[i] for i in sub)==cell)
                   for cell in itertools.product(range(2),repeat=len(sub))]
              for k in (1,2,3) for sub in itertools.combinations(range(3),k)}
        M=S.Matrix([[int(bool(set(a)&set(b))) for b in subsets] for a in subsets])
        self.matrix(rec["entropy_incidence"],M,"entropy incidence")
        self.matrix(rec["atom_inverse"],M.inv(),"Venn inverse")
        self.vector(rec["interaction_coefficients"],[(-1)**(len(sub)+1) for sub in subsets],"interaction incidence")
        minors=[p[z]*p[6+z]-p[2+z]*p[4+z] for z in range(2)]
        nums=[marg[(0,2)][2*x+z]*marg[(1,2)][2*y+z] for x,y,z in outcomes]
        dens=[marg[(2,)][z] for x,y,z in outcomes]
        independence=[p[i]*dens[i]-nums[i] for i in range(8)]
        self.vector(rec["conditional_minors"],minors,"conditional rank minors")
        self.vector(rec["independence_equations"],independence,"conditional independence")
        self.vector(rec["q_numerators"],nums,"conditional product numerators")
        self.vector(rec["q_denominators"],dens,"conditional product denominators")
        self.vector(rec["unconditional_q"],[x*y for x in marg[(0,)] for y in marg[(1,)]],"unconditional product law")
        for z in range(2):
            require(same(sum(nums[i] for i,o in enumerate(outcomes) if o[2]==z),marg[(2,)][z]**2),"conditional product normalization failed")
        require(isinstance(rec["witnesses"],list) and len(rec["witnesses"])==len(self.r.points),"probability witness coverage mismatch")
        witness_names=set(); interactions=[]; negative_atoms=[]
        for wr in rec["witnesses"]:
            fields(wr,{"name","probabilities","entropies","venn_atoms","mutual","conditional","interaction"},where="probability witness")
            name=wr["name"]
            require(name in self.r.points and name not in witness_names,"invalid or duplicate probability witness")
            witness_names.add(name); vals=self.r.points[name]
            require(set(coords)<=vals.keys(),"probability point omits coordinates")
            values=[vals[c] for c in coords]
            require(all(x>=0 for x in values) and sum(values)==1,"invalid probability point")
            subst={self.r.symbols[n]:v for n,v in vals.items()}
            for cond in self.r.domain:
                tested=(cond[0],cond[1].subs(subst),cond[2].subs(subst))
                require(condition_truth(tested) is True,"probability witness not proved in raw domain")
            require(all(same(e.subs(subst),0) for e in self.r.equations),"probability witness violates raw equations")
            hs=[]
            for key in keys:
                masses=[sum(values[j] for j in g) for g in groups[key]]
                hs.append(S.simplify(-sum(v*S.log(v)/S.log(2) for v in masses if v!=0)))
            hmap={tuple(sorted(sub)):h for sub,h in zip(subsets,hs)}; atoms=list(M.inv()*S.Matrix(hs))
            mutual=hmap[(0,)]+hmap[(1,)]-hmap[(0,1)]
            conditional=hmap[(0,2)]+hmap[(1,2)]-hmap[(2,)]-hmap[(0,1,2)]
            interaction=S.simplify(mutual-conditional)
            self.vector(wr["probabilities"],values,"witness probabilities")
            self.vector(wr["entropies"],hs,"witness entropy")
            self.vector(wr["venn_atoms"],atoms,"witness Venn atoms")
            self.equal(wr["mutual"],mutual,"witness mutual information")
            self.equal(wr["conditional"],conditional,"witness conditional mutual information")
            self.equal(wr["interaction"],interaction,"witness interaction")
            interactions.append(interaction)
            negative_atoms.extend((name,j,str(v)) for j,v in enumerate(atoms) if v.is_negative is True)
        require(isinstance(rec["slices"],list) and len(rec["slices"])==len(self.r.slices),"probability slice coverage mismatch")
        slice_names=set();analytic_results=[]
        for sr in rec["slices"]:
            fields(sr,{"name","parameters","map","conditional_minors","pair_minor","entropy_arguments","interaction"},{"analytic"},where="probability slice")
            require(sr["name"] in self.r.slices and sr["name"] not in slice_names,"duplicate or unknown probability slice")
            slice_names.add(sr["name"]); inp=self.r.slices[sr["name"]]
            require(sr["parameters"]==inp["parameters"],"slice parameters mismatch")
            ps={n:S.Symbol(n,real=True) for n in inp["parameters"]}; weights=[1-sum(ps.values()),*ps.values()]
            interp={x:S.expand(sum(w*self.r.points[vertex][str(x)] for w,vertex in zip(weights,inp["vertices"]))) for x in p}
            for equation in self.r.equations:
                require(same(equation.subs(interp,simultaneous=True),0),"affine probability slice violates a raw equation")
            simplex_domain=[(">=",v,0) for v in ps.values()]+[(">=",1-sum(ps.values()),0)]
            for cond in self.r.domain:
                op,z=canonical_condition(cond)
                pulled=S.expand(z.subs(interp,simultaneous=True))
                if op=="==":
                    require(same(pulled,0),"affine probability slice violates a raw equality constraint")
                else:
                    affine=pulled.is_polynomial(*ps.values()) and S.Poly(pulled,*ps.values()).total_degree()<=1
                    require(affine or prove(pulled,op,simplex_domain),
                            "affine probability slice domain constraint is not proved throughout the simplex")
            fields(sr["map"],set(coords),where="slice map")
            for x in p:self.equal(sr["map"][str(x)],interp[x],"affine simplex map",ps)
            self.vector(sr["conditional_minors"],[v.subs(interp,simultaneous=True) for v in minors],"slice conditional minors",ps)
            xy=marg[(0,1)]
            self.equal(sr["pair_minor"],(xy[0]*xy[3]-xy[1]*xy[2]).subs(interp,simultaneous=True),"slice pair minor",ps)
            fields(sr["entropy_arguments"],set(keys),where="slice entropy arguments")
            ent={}
            for key,sub in zip(keys,subsets):
                args=[S.expand(sum(interp[p[j]] for j in group)) for group in groups[key]]
                self.vector(sr["entropy_arguments"][key],args,"slice marginal entropy arguments",ps)
                ent[sub]=-sum(XLogX(v) for v in args)/S.log(2)
            interaction=sum((-1)**(len(sub)+1)*ent[sub] for sub in subsets)
            self.equal(sr["interaction"],interaction,"slice interaction entropy identity",ps)
            if "analytic" in sr:
                try:
                    verified=verify_slice_analytic(sr["analytic"],interaction,inp["parameters"],
                        lambda source,env:self.r.expr(source,extra=env,output=True,
                            allow_poles=lambda den:self.analytic_denominator(den,env,inp["parameters"]),
                            simplex=(list(env.values()),True) if env and set(env)<=set(inp["parameters"]) else None))
                except ValueError as exc:
                    raise CheckError(str(exc)) from exc
                analytic_results.append({"name":sr["name"],**verified})
        geo=rec["geometry"]
        fields(geo,{"coordinates","zero_polynomial","sqrt_map","distance_factor"},where="information geometry")
        expected_coordinates=[f"I({axes[0]};{axes[1]})",f"I({axes[0]};{axes[1]}|{axes[2]})"]
        require(geo["coordinates"]==expected_coordinates and geo["sqrt_map"]=="componentwise sqrt","information geometry mapping mismatch")
        self.equal(geo["zero_polynomial"],self.aux["u"]-self.aux["v"],"interaction zero locus")
        self.equal(geo["distance_factor"],1/S.log(2),"Hellinger distance coefficient")
        ent=lambda sub:S.Function("_entropy")(sum(1<<i for i in sub))
        cmi=ent((0,2))+ent((1,2))-ent((2,))-ent((0,1,2))
        mi=ent((0,))+ent((1,))-ent((0,1))
        covered=[]
        for i,task in enumerate(self.spec["tasks"]):
            if task["kind"]=="obstruction":
                require(negative_atoms,"no negative Venn atom witness establishes the obstruction")
                require(any(x.is_negative is True for x in interactions) and any(x.is_positive is True for x in interactions),"both interaction sign witnesses are required")
                self.covered.add(i);covered.append(i)
            elif task["kind"]=="inequality" and "variables" not in task:
                diff=self.r.expr(task["rhs"])-self.r.expr(task["lhs"])
                if task["relation"]==">=":diff=-diff
                if same(diff,cmi) or same(diff,mi):self.covered.add(i);covered.append(i)
            elif task["kind"]=="decompose" and not task["fields"]:
                require(all(same(self.r.functionals[name],mi-cmi) for name in task["functionals"]),
                        "probability scalar decomposition supports the defined signed entropy interaction")
                require(self.r.slices and len(analytic_results)==len(self.r.slices),
                        "probability scalar decomposition requires every nonempty slice's analytic proof")
                self.covered.add(i);covered.append(i)
        require(covered,"probability certificate covers no declared task")
        self.obligations.append({"tasks":covered,"rule":"finite_simplex_entropy_and_log_bound", "zero_support":"p_z=0 implies every p_xyz in that slice and every q_xyz is zero",
            "conditional_equality":[str(v) for v in independence],"rank_equality":[str(v) for v in minors],
            "mutual_equality":[str(marg[(0,1)][2*x+y]-marg[(0,)][x]*marg[(1,)][y]) for x in range(2) for y in range(2)],
            "bound":"I(X;Y|Z) >= sum((sqrt(p_xyz)-sqrt(q_xyz))**2)/log(2) >= 0",
            "log_premise":"-log(t)>=1-t for t>0; equality exactly t=1",
            "venn_inverse_rank":int(M.rank()),"negative_atom_witnesses":negative_atoms,
            "slice_analytic":analytic_results,
            "geometry":"u=I(X;Y)>=0, v=I(X;Y|Z)>=0; interaction=u-v; signed atoms are not nonnegative areas"})

    def scalar_roots(self, expression, variable):
        expression=S.factor(expression)
        require(expression!=0,"equilibrium set is not finite")
        try:poly=S.Poly(expression,variable)
        except S.PolynomialError as exc:raise CheckError("root enumeration requires a polynomial") from exc
        if poly.degree()==0:
            require(prove(poly.as_expr(),"!=",self.r.domain),"parameter degeneration can create infinitely many roots")
            return []
        pars=poly.as_expr().free_symbols-{variable}
        if not pars:
            require(all(c.is_Rational for c in poly.all_coeffs()),"exact root enumeration supports rational univariate coefficients")
            roots=S.real_roots(poly,radicals=True)
            require(not any(root.has(S.CRootOf) for root in roots),"roots requiring isolating-interval syntax are unsupported by cg-proof/1")
            unique=[]
            for root in roots:
                if not any(same(root,r) for r,_ in unique):unique.append((root,[]))
            return unique
        require(pars<=set(self.r.parameters),"root polynomial has undeclared parameters")
        content,factors=S.factor_list(expression,variable)
        require(prove(content,"!=",self.r.domain),"parameter-dependent polynomial content may vanish")
        roots=[]
        for factor,multiplicity in factors:
            fp=S.Poly(factor,variable); degree=fp.degree(); leading=fp.LC()
            require(prove(leading,"!=",self.r.domain),"parameter-dependent leading coefficient may vanish")
            require(degree<=2,"parameter-dependent irreducible factor exceeds quadratic root schema")
            if degree==1:
                roots.append((-fp.nth(0)/leading,[]))
            elif degree==2:
                a,b,c=fp.all_coeffs();disc=S.factor(b*b-4*a*c)
                if prove(disc,"<",self.r.domain):continue
                cond=[] if prove(disc,">=",self.r.domain) else [(">=",disc,S.Integer(0))]
                for sign in (-1,1):
                    root=S.simplify((-b+sign*S.sqrt(disc))/(2*a))
                    if not any(same(root,r) and cond==cs for r,cs in roots):roots.append((root,cond))
        return roots

    def roots(self, vector):
        xs=self.r.states
        require(1<=len(xs)<=2,"complete finite equilibrium schema supports one or two states")
        require(all(v.is_polynomial(*xs) for v in vector),"complete equilibrium enumeration currently supports polynomial fields")
        require(all(not (a.free_symbols|b.free_symbols)&set(xs) for _,a,b in self.r.domain),
                "flow equilibrium schema currently requires an unrestricted state domain")
        if len(xs)==1:return [([root],conditions) for root,conditions in self.scalar_roots(vector[0],xs[0])]
        for i,equation in enumerate(vector):
            for j,y in enumerate(xs):
                coeff=S.diff(equation,y)
                if not coeff.free_symbols&set(xs) and prove(coeff,"!=",self.r.domain):
                    rhs=S.simplify(-equation.subs(y,0)/coeff)
                    if same(equation,coeff*(y-rhs)):
                        x=xs[1-j]; reduced=S.factor(vector[1-i].subs(y,rhs))
                        result=[]
                        for root,conditions in self.scalar_roots(reduced,x):
                            point=[None,None];point[1-j]=root;point[j]=S.simplify(rhs.subs(x,root))
                            result.append((point,conditions))
                        return result
        require(not set().union(*(v.free_symbols for v in vector))&set(self.r.parameters),
                "parametric equilibrium completeness needs a globally nondegenerate linear elimination equation")
        require(all(c.is_Rational for v in vector for c in S.Poly(v,*xs).coeffs()),"general finite system requires rational coefficients")
        try:
            groebner=S.groebner(vector,*xs)
            if list(groebner.polys)==[S.Poly(1,*xs)]:return []
            require(groebner.is_zero_dimensional,"equilibrium set is not proved finite")
            solutions=S.solve_poly_system(vector,*xs,strict=True)
        except (NotImplementedError,S.PolynomialError) as exc:
            raise CheckError("exact complete polynomial root enumeration unsupported") from exc
        require(solutions is not None,"polynomial solver did not establish completeness")
        result=[]
        for point in solutions:
            if any(x.is_real is False for x in point):continue
            require(all(x.is_real is True for x in point),"could not decide reality of an algebraic equilibrium")
            result.append((list(point),[]))
        return result

    def flow(self, rec):
        required={"functional","field","states","scalar","vector","gradient","hessian","lie","divergence","jacobian","equilibria","equilibrium_eliminant"}
        fields(rec,required,{"mechanical","singular"},"flow")
        fn,field=rec["functional"],rec["field"]
        require(fn in self.r.functionals and field in self.r.vectors,"unknown flow functional or field")
        require(rec["states"]==self.r.state_names,"flow state order mismatch")
        x=self.r.states;H=self.r.functionals[fn];F=self.r.vectors[field]
        require(all(same(equation,0) for equation in self.r.equations),
                "unrestricted flow schema cannot discard a nonzero raw equation")
        require(H.is_polynomial(*x),"flow scalar currently requires a polynomial")
        gradient=[S.diff(H,v) for v in x]; hessian=S.hessian(H,x);J=S.Matrix(F).jacobian(x)
        lie=S.expand(sum(a*b for a,b in zip(gradient,F)));div=S.trace(J)
        self.equal(rec["scalar"],H,"flow scalar");self.vector(rec["vector"],F,"flow vector")
        self.vector(rec["gradient"],gradient,"gradient");self.matrix(rec["hessian"],hessian,"Hessian")
        self.equal(rec["lie"],lie,"Lie derivative");self.equal(rec["divergence"],div,"divergence")
        self.matrix(rec["jacobian"],J,"field Jacobian")
        self.vector(rec["equilibrium_eliminant"],F,"equilibrium eliminant")
        singular_result=None
        if "singular" in rec:
            singular_result=self.singular(rec["singular"],F,J)
        expected=self.roots(F)
        require(isinstance(rec["equilibria"],list) and len(rec["equilibria"])==len(expected),"finite equilibrium list is incomplete or redundant")
        unused=list(range(len(expected)));classes=[];lam=self.aux["__characteristic_lambda"]
        for er in rec["equilibria"]:
            fields(er,{"point","energy","jacobian","trace","determinant","discriminant","characteristic"},{"conditions"},"equilibrium")
            require(isinstance(er["point"],list) and len(er["point"])==len(x),"equilibrium point dimension")
            self.guard_domain=[self.r.comparison(v,self.aux,True) for v in er.get("conditions",[])]
            point=[self.out(v) for v in er["point"]]
            require(all(v.free_symbols<=set(self.r.parameters) for v in point),"equilibrium coordinates use state or auxiliary symbols")
            idx=next((i for i in unused if all(same(a,b) for a,b in zip(point,expected[i][0]))),None)
            require(idx is not None,"equilibrium does not match complete real-root enumeration")
            self.branch_conditions(er.get("conditions",[]),expected[idx][1])
            unused.remove(idx);subst=dict(zip(x,point))
            require(all(same(v.subs(subst,simultaneous=True),0) for v in F),"invalid equilibrium root")
            eqJ=J.subs(subst,simultaneous=True);trace=S.trace(eqJ);det=eqJ.det();disc=S.expand(trace**2-4*det)
            self.equal(er["energy"],H.subs(subst,simultaneous=True),"equilibrium scalar value")
            self.matrix(er["jacobian"],eqJ,"equilibrium Jacobian")
            self.equal(er["trace"],trace,"equilibrium trace");self.equal(er["determinant"],det,"equilibrium determinant")
            self.equal(er["discriminant"],disc,"equilibrium discriminant")
            self.equal(er["characteristic"],(lam*S.eye(len(x))-eqJ).det(),"characteristic polynomial")
            classification={"point":[str(v) for v in point],"trace":str(trace),"determinant":str(det),"discriminant":str(disc),
                            "reality_conditions":[f"{a}{op}{b}" for op,a,b in expected[idx][1]]}
            if len(x)==1:
                classification["regimes"]={"attracting":f"{trace}<0","repelling":f"{trace}>0","nonhyperbolic":f"{trace}=0"}
            else:
                classification["regimes"]={"saddle":f"{det}<0","attracting_spiral":f"{det}>0 and {trace}<0 and {disc}<0",
                    "attracting_node":f"{det}>0 and {trace}<0 and {disc}>=0",
                    "repelling":f"{det}>0 and {trace}>0","linear_center":f"{det}>0 and {trace}=0",
                    "zero_eigenvalue":f"{det}=0"}
            classes.append(classification)
            self.guard_domain=[]
        mechanical_candidate=None
        if len(x)==2:
            for qi in range(2):
                q,p=x[qi],x[1-qi];V=S.expand(H-p**2/2)
                if p not in V.free_symbols and same(F[qi],p):
                    g=S.simplify(-S.diff(F[1-qi],p))
                    if not g.free_symbols&set(x) and same(F[1-qi],-S.diff(V,q)-g*p):
                        if V.is_polynomial(q):
                            vp=S.Poly(V,q)
                            if vp.degree()>=2 and vp.degree()%2==0 and vp.LC().is_Rational and vp.LC()>0:
                                mechanical_candidate=(q,p,V,g)
        if mechanical_candidate is not None:
            require("E" not in self.r.symbols,"mechanical state or parameter collides with the reserved energy coordinate E")
            require("mechanical" in rec,"mechanical level and turning certificate missing")
            self.mechanical(rec["mechanical"],mechanical_candidate,lie,classes)
        else:require("mechanical" not in rec,"mechanical theorem premises are not established")
        self.obligations.append({"functional":fn,"field":field,"rule":"exact_polynomial_flow",
            "lie":str(lie),"divergence":str(div),"equilibria":classes,
            "singular_equations":[str(v) for v in F]+[str(J.det())],
            "singular_elimination":singular_result,
            "critical_equations":[str(v) for v in gradient]})

    def singular(self,record,vector,jacobian):
        fields(record,{"equations","elimination"},{"univariate_resultant"},where="singular")
        self.vector(record["equations"],list(vector)+[jacobian.det()],"singular equations")
        require(isinstance(record["elimination"],list),"singular elimination must be a list")
        if len(self.r.states)!=2:
            require(not record["elimination"],"linear elimination schema requires two states")
            if "univariate_resultant" in record:
                require(len(self.r.states)==1,"univariate resultant needs one state")
                x=self.r.states[0];resultant=S.resultant(vector[0],S.diff(vector[0],x),x)
                self.equal(record["univariate_resultant"],resultant,"univariate singular resultant")
                return [{"univariate_resultant":str(resultant)}]
            return []
        require("univariate_resultant" not in record,"univariate resultant is inapplicable to a planar field")
        result=[];seen=set();states=self.r.states
        for er in record["elimination"]:
            fields(er,{"solved","remaining","coefficient","root","polynomial","resultant"},where="singular elimination")
            require(er["solved"] in self.r.state_names and er["remaining"] in self.r.state_names
                    and er["solved"]!=er["remaining"],"singular elimination state names")
            y=self.r.symbols[er["solved"]];x=self.r.symbols[er["remaining"]]
            coefficient=self.out(er["coefficient"]);root=self.out(er["root"])
            require(not coefficient.free_symbols&set(states) and prove(coefficient,"!=",self.r.domain),
                    "singular elimination coefficient is not globally nonzero")
            require(root.free_symbols<={x}|set(self.r.parameters),"singular elimination root has unknown variables")
            candidates=[i for i,equation in enumerate(vector) if same(equation,coefficient*(y-root))]
            require(candidates,"singular elimination is not a raw field equation")
            polynomial=self.out(er["polynomial"])
            chosen=next((i for i in candidates if same(polynomial,vector[1-i].subs(y,root))),None)
            require(chosen is not None,"wrong eliminated polynomial")
            require(polynomial.is_polynomial(x),"eliminated expression is not polynomial")
            key=(chosen,str(y))
            require(key not in seen,"duplicate singular elimination");seen.add(key)
            resultant=S.resultant(polynomial,S.diff(polynomial,x),x)
            self.equal(er["resultant"],resultant,"singular resultant")
            result.append({"solved":str(y),"remaining":str(x),"polynomial":str(polynomial),"resultant":str(resultant)})
        return result

    def mechanical(self, rec, data, lie, classes):
        q,p,V,g=data;E=self.aux["E"]
        required={"q","p","potential","damping","potential_derivative","critical_points","critical_values","level_equation","turning_equation","coercive_degree","coercive_leading"}
        fields(rec,required,{"biquadratic","topology","basin_tube"},"mechanical")
        require(rec["q"]==str(q) and rec["p"]==str(p),"mechanical coordinate assignment")
        self.equal(rec["potential"],V,"potential");self.equal(rec["damping"],g,"damping")
        self.equal(rec["potential_derivative"],S.diff(V,q),"potential derivative")
        require(prove(g,">=",self.r.domain),"mechanical dissipation requires nonnegative damping on the raw domain")
        require(same(lie,-g*p**2),"Lyapunov dissipation identity failed")
        critical=self.scalar_roots(S.diff(V,q),q)
        require(all(not conditions for _,conditions in critical),"parametric mechanical critical branches require a richer schema")
        points=[v for v,_ in critical]
        require(isinstance(rec["critical_points"],list) and len(rec["critical_points"])==len(points),"potential critical point coverage")
        parsed=[self.out(v) for v in rec["critical_points"]]
        remaining=list(points)
        for point in parsed:
            idx=next((j for j,v in enumerate(remaining) if same(point,v)),None)
            require(idx is not None,"potential critical point mismatch")
            remaining.pop(idx)
        energies=[S.simplify(V.subs(q,v)) for v in points]
        require(isinstance(rec["critical_values"],list) and rec["critical_values"],"critical energies missing")
        cv=[self.out(v) for v in rec["critical_values"]]
        require(all(any(same(v,e) for e in energies) for v in cv) and all(any(same(v,e) for v in cv) for e in energies),"critical energy coverage mismatch")
        self.equal(rec["level_equation"],p**2-2*(E-V),"mechanical energy level")
        self.equal(rec["turning_equation"],V-E,"turning equation")
        vp=S.Poly(V,q)
        require(type(rec["coercive_degree"]) is int and rec["coercive_degree"]==vp.degree(),"coercive degree mismatch")
        self.equal(rec["coercive_leading"],vp.LC(),"coercive leading coefficient")
        c4,c2,c0=vp.nth(4),vp.nth(2),vp.nth(0)
        quartic=vp.degree()==4 and same(V,c4*q**4+c2*q**2+c0)
        if quartic:
            require("biquadratic" in rec,"quartic turning root certificate missing")
            br=rec["biquadratic"]
            fields(br,{"coefficients","discriminant","squared_roots"},where="biquadratic")
            disc=c2**2-4*c4*(c0-E)
            self.vector(br["coefficients"],[c4,c2,c0],"biquadratic coefficients")
            self.equal(br["discriminant"],disc,"biquadratic discriminant")
            self.guard_domain=[(">=",disc,S.Integer(0))]
            self.vector(br["squared_roots"],[(-c2-S.sqrt(disc))/(2*c4),(-c2+S.sqrt(disc))/(2*c4)],"biquadratic roots")
            self.guard_domain=[]
        else:require("biquadratic" not in rec,"inapplicable biquadratic formula")
        doublewell=quartic and prove(c2,"<",self.r.domain)
        if "topology" in rec or "basin_tube" in rec:
            require(doublewell,"two-well topology requires an even quartic with positive quartic and negative quadratic coefficient")
        if "topology" in rec:
            self.quartic_topology(rec["topology"],q,c4,c2,c0,g)
        if "basin_tube" in rec:
            self.basin_tube(rec["basin_tube"],q,p,c4,c2,c0,g)
        saddles=[];mechanical_equilibria=[]
        for point,energy in zip(points,energies):
            curvature=S.simplify(S.diff(V,q,2).subs(q,point))
            if prove(curvature,"<",self.r.domain):saddles.append({"q":str(point),"energy":str(energy),"level":str(p**2-2*(energy-V))})
            classification="degenerate; linearization alone does not decide nonlinear type"
            if prove(curvature,"<",self.r.domain):classification="hyperbolic saddle for every g>=0"
            elif prove(curvature,">",self.r.domain):
                classification="nonlinear center" if same(g,0) else "attracting for g>0; spiral if g**2-4*V''<0, node if g**2-4*V''>=0; center if g=0"
            mechanical_equilibria.append({"q":str(point),"p":"0","energy":str(energy),"curvature":str(curvature),"classification":classification})
        self.obligations.append({"rule":"coercive_mechanical_flow","damping":str(g),
            "critical_levels":list(dict.fromkeys(str(v) for v in energies)),"saddle_levels":saddles,
            "equilibria":mechanical_equilibria,
            "turning_correspondence":str(p)+"=0 iff "+str(V)+"=E on H=E",
            "turning_multiplicity":"V(q)-E=0; a critical turning point also satisfies V'(q)=0",
            "level_regularity":"grad(H)=(V'(q),p); singular levels are exactly the enumerated equilibrium energies",
            "conservation":same(g,0),"dissipation":"dH/dt=-g*p**2; strict when g>0 and p!=0",
            "compactness":"positive even-degree leading coefficient makes every energy sublevel compact",
            "limit_set":"for constant g>0, LaSalle reduces every forward limit set to equilibria; finiteness gives convergence to one equilibrium",
            "separatrix":"at g=0 each saddle separatrix lies on its certified critical energy level; for g>0 no nonconstant homoclinic orbit or periodic orbit survives",
            "turning_root_conditions":"quartic roots q=+-sqrt(s) require discriminant>=0 and s>=0; coincident roots are one point with algebraic multiplicity" if quartic else "real roots of the certified turning polynomial"})

    def quartic_topology(self,record,q,c4,c2,c0,g):
        fields(record,{"minimum_energy","saddle_energy","well_positions","strata"},where="quartic topology")
        E=self.aux["E"];minimum=c0-c2**2/(4*c4);well=S.sqrt(-c2/(2*c4))
        self.equal(record["minimum_energy"],minimum,"quartic minimum energy")
        self.equal(record["saddle_energy"],c0,"quartic saddle energy")
        self.vector(record["well_positions"],[-well,well],"quartic well positions")
        regimes=[([("<",E,minimum)],(0,0,0,0)),
                 ([("==",E,minimum)],(2,0,2,0)),
                 ([(">",E,minimum),("<",E,c0)],(2,4,0,2)),
                 ([("==",E,c0)],(1,2,1,0)),
                 ([(">",E,c0)],(1,2,0,1))]
        require(isinstance(record["strata"],list) and len(record["strata"])==5,"quartic energy strata are incomplete")
        count_names=["level_components","regular_turns","equilibria","regular_loops"]
        for row,(conditions,counts) in zip(record["strata"],regimes):
            fields(row,{"conditions",*count_names},where="quartic energy stratum")
            self.conditions(row["conditions"],conditions,"quartic stratum conditions")
            for name,count in zip(count_names,counts):
                require(type(row[name]) is int and row[name]==count,f"incorrect quartic stratum count: {name}")
        self.obligations.append({"rule":"even_quartic_energy_stratification","minimum_energy":str(minimum),
            "configuration_coordinate":str(q),
            "saddle_energy":str(c0),"strata":record["strata"],
            "critical_level":"two lobes meet only at the saddle; two regular outer turning points and one double turning root at q=0",
            "trajectories":"for g=0 the regular loops are periodic trajectories and the critical lobes are homoclinic; for g>0 these are scalar level curves"})

    def basin_tube(self,record,q,p,c4,c2,c0,g):
        fields(record,{"a","b","radius_squared","stable_rate","inner_rate","cubic_coefficient","upper_residual","lower_residual"},where="stable-manifold tube")
        a=-2*c2;b=4*c4
        require(prove(a,">",self.r.domain) and prove(b,">",self.r.domain) and prove(g,">",self.r.domain),
                "stable-manifold tube requires a,b,g strictly positive")
        rate=(g+S.sqrt(g**2+4*a))/2;inner=(g+S.sqrt(g**2+2*a))/2;radius=a/(2*b)
        self.equal(record["a"],a,"saddle quadratic coefficient")
        self.equal(record["b"],b,"quartic force coefficient")
        self.equal(record["radius_squared"],radius,"stable-manifold enclosure radius")
        self.equal(record["stable_rate"],rate,"stable eigenline rate")
        self.equal(record["inner_rate"],inner,"inner comparison rate")
        require(same(rate**2-g*rate,a) and same(inner**2-g*inner,a/2),"comparison rate equations failed")
        require(prove(rate,">",self.r.domain) and prove(inner,">",self.r.domain),"positive comparison rates not proved")
        require(prove(3*rate-g,">",self.r.domain) and prove(4*rate-g,">",self.r.domain),"stable-graph Taylor denominators not positive")
        cubic=-b/(4*rate-g)
        self.equal(record["cubic_coefficient"],cubic,"stable graph cubic coefficient for u=-p")
        def residual(u):return S.simplify(u*S.diff(u,q)-g*u-a*q+b*q**3)
        upper= b*q**3;lower=q*(-a/2+b*q**2)
        require(same(residual(rate*q),upper) and same(residual(inner*q),lower),"graph comparison residual identities failed")
        self.equal(record["upper_residual"],upper,"upper graph comparison residual")
        self.equal(record["lower_residual"],lower,"lower graph comparison residual")
        self.obligations.append({"rule":"damped_even_quartic_basin_boundary_and_adjacent_arcs",
            "coordinates":{"q":str(q),"p":str(p)},
            "premises":{"a":str(a),"b":str(b),"g":str(g),"all":"strictly positive; unrestricted real phase plane; coercive even quartic"},
            "global_boundary":"the stable set of the saddle equals the boundary of each of the two attracting-well basins",
            "stable_energy":f"H>{c0} on the stable manifold except at the saddle",
            "unstable_energy":f"H<{c0} on both nonconstant unstable branches; each tends to its corresponding well",
            "known_basin_subsets":[f"H<{c0} and q>0: positive well",f"H<{c0} and q<0: negative well"],
            "adjacent_arc_enclosure":{"radius_squared":str(radius),"conditions":[f"0<q**2<={radius}","q*p<0",f"({inner})*abs(q)<=abs(p)<=({rate})*abs(q)",f"H>{c0}"]},
            "arc_scope":"only the two arcs continued from the local stable graph to their first |q|=radius intersections; other global returns are not enclosed",
            "cubic_coefficient_for":"u(q)=-p(q)=stable_rate*q+cubic_coefficient*q**3+o(q**3)",
            "cubic_coefficient":str(cubic),
            "comparison_proof":"upper residual b*q**3>0 and lower residual q*(-a/2+b*q**2)<=0 on 0<q<=radius; positive lower graph bound gives continuation"})

    def run(self):
        for rec in self.cert["quadratics"]:self.quadratic(rec)
        require(len(self.cert["probabilities"])<=1,"duplicate probability proof")
        for rec in self.cert["probabilities"]:self.probability(rec)
        expected_pairs=set()
        for i,task in enumerate(self.spec["tasks"]):
            if task["kind"]=="decompose":
                expected_pairs.update(itertools.product(task["functionals"],task["fields"]))
        actual_pairs=set()
        for rec in self.cert["flows"]:
            require(isinstance(rec,dict),"flow record must be a dictionary")
            pair=(rec.get("functional"),rec.get("field"))
            require(pair in expected_pairs and pair not in actual_pairs,"unexpected or duplicate flow record")
            self.flow(rec);actual_pairs.add(pair)
        require(actual_pairs==expected_pairs,"decomposition certificate coverage is incomplete")
        for i,task in enumerate(self.spec["tasks"]):
            if task["kind"]=="decompose" and task["fields"]:self.covered.add(i)
        require(self.covered==set(range(len(self.spec["tasks"]))),f"uncovered tasks: {sorted(set(range(len(self.spec['tasks'])))-self.covered)}")
        require(self.obligations,"empty proof has no checked obligations")
        return {"accepted":True,"schema":"cg-check/1","spec_sha256":self.cert["spec_sha256"],
                "covered_tasks":sorted(self.covered),"obligations":self.obligations,
                "trusted_mathematics":["exact symbolic algebra","complete rational polynomial root enumeration",
                    "quadratic parameter sign partition","finite probability marginal identities",
                    "-log(t)>=1-t and its equality case","planar linearization and finite-dimensional Lyapunov/LaSalle theorems",
                    "stable-manifold and scalar comparison theorems under verified two-well quartic hypotheses"]}


def check(spec: dict, cert: dict) -> dict:
    """Return checked obligations, or raise CheckError; no failure is acceptance."""
    try:
        return Proof(spec,cert).run()
    except CheckError:
        raise
    except (TypeError,ValueError,KeyError,IndexError,AttributeError,NotImplementedError,S.PolynomialError) as exc:
        raise CheckError(f"unsupported or malformed proof: {type(exc).__name__}: {exc}") from exc


def main(argv=None):
    argv=sys.argv[1:] if argv is None else argv
    if len(argv)!=2:
        print(json.dumps({"accepted":False,"error":"usage: python checker.py SPEC.json CERT.json"}))
        return 1
    try:
        def reject_duplicates(pairs):
            obj={}
            for key,value in pairs:
                if key in obj:raise CheckError(f"duplicate JSON key {key!r}")
                obj[key]=value
            return obj
        with open(argv[0],encoding="utf-8") as handle:spec=json.load(handle,object_pairs_hook=reject_duplicates)
        with open(argv[1],encoding="utf-8") as handle:cert=json.load(handle,object_pairs_hook=reject_duplicates)
        result=check(spec,cert)
        print(json.dumps(result,sort_keys=True,indent=2))
        return 0
    except (CheckError,OSError,json.JSONDecodeError) as exc:
        print(json.dumps({"accepted":False,"error":str(exc)},sort_keys=True))
        return 1


if __name__=="__main__":
    sys.exit(main())
