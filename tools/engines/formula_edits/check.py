"""Independent verification of discovery, source changes and single-slot paths."""
import argparse
from functools import lru_cache
from itertools import permutations, product
import json
import math
import re
from pathlib import Path

import sympy as sp

from expressions import read_expression

if not __debug__:
    raise RuntimeError("This verifier requires Python assertions. Run without -O or -OO.")

X, U = sp.symbols("X u")
# A monomial is (X exponent, scalar-variable bit mask). Repetitions encode
# positive integer coefficients. Scalar masks of multiplied subtrees are disjoint.
X_LEAF = ((1, 0),)


def variable(index):
    return ((0, 1 << index),)


def combine(op, left, right):
    if op == "+":
        return tuple(sorted(left + right))
    if op == "*":
        return tuple(sorted((a + b, i | j) for a, i in left for b, j in right))
    raise ValueError(op)


def literal_trees(leaves):
    """All ordered operator-labelled binary trees of this exact leaf sequence."""
    if len(leaves) == 1:
        yield leaves[0]
        return
    for cut in range(1, len(leaves)):
        for a in literal_trees(leaves[:cut]):
            for b in literal_trees(leaves[cut:]):
                for op in ("+", "*"):
                    yield combine(op, a, b)


def quadratic_raw():
    terms = set()
    count = 0
    for ordering in set(permutations((X_LEAF, X_LEAF, variable(0), variable(1)))):
        for polynomial in literal_trees(ordering):
            count += 1
            terms.add(polynomial)
    assert count == 480
    return terms, count


@lru_cache(None)
def raw_terms(nx, mask):
    """All expansions for nx copies of X and each scalar leaf in mask once."""
    if nx + mask.bit_count() == 1:
        return {X_LEAF if nx else variable(mask.bit_length() - 1)}
    answer = set()
    bits = mask
    while True:
        for left_nx in range(nx + 1):
            left, right = (left_nx, bits), (nx-left_nx, mask ^ bits)
            if left == (0, 0) or right == (0, 0) or left > right:
                continue
            for a, b in product(raw_terms(*left), raw_terms(*right)):
                for op in ("+", "*"):
                    answer.add(combine(op, a, b))
        if bits == 0:
            break
        bits = (bits-1) & mask
    return answer


def orbit_key(poly, n):
    def rename(order):
        images = [sum(1 << order[i] for i in range(n) if mask & (1 << i))
                  for mask in range(1 << n)]
        return tuple(sorted((degree, images[mask]) for degree, mask in poly))
    return min(rename(order) for order in permutations(range(n)))


def to_expression(encoded, t):
    return sp.Add(*(X**degree * sp.prod(s for i, s in enumerate(t) if mask & 1 << i)
                    for degree, mask in encoded))


def exact_degree_monic(p, n):
    return tuple(monomial for monomial in p if monomial[0] >= n) == ((n, 0),)


def independent_classes(n):
    if n == 2:
        all_terms, count = quadratic_raw()
        assert all_terms == raw_terms(2, 3)
    else:
        all_terms = raw_terms(n, (1 << n) - 1)
        count = None
    t = sp.symbols(f"t0:{n}")
    monic = {orbit_key(p, n) for p in all_terms if exact_degree_monic(p, n)}
    classes = set()
    for key in monic:
        expansion = to_expression(key, t)
        coeffs = sp.Matrix([sp.expand(expansion).coeff(X, i) for i in range(n)])
        if sp.expand(coeffs.jacobian(t).det()) != 0:
            classes.add(key)
    return classes, {"ordered_trees": count, "distinct_expansions": len(all_terms),
                     "monic_slot_orbits": len(monic), "generically_regular_slot_orbits": len(classes)}


def regular_at(classes, coefficients):
    """Independent raw-tree test for existence of a regular point over these coefficients."""
    n = len(coefficients)
    t = sp.symbols(f"t0:{n}")
    v = sp.Symbol("v")
    accepted = set()
    for key in classes:
        p = sp.Poly(to_expression(key,t),X)
        a = sp.Matrix([p.nth(i) for i in range(n)])
        equations = [e-q for e,q in zip(a,coefficients,strict=True)]
        det = a.jacobian(t).det()
        ideal = sp.groebner([*equations,v*det-1], *t, v, order="grevlex", extension=sp.I)
        if not ideal.contains(sp.Integer(1)):
            accepted.add(key)
    return accepted


def interpret(tree, n):
    if tree == "X":
        return X_LEAF, 1, []
    if type(tree) is int and 0 <= tree < n:
        return variable(tree), 0, [tree]
    op, left, right = tree
    a, k, u = interpret(left, n)
    b, m, v = interpret(right, n)
    return combine(op, a, b), k+m, u+v


def gaussian(pair):
    if not isinstance(pair, list) or len(pair) != 2:
        raise ValueError("Each source coefficient needs a real and an imaginary part")
    for value in pair:
        if type(value) is not int and not (
                isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[1-9]\d*)?", value)):
            raise ValueError("Source values must be integers or rational fraction strings")
    r, i = pair
    return sp.Rational(r) + sp.I * sp.Rational(i)


def iszero(expr):
    reduced = sp.expand(expr)
    if reduced == 0:
        return True
    variables = sorted(reduced.free_symbols, key=sp.default_sort_key) or [X]
    return sp.Poly(reduced, *variables, extension=True).is_zero


def safe_segment(polynomial):
    """Certify no zero for real u in [0,1] by an exact disk bound at u=0."""
    poly = sp.Poly(sp.expand(polynomial), U)
    base = poly.nth(0)
    rest = sum(sp.Abs(c) for ((j,), c) in poly.terms() if j)
    return sp.simplify(sp.Abs(base) - rest).is_positive is True


def certify_path(P, t, base, index, det, max_halvings):
    at = dict(zip(t, base))
    before = sp.expand(P.subs(at))
    c = sp.expand(sp.diff(P, t[index]).subs(at))
    assert c != 0
    carried = sp.Poly(before, X, extension=True).gcd(sp.Poly(c, X, extension=True)).monic().as_expr()
    fixed_count = sp.degree(carried, X)
    assert iszero(sp.rem(before, carried, X))
    for power in range(1, max_halvings + 1):
        step = sp.Rational(1, 2**power)
        changing = {**at, t[index]: base[index] + step*U}
        along = sp.expand(P.subs(changing))
        assert iszero(along - before - step*U*c)
        # The original source is the monic polynomial in X at each u.
        D = sp.discriminant(along, X)
        J = det.subs(changing)
        if not (safe_segment(D) and safe_segment(J)):
            continue
        endpoint = sp.expand(along.subs(U, 1))
        h_endpoint = sp.Poly(before, X, extension=True).gcd(sp.Poly(endpoint, X, extension=True)).monic().as_expr()
        assert iszero(h_endpoint - carried)
        assert iszero(sp.rem(along, carried, X))
        # The cofactor at u=0 has no common root with its endpoint cofactor.
        reduced_old, r_old = sp.div(before, carried, X, extension=True)
        reduced_new, r_new = sp.div(endpoint, carried, X, extension=True)
        assert iszero(r_old) and iszero(r_new)
        assert not iszero(sp.resultant(reduced_old, reduced_new, X))
        assert (iszero(sp.resultant(before, endpoint, X)) == (fixed_count > 0))
        for u in (0, sp.Rational(1, 4), sp.Rational(1, 2), sp.Rational(3, 4), 1):
            sample = along.subs(U, u)
            assert sp.degree(sample, X) == len(t) and sample.coeff(X, len(t)) == 1
            assert not iszero(sp.discriminant(sample, X))
        return {"slot": index, "dyadic_step": str(step),
                "source_direction": str(c), "fixed_factor": str(carried),
                "fixed_root_count": int(fixed_count),
                "discriminant": str(sp.factor(D)), "jacobian_on_path": str(sp.factor(J))}
    raise ValueError(f"Inconclusive after {max_halvings} halvings. Increase --max-halvings to try a shorter segment.")


def exact_coordinates(expr):
    # For low-degree indexed roots, radicals simplify the subsequent exact field arithmetic.
    # Replace each indexed exact root by its equal radical when available.
    return sp.expand(expr.xreplace({r: r.poly.all_roots()[r.index]
                                    for r in expr.atoms(sp.CRootOf)
                                    if r.poly.degree() <= 4}))


def validate_shape(chart, coeffs, raw_coeffs, t, det, parse):
    z, v = sp.symbols("z v")
    shape = chart["shape"]
    h = sp.Poly(parse(shape["h"]), z, extension=True)
    assert h.degree() >= 1 and h.is_monic and h.is_sqf
    slots = list(map(parse, shape["slot_polynomials"]))
    reciprocal = parse(shape["reciprocal_jacobian"])
    k = shape["k"]
    sep = sum(k**i*s for i, s in enumerate(t))
    # Both descriptions generate the same ideal. Compute the reduced lex
    # basis directly from the given user's source equations, independently.
    equations = [a - b for a, b in zip(coeffs, raw_coeffs)]
    actual = sp.groebner([*equations, v*det-1, z-sep], *t, v, z,
                         order="lex", extension=sp.I)
    graph = [*(a-b for a, b in zip(t, slots, strict=True)), v-reciprocal, h.as_expr()]
    predicted = sp.groebner(graph, *t, v, z, order="lex", extension=sp.I)
    assert actual.polys == predicted.polys
    roots = h.all_roots(radicals=False)
    assert set(map(str, roots)) == {b["z"] for b in chart["branches"]}
    assert len(roots) == len(chart["branches"]) and len(set(roots)) == len(roots)
    paths = []
    for branch in chart["branches"]:
        root = parse(branch["z"])
        formal = list(map(parse, branch["witness"]))
        assert all(sp.expand(a-b.subs(z,root)) == 0 for a,b in zip(formal, slots, strict=True))
        exact = [exact_coordinates(a) for a in formal]
        base = dict(zip(t, exact))
        assert all(iszero(a.subs(base)-b) for a,b in zip(coeffs,raw_coeffs))
        assert not iszero(det.subs(base))
        for value, (re, im) in zip(exact, branch["approx_witness"], strict=True):
            re_c, im_c = complex(value).real, complex(value).imag
            assert math.isclose(re_c, float(re), rel_tol=1e-12, abs_tol=1e-12)
            assert math.isclose(im_c, float(im), rel_tol=1e-12, abs_tol=1e-12)
        paths.append((branch, exact))
    return paths



def verify(source, report, max_halvings=44):
    if type(max_halvings) is not int or max_halvings < 1:
        raise ValueError("Choose a positive number of path halvings")
    n = source["degree"]
    if type(n) is not int or n not in (2, 3):
        raise ValueError("The exhaustive chart checker supports source degrees two and three.")
    assert report["degree"] == n and report["minimal_nodes"] == 4*n-1
    assert len(source["coefficients"]) == n
    raw_coeffs = list(map(gaussian, source["coefficients"]))
    assert raw_coeffs == list(map(gaussian, report["coefficients"]))
    source_p = X**n + sum(c*X**i for i, c in enumerate(raw_coeffs))
    assert sp.discriminant(source_p, X) != 0
    assert iszero(sp.discriminant(source_p, X)-read_expression(report["discriminant"]))
    generic, stats = independent_classes(n)
    gold = regular_at(generic,raw_coeffs)
    stats["regular_at_source"] = len(gold)
    assert report["counts"]["dominant"] == len(generic)
    assert report["counts"]["regular_here"] == len(gold)
    assert len(gold) >= 2
    seen = set()
    verified = []
    for chart in report["charts"]:
        t = tuple(map(sp.Symbol, chart["parameters"]))
        assert t == sp.symbols(f"t0:{n}")
        poly, nx, slots = interpret(chart["tree"], n)
        assert nx == n and sorted(slots) == list(range(n))
        key = orbit_key(poly, n)
        assert key in gold and key not in seen
        seen.add(key)
        P = sp.expand(to_expression(poly, t))
        coeffs = sp.Matrix([P.coeff(X, i) for i in range(n)])
        jac = coeffs.jacobian(t)
        det = sp.expand(jac.det())
        parse = read_expression
        assert all(iszero(a-parse(b)) for a, b in zip(coeffs, chart["coefficients"], strict=True))
        assert iszero(det - parse(chart["jacobian"]))
        assert len(chart["directions"]) == n
        for j, direction in enumerate(chart["directions"]):
            assert all(iszero(a-parse(b)) for a, b in zip(jac[:, j], direction, strict=True))
        a = sp.symbols(f"a0:{n}")
        assert len(chart["invariants"]) == n
        for j, series in enumerate(chart["invariants"]):
            d = jac[:,j]
            assert all(sp.diff(dv,t[j]) == 0 for dv in d)
            predicted = [d[i]*a[k]-d[k]*a[i] for i in range(n) for k in range(i+1,n)]
            for v, exp in zip(map(parse, series), predicted, strict=True):
                assert iszero(v-exp)
                assert iszero(v.subs({a[i]: a[i]+U*d[i] for i in range(n)}, simultaneous=True)-v)
        assert chart["minimal_nodes"] == 4*n-1
        branches = validate_shape(chart, coeffs, raw_coeffs, t, det, parse)
        assert chart["witness"] == branches[0][0]["witness"]
        assert chart["approx_witness"] == branches[0][0]["approx_witness"]
        checked = []
        for branch, exact in branches:
            checked.append({"z":branch["z"], "exact_witness": list(map(str, exact)),
                            "paths":[certify_path(P,t,exact,j,det,max_halvings) for j in range(n)]})
        verified.append({"tree": chart["tree"], "branches": checked})
    assert seen == gold
    return {"polynomial": str(source_p), "grammar": stats, "charts": verified}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("report", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    parser.add_argument("--max-halvings", type=int, default=44)
    args = parser.parse_args()
    try:
        checks = verify(json.loads(args.source.read_text()), json.loads(args.report.read_text()), args.max_halvings)
    except (AssertionError, KeyError, ValueError, TypeError, NotImplementedError) as error:
        parser.exit(1, f"No certificate issued: {error or 'a mathematical or format check failed'}\n")
    data = json.dumps(checks, indent=2) + "\n"
    if args.output:
        args.output.write_text(data)
    else:
        print(data, end="")


if __name__ == "__main__":
    main()
