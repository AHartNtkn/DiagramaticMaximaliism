"""Reusable exact symbolic passes. There are no application identifiers here."""
from __future__ import annotations
import ast
import hashlib
import itertools
import json
from collections import defaultdict
import sympy as sp


class Unsupported(ValueError):
    """The rule vocabulary does not justify a requested derivation."""


class xlogx(sp.Function):
    @classmethod
    def eval(cls, value):
        if value == 0:
            return sp.S.Zero
        if value.is_number and value.is_positive:
            return value * sp.log(value)

    def fdiff(self, argindex=1):
        if argindex != 1:
            raise ValueError('xlogx has one argument')
        return sp.log(self.args[0]) + 1


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=True).encode()).hexdigest()


def text(expr):
    return sp.sstr(expr)


def matrix_text(matrix):
    return [[text(x) for x in row] for row in matrix.tolist()]


class Language:
    """Closed arithmetic grammar with explicit entropy semantics."""
    def __init__(self, spec):
        if spec.get('schema') != 'cg/1':
            raise ValueError('schema must be cg/1')
        names = spec.get('states', []) + spec.get('parameters', [])
        if not names or len(names) != len(set(names)):
            raise ValueError('state and parameter names must be distinct')
        for name in names:
            if not isinstance(name, str) or not name.isidentifier() or name.startswith('_'):
                raise ValueError('invalid symbol name')
        self.spec = spec
        self.symbols = {name: sp.Symbol(name, real=True) for name in names}
        self.probability = spec.get('probability')
        self.marginal_indices = {}
        if self.probability:
            axes = self.probability['axes']
            shape = self.probability['shape']
            coords = self.probability['coordinates']
            if len(axes) != len(shape) or len(set(axes)) != len(axes):
                raise ValueError('invalid probability axes')
            outcomes = list(itertools.product(*(range(n) for n in shape)))
            if len(outcomes) != len(coords) or not set(coords) <= set(names):
                raise ValueError('probability shape does not match coordinates')
            for size in range(1, len(axes)+1):
                for subset in itertools.combinations(sorted(axes), size):
                    groups = defaultdict(list)
                    positions = [axes.index(a) for a in subset]
                    for i, outcome in enumerate(outcomes):
                        groups[tuple(outcome[j] for j in positions)].append(i)
                    self.marginal_indices[','.join(subset)] = [groups[k] for k in sorted(groups)]

    def symbol(self, name):
        if name not in self.symbols:
            self.symbols[name] = sp.Symbol(name, real=True)
        return self.symbols[name]

    def parse(self, source, extra=()):
        if isinstance(source, int) and not isinstance(source, bool):
            return sp.Integer(source)
        if not isinstance(source, str):
            raise ValueError('expressions must be strings or integers')
        local = dict(self.symbols)
        for name in extra:
            local[name] = sp.Symbol(name, real=True)
        try:
            tree = ast.parse(source, mode='eval').body
        except (SyntaxError, ValueError) as exc:
            raise ValueError('invalid expression syntax') from exc

        def walk(node):
            if isinstance(node, ast.Constant) and type(node.value) is int:
                return sp.Integer(node.value)
            if isinstance(node, ast.Name) and node.id in local:
                return local[node.id]
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
                v = walk(node.operand)
                return v if isinstance(node.op, ast.UAdd) else -v
            if isinstance(node, ast.BinOp):
                a, b = walk(node.left), walk(node.right)
                if isinstance(node.op, ast.Add): return a+b
                if isinstance(node.op, ast.Sub): return a-b
                if isinstance(node.op, ast.Mult): return a*b
                if isinstance(node.op, ast.Div):
                    if b == 0: raise ValueError('division by zero')
                    return a/b
                if isinstance(node.op, ast.Pow) and b.is_Rational:
                    return a**b
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
                name = node.func.id
                if name == 'H' and self.probability:
                    if not node.args or not all(isinstance(x, ast.Name) for x in node.args):
                        raise ValueError('H takes named probability axes')
                    axes = [x.id for x in node.args]
                    if len(axes) != len(set(axes)) or not set(axes) <= set(self.probability['axes']):
                        raise ValueError('unknown or repeated entropy axis')
                    return self.entropy(','.join(sorted(axes)))
                funcs = {'sqrt':sp.sqrt, 'log':sp.log, 'sin':sp.sin, 'cos':sp.cos, 'xlogx':xlogx}
                if name in funcs and len(node.args) == 1:
                    return funcs[name](walk(node.args[0]))
            raise ValueError('expression is outside the safe arithmetic grammar')
        return walk(tree)

    def comparison(self, source):
        node = ast.parse(source, mode='eval').body
        if not isinstance(node, ast.Compare) or len(node.ops) != 1:
            raise ValueError('domain constraints are single comparisons')
        lhs, rhs = self.parse(ast.unparse(node.left)), self.parse(ast.unparse(node.comparators[0]))
        ops = {ast.Gt:sp.Gt, ast.GtE:sp.Ge, ast.Lt:sp.Lt, ast.LtE:sp.Le, ast.Eq:sp.Eq, ast.NotEq:sp.Ne}
        if type(node.ops[0]) not in ops: raise ValueError('invalid comparison')
        return ops[type(node.ops[0])](lhs, rhs, evaluate=False)

    def marginal(self, key, values=None):
        if values is None:
            values = [self.symbols[x] for x in self.probability['coordinates']]
        return [sum((values[i] for i in group), sp.S.Zero) for group in self.marginal_indices[key]]

    def entropy(self, key, values=None):
        return -sum((xlogx(x) for x in self.marginal(key, values)), sp.S.Zero)/sp.log(2)


class Passes:
    """The same algebra operations are invoked by every applicable adapter."""
    def __init__(self, disabled=()):
        self.disabled = set(disabled)
        self.trace = {'pullback':[], 'critical':[], 'levels':[], 'differentiate':[], 'symmetry':[]}

    def enabled(self, stage):
        return stage not in self.disabled

    def pullback(self, expr, mapping, ref):
        if not self.enabled('pullback'): return None
        self.trace['pullback'].append(ref)
        return sp.expand(expr.subs(mapping, simultaneous=True))

    def jet(self, expr, variables, ref):
        self.trace['differentiate'].append(ref)
        gradient = [sp.diff(expr, x) for x in variables]
        hessian = sp.hessian(expr, variables)
        return gradient, hessian

    def zero_locus(self, polynomials, variables, ref):
        if not self.enabled('critical'): return None
        self.trace['critical'].append(ref)
        return [sp.factor(p) for p in polynomials]

    def level(self, expr, coordinate, ref):
        if not self.enabled('levels'): return None
        self.trace['levels'].append(ref)
        return sp.expand(expr-coordinate)

    def symmetry(self, expr, mapping, ref):
        self.trace['symmetry'].append(ref)
        return sp.factor(expr.subs(mapping, simultaneous=True)-expr)


def real_conditions(expressions):
    """Sufficient exact branch conditions for real rational radicals."""
    conditions = []
    for expr in expressions:
        for power in sorted(expr.atoms(sp.Pow), key=sp.default_sort_key):
            exponent = power.exp
            if exponent.is_Rational and exponent.q % 2 == 0:
                condition = sp.Ge(power.base, 0)
                if condition is sp.S.false: return None
                if condition is not sp.S.true:
                    conditions.append(text(power.base)+' >= 0')
            if exponent.is_Rational and exponent < 0:
                condition = sp.Ne(power.base, 0)
                if condition is sp.S.false: return None
                if condition is not sp.S.true:
                    conditions.append(text(power.base)+' != 0')
        if expr.is_real is False: return None
    return sorted(set(conditions))
