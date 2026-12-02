"""Exact certificate-producing nonlinear repair for the classes in SCHEMA.md.

Usage: python engine.py INPUT.json [-o OUTPUT.json]
All arithmetic affecting mathematical decisions is rational or algebraic.
The independent verifier is checker.py; this module never invokes it.
"""
import argparse
from fractions import Fraction
from itertools import product
import json
import sys
from math import isqrt, prod
from pathlib import Path

if __package__:
    from .grid import optimize_grid
    from .exact import (Q, qs, mp, emit, padd, psub, pscale, pmul, peval,
                        pdegree, inverse, matvec, positive_definite, utr,
                        usub, umul, uscale, uderiv, isolate_roots,
                        sign_at_root, BudgetExceeded)
else:
    from grid import optimize_grid
    from exact import (Q, qs, mp, emit, padd, psub, pscale, pmul, peval,
                       pdegree, inverse, matvec, positive_definite, utr,
                       usub, umul, uscale, uderiv, isolate_roots,
                       sign_at_root, BudgetExceeded)


class Unsupported(ValueError):
    """Valid input outside the proved decision class."""


def _constant(n, value):
    value = Q(value)
    return {(0,) * n: value} if value else {}


def _coordinate(n, i):
    exps = [0] * n
    exps[i] = 1
    return {tuple(exps): Q(1)}


def _vec(v):
    return [qs(x) for x in v]


def _mat(a):
    return [_vec(row) for row in a]


def _dot(a, b):
    return sum((x*y for x, y in zip(a, b)), Q(0))


def _no_floats(value):
    if isinstance(value, float):
        raise ValueError("floating-point JSON numbers are not exact inputs")
    if isinstance(value, dict):
        for v in value.values():
            _no_floats(v)
    elif isinstance(value, list):
        for v in value:
            _no_floats(v)


def _read_set(value, n):
    if not isinstance(value, dict) or set(value) - {"eq", "ge"}:
        raise ValueError("a set must have only eq/ge polynomial lists")
    if any(not isinstance(value.get(k, []), list) for k in ("eq", "ge")):
        raise ValueError("eq/ge must be lists")
    return {k: [mp(p, n) for p in value.get(k, [])] for k in ("eq", "ge")}


def _validate(spec):
    _no_floats(spec)
    if not isinstance(spec, dict) or type(spec.get("version")) is not int or spec["version"] != 1:
        raise ValueError("version must be integer 1")
    names = spec.get("variables")
    if (not isinstance(names, list) or len(names) < 2 or
            any(not isinstance(x, str) or not x for x in names) or len(set(names)) != len(names)):
        raise ValueError("variables must be distinct nonempty strings, dimension >=2")
    n = len(names)
    requests = spec.get("requests")
    allowed = {"retraction", "view", "fold", "cue", "chart", "pl", "wall"}
    if (not isinstance(requests, list) or not requests or
            any(not isinstance(x, str) or x not in allowed for x in requests) or
            len(set(requests)) != len(requests)):
        raise ValueError("requests must be a nonempty list of distinct supported operations")
    legal = _read_set(spec.get("legal"), n)
    ambient = _read_set(spec.get("ambient", {"eq": [], "ge": []}), n)
    if any(t in requests for t in ("retraction", "view", "pl", "wall")) and "ambient" not in spec:
        raise ValueError("geometric repairs require an ambient set")
    policy = spec.get("policy", {})
    flags = {"allow_cut", "allow_enrichment", "allow_change_repair", "allow_cue", "allow_chart"}
    if not isinstance(policy, dict) or set(policy) - flags - {"budget"}:
        raise ValueError("unrecognized policy field")
    if any(type(policy[k]) is not bool for k in flags if k in policy):
        raise ValueError("policy flags must be Booleans")
    budget = policy.get("budget", 4096)
    if type(budget) is not int or budget <= 0:
        raise ValueError("budget must be a positive integer")
    pol = {k: policy.get(k, True) for k in flags}
    pol["budget"] = budget
    view = mp(spec["view"], n) if "view" in spec else None
    if any(t in requests for t in ("view", "fold")) and view is None:
        raise ValueError("a view polynomial is required")
    if "sign_coordinate" in spec:
        mp(spec["sign_coordinate"], n)
    cand = None
    if "candidate_retraction" in spec:
        if not isinstance(spec["candidate_retraction"], list) or len(spec["candidate_retraction"]) != n:
            raise ValueError("candidate_retraction needs one polynomial per coordinate")
        cand = [mp(p, n) for p in spec["candidate_retraction"]]
    cue = None
    if "cue" in requests:
        raw = spec.get("cue")
        if not isinstance(raw, dict):
            raise ValueError("cue request needs cue data")
        degree = raw.get("degree_limit")
        if type(degree) is not int or degree < 0:
            raise ValueError("cue degree_limit must be a nonnegative integer")
        if not isinstance(raw.get("vocabulary"), str):
            raise ValueError("cue vocabulary must be declared")
        cue = {"candidate": mp(raw["candidate"], n), "target": mp(raw["target"], n),
               "degree_limit": degree, "vocabulary": raw["vocabulary"]}
    chart = None
    if any(t in requests for t in ("chart", "wall")):
        raw = spec.get("chart")
        if not isinstance(raw, dict):
            raise ValueError("chart/wall request needs chart data")
        chart = {}
        for key in ("half_widths", "weights", "steps"):
            values = raw.get(key)
            if not isinstance(values, list) or len(values) != n:
                raise ValueError(key + " needs one rational per coordinate")
            chart[key] = list(map(Q, values))
            if any(v <= 0 for v in chart[key]):
                raise ValueError(key + " must be strictly positive")
        chart["epsilon"] = Q(raw.get("epsilon", "1/100"))
        if chart["epsilon"] <= 0:
            raise ValueError("epsilon must be positive")
        points, labels = raw.get("points", []), raw.get("labels", [])
        if not isinstance(points, list) or not isinstance(labels, list) or len(points) != len(labels):
            raise ValueError("points and labels must be equal-length lists")
        if any(not isinstance(p, list) or len(p) != n for p in points):
            raise ValueError("task point dimension mismatch")
        if any(type(label) not in (int, str) for label in labels):
            raise ValueError("task labels must be strings or integers")
        chart["points"] = [list(map(Q, p)) for p in points]
        chart["labels"] = labels
        counts = [2*h/s for h, s in zip(chart["half_widths"], chart["steps"])]
        if any(v.denominator != 1 for v in counts):
            raise ValueError("each viewport width must be an integer number of grid cells")
        chart["counts"] = [v.numerator for v in counts]
    return n, requests, legal, ambient, pol, view, cue, chart, cand


def _quadric(f, n):
    if pdegree(f) != 2:
        raise Unsupported("the legal polynomial is not a nondegenerate quadratic")
    a = [[Q(0) for _ in range(n)] for _ in range(n)]
    lin = [Q(0)] * n
    for exps, coeff in f.items():
        degree = sum(exps)
        if degree == 1:
            lin[exps.index(1)] += coeff
        elif degree == 2:
            indices = [i for i, v in enumerate(exps) for _ in range(v)]
            i, j = indices
            if i == j:
                a[i][i] += coeff
            else:
                a[i][j] += coeff/2
                a[j][i] += coeff/2
    try:
        inv = inverse(a)
    except (ValueError, ZeroDivisionError):
        raise Unsupported("the quadratic matrix is singular") from None
    center = [-v/2 for v in matvec(inv, lin)]
    multiplier = -peval(f, center)
    if multiplier == 0:
        raise Unsupported("the quadratic level has zero centered level")
    matrix = [[v/multiplier for v in row] for row in a]
    if not positive_definite(matrix):
        raise Unsupported("the normalized quadratic matrix is not positive definite")
    q = padd(pscale(f, 1/multiplier), _constant(n, 1))
    return {"center": center, "matrix": matrix, "inverse": inverse(matrix),
            "multiplier": multiplier, "q": q}


def _in_q(f, q, n):
    key = next(e for e in q if sum(e) > 0)
    a = f.get(key, Q(0))/q[key]
    rest = psub(f, pscale(q, a))
    if any(sum(e) for e in rest):
        raise Unsupported("a defining polynomial is not affine in the normalized quadratic")
    return a, rest.get((0,)*n, Q(0))


def _geometry(legal, ambient, n):
    if len(legal["eq"]) == 1 and not legal["ge"]:
        g = _quadric(legal["eq"][0], n)
        if ambient["eq"]:
            raise Unsupported("quadratic-band ambient equations are not supported")
        lower, upper = Q(0), None
        for f in ambient["ge"]:
            a, b = _in_q(f, g["q"], n)
            if a > 0:
                lower = max(lower, -b/a)
            elif a < 0:
                upper = -b/a if upper is None else min(upper, -b/a)
            elif b < 0:
                raise Unsupported("the ambient set is empty")
        if upper is None or not (0 <= lower <= 1 <= upper):
            raise Unsupported("ambient is not a bounded quadratic band retaining the legal level")
        g.update(kind="band", lower=lower, upper=upper)
        return g
    if not legal["eq"] and len(legal["ge"]) == 1:
        g = _quadric(pscale(legal["ge"][0], -1), n)
        if g["multiplier"] <= 0:
            raise Unsupported("the legal inequality defines the exterior, not the quadratic body")
        g.update(kind="body")
        return g
    raise Unsupported("legal set is outside the one-quadratic level/body class")


def _get_view(poly, n):
    if poly is None or pdegree(poly) > 1:
        raise Unsupported("view must be a nonconstant affine function of one coordinate")
    terms = [(e.index(1), c) for e, c in poly.items() if sum(e) == 1]
    if len(terms) != 1:
        raise Unsupported("view must depend on exactly one coordinate")
    return terms[0][0], terms[0][1], poly.get((0,)*n, Q(0))


def _rational_sqrt(r):
    if r < 0:
        return None
    a, b = isqrt(r.numerator), isqrt(r.denominator)
    return Q(a)/b if a*a == r.numerator and b*b == r.denominator else None


def _below_sqrt(r, epsilon, budget):
    exact = _rational_sqrt(r)
    if exact is not None:
        return exact
    den = 1
    for _ in range(budget):
        num = isqrt((r.numerator*den*den)//r.denominator)
        value = Q(num)/den
        if value > 0 and (value+epsilon)**2 > r:
            return value
        den *= 2
    raise BudgetExceeded("rational square-root approximation budget exhausted")


def _between_squared(low, high, budget):
    """Return rational t>0 with low<t*t<high, without square-root rounding."""
    if not (0 <= low < high):
        raise ValueError("empty squared interval")
    den = 1
    for _ in range(budget):
        num = isqrt((low.numerator*den*den)//low.denominator) + 1
        t = Q(num)/den
        if t*t < high:
            return t
        den *= 2
    raise BudgetExceeded("rational fibre witness search budget exhausted")


def _sign_surd(a, b, r):
    a, b, r = Q(a), Q(b), Q(r)
    if r < 0:
        raise ValueError("negative radicand")
    if not b or not r:
        return (a > 0) - (a < 0)
    if not a:
        return (b > 0) - (b < 0)
    if (a > 0) == (b > 0):
        return 1 if a > 0 else -1
    delta = a*a-b*b*r
    return ((a > 0) - (a < 0))*((delta > 0)-(delta < 0))


def _surd_mul(a, b, r):
    return (a[0]*b[0]+a[1]*b[1]*r, a[0]*b[1]+a[1]*b[0])


def _algebraic_eval(poly, point):
    base, direction, r = point
    total = (Q(0), Q(0))
    for exps, coeff in poly.items():
        term = (coeff, Q(0))
        for i, exponent in enumerate(exps):
            factor, power = (base[i], direction[i]), exponent
            while power:
                if power & 1:
                    term = _surd_mul(term, factor, r)
                factor = _surd_mul(factor, factor, r)
                power >>= 1
        total = (total[0]+term[0], total[1]+term[1])
    return total


def _point_json(point):
    base, direction, r = point
    return {"base": _vec(base), "direction": _vec(direction), "radicand": qs(r)}


def _set_holds(s, point):
    return all(peval(p, point) == 0 for p in s["eq"]) and all(peval(p, point) >= 0 for p in s["ge"])


def _algebraic_set_holds(s, point):
    def sign(p):
        a, b = _algebraic_eval(p, point)
        return _sign_surd(a, b, point[2])
    return all(sign(p) == 0 for p in s["eq"]) and all(sign(p) >= 0 for p in s["ge"])


def _floor_surd(a, b, r):
    bound = abs(a)+abs(b)*(r+1)+2
    upper = bound.numerator//bound.denominator+1
    lo, hi = -upper, upper
    while hi-lo > 1:
        mid = (lo+hi)//2
        if _sign_surd(a-mid, b, r) >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def _cells(point, center, scales, chart):
    base, direction, radicand = point
    cells = []
    for i, (h, step, count) in enumerate(zip(chart["half_widths"], chart["steps"], chart["counts"])):
        a, b = scales[i]*(base[i]-center[i]), scales[i]*direction[i]
        if _sign_surd(a+h, b, radicand) < 0 or _sign_surd(a-h, b, radicand) > 0:
            raise ValueError("task point is outside the chart viewport")
        k = _floor_surd((a+h)/step, b/step, radicand)
        cells.append(min(k, count-1))
    return cells


def _collisions(cells, labels):
    for i in range(len(cells)):
        for j in range(i):
            if labels[i] != labels[j] and cells[i] == cells[j]:
                return j, i, cells[i]
    return None


def _radial_data(g):
    mu = 1/max(sum(abs(x) for x in row) for row in g["inverse"])
    top = max(sum(abs(x) for x in row) for row in g["matrix"])
    radius2 = mu/top**2
    safe = min(Q(1), radius2)/8
    return {"geometry": g["id"], "cut_dimension": 0 if g["lower"] == 0 else -1,
            "cut_cardinality": 1 if g["lower"] == 0 else 0,
            "mu": qs(mu), "Lambda": qs(top), "reach_lower_squared": qs(radius2),
            "safe_margin": qs(safe)}


def radial_point(center, matrix, point):
    """Exact quadratic-point value of radial normalization at a rational point."""
    center = list(map(Q, center)); matrix = [list(map(Q, row)) for row in matrix]
    point = list(map(Q, point))
    u = [x-c for x, c in zip(point, center)]
    q = _dot(u, matvec(matrix, u))
    if q <= 0:
        raise ValueError("radial repair is undefined at the center")
    return _point_json((center, u, 1/q))


def fibre_point(center, matrix, coordinate, point):
    """Exact fibre repair value; a removed-axis point raises ValueError."""
    c = list(map(Q, center)); b = [list(map(Q, row)) for row in matrix]
    x = list(map(Q, point)); inv = inverse(b); k = inv[coordinate][coordinate]
    t = x[coordinate]-c[coordinate]
    axis = [row[coordinate] for row in inv]
    h = [a+t*v/k for a, v in zip(c, axis)]
    mu = t*t/k
    if mu >= 1:
        return _point_json((c, [v if t > 0 else -v for v in axis], 1/k))
    v = [a-d for a, d in zip(x, h)]
    z = _dot(v, matvec(b, v))
    if z == 0:
        raise ValueError("point lies on the removed fibre axis")
    return _point_json((h, v, (1-mu)/z))


class _Run:
    def __init__(self, spec):
        self.spec = spec
        (self.n, self.requests, self.legal, self.ambient, self.policy,
         self.view_poly, self.cue, self.chart, self.candidate) = _validate(spec)
        self.certificates = []
        self.decisions = {}
        self.by_id = {}
        self.g = None
        self.radial = None
        self.view = None
        self.enrichment = None
        self.fibre = None
        self.cue_id = None
        self.chart_ids = []
        self.strategies = []
        self.budget = self.policy["budget"]

    def add(self, rule, **data):
        c = {"id": "c"+str(len(self.certificates)), "rule": rule, **data}
        self.certificates.append(c)
        self.by_id[c["id"]] = c
        return c["id"]

    def decide(self, operation, status, ids, reason):
        self.decisions[operation] = {"status": status, "certificates": list(dict.fromkeys(ids)), "reason": reason}

    def geometry(self):
        try:
            g = _geometry(self.legal, self.ambient, self.n)
        except Unsupported:
            if len(self.legal["eq"]) != 1 or self.legal["ge"]:
                raise
            g = _quadric(self.legal["eq"][0], self.n)
            g["kind"] = "level"
        data = {"center": _vec(g["center"]), "matrix": _mat(g["matrix"]),
                "multiplier": qs(g["multiplier"])}
        if g["kind"] == "band":
            data.update(lower=qs(g["lower"]), upper=qs(g["upper"]))
        g["id"] = self.add("quadratic_"+g["kind"], **data)
        self.g = g

    def geometry_repairs(self):
        g = self.g
        if g is None or g["kind"] != "band":
            raise Unsupported("retraction/PL/view repair requires a recognized quadratic band")
        ids = [g["id"]]
        if g["lower"] == 0:
            ids.append(self.add("topological_no_retraction", geometry=g["id"], homology_degree=self.n-1))
        self.radial = self.add("radial_repair", **_radial_data(g))
        ids.append(self.radial)
        admissible = g["lower"] > 0 or self.policy["allow_cut"]
        if "retraction" in self.requests:
            self.decide("retraction", "CERTIFIED" if admissible else "OBSTRUCTED", ids,
                        "Radial algebraic repair with a minimum cardinality cut." if admissible else
                        "A continuous global retraction is impossible and cuts are forbidden.")
        if "view" not in self.requests and admissible:
            self.strategies.append(("radial_plain", self.radial, None))
        if "pl" in self.requests:
            if g["lower"] < g["upper"]:
                pid = self.add("pl_no_retraction", geometry=g["id"])
                self.decide("pl", "OBSTRUCTED", [g["id"], pid, self.radial],
                            "Finite ambient piecewise-affine repair cannot absorb this exact curved law; radial repair does.")
            else:
                self.decide("pl", "CERTIFIED", [g["id"], self.radial],
                            "M=C, so the identity is an affine restriction; the collar obstruction does not apply.")

    def view_repairs(self):
        g = self.g
        if g is None or g["kind"] != "band" or self.radial is None:
            raise Unsupported("view repair requires a recognized quadratic band")
        i, scale, offset = _get_view(self.view_poly, self.n)
        k = g["inverse"][i][i]
        self.view = self.add("coordinate_view", geometry=g["id"], coordinate=i,
                             scale=qs(scale), offset=qs(offset), k=qs(k))
        ids = [self.view, self.radial]
        # A rational witness to the fibre-ball obstruction exists by density.
        if g["lower"] < 1:
            t = _between_squared(g["lower"]*k, k, self.budget)
            ids.append(self.add("fibre_no_commuting_retraction", geometry=g["id"], view=self.view,
                                t=qs(t), qmin=qs(t*t/k)))
        # Exact pair with equal projected coordinate but unequal radial scale.
        if g["lower"] < g["upper"]:
            t = _between_squared(g["lower"]*k, g["upper"]*k, self.budget)
            axis = [row[i] for row in g["inverse"]]
            first = [c+t*v/k for c, v in zip(g["center"], axis)]
            j = next(j for j in range(self.n) if j != i)
            qfirst = t*t/k
            step = Q(1)
            for _ in range(self.budget):
                if qfirst+g["matrix"][j][j]*step*step <= g["upper"]:
                    break
                step /= 2
            else:
                raise BudgetExceeded("radial view witness budget exhausted")
            second = first[:]; second[j] += step
            ids.append(self.add("radial_fibre_failure", geometry=g["id"], view=self.view,
                                first=_vec(first), second=_vec(second)))
        same = g["lower"] == g["upper"] == 1
        radial_allowed = g["lower"] > 0 or self.policy["allow_cut"]
        if same:
            self.strategies.append(("radial_plain", self.radial, None))
        if self.policy["allow_enrichment"] and radial_allowed and not same:
            self.enrichment = self.add("coarsest_enrichment", geometry=g["id"], view=self.view, radial=self.radial)
            ids.append(self.enrichment)
            self.strategies.append(("radial_enriched", self.radial, self.enrichment))
        if self.policy["allow_change_repair"] and (g["lower"] == 1 or self.policy["allow_cut"]) and not same:
            self.fibre = self.add("fibre_repair", geometry=g["id"], view=self.view,
                                  cut_dimension=1 if g["lower"] < 1 else -1,
                                  safe_margin="0" if g["lower"] < 1 else self.by_id[self.radial]["safe_margin"])
            ids.append(self.fibre)
            self.strategies.append(("fibre", self.fibre, None))
        if "sign_coordinate" in self.spec and self.n == 2 and g["upper"] > 1:
            j = 1-i
            conditional = padd(psub(_coordinate(self.n, j), _constant(self.n, g["center"][j])),
                               pscale(psub(_coordinate(self.n, i), _constant(self.n, g["center"][i])),
                                      -g["inverse"][j][i]/k))
            supplied = mp(self.spec["sign_coordinate"], self.n)
            e = next(iter(conditional))
            multiple = supplied.get(e, Q(0))/conditional[e]
            if multiple and supplied == pscale(conditional, multiple):
                ids.append(self.add("sign_enrichment_no_retraction", geometry=g["id"], view=self.view,
                                    branch_polynomial=emit(supplied), branch_multiplier=qs(multiple)))
        status = "CERTIFIED" if self.strategies else "OBSTRUCTED"
        self.decide("view", status, ids,
                    "Complete quadratic-band view criterion and explicit policy alternatives." if self.strategies else
                    "Every allowed base-view/global strategy is obstructed by the certified fibre or radial failure.")

    def folds(self):
        if self.n != 2 or len(self.legal["eq"]) != 1 or self.legal["ge"]:
            raise Unsupported("discriminant audit requires one plane-curve equation")
        i, _, _ = _get_view(self.view_poly, self.n)
        j, f = 1-i, self.legal["eq"][0]
        columns = [dict(), dict(), dict()]
        for exps, value in f.items():
            if exps[j] > 2:
                raise Unsupported("the eliminated variable has degree greater than two")
            columns[exps[j]][exps[i]] = columns[exps[j]].get(exps[i], Q(0))+value
        def dense(p):
            return utr([p.get(k, Q(0)) for k in range(max(p, default=-1)+1)])
        c, b, aa = map(dense, columns)
        if len(aa) != 1 or aa[0] == 0:
            raise Unsupported("quadratic discriminant audit requires a nonzero constant leading coefficient")
        a = aa[0]
        disc = usub(umul(b, b), uscale(c, 4*a))
        intervals = isolate_roots(disc, self.budget) if disc else []
        derivative_signs = [sign_at_root(disc, lo, hi, uderiv(disc), self.budget)
                            for lo, hi in intervals]
        cid = self.add("quadratic_discriminant", view_coordinate=i, eliminated_coordinate=j,
                       a=qs(a), b=_vec(b), c=_vec(c), discriminant=_vec(disc),
                       resultant=_vec(uscale(disc, -a)), derivative_signs=derivative_signs,
                       intervals=[_vec(x) for x in intervals], degenerate=not bool(disc))
        self.decide("fold", "CERTIFIED", [cid],
                    "The exact discriminant and all real root isolations are certified; folds alone imply no obstruction.")

    def cues(self):
        g, cue = self.g, self.cue
        if g is None or g["kind"] != "body" or cue["vocabulary"] != "single_threshold":
            raise Unsupported("cue synthesis requires a quadratic body and the single-threshold vocabulary")
        a, b = _in_q(cue["target"], g["q"], self.n)
        if a >= 0 or not (0 <= b/(-a) < 1):
            raise Unsupported("target is not a positive multiple of tau-Q with 0<=tau<1")
        tau = b/(-a)
        target = self.add("nested_target", geometry=g["id"], tau=qs(tau), multiplier=qs(-a))
        impossible = self.add("affine_cue_impossible", geometry=g["id"], target=target)
        ids = [g["id"], target, impossible]
        candidate = cue["candidate"]
        candidate_exact = False
        try:
            ca, cb = _in_q(candidate, g["q"], self.n)
            candidate_exact = ca < 0 and cb/(-ca) == tau
        except Unsupported:
            pass
        diagnosed = False
        if pdegree(candidate) <= 1:
            lin = [candidate.get(next(iter(_coordinate(self.n, i))), Q(0)) for i in range(self.n)]
            constant = peval(candidate, g["center"])
            direction = matvec(g["inverse"], lin)
            support = _dot(lin, direction)
            if _sign_surd(constant, Q(1), support) < 0:
                ids.append(self.add("cue_empty", geometry=g["id"], constant=qs(constant),
                                    linear=_vec(lin), support_squared=qs(support)))
            else:
                if support:
                    point = (g["center"], direction, 1/support)
                else:
                    direction = [Q(0)]*self.n; direction[0] = Q(1)
                    point = (g["center"], direction, 1/g["matrix"][0][0])
                ids.append(self.add("cue_leak", geometry=g["id"], target=target, point=_point_json(point)))
            diagnosed = True
        elif not candidate_exact:
            for point in self.rational_points(g["center"]):
                if _set_holds(self.legal, point) and peval(candidate, point) >= 0 and peval(cue["target"], point) < 0:
                    ids.append(self.add("cue_leak", geometry=g["id"], target=target,
                                        point=_point_json((point, [Q(0)]*self.n, Q(0)))))
                    diagnosed = True
                    break
        if cue["degree_limit"] < 2:
            self.decide("cue", "OBSTRUCTED", ids, "No affine threshold can accept the center without leakage.")
        elif candidate_exact or self.policy["allow_cue"]:
            self.cue_id = self.add("cue_repair", geometry=g["id"], target=target,
                                   polynomial=emit(candidate if candidate_exact else
                                                   psub(_constant(self.n, tau), g["q"])),
                                   degree=2, changed=not candidate_exact)
            ids.append(self.cue_id)
            self.decide("cue", "CERTIFIED", ids, "The quadratic threshold equals the target predicate on every legal state.")
        else:
            self.decide("cue", "OBSTRUCTED" if diagnosed else "INCONCLUSIVE", ids,
                        "Cue changes are forbidden; the candidate cannot meet the task." if diagnosed else
                        "Cue changes are forbidden and no supported proof decides this candidate.")

    def charts(self):
        g, chart = self.g, self.chart
        if g is None:
            raise Unsupported("diagonal chart optimization requires a recognized quadratic level or body")
        support = [g["inverse"][i][i] for i in range(self.n)]
        sup2 = min(w*w*h*h/k for w, h, k in zip(chart["weights"], chart["half_widths"], support))
        attained = _rational_sqrt(sup2) is not None
        bound = self.add("chart_bound", geometry=g["id"], support_squared=_vec(support),
                         supremum_squared=qs(sup2), attained=attained)
        ids = [g["id"], bound]
        if not self.policy["allow_chart"]:
            violation = None
            for i, (k, h) in enumerate(zip(support, chart["half_widths"])):
                if k > h*h:
                    violation = {"axis": i, "source": "legal_support", "value_squared": qs(k)}
                    break
            if violation is None:
                for j, point in enumerate(chart["points"]):
                    for i, h in enumerate(chart["half_widths"]):
                        value2 = (point[i]-g["center"][i])**2
                        if value2 > h*h:
                            violation = {"axis": i, "source": "task_point", "index": j,
                                         "value_squared": qs(value2)}
                            break
                    if violation:
                        break
            if violation:
                ids.append(self.add("fixed_chart_viewport_obstruction", geometry=g["id"], **violation))
                self.decide("chart", "OBSTRUCTED", ids,
                            "The fixed centered identity chart cannot fit the legal set or a task point in the viewport.")
                return
        distinct = len(set(chart["labels"]))
        if distinct > prod(chart["counts"]):
            pid = self.add("grid_packing_obstruction", cell_counts=chart["counts"], distinct_labels=distinct)
            ids.append(pid)
            if "chart" in self.requests:
                self.decide("chart", "OBSTRUCTED", ids, "Task labels outnumber all display cells.")
            return
        optimum = optimize_grid(g["center"], support, chart, self.budget)
        grid_bound = self.add("grid_chart_optimum", geometry=g["id"], bound=bound,
                              feasible=optimum["feasible"],
                              supremum_squared=qs(optimum["supremum_squared"]) if optimum["feasible"] else None,
                              attained=optimum["attained"], axis_atom_counts=optimum["axis_atom_counts"],
                              boxes_checked=optimum["boxes_checked"])
        ids.append(grid_bound)
        if not optimum["feasible"]:
            if "chart" in self.requests:
                self.decide("chart", "OBSTRUCTED", ids,
                            "Exhaustive grid atom products exclude every positive rational diagonal chart.")
            return
        joint_sup2 = optimum["supremum_squared"]
        candidates = [("identity", [Q(1)]*self.n)]
        if self.policy["allow_chart"]:
            scales = optimum["scales"]
            if scales != candidates[0][1]:
                candidates.append(("optimized", scales))
        fixed_collision = False
        for purpose, scales in candidates:
            if any(s*s*k > h*h for s, k, h in zip(scales, support, chart["half_widths"])):
                continue
            try:
                cells = [_cells((p, [Q(0)]*self.n, Q(0)), g["center"], scales, chart) for p in chart["points"]]
            except ValueError:
                continue
            collision = _collisions(cells, chart["labels"])
            if collision:
                first, second, cell = collision
                ids.append(self.add("grid_collision", scales=_vec(scales), first_index=first, second_index=second, cell=cell))
                fixed_collision |= purpose == "identity"
                continue
            margin = min(w*s for w, s in zip(chart["weights"], scales))
            cid = self.add("diagonal_chart", geometry=g["id"], bound=bound, scales=_vec(scales),
                           grid_bound=grid_bound, margin=qs(margin), optimal=margin*margin == joint_sup2,
                           epsilon=qs(chart["epsilon"]),
                           purpose=purpose, cells=cells)
            self.chart_ids.append(cid)
            ids.append(cid)
        if "chart" in self.requests:
            if self.chart_ids:
                self.decide("chart", "CERTIFIED", ids, "Exact grid-constrained diagonal supremum, attainment test and finite-task charts.")
            elif not self.policy["allow_chart"] and fixed_collision:
                self.decide("chart", "OBSTRUCTED", ids, "The fixed chart has a certified task collision and chart changes are forbidden.")
            else:
                self.decide("chart", "INCONCLUSIVE", ids,
                            "The fixed policy chart does not fit the viewport; no complete fixed-chart obstruction rule applies.")

    def walls(self):
        g = self.g
        if g is None or g["kind"] != "band" or not (g["lower"] < 1 < g["upper"]):
            raise Unsupported("whole-wall obstruction requires a two-sided quadratic ambient band")
        cid = self.add("curved_wall_grid_obstruction", geometry=g["id"])
        ids = [g["id"], cid]
        # The theorem suffices even when the bounded exact witness search expires.
        scales = [Q(1)]*self.n
        if self.chart_ids:
            scales = list(map(Q, self.by_id[self.chart_ids[-1]]["scales"]))
        witness = self.wall_witness(scales)
        if witness is not None:
            inside, outside, cell = witness
            ids.append(self.add("wall_collision", geometry=g["id"], scales=_vec(scales),
                                inside=_point_json(inside), outside=_point_json(outside), cell=cell))
        self.decide("wall", "OBSTRUCTED", ids,
                    "Every invertible affine/projective chart has a mixed cell on this continuous two-sided curved task.")

    def wall_witness(self, scales):
        g, attempts = self.g, 0
        for height in range(1, self.budget+1):
            for ints in product(range(1, height+1), repeat=self.n):
                if max(ints) != height:
                    continue
                attempts += 1
                if attempts > self.budget:
                    return None
                v = list(map(Q, ints)); q = _dot(v, matvec(g["matrix"], v))
                eps = Q(1)/2
                for _ in range(min(self.budget, 128)):
                    inside = (g["center"], [(1-eps)*x for x in v], 1/q)
                    outside = (g["center"], [(1+eps)*x for x in v], 1/q)
                    if g["lower"] <= (1-eps)**2 and (1+eps)**2 <= g["upper"]:
                        try:
                            a = _cells(inside, g["center"], scales, self.chart)
                            b = _cells(outside, g["center"], scales, self.chart)
                            if a == b:
                                return inside, outside, a
                        except ValueError:
                            pass
                    eps /= 2
        return None

    def rational_points(self, center):
        yield center[:]
        emitted = 1
        for height in range(1, self.budget+1):
            for integers in product(range(-height, height+1), repeat=self.n):
                if max(map(abs, integers)) != height:
                    continue
                for denominator in (1, 2, 4, 8):
                    yield [c+Q(v)/denominator for c, v in zip(center, integers)]
                    emitted += 1
                    if emitted >= self.budget:
                        return

    def candidate_diagnosis(self):
        if self.candidate is None:
            return
        center = self.g["center"] if self.g else [Q(0)]*self.n
        for point in self.rational_points(center):
            if not _set_holds(self.ambient, point):
                continue
            y = [peval(p, point) for p in self.candidate]
            failure = None
            if not _set_holds(self.legal, y):
                failure = "image_not_legal"
            elif _set_holds(self.legal, point) and point != y:
                failure = "legal_not_fixed"
            if failure:
                self.add("candidate_retraction_failure", point=_vec(point), failure=failure)
                return

    def plans(self):
        if any(d["status"] == "INCONCLUSIVE" for d in self.decisions.values()):
            return []
        if any(d["status"] == "OBSTRUCTED" for k, d in self.decisions.items()
               if k in {"retraction", "view", "cue", "chart", "wall"}):
            return []
        if not any(x in self.requests for x in ("retraction", "view")):
            strategies = [("observables_only", None, None)]
        else:
            strategies = self.strategies
        chart_ids = self.chart_ids if "chart" in self.requests else [None]
        result = []
        for (strategy, retraction, enrichment), chart_id in product(strategies, chart_ids):
            cut_dim = self.by_id[retraction]["cut_dimension"] if retraction else -1
            chart = self.by_id[chart_id] if chart_id else None
            changed_chart = int(any(Q(v) != 1 for v in chart["scales"])) if chart else 0
            cost = [Q(cut_dim), Q(int(enrichment is not None)), Q(int(strategy == "fibre")),
                    Q(2 if self.cue_id else 0), Q(changed_chart), -Q(chart["margin"]) if chart else Q(0)]
            result.append({"id": "p"+str(len(result)), "strategy": strategy,
                           "geometry": self.g["id"] if self.g else None,
                           "retraction": retraction, "enrichment": enrichment, "cue": self.cue_id,
                           "chart": chart_id, "cost": _vec(cost)})
        return result

    def run(self):
        geometry_error = None
        try:
            self.geometry()
        except Unsupported as exc:
            geometry_error = str(exc)
        needs_geometry = any(x in self.requests for x in ("retraction", "view", "pl"))
        if needs_geometry:
            try:
                self.geometry_repairs()
            except (Unsupported, BudgetExceeded) as exc:
                for job in ("retraction", "pl", "view"):
                    if job in self.requests:
                        self.decide(job, "INCONCLUSIVE", [], geometry_error or str(exc))
        tasks = [("view", self.view_repairs), ("fold", self.folds), ("cue", self.cues),
                 ("chart", self.charts), ("wall", self.walls)]
        for job, action in tasks:
            if job not in self.requests:
                continue
            if job == "view" and job in self.decisions:
                continue
            try:
                action()
            except (Unsupported, BudgetExceeded) as exc:
                self.decide(job, "INCONCLUSIVE", [], str(exc))
        self.candidate_diagnosis()
        plans = self.plans()
        frontier = []
        for plan in plans:
            a = list(map(Q, plan["cost"]))
            dominated = False
            for other in plans:
                b = list(map(Q, other["cost"]))
                if all(x <= y for x, y in zip(b, a)) and any(x < y for x, y in zip(b, a)):
                    dominated = True
                    break
            if not dominated:
                frontier.append(plan["id"])
        status = "INCONCLUSIVE" if any(x["status"] == "INCONCLUSIVE" for x in self.decisions.values()) else "CERTIFIED"
        return {"version": 1, "status": status, "decisions": self.decisions,
                "certificates": self.certificates, "plans": plans, "frontier": frontier,
                "pareto_scope": "policy_catalogue"}


def solve(spec):
    """Produce exact certificates or an explicit scope/budget outcome."""
    try:
        run = _Run(spec)
    except (ValueError, KeyError, TypeError, ZeroDivisionError) as exc:
        return {"version": 1, "status": "INVALID_INPUT", "decisions": {}, "certificates": [],
                "plans": [], "frontier": [], "pareto_scope": "policy_catalogue", "errors": [str(exc)]}
    return run.run()


def main(argv=None):
    # Integral JSON fields such as grid indices can be arbitrarily long.
    # This setting affects only an explicitly invoked CLI process.
    if hasattr(sys, "set_int_max_str_digits"):
        sys.set_int_max_str_digits(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        spec = json.loads(args.input.read_text(encoding="utf-8"), parse_int=lambda s: Q(s).numerator)
        result = solve(spec)
    except (OSError, json.JSONDecodeError) as exc:
        parser.exit(2, str(exc)+"\n")
    encoded = json.dumps(result, indent=2, ensure_ascii=False)+"\n"
    if args.output:
        args.output.write_text(encoded, encoding="utf-8")
    else:
        print(encoded, end="")
    return 2 if result["status"] == "INVALID_INPUT" else 0


if __name__ == "__main__":
    raise SystemExit(main())
