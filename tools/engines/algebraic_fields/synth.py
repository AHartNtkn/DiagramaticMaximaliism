"""Exact synthesis over one ordered simple extension. Coefficients run low to high."""
import argparse
import sys
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
import json
from math import gcd, isqrt, lcm
from pathlib import Path

# Decimal serialization is part of the exact rational wire format.
sys.set_int_max_str_digits(0)

Z = ()
U = (Q(1),)


def need(ok, message):
    if not ok:
        raise ValueError(message)


def keys(value, required, optional=()):
    need(type(value) is dict and set(required) <= value.keys() <= set(required) | set(optional),
         f"expected keys {required} with optional {optional}")


def read_json(path):
    def pairs(items):
        out = dict(items)
        need(len(out) == len(items), "duplicate JSON key")
        return out

    def invalid(token):
        raise ValueError(f"non-integral JSON number {token}")

    return json.loads(Path(path).read_text(), object_pairs_hook=pairs,
                      parse_float=invalid, parse_constant=invalid)


def rat(x):
    need(type(x) is str, "rational must be a string")
    y = Q(x)
    need(str(y) == x, "noncanonical rational")
    return y


def trim(xs):
    a = list(xs)
    while a and a[-1] == 0:
        a.pop()
    return tuple(a)


def plus(a, b):
    n = max(len(a), len(b))
    return trim((a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n))


def scale(a, k):
    return trim(k*x for x in a)


def minus(a, b):
    return plus(a, scale(b, -1))


def times(a, b):
    out = [Q(0)] * (len(a)+len(b))
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return trim(out)


def divrem(a, b):
    need(b, "polynomial division by zero")
    q = [Q(0)] * max(len(a)-len(b)+1, 0)
    while len(a) >= len(b):
        i = len(a)-len(b)
        q[i] = Q(a[-1], b[-1])
        a = minus(a, (0,)*i + scale(b, q[i]))
    return trim(q), a


def value(a, x):
    s = 0
    for c in reversed(a):
        s = s*x+c
    return s


def gcd_poly(a, b):
    while b:
        a, b = b, divrem(a, b)[1]
    return scale(a, 1 / Q(a[-1])) if a else Z


def sturm(p):
    dp = trim(i*p[i] for i in range(1, len(p)))
    seq = [p]
    while dp:
        seq.append(dp)
        p, dp = dp, scale(divrem(p, dp)[1], -1)
    return seq


def sgn(x):
    return int(x > 0) - int(x < 0)


def variation(seq, x):
    signs = [s for p in seq if (s := sgn(value(p, x)))]
    return sum(i != j for i, j in zip(signs, signs[1:]))


def primitive(p):
    d = lcm(*(x.denominator for x in p))
    a = [int(x*d) for x in p]
    g = gcd(*a)
    return tuple(x//g for x in a)


def fmod(a, b, prime):
    a = list(a)
    while a and a[-1] % prime == 0:
        a.pop()
    while len(a) >= len(b):
        c = a[-1]*pow(b[-1], -1, prime) % prime
        i = len(a)-len(b)
        for j, y in enumerate(b):
            a[i+j] = (a[i+j]-c*y) % prime
        while a and not a[-1]:
            a.pop()
    return tuple(a)


def modular_irred(p, q):
    f = tuple(c % q for c in p)
    if not f[-1]:
        return False
    h = (0, 1)
    for _ in range((len(p)-1)//2):
        # Frobenius acts by substitution x -> x**q in characteristic q.
        lifted = [0]*((len(h)-1)*q+1) if h else []
        for i, c in enumerate(h):
            lifted[i*q] = c
        h = fmod(lifted, f, q)
        d = fmod(minus(h, (0, 1)), f, q)
        a, b = f, d
        while b:
            a, b = b, fmod(a, b, q)
        if len(a) != 1:
            return False
    return True


def divisors(n):
    vals = set()
    for j in range(1, isqrt(abs(n))+1):
        if n % j == 0:
            vals.update((j, -j, n//j, -n//j))
    return sorted(vals)


def interpolate_parts(nodes):
    parts = []
    for t in nodes:
        term, den = U, 1
        for s in nodes:
            if t != s:
                term = times(term, (-s, 1))
                den *= t-s
        parts.append(scale(term, Q(1, den)))
    return parts


@lru_cache(maxsize=256)
def irreducible(p):
    n = len(p)-1
    if n == 1:
        return True
    a = primitive(p)
    if not a[0]:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19):
        if a[-1] % q and all(c % q == 0 for c in a[:-1]) and a[0] % (q*q):
            return True
        if modular_irred(a, q):
            return True
    sample = sorted((abs(value(a, t)), t) for t in range(-n-1, n+2))
    if sample[0][0] == 0:
        return False
    # Gauss's lemma gives an integer factor of degree d <= floor(n/2).
    for d in range(1, n//2+1):
        nodes = [t for _, t in sample[:d+1]]
        parts = interpolate_parts(nodes)
        choices = [divisors(value(a, t)) for t in nodes]
        choices[0] = [x for x in choices[0] if x > 0]
        for vals in product(*choices):
            f = Z
            for c, b in zip(vals, parts):
                f = plus(f, scale(b, c))
            if len(f) == d+1 and all(v.denominator == 1 for v in f) and not divrem(p, f)[1]:
                return False
    return True


class Field:
    def __init__(self, spec):
        keys(spec, ("polynomial", "interval"))
        p = spec["polynomial"]
        need(type(p) is list and 2 <= len(p) <= 7, "degree must be 1 through 6")
        self.p = tuple(map(rat, p))
        need(self.p[-1] == 1, "polynomial must be monic")
        self.degree = len(self.p)-1
        self.seq = sturm(self.p)
        need(len(self.seq[-1]) == 1 and irreducible(self.p), "reducible or inseparable polynomial")
        bounds = spec["interval"]
        need(type(bounds) is list and len(bounds) == 2, "invalid interval")
        self.lo, self.hi = map(rat, bounds)
        need(self.lo < self.hi and value(self.p, self.lo)*value(self.p, self.hi) < 0 and
             variation(self.seq, self.lo)-variation(self.seq, self.hi) == 1, "invalid isolation")

    def el(self, obj):
        if type(obj) is str:
            return trim((rat(obj),))
        need(type(obj) is list and 1 <= len(obj) <= self.degree, "invalid field coefficients")
        return trim(map(rat, obj))

    def out(self, a):
        return [str(x) for x in a] or ["0"]

    add = staticmethod(plus)
    sub = staticmethod(minus)

    def mul(self, a, b):
        if not a or not b:
            return Z
        return divrem(times(a, b), self.p)[1]

    def inv(self, a):
        need(a, "inverse of zero")
        r, s, u, v = self.p, a, Z, U
        while s:
            q, t = divrem(r, s)
            r, s, u, v = s, t, v, minus(u, times(q, v))
        need(len(r) == 1, "nonunit")
        return scale(u, Q(1, r[0]))

    def sign(self, a):
        if len(a) < 2:
            return sgn(a[0]) if a else 0
        seq, left, right = sturm(a), self.lo, self.hi
        side = sgn(value(self.p, left))
        while True:
            if value(a, left) and value(a, right) and variation(seq, left) == variation(seq, right):
                return sgn(value(a, left))
            mid = (left+right)/2
            v = sgn(value(self.p, mid))
            if not v:
                return sgn(value(a, mid))
            if v == side:
                left = mid
            else:
                right = mid


def mat(f, data, square=False):
    need(type(data) is list and data and type(data[0]) is list and data[0], "empty matrix")
    n = len(data[0])
    need(all(type(r) is list and len(r) == n for r in data), "ragged matrix")
    need(not square or n == len(data), "matrix must be square")
    return [[f.el(x) for x in row] for row in data]


def vec(f, data, n):
    need(type(data) is list and len(data) == n, "bad vector dimension")
    return [f.el(x) for x in data]


def identity(n):
    return [[U if i == j else Z for j in range(n)] for i in range(n)]


def dot(f, a, b):
    s = Z
    for x, y in zip(a, b, strict=True):
        s = plus(s, f.mul(x, y))
    return s


def transpose(a):
    return [list(row) for row in zip(*a, strict=True)]


def mm(f, a, b):
    cols = transpose(b)
    return [[dot(f, row, col) for col in cols] for row in a]


def outmat(f, a):
    return [[f.out(x) for x in row] for row in a]


def symmetric(a):
    need(a == transpose(a), "matrix is not symmetric")


def ldl(f, source):
    symmetric(source)
    n = len(source)
    s = [r[:] for r in source]
    L, D = identity(n), [[Z]*n for _ in range(n)]
    perm, blocks, inertia, zeros = list(range(n)), [], [0, 0, 0], []

    def swap(i, j, k):
        s[i], s[j] = s[j], s[i]
        for row in s:
            row[i], row[j] = row[j], row[i]
        L[i][:k], L[j][:k] = L[j][:k], L[i][:k]
        perm[i], perm[j] = perm[j], perm[i]

    k = 0
    while k < n:
        i = next((i for i in range(k, n) if s[i][i]), None)
        if i is not None:
            swap(k, i, k)
            d = D[k][k] = s[k][k]
            invblock = [[f.inv(d)]]
            w = 1
            inertia[int(f.sign(d) < 0)] += 1
        else:
            edge = next(((i,j) for i,j in combinations(range(k, n), 2) if s[i][j]), None)
            if edge is None:
                zeros.extend(range(k,n))
                blocks.extend([1]*(n-k))
                inertia[2] += n-k
                break
            i, j = edge
            swap(k, i, k)
            swap(k+1, j, k)
            d = D[k][k+1] = D[k+1][k] = s[k][k+1]
            v = f.inv(d)
            invblock = [[Z,v],[v,Z]]
            w = 2
            inertia[0] += 1
            inertia[1] += 1
        blocks.append(w)
        for i in range(k+w,n):
            for j in range(w):
                L[i][k+j] = dot(f, s[i][k:k+w], invblock[j])
        for i in range(k+w,n):
            for j in range(k+w,i+1):
                s[i][j] = s[j][i] = minus(s[i][j], dot(f,L[i][k:k+w],s[j][k:k+w]))
        k += w
    kernel = []
    for z in zeros:
        y = [Z]*n
        for i in reversed(range(n)):
            y[i] = minus(U if i == z else Z, dot(f, [L[j][i] for j in range(i+1,n)], y[i+1:]))
        x = [Z]*n
        for i,j in enumerate(perm):
            x[j] = y[i]
        kernel.append(x)
    return dict(perm=perm,L=outmat(f,L),D=outmat(f,D),blocks=blocks,
                inertia=inertia,kernel=outmat(f,kernel))


def family(f, data):
    need(type(data) is list and data, "empty matrix family")
    matrices = [mat(f, a, True) for a in data]
    for a in matrices:
        symmetric(a)
        need(len(a) == len(matrices[0]), "inconsistent pencil dimensions")
    return matrices


def pencil(f, mats, coeff):
    n = len(mats[0])
    return [[dot(f, coeff, [a[i][j] for a in mats]) for j in range(n)] for i in range(n)]


def cross(f, a, b):
    return [minus(f.mul(a[(i+1)%3],b[(i+2)%3]),f.mul(a[(i+2)%3],b[(i+1)%3])) for i in range(3)]


def rank_q(rows):
    a = [r[:] for r in rows]
    k = 0
    for j in range(len(a[0])):
        i = next((i for i in range(k,len(a)) if a[i][j]),None)
        if i is None:
            continue
        a[k], a[i] = a[i], a[k]
        for i in range(k+1,len(a)):
            c = Q(a[i][j],a[k][j])
            a[i] = [x-c*y for x,y in zip(a[i],a[k])]
        k += 1
    return k


def incidence_indices(raw,n):
    need(type(raw) is list, "invalid incidence list")
    result = set()
    for v in raw:
        need(type(v) is list and len(v) == 3 and all(type(i) is int for i in v)
             and 0 <= v[0] < v[1] < v[2] < n and tuple(v) not in result, "invalid triple")
        result.add(tuple(v))
    return result


def certificate(case):
    keys(case, ("id","field","kind","input"))
    need(type(case["id"]) is str and case["id"], "empty id")
    f, t, data = Field(case["field"]), case["kind"], case["input"]
    if t == "field":
        keys(data,("a","b"))
        a,b = f.el(data["a"]), f.el(data["b"])
        return dict(sum=f.out(plus(a,b)), difference=f.out(minus(a,b)), product=f.out(f.mul(a,b)),
                    inverse=f.out(f.inv(a)) if a else None, signs=[f.sign(a),f.sign(b)])
    if t in ("matrix","lmi","dual"):
        extra = {}
        if t == "matrix":
            keys(data,("matrix",))
            a = mat(f,data["matrix"],True)
        elif t == "lmi":
            keys(data,("A","point"))
            m = family(f,data["A"])
            a = pencil(f,m,[U]+vec(f,data["point"],len(m)-1))
            extra["matrix"] = outmat(f,a)
        else:
            keys(data,("B","b","multipliers"))
            m = family(f,data["B"])
            y = vec(f,data["multipliers"],len(m))
            a = pencil(f,m,y)
            pair = dot(f,y,vec(f,data["b"],len(m)))
            need(f.sign(pair) < 0, "dual pairing must be negative")
            extra.update(matrix=outmat(f,a),pairing=f.out(pair))
        dec = ldl(f,a)
        need(t == "matrix" or dec["inertia"][1] == 0, "PSD required")
        return dict(ldl=dec,**extra)
    if t == "facial":
        keys(data,("B","b","steps"),("terminal",))
        mats = family(f,data["B"])
        b = vec(f,data["b"],len(mats))
        v = identity(len(mats[0]))
        steps = []
        need(type(data["steps"]) is list and data["steps"], "empty facial chain")
        for row in data["steps"]:
            need(v[0], "no dimension left to reduce")
            y = vec(f,row,len(mats))
            need(not dot(f,b,y), "face step has nonzero pairing")
            compressed = mm(f,transpose(v),mm(f,pencil(f,mats,y),v))
            dec = ldl(f,compressed)
            need(dec["inertia"][0] > 0 and dec["inertia"][1] == 0, "proper PSD exposure required")
            basis = [[f.el(x) for x in r] for r in dec["kernel"]]
            v = mm(f,v,transpose(basis)) if basis else [[] for _ in v]
            steps.append(dict(matrix=outmat(f,compressed),ldl=dec,basis=outmat(f,v)))
        result = dict(steps=steps)
        if "terminal" in data:
            y = vec(f,data["terminal"],len(mats))
            pair = dot(f,b,y)
            need(f.sign(pair) < 0,"terminal pairing must be negative")
            compressed = mm(f,transpose(v),mm(f,pencil(f,mats,y),v)) if v[0] else []
            dec = ldl(f,compressed)
            need(dec["inertia"][1] == 0,"terminal compression must be PSD")
            result["terminal"] = dict(matrix=outmat(f,compressed),ldl=dec,pairing=f.out(pair))
        return result
    if t == "isometry":
        keys(data,("metric","map","order"))
        g, r = mat(f,data["metric"],True), mat(f,data["map"],True)
        n,order = len(g),data["order"]
        need(len(r) == n and type(order) is int and 1 <= order <= 64, "isometry size or order")
        dec = ldl(f,g)
        need(dec["inertia"] == [n,0,0] and mm(f,transpose(r),mm(f,g,r)) == g,
             "not an isometry of a positive definite metric")
        ident = identity(n)
        value = ident
        powers = []
        for k in range(1,order+1):
            value = mm(f,value,r)
            need((value == ident) == (k == order),"incorrect exact order")
            powers.append(outmat(f,value))
        return dict(metric_ldl=dec,powers=powers)
    if t == "edm":
        keys(data,("points","distances"),("metric",))
        pts = mat(f,data["points"])
        need(len(pts) >= 2, "two points required")
        d = len(pts[0])
        g = mat(f,data["metric"],True) if "metric" in data else identity(d)
        need(len(g) == d, "metric dimension")
        metric_ldl = ldl(f,g)
        need(metric_ldl["inertia"] == [d,0,0], "metric must be positive definite")
        dist = mat(f,data["distances"],True)
        need(len(dist) == len(pts), "distance dimension")
        for i,j in product(range(len(pts)),repeat=2):
            w = [minus(a,b) for a,b in zip(pts[i],pts[j])]
            need(dot(f,w,[dot(f,r,w) for r in g]) == dist[i][j], "wrong squared distance")
        rows = [[minus(x,y) for x,y in zip(p,pts[0])] for p in pts[1:]]
        gram = mm(f,rows,mm(f,g,transpose(rows)))
        return dict(gram=outmat(f,gram),ldl=ldl(f,gram),metric_ldl=metric_ldl)
    if t == "incidence":
        keys(data,("points","zero","nonzero"))
        pts = mat(f,data["points"])
        need(len(pts) >= 3 and len(pts[0]) == 3 and all(any(p) for p in pts),"projective coordinates")
        need(all(any(cross(f,p,q)) for p,q in combinations(pts,2)), "coincident points")
        yes = incidence_indices(data["zero"],len(pts))
        no = incidence_indices(data["nonzero"],len(pts))
        triples = list(combinations(range(len(pts)),3))
        need(not yes & no and yes | no == set(triples),"incomplete incidence partition")
        dets = [dot(f,pts[i],cross(f,pts[j],pts[k])) for i,j,k in triples]
        need(all(bool(v) == (t in no) for t,v in zip(triples,dets)), "incorrect incidence")
        return dict(determinants=[f.out(x) for x in dets])
    if t == "degree":
        keys(data,("element","polynomial","quadratic_tower_obstruction"))
        a = f.el(data["element"])
        raw = data["polynomial"]
        need(type(raw) is list and 2 <= len(raw) <= f.degree+1, "invalid degree polynomial")
        p = list(map(rat,raw))
        d = len(p)-1
        need(p[-1] == 1, "monic polynomial required")
        powers, v = [], U
        res = Z
        for c in p:
            res = plus(res,scale(v,c))
            powers.append(v)
            v = f.mul(v,a)
        need(not res, "polynomial does not annihilate element")
        rows = [list(v)+(f.degree-len(v))*[Q(0)] for v in powers[:-1]]
        need(rank_q(rows) == d,"power dependence below claimed degree")
        flag = data["quadratic_tower_obstruction"]
        need(type(flag) is bool and (not flag or d & (d-1)), "no degree divisibility obstruction")
        return dict(powers=[[str(x) for x in r] for r in rows])
    raise ValueError(f"unknown kind {t}")


def synthesize(doc):
    keys(doc,("schema","cases"))
    need(doc["schema"] == "q93-input-v1" and type(doc["cases"]) is list and doc["cases"],"invalid input")
    cases = []
    names = set()
    for x in doc["cases"]:
        c = certificate(x)
        need(x["id"] not in names, "duplicate id")
        names.add(x["id"])
        cases.append(dict(x,certificate=c))
    return dict(schema="q93-v1",cases=cases)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        result = synthesize(read_json(args.input))
        args.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    except (OSError, ValueError, TypeError, ArithmeticError) as exc:
        print(f"rejected: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
