#!/usr/bin/env python3
"""Exact minimum-formula discovery over C. Requires Python >=3.10 and SymPy 1.14.

Input: {"degree":n, "coefficients":[[Re(a0),Im(a0)], ...,[Re(a_n-1),Im(a_n-1)]]}.
The source polynomial must be square-free. A rational is a JSON integer or a fraction string. Run with INPUT.json [-o OUTPUT.json].
Tree leaves X and slot indices denote the indeterminate and scalar parameters.
Every entry in "branches" is a distinct regular lift. The first is the preview.
"""
import argparse
from functools import lru_cache
from itertools import count, permutations
import json
import math
from pathlib import Path
import re

import sympy as s

X = s.Symbol("X")


def scalar(value):
    if type(value) is int:
        return s.Integer(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[1-9]\d*)?", value):
        return s.Rational(value)
    raise ValueError(f"Expected an integer or fraction, got {value!r}")


def read_source(source):
    n = source["degree"]
    raw = source["coefficients"]
    if type(n) is not int or n < 2 or not isinstance(raw, list) or len(raw) != n:
        raise ValueError("Supply n>=2 ascending Gaussian-rational coefficients below the leading 1")
    if any(not isinstance(z, list) or len(z) != 2 for z in raw):
        raise ValueError("Every coefficient needs a [real,imaginary] pair")
    return n, [scalar(r) + s.I*scalar(i) for r, i in raw]


def rename(tree, indices):
    if tree == "X":
        return tree
    if type(tree) is int:
        return indices[tree]
    op, left, right = tree
    return (op, rename(left, indices), rename(right, indices))


def evaluate(tree, slots):
    if tree == "X":
        return X
    if type(tree) is int:
        return slots[tree]
    op, left, right = tree
    a, b = evaluate(left, slots), evaluate(right, slots)
    return a + b if op == "+" else a*b


def charts(n, slots):
    @lru_cache(None)
    def build(d, k):
        samples = []
        if (d, k) == (1, 0):
            samples.append("X")
        if k:
            samples.extend(("+", t, k-1) for t in build(d, k-1))
        for e in range(1, d//2+1):
            for a in range(max(0, k-(d-e)), min(e, k)+1):
                for left in build(e, a):
                    for right in build(d-e, k-a):
                        samples.append(("*", left, rename(right, range(a, k))))
        representatives = {}
        variables = slots[:k]
        for tree in samples:
            poly = s.Poly(evaluate(tree, variables), X, *variables)
            terms = poly.terms()
            def key(order):
                return tuple(sorted((m[0], *(m[i+1] for i in order), int(c)) for m,c in terms))
            order = min(permutations(range(k)), key=key)
            fingerprint = key(order)
            if fingerprint not in representatives:
                inverse = {i:j for j,i in enumerate(order)}
                representatives[fingerprint] = rename(tree, inverse)
        return tuple(representatives[f] for f in sorted(representatives))
    return build(n, n)


def shape_witnesses(equations, variables, determinant):
    """Localized fibers are finite reduced because their augmented Jacobian is invertible."""
    u, z = s.symbols("u z")
    base = [*equations, u*determinant-1]
    ordered = [*variables, u]
    field = s.QQ_I
    # Compute directly in lex order. SymPy 1.14's FGLM conversion over QQ_I
    # can divide by zero on a nonempty reduced zero-dimensional ideal.
    # The finite set of lifts has a separating form at all but finitely many k.
    for k in count(0):
        form = sum(k**i*v for i,v in enumerate(variables))
        polys = [*base, z-form]
        gb = s.groebner(polys, *ordered, z, order="lex", domain=field)
        if gb.contains(s.Integer(1)):
            return None
        values = [gb.reduce(v)[1] for v in ordered]
        if any(expr.free_symbols - {z} for expr in values):
            continue
        h = next(g.as_expr() for g in gb.polys if g.as_expr().free_symbols == {z})
        # all_roots lifts algebraic coefficient fields to QQ and filters conjugates.
        # Prefer small rational roots for the preview; branch order has no semantic status.
        p = s.Poly(h,z,extension=True)
        roots = sorted(p.all_roots(radicals=False), key=lambda r:(not r.is_Rational,s.default_sort_key(r)))
        return k, p.monic().as_expr(), values, roots


def complex_pair(expr):
    v = expr.evalf(16)
    def display_number(value):
        numeric = float(value)
        return numeric if math.isfinite(numeric) else str(value)
    return [display_number(s.re(v)), display_number(s.im(v))]


def discover(source):
    n, coeffs = read_source(source)
    slots = s.symbols(f"t0:{n}")
    z = s.Symbol("z")
    source_poly = X**n + sum(c*X**i for i,c in enumerate(coeffs))
    source_disc = s.discriminant(source_poly,X)
    if source_disc == 0:
        raise ValueError("The source polynomial must be square-free")
    catalog = []
    counts = {"expanded_up_to_slot_renaming":0,"dominant":0,"regular_here":0}
    for tree in charts(n,slots):
        counts["expanded_up_to_slot_renaming"] += 1
        p = s.Poly(evaluate(tree,slots),X)
        target = [p.nth(i) for i in range(n)]
        jac = s.Matrix(target).jacobian(slots)
        det = s.factor(jac.det())
        if det == 0:
            continue
        counts["dominant"] += 1
        solved = shape_witnesses([f-a for f,a in zip(target,coeffs)],slots,det)
        if solved is None:
            continue
        counts["regular_here"] += 1
        k,h,values,roots = solved
        branches = []
        coords = s.symbols(f"a0:{n}")
        for root in roots:
            t = [q.subs(z,root) for q in values[:-1]]
            branches.append({"z":str(root),"witness":list(map(str,t)),
                             "approx_witness":list(map(complex_pair,t))})
        directions = [list(jac.col(i)) for i in range(n)]
        invariant_sets = []
        for d in directions:
            # All minors with the coefficient vector; choose a nonzero pivot
            # after evaluating frozen slots to obtain n-1 independent witnesses.
            invariant_sets.append([str(d[i]*coords[j]-d[j]*coords[i])
                                   for i in range(n) for j in range(i+1,n)])
        catalog.append(dict(tree=tree,parameters=list(map(str,slots)),
                     coefficients=list(map(str,target)),jacobian=str(det),
                     directions=[list(map(str,d)) for d in directions],
                     invariants=invariant_sets,minimal_nodes=4*n-1,
                     regular_domain="Jacobian != 0 and discriminant(F,X) != 0",
                     shape={"k":k,"h":str(h),"slot_polynomials":list(map(str,values[:-1])),
                            "reciprocal_jacobian":str(values[-1])},
                     branches=branches,witness=branches[0]["witness"],
                     approx_witness=branches[0]["approx_witness"]))
    return dict(degree=n,coefficients=source["coefficients"],minimal_nodes=4*n-1,
                discriminant=str(source_disc),counts=counts,charts=catalog)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("-o","--output",type=Path)
    args = cli.parse_args()
    result = json.dumps(discover(json.loads(args.input.read_text())), indent=2,
                        allow_nan=False) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result,end="")


if __name__ == "__main__":
    main()
