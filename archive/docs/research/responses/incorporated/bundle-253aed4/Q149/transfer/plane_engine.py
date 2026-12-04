#!/usr/bin/env python3
"""Local frame/path/winding arithmetic and arrow evaluation only.

Global decision and routing routines have been removed. The surface frontend
uses the shared affine integer solver and verifies that certificate before
constructing Reader with verify=False.

Inherited local arithmetic for rational affine normal fields.

Input: a finite triangulated orientable surface, a nonzero rational affine
normal n on every triangle, and optional rational polynomial raw arrows on
a named subgraph.  A raw arrow denotes its Euclidean normalization.

The producer derives frames and edge arrows.  The checker verifies polynomial
identities, inequalities, exact winding numbers, and an integer certificate.
Floating point is used only by the reader's numerical arrow evaluator.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
from collections import defaultdict, deque
from fractions import Fraction
from pathlib import Path

import sympy as S

T = S.Symbol("t")
ZERO = S.Rational(0)
ONE = S.Rational(1)
AXES = [(ONE, ZERO, ZERO), (ZERO, ONE, ZERO), (ZERO, ZERO, ONE)]


def rat(x):
    return S.Rational(str(x)) if isinstance(x, float) else S.Rational(x)


def vec(xs):
    answer = tuple(rat(x) for x in xs)
    if len(answer) != 3:
        raise ValueError("An ambient vector must have exactly three coordinates")
    return answer


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def scale(c, a):
    return tuple(c * x for x in a)


def sub(a, b):
    return add(a, scale(-1, b))


def dot(a, b):
    return S.expand(sum(x * y for x, y in zip(a, b)))


def cross(a, b):
    return (S.expand(a[1]*b[2]-a[2]*b[1]),
            S.expand(a[2]*b[0]-a[0]*b[2]),
            S.expand(a[0]*b[1]-a[1]*b[0]))


def same_ray(a, b):
    return cross(a, b) == (0, 0, 0) and dot(a, b) > 0


def enc_v(a):
    return [str(x) for x in a]


def poly(x):
    return S.Poly(S.expand(x), T, domain=S.QQ)


def enc_p(x):
    p = poly(x)
    return [str(p.nth(i)) for i in range(max(0, p.degree())+1)]


def dec_p(cs):
    return sum(rat(c)*T**i for i, c in enumerate(cs))


def enc_path(parts):
    return [{"a": str(a), "b": str(b), "v": [enc_p(x) for x in v]}
            for a, b, v in parts]


def dec_path(parts):
    answer = [(rat(p["a"]), rat(p["b"]), tuple(dec_p(x) for x in p["v"]))
              for p in parts]
    if any(len(v) != 3 for a,b,v in answer):
        raise ValueError("An edge arrow must have three polynomial coordinates")
    return answer


def ekey(i, j):
    return f"{min(i,j)},{max(i,j)}"


def edge(key):
    a, b = map(int, key.split(","))
    if a >= b:
        raise ValueError("Edge keys must have increasing vertex indices")
    return a, b


def signature(source):
    return hashlib.sha256(json.dumps(source, sort_keys=True,
                                    separators=(",", ":")).encode()).hexdigest()


def incidence(faces):
    result = defaultdict(list)
    for fi, (i, j, k) in enumerate(faces):
        for a, b in ((i,j), (j,k), (k,i)):
            result[ekey(a,b)].append((fi, 1 if a < b else -1))
    return dict(result)


def oriented_faces(source):
    """Derive a coherent orientation; retain the first face's orientation."""
    if any(type(i) is not int for f in source["triangles"] for i in f):
        raise ValueError("Triangle indices must be JSON integers")
    faces = [tuple(f) for f in source["triangles"]]
    nv = len(source["normals"])
    if not faces:
        raise ValueError("The surface must have at least one triangle")
    seen = set()
    for f in faces:
        if len(f) != 3 or len(set(f)) != 3 or not all(0 <= i < nv for i in f):
            raise ValueError("Invalid triangle")
        if frozenset(f) in seen:
            raise ValueError("Repeated triangle")
        seen.add(frozenset(f))
    inc = incidence(faces)
    if any(len(es) > 2 for es in inc.values()):
        raise ValueError("An edge has more than two incident triangles")
    neighbours = defaultdict(list)
    for entries in inc.values():
        if len(entries) == 2:
            (f,s),(g,t) = entries
            neighbours[f].append((g,s,t))
            neighbours[g].append((f,t,s))
    signs = {}
    for start in range(len(faces)):
        if start in signs:
            continue
        signs[start] = 1
        queue = deque([start])
        while queue:
            f = queue.popleft()
            for g,s,sg in neighbours[f]:
                want = -signs[f]*s*sg
                if g in signs and signs[g] != want:
                    raise ValueError("The surface is not orientable")
                if g not in signs:
                    signs[g] = want
                    queue.append(g)
    faces = [f if signs[i] == 1 else (f[0],f[2],f[1])
             for i, f in enumerate(faces)]
    # The link at every vertex must be one circle or one interval.
    links = [defaultdict(set) for v in range(nv)]
    for f in faces:
        for v in f:
            a,b = [i for i in f if i != v]
            links[v][a].add(b)
            links[v][b].add(a)
    for link in links:
        if not link:
            raise ValueError("An isolated vertex is not part of a surface")
        todo = [next(iter(link))]
        reached = set(todo)
        while todo:
            for u in link[todo.pop()]:
                if u not in reached:
                    reached.add(u)
                    todo.append(u)
        degrees = [len(x) for x in link.values()]
        if len(reached) != len(link) or any(d not in (1,2) for d in degrees):
            raise ValueError("A vertex link is not a circle or interval")
        if degrees.count(1) not in (0,2):
            raise ValueError("A vertex link has an invalid boundary")
    return faces


def closest_triangle(points):
    """Exact minimum-norm point of the convex hull of at most three points."""
    candidates = list(points)
    for i in range(len(points)):
        for j in range(i+1, len(points)):
            a,b = points[i], points[j]
            d = sub(b,a)
            dd = dot(d,d)
            if dd:
                s = max(ZERO, min(ONE, -dot(a,d)/dd))
                candidates.append(add(a,scale(s,d)))
    if len(points) == 3:
        a,b,c = points
        u,v = sub(b,a),sub(c,a)
        z = cross(u,v)
        zz = dot(z,z)
        if zz:
            q = scale(dot(z,a)/zz,z)
            d = sub(q,a)
            uu,uv,vv = dot(u,u),dot(u,v),dot(v,v)
            det = uu*vv-uv*uv
            s = (dot(d,u)*vv-dot(d,v)*uv)/det
            t = (dot(d,v)*uu-dot(d,u)*uv)/det
            if s >= 0 and t >= 0 and s+t <= 1:
                candidates.append(q)
    h = min(candidates, key=lambda q: dot(q,q))
    if dot(h,h) == 0:
        raise ValueError("The native affine normal vanishes on a simplex")
    if not all(dot(h,n) >= dot(h,h) > 0 for n in points):
        raise AssertionError("Closest-point separation failed")
    return h


def derive_chart(points):
    h = closest_triangle(points)
    a = next(cross(h,e) for e in AXES if dot(cross(h,e),cross(h,e)) != 0)
    return {"separator": enc_v(h), "axis": enc_v(a)}


def frame(n, chart):
    p = cross(n,vec(chart["axis"]))
    return p,cross(n,p)


def edge_normal(normals, key):
    i,j = edge(key)
    return add(scale(1-T,normals[i]),scale(T,normals[j]))


def at(v, t):
    return tuple(S.expand(x).subs(T,t) for x in v)


def check_nonzero(v, a, b):
    if any(dot(at(v,t),at(v,t)) == 0 for t in (a,b)):
        raise ValueError("A raw arrow vanishes at a segment endpoint")
    g = None
    for x in v:
        p = poly(x)
        if not p.is_zero:
            g = p if g is None else S.gcd(g,p)
    if g is None or g.count_roots(a,b) != 0:
        raise ValueError("A raw arrow vanishes on a segment")


def check_path(parts, n, start=None, end=None):
    if not parts or parts[0][0] != 0 or parts[-1][1] != 1:
        raise ValueError("An edge path must cover [0,1]")
    previous = None
    for a,b,v in parts:
        if not (0 <= a < b <= 1):
            raise ValueError("Invalid path interval")
        if S.expand(dot(n,v)) != 0:
            raise ValueError("An edge arrow violates the native matrix equation")
        check_nonzero(v,a,b)
        if previous is not None:
            old_b,old_v = previous
            if old_b != a or not same_ray(at(old_v,a),at(v,a)):
                raise ValueError("An edge path is discontinuous after normalization")
        previous = b,v
    if start is not None and not same_ray(at(parts[0][2],0),start):
        raise ValueError("Wrong first endpoint of edge path")
    if end is not None and not same_ray(at(parts[-1][2],1),end):
        raise ValueError("Wrong last endpoint of edge path")


def validate_source(source):
    faces = oriented_faces(source)
    normals = [vec(v) for v in source["normals"]]
    if any(len(v) != 3 for v in normals):
        raise ValueError("This implementation uses 1 by 3 native matrices")
    inc = incidence(faces)
    charts = [derive_chart([normals[i] for i in f]) for f in faces]
    fixed = {k:dec_path(p) for k,p in source.get("fixed_edges",{}).items()}
    prescribed_vertices = {int(k):vec(v)
                           for k,v in source.get("fixed_vertices",{}).items()}
    for i,v in prescribed_vertices.items():
        if not 0 <= i < len(normals) or dot(v,v) == 0 or dot(v,normals[i]) != 0:
            raise ValueError("Invalid prescribed vertex arrow")
    for k,p in fixed.items():
        if k not in inc:
            raise ValueError("A prescribed edge does not belong to the surface")
        i,j = edge(k)
        check_path(p,edge_normal(normals,k))
        for v,w in ((i,at(p[0][2],0)),(j,at(p[-1][2],1))):
            if v in prescribed_vertices and not same_ray(prescribed_vertices[v],w):
                raise ValueError("Prescribed edge arrows disagree at a vertex")
            prescribed_vertices[v] = w
    return faces,normals,inc,charts,fixed,prescribed_vertices


def free_path(n, chart, start, end):
    p,q = frame(n,chart)
    def coordinates(v,t):
        pt,qt = at(p,t),at(q,t)
        return (dot(v,pt)/dot(pt,pt), dot(v,qt)/dot(qt,qt))
    a,b = coordinates(start,0),coordinates(end,1)
    determinant = a[0]*b[1]-a[1]*b[0]
    nodes = [a,b]
    if determinant == 0 and a[0]*b[0]+a[1]*b[1] < 0:
        nodes = [a,(-a[1],a[0]),b]
    parts = []
    number = len(nodes)-1
    for i,(z,w) in enumerate(zip(nodes,nodes[1:])):
        left,right = S.Rational(i,number),S.Rational(i+1,number)
        s = (T-left)/(right-left)
        alpha = (1-s)*z[0]+s*w[0]
        beta = (1-s)*z[1]+s*w[1]
        parts.append((left,right,add(scale(alpha,p),scale(beta,q))))
    return parts


def root_crossings(x, y, a=ZERO, b=ONE):
    """Signed crossings of the positive x ray by a polynomial path.

    Endpoints must avoid the ray's full supporting line.  Rational root
    isolation and rational sign tests determine every contribution.
    """
    xp,yp = poly(x),poly(y)
    if yp.eval(a) == 0 or yp.eval(b) == 0 or yp.is_zero:
        raise ValueError("The crossing ray meets an endpoint")
    if yp.degree() <= 0:
        return 0
    if yp.degree() == 1:
        # Exact division avoids unnecessary isolation when a rational root
        # is extremely close to an endpoint (e.g. at distance 10**-800).
        r = -yp.nth(0)/yp.nth(1)
        if not a < r < b:
            return 0
        sign_x = S.sign(xp.eval(r))
        if sign_x == 0:
            raise ValueError("Polynomial coordinates have a common zero")
        return int(S.sign(yp.nth(1))) if sign_x > 0 else 0
    total = 0
    for interval,multiplicity in yp.intervals(eps=S.Rational(1,2**12)):
        lo,hi = map(rat,interval)
        if hi <= a or lo >= b:
            continue
        if lo == hi:
            r = lo
            if not a < r < b:
                continue
            sign_x = S.sign(xp.eval(r))
            if sign_x == 0:
                raise ValueError("Polynomial coordinates have a common zero")
            if sign_x < 0 or multiplicity % 2 == 0:
                continue
            derivative = yp.diff((T,multiplicity)).eval(r)
            total += int(S.sign(derivative))
            continue
        # Isolate away from query endpoints and zeros of x.  x and y have
        # no common zero, so this loop terminates.
        while True:
            if a < lo < hi < b and xp.eval(lo) != 0 and xp.eval(hi) != 0 \
                    and xp.count_roots(lo,hi) == 0 \
                    and yp.eval(lo) != 0 and yp.eval(hi) != 0:
                break
            lo,hi = map(rat,yp.refine_root(lo,hi,steps=2))
            if hi <= a or lo >= b:
                break
        if hi <= a or lo >= b:
            continue
        if xp.eval((lo+hi)/2) > 0:
            left,right = S.sign(yp.eval(lo)),S.sign(yp.eval(hi))
            total += int((right-left)/2)
    return total


def select_ray(polynomial_pairs):
    # Every nonzero endpoint forbids at most one integer slope.
    for k in range(2*len(polynomial_pairs)+1):
        if all((y-k*x).subs(T,t) != 0 for x,y in polynomial_pairs for t in (0,1)):
            return k
    raise ArithmeticError("No generic ray found")


def winding(polynomial_pairs):
    k = select_ray(polynomial_pairs)
    return sum(root_crossings(x+k*y,y-k*x) for x,y in polynomial_pairs)


def face_pairs(face, chart, normals, paths):
    pairs = []
    for i,j in zip(face,face[1:]+face[:1]):
        key = ekey(i,j)
        n = edge_normal(normals,key)
        p,q = frame(n,chart)
        pieces = paths[key] if i < j else list(reversed(paths[key]))
        for a,b,v in pieces:
            start,finish = (a,b) if i < j else (b,a)
            param = start+(finish-start)*T
            x,y = dot(v,p),dot(v,q)
            pairs.append((S.expand(x.subs(T,param)),S.expand(y.subs(T,param))))
    return pairs


def cochain(faces,charts,normals,paths):
    return [winding(face_pairs(f,c,normals,paths)) for f,c in zip(faces,charts)]


def dual_regions(inc, fixed, nf):
    adjacent = defaultdict(list)
    free_boundary = defaultdict(list)
    for e,entries in inc.items():
        if e in fixed:
            continue
        if len(entries) == 2:
            (f,s),(g,t) = entries
            adjacent[f].append((g,e))
            adjacent[g].append((f,e))
        else:
            free_boundary[entries[0][0]].append(e)
    regions = []
    assigned = set()
    for start in range(nf):
        if start in assigned:
            continue
        queue,ids = [start],[]
        assigned.add(start)
        while queue:
            f = queue.pop()
            ids.append(f)
            for g,e in adjacent[f]:
                if g not in assigned:
                    assigned.add(g)
                    queue.append(g)
        regions.append({"faces":sorted(ids),
                        "free_boundary":[e for f in sorted(ids)
                                         for e in sorted(free_boundary[f])]})
    return regions,adjacent,free_boundary










def float_vec(v):
    return tuple(float(x) for x in v)


def unit(v):
    d = math.sqrt(sum(float(x)**2 for x in v))
    if not d:
        raise ArithmeticError("Numerical zero during evaluation")
    return tuple(float(x)/d for x in v)


def fdot(a,b):
    return sum(x*y for x,y in zip(a,b))


def fcross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def orthonormal(n,chart):
    p = fcross(n,float_vec(vec(chart["axis"])))
    f = unit(p)
    g = unit(fcross(n,f))
    return f,g


def path_raw(parts,t):
    t = rat(t)
    for a,b,v in parts:
        if a <= t <= b:
            return at(v,t)
    raise ValueError("Edge coordinate outside [0,1]")


def angle_increment(x,y):
    """Continuous argument increment of a nonzero polynomial path [0,1]."""
    k = select_ray([(x,y)])
    xx,yy = S.expand(x+k*y),S.expand(y-k*x)
    turns = root_crossings(xx,yy)
    def principal(t):
        return math.atan2(float(yy.subs(T,t)),float(xx.subs(T,t))) % (2*math.pi)
    return principal(1)-principal(0)+2*math.pi*turns


def exact_angle_increment(x,y):
    """Finite exact argument expression, with its branch chosen over QQ."""
    k = select_ray([(x,y)])
    xx,yy = S.expand(x+k*y),S.expand(y-k*x)
    turns = root_crossings(xx,yy)
    def principal(t):
        a,b = xx.subs(T,t),yy.subs(T,t)
        # Generic-ray selection proves b != 0.  This exact sign, rather
        # than a numerical angle, selects the branch in (0,2*pi).
        return S.atan2(b,a)+(2*S.pi if b < 0 else 0)
    return principal(1)-principal(0)+2*S.pi*turns


def distortion(x,y,n):
    """Angle change from (x,y) to (x,y/|n|), always in (-pi/2,pi/2)."""
    x,y = float(x),float(y)
    norm = math.sqrt(sum(float(a)**2 for a in n))
    return math.atan2(x*y*(1/norm-1),x*x+y*y/norm)


def exact_distortion(x,y,n):
    norm = S.sqrt(dot(n,n))
    # The denominator is strictly positive, so ordinary atan has exactly
    # the required angle in (-pi/2,pi/2); there is no hidden branch choice.
    return S.atan(x*y*(1/norm-1)/(x*x+y*y/norm))


def exact_unit(v):
    norm = S.sqrt(dot(v,v))
    if norm == 0:
        raise ValueError("A zero vector cannot be normalized")
    return tuple(x/norm for x in v)


def exact_orthonormal(n,chart):
    p,q = frame(n,chart)
    norm_p,norm_n = S.sqrt(dot(p,p)),S.sqrt(dot(n,n))
    return scale(1/norm_p,p),scale(1/(norm_p*norm_n),q)


def exact_edge_base_increment(normals,key,parts,chart,start,finish):
    """Exact finite formula for a lifted angle along an edge subinterval."""
    start,finish = rat(start),rat(finish)
    if start == finish:
        return ZERO
    if start > finish:
        return -exact_edge_base_increment(normals,key,parts,chart,finish,start)
    n = edge_normal(normals,key)
    p,q = frame(n,chart)
    total = ZERO
    for a,b,v in parts:
        lo,hi = max(a,start),min(b,finish)
        if lo >= hi:
            continue
        x,y = dot(v,p),dot(v,q)
        param = lo+(hi-lo)*T
        total += exact_angle_increment(S.expand(x.subs(T,param)),S.expand(y.subs(T,param)))
        total += exact_distortion(x.subs(T,hi),y.subs(T,hi),at(n,hi))
        total -= exact_distortion(x.subs(T,lo),y.subs(T,lo),at(n,lo))
    return total


def edge_base_increment(normals,key,parts,chart,start,finish):
    """Exact branch choice, numerical angle for a base arrow in a face frame."""
    start,finish = rat(start),rat(finish)
    if start == finish:
        return 0.0
    if start > finish:
        return -edge_base_increment(normals,key,parts,chart,finish,start)
    n = edge_normal(normals,key)
    p,q = frame(n,chart)
    total = 0.0
    for a,b,v in parts:
        lo,hi = max(a,start),min(b,finish)
        if lo >= hi:
            continue
        x,y = dot(v,p),dot(v,q)
        param = lo+(hi-lo)*T
        total += angle_increment(S.expand(x.subs(T,param)),S.expand(y.subs(T,param)))
        total += distortion(x.subs(T,hi),y.subs(T,hi),at(n,hi))
        total -= distortion(x.subs(T,lo),y.subs(T,lo),at(n,lo))
    return total


class Reader:
    """Evaluate the certified construction at rational barycentric coordinates.

    The topology and phase branches are exact.  Returned coordinates use IEEE
    double precision; they are numerical evaluations of the proved continuous
    formula, not additional certificate evidence.
    """
    def __init__(self,source,certificate,verify=False):
        if verify:
            raise ValueError("Use surface.check_decision before constructing this local evaluator")
        self.source,self.certificate = source,certificate
        self.faces = [tuple(f) for f in certificate["oriented_triangles"]]
        self.normals = [vec(v) for v in source["normals"]]
        self.paths = {e:dec_path(p) for e,p in certificate["edge_paths"].items()}
        self.turns = certificate.get("turns") or {}
        self.repair_turns = certificate["repair_turns"]
        self.vs = {int(i):vec(v) for i,v in certificate["vertex_arrows"].items()}

    def edge_arrow(self,key,t,corrected=True,repair=False):
        t = rat(t)
        n = float_vec(at(edge_normal(self.normals,key),t))
        v = unit(path_raw(self.paths[key],t))
        chosen_turns = self.repair_turns if repair else self.turns
        k = chosen_turns.get(key,0) if corrected else 0
        angle = 2*math.pi*k*float(t)
        jv = fcross(unit(n),v)
        return tuple(math.cos(angle)*x+math.sin(angle)*y for x,y in zip(v,jv))

    def local_arrow(self,face,barycentric):
        """Attainable chart-local answer; different faces may disagree."""
        f = self.faces[face]
        lam = [rat(x) for x in barycentric]
        if len(lam) != 3 or any(x < 0 for x in lam) or sum(lam) != 1:
            raise ValueError("Invalid barycentric coordinates")
        n = [sum(lam[j]*self.normals[f[j]][i] for j in range(3)) for i in range(3)]
        return orthonormal(float_vec(n),self.certificate["face_charts"][face])[0]

    def transition(self,first,second,key,t):
        """SO(2) matrix taking second-frame coordinates to first-frame coordinates."""
        if not set(edge(key)) <= set(self.faces[first]) & set(self.faces[second]):
            raise ValueError("The selected edge is not a common edge")
        n = float_vec(at(edge_normal(self.normals,key),rat(t)))
        a,b = orthonormal(n,self.certificate["face_charts"][first])
        c,d = orthonormal(n,self.certificate["face_charts"][second])
        return [[fdot(a,c),fdot(a,d)],[fdot(b,c),fdot(b,d)]]

    def arrow(self,face,barycentric):
        if self.certificate["verdict"] != "YES":
            raise ValueError("No global arrow exists; use local_arrow")
        return self._evaluate(face,barycentric,False)

    def repaired_arrow(self,face,barycentric):
        """Section preserving A on X minus certified face centers.

        On a nonzero-residual face, pull the boundary angle radially inward
        without contracting it.  Its center is the only omitted point.
        """
        return self._evaluate(face,barycentric,True)

    def arrow_expression(self,face,barycentric):
        """Exact original-coordinate arrow; no floating conversion occurs."""
        if self.certificate["verdict"] != "YES":
            raise ValueError("No global arrow exists; use repaired_arrow_expression")
        return self._exact_evaluate(face,barycentric,False)

    def repaired_arrow_expression(self,face,barycentric):
        return self._exact_evaluate(face,barycentric,True)

    def local_arrow_expression(self,face,barycentric):
        f = self.faces[face]
        lam = [rat(x) for x in barycentric]
        if len(lam) != 3 or any(x < 0 for x in lam) or sum(lam) != 1:
            raise ValueError("Invalid barycentric coordinates")
        n = tuple(sum(lam[j]*self.normals[f[j]][i] for j in range(3)) for i in range(3))
        return exact_orthonormal(n,self.certificate["face_charts"][face])[0]

    def _exact_evaluate(self,face,barycentric,repair):
        chosen_turns = self.repair_turns if repair else self.turns
        punctured = repair and self.certificate["repair_residual"][face] != 0
        f = self.faces[face]
        lam = [rat(x) for x in barycentric]
        if len(lam) != 3 or any(x < 0 for x in lam) or sum(lam) != 1:
            raise ValueError("Invalid barycentric coordinates")
        if 1 in lam:
            return exact_unit(self.vs[f[lam.index(1)]])
        n = tuple(sum(lam[j]*self.normals[f[j]][i] for j in range(3)) for i in range(3))
        chart = self.certificate["face_charts"][face]
        ff,gg = exact_orthonormal(n,chart)
        n0 = self.normals[f[0]]
        p0,q0 = frame(n0,chart)
        raw0 = self.vs[f[0]]
        theta0 = S.atan2(dot(raw0,q0)/S.sqrt(dot(n0,n0)),dot(raw0,p0))
        r = 1-3*min(lam)
        if r == 0:
            if punctured:
                raise ValueError("This face center is omitted by the local repair")
            theta = theta0
        else:
            y = [(z-(1-r)/3)/r for z in lam]
            if y[2] == 0:
                segment,u = 0,y[1]
            elif y[0] == 0:
                segment,u = 1,y[2]
            else:
                segment,u = 2,y[0]
            increment = ZERO
            for s in range(segment+1):
                i,j = f[s],f[(s+1)%3]
                key = ekey(i,j)
                stop = u if s == segment else ONE
                start_t,finish_t = (ZERO,stop) if i < j else (ONE,1-stop)
                increment += exact_edge_base_increment(self.normals,key,self.paths[key],
                                                        chart,start_t,finish_t)
                increment += 2*S.pi*chosen_turns.get(key,0)*(finish_t-start_t)
            theta = theta0+(1 if punctured else r)*increment
        return tuple(S.cos(theta)*x+S.sin(theta)*y for x,y in zip(ff,gg))

    def _evaluate(self,face,barycentric,repair):
        chosen_turns = self.repair_turns if repair else self.turns
        punctured = repair and self.certificate["repair_residual"][face] != 0
        f = self.faces[face]
        lam = [rat(x) for x in barycentric]
        if len(lam) != 3 or any(x < 0 for x in lam) or sum(lam) != 1:
            raise ValueError("Invalid barycentric coordinates")
        if 1 in lam:
            return unit(self.vs[f[lam.index(1)]])
        n = [sum(lam[j]*self.normals[f[j]][i] for j in range(3)) for i in range(3)]
        chart = self.certificate["face_charts"][face]
        ff,gg = orthonormal(float_vec(n),chart)
        n0 = float_vec(self.normals[f[0]])
        f0,g0 = orthonormal(n0,chart)
        v0 = unit(self.vs[f[0]])
        theta0 = math.atan2(fdot(v0,g0),fdot(v0,f0))
        r = 1-3*min(lam)
        if r == 0:
            if punctured:
                raise ValueError("This face center is omitted by the local repair")
            theta = theta0
        else:
            y = [(z-(1-r)/3)/r for z in lam]
            # The boundary traversal is v0 -> v1 -> v2 -> v0.
            if y[2] == 0:
                segment,u = 0,y[1]
            elif y[0] == 0:
                segment,u = 1,y[2]
            else:
                segment,u = 2,y[0]
            increment = 0.0
            for s in range(segment+1):
                i,j = f[s],f[(s+1)%3]
                key = ekey(i,j)
                stop = u if s == segment else ONE
                start_t,finish_t = (ZERO,stop) if i < j else (ONE,1-stop)
                increment += edge_base_increment(self.normals,key,self.paths[key],
                                                  chart,start_t,finish_t)
                increment += 2*math.pi*chosen_turns.get(key,0)*float(finish_t-start_t)
            theta = theta0+(1 if punctured else float(r))*increment
        return tuple(math.cos(theta)*x+math.sin(theta)*y for x,y in zip(ff,gg))




