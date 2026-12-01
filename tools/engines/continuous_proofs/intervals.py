"""Exact rational enclosures. Floating-point arithmetic is not used here."""
from fractions import Fraction
from functools import lru_cache
import sympy as sp


def _series(y, terms):
    z=(y-1)/(y+1)
    total=2*sum((z**(2*k+1)/Fraction(2*k+1) for k in range(terms)),Fraction(0))
    remainder=2*z**(2*terms+1)/(Fraction(2*terms+1)*(1-z*z))
    return total,total+remainder


@lru_cache(maxsize=8192)
def log_bounds(x, terms=40):
    x=Fraction(x)
    if x<=0 or terms<1:raise ValueError('logarithm needs x>0 and at least one series term')
    k=0;y=x
    while y>=2:y/=2;k+=1
    while y<1:y*=2;k-=1
    lo,hi=_series(y,terms);a,b=_series(Fraction(2),terms)
    if k>=0:return lo+k*a,hi+k*b
    return lo+k*b,hi+k*a


def add(a,b): return a[0]+b[0],a[1]+b[1]


def mul(a,b):
    products=[x*y for x in a for y in b]
    return min(products),max(products)


def inverse(a):
    if a[0]<=0<=a[1]:raise ValueError('interval denominator meets zero')
    return 1/a[1],1/a[0]


def evaluate(expr,terms=40):
    if expr.is_Rational:
        v=Fraction(int(expr.p),int(expr.q));return v,v
    if expr.func is sp.Add:
        ans=(Fraction(0),Fraction(0))
        for value in expr.args:ans=add(ans,evaluate(value,terms))
        return ans
    if expr.func is sp.Mul:
        ans=(Fraction(1),Fraction(1))
        for value in expr.args:ans=mul(ans,evaluate(value,terms))
        return ans
    if expr.func is sp.Pow and expr.exp.is_Integer:
        base=evaluate(expr.base,terms);exponent=int(expr.exp)
        if exponent<0:base=inverse(base);exponent=-exponent
        ans=(Fraction(1),Fraction(1))
        for _ in range(exponent):ans=mul(ans,base)
        return ans
    if expr.func is sp.log and expr.args[0].is_Rational:
        v=expr.args[0];return log_bounds(Fraction(int(v.p),int(v.q)),terms)
    if expr.func.__name__=='xlogx' and expr.args[0].is_Rational:
        value=expr.args[0]
        if value==0:return Fraction(0),Fraction(0)
        v=Fraction(int(value.p),int(value.q));return mul((v,v),log_bounds(v,terms))
    raise ValueError('interval evaluation requires a closed rational-logarithmic expression')


def interval_text(bounds):return [str(x) for x in bounds]
