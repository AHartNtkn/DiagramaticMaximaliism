#!/usr/bin/env python3
"""Standalone exact Q85 certificate checker. No project imports."""
from collections import Counter, deque
from fractions import Fraction as Q
from functools import reduce
from hashlib import sha256
import json
from math import gcd, lcm
from pathlib import Path
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def record(value, fields, optional=()):
    require(type(value) is dict, "expected a JSON record")
    keys = set(fields.split())
    require(keys <= value.keys() <= keys | set(optional), f"unexpected or missing fields: expected {sorted(keys)}, got {sorted(value)}")
    return value


def array(value):
    require(type(value) is list, "expected a JSON array")
    return value


def integer(value):
    require(type(value) is int, f"expected integer, got {value!r}")
    return value


def scalar(value):
    if type(value) is int:
        return Q(value)
    require(type(value) is str, "exact scalar must be an integer or rational string")
    result = Q(value)
    require(result.denominator > 1 and str(result) == value, f"noncanonical rational: {value!r}")
    return result


def vec(value, n, convert=scalar):
    require(len(array(value)) == n, f"expected vector of length {n}")
    return tuple(map(convert, value))


def mat(value, n, convert=scalar):
    require(len(array(value)) == n, f"expected {n} matrix rows")
    return tuple(vec(v, n, convert) for v in value)


def identifier(value):
    require(type(value) is str and bool(value), "expected nonempty identifier")
    return value


def by_id(records, key="id"):
    result = {}
    for item in array(records):
        require(type(item) is dict and key in item, f"missing {key}")
        name = identifier(item[key])
        require(name not in result, f"duplicate {key}: {name}")
        result[name] = item
    return result


def paired(inputs, claims):
    specs, certs = by_id(inputs), by_id(claims)
    require(specs.keys() == certs.keys(), "input and certificate IDs differ")
    return ((specs[k], certs[k]) for k in specs)


def eye(n):
    return tuple(tuple(int(i == j) for j in range(n)) for i in range(n))


def tr(A):
    return tuple(zip(*A))


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def mv(A, v):
    return tuple(dot(row, v) for row in A)


def mm(A, B):
    return tuple(mv(tr(B), row) for row in A)


def minus(A, B):
    return tuple(tuple(x-y for x, y in zip(u, v)) for u, v in zip(A, B))


def eliminate(A):
    """Gauss-Jordan with row exchanges. Return row rank, pivot product and RREF."""
    a = [list(map(Q, row)) for row in A]
    r, product = 0, Q(1)
    for j in range(len(a[0])):
        k = next((i for i in range(r, len(a)) if a[i][j]), None)
        if k is None:
            continue
        if k != r:
            a[k], a[r] = a[r], a[k]
            product = -product
        pivot = a[r][j]
        product *= pivot
        a[r] = [x/pivot for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][j]:
                factor = a[i][j]
                a[i] = [x-factor*y for x, y in zip(a[i], a[r])]
        r += 1
        if r == len(a):
            break
    return r, product, tuple(map(tuple, a))


def det(A):
    r, product, _ = eliminate(A)
    return product if r == len(A) else 0


def inv(A):
    n = len(A)
    _, _, reduced = eliminate(tuple(row + unit for row, unit in zip(A, eye(n))))
    require(tuple(row[:n] for row in reduced) == eye(n), "singular input matrix")
    return tuple(row[n:] for row in reduced)


def closure(gens, n, allowed):
    """BFS right Cayley graph; reject unlisted elements immediately."""
    unit = eye(n)
    require(unit in allowed, "missing identity")
    todo, lengths = deque([unit]), {unit: 0}
    while todo:
        g = todo.popleft()
        for a in gens:
            h = mm(g, a)
            require(h in allowed, "claimed finite group omits a generated matrix")
            if h not in lengths:
                lengths[h] = lengths[g]+1
                todo.append(h)
    return lengths


def primitive_symmetrizer(C):
    n = len(C)
    for i in range(n):
        require(C[i][i] == 2, "Cartan diagonal must be two")
        for j in range(i):
            require(C[i][j] <= 0 and C[j][i] <= 0 and bool(C[i][j]) == bool(C[j][i]), "invalid off-diagonal Cartan entries")
    d = {}
    for start in range(n):
        if start in d:
            continue
        todo, component = [start], []
        d[start] = Q(1)
        while todo:
            i = todo.pop()
            component.append(i)
            for j in range(n):
                if j == i or not C[i][j]:
                    continue
                wanted = d[i] * C[i][j] / C[j][i]
                if j in d:
                    require(d[j] == wanted, "Cartan matrix is not symmetrizable")
                else:
                    d[j] = wanted
                    todo.append(j)
        scale = lcm(*(d[i].denominator for i in component))
        common = reduce(gcd, (int(d[i]*scale) for i in component))
        for i in component:
            d[i] = int(d[i]*scale)//common
    return tuple(d[i] for i in range(n))


def word_matrix(word, gens):
    value = eye(len(gens))
    for x in array(word):
        require(0 <= integer(x) < len(gens), "simple reflection index out of range")
        value = mm(value, gens[x])
    return value


def sorted_vectors(data, n, convert=integer):
    items = [vec(v, n, convert) for v in array(data)]
    require(items == sorted(set(items)), "expected distinct lexicographically sorted vectors")
    return set(items)


def group_order_of(g, n, limit):
    unit, p = eye(n), g
    for k in range(1, limit+1):
        if p == unit:
            return k
        p = mm(p, g)
    raise ValueError("matrix order exceeds group order")


def cartan_geometry(spec, claim):
    rows = array(spec["cartan"])
    n = len(rows)
    require(n > 0, "positive Cartan rank required")
    C, I = mat(rows, n, integer), eye(n)
    require(mat(claim["cartan"], n, integer) == C, "Cartan mismatch")
    d = primitive_symmetrizer(C)
    require(vec(claim["symmetrizer"], n, integer) == d, "symmetrizer mismatch")
    B = inv(C)
    G = tuple(tuple(d[i]*v for v in row) for i, row in enumerate(B))
    require(G == tr(G) and all(det(tuple(row[:k] for row in G[:k])) > 0 for k in range(1, n+1)), "Cartan form is not positive definite")
    require(mat(claim["gram"], n) == G, "weight Gram mismatch")
    gens = tuple(tuple(tuple(I[k][j] - (C[k][i] if j == i else 0) for j in range(n))
                       for k in range(n)) for i in range(n))
    require(tuple(mat(a, n) for a in array(claim["reflections"])) == gens, "simple reflections mismatch")
    group_records = {}
    for item in array(claim["group"]):
        record(item, "matrix word length signs")
        g = mat(item["matrix"], n, integer)
        require(g not in group_records, "duplicate Weyl matrix")
        group_records[g] = item
    lengths = closure(gens, n, group_records)
    require(lengths.keys() == group_records.keys(), "extraneous Weyl group elements")
    group = tuple(lengths)
    m = tuple(tuple(group_order_of(mm(a, b), n, len(group)) for b in gens) for a in gens)
    require(mat(claim["coxeter"], n, integer) == m, "incorrect exact Coxeter orders")

    orbits = {frozenset(mv(w, a) for w in group) for a in tr(C)}
    all_roots = set().union(*orbits)
    positive = {mv(B, a): a for a in all_roots if min(mv(B, a)) >= 0}
    require(2*len(positive) == len(all_roots), "roots do not split into positive and negative pairs")
    pos_records, walls = array(claim["positive_roots"]), []
    require(len(pos_records) == len(positive), "incomplete positive root list")
    for simple, item in zip(sorted(positive), pos_records):
        record(item, "root weight norm2 wall")
        a = positive[simple]
        require(vec(item["root"], n, integer) == simple and vec(item["weight"], n, integer) == a, "positive root coordinates mismatch")
        dual, wall = mv(G, a), vec(item["wall"], n)
        require(scalar(item["norm2"]) == dot(a, dual), "incorrect root norm")
        j = next(i for i, z in enumerate(dual) if z)
        scale = wall[j] / dual[j]
        require(scale > 0 and tuple(scale*z for z in dual) == wall, "incorrect oriented wall")
        walls.append(wall)
    claimed_orbits = set()
    for item in array(claim["root_orbits"]):
        record(item, "roots norm2")
        orb = frozenset(sorted_vectors(item["roots"], n))
        require(orb in orbits and orb not in claimed_orbits, "incorrect/duplicate root orbit")
        a = next(iter(orb))
        require(scalar(item["norm2"]) == dot(a, mv(G, a)), "incorrect orbit norm")
        claimed_orbits.add(orb)
    require(claimed_orbits == orbits, "incomplete root orbits")

    rho, all_signs = (1,)*n, set()
    for g, item in group_records.items():
        p = mv(g, rho)
        sides = [dot(wall, p) for wall in walls]
        require(all(sides), "chamber probe on wall")
        signs = tuple(1 if z > 0 else -1 for z in sides)
        require(vec(item["signs"], len(walls), integer) == signs and signs not in all_signs, "chamber signs are incorrect or repeated")
        all_signs.add(signs)
        ell = integer(item["length"])
        word = array(item["word"])
        require(ell == lengths[g] == signs.count(-1) == len(word), "shortest-word length and wall count must agree")
        require(word_matrix(word, gens) == g, "incorrect reduced word")
    probes = {(Q(1, 2),)*n}
    probes.update(tuple(1-z for z in row) for row in I)
    samples = {(0,)*n} | {mv(g, p) for g in group for p in probes}
    folds = array(claim["folds"])
    require(len(folds) == len(samples), "incomplete fold samples")
    for point, item in zip(sorted(samples), folds):
        record(item, "point folded word")
        folded = vec(item["folded"], n)
        require(vec(item["point"], n) == point and min(folded) >= 0, "incorrect fold sample or chamber")
        current = point
        for j in reversed(array(item["word"])):
            require(0 <= integer(j) < n and current[j] < 0, "fold step must fire a negative simple coordinate")
            current = mv(gens[j], current)
        require(current == folded, "fold word does not reach folded point")
    return n, B, G, group


def character(entries, n):
    result = {}
    for entry in array(entries):
        record(entry, "weight mult")
        w, m = vec(entry["weight"], n, integer), integer(entry["mult"])
        require(w not in result and m > 0, "duplicate weight or nonpositive multiplicity")
        result[w] = m
    require(list(result) == sorted(result), "character weights must be lexicographically sorted")
    return result


def add_exp(a, b):
    return tuple(x+y for x, y in zip(a, b))


def convolution(left, right):
    result = Counter()
    for a, c in left.items():
        for b, d in right.items():
            result[add_exp(a, b)] += c*d
    return {w: m for w, m in result.items() if m}


def alternant(p, group_sign):
    out = Counter()
    for w, sign in group_sign:
        out[mv(w, p)] += sign
    return {k: v for k, v in out.items() if v}


def check_irrep(item, highest, n, group_sign, denominator):
    require(min(highest) >= 0, "highest weight must be dominant")
    require(vec(item["highest"], n, integer) == highest, "incorrect highest weight")
    char = character(item["character"], n)
    require(integer(item["dimension"]) == sum(char.values()), "dimension mismatch")
    require(char.get(highest) == 1, "highest-weight multiplicity must be one")
    target = alternant(tuple(a+1 for a in highest), group_sign)
    require(convolution(char, denominator) == target, "failed Weyl alternant character identity")
    return char


def verify_weight(spec, item, n, B, G, group_sign, denominator):
    record(spec, "id highest")
    record(item, "id highest dimension character orbit dominant shells polytope")
    highest = vec(spec["highest"], n, integer)
    char = check_irrep(item, highest, n, group_sign, denominator)
    orbit = {mv(w, highest) for w, _ in group_sign}
    require(sorted_vectors(item["orbit"], n) == orbit and all(char.get(v) == 1 for v in orbit), "incorrect extremal orbit")
    require(character(item["dominant"], n) == {w: m for w, m in char.items() if min(w) >= 0}, "dominant character mismatch")
    shells = {}
    for w in char:
        shells.setdefault(dot(w, mv(G, w)), set()).add(w)
    claimed = {}
    for entry in array(item["shells"]):
        record(entry, "norm2 weights")
        norm = scalar(entry["norm2"])
        require(norm not in claimed, "duplicate norm shell")
        claimed[norm] = sorted_vectors(entry["weights"], n)
    require(claimed == shells, "incorrect weight shells")
    poly = record(item["polytope"], "vertices inequalities")
    require(sorted_vectors(poly["vertices"], n) == orbit, "polytope vertex mismatch")
    bounds = mv(B, highest)
    halfspaces = {(row, bounds[i]) for w, _ in group_sign for i, row in enumerate(mm(B, w))}
    actual = []
    for inequality in array(poly["inequalities"]):
        record(inequality, "normal bound")
        actual.append((vec(inequality["normal"], n), scalar(inequality["bound"])))
    require(actual == sorted(halfspaces), "incorrect Weyl polytope inequalities")
    for normal, bound in halfspaces:
        require(max(dot(normal, vertex) for vertex in orbit) == bound, "bound not attained on extremal orbit")
        require(all(dot(normal, weight) <= bound for weight in char), "character support outside Weyl polytope")
    return char


def verify_tensor(spec, item, n, B, G, irreps, group_sign, denominator):
    record(spec, "id left right")
    record(item, "id left right dimension character summands peel")
    left, right = identifier(spec["left"]), identifier(spec["right"])
    require(item["left"] == left and item["right"] == right and left in irreps and right in irreps, "tensor operand mismatch")
    product = convolution(irreps[left], irreps[right])
    require(character(item["character"], n) == product and integer(item["dimension"]) == sum(product.values()), "tensor character convolution or dimension mismatch")
    summands = {}
    for sub in array(item["summands"]):
        record(sub, "highest multiplicity dimension character")
        h, m = vec(sub["highest"], n, integer), integer(sub["multiplicity"])
        require(h not in summands and m > 0, "duplicate summand or nonpositive tensor coefficient")
        summands[h] = (m, check_irrep(sub, h, n, group_sign, denominator))
    remainder = dict(product)
    for step in array(item["peel"]):
        record(step, "highest multiplicity remaining")
        h = vec(step["highest"], n, integer)
        require(h in summands, "peel step missing from summands or repeated")
        remaining_highest = max((w for w in remainder if min(w) >= 0),
                                key=lambda w: (dot(w, mv(G, w)), w), default=None)
        require(h == remaining_highest, "peel does not select the maximal squared norm and lexicographic dominant weight")
        m, chi = summands.pop(h)
        require(integer(step["multiplicity"]) == m == remainder.get(h), "incorrect peel multiplicity")
        for w in remainder:
            if w == h:
                continue
            delta = mv(B, tuple(x-y for x, y in zip(w, h)))
            require(not (min(delta) >= 0 and all(x.denominator == 1 for x in delta)), "peeled a nonmaximal highest weight")
        for w, coeff in chi.items():
            value = remainder.get(w, 0)-m*coeff
            require(value >= 0, "negative peel residual")
            if value:
                remainder[w] = value
            else:
                del remainder[w]
        require(character(step["remaining"], n) == remainder, "incorrect intermediate peel residual")
    require(not summands and not remainder, "tensor character decomposition incomplete")


def verify_root(spec, claim):
    record(spec, "id cartan weights tensors")
    record(claim, "id cartan symmetrizer gram reflections coxeter group positive_roots root_orbits folds weights tensors")
    n, B, G, group = cartan_geometry(spec, claim)
    group_sign = [(w, det(w)) for w in group]
    denominator = alternant((1,)*n, group_sign)
    irreps = {s["id"]: verify_weight(s, c, n, B, G, group_sign, denominator) for s, c in paired(spec["weights"], claim["weights"])}
    for s, c in paired(spec["tensors"], claim["tensors"]):
        verify_tensor(s, c, n, B, G, irreps, group_sign, denominator)


def sparse(items):
    return {e: c for e, c in items if c}


def polynomial(data, n, *, named=False, canonical=False):
    record(data, "terms name" if named else "terms")
    entries = {}
    for term in array(data["terms"]):
        record(term, "e c")
        e, c = vec(term["e"], n, integer), scalar(term["c"])
        require(min(e) >= 0 and c and e not in entries, "polynomial terms must be unique, nonnegative powers, nonzero coefficients")
        entries[e] = c
    if canonical:
        require(list(entries) == sorted(entries), "expected sorted polynomial terms")
    return entries


def accumulate(target, source, factor=1):
    for e, c in source.items():
        value = target.get(e, 0) + factor*c
        if value:
            target[e] = value
        else:
            target.pop(e, None)


def monomial_unit(n):
    return {(0,)*n: Q(1)}


def powers(poly, k, n):
    ans = monomial_unit(n)
    while k:
        if k % 2:
            ans = convolution(ans, poly)
        k //= 2
        if k:
            poly = convolution(poly, poly)
    return ans


def substitute(poly, images, n):
    result = {}
    for exponents, coeff in poly.items():
        monomial = monomial_unit(n)
        for k, image in zip(exponents, images):
            if k:
                monomial = convolution(monomial, powers(image, k, n))
        accumulate(result, monomial, coeff)
    return result


def linear_forms(A):
    units = eye(len(A))
    return [sparse(zip(units, row)) for row in A]


def homogeneous_degree(p, weights):
    degrees = {dot(e, weights) for e in p}
    require(len(degrees) == 1, "expected a nonzero weighted-homogeneous polynomial")
    degree = degrees.pop()
    require(degree > 0, "invariant and relation degrees must be positive")
    return degree


def derivative(p, axis):
    result = {}
    for e, c in p.items():
        if e[axis]:
            reduced = list(e)
            reduced[axis] -= 1
            result[tuple(reduced)] = e[axis]*c
    return result


def jacobian(polys, n):
    gradients = [[derivative(p, j) for j in range(n)] for p in polys]
    # Laplace minors on the first k rows; the bit mask selects k columns.
    minors = {0: monomial_unit(n)}
    for row in gradients:
        nxt = {}
        for mask, minor in minors.items():
            for j, partial in enumerate(row):
                if not (mask & (1 << j)) and partial:
                    new = mask | (1 << j)
                    sign = (-1)**((mask >> (j+1)).bit_count())
                    accumulate(nxt.setdefault(new, {}), convolution(minor, partial), sign)
        minors = nxt
    return minors.get((1 << n)-1, {})


def mirror_data(group, n):
    reflections, forms = [], set()
    for g in group:
        delta = minus(g, eye(n))
        if eliminate(delta)[0] == 1:
            reflections.append(g)
            row = next(row for row in delta if any(row))
            coeff = next(x for x in row if x)
            forms.add(tuple(Q(x)/coeff for x in row))
    return reflections, forms


def mirror_product(forms, n):
    value = monomial_unit(n)
    for row in forms:
        value = convolution(value, sparse(zip(eye(n), row)))
    return value


# Univariate rational functions in ascending powers, over Q.
def trim(a):
    end = len(a)
    while end and not a[end-1]:
        end -= 1
    return tuple(a[:end])


def uadd(a, b):
    return trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(max(len(a), len(b)))])


def umul(a, b):
    out = [0]*(len(a)+len(b))
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return trim(out)


def udiv(a, b):
    require(bool(b), "zero polynomial divisor")
    rem = list(a)
    quo = [0]*max(0, len(a)-len(b)+1)
    while len(rem) >= len(b):
        k = len(rem)-len(b)
        q = Q(rem[-1])/b[-1]
        quo[k] = q
        for i, v in enumerate(b):
            rem[k+i] -= q*v
        while rem and not rem[-1]:
            rem.pop()
    return trim(quo), tuple(rem)


def rational(num, den):
    a, b = num, den
    while b:
        a, b = b, udiv(a, b)[1]
    num, r1 = udiv(num, a)
    den, r2 = udiv(den, a)
    require(not r1 and not r2 and den and den[0], "invalid rational series")
    scale = Q(1)/den[0]
    return tuple(v*scale for v in num), tuple(v*scale for v in den)


def characteristic_denominator(g):
    """Expand det(I-t*g) by signed minors, independently of trace recurrences."""
    n = len(g)
    minors = {0: (1,)}
    for i, row in enumerate(g):
        nxt = {}
        for mask, minor in minors.items():
            for j, entry in enumerate(row):
                factor = trim((int(i == j), -entry))
                if mask & (1 << j) or not factor:
                    continue
                new = mask | (1 << j)
                term = umul(minor, factor)
                if (mask >> (j+1)).bit_count() % 2:
                    term = tuple(-x for x in term)
                nxt[new] = uadd(nxt.get(new, ()), term)
        minors = nxt
    return minors[(1 << n)-1]


def molien(group):
    num, den = (), (1,)
    for factor, count in Counter(characteristic_denominator(g) for g in group).items():
        num = uadd(umul(num, factor), tuple(count*c for c in den))
        den = umul(den, factor)
        num, den = rational(num, den)
    return rational(num, tuple(len(group)*c for c in den))


def hilbert(degrees, relations):
    def factors(ds):
        poly = (1,)
        for d in ds:
            poly = umul(poly, (1,) + (0,)*(d-1) + (-1,))
        return poly
    return rational(factors(relations), factors(degrees))


def check_series(data, expected, name):
    record(data, "numerator denominator")
    actual = tuple(tuple(map(scalar, array(data[key]))) for key in ("numerator", "denominator"))
    require(actual == expected, f"incorrect or nonnormalized {name} series")


def verify_invariant(spec, item):
    record(spec, "id generators polynomials relations free", optional=["parity_matrix"])
    record(item, "id group degrees relation_degrees free jacobian molien hilbert relations reflection_count")
    free = spec["free"]
    require(type(free) is bool and item["free"] is free, "free flag mismatch")
    generators = array(spec["generators"])
    require(generators and len(array(generators[0])) > 0, "positive-dimensional group generators required")
    n = len(generators[0])
    gens = [mat(a, n) for a in generators]
    require(all(det(a) for a in gens), "singular group generator")
    group = [mat(a, n) for a in array(item["group"])]
    elements = set(group)
    require(len(group) == len(elements), "duplicate invariant group matrix")
    require(closure(gens, n, elements).keys() == elements, "extraneous invariant group matrices")
    reflections, forms = mirror_data(group, n)
    require(len(reflections) == integer(item["reflection_count"]), "wrong reflection count")
    generated = closure(reflections, n, elements)
    require(free == (len(generated) == len(group)), "free classification disagrees with reflection generation")
    p_records = array(spec["polynomials"])
    require(len(p_records) == n + int(not free), "wrong number of invariant generators for presentation")
    polynomials = [polynomial(p, n, named=True) for p in p_records]
    by_id(p_records, key="name")
    degrees = tuple(homogeneous_degree(p, (1,)*n) for p in polynomials)
    require(vec(item["degrees"], len(degrees), integer) == degrees, "incorrect invariant degrees")
    for p in polynomials:
        for a in gens:
            require(p == substitute(p, linear_forms(a), n), "proposed polynomial is not group-invariant")
    J = jacobian(polynomials[:n], n)
    require(J and J == polynomial(item["jacobian"], n, canonical=True), "invalid symbolic base Jacobian")
    if free:
        mirrors = mirror_product(forms, n)
        e = next(iter(mirrors))
        ratio = J.get(e, 0)/mirrors[e]
        require(ratio and J == {e: ratio*c for e, c in mirrors.items()}, "Jacobian is not proportional to the product of distinct mirror equations")
    arity = len(polynomials)
    relations = [polynomial(p, arity) for p in array(spec["relations"])]
    claimed_rel = [polynomial(p, arity, canonical=True) for p in array(item["relations"])]
    require(len(relations) == int(not free) and claimed_rel == relations, "incorrect presentation relations")
    rd = tuple(homogeneous_degree(p, degrees) for p in relations)
    require(vec(item["relation_degrees"], len(rd), integer) == rd, "incorrect relation degrees")
    for rel in relations:
        special = (0,)*n + (2,)
        require(special in rel and any(e[-1] == 0 for e in rel)
                and all(e[-1] == 0 or e == special for e in rel), "expected scalar-monic quadratic relation with nonzero base term and no linear term")
        require(not substitute(rel, polynomials, n), "claimed syzygy does not vanish identically")
        require("parity_matrix" in spec, "missing parity witness for quadratic relation")
        parity = mat(spec["parity_matrix"], n)
        require(det(parity) != 0, "singular parity witness")
        images = linear_forms(parity)
        for index, p in enumerate(polynomials):
            wanted = p if index < n else {e: -c for e, c in p.items()}
            require(substitute(p, images, n) == wanted, "parity witness fails on a polynomial generator")
    m, h = molien(group), hilbert(degrees, rd)
    check_series(item["molien"], m, "Molien")
    check_series(item["hilbert"], h, "Hilbert")
    require(m == h, "proposed graded subalgebra has incorrect Hilbert series")


def verify(spec, cert):
    """Return a JSON-serializable summary; raise ValueError for invalid input or claims."""
    record(spec, "schema roots invariants")
    record(cert, "schema input_sha256 roots invariants")
    require(spec["schema"] == "q85-input-v1" and cert["schema"] == "q85-certificate-v1", "schema version mismatch")
    digest = sha256(json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    require(cert["input_sha256"] == digest, "certificate does not bind supplied input")
    for kind, checker in (("roots", verify_root), ("invariants", verify_invariant)):
        for s, c in paired(spec[kind], cert[kind]):
            try:
                checker(s, c)
            except (ValueError, ZeroDivisionError) as exc:
                raise ValueError(f"{kind}/{s['id']}: {exc}") from exc
    return {"valid": True, "input_sha256": digest, "roots": len(spec["roots"]), "invariants": len(spec["invariants"])}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    with Path(path).open(encoding="utf-8") as stream:
        return json.load(stream, object_pairs_hook=unique_keys)


def main(argv):
    try:
        require(len(argv) == 2, "usage: python3 -I checker.py INPUT.json CERT.json")
        summary = verify(read_json(argv[0]), read_json(argv[1]))
    except (ValueError, OSError, RecursionError) as exc:
        print(json.dumps({"valid": False, "error": str(exc)}))
        return 1
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
