"""Small, non-evaluating arithmetic grammar for raw mathematical specifications."""
import ast
import json
import hashlib
import re
import sympy as sp

FUNCTIONS = {'log': sp.log, 'exp': sp.exp, 'sin': sp.sin, 'cos': sp.cos,
             'sqrt': sp.sqrt, 'Abs': sp.Abs, 'Max': sp.Max, 'Min': sp.Min}
CONSTANTS = {'pi': sp.pi, 'E': sp.E, 'oo': sp.oo}
ASSUMPTIONS = {'real', 'positive', 'nonnegative', 'negative', 'nonzero', 'integer'}


def symbol_table(spec):
    declarations = spec.get('symbols', {})
    if not isinstance(declarations, dict) or len(declarations) > 64:
        raise ValueError('symbols must be a mapping of at most 64 declarations')
    result = {}
    for name, flags in declarations.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', name) or name in FUNCTIONS or name in CONSTANTS:
            raise ValueError('invalid or reserved symbol name')
        if not isinstance(flags, dict) or set(flags) - ASSUMPTIONS or any(type(v) is not bool for v in flags.values()):
            raise ValueError('unsupported symbol assumption')
        if flags.get('real',True) is not True:
            raise ValueError('this real-continuous vocabulary requires real symbols')
        result[name] = sp.Symbol(name, **({'real': True} | flags))
    return result


def parse_expr(text, symbols):
    if isinstance(text, int) and not isinstance(text, bool):
        return sp.Integer(text)
    if not isinstance(text, str) or len(text) > 100000:
        raise ValueError('expression must be an arithmetic string')
    try:
        tree = ast.parse(text, mode='eval')
    except (SyntaxError, RecursionError) as exc:
        raise ValueError('invalid arithmetic expression') from exc
    if sum(1 for _ in ast.walk(tree)) > 30000:
        raise ValueError('expression too large')

    def walk(node):
        if isinstance(node, ast.Constant) and type(node.value) is int:
            return sp.Integer(node.value)
        if isinstance(node, ast.Name):
            if node.id in symbols:
                return symbols[node.id]
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError('undeclared symbol: ' + node.id)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = walk(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        if isinstance(node, ast.BinOp):
            a, b = walk(node.left), walk(node.right)
            if isinstance(node.op, ast.Add): return a + b
            if isinstance(node.op, ast.Sub): return a - b
            if isinstance(node.op, ast.Mult): return a * b
            if isinstance(node.op, ast.Div):
                if b == 0: raise ValueError('zero denominator')
                return a / b
            if isinstance(node.op, ast.Pow): return a ** b
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in FUNCTIONS and not node.keywords:
            return FUNCTIONS[node.func.id](*[walk(arg) for arg in node.args])
        raise ValueError('expression syntax is outside the arithmetic grammar')

    result = walk(tree.body)
    if result.has(sp.zoo, sp.nan):
        raise ValueError('undefined arithmetic expression')
    return result


def normal(expr):
    return sp.factor(sp.trigsimp(sp.simplify(expr)))


def validate_raw_domains(spec,symbols):
    """Prove definedness before arithmetic cancellation can erase a singularity."""
    from intervals import evaluate
    assumptions=[]
    for text in spec.get('positive',[]):assumptions.append(sp.Q.positive(parse_expr(text,symbols)))
    for item in spec.get('domain',[]):
        if isinstance(item,dict) and item.get('relation')=='>0':assumptions.append(sp.Q.positive(parse_expr(item['expression'],symbols)))
    numeric_bounds=dict(spec.get('parameter_bounds',{}))
    domain_key='domain' if spec.get('kind')=='convex' else 'parameter_domain'
    coordinate=spec.get('variable') if spec.get('kind')=='convex' else spec.get('parameter')
    domain=spec.get(domain_key)
    if coordinate in symbols and isinstance(domain,list) and len(domain)==2 and all(not isinstance(v,dict) for v in domain):
        low=None if domain[0] is None else parse_expr(domain[0],symbols)
        high=None if domain[1] is None else parse_expr(domain[1],symbols)
        if low is not None and low.is_positive:assumptions.append(sp.Q.positive(symbols[coordinate]))
        elif low is not None and low.is_nonnegative:assumptions.append(sp.Q.nonnegative(symbols[coordinate]))
        if high is not None and high.is_negative:assumptions.append(sp.Q.negative(symbols[coordinate]))
        elif high is not None and high.is_nonpositive:assumptions.append(sp.Q.nonpositive(symbols[coordinate]))
        if low is not None and high is not None and low.is_Rational and high.is_Rational:numeric_bounds[coordinate]=[str(low),str(high)]
    context=sp.And(*assumptions)
    def prove(value,relation):
        predicate={'positive':sp.Q.positive,'nonnegative':sp.Q.nonnegative,'nonzero':sp.Q.nonzero}[relation]
        try:
            if sp.ask(predicate(value),context) is True:return True
        except (TypeError,ValueError):pass
        try:
            low,high=evaluate(value,numeric_bounds)
            return low>0 if relation=='positive' else low>=0 if relation=='nonnegative' else low>0 or high<0
        except (TypeError,ValueError,KeyError):return False
    raw=[]
    for name in ['equations','curve','p']:raw.extend(spec.get(name,[]))
    if 'expression' in spec:raw.append(spec['expression'])
    raw.extend(spec.get('positive',[]))
    for text in raw:
        syntax=ast.parse(str(text),mode='eval')
        def expression(node):return parse_expr(ast.unparse(node),symbols)
        for node in ast.walk(syntax):
            if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Div):
                value=expression(node.right)
                if not prove(value,'nonzero'):raise ValueError('raw denominator is not proved nonzero on the stated domain: '+ast.unparse(node.right))
            if isinstance(node,ast.BinOp) and isinstance(node.op,ast.Pow):
                base,exponent=expression(node.left),expression(node.right)
                if exponent.is_integer:
                    if exponent.is_nonnegative is not True and not prove(base,'nonzero'):raise ValueError('raw negative or sign-unknown integer power has an unguarded zero base')
                elif not (prove(base,'positive') or (prove(base,'nonnegative') and prove(exponent,'positive'))):
                    raise ValueError('real-power domain is not certified before simplification')
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ['log','sqrt']:
                if len(node.args)!=1:raise ValueError('unary analytic function required')
                if not prove(expression(node.args[0]),'positive' if node.func.id=='log' else 'nonnegative'):
                    raise ValueError('raw analytic function leaves its real domain')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def digest(value):
    return hashlib.sha256(canonical(value).encode()).hexdigest()
