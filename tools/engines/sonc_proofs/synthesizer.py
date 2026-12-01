#!/usr/bin/env python3
"""Bounded exact-rational discovery from unlabelled sparse polynomials.

No theorem-name lookup, floating-point optimizer, or checker import is used.
A separate isolated checker subprocess gates the publication of candidates;
the replay driver then independently rechecks the saved certificate.
"""
import argparse
import ast
import itertools as it
import json
import math
import subprocess
import sys
import tempfile
from fractions import Fraction as Q
from pathlib import Path


LIMITS = {"nvars": 6, "terms": 64, "degree": 32, "simplex_trials": 50000,
          "circuit_choices": 4096, "allocation_trials": 10000,
          "half_newton_points": 4096, "gram_basis": 28,
          "gram_free_trials": 4096, "rational_points": 10000,
          "clearing_power": 65536, "power_bits": 65536,
          "parser_terms":4096,"parser_multiplication_pairs":100000}


class SearchLimit(ValueError):
    pass


def rational(value):
    if type(value) is not str:
        raise ValueError("coefficients must be exact rational strings")
    if len(value) > 2048:
        raise ValueError("coefficient exceeds the checker input text limit")
    q = Q(value)
    if str(q) != value:
        raise ValueError("rational strings must be in canonical form")
    if max(abs(q.numerator).bit_length(),q.denominator.bit_length()) > 4096:
        raise ValueError("coefficient exceeds the checker input bit limit")
    return q


def poly_from_problem(problem):
    if type(problem) is not dict or set(problem) != {"nvars", "domain", "terms"}:
        raise ValueError("problem needs exactly nvars, domain, terms")
    n = problem["nvars"]
    if type(n) is not int or not 1 <= n <= 16:
        raise ValueError("nvars must be an integer in 1..16")
    if problem["domain"] not in ("R", "nonnegative"):
        raise ValueError("unknown domain")
    if type(problem["terms"]) is not list:
        raise ValueError("terms must be a list")
    if len(problem["terms"]) > 4096:
        raise ValueError("input exceeds the checker term limit")
    p = {}
    for item in problem["terms"]:
        if type(item) is not list or len(item) != 2:
            raise ValueError("a term is [exponent_vector, rational_string]")
        e, c = item
        if type(e) is not list or len(e) != n or any(type(v) is not int or not 0 <= v <= 256 for v in e) or sum(e) > 512:
            raise ValueError("exponents must be nonnegative integer vectors")
        e = tuple(e)
        if e in p:
            raise ValueError("duplicate exponent vector")
        c = rational(c)
        if c == 0:
            raise ValueError("omit zero coefficients")
        p[e] = c
    return p


def terms(p):
    return [[list(e), str(c)] for e, c in sorted(p.items()) if c]


def add(p, q, scale=Q(1)):
    r = dict(p)
    for e, c in q.items():
        r[e] = r.get(e, Q(0)) + scale*c
        if not r[e]:
            del r[e]
    return r


def multiply(p, q):
    r = {}
    for a, ca in p.items():
        for b, cb in q.items():
            e = tuple(x+y for x, y in zip(a, b))
            r[e] = r.get(e, Q(0)) + ca*cb
    return {e: c for e, c in r.items() if c}


def power(p, k, n, product=multiply):
    r = {(0,)*n: Q(1)}
    while k:
        if k % 2:
            r = product(r, p)
        k //= 2
        if k:
            p = product(p, p)
    return r


def monomial(e, point):
    return math.prod(x**i for x, i in zip(point, e))


def evaluate(p, point):
    return sum((c*monomial(e, point) for e, c in p.items()), Q(0))


def parse_expression(expression, variables, domain="R"):
    """Parse integer/rational polynomial expressions; never eval user text."""
    if not variables or len(set(variables)) != len(variables) or any(not v.isidentifier() for v in variables):
        raise ValueError("variables must be distinct identifiers")
    n = len(variables)
    zero = (0,)*n
    ids = {v: {tuple(int(i == j) for i in range(n)): Q(1)} for j, v in enumerate(variables)}
    tree = ast.parse(expression.replace("^", "**"), mode="eval")

    def checked_poly(p):
        if len(p)>LIMITS["parser_terms"] or any(sum(e)>512 or max(e)>256 for e in p):
            raise SearchLimit("polynomial expansion exceeds the term or degree envelope")
        if any(max(abs(c.numerator).bit_length(),c.denominator.bit_length())>4096 for c in p.values()):
            raise SearchLimit("polynomial expansion exceeds the coefficient bit envelope")
        return p

    def checked_product(a,b):
        if len(a)*len(b)>LIMITS["parser_multiplication_pairs"]:
            raise SearchLimit("polynomial expansion exceeds the multiplication-pair budget")
        return checked_poly(multiply(a,b))

    def go(t):
        if isinstance(t, ast.Constant) and type(t.value) is int:
            return checked_poly({zero: Q(t.value)} if t.value else {})
        if isinstance(t, ast.Name) and t.id in ids:
            return ids[t.id]
        if isinstance(t, ast.UnaryOp) and isinstance(t.op, (ast.UAdd, ast.USub)):
            return {e: c*(-1 if isinstance(t.op, ast.USub) else 1) for e, c in go(t.operand).items()}
        if isinstance(t, ast.BinOp):
            if isinstance(t.op, ast.Pow):
                if not isinstance(t.right, ast.Constant) or type(t.right.value) is not int or not 0 <= t.right.value <= LIMITS["degree"]:
                    raise ValueError("powers must be bounded nonnegative integer literals")
                return power(go(t.left), t.right.value, n,product=checked_product)
            a, b = go(t.left), go(t.right)
            if isinstance(t.op, ast.Add):
                return checked_poly(add(a, b))
            if isinstance(t.op, ast.Sub):
                return checked_poly(add(a, b, Q(-1)))
            if isinstance(t.op, ast.Mult):
                return checked_product(a, b)
            if isinstance(t.op, ast.Div) and set(b) == {zero} and b[zero]:
                return checked_poly({e: c/b[zero] for e, c in a.items()})
        raise ValueError("only polynomial +, -, *, integer powers and rational scalar division are allowed")

    p = go(tree.body)
    result = {"nvars": n, "domain": domain, "terms": terms(p)}
    poly_from_problem(result)
    return result


def rref_system(rows, rhs, width):
    """Exact affine solution x=particular+sum(t_j*directions[j]), or None."""
    a = [[Q(x) for x in row]+[Q(b)] for row, b in zip(rows, rhs)]
    rank = 0
    pivots = []
    for col in range(width):
        pivot = next((i for i in range(rank, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        d = a[rank][col]
        a[rank] = [x/d for x in a[rank]]
        for i in range(len(a)):
            if i != rank and a[i][col]:
                d = a[i][col]
                a[i] = [x-d*y for x, y in zip(a[i], a[rank])]
        pivots.append(col)
        rank += 1
        if rank == len(a):
            break
    if any(not any(row[:width]) and row[width] for row in a):
        return None
    free = [j for j in range(width) if j not in pivots]
    p = [Q(0)]*width
    for i, j in enumerate(pivots):
        p[j] = a[i][width]
    dirs = []
    for j in free:
        d = [Q(0)]*width
        d[j] = Q(1)
        for i, col in enumerate(pivots):
            d[col] = -a[i][j]
        dirs.append(d)
    return p, dirs


def matrix_rank(rows, width=None):
    if width is None:
        width = len(rows[0]) if rows else 0
    sol = rref_system(rows, [Q(0)]*len(rows), width)
    return width-len(sol[1])


def barycentric(vertices, point):
    k = len(vertices)
    rows = [[Q(v[j]) for v in vertices] for j in range(len(point))]+[[Q(1)]*k]
    sol = rref_system(rows, list(point)+[Q(1)], k)
    if sol is None or sol[1]:
        return None
    return sol[0]


def convex_coordinates(points, point, strict=False):
    points = sorted(set(tuple(p) for p in points))
    trials = 0
    for k in range(1, min(len(point)+1, len(points))+1):
        for vs in it.combinations(points, k):
            trials += 1
            if trials > LIMITS["simplex_trials"]:
                raise SearchLimit("convex-coordinate simplex limit")
            w = barycentric(vs, point)
            if w is not None and all(x > 0 if strict else x >= 0 for x in w):
                return vs, w
    return None


def hull_vertices(support):
    support = sorted(set(support))
    return [e for e in support if convex_coordinates([p for p in support if p != e], e) is None]


def intrinsic_coordinates(points):
    if not points:
        return [], []
    n = len(points[0])
    rows = [[p[j]-points[0][j] for p in points[1:]] for j in range(n)]
    keep = []
    rank = 0
    for j in range(n):
        r = matrix_rank([rows[i] for i in keep+[j]], len(points)-1)
        if r > rank:
            keep.append(j)
            rank = r
    return [tuple(p[j] for j in keep) for p in points], keep


def facets(points):
    """Facet vertex index sets, using exact intrinsic affine coordinates."""
    ps, _ = intrinsic_coordinates(points)
    d = len(ps[0]) if ps else 0
    if d == 0:
        return []
    fs = set()
    for ids in it.combinations(range(len(ps)), d):
        base = ps[ids[0]]
        rows = [[ps[i][j]-base[j] for j in range(d)] for i in ids[1:]]
        sol = rref_system(rows, [Q(0)]*len(rows), d)
        if len(sol[1]) != 1:
            continue
        normal = sol[1][0]
        values = [sum((a*(x-b) for a, x, b in zip(normal, p, base)), Q(0)) for p in ps]
        if (all(v >= 0 for v in values) or all(v <= 0 for v in values)) and any(values):
            fs.add(tuple(i for i, v in enumerate(values) if v == 0))
    return sorted(fs)


def pulling_triangulation(points, priority=None):
    points = sorted(set(tuple(p) for p in points))
    if not points:
        return []
    coords, _ = intrinsic_coordinates(points)
    d = len(coords[0])
    if d == 0:
        return [[points[0]]]
    if len(points) == d+1:
        return [points]
    order = priority or points
    apex = next(p for p in order if p in points)
    iapex = points.index(apex)
    result = []
    for face in facets(points):
        if iapex not in face:
            for simplex in pulling_triangulation([points[i] for i in face], order):
                result.append(sorted([apex]+simplex))
    return sorted(result)


def geometry(problem):
    p = poly_from_problem(problem)
    vs = hull_vertices(p)
    triangulations = []
    seen = set()
    for apex in vs:
        tr = pulling_triangulation(vs, [apex]+[v for v in vs if v != apex])
        key = tuple(tuple(s) for s in tr)
        if key not in seen:
            seen.add(key)
            triangulations.append([[list(v) for v in simplex] for simplex in tr])
    allowed = lambda e: problem["domain"] == "nonnegative" or all(x % 2 == 0 for x in e)
    faces = [[vs[i] for i in ids] for ids in facets(vs)]
    support_classification = []
    for e,c in sorted(p.items()):
        location = "vertex" if e in vs else ("relative_boundary" if any(convex_coordinates(f,e) is not None for f in faces) else "relative_interior")
        support_classification.append({"exp":list(e),"coefficient":str(c),"location":location,
                                       "even":all(x%2==0 for x in e),
                                       "requires_circuit": not (c>0 and allowed(e))})
    return {"vertices": [list(v) for v in vs], "affine_dimension": len(intrinsic_coordinates(vs)[1]),
            "support_classification":support_classification,
            "vertex_classification": [{"exp": list(v), "coefficient": str(p[v]),
                                       "even": all(x % 2 == 0 for x in v),
                                       "admissible_positive_outer": p[v] > 0 and allowed(v)} for v in vs],
            "triangulations": triangulations}


def power_comparison(coeffs, weights, tail):
    d = math.lcm(*(w.denominator for w in weights))
    if d > LIMITS["clearing_power"]:
        raise SearchLimit("exact circuit clearing-power limit")
    pairs = [(abs(tail),d)]+[(c/w,int(d*w)) for c,w in zip(coeffs,weights)]
    if sum(max(abs(q.numerator).bit_length(),q.denominator.bit_length())*k for q,k in pairs) > LIMITS["power_bits"]:
        raise SearchLimit("exact circuit power bit limit")
    lhs = abs(tail)**d
    rhs = math.prod((c/w)**int(d*w) for c, w in zip(coeffs, weights))
    return lhs, rhs, d


def circuit_options(positive, beta, n):
    candidates = []
    trials = 0
    for k in range(2, min(n+1, len(positive))+1):
        for vs in it.combinations(sorted(positive), k):
            trials += 1
            if trials > LIMITS["simplex_trials"]:
                raise SearchLimit("circuit simplex limit")
            weights = barycentric(vs, beta)
            if weights is not None and all(w > 0 for w in weights):
                candidates.append((vs, weights))
    return candidates


def find_sonc(p, n, domain, disable):
    allowed = lambda e: domain == "nonnegative" or all(x % 2 == 0 for x in e)
    good = {e: c for e, c in p.items() if c > 0 and allowed(e)}
    bad = [(e, c) for e, c in sorted(p.items()) if e not in good]
    if not bad:
        return {"circuits": [], "remainder": terms(p)}
    if "multi_circuit" in disable and len(bad) > 1:
        return None
    options = [circuit_options(good, e, n) for e, c in bad]
    if any(not cs for cs in options):
        return None
    trial = 0
    for choices in it.islice(it.product(*options), LIMITS["circuit_choices"]):
        usage = {e: [i for i, (vs, _) in enumerate(choices) if e in vs] for e in good}
        if "coefficient_splitting" in disable and any(len(ids) > 1 for ids in usage.values()):
            continue

        def allocations():
            # Equal budget splits preserve all source coefficients exactly.
            yield [{e: good[e]/len(usage[e]) for e in vs} for vs, _ in choices]
            # Proportional demand and rational equality-point allocations.
            demand = [{e: abs(bad[i][1])*w for e, w in zip(vs, ws)} for i, (vs, ws) in enumerate(choices)]
            totals = {e: sum((a.get(e, Q(0)) for a in demand), Q(0)) for e in good}
            yield [{e: a[e]*good[e]/totals[e] for e in a} for a in demand]
            for point in it.islice(it.product([Q(1), Q(1,2), Q(2), Q(1,3), Q(3)], repeat=n), 256):
                yield [{e: abs(bad[i][1])*w*monomial(bad[i][0], point)/monomial(e, point)
                        for e, w in zip(vs, ws)} for i, (vs, ws) in enumerate(choices)]
            # Exact rational two-way allocations permit unequal shared budgets.
            shared = [e for e, ids in usage.items() if len(ids) == 2]
            if shared and len(shared) <= 4 and all(len(ids) <= 2 for ids in usage.values()):
                ratios = sorted({Q(k, d) for d in range(2, 9) for k in range(1, d)})
                for fractions in it.islice(it.product(ratios, repeat=len(shared)), 512):
                    split = dict(zip(shared, fractions))
                    aa = [dict() for _ in choices]
                    for e, ids in usage.items():
                        if len(ids) == 1:
                            aa[ids[0]][e] = good[e]
                        elif len(ids) == 2:
                            aa[ids[0]][e] = good[e]*split[e]
                            aa[ids[1]][e] = good[e]*(1-split[e])
                    yield aa

        for alloc in allocations():
            trial += 1
            if trial > LIMITS["allocation_trials"]:
                return None
            remaining = dict(good)
            circuits = []
            valid = True
            for i, ((vs, ws), aa) in enumerate(zip(choices, alloc)):
                co = [aa[e] for e in vs]
                if any(c <= 0 for c in co) or power_comparison(co, ws, bad[i][1])[0] > power_comparison(co, ws, bad[i][1])[1]:
                    valid = False
                    break
                for e, c in aa.items():
                    remaining[e] -= c
                    if remaining[e] < 0:
                        valid = False
                        break
                if not valid:
                    break
                circuits.append({"outer": [{"exp": list(e), "coeff": str(c), "weight": str(w)}
                                             for e, c, w in zip(vs, co, ws)],
                                 "inner": {"exp": list(bad[i][0]), "coeff": str(bad[i][1])}})
            if valid:
                return {"circuits": circuits, "remainder": terms(remaining)}
    return None


def candidate_points(n, domain):
    grid = [Q(0), Q(1), Q(-1), Q(2), Q(-2), Q(1,2), Q(-1,2), Q(3), Q(-3)]
    if domain == "nonnegative":
        grid = [x for x in grid if x >= 0]
    # Balanced anchors precede a bounded Cartesian product.
    seen = set()
    for x in grid:
        p = (x,)*n
        seen.add(p)
        yield p
    for p in it.islice(it.product(grid, repeat=n), LIMITS["rational_points"]):
        if p not in seen:
            seen.add(p)
            yield p


def half_newton_basis(p, n):
    if not p:
        return []
    vertices = hull_vertices(p)
    bounds = [range((min(e[j] for e in vertices)+1)//2, max(e[j] for e in vertices)//2+1) for j in range(n)]
    count = math.prod(len(r) for r in bounds)
    if count > LIMITS["half_newton_points"]:
        raise SearchLimit("half-Newton lattice bounding range")
    basis = [a for a in it.product(*bounds) if convex_coordinates(vertices, tuple(2*x for x in a)) is not None]
    if len(basis) > LIMITS["gram_basis"]:
        raise SearchLimit("Gram basis limit")
    return basis


def psd_squares(matrix, basis):
    """Exact Schur complements produce weighted squares or reject PSD."""
    a = [list(r) for r in matrix]
    m = len(a)
    out = []
    for k in range(m):
        d = a[k][k]
        if d < 0:
            return None
        if d == 0:
            if any(a[k][j] for j in range(k+1, m)):
                return None
            continue
        row = {basis[j]: a[k][j]/d for j in range(k, m) if a[k][j]}
        out.append({"weight": str(d), "terms": terms(row)})
        for i in range(k+1, m):
            for j in range(i, m):
                a[i][j] -= a[k][i]*a[k][j]/d
                a[j][i] = a[i][j]
    return out


def find_sos(p, n):
    if not p:
        return {"squares": []}
    basis = half_newton_basis(p, n)
    m = len(basis)
    if not m:
        return None
    # Average over every coordinate sign change leaving p invariant.
    sym = [j for j in range(n) if all(e[j] % 2 == 0 for e in p)]
    pairs = [(i, j) for i in range(m) for j in range(i, m)
             if all((basis[i][k]-basis[j][k]) % 2 == 0 for k in sym)]
    index = {ij: k for k, ij in enumerate(pairs)}
    width = len(pairs)
    coefficient_rows = {}
    for k, (i, j) in enumerate(pairs):
        e = tuple(x+y for x, y in zip(basis[i], basis[j]))
        coefficient_rows.setdefault(e, [Q(0)]*width)[k] = Q(1 if i == j else 2)
    if any(e not in coefficient_rows for e in p):
        return None
    rows = list(coefficient_rows.values())
    rhs = [p.get(e, Q(0)) for e in coefficient_rows]
    zeros = [point for point in candidate_points(n, "R") if evaluate(p, point) == 0]
    for point in zeros[:48]:
        values = [monomial(e, point) for e in basis]
        for i in range(m):
            row = [Q(0)]*width
            for j in range(m):
                k = index.get((min(i, j), max(i, j)))
                if k is not None:
                    row[k] += values[j]
            rows.append(row)
            rhs.append(Q(0))
    sol = rref_system(rows, rhs, width)
    if sol is None:
        return None
    particular, directions = sol
    grid = [Q(0), Q(1), Q(-1), Q(2), Q(-2), Q(1,2), Q(-1,2), Q(3), Q(-3), Q(4), Q(-4)]
    choices = it.islice(it.product(grid, repeat=len(directions)), LIMITS["gram_free_trials"])
    for parameters in choices:
        vec = [x+sum((t*d[j] for t, d in zip(parameters, directions)), Q(0)) for j, x in enumerate(particular)]
        mat = [[Q(0)]*m for _ in range(m)]
        for v, (i, j) in zip(vec, pairs):
            mat[i][j] = mat[j][i] = v
        squares = psd_squares(mat, basis)
        if squares is not None:
            return {"squares": squares}
    return None


def multiplier_candidates(n):
    # q is explicitly a sum of squared affine monomials. No input name is used.
    zero = (0,)*n
    unit = [tuple(int(i == j) for i in range(n)) for j in range(n)]
    for size in range(1, min(n, 3)+1):
        for ids in it.combinations(range(n), size):
            for include_one in (False, True):
                factors = [{unit[i]: Q(1)} for i in ids]
                if include_one:
                    factors.append({zero: Q(1)})
                q = {}
                for t in factors:
                    q = add(q, multiply(t, t))
                yield q, factors


def find_rational_sos(p, n):
    for q, factors in multiplier_candidates(n):
        try:
            cert = find_sos(multiply(q, p), n)
        except SearchLimit:
            continue
        if cert is not None:
            # q*f=sum(w*p_i²), q=sum(t_j²) -> q²*f=sum(w*(t_j*p_i)²).
            squares = []
            for s in cert["squares"]:
                h = {tuple(e): Q(c) for e, c in s["terms"]}
                for t in factors:
                    squares.append({"weight": s["weight"], "terms": terms(multiply(t, h))})
            return {"denominator": terms(q), "squares": squares}
    return None


def _synthesize_candidate(problem, disable=None):
    p = poly_from_problem(problem)
    n = problem["nvars"]
    domain = problem["domain"]
    disable = set(disable or ())
    known = {"sonc", "sos", "rational_sos", "counterexample", "multi_circuit", "coefficient_splitting"}
    if not disable <= known:
        raise ValueError("unknown ablation rule")
    base = {"schema": "q70.v1", "problem": problem}

    def result(status, certificate):
        return dict(base, status=status, certificate=certificate)

    reasons = []
    if n > LIMITS["nvars"] or len(p) > LIMITS["terms"] or max(map(sum, p), default=0) > LIMITS["degree"]:
        return result("unknown", {"reason": "input exceeds disclosed synthesis limits", "limits": dict(LIMITS)})
    if "counterexample" not in disable:
        for point in candidate_points(n, domain):
            value = evaluate(p, point)
            if value < 0:
                return result("counterexample", {"point": [str(v) for v in point], "value": str(value)})
    for branch, finder in [("sonc", lambda: find_sonc(p, n, domain, disable)),
                           ("sos", lambda: find_sos(p, n)),
                           ("rational_sos", lambda: find_rational_sos(p, n))]:
        if branch in disable:
            continue
        try:
            cert = finder()
        except SearchLimit as exc:
            reasons.append(str(exc))
            cert = None
        if cert is not None:
            return result("proved_"+branch, cert)
    reason = "bounded exact searches found no certificate; this is not a nonmembership or negativity proof"
    if reasons:
        reason += "; "+"; ".join(reasons)
    return result("unknown", {"reason": reason, "limits": dict(LIMITS)})


def synthesize(problem, disable=None):
    """Publish only a candidate accepted by the separate checker process.

    The mathematical search is above; this gate handles the checker's bounded
    encoding and arithmetic envelope as well as ordinary malformed candidates.
    Checker rejection cannot turn into a positive or negative theorem claim.
    """
    poly_from_problem(problem)
    known = {"sonc","sos","rational_sos","counterexample","multi_circuit","coefficient_splitting"}
    if not set(disable or ()) <= known:
        raise ValueError("unknown ablation rule")
    try:
        document = _synthesize_candidate(problem,disable)
    except (SearchLimit,OverflowError,ValueError) as error:
        return {"schema":"q70.v1","problem":problem,"status":"unknown",
                "certificate":{"reason":"candidate search exceeded its exact arithmetic or encoding envelope: "+str(error)[:512],"limits":dict(LIMITS)}}
    if document["status"] == "unknown":
        return document
    checker = Path(__file__).resolve().with_name("checker.py")
    if not checker.is_file():
        raise RuntimeError("checker.py is required for the isolated publication gate")
    failure = ""
    with tempfile.TemporaryDirectory(prefix="q70-emission-") as td:
        directory = Path(td)
        encoded = json.dumps(document)
        if len(encoded.encode("utf-8")) > 4*1024*1024:
            failure = "candidate exceeds the checker file limit"
        else:
            (directory/"candidate.json").write_text(encoded)
            (directory/"input.json").write_text(json.dumps(problem))
            try:
                proc = subprocess.run([sys.executable,"-I",str(checker),str(directory/"candidate.json"),"--problem",str(directory/"input.json")],cwd=directory,capture_output=True,text=True,timeout=30)
                outcome = json.loads(proc.stdout)
                if proc.returncode == 0 and outcome.get("verified") is True and outcome.get("status") == document["status"]:
                    return document
                failure = str(outcome.get("error","checker did not verify candidate"))[:512]
            except (subprocess.TimeoutExpired,json.JSONDecodeError):
                failure = "checker subprocess time or output limit"
    return {"schema":"q70.v1","problem":problem,"status":"unknown",
            "certificate":{"reason":"candidate was not published because its isolated checker gate failed: "+failure,"limits":dict(LIMITS)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="raw q70 problem JSON")
    source.add_argument("--expression", help="rational polynomial text; no theorem tags")
    parser.add_argument("--variables", default="x,y")
    parser.add_argument("--domain", choices=["R", "nonnegative"], default="R")
    parser.add_argument("--disable", default="", help="comma separated disclosed search-rule ablations")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--geometry", type=Path)
    args = parser.parse_args()
    if args.input:
        p = json.loads(args.input.read_text())
    else:
        p = parse_expression(args.expression, args.variables.split(","), args.domain)
    result = synthesize(p, set(filter(None, args.disable.split(","))))
    text = json.dumps(result, indent=2)+"\n"
    if args.output:
        args.output.write_text(text)
    else:
        print(text, end="")
    if args.geometry:
        args.geometry.write_text(json.dumps(geometry(p), indent=2)+"\n")


if __name__ == "__main__":
    main()
