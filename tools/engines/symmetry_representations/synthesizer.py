#!/usr/bin/env python3
"""Synthesize exact Weyl, character and invariant-ring certificates from JSON."""
import argparse
from collections import Counter, deque
from fractions import Fraction as Q
from functools import cache
import hashlib
import itertools
import json
from math import gcd, isqrt, lcm, prod
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(value, required, optional=()):
    require(type(value) is dict, "expected a JSON record")
    keys = set(required.split())
    require(keys <= value.keys() <= keys.union(optional), "unexpected or missing record fields")


def array(value):
    require(type(value) is list, "expected a JSON array")
    return value


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def encoded(x):
    if isinstance(x, Q):
        return x.numerator if x.denominator == 1 else str(x)
    if isinstance(x, (tuple, list)):
        return [encoded(v) for v in x]
    if isinstance(x, dict):
        return {k: encoded(v) for k, v in x.items()}
    return x


def number(value):
    if type(value) is int:
        return value
    require(type(value) is str, "expected an exact rational scalar")
    q = Q(value)
    require(encoded(q) == value, "noncanonical rational scalar")
    return q


def square(rows, size=None):
    n = len(array(rows))
    require(n and all(len(array(r)) == n for r in rows) and size in (None, n), "invalid square matrix")
    return tuple(tuple(map(number, r)) for r in rows)


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def apply(m, v):
    return tuple(dot(row, v) for row in m)


def times(a, b):
    columns = tuple(zip(*b))
    return tuple(tuple(dot(row, col) for col in columns) for row in a)


def eye(n):
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n))


def inverse(m):
    n = len(m)
    a = [list(row + unit) for row, unit in zip(m, eye(n))]
    for i in range(n):
        pivot = next((k for k in range(i, n) if a[k][i]), None)
        require(pivot is not None, "singular matrix")
        a[i], a[pivot] = a[pivot], a[i]
        a[i] = [Q(x, a[i][i]) for x in a[i]]
        for j in range(n):
            if j != i and a[j][i]:
                a[j] = [x-a[j][i]*y for x, y in zip(a[j], a[i])]
    return tuple(tuple(row[n:]) for row in a)


def matrix_rank(m):
    a = [list(row) for row in m]
    rank = 0
    for col in range(len(a[0])):
        pivot = next((k for k in range(rank, len(a)) if a[k][col]), None)
        if pivot is None:
            continue
        a[pivot], a[rank] = a[rank], a[pivot]
        for j in range(rank + 1, len(a)):
            scale = Q(a[j][col], a[rank][col])
            a[j] = [v-scale*w for v, w in zip(a[j], a[rank])]
        rank += 1
    return rank


def enumerate_group(generators, observe=None):
    """Breadth-first right multiplication gives shortest left-to-right words."""
    identity = eye(len(generators[0]))
    words = {identity: ()}
    queue = deque([identity])
    if observe:
        observe(identity)
    while queue:
        m = queue.popleft()
        for i, s in enumerate(generators):
            g = times(m, s)
            if g not in words:
                if observe:
                    observe(g)
                words[g] = words[m] + (i,)
                queue.append(g)
    return words


def symmetrize(c):
    n = len(c)
    for i in range(n):
        for j in range(n):
            v = c[i][j]
            require(type(v) is int and (v == 2 if i == j else v <= 0), "invalid Cartan coefficient")
            require((v == 0) == (c[j][i] == 0), "asymmetric Cartan adjacency")
    d = [None]*n
    for start in range(n):
        if d[start] is not None:
            continue
        d[start] = Q(1)
        indices = [start]
        for i in indices:
            for j in range(n):
                if c[i][j]:
                    value = d[i]*Q(c[i][j], c[j][i])
                    if d[j] is None:
                        d[j] = value
                        indices.append(j)
                    require(d[j] == value, "Cartan matrix is not symmetrizable")
        scale = lcm(*(d[i].denominator for i in indices))
        common = gcd(*(int(d[i]*scale) for i in indices))
        for i in indices:
            d[i] = int(d[i]*scale) // common
    # Exact symmetric Schur complements: all pivots positive iff positive definite.
    a = [[Q(d[i]*x) for x in row] for i, row in enumerate(c)]
    for k in range(n):
        require(a[k][k] > 0, "Cartan form is not positive definite")
        for i in range(k+1, n):
            ratio = a[i][k]/a[k][k]
            for j in range(k+1, n):
                a[i][j] -= ratio*a[k][j]
    return tuple(d)


def entries(character):
    return [dict(weight=w, mult=character[w]) for w in sorted(character)]


class WeylSystem:
    """All vectors except positive-root coefficient tuples use fundamental weights."""
    def __init__(self, cartan):
        c = self.c = square(cartan)
        self.n = n = len(c)
        self.d = d = symmetrize(c)
        self.inv = inverse(c)
        self.gram = tuple(tuple(self.inv[j][i]*d[j] for j in range(n)) for i in range(n))
        self.simple = tuple(zip(*c))
        self.rho = (1,)*n
        self.reflections = tuple(tuple(tuple(int(i == j) - (c[i][k] if j == k else 0)
                                             for j in range(n)) for i in range(n)) for k in range(n))
        self.group = enumerate_group(self.reflections)
        self.orbits = []
        seen = set()
        for a in self.simple:
            if a not in seen:
                orbit = self.orbit(a)
                self.orbits.append(orbit)
                seen.update(orbit)
        self.positive = []
        for w in seen:
            coordinates = apply(self.inv, w)
            require(all(x.denominator == 1 for x in coordinates), "nonintegral root")
            simple = tuple(map(int, coordinates))
            if min(simple) >= 0:
                wall = tuple(k*v for k, v in zip(simple, d))
                self.positive.append(dict(root=simple, weight=w, norm2=dot(w, wall), wall=wall))
        self.positive.sort(key=lambda r: r["root"])
        self.characters = {}

    def norm(self, v):
        return dot(v, apply(self.gram, v))

    def orbit(self, v):
        return sorted({apply(g, v) for g in self.group})

    def fold(self, point):
        v = point
        actions = []
        while min(v) < 0:
            i = next(k for k, x in enumerate(v) if x < 0)
            actions.append(i)
            v = apply(self.reflections[i], v)
        return dict(point=point, folded=v, word=actions[::-1])

    def group_data(self, label):
        gs = []
        for g, word in self.group.items():
            p = apply(g, self.rho)
            signs = [1 if dot(r["wall"], p) > 0 else -1 for r in self.positive]
            require(len(word) == signs.count(-1), "wall separation disagrees with BFS length")
            gs.append(dict(matrix=g, word=word, length=len(word), signs=signs))
        identity = eye(self.n)

        def product_order(a, b):
            g = times(a, b)
            power = g
            k = 1
            while power != identity:
                power = times(g, power)
                k += 1
            return k

        points = {(0,)*self.n}
        points.update(self.orbit((Q(1,2),)*self.n))
        for i in range(self.n):
            points.update(self.orbit(tuple(int(j != i) for j in range(self.n))))
        return dict(id=label, cartan=self.c, symmetrizer=self.d, gram=self.gram,
                    reflections=self.reflections,
                    coxeter=[[product_order(a,b) for b in self.reflections] for a in self.reflections],
                    group=gs, positive_roots=self.positive,
                    root_orbits=[dict(norm2=self.norm(o[0]), roots=o) for o in self.orbits],
                    folds=[self.fold(point) for point in sorted(points)])

    def inequalities(self, highest):
        bounds = apply(self.inv, highest)
        return sorted({(row, bound) for g in self.group for row, bound in zip(times(self.inv, g),bounds)})

    def character(self, highest):
        require(len(highest) == self.n and all(type(x) is int and x >= 0 for x in highest),
                "highest weight must be dominant integral")
        if highest in self.characters:
            return self.characters[highest]
        inequalities = self.inequalities(highest)
        char = {highest: 1}
        layer = {highest}
        high_shifted = tuple(x+1 for x in highest)
        top_norm = self.norm(high_shifted)
        # Lower by one simple root. All paths to the same weight have equal depth.
        while layer:
            below = {tuple(x-y for x, y in zip(v, a)) for v in layer for a in self.simple}
            layer = {v for v in below if all(dot(row,v) <= bound for row,bound in inequalities)}
            for mu in layer:
                delta = apply(self.inv, tuple(x-y for x,y in zip(highest,mu)))
                numerator = 0
                for a in self.positive:
                    steps = min(int(t//r) for t,r in zip(delta, a["root"]) if r)
                    for k in range(1, steps+1):
                        higher = tuple(x+k*y for x,y in zip(mu, a["weight"]))
                        numerator += 2*dot(higher, a["wall"])*char.get(higher, 0)
                denominator = top_norm - self.norm(tuple(x+1 for x in mu))
                require(denominator > 0, "nonpositive Freudenthal denominator")
                mult = Q(numerator, denominator)
                require(mult.denominator == 1 and mult > 0, "invalid Freudenthal multiplicity")
                char[mu] = int(mult)
        dimension = prod(Q(dot(high_shifted,a["wall"]),dot(self.rho,a["wall"])) for a in self.positive)
        require(sum(char.values()) == dimension, "Weyl dimension and character disagree")
        self.characters[highest] = char
        return char

    def weight_data(self, row):
        fields(row, "id highest")
        highest = tuple(array(row["highest"]))
        char = self.character(highest)
        shells = {}
        for v in sorted(char):
            shells.setdefault(self.norm(v), []).append(v)
        vertices = self.orbit(highest)
        return dict(id=row["id"], highest=highest, dimension=sum(char.values()), character=entries(char),
                    orbit=vertices, dominant=entries({w:k for w,k in char.items() if min(w) >= 0}),
                    polytope=dict(vertices=vertices, inequalities=[
                        dict(normal=r,bound=b) for r,b in self.inequalities(highest)]),
                    shells=[dict(norm2=h,weights=shells[h]) for h in sorted(shells, reverse=True)])

    def tensor_data(self, row, weights):
        fields(row, "id left right")
        left, right = weights[row["left"]], weights[row["right"]]
        residual = Counter()
        for u,a in self.character(left).items():
            for v,b in self.character(right).items():
                residual[tuple(x+y for x,y in zip(u,v))] += a*b
        out = dict(id=row["id"], left=row["left"], right=row["right"], dimension=sum(residual.values()),
                   character=entries(residual), summands=[], peel=[])
        while residual:
            highest = max((w for w in residual if min(w) >= 0), key=lambda w: (self.norm(w),w))
            multiplicity = residual[highest]
            char = self.character(highest)
            out["summands"].append(dict(highest=highest, multiplicity=multiplicity,
                                        dimension=sum(char.values()), character=entries(char)))
            for w, m in char.items():
                residual[w] -= multiplicity*m
                require(residual[w] >= 0, "negative tensor remainder")
                if not residual[w]:
                    del residual[w]
            out["peel"].append(dict(highest=highest, multiplicity=multiplicity, remaining=entries(residual)))
        return out


def root_data(row):
    fields(row, "id cartan weights tensors")
    w = WeylSystem(row["cartan"])
    out = w.group_data(row["id"])
    weights = indexed(row["weights"])
    indexed(row["tensors"])
    out["weights"] = [w.weight_data(r) for r in weights.values()]
    highest = {k: tuple(v["highest"]) for k,v in weights.items()}
    out["tensors"] = [w.tensor_data(t, highest) for t in row["tensors"]]
    return out


# Sparse polynomials: exponent tuples -> nonzero rational coefficients.
def cleaned(coefficients):
    return {e:c for e,c in coefficients.items() if c}


def polynomial(data, n, *, named=False):
    fields(data, "name terms" if named else "terms")
    coefficients = {}
    for t in array(data["terms"]):
        fields(t, "e c")
        e = tuple(array(t["e"]))
        require(len(e) == n and all(type(i) is int and i >= 0 for i in e), "invalid exponent tuple")
        coefficient = number(t["c"])
        require(coefficient and e not in coefficients, "expected a nonzero coefficient at a unique exponent")
        coefficients[e] = coefficient
    return coefficients


def display_poly(p):
    return dict(terms=[dict(e=e,c=p[e]) for e in sorted(p)])


def add_scaled(target, source, k):
    for e,c in source.items():
        target[e] = target.get(e,0) + k*c
        if not target[e]:
            del target[e]


def multiply(p, q):
    coeffs = Counter()
    for e,a in p.items():
        for f,b in q.items():
            coeffs[tuple(i+j for i,j in zip(e,f))] += a*b
    return cleaned(coeffs)


def substitute(p, images, target_dim):
    one = {(0,)*target_dim: 1}

    @cache
    def power(i, d):
        if d == 0:
            return one
        if d == 1:
            return images[i]
        half = power(i, d//2)
        sq = multiply(half, half)
        return multiply(sq, images[i]) if d%2 else sq

    result = {}
    for e,c in p.items():
        term = one
        for i,d in enumerate(e):
            if d:
                term = multiply(term, power(i,d))
        add_scaled(result, term, c)
    return result


def linear_forms(m):
    n = len(m)
    return [{e:c for e,c in zip(eye(n),row) if c} for row in m]


def homogeneous_degree(p, degrees):
    values = {dot(e,degrees) for e in p}
    require(len(values) == 1, "zero or nonhomogeneous polynomial")
    degree = values.pop()
    require(degree > 0, "positive homogeneous degree required")
    return degree


def partial(p, i):
    return {e[:i]+(e[i]-1,)+e[i+1:]: c*e[i] for e,c in p.items() if e[i]}


def jacobian(polynomials):
    n = len(polynomials)
    rows = [[partial(p,i) for i in range(n)] for p in polynomials]

    @cache
    def minor(cols):
        if not cols:
            return {(0,)*n: 1}
        row = rows[n-len(cols)]
        value = {}
        for j,i in enumerate(cols):
            if row[i]:
                term = multiply(row[i], minor(cols[:j]+cols[j+1:]))
                add_scaled(value,term,(-1)**j)
        return value

    return minor(tuple(range(n)))


# Dense polynomials in t, ascending coefficients; zero is ().
def trim(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def uadd(p,q):
    return trim(a+b for a,b in itertools.zip_longest(p,q,fillvalue=0))


def umul(p,q):
    if not p or not q:
        return ()
    ans = [0]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):
            ans[i+j] += a*b
    return trim(ans)


def divrem(p,q):
    require(bool(q), "division by zero polynomial")
    quot = [0]*max(0,len(p)-len(q)+1)
    rem = list(p)
    while rem and len(rem) >= len(q):
        shift = len(rem)-len(q)
        coeff = Q(rem[-1], q[-1])
        quot[shift] = coeff
        for i,b in enumerate(q):
            rem[i+shift] -= coeff*b
        while rem and not rem[-1]:
            rem.pop()
    return trim(quot), tuple(rem)


def reduced(num, den):
    a,b = num,den
    while b:
        a,b = b,divrem(a,b)[1]
    num,den = divrem(num,a)[0],divrem(den,a)[0]
    require(den and den[0], "rational series has no finite constant coefficient")
    return tuple(Q(x,den[0]) for x in num), tuple(Q(x,den[0]) for x in den)


def rational_record(pair):
    return dict(numerator=pair[0],denominator=pair[1])


def one_minus_power(k):
    return (1,) + (0,)*(k-1) + (-1,)


def det_one_minus_t(m):
    """Newton identities for det(I-tM) using tr(M^k)."""
    n = len(m)
    powers = m
    traces = [0]
    coefficients = [1]
    for k in range(1,n+1):
        traces.append(sum(powers[i][i] for i in range(n)))
        coefficients.append(-Q(sum(coefficients[k-j]*traces[j] for j in range(1,k+1)),k))
        if k < n:
            powers = times(powers,m)
    return trim(coefficients)


def molien(group):
    denominator_counts = Counter(map(det_one_minus_t, group))
    num,den = (), (1,)
    for factor,count in denominator_counts.items():
        num,den = reduced(uadd(umul(num,factor),tuple(count*x for x in den)),umul(den,factor))
    return reduced(num,tuple(len(group)*x for x in den))


def finite_linear_group(generators):
    # Choose an odd prime where every generator and inverse is integral.
    # The congruence kernel has no nonidentity torsion: if M=I+p^k B
    # with B nonzero mod p, M^p-I has valuation k+1 and M^q-I has
    # valuation k when p does not divide q. A residue collision therefore
    # witnesses infinitude; an infinite subgroup must eventually collide.
    denominators = [x.denominator for g in generators for h in (g,inverse(g)) for row in h for x in row]
    p = 3
    while any(v%p == 0 for v in denominators) or any(p%d == 0 for d in range(3, isqrt(p)+1, 2)):
        p += 2
    residues = set()

    def observe(g):
        residue = tuple(x.numerator*pow(x.denominator,-1,p)%p for row in g for x in row)
        require(residue not in residues, "matrix generators generate an infinite group")
        residues.add(residue)

    return tuple(enumerate_group(generators, observe))


def invariant_data(row):
    fields(row, "id generators polynomials relations free", optional=("parity_matrix",))
    gens = array(row["generators"])
    require(bool(gens), "at least one matrix is required to infer dimension")
    n = len(gens[0])
    generators = [square(g,n) for g in gens]
    group = finite_linear_group(generators)
    free = row["free"]
    require(type(free) is bool, "free must be boolean")
    named = indexed(row["polynomials"], key="name")
    polys = [polynomial(f,n,named=True) for f in named.values()]
    require(len(polys) == n+(0 if free else 1), "wrong number of invariant generators")
    degrees = [homogeneous_degree(f,(1,)*n) for f in polys]
    for g in generators:
        forms = linear_forms(g)
        require(all(substitute(f,forms,n) == f for f in polys), "generator polynomial is not invariant")
    jac = jacobian(polys[:n])
    require(bool(jac), "base generators are algebraically dependent")
    relations = [polynomial(f,len(polys)) for f in array(row["relations"])]
    require(len(relations) == (0 if free else 1), "wrong number of relations")
    rel_degrees = [homogeneous_degree(f,degrees) for f in relations]
    if not free:
        rel = relations[0]
        leading = (0,)*n + (2,)
        require(leading in rel and all(e == leading or e[-1] == 0 for e in rel),
                "expected a constant-leading quadratic relation without a linear term")
        require(not substitute(rel,polys,n), "claimed relation does not vanish")
        witness = square(row["parity_matrix"],n)
        require(matrix_rank(witness) == n, "singular parity witness")
        forms = linear_forms(witness)
        require(all(substitute(f,forms,n) == f for f in polys[:-1]) and
                substitute(polys[-1],forms,n) == {e:-c for e,c in polys[-1].items()},
                "parity witness does not fix the base and negate the last generator")
    numerator,denominator = (1,), (1,)
    for d in degrees:
        denominator = umul(denominator,one_minus_power(d))
    for d in rel_degrees:
        numerator = umul(numerator,one_minus_power(d))
    hilbert = reduced(numerator,denominator)
    average = molien(group)
    require(hilbert == average, "the proposed presentation does not generate the invariant ring")
    reflections = []
    for g in group:
        difference = [[x-int(i==j) for j,x in enumerate(line)] for i,line in enumerate(g)]
        if matrix_rank(difference) == 1:
            reflections.append(g)
    reflection_order = len(enumerate_group(reflections)) if reflections else 1
    require(free == (reflection_order == len(group)), "free classification disagrees with reflection generation")
    return dict(id=row["id"],group=group,degrees=degrees,relation_degrees=rel_degrees,free=free,
                jacobian=display_poly(jac),molien=rational_record(average),hilbert=rational_record(hilbert),
                relations=[display_poly(f) for f in relations],reflection_count=len(reflections))


def indexed(rows, key="id"):
    result = {}
    for r in array(rows):
        require(type(r) is dict and key in r, f"missing {key}")
        label = r[key]
        require(type(label) is str and label and label not in result, f"duplicate or invalid {key}")
        result[label] = r
    return result


def synthesize(spec):
    fields(spec, "schema roots invariants")
    require(spec["schema"] == "q85-input-v1", "unsupported input schema")
    payload = json.dumps(spec,sort_keys=True,separators=(",",":")).encode()
    return encoded(dict(schema="q85-certificate-v1", input_sha256=hashlib.sha256(payload).hexdigest(),
                        roots=[root_data(r) for r in indexed(spec["roots"]).values()],
                        invariants=[invariant_data(r) for r in indexed(spec["invariants"]).values()]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    try:
        certificate = synthesize(json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique_keys))
        args.output.write_text(json.dumps(certificate,indent=2)+"\n",encoding="utf-8")
    except (ValueError, KeyError, TypeError, ArithmeticError, OSError) as error:
        print(f"synthesis failed: {error}",file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
