"""Outward rational interval arithmetic. No floating point in proof computations."""
from fractions import Fraction as Q
from math import isqrt
import sympy as sp

LOG_TERMS = 48
ROOT_BITS = 80


def add(a,b): return a[0]+b[0], a[1]+b[1]


def mul(a,b):
    products = [x*y for x in a for y in b]
    return min(products), max(products)


def inverse(a):
    if a[0] <= 0 <= a[1]: raise ValueError('interval division crosses zero')
    return 1/a[1], 1/a[0]


def scale(a,c): return mul(a,(c,c))


def log_series(x, n=LOG_TERMS):
    if not 1 <= x <= 2: raise ValueError('log series input is not reduced')
    z=(x-1)/(x+1)
    partial=Q(0)
    power=z
    for j in range(n):
        partial += 2*power/(2*j+1)
        power *= z*z
    remainder=2*power/((2*n+1)*(1-z*z))
    return partial, partial+remainder


def log_bounds(x, n=LOG_TERMS):
    x=Q(x)
    if x <= 0: raise ValueError('logarithm requires positive argument')
    exponent=0
    while x >= 2:
        x /= 2
        exponent += 1
    while x < 1:
        x *= 2
        exponent -= 1
    return add(log_series(x,n),scale(log_series(Q(2),n),Q(exponent)))


def integer_root(n,k):
    if k == 2: return isqrt(n)
    if n < 2: return n
    low,high=0,1 << ((n.bit_length()+k-1)//k)
    while high-low>1:
        mid=(low+high)//2
        if mid**k <= n: low=mid
        else: high=mid
    return low


def root_bounds(x,k):
    x=Q(x)
    if x < 0: raise ValueError('root interval requires nonnegative argument')
    n,d=integer_root(x.numerator,k),integer_root(x.denominator,k)
    if n**k == x.numerator and d**k == x.denominator:
        return Q(n,d),Q(n,d)
    denom=1 << ROOT_BITS
    floor=integer_root((x.numerator*denom**k)//x.denominator,k)
    return Q(floor,denom),Q(floor+1,denom)


def integer_power(a,n):
    if n == 0: return Q(1),Q(1)
    if n < 0: return inverse(integer_power(a,-n))
    if n % 2 == 0:
        vals=(a[0]**n,a[1]**n)
        return (Q(0) if a[0] <= 0 <= a[1] else min(vals)),max(vals)
    return a[0]**n,a[1]**n


def evaluate(expr,bounds=None):
    bounds=bounds or {}
    def go(e):
        if e.is_Rational:
            value=Q(int(e.p),int(e.q)); return value,value
        if e.is_Symbol:
            if str(e) not in bounds: raise ValueError('interval missing bound for '+str(e))
            a,b=map(Q,bounds[str(e)])
            if a>b: raise ValueError('reversed interval')
            return a,b
        if e.is_Add:
            result=(Q(0),Q(0))
            for arg in e.args: result=add(result,go(arg))
            return result
        if e.is_Mul:
            result=(Q(1),Q(1))
            for arg in e.args: result=mul(result,go(arg))
            return result
        if e.is_Pow:
            a=go(e.base); power=e.exp
            if power.is_Integer: return integer_power(a,int(power))
            if power.is_Rational and a[0]>=0:
                low=root_bounds(a[0],int(power.q))[0]
                high=root_bounds(a[1],int(power.q))[1]
                return integer_power((low,high),int(power.p))
            raise ValueError('unsupported interval power')
        if e.func == sp.log:
            a=go(e.args[0]); return log_bounds(a[0])[0],log_bounds(a[1])[1]
        if e.func == sp.Abs:
            a=go(e.args[0])
            return (Q(0) if a[0]<=0<=a[1] else min(abs(a[0]),abs(a[1]))), max(abs(a[0]),abs(a[1]))
        if e.func in (sp.Max,sp.Min):
            parts=[go(arg) for arg in e.args]
            op=max if e.func==sp.Max else min
            return op(x[0] for x in parts),op(x[1] for x in parts)
        raise ValueError('unsupported exact interval expression: '+str(e))
    low,high=go(expr)
    if low==high:return low,high
    denominator=1 << ROOT_BITS
    lower=(low.numerator*denominator)//low.denominator
    upper=-((-high.numerator*denominator)//high.denominator)
    return Q(lower,denominator),Q(upper,denominator)
