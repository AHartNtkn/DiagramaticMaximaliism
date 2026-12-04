"""Exact two-reading compiler for the 2R source class.

Input laws are equations and reading expressions, not motion graphs.  Recognition
is deliberately finite and explicit: two unit-circle equations and the direct or
relative-joint 2R equations, up to variable permutation and rational rescaling.
All other sources raise Unsupported.  SymPy 1.14 is the only dependency.
"""
from __future__ import annotations

import ast
import itertools
import math

import sympy as sp

ROOT = sp.Symbol("_rootx")
Z = sp.Symbol("z", real=True)


class Unsupported(ValueError):
    pass


def _parse(text, symbols=None):
    source_law = symbols is not None
    symbols = dict(symbols or {})
    if not source_law:
        symbols.setdefault("_rootx", ROOT)
    # SymPy canonicalizes CRootOf's bound polynomial variable to x when it
    # prints an isolated root. It is bound, not a free source coordinate.
    if not source_law:
        symbols.setdefault("x", ROOT)

    def visit(n):
        if isinstance(n, ast.Constant) and type(n.value) is int:
            return sp.Integer(n.value)
        if isinstance(n, ast.Name) and n.id in symbols:
            return symbols[n.id]
        if isinstance(n, ast.UnaryOp):
            v = visit(n.operand)
            if isinstance(n.op, ast.USub):
                return -v
            if isinstance(n.op, ast.UAdd):
                return v
        if isinstance(n, ast.BinOp):
            a, b = visit(n.left), visit(n.right)
            if isinstance(n.op, ast.Add):
                return a + b
            if isinstance(n.op, ast.Sub):
                return a - b
            if isinstance(n.op, ast.Mult):
                return a * b
            if isinstance(n.op, ast.Div):
                if source_law and (b.is_Rational is not True or b == 0):
                    raise Unsupported("Source laws allow division only by nonzero rational constants")
                return a / b
            if isinstance(n.op, ast.Pow) and b.is_Rational:
                if source_law and (not b.is_Integer or b < 0):
                    raise Unsupported("A polynomial law requires nonnegative powers")
                return a ** b
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and not n.keywords:
            args = [visit(a) for a in n.args]
            if n.func.id == "sqrt" and not source_law and len(args) == 1:
                return sp.sqrt(args[0])
            if n.func.id in ("abs", "Abs") and len(args) == 1:
                return sp.Abs(args[0])
            if n.func.id == "CRootOf" and not source_law and len(args) == 2:
                if not args[1].is_Integer:
                    raise ValueError("Root index must be an integer")
                return sp.CRootOf(sp.Poly(args[0], ROOT), int(args[1]))
        raise ValueError("Unsupported expression syntax")

    if type(text) is int:
        return sp.Integer(text)
    if not isinstance(text, str):
        raise ValueError("An exact expression must be an integer or string")
    return visit(ast.parse(text, mode="eval").body)


def _interval(e, bits):
    """Rational enclosure, used only to resolve exact algebraic signs."""
    e = sp.sympify(e)
    if e.is_Rational:
        return e, e
    if isinstance(e, sp.CRootOf):
        iv = e._get_interval().refine_size(sp.Rational(1, 2 ** bits))
        return sp.Rational(iv.a), sp.Rational(iv.b)
    if e.is_Add:
        xs = [_interval(a, bits) for a in e.args]
        return sum(a for a, _ in xs), sum(b for _, b in xs)
    if e.is_Mul:
        lo = hi = sp.Integer(1)
        for a in e.args:
            x, y = _interval(a, bits)
            vals = (lo*x, lo*y, hi*x, hi*y)
            lo, hi = min(vals), max(vals)
        return lo, hi
    if e.is_Pow:
        base, exponent = e.args
        lo, hi = _interval(base, bits)
        if exponent == sp.Rational(1, 2):
            if hi < 0:
                raise ValueError("Nonreal square root")
            lo = max(lo, 0)

            def lower_sqrt(q):
                q = sp.Rational(q)
                scale = 2 ** bits
                n = math.isqrt(int(q.p*q.q*scale*scale))
                return sp.Rational(n, q.q*scale)

            a = lower_sqrt(lo)
            b = lower_sqrt(hi) + sp.Rational(1, sp.denom(hi)*2**bits)
            return a, b
        if exponent.is_Integer:
            k = int(exponent)
            if k == 0:
                return sp.Integer(1), sp.Integer(1)
            if k < 0:
                if lo <= 0 <= hi:
                    raise ArithmeticError("Refine denominator interval")
                a, b = _interval(base**(-k), bits)
                return min(1/a, 1/b), max(1/a, 1/b)
            if k % 2 == 0 and lo <= 0 <= hi:
                return sp.Integer(0), max(lo**k, hi**k)
            return min(lo**k, hi**k), max(lo**k, hi**k)
    poly = sp.Poly(sp.minpoly(e, ROOT), ROOT)
    if poly.degree() == 1:
        rational = -poly.nth(0) / poly.nth(1)
        return rational, rational
    candidates = [root for root in poly.real_roots(radicals=False)
                  if poly.same_root(root, e)]
    if len(candidates) == 1 and (candidates[0].is_Rational or isinstance(candidates[0], sp.CRootOf)):
        return _interval(candidates[0], bits)
    raise Unsupported("Could not isolate the real algebraic expression: " + str(e))


def sign(e):
    e = sp.simplify(e)
    if e == 0 or e.is_zero is True:
        return 0
    if e.is_positive is True:
        return 1
    if e.is_negative is True:
        return -1
    # The zero test is algebraic.  Nonzero expressions are then separated from
    # zero by rational interval refinement; no floating point test decides.
    mp = sp.Poly(sp.minpoly(e, ROOT), ROOT)
    if mp.degree() == 1 and mp.nth(0) == 0:
        return 0
    bits = 16
    while True:
        try:
            lo, hi = _interval(e, bits)
            if lo > 0:
                return 1
            if hi < 0:
                return -1
        except ArithmeticError:
            pass
        bits *= 2


def scalar(value):
    """Parse radicals or an arbitrary isolated real algebraic root.

    Root encoding: {"poly":[leading,...,constant],"interval":[lo,hi]}.
    Coefficients and interval endpoints must be rational; the interval must
    isolate exactly one real root and neither endpoint may be that root.
    """
    if isinstance(value, dict):
        coeffs = [_parse(c) for c in value["poly"]]
        lo, hi = [_parse(c) for c in value["interval"]]
        if not all(c.is_Rational for c in coeffs + [lo, hi]) or lo >= hi:
            raise ValueError("Invalid rational root encoding")
        p = sp.Poly.from_list(coeffs, ROOT)
        if p.degree() < 1 or p.eval(lo) == 0 or p.eval(hi) == 0:
            raise ValueError("Root interval must have nonroot endpoints")
        roots = list(dict.fromkeys(p.all_roots(radicals=False)))
        choices = [r for r in roots if r.is_real and sign(r-lo)>0 and sign(hi-r)>0]
        if len(choices) != 1:
            raise ValueError("Interval does not isolate one distinct real root")
        out = choices[0]
    else:
        out = _parse(value)
    out = sp.simplify(out)
    if (out.free_symbols or out.has(sp.nan, sp.zoo, sp.oo, -sp.oo)
            or out.is_finite is False or out.is_real is False
            or out.is_algebraic is False):
        raise ValueError("Expected a real algebraic number")
    sp.minpoly(out, ROOT)
    if out.is_real is not True:
        # Unknown assumptions must not admit a nonreal algebraic expression
        # into the real sign isolator. Algebraic equality with its conjugate
        # proves reality without a numerical imaginary-part tolerance.
        real_test = sp.Poly(sp.minpoly(out-sp.conjugate(out), ROOT), ROOT)
        if real_test.degree() != 1 or real_test.nth(0) != 0:
            raise ValueError("Expected a real algebraic number")
    return out


def dump(x):
    return sp.sstr(sp.simplify(x))


def _norm_polynomial(p, variables):
    poly = sp.Poly(p, *variables, domain=sp.QQ)
    if poly.is_zero:
        raise Unsupported("Zero equation")
    return poly.monic().as_expr()


def _abs_factor(expr):
    terms = list(expr.atoms(sp.Abs))
    if len(terms) != 1:
        raise Unsupported("A reading must be a positive rational multiple of one abs polynomial")
    a = terms[0]
    scale = sp.cancel(expr/a)
    if not scale.is_Rational or scale <= 0:
        raise Unsupported("Reading scale must be positive rational")
    return scale, sp.expand(a.args[0])


def _chart(q, chart):
    a, b, c, d = q
    if chart == "relative":
        return (a, b, a*c+b*d, a*d-b*c)
    return (a, b, c, d)


def _absolute(q, chart):
    a, b, c, d = q
    if chart == "relative":
        return (a, b, a*c-b*d, b*c+a*d)
    return (a, b, c, d)


def compile_source(source):
    """Derive a reusable branch design from raw equations and readings."""
    fields = {"format", "description", "variables", "equations", "readings", "marks", "inequalities"}
    if set(source) - fields:
        raise Unsupported("Unrecognized field in the arm source: " + str(sorted(set(source) - fields)))
    names = source["variables"]
    if len(names) != 4 or len(set(names)) != 4 or not all(str(n).isidentifier() for n in names):
        raise Unsupported("Exactly four distinct coordinate variables required")
    syms = [sp.Symbol(n, real=True) for n in names]
    env = dict(zip(names, syms))
    eq = {_norm_polynomial(_parse(p, env), syms) for p in source["equations"]}
    if len(eq) != 2 or source.get("inequalities"):
        raise Unsupported("Exactly two norm equations and no extra restrictions supported")
    readings = [_parse(p, env) for p in source["readings"]]
    if len(readings) != 2:
        raise Unsupported("Exactly two readings required")
    fx, px = _abs_factor(readings[0])
    fy, py = _abs_factor(readings[1])
    constant = sp.Poly(px, *syms).coeff_monomial(1)
    if not constant.is_Rational or constant == 0:
        raise Unsupported("Horizontal reading must use target x=1")
    px = sp.expand(px/(-constant))
    alpha = fx*abs(constant)
    found = None
    for perm in itertools.permutations(range(4)):
        a, b, c, d = [syms[k] for k in perm]
        expected = {_norm_polynomial(a*a+b*b-1, syms), _norm_polynomial(c*c+d*d-1, syms)}
        if eq != expected:
            continue
        p = sp.Poly(px, *syms)
        for chart in ("direct", "relative"):
            l1 = p.coeff_monomial(a)
            l2 = p.coeff_monomial(c if chart == "direct" else a*c)
            if not (l1.is_Rational and l2.is_Rational and l1 > 0 and l2 > 0):
                continue
            x = l1*a+l2*c if chart == "direct" else l1*a+l2*(a*c-b*d)
            y = l1*b+l2*d if chart == "direct" else l1*b+l2*(a*d+b*c)
            if sp.expand(px-(x-1)) != 0:
                continue
            ratio = sp.cancel(py/y)
            if ratio.is_Rational and ratio != 0:
                found = (perm, chart, l1, l2, alpha, fy*abs(ratio), x, y)
                break
        if found:
            break
    if found is None:
        raise Unsupported("Equations/readings do not match the supported 2R source condition")
    perm, chart, l1, l2, alpha, beta, x, y = found
    rho, radius = abs(l1-l2), l1+l2
    if not (rho < 1 < radius):
        raise Unsupported("The target radius 1 must be strictly between the singular radii")
    a,b,c,d = [syms[k] for k in perm]
    delta = a*d-b*c if chart == "direct" else d
    # Verify the branch singularity identity directly modulo the input ideal.
    identity = 4*l1*l1*l2*l2*delta**2 - ((radius**2-x*x-y*y)*(x*x+y*y-rho**2))
    basis = sp.groebner(list(eq), *syms, domain=sp.QQ)
    if sp.expand(basis.reduce(sp.expand(identity))[1]) != 0:
        raise AssertionError("Derived determinant identity failed")
    marks = {}
    for name, raw in source["marks"].items():
        if len(raw) != 4:
            raise Unsupported("Mark must specify all four original coordinates")
        coord = tuple(scalar(v) for v in raw)
        sub = dict(zip(syms, coord))
        if any(sign(p.subs(sub)) != 0 for p in eq):
            raise Unsupported("Marked setting is outside the source: "+name)
        xx, yy, dd = [sp.simplify(e.subs(sub)) for e in (x,y,delta)]
        if sign(yy) != 0 or sign(xx-1) < 0 or sign(radius-xx) <= 0 or sign(dd) == 0:
            raise Unsupported("Marks must be nonsingular at tool (x,0), 1<=x<L1+L2")
        marks[name] = {"coordinates":[dump(v) for v in coord], "x":dump(xx), "branch":-sign(dd), "reading":[dump(alpha*(xx-1)),"0"]}
    return {"kind":"2r_branch_design", "version":1, "variables":names, "permutation":list(perm),
            "chart":chart, "lengths":[dump(l1),dump(l2)], "scales":[dump(alpha),dump(beta)],
            "radii":[dump(rho),dump(radius)], "determinant":dump(delta), "marks":marks,
            "switch_rule":"S >= 1-rho OR (1+S)^2+T^2 >= R^2; S=s/alpha,T=t/beta",
            "source_checks":{"norm_equations":True,"kinematics":True,"determinant_identity":True},
            "operation_counts":{"variable_permutations_at_most":24,"template_trials_at_most":48,"retained_gates":1,"retained_branch_records":2}}


def _parameters(design):
    l1,l2 = map(scalar,design["lengths"])
    alpha,beta = map(scalar,design["scales"])
    return l1,l2,alpha,beta,abs(l1-l2),l1+l2


def _original_coordinates(design, absolute):
    local = _chart(absolute, design["chart"])
    out = [None]*4
    for k,v in zip(design["permutation"], local):
        out[k] = sp.simplify(v)
    return tuple(out)


def _ik(design, x, y, branch):
    l1,l2,_,_,_,_ = _parameters(design)
    if sign(l1-l2) == 0 and sp.simplify(y) == 0:
        # This chart extends continuously to the folded tool position x=0.
        u = x/(2*l1)
        v = branch*sp.sqrt(1-u*u)
        return _original_coordinates(design,(u,v,u,-v))
    rr = x*x+y*y
    A = (rr+l1*l1-l2*l2)/(2*rr)
    H = sp.sqrt(l1*l1/rr-A*A)
    ex,ey = A*x-branch*H*y,A*y+branch*H*x
    return _original_coordinates(design,(ex/l1,ey/l1,(x-ex)/l2,(y-ey)/l2))


def _line(design,p,q,branch):
    x = p[0]+Z*(q[0]-p[0])
    y = p[1]+Z*(q[1]-p[1])
    coords = _ik(design,x,y,branch)
    return {"primitive":"ik_line","tool_start":[dump(v) for v in p],"tool_end":[dump(v) for v in q],
            "branch":int(branch),"parameter":"0 <= z <= 1", "coordinates":[dump(v) for v in coords]}


def _fold(design,branch):
    den=(1-Z)**2+Z**2
    u=2*Z*(1-Z)/den
    v=branch*((1-Z)**2-Z**2)/den
    coords=_original_coordinates(design,(u,v,-u,-v))
    return {"primitive":"folded_half_circle","branch":int(branch),"parameter":"0 <= z <= 1", "coordinates":[dump(v) for v in coords]}


CONCATENATION = "For k pieces, piece i uses z=k*u-i on i/k<=u<=(i+1)/k, with i=0,...,k-1."


def query(design,a,b,s,t):
    s,t=scalar(s),scalar(t)
    ma,mb=design["marks"][a],design["marks"][b]
    l1,l2,alpha,beta,rho,radius=_parameters(design)
    S,T=sp.simplify(s/alpha),sp.simplify(t/beta)
    query_data={"a":a,"b":b,"s":dump(s),"t":dump(t)}
    illegal=[]
    for name,m in ((a,ma),(b,mb)):
        f,g=map(scalar,m["reading"])
        if sign(f-s)>0 or sign(g-t)>0:
            illegal.append({"mark":name,"readings":[dump(f),dump(g)],"exceeded":[i for i,v in enumerate((f-s,g-t),1) if sign(v)>0]})
    if illegal:
        return {"type":"endpoint_exceeds_limit","query":query_data,"endpoints":illegal}
    xa,xb=scalar(ma["x"]),scalar(mb["x"])
    ba,bb=ma["branch"],mb["branch"]
    inner=sign(S-(1-rho))>=0
    outer=sign((1+S)**2+T*T-radius*radius)>=0
    if ba!=bb and not (inner or outer):
        return {"type":"separated","query":query_data,
                "separation":{"negative":"legal sublevel AND ("+design["determinant"]+") < 0",
                              "positive":"legal sublevel AND ("+design["determinant"]+") > 0",
                              "source_sign":-ba,"target_sign":-bb,
                              "lower_radius_margin":dump((1-S)**2-rho*rho),
                              "upper_radius_margin":dump(radius*radius-(1+S)**2-T*T)},
                "proof":"The determinant identity excludes zero on the legal sublevel; its two signs are complementary relatively clopen semialgebraic sets."}
    start,end=(xa,sp.Integer(0)),(xb,sp.Integer(0))
    if ba==bb:
        pieces=[_line(design,start,end,ba)]
        mode="same_branch"
    elif inner and rho>0:
        contact=(rho,sp.Integer(0))
        pieces=[_line(design,start,contact,ba),_line(design,contact,end,bb)]
        mode="inner_contact"
    elif outer:
        xx=radius if sign(1+S-radius)>=0 else 1+S
        contact=(xx,sp.sqrt(radius*radius-xx*xx))
        pieces=[_line(design,start,contact,ba),_line(design,contact,end,bb)]
        mode="outer_contact"
    else:
        contact=(sp.Integer(0),sp.Integer(0))
        pieces=[_line(design,start,contact,ba),_fold(design,ba),_line(design,contact,end,bb)]
        mode="folded_circle"
    return {"type":"path","query":query_data,"mode":mode,"pieces":pieces,
            "concatenation":CONCATENATION}


def _same_tuple(a,b):
    return len(a)==len(b) and all(sign(x-y)==0 for x,y in zip(a,b))


def _line_extrema(p,q):
    dx,dy=q[0]-p[0],q[1]-p[1]
    aa=sp.simplify(dx*dx+dy*dy)
    values=[sp.simplify(p[0]**2+p[1]**2),sp.simplify(q[0]**2+q[1]**2)]
    if sign(aa)>0:
        zz=sp.simplify(-(p[0]*dx+p[1]*dy)/aa)
        if sign(zz)>0 and sign(1-zz)>0:
            values.append(sp.simplify((p[0]+zz*dx)**2+(p[1]+zz*dy)**2))
    low=values[0]
    for v in values[1:]:
        if sign(v-low)<0:
            low=v
    high=values[0]
    for v in values[1:2]:
        if sign(v-high)>0:
            high=v
    return low,high


def check_design(source,design):
    """Check that retained branch predicates were actually derived from source."""
    return compile_source(source)==design


def check_certificate(source,certificate):
    """Check a path by its exact primitive laws, or a determinant separation.

    This checker does not ask a path planner or sample a motion.  It recompiles
    the finite source identities, checks line extrema algebraically, and checks
    equality of every consecutive configuration in the original coordinates.
    """
    design=compile_source(source)
    q=certificate["query"]
    a,b=q["a"],q["b"]
    s,t=scalar(q["s"]),scalar(q["t"])
    ma,mb=design["marks"][a],design["marks"][b]
    l1,l2,alpha,beta,rho,radius=_parameters(design)
    typ=certificate["type"]
    if typ=="endpoint_exceeds_limit":
        expected=query(design,a,b,q["s"],q["t"])
        return expected==certificate and bool(certificate["endpoints"])
    for m in (ma,mb):
        f,g=map(scalar,m["reading"])
        if sign(s-f)<0 or sign(t-g)<0:
            return False
    S,T=s/alpha,t/beta
    if typ=="separated":
        if ma["branch"]==mb["branch"] or sign(1-rho-S)<=0 or sign(radius**2-(1+S)**2-T*T)<=0:
            return False
        expected=query(design,a,b,q["s"],q["t"])
        return expected==certificate
    if typ!="path" or not certificate.get("pieces"):
        return False
    if certificate.get("concatenation") != CONCATENATION:
        return False
    pieces = certificate["pieces"]
    mode = certificate.get("mode")
    if mode == "same_branch":
        if ma["branch"] != mb["branch"] or any(p.get("branch") != ma["branch"] for p in pieces):
            return False
    elif mode in ("inner_contact", "outer_contact"):
        if ma["branch"] == mb["branch"] or any(p.get("primitive") != "ik_line" for p in pieces):
            return False
        radii = []
        for left, right in zip(pieces, pieces[1:]):
            if left.get("branch") != right.get("branch"):
                x, y = map(scalar, left["tool_end"])
                radii.append(x*x + y*y)
        expected = rho if mode == "inner_contact" else radius
        if not radii or any(sign(r - expected**2) for r in radii):
            return False
    elif mode == "folded_circle":
        if not any(p.get("primitive") == "folded_half_circle" for p in pieces):
            return False
    else:
        return False
    previous=tuple(scalar(v) for v in ma["coordinates"])
    for piece in certificate["pieces"]:
        branch=piece.get("branch")
        if type(branch) is not int or branch not in (-1,1):
            return False
        if piece["primitive"]=="ik_line":
            p=tuple(scalar(v) for v in piece["tool_start"])
            r=tuple(scalar(v) for v in piece["tool_end"])
            if len(p)!=2 or len(r)!=2:
                return False
            # The radial chart used at y=0 extends through x=0 from the right.
            # All produced paths stay in x>=0. Negative-x line primitives are
            # outside this certificate language: accepting them could confuse
            # a radial chart value with a different one-sided generic limit.
            if sign(p[0])<0 or sign(r[0])<0:
                return False
            # An affine tool path respects both absolute-value readings iff
            # its two ends do.  Its radius range is an exact quadratic check.
            if any(sign(S-sp.Abs(x-1))<0 or sign(T-sp.Abs(y))<0 for x,y in (p,r)):
                return False
            low,high=_line_extrema(p,r)
            if sign(low-rho*rho)<0 or sign(radius*radius-high)<0:
                return False
            if sign(low)==0 and not (rho==0 and p[1]==0 and r[1]==0 and sign(p[0])>=0 and sign(r[0])>=0):
                return False
            canonical=_line(design,p,r,branch)
            if canonical!=piece:
                return False
            first=_ik(design,p[0],p[1],branch)
            last=_ik(design,r[0],r[1],branch)
            # Check the actual endpoints of the displayed coordinate formulas,
            # not only pointwise calls to the inverse-kinematics routine.
            symbolic=_ik(design,p[0]+Z*(r[0]-p[0]),p[1]+Z*(r[1]-p[1]),branch)
            if not _same_tuple(first,tuple(v.subs(Z,0) for v in symbolic)):
                return False
            if not _same_tuple(last,tuple(v.subs(Z,1) for v in symbolic)):
                return False
        elif piece["primitive"]=="folded_half_circle":
            if l1!=l2 or sign(S-1)<0 or sign(T)<0 or piece!=_fold(design,branch):
                return False
            first=_original_coordinates(design,(0,branch,0,-branch))
            last=_original_coordinates(design,(0,-branch,0,branch))
        else:
            return False
        if not _same_tuple(previous,first):
            return False
        previous=last
    return _same_tuple(previous,tuple(scalar(v) for v in mb["coordinates"]))
