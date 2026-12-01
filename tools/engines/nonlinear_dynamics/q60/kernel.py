"""Shared symbolic primitives; mathematical query handlers never inspect world names."""
import sympy as sp
from symbolic import symbol_table, parse_expr, normal, validate_raw_domains
from intervals import evaluate


class Unsupported(ValueError):
    """A disclosed finite inference/search vocabulary cannot certify an obligation."""


class Kernel:
    def __init__(self,spec,disabled=()):
        self.symbols=symbol_table(spec)
        try:validate_raw_domains(spec,self.symbols)
        except ValueError as exc:raise Unsupported(str(exc)) from exc
        self.disabled=frozenset(disabled)
        unknown=self.disabled-{'differentiate','eliminate','nullspace','interval'}
        if unknown: raise ValueError('unknown primitive ablation: '+','.join(sorted(unknown)))
        self.trace=[]

    def p(self,text): return parse_expr(text,self.symbols)
    def s(self,expr): return sp.sstr(expr)
    def normal(self,expr): return normal(expr)

    def _use(self,name):
        if name in self.disabled: raise Unsupported('shared primitive disabled: '+name)

    def identity(self,lhs,rhs):
        if normal(lhs-rhs)!=0: raise ValueError('false proposed identity: '+str(lhs-rhs))
        self.trace.append({'op':'identity','lhs':self.s(lhs),'rhs':self.s(rhs)})

    def differentiate(self,expr,var):
        self._use('differentiate')
        result=normal(sp.diff(expr,var))
        self.trace.append({'op':'differentiate','expression':self.s(expr),'variable':str(var),'result':self.s(result)})
        return result

    def nullspace(self,matrix):
        self._use('nullspace')
        matrix=sp.Matrix(matrix)
        generators=sorted(set().union(*(e.free_symbols for e in matrix)),key=str)
        if not all(e.is_rational_function(*generators) if generators else e.is_Rational for e in matrix):
            raise Unsupported('nullspace coefficient vocabulary is rational functions over QQ')
        basis=matrix.nullspace()
        self.trace.append({'op':'nullspace','matrix':[[self.s(x) for x in row] for row in matrix.tolist()],
                           'basis':[[self.s(x) for x in vector] for vector in basis],
                           'field_generators':list(map(str,generators)),
                           'specialization':'generic_only' if generators else 'constant_matrix'})
        return basis

    def groebner(self,polynomials,variables):
        self._use('eliminate')
        variables=list(variables)
        actual=set().union(*(p.free_symbols for p in polynomials)) if polynomials else set()
        omitted=actual-set(variables)
        if omitted:
            raise ValueError('include every parameter in the polynomial variable list: '+str(sorted(map(str,omitted))))
        gb=sp.groebner(polynomials,*variables,order='lex',domain=sp.QQ)
        self.trace.append({'op':'eliminate','polynomials':[self.s(p) for p in polynomials],
                           'variables':[str(v) for v in variables],'basis':[self.s(p.as_expr()) for p in gb.polys]})
        return gb

    def interval(self,expr,bounds=None):
        self._use('interval')
        bounds={str(n):[str(x) for x in pair] for n,pair in (bounds or {}).items()}
        result=evaluate(expr,bounds)
        self.trace.append({'op':'interval','expression':self.s(expr),'bounds':bounds,'result':[str(x) for x in result]})
        return result
