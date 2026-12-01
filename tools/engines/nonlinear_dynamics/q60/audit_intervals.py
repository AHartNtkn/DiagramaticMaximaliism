#!/usr/bin/env python3
"""Independent finer-precision rational audit of every interval trace; no sibling imports."""
import argparse
import ast
import json
from fractions import Fraction as Q
from pathlib import Path
import sympy as S


def read_expr(text):
    funcs={'log':S.log,'sqrt':S.sqrt,'Abs':S.Abs,'Max':S.Max,'Min':S.Min,'sin':S.sin,'cos':S.cos,'exp':S.exp}
    def read(n):
        if isinstance(n,ast.Constant) and type(n.value) is int:return S.Integer(n.value)
        if isinstance(n,ast.Name):return {'pi':S.pi,'E':S.E}.get(n.id,S.Symbol(n.id,real=True))
        if isinstance(n,ast.UnaryOp) and type(n.op) in (ast.USub,ast.UAdd):return (-1 if type(n.op) is ast.USub else 1)*read(n.operand)
        if isinstance(n,ast.BinOp):
            a,b=read(n.left),read(n.right)
            if type(n.op) is ast.Add:return a+b
            if type(n.op) is ast.Sub:return a-b
            if type(n.op) is ast.Mult:return a*b
            if type(n.op) is ast.Div:return a/b
            if type(n.op) is ast.Pow:return a**b
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in funcs and not n.keywords:
            return funcs[n.func.id](*map(read,n.args))
        raise ValueError('invalid audit expression')
    return read(ast.parse(str(text),mode='eval').body)


def log_enclose(r):
    if r<=0:raise ValueError('nonpositive logarithm')
    exponent=r.numerator.bit_length()-r.denominator.bit_length()
    mantissa=r/(Q(2)**exponent)
    if mantissa<1:exponent-=1;mantissa*=2
    if mantissa>=2:exponent+=1;mantissa/=2
    def series(t):
        z=(t-1)/(t+1)
        powers=[z**(2*i+1) for i in range(72)]
        lower=2*sum((power/Q(2*i+1) for i,power in enumerate(powers)),Q(0))
        tail=2*z**145/(145*(1-z*z))
        return lower,lower+tail
    a,b=series(mantissa);c,d=series(Q(2))
    lo,hi=sorted([exponent*c,exponent*d])
    return a+lo,b+hi


def root_enclose(x,degree):
    if x<0:raise ValueError('negative root')
    def integer_floor(value):
        lo,hi=0,1<<((value.bit_length()+degree-1)//degree+1)
        while lo+1<hi:
            mid=(lo+hi)//2
            if mid**degree<=value:lo=mid
            else:hi=mid
        return lo
    numerator,denominator=integer_floor(x.numerator),integer_floor(x.denominator)
    if numerator**degree==x.numerator and denominator**degree==x.denominator:
        exact=Q(numerator,denominator);return exact,exact
    scale=2**104
    value=x.numerator*scale**degree//x.denominator
    low,high=0,1<<((value.bit_length()+degree-1)//degree+1)
    while low+1<high:
        mid=(low+high)//2
        if mid**degree<=value:low=mid
        else:high=mid
    lo=Q(low,scale)
    return (lo,lo) if lo**degree==x else (lo,Q(high,scale))


def enclose(expr,bounds):
    def mul(a,b):
        q=[x*y for x in a for y in b];return min(q),max(q)
    def power(a,n):
        if n<0:
            l,h=power(a,-n)
            if l<=0<=h:raise ValueError('pole')
            return 1/h,1/l
        if n==0:return Q(1),Q(1)
        vals=[a[0]**n,a[1]**n]
        if n%2==0 and a[0]<=0<=a[1]:vals.append(Q(0))
        return min(vals),max(vals)
    if expr.is_Rational:
        r=Q(int(expr.p),int(expr.q));return r,r
    if expr.is_Symbol:return tuple(Q(x) for x in bounds[str(expr)])
    if expr.func==S.Add:
        vals=[enclose(x,bounds) for x in expr.args]
        return sum((x[0] for x in vals),Q(0)),sum((x[1] for x in vals),Q(0))
    if expr.func==S.Mul:
        r=(Q(1),Q(1))
        for x in expr.args:r=mul(r,enclose(x,bounds))
        return r
    if expr.func==S.Pow:
        value=enclose(expr.base,bounds)
        if expr.exp.is_Integer:return power(value,int(expr.exp))
        if not expr.exp.is_Rational:raise ValueError('nonrational power')
        roots=(root_enclose(value[0],int(expr.exp.q))[0],root_enclose(value[1],int(expr.exp.q))[1])
        return power(roots,int(expr.exp.p))
    if expr.func==S.log:
        low,high=enclose(expr.args[0],bounds);return log_enclose(low)[0],log_enclose(high)[1]
    if expr.func==S.Abs:
        l,h=enclose(expr.args[0],bounds);vals=[abs(l),abs(h)]
        if l<=0<=h:vals.append(Q(0))
        return min(vals),max(vals)
    if expr.func in (S.Min,S.Max):
        op=min if expr.func==S.Min else max;vals=[enclose(x,bounds) for x in expr.args]
        return op(x[0] for x in vals),op(x[1] for x in vals)
    raise ValueError('unsupported audit operation '+str(expr))


def audit(path):
    cert=json.loads(Path(path).read_text());count=0
    for record in cert.get('trace',[]):
        if record['op']!='interval':continue
        observed=enclose(read_expr(record['expression']),record['bounds'])
        declared=tuple(map(Q,record['result']))
        if not declared[0]<=observed[0]<=observed[1]<=declared[1]:
            raise ValueError('independent interval audit failed for '+record['expression'])
        count+=1
    return count


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('files',nargs='*');parser.add_argument('--out')
    args=parser.parse_args()
    files=[Path(x) for x in args.files] or sorted((Path(__file__).resolve().parent/'artifacts').glob('*.certificate.json'))
    report={'status':'passed','algorithm':'72-term rational log series; 104-bit roots; no sibling imports',
            'files':{p.name:audit(p) for p in files}}
    report['intervals']=sum(report['files'].values())
    text=json.dumps(report,indent=2,sort_keys=True)
    if args.out:
        Path(args.out).parent.mkdir(parents=True,exist_ok=True)
        Path(args.out).write_text(text+'\n')
    print(text)


if __name__=='__main__':main()
