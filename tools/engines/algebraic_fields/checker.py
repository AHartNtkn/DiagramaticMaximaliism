"""Standalone exact certificate verifier. Usage: python3 -I checker.py BUNDLE [--input INSTANCE]."""
import argparse
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
import json
from math import gcd, isqrt, lcm
from pathlib import Path
import sys

# Decimal serialization is part of the exact rational wire format.
sys.set_int_max_str_digits(0)

F = Fraction
ZERO = ()
ONE = (F(1),)


def check(condition, explanation):
    if not condition:
        raise ValueError(explanation)


def record(obj, required, optional=()):
    check(type(obj) is dict and set(required) <= set(obj) <= set(required) | set(optional),
          f"expected record with {required}, optional {optional}")


def array(data, length=None):
    check(type(data) is list and (length is None or len(data) == length), "array shape")
    return data


def integers(data, length=None):
    array(data, length)
    check(all(type(x) is int for x in data), "integer array required")
    return data


def rational(x):
    check(type(x) is str, "rational string required")
    r = F(x)
    check(str(r) == x, "noncanonical rational")
    return r


def load(path):
    def pairs(items):
        result = {}
        for key, value in items:
            check(key not in result, "duplicate key")
            result[key] = value
        return result

    def reject(token):
        raise ValueError(f"invalid numeric token {token}")

    return json.loads(Path(path).read_text(), object_pairs_hook=pairs,
                      parse_constant=reject, parse_float=reject)


def norm(p):
    p = tuple(p)
    size = len(p)
    while size and not p[size-1]:
        size -= 1
    return p[:size]


def padd(a, b):
    n = max(len(a), len(b))
    a, b = a+(0,)*(n-len(a)), b+(0,)*(n-len(b))
    return norm(x+y for x,y in zip(a,b))


def pmul(a, b):
    if not a or not b:
        return ZERO
    columns = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):
            columns[i+j] += x*y
    return norm(columns)


def neg(a):
    return tuple(-x for x in a)


def divide(a, b):
    check(b, "division by zero")
    if len(a) < len(b):
        return ZERO,a
    rem = list(a)
    q = [0]*(len(a)-len(b)+1)
    for i in reversed(range(len(q))):
        c = F(rem[i+len(b)-1], b[-1])
        q[i] = c
        for j,k in enumerate(b):
            rem[i+j] -= c*k
    return norm(q),norm(rem)


def peval(p, q):
    v = 0
    for c in reversed(p):
        v = v*q+c
    return v


def sturm_chain(p):
    d = norm(i*x for i,x in enumerate(p) if i)
    seq = [p]
    while d:
        r = divide(seq[-1], d)[1]
        seq.append(d)
        d = neg(r)
    return seq


def variations(seq, x):
    prev = None
    total = 0
    for p in seq:
        v = peval(p,x)
        if v:
            current = v > 0
            total += prev is not None and prev != current
            prev = current
    return total


def divides_mod(poly, monic, prime):
    work = list(poly)
    d = len(monic)-1
    for k in reversed(range(len(work)-d)):
        c = work[k+d] % prime
        for j,a in enumerate(monic):
            work[k+j] -= c*a
    return all(x % prime == 0 for x in work[:d])


def signed_divisors(k):
    check(k != 0, "cannot enumerate divisors of zero")
    k = abs(k)
    for i in range(1,isqrt(k)+1):
        if k%i == 0:
            yield i
            yield -i
            if i*i != k:
                yield k//i
                yield -(k//i)


def interpolated_factor(p, d, nodes):
    # If an integer factor exists, its sampled values divide p(t).
    # Each new divided difference must be integral at integer nodes.
    def extend(i, approximation, product_so_far):
        if i == d+1:
            return (len(approximation) == d+1 and p[-1] % approximation[-1] == 0
                    and not divide(p,approximation)[1])
        t = nodes[i]
        v = peval(p,t)
        guess = peval(approximation,t)
        weight = peval(product_so_far,t)
        next_product = pmul(product_so_far,(-t,1))
        for y in signed_divisors(v):
            if i == 0 and y < 0:
                continue
            c, remainder = divmod(y-guess,weight)
            if remainder:
                continue
            candidate = padd(approximation,norm(c*x for x in product_so_far))
            if extend(i+1,candidate,next_product):
                return True
        return False
    return extend(0,ZERO,(1,))


@lru_cache(maxsize=256)
def check_irred(p):
    n = len(p)-1
    if n == 1:
        return True
    den = lcm(*(a.denominator for a in p))
    raw = [int(a*den) for a in p]
    content = gcd(*raw)
    a = tuple(x//content for x in raw)
    if not a[0]:
        return False
    possible = set(range(1,n//2+1))
    for prime in (2,3,5,7,11):
        if a[-1] % prime == 0:
            continue
        if all(x % prime == 0 for x in a[:-1]) and a[0] % (prime*prime):
            return True
        # The leading coefficient stays nonzero mod prime. Any rational
        # factor must therefore retain degree and have a monic associate.
        for d in tuple(possible):
            if not any(divides_mod(a,terms+(1,),prime) for terms in product(range(prime), repeat=d)):
                possible.remove(d)
        if not possible:
            return True
    nodes = sorted(range(-n,n+1),key=lambda x: abs(peval(a,x)))
    if not peval(a,nodes[0]):
        return False
    return not any(interpolated_factor(a,d,nodes) for d in sorted(possible))


class OrderedField:
    def __init__(self, spec):
        record(spec,("polynomial","interval"))
        self.p = tuple(rational(x) for x in array(spec["polynomial"]))
        self.n = len(self.p)-1
        check(1 <= self.n <= 6 and self.p[-1] == 1, "invalid monic polynomial or degree")
        chain = sturm_chain(self.p)
        check(len(chain[-1]) == 1 and check_irred(self.p), "reducible defining polynomial")
        self.u,self.v = [rational(x) for x in array(spec["interval"],2)]
        check(self.u < self.v and peval(self.p,self.u)*peval(self.p,self.v) < 0 and
              variations(chain,self.u)-variations(chain,self.v) == 1, "invalid isolating interval")

    def parse(self,x):
        if type(x) is str:
            return norm([rational(x)])
        array(x)
        check(1 <= len(x) <= self.n, "element width")
        return norm(rational(a) for a in x)

    def element(self,x):
        # Certificate values are serialized canonically, including zero.
        e = self.parse(x)
        canonical = [str(a) for a in e] or ["0"]
        check(x == canonical, "certificate element is not canonical")
        return e

    def mul(self,a,b):
        c = list(pmul(a,b))
        while len(c) > self.n:
            k = len(c)-1-self.n
            v = c.pop()
            for j in range(self.n):
                c[k+j] -= v*self.p[j]
        return norm(c)

    def inverse(self,a):
        check(a,"inverse of zero")
        old,r = self.p,a
        s,t = ZERO,ONE
        while r:
            q,rem = divide(old,r)
            s,t = t,padd(s,neg(pmul(q,t)))
            old,r = r,rem
        check(len(old) == 1,"nonunit")
        return norm(c/old[0] for c in s)

    def sign(self,p):
        if not p:
            return 0
        # Independent interval-Horner enclosure. The range converges to
        # p(alpha), which is nonzero since p is a reduced nonzero residue.
        l,r = self.u,self.v
        left_negative = peval(self.p,l) < 0
        while True:
            low = high = 0
            for c in reversed(p):
                bounds = (low*l,low*r,high*l,high*r)
                low,high = min(bounds)+c,max(bounds)+c
            if low > 0:
                return 1
            if high < 0:
                return -1
            m = (l+r)/2
            pm = peval(self.p,m)
            if not pm:
                y = peval(p,m)
                return int(y > 0)-int(y < 0)
            if (pm < 0) == left_negative:
                l = m
            else:
                r = m


def matrix(raw, parse, rows=None, cols=None, empty=False):
    array(raw,rows)
    check(empty or raw, "empty matrix")
    if raw:
        array(raw[0])
        width = len(raw[0]) if cols is None else cols
        check(empty or width > 0,"empty row")
        return [[parse(x) for x in array(r,width)] for r in raw]
    return []


def trans(a):
    return list(map(list,zip(*a,strict=True)))


def eye(n):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def symmetric(m):
    check(len(m) > 0 and all(len(r) == len(m) for r in m) and m == trans(m),
          "symmetric square matrix required")
    return m


def inner(f,a,b):
    total = ZERO
    for x,y in zip(a,b,strict=True):
        total = padd(total,f.mul(x,y))
    return total


def multiply(f,a,b):
    return [[inner(f,r,c) for c in trans(b)] for r in a]


def rank(f,a):
    if not a:
        return 0
    m = [r[:] for r in a]
    k = 0
    for j in range(len(m[0])):
        i = next((i for i in range(k,len(m)) if m[i][j]), None)
        if i is None:
            continue
        m[k],m[i] = m[i],m[k]
        inv = f.inverse(m[k][j])
        for i in range(k+1,len(m)):
            coef = f.mul(m[i][j],inv)
            if coef:
                m[i] = [padd(x,neg(f.mul(coef,y))) for x,y in zip(m[i],m[k])]
        k += 1
    return k


def verify_ldl(f,m,c):
    if m:
        symmetric(m)
    n = len(m)
    record(c,("perm","L","D","blocks","inertia","kernel"))
    perm = integers(c["perm"],n)
    check(sorted(perm) == list(range(n)),"invalid permutation")
    L = matrix(c["L"],f.element,n,n,empty=(n == 0))
    D = matrix(c["D"],f.element,n,n,empty=(n == 0))
    check(D == trans(D),"D must be symmetric")
    check(all(L[i][i] == ONE for i in range(n)) and
          all(not L[i][j] for i in range(n) for j in range(i+1,n)), "invalid unit lower triangle")
    blocks = integers(c["blocks"])
    check(all(w in (1,2) for w in blocks) and sum(blocks) == n,"block partition")
    np = nn = nz = 0
    start = 0
    for w in blocks:
        end = start+w
        check(all(not D[i][j] for i in range(start,end) for j in range(end,n)), "cross-block entry")
        if w == 1:
            sign = f.sign(D[start][start])
            np += sign > 0
            nn += sign < 0
            nz += sign == 0
        else:
            i,j = start,start+1
            check(not L[j][i],"diagonal block of L must be identity")
            determinant = padd(f.mul(D[i][i],D[j][j]),neg(f.mul(D[i][j],D[j][i])))
            sd = f.sign(determinant)
            check(sd != 0,"singular two-dimensional pivot")
            if sd < 0:
                np += 1
                nn += 1
            elif f.sign(D[i][i]) > 0:
                np += 2
            else:
                nn += 2
        start = end
    check(integers(c["inertia"],3) == [np,nn,nz],"wrong inertia")
    check([[m[i][j] for j in perm] for i in perm] == multiply(f,multiply(f,L,D),trans(L)),
          "congruence failed")
    kernel = matrix(c["kernel"],f.element,nz,n,empty=True)
    check(all(not inner(f,row,vec) for row in m for vec in kernel) and rank(f,kernel) == nz,
          "invalid kernel basis")
    return [np,nn,nz],kernel


def family(f,raw):
    matrices = [symmetric(matrix(a,f.parse)) for a in array(raw)]
    check(matrices and all(len(m) == len(matrices[0]) for m in matrices), "matrix family dimensions")
    return matrices


def combination(f,matrices,y):
    n = len(matrices[0])
    return [[inner(f,[a[i][j] for a in matrices],y) for j in range(n)] for i in range(n)]


def elements(f,a,n):
    return [f.parse(x) for x in array(a,n)]


def verify_case(case):
    record(case,("id","kind","field","input","certificate"))
    check(type(case["id"]) is str and case["id"],"empty id")
    f = OrderedField(case["field"])
    kind,data,c = case["kind"],case["input"],case["certificate"]
    if kind == "field":
        record(data,("a","b"))
        record(c,("sum","difference","product","inverse","signs"))
        a,b = f.parse(data["a"]),f.parse(data["b"])
        check(f.element(c["sum"]) == padd(a,b) and f.element(c["difference"]) == padd(a,neg(b))
              and f.element(c["product"]) == f.mul(a,b),"incorrect operation")
        if a:
            check(f.mul(a,f.element(c["inverse"])) == ONE,"incorrect multiplicative inverse")
        else:
            check(c["inverse"] is None,"zero has no inverse")
        check(integers(c["signs"],2) == [f.sign(a),f.sign(b)],"incorrect signs")
    elif kind in ("matrix","lmi","dual"):
        if kind == "matrix":
            record(data,("matrix",))
            record(c,("ldl",))
            m = symmetric(matrix(data["matrix"],f.parse))
        elif kind == "lmi":
            record(data,("A","point"))
            record(c,("matrix","ldl"))
            matrices = family(f,data["A"])
            m = combination(f,matrices,[ONE]+elements(f,data["point"],len(matrices)-1))
        else:
            record(data,("B","b","multipliers"))
            record(c,("matrix","ldl","pairing"))
            matrices = family(f,data["B"])
            y = elements(f,data["multipliers"],len(matrices))
            b = elements(f,data["b"],len(matrices))
            m = combination(f,matrices,y)
            pair = inner(f,y,b)
            check(f.element(c["pairing"]) == pair and f.sign(pair) < 0, "invalid separating pairing")
        if kind != "matrix":
            check(matrix(c["matrix"],f.element) == m,"incorrect pencil evaluation")
        signs,_ = verify_ldl(f,m,c["ldl"])
        check(kind == "matrix" or signs[1] == 0,"PSD condition failed")
    elif kind == "facial":
        record(data,("B","b","steps"),("terminal",))
        record(c,("steps","terminal") if "terminal" in data else ("steps",))
        matrices = family(f,data["B"])
        b = elements(f,data["b"],len(matrices))
        v = eye(len(matrices[0]))
        steps = array(data["steps"])
        check(steps,"empty facial chain")
        for row,step in zip(steps,array(c["steps"],len(steps))):
            check(v[0],"no further proper face")
            record(step,("matrix","ldl","basis"))
            y = elements(f,row,len(matrices))
            check(not inner(f,y,b),"invalid face pairing")
            m = multiply(f,multiply(f,trans(v),combination(f,matrices,y)),v)
            check(matrix(step["matrix"],f.element) == m,"invalid compression")
            (np,nn,nz),kernel = verify_ldl(f,m,step["ldl"])
            check(np > 0 and nn == 0,"invalid exposing matrix")
            v = multiply(f,v,trans(kernel)) if kernel else [[] for _ in v]
            check(matrix(step["basis"],f.element,len(v),nz,empty=True) == v,"invalid next face basis")
        if "terminal" in data:
            terminal = c["terminal"]
            record(terminal,("matrix","ldl","pairing"))
            y = elements(f,data["terminal"],len(matrices))
            pair = inner(f,y,b)
            check(f.sign(pair) < 0 and f.element(terminal["pairing"]) == pair,"invalid terminal pairing")
            r = len(v[0])
            m = multiply(f,multiply(f,trans(v),combination(f,matrices,y)),v) if r else []
            check(matrix(terminal["matrix"],f.element,r,r,empty=(r == 0)) == m,"terminal compression")
            check(verify_ldl(f,m,terminal["ldl"])[0][1] == 0,"terminal compression is not PSD")
    elif kind == "isometry":
        record(data,("metric","map","order"))
        record(c,("metric_ldl","powers"))
        g = symmetric(matrix(data["metric"],f.parse))
        n = len(g)
        m = matrix(data["map"],f.parse,n,n)
        order = data["order"]
        check(type(order) is int and 1 <= order <= 64,"invalid isometry order")
        check(verify_ldl(f,g,c["metric_ldl"])[0] == [n,0,0],"metric must be PD")
        check(multiply(f,multiply(f,trans(m),g),m) == g,"metric is not preserved")
        ident = eye(n)
        last = ident
        for k,raw in enumerate(array(c["powers"],order),1):
            power = matrix(raw,f.element,n,n)
            check(power == multiply(f,m,last),"incorrect matrix power")
            check((power == ident) == (k == order),"incorrect exact order")
            last = power
    elif kind == "edm":
        record(data,("points","distances"),("metric",))
        record(c,("gram","ldl","metric_ldl"))
        pts = matrix(data["points"],f.parse)
        n,d = len(pts),len(pts[0])
        check(n >= 2,"two points required")
        dist = symmetric(matrix(data["distances"],f.parse,n,n))
        check(all(not dist[i][i] for i in range(n)),"nonzero distance diagonal")
        g = symmetric(matrix(data["metric"],f.parse,d,d)) if "metric" in data else eye(d)
        check(verify_ldl(f,g,c["metric_ldl"])[0] == [d,0,0],"metric must be PD")
        rows = [[padd(a,neg(b)) for a,b in zip(p,pts[0])] for p in pts[1:]]
        gram = multiply(f,multiply(f,rows,g),trans(rows))
        check(matrix(c["gram"],f.element,n-1,n-1) == gram,"incorrect Gram")
        verify_ldl(f,gram,c["ldl"])
        # Polarization checks all squared distances, including first-row norms.
        for i,j in product(range(1,n),repeat=2):
            check(padd(gram[i-1][j-1],gram[i-1][j-1]) ==
                  padd(padd(dist[i][0],dist[0][j]),neg(dist[i][j])),"metric distances disagree")
    elif kind == "incidence":
        record(data,("points","zero","nonzero"))
        record(c,("determinants",))
        pts = matrix(data["points"],f.parse,cols=3)
        n = len(pts)
        check(n >= 3 and all(any(p) for p in pts),"invalid homogeneous point")
        for a,b in combinations(pts,2):
            check(any(f.mul(a[i],b[j]) != f.mul(a[j],b[i]) for i,j in combinations(range(3),2)),
                  "coincident projective points")
        labels = {}
        for name in ("zero","nonzero"):
            for triple in array(data[name]):
                i,j,k = integers(triple,3)
                check(0 <= i < j < k < n and (i,j,k) not in labels,"invalid incidence triple")
                labels[i,j,k] = name
        triples = list(combinations(range(n),3))
        check(len(labels) == len(triples),"incomplete incidence partition")
        for index,claim in zip(triples,array(c["determinants"],len(triples))):
            a,b,e = [pts[i] for i in index]
            det = ZERO
            for i in range(3):
                j,k = (i+1)%3,(i+2)%3
                det = padd(det,f.mul(a[i],padd(f.mul(b[j],e[k]),neg(f.mul(b[k],e[j])))))
            check(det == f.element(claim) and bool(det) == (labels[index] == "nonzero"),
                  "incorrect determinant or incidence")
    elif kind == "degree":
        record(data,("element","polynomial","quadratic_tower_obstruction"))
        record(c,("powers",))
        a = f.parse(data["element"])
        p = [rational(x) for x in array(data["polynomial"])]
        d = len(p)-1
        check(1 <= d <= f.n and p[-1] == 1,"invalid candidate polynomial")
        accum = ZERO
        for x in reversed(p):
            accum = padd(f.mul(accum,a),norm([x]))
        check(not accum,"candidate does not annihilate")
        table = matrix(c["powers"],rational,d,f.n)
        power = ONE
        for row in table:
            check(norm(row) == power,"incorrect power vector")
            power = f.mul(power,a)
        # Rational row independence is unchanged by extending scalars to K.
        rank_table = [[norm((x,)) for x in r] for r in table]
        check(rank(f,rank_table) == d,"degree overclaimed")
        claim = data["quadratic_tower_obstruction"]
        check(type(claim) is bool and (not claim or d & (d-1) != 0),"invalid quadratic-tower claim")
    else:
        raise ValueError("unknown case kind")


def verify(doc, instance=None):
    record(doc,("schema","cases"))
    check(doc["schema"] == "q93-v1","unknown certificate schema")
    cases = array(doc["cases"])
    check(cases,"empty certificate bundle")
    seen = set()
    for case in cases:
        verify_case(case)
        check(case["id"] not in seen,"duplicate case id")
        seen.add(case["id"])
    if instance is not None:
        stated = dict(schema="q93-input-v1",cases=[{k:v for k,v in c.items() if k != "certificate"}
                                                   for c in cases])
        check(json.dumps(instance,sort_keys=True) == json.dumps(stated,sort_keys=True),
              "external instance does not match")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle",type=Path)
    parser.add_argument("--input",type=Path)
    args = parser.parse_args()
    try:
        doc = load(args.bundle)
        if args.input is None:
            verify(doc)
        else:
            instance = load(args.input)
            check(type(instance) is dict,"invalid bound input")
            verify(doc,instance)
    except (OSError,ValueError,TypeError,ArithmeticError) as exc:
        print(f"rejected: {exc}",file=sys.stderr)
        return 1
    print(f"verified {len(doc['cases'])} case(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
