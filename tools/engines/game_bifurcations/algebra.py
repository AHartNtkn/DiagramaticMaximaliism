"""Real algebraic numbers using rational polynomial and Sturm arithmetic only.

A field is specified by a square-free polynomial and a rational interval
isolating one real root. Producers use irreducible polynomials; every inverse
is nevertheless checked by the extended Euclidean algorithm.
"""
from fractions import Fraction as F
from functools import total_ordering

def trim(a):
    a=list(map(F,a))
    while len(a)>1 and a[-1]==0:
        a.pop()
    return tuple(a or [F(0)])

def add(a,b):
    return trim([(a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0)
                 for i in range(max(len(a),len(b)))])

def neg(a):
    return tuple(-x for x in a)

def mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            out[i+j]+=x*y
    return trim(out)

def divmod_poly(a,b):
    a=list(trim(a)); b=trim(b)
    if b==(F(0),):
        raise ZeroDivisionError('zero polynomial')
    q=[F(0)]*max(1,len(a)-len(b)+1)
    while len(a)>=len(b) and any(a):
        j=len(a)-len(b); c=a[-1]/b[-1]; q[j]+=c
        for i,x in enumerate(b):
            a[i+j]-=c*x
        a=list(trim(a))
    return trim(q),trim(a)

def gcd(a,b):
    a=trim(a); b=trim(b)
    while any(b):
        a,b=b,divmod_poly(a,b)[1]
    return tuple(x/a[-1] for x in a) if any(a) else a

def derivative(a):
    return trim([i*a[i] for i in range(1,len(a))])

def evaluate(a,x):
    out=F(0)
    for c in reversed(a):
        out=out*x+c
    return out

def sturm(a):
    a=trim(a)
    if len(a)<2:
        return [a]
    a=divmod_poly(a,gcd(a,derivative(a)))[0]
    chain=[a,derivative(a)]
    while any(chain[-1]):
        rem=neg(divmod_poly(chain[-2],chain[-1])[1])
        if not any(rem):
            break
        chain.append(rem)
    return chain

def variations(chain,x):
    signs=[]
    for a in chain:
        y=evaluate(a,x)
        if y:
            signs.append(1 if y>0 else -1)
    return sum(a!=b for a,b in zip(signs,signs[1:]))

def root_count(a,lo,hi):
    if not lo<hi:
        raise ValueError('root interval must be ordered')
    if not evaluate(a,lo) or not evaluate(a,hi):
        raise ValueError('root interval endpoints must not be roots')
    chain=sturm(a)
    return variations(chain,lo)-variations(chain,hi)

def inverse_mod(a,p):
    r0,r1=p,trim(a)
    s0,s1=(F(0),),(F(1),)
    while any(r1):
        q,r=divmod_poly(r0,r1)
        r0,r1=r1,r
        s0,s1=s1,add(s0,neg(mul(q,s1)))
    if len(r0)!=1 or r0[0]==0:
        raise ZeroDivisionError('noninvertible algebraic denominator')
    return divmod_poly(tuple(x/r0[0] for x in s0),p)[1]

def interval_value(p,lo,hi):
    low=high=F(0)
    for c in reversed(p):
        bounds=(low*lo,low*hi,high*lo,high*hi)
        low=min(bounds)+c; high=max(bounds)+c
    return low,high

class RealField:
    def __init__(self,polynomial,lo,hi):
        self.p=trim(polynomial)
        if len(self.p)<2:
            raise ValueError('nonconstant defining polynomial required')
        self.p=tuple(x/self.p[-1] for x in self.p)
        self.original_lo,self.original_hi=F(lo),F(hi)
        if root_count(self.p,self.original_lo,self.original_hi)!=1:
            raise ValueError('interval must isolate exactly one real root')
        if len(gcd(self.p,derivative(self.p)))>1:
            raise ValueError('defining polynomial must be square-free')
        self.lo,self.hi=self.original_lo,self.original_hi
        self.chain=sturm(self.p)
        self.sign_cache={}

    def generator(self):
        return Element(self,[0,1])

    def element(self,coefficients):
        return Element(self,coefficients)

    def refine(self):
        if self.lo==self.hi:
            return
        mid=(self.lo+self.hi)/2
        if evaluate(self.p,mid)==0:
            self.lo=self.hi=mid
        elif variations(self.chain,self.lo)-variations(self.chain,mid)==1:
            self.hi=mid
        else:
            self.lo=mid

    def sign(self,coefficients):
        c=divmod_poly(coefficients,self.p)[1]
        if c in self.sign_cache:
            return self.sign_cache[c]
        if not any(c):
            result=0
        elif len(c)==1:
            result=1 if c[0]>0 else -1
        else:
            common=gcd(self.p,c)
            if len(common)>1 and (self.lo==self.hi and evaluate(common,self.lo)==0
                     or self.lo<self.hi and root_count(common,self.lo,self.hi)==1):
                result=0
            else:
                while True:
                    lo,hi=interval_value(c,self.lo,self.hi)
                    if lo>0:
                        result=1; break
                    if hi<0:
                        result=-1; break
                    if self.lo==self.hi:
                        result=0; break
                    self.refine()
        self.sign_cache[c]=result
        return result

    def to_json(self):
        return {'polynomial':list(map(str,self.p)),
                'interval':[str(self.original_lo),str(self.original_hi)]}

@total_ordering
class Element:
    def __init__(self,field,coefficients):
        self.field=field
        self.c=divmod_poly(trim(coefficients),field.p)[1]

    def _coerce(self,other):
        if isinstance(other,Element):
            if other.field is not self.field and other.field.to_json()!=self.field.to_json():
                raise ValueError('arithmetic between distinct root specifications')
            return other
        return Element(self.field,[F(other)])

    def __add__(self,other):
        other=self._coerce(other)
        return Element(self.field,add(self.c,other.c))
    __radd__=__add__

    def __neg__(self):
        return Element(self.field,neg(self.c))

    def __sub__(self,other):
        return self+-self._coerce(other)

    def __rsub__(self,other):
        return self._coerce(other)+-self

    def __mul__(self,other):
        other=self._coerce(other)
        return Element(self.field,mul(self.c,other.c))
    __rmul__=__mul__

    def __truediv__(self,other):
        other=self._coerce(other)
        if other==0:
            raise ZeroDivisionError('zero algebraic denominator')
        return Element(self.field,mul(self.c,inverse_mod(other.c,self.field.p)))

    def __rtruediv__(self,other):
        return self._coerce(other)/self

    def __pow__(self,n):
        if not isinstance(n,int):
            return NotImplemented
        if n<0:
            return (1/self)**(-n)
        value=Element(self.field,[1]); base=self
        while n:
            if n&1:
                value*=base
            base*=base; n//=2
        return value

    def __eq__(self,other):
        try:
            other=self._coerce(other)
        except (TypeError,ValueError):
            return False
        return self.field.sign(add(self.c,neg(other.c)))==0

    def __lt__(self,other):
        return self.field.sign((self-self._coerce(other)).c)<0

    def __bool__(self):
        return self.field.sign(self.c)!=0

    def __abs__(self):
        return -self if self<0 else self

    def __repr__(self):
        return str(self.to_json())

    def to_json(self):
        if len(self.c)==1:
            return str(self.c[0])
        return {'field':self.field.to_json(),'coefficients':list(map(str,self.c))}

def decode(data):
    if isinstance(data,dict):
        f=data['field']
        return RealField(f['polynomial'],*f['interval']).element(data['coefficients'])
    return F(data)
