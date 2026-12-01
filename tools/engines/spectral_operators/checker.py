#!/usr/bin/env python3
"""Independent exact verifier for Q80 v1. Requires only the Python standard library."""
import argparse
from fractions import Fraction as F
from itertools import combinations, permutations
import json
import math
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def rat(s):
    require(isinstance(s, str), "rational must be a canonical string")
    v = F(s)
    require(str(v) == s, "noncanonical rational")
    return v


def array(value):
    require(isinstance(value, list), "expected JSON array")
    return value


def integer(i):
    require(type(i) is int, "expected integer")
    return i


def same(a, b, what):
    require(a == b and type(a) is type(b), what)


class C:
    """Q(i) arithmetic, including multiplication by integers and fractions."""
    __slots__ = ("r", "i")

    def __init__(self, r=0, i=0):
        self.r, self.i = F(r), F(i)

    def __add__(self, v):
        v = as_c(v)
        return C(self.r + v.r, self.i + v.i)

    __radd__ = __add__

    def __neg__(self):
        return C(-self.r, -self.i)

    def __sub__(self, v):
        return self + -as_c(v)

    def __rsub__(self, v):
        return as_c(v) + -self

    def __mul__(self, v):
        v = as_c(v)
        return C(self.r*v.r - self.i*v.i, self.r*v.i + self.i*v.r)

    __rmul__ = __mul__

    def __truediv__(self, v):
        v = as_c(v)
        w = self * v.conj()
        return C(w.r/v.abs2(), w.i/v.abs2())

    def __eq__(self, v):
        v = as_c(v)
        return self.r == v.r and self.i == v.i

    def __bool__(self):
        return bool(self.r or self.i)

    def conj(self):
        return C(self.r, -self.i)

    def abs2(self):
        return self.r*self.r + self.i*self.i


def as_c(x):
    return x if isinstance(x, C) else C(x)


def gaussian(x):
    r, i = array(x)
    return C(rat(r), rat(i))


def real(x):
    x = as_c(x)
    require(x.i == 0, "nonreal Hermitian invariant")
    return x.r


def trim(a):
    a = list(a) or [F(0)]
    while len(a) > 1 and not a[-1]:
        a.pop()
    return a


def poly(p):
    a = [rat(v) for v in array(p)]
    require(trim(a) == a, "noncanonical polynomial")
    return a


def add(a, b):
    out = [0] * max(len(a), len(b))
    for j, x in enumerate(a):
        out[j] += x
    for j, x in enumerate(b):
        out[j] += x
    return trim(out)


def scale(a, k):
    return trim(k*x for x in a)


def mul(a, b):
    out = [0] * (len(a)+len(b)-1)
    for j, x in enumerate(a):
        for k, y in enumerate(b):
            out[j+k] += x*y
    return trim(out)


def divide(a, b):
    assert b != [0]
    q = [F(0)] * max(1, len(a)-len(b)+1)
    while len(a) >= len(b) and a != [0]:
        k = len(a)-len(b)
        q[k] = F(a[-1])/b[-1]
        a = add(a, [0]*k + scale(b, -q[k]))
    return trim(q), a


def monic(p):
    return scale(p, F(1)/p[-1]) if p != [0] else p


def gcd(a, b):
    while b != [0]:
        a, b = b, divide(a, b)[1]
    return monic(a)


def deriv(p):
    return trim(j*p[j] for j in range(1, len(p)))


def sf(p):
    return monic(divide(p, gcd(p, deriv(p)))[0])


def ev(p, x):
    a = 0
    for v in reversed(p):
        a = a*x + v
    return a


def sturm(p):
    p = sf(p)
    seq = [p]
    if len(p) > 1:
        seq.append(deriv(p))
        while True:
            r = divide(seq[-2], seq[-1])[1]
            if r == [0]:
                break
            seq.append(scale(r, -1))
    return seq


def sign(x):
    return (x > 0) - (x < 0)


def variations(seq, x):
    signs = [sign(ev(p, x)) for p in seq]
    signs = [s for s in signs if s]
    return sum(a != b for a, b in zip(signs, signs[1:]))


def count(seq, a, b):
    return variations(seq, a)-variations(seq, b)


def bounds(interval):
    a, b = map(rat, array(interval))
    require(a < b, "empty isolator")
    return a, b


def root_bound(p):
    return 2 + max((abs(F(v)/p[-1]) for v in p[:-1]), default=0)


def isolators(p, intervals, total, domain=None):
    seq = sturm(p)
    ranges = [bounds(x) for x in array(intervals)]
    require(len(ranges) == total, "missing or extra root intervals")
    for j, (a, b) in enumerate(ranges):
        require(not j or ranges[j-1][1] <= a, "unordered or overlapping intervals")
        if domain:
            require(domain[0] <= a < b <= domain[1], "isolator outside segment")
        require(ev(p, a) and ev(p, b) and count(seq, a, b) == 1, "invalid root isolation")
    return ranges


def ident(n):
    return [[F(i == j) for j in range(n)] for i in range(n)]


def prod(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def vec(a, v):
    return [sum(x*y for x, y in zip(row, v)) for row in a]


def adj(a):
    return [[as_c(x).conj() if isinstance(x, C) else x for x in row] for row in zip(*a)]


def shift(a, x):
    return [[v - (x if i == j else 0) for j, v in enumerate(row)] for i, row in enumerate(a)]


def minor(a, rows, cols):
    return [[a[i][j] for j in cols] for i in rows]


def det(a, polynomial=False):
    n = len(a)
    out = [0] if polynomial else 0
    for perm in permutations(range(n)):
        parity = sum(p > q for j, p in enumerate(perm) for q in perm[j+1:]) % 2
        term = [(-1)**parity] if polynomial else (-1)**parity
        for i, j in enumerate(perm):
            term = mul(term, a[i][j]) if polynomial else term*a[i][j]
        out = add(out, term) if polynomial else out+term
    return out


def pencil(a):
    return [[[-x, 1] if i == j else [-x] for j, x in enumerate(row)] for i, row in enumerate(a)]


def characteristic(a):
    return [real(x) for x in det(pencil(a), True)]


def smith(a):
    t = pencil(a)
    factors, prev = [], [F(1)]
    for k in range(1, len(a)+1):
        sub = list(combinations(range(len(a)), k))
        d = [0]
        for rows in sub:
            for cols in sub:
                d = gcd(d, det(minor(t, rows, cols), True))
        quotient, rem = divide(d, prev)
        require(rem == [0], "nondividing determinantal divisors")
        factors.append(quotient)
        prev = d
    return factors


def rank(a):
    if not a:
        return 0
    for k in range(min(len(a), len(a[0])), 0, -1):
        for rows in combinations(range(len(a)), k):
            for cols in combinations(range(len(a[0])), k):
                if det(minor(a, rows, cols)):
                    return k
    return 0


def basis(a, bs):
    n = len(a)
    vs = [[rat(x) for x in array(v)] for v in array(bs)]
    require(all(len(v) == n and all(x == 0 for x in vec(a, v)) for v in vs), "incorrect kernel vectors")
    require(rank(vs) == len(vs) == n-rank(a), "vectors do not form a kernel basis")


def semidefinite(a):
    return all(real(det(minor(a, s, s))) >= 0 for k in range(1, len(a)+1)
               for s in combinations(range(len(a)), k))


def positive(a):
    return all(real(det(minor(a, range(k), range(k)))) > 0 for k in range(1, len(a)+1))


def schur(p):
    while len(p) > 1:
        if abs(p[0]) >= abs(p[-1]):
            return False
        n = len(p)-1
        p = [p[-1]*p[j] - p[0]*p[n-j] for j in range(1, n+1)]
    return True


def rational_roots(p):
    p = sf(p)
    roots = set()
    if p[0] == 0:
        roots.add(F(0))
        p = p[1:]
    if len(p) <= 1:
        return roots
    if len(p) == 2:
        return roots | {-p[0]/p[1]}
    if len(p) == 3:
        delta = p[1]**2-4*p[0]*p[2]
        if delta >= 0:
            r = F(math.isqrt(delta.numerator), math.isqrt(delta.denominator))
            if r*r == delta:
                roots.update((-p[1]+s*r)/(2*p[2]) for s in (-1, 1))
        return roots
    # Reconstruct rational roots in isolators. Denominators divide the primitive
    # leading coefficient. A sufficiently narrow interval admits at most one.
    den = math.lcm(*(v.denominator for v in p))
    ints = [int(x*den) for x in p]
    qmax = abs(ints[-1])//math.gcd(*ints)
    seq, R = sturm(p), root_bound(p)
    stack = [(-R, R)]
    while stack:
        a, b = stack.pop()
        if not count(seq, a, b):
            continue
        m = (a+b)/2
        if b-a < F(1, 2*qmax*qmax):
            r = m.limit_denominator(qmax)
            if a < r < b and ev(p, r) == 0:
                roots.add(r)
        elif ev(p, m) == 0:
            roots.add(m)
            return roots | rational_roots(divide(p, [-m, 1])[0])
        else:
            stack.extend([(a, m), (m, b)])
    return roots


def matrix(a, parse, n):
    require(len(array(a)) == n and all(len(array(row)) == n for row in a), "incorrect matrix dimensions")
    return [[parse(x) for x in row] for row in a]


def verify_axes(g, ch, ax):
    n = len(g)
    p = sf(ch)
    same(poly(ax["polynomial"]), p, "axis polynomial")
    same(poly(ax["denominator"]), deriv(p), "axis projector denominator")
    isolators(p, ax["intervals"], len(p)-1)
    powers = [ident(n)]
    for _ in range(len(p)-2):
        powers.append(prod(g, powers[-1]))
    # Coefficient of t^j in the divided difference.
    nums = matrix(ax["numerator"], poly, n)
    for i in range(n):
        for h in range(n):
            coeff = [sum(p[k]*powers[k-1-j][i][h] for k in range(j+1, len(p)))
                     for j in range(len(p)-1)]
            same(nums[i][h], trim(coeff), "axis projector numerator")


def verify_support(a, s):
    c, d = map(rat, array(s["normal"]))
    require(c*c+d*d == 1, "nonunit support normal")
    u = C(c, -d)
    h = [[(u*a[i][j] + u.conj()*a[j][i])/2 for j in range(len(a))] for i in range(len(a))]
    ch = characteristic(h)
    same(poly(s["charpoly"]), ch, "support characteristic polynomial")
    p = sf(ch)
    lo, hi = bounds(s["interval"])
    seq = sturm(p)
    require(ev(p, lo) and ev(p, hi) and count(seq, lo, hi) == 1
            and count(seq, hi, max(hi+1, root_bound(p))) == 0, "incorrect greatest support root")
    return c, d


def residual(a, z):
    return [[(z if i == j else C())-v for j, v in enumerate(row)] for i, row in enumerate(a)]


def verify_witness(a, w, z, eps):
    same(gaussian(w["z"]), z, "witness location")
    same(rat(w["epsilon"]), eps, "witness tolerance")
    n = len(a)
    x = [gaussian(v) for v in array(w["x"])]
    require(eps >= 0 and len(x) == n and any(x), "invalid witness vector or tolerance")
    d = residual(a, z)
    y = vec(d, x)
    e = matrix(w["E"], gaussian, n)
    d2 = sum(v.abs2() for v in x)
    same(e, [[u*v.conj()/d2 for v in x] for u in y], "incorrect rank-one perturbation")
    same(vec(e, x), y, "wrong perturbed eigenvector")
    require(det([[v-w for v, w in zip(row, er)] for row, er in zip(d, e)]) == 0, "perturbed determinant")
    norm2 = sum(v.abs2() for v in y)/d2
    same(rat(w["norm2"]), norm2, "wrong perturbation norm")
    gram = prod(adj(e), e)
    require(semidefinite([[-v for v in row] for row in shift(gram, eps*eps)]), "perturbation exceeds bound")


def inside(a, z, eps):
    if eps < 0:
        return False
    d = residual(a, z)
    return not positive(shift(prod(adj(d), d), eps*eps))


def verify_grid(a, eps, spec, g):
    if spec is None:
        same(g, None, "unexpected grid")
        return
    for key in ("nx", "ny", "xmin", "xmax", "ymin", "ymax"):
        same(g[key], spec[key], "grid parameters changed")
    nx, ny = integer(spec["nx"]), integer(spec["ny"])
    xmin, xmax, ymin, ymax = [rat(spec[k]) for k in ("xmin", "xmax", "ymin", "ymax")]
    require(nx > 0 and ny > 0 and xmax > xmin and ymax > ymin, "invalid grid domain")
    dx, dy = (xmax-xmin)/nx, (ymax-ymin)/ny
    r = (dx+dy)/2
    same(rat(g["radius"]), r, "grid radius")
    require(len(array(g["cells"])) == nx*ny, "incomplete grid")
    for idx, cell in enumerate(g["cells"]):
        j, i = divmod(idx, nx)
        z = C(xmin+(2*i+1)*dx/2, ymin+(2*j+1)*dy/2)
        status = ("inside" if inside(a, z, eps-r) else
                  "boundary" if inside(a, z, eps+r) else "outside")
        same(cell["status"], status, "false cell classification")
        if status == "inside":
            verify_witness(a, cell["witness"], z, eps-r)
        else:
            require("witness" not in cell, "unexpected cell witness")


def verify_record(rec):
    spec = rec["input"]
    n = len(spec["A"])
    require(n in (2, 3), "unsupported dimension")
    a = matrix(spec["A"], rat, n)
    eps = rat(spec["epsilon"])
    require(eps >= 0, "negative epsilon")
    ch = characteristic(a)
    invariants = smith(a)
    mp = invariants[-1]
    same(poly(rec["charpoly"]), ch, "characteristic polynomial")
    same([poly(p) for p in array(rec["invariant_factors"])], invariants, "Smith invariant factors")
    same(poly(rec["minpoly"]), mp, "minimal polynomial")
    same(rec["rank"], rank(a), "rank")
    basis(a, rec["kernel"])
    same(rec["orientation"], sign(det(a)), "orientation")
    g, l = prod(adj(a), a), prod(a, adj(a))
    same(rat(rec["normal_defect2"]), sum((x-y)**2 for row, col in zip(g, l) for x, y in zip(row, col)), "normality defect")
    same(rec["diagonalizable"], sf(mp) == mp, "diagonalizability")
    same(rec["stable"], schur(ch), "strict stability")
    same(rec["contractive"], semidefinite([[-v for v in row] for row in shift(g, 1)]), "contractivity")
    gr = rec["gram"]
    same(matrix(gr["left"], rat, n), l, "left Gram")
    same(matrix(gr["right"], rat, n), g, "right Gram")
    same(rat(gr["trace"]), sum(g[i][i] for i in range(n)), "Gram trace")
    same(rat(gr["det"]), det(g), "Gram determinant")
    gp = characteristic(g)
    same(poly(gr["charpoly"]), gp, "Gram characteristic polynomial")
    verify_axes(g, gp, gr["axes"])
    eigen = rational_roots(ch)
    for flag in array(rec["flags"]):
        v = rat(flag["lambda"])
        require(v in eigen, "spurious or duplicate rational eigenvalue")
        eigen.remove(v)
        mult, p = 0, ch
        while len(p) > 1 and not ev(p, v):
            mult += 1
            p = divide(p, [-v, 1])[0]
        d = shift(a, v)
        same(flag["algebraic"], mult, "algebraic multiplicity")
        same(flag["geometric"], n-rank(d), "geometric multiplicity")
        power = ident(n)
        require(len(array(flag["bases"])) == n, "missing generalized kernel")
        for bs in flag["bases"]:
            power = prod(power, d)
            basis(power, bs)
    require(not eigen, "missing rational eigenvalue")
    nr = rec["numerical_range"]
    if n == 2:
        tr = -ch[1]
        delta = tr*tr-4*ch[0]
        m = sum(g[i][i] for i in range(n))-(tr*tr+abs(delta))/2
        ell = nr["ellipse"]
        for key, val in (("center", tr/2), ("discriminant", delta), ("minor2", m), ("major2", m+abs(delta))):
            same(rat(ell[key]), val, "incorrect ellipse "+key)
        same(ell["axis"], "real" if delta >= 0 else "imag", "ellipse axis")
    else:
        same(nr["ellipse"], None, "3D ellipse")
    normals = [verify_support(a, s) for s in array(nr["supports"])]
    needed = {(F(x, 5), F(y, 5)) for x, y in [(5,0),(3,4),(0,5),(-3,4),(-5,0),(-3,-4),(0,-5),(3,-4)]}
    require(len(normals) == 8 and set(normals) == needed, "missing or duplicate support normals")
    v = [rat(x) for x in array(spec["v0"])]
    require(len(v) == n and any(v), "invalid initial vector")
    steps = integer(spec["steps"])
    require(steps >= 0, "negative step count")
    orb = rec["orbit"]
    require(len(array(orb["vectors"])) == len(array(orb["norm2"])) == steps+1, "incomplete trajectory")
    norms = []
    for row, norm in zip(orb["vectors"], orb["norm2"]):
        same([rat(x) for x in array(row)], v, "trajectory vector")
        norms.append(sum(x*x for x in v))
        same(rat(norm), norms[-1], "trajectory norm")
        v = vec(a, v)
    same(orb["peak_index"], norms.index(max(norms)), "trajectory peak index")
    same(orb["amplifies"], max(norms) > norms[0], "false trajectory amplification")
    probes = [gaussian(z) for z in array(spec.get("probes", []))]
    feasible = [z for z in probes if inside(a, z, eps)]
    require(len(array(rec["perturbations"])) == len(feasible), "incorrect perturbation coverage")
    for w in rec["perturbations"]:
        z = gaussian(w["z"])
        require(z in feasible, "spurious perturbation witness")
        feasible.remove(z)
        verify_witness(a, w, z, eps)
    verify_grid(a, eps, spec.get("grid"), rec["grid"])


def bivar(terms):
    p = {}
    for term in array(terms):
        i, j, r, s = array(term)
        require(integer(i) >= 0 and integer(j) >= 0, "negative parameter power")
        p[i,j] = p.get((i,j), C())+C(rat(r), rat(s))
    return {k:v for k,v in p.items() if v}


def badd(a, b, scalar=1):
    out = a.copy()
    for k, v in b.items():
        out[k] = out.get(k, C()) + scalar*v
    return {k:v for k,v in out.items() if v}


def bmul(a,b):
    out = {}
    for (i,j), x in a.items():
        for (k,l), y in b.items():
            key = i+k,j+l
            out[key] = out.get(key, C()) + x*y
    return {k:v for k,v in out.items() if v}


def bvalue(p, u, v):
    return sum((c*(u**i)*(v**j) for (i,j), c in p.items()), C())


def line(p, start, end):
    out = [C()]
    for (i, j), c in p.items():
        powers = []
        for a,b,k in zip(start, end, (i,j)):
            powers.append([math.comb(k,h)*a**(k-h)*(b-a)**h for h in range(k+1)])
        out = add(out, scale(mul(*powers), c))
    return trim(as_c(w).r for w in out), trim(as_c(w).i for w in out)


def interior(p):
    p = sf(p)
    for root in (0, 1):
        if not ev(p, root):
            p = divide(p, [-root, 1])[0]
    return p


def at_root_sign(q, p, a, b):
    """Sign of q at the unique p-root in (a,b), assuming no common root."""
    ps, qs = sturm(p), sturm(q)
    while not (ev(q, a) and ev(q, b) and not count(qs, a, b)):
        m = (a+b)/2
        if not ev(p, m):
            return sign(ev(q, m))
        if count(ps, a, m):
            b = m
        else:
            a = m
    return sign(ev(q, a))


def verify_family(f):
    spec = f["input"]
    a = matrix(spec["matrix"], bivar, 2)
    tr = badd(a[0][0], a[1][1])
    determinant = badd(bmul(a[0][0], a[1][1]), bmul(a[0][1], a[1][0]), -1)
    delta = badd(bmul(tr, tr), determinant, -4)
    same(bivar(f["discriminant"]), delta, "family discriminant")
    vertices = [tuple(map(rat, array(uv))) for uv in array(spec["vertices"])]
    require(all(len(uv) == 2 for uv in vertices) and len(vertices) >= 2 and vertices[0] == vertices[-1], "open or invalid loop")
    require(len(array(f["segments"])) == len(vertices)-1, "incomplete polygon")
    vertex_zeros = [j for j, uv in enumerate(vertices[:-1]) if not bvalue(delta, *uv)]
    require(all(type(j) is int for j in array(f["vertex_zeros"])), "invalid vertex index")
    same(f["vertex_zeros"], vertex_zeros, "degenerate vertices")
    valid = not vertex_zeros
    segments = []
    for start, end, s in zip(vertices, vertices[1:], f["segments"]):
        r, i = line(delta, start, end)
        same(poly(s["real"]), r, "segment real discriminant")
        same(poly(s["imag"]), i, "segment imaginary discriminant")
        segments.append((s, r, i))
        if r == i == [0]:
            same(s["zero_intervals"], "all", "identically degenerate segment")
            valid = False
        else:
            h = interior(gcd(r, i))
            n = count(sturm(h), 0, 1)
            isolators(h, s["zero_intervals"], n, (0, 1))
            valid = valid and n == 0
    same(f["valid"], valid, "invalid loop validity")
    if valid:
        k = integer(f["rotation"])
        winding = 0
        for s,r,i in segments:
            y = add(i, scale(r, k))
            x = add(r, scale(i, -k))
            require(ev(y, 0) and ev(y, 1), "crossing through a rotated vertex")
            crossings = array(s["crossings"])
            n = count(sturm(y), 0, 1)
            bounds_list = isolators(y, [cr["interval"] for cr in crossings], n, (0, 1))
            for (a,b), cr in zip(bounds_list, crossings):
                require(x != [0], "imaginary-axis crossing at zero")
                xs = at_root_sign(x, y, a, b)
                direction = (sign(ev(y,b))-sign(ev(y,a)))//2
                same(cr["real_sign"], xs, "wrong transverse real sign")
                same(cr["direction"], direction, "wrong crossing direction")
                if xs > 0:
                    winding += direction
        same(f["winding"], winding, "incorrect winding")
        same(f["swap"], bool(winding % 2), "wrong branch permutation")
    else:
        for key in ("rotation", "winding", "swap"):
            same(f[key], None, "degenerate loop claims "+key)
        require(all(s["crossings"] == [] for s,r,i in segments), "crossings on invalid loop")
    samples = array(spec.get("samples", []))
    require(len(samples) == len(array(f["samples"])), "missing family samples")
    for uv,s in zip(samples, f["samples"]):
        same(s["uv"], uv, "sample coordinates")
        u,v = map(rat, array(uv))
        for key, p in (("trace",tr),("det",determinant),("discriminant",delta)):
            same(gaussian(s[key]), bvalue(p,u,v), "sample "+key)


def verify(cert, input_data=None):
    same(cert["schema"], "q80.certificate.v1", "wrong certificate schema")
    if input_data is not None:
        same(input_data["schema"], "q80.input.v1", "wrong input schema")
    counts = {}
    ids = set()
    for key, source, check in (("records", "matrices", verify_record), ("families", "families", verify_family)):
        rows = cert[key]
        require(type(rows) is list, "expected certificate array")
        if input_data is not None:
            # JSON canonical comparison distinguishes true from 1.
            same(json.dumps([r["input"] for r in rows], sort_keys=True),
                 json.dumps(input_data[source], sort_keys=True), "certificate does not bind supplied inputs")
        for row in rows:
            spec = row["input"]
            ident = spec["id"]
            require(isinstance(ident, str) and ident and ident not in ids, "invalid or duplicate ID")
            ids.add(ident)
            integer(spec["world"])
            require(isinstance(spec["label"], str), "missing label")
            try:
                check(row)
            except (ValueError, KeyError, TypeError, IndexError, ArithmeticError) as e:
                raise ValueError(f"{ident}: {e}") from e
        counts[key] = len(rows)
    counts["perturbations"] = sum(len(r["perturbations"]) for r in cert["records"])
    counts["cells"] = sum(len(r["grid"]["cells"]) for r in cert["records"] if r["grid"])
    return counts


def load_file(path):
    def unique(pairs):
        out = {}
        for k,v in pairs:
            require(k not in out, "duplicate JSON field "+k)
            out[k] = v
        return out
    with open(path, encoding="utf-8") as file:
        return json.load(file, object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("certificate")
    parser.add_argument("--input")
    args = parser.parse_args()
    try:
        print(json.dumps(verify(load_file(args.certificate), load_file(args.input) if args.input else None), sort_keys=True))
    except (ValueError, KeyError, TypeError, IndexError, ArithmeticError, OSError) as e:
        print(json.dumps({"error":str(e)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
