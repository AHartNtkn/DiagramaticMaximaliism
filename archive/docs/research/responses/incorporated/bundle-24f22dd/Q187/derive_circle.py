#!/usr/bin/env python3
"""Derive signed eigenvector transport from a native polynomial matrix.

Input: {"matrix": [[p00,p01],[p10,p11]]}, where a polynomial is a
list of [rational_coefficient, x_exponent, y_exponent] terms. Coefficients
are JSON integers or rational strings, not floats. Output contains exact
algebraic evidence and the derived port matching; no graphical hint is input.

Scope: symmetric traceless polynomial matrices on x*x+y*y=1 with A*A=I.
Python 3.10+ and SymPy are required. Run with INPUT.json OUTPUT.json.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import sympy as sp


def rational(value):
    if isinstance(value, bool):
        raise ValueError("Boolean is not a rational coefficient")
    if isinstance(value, int):
        return sp.Rational(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/[+-]?\d+)?", value):
        q = sp.Rational(value)
        if q.is_finite:
            return q
    raise ValueError("Use an integer or an exact fraction string")


def polynomial(terms, x, y):
    if not isinstance(terms, list):
        raise ValueError("A polynomial is a list of [coefficient,x_power,y_power]")
    result = sp.Integer(0)
    for term in terms:
        if not isinstance(term, list) or len(term) != 3:
            raise ValueError("Each polynomial term has exactly three entries")
        c, a, b = term
        if any(isinstance(e, bool) or not isinstance(e, int) or e < 0 for e in (a, b)):
            raise ValueError("Polynomial powers must be nonnegative integers")
        result += rational(c) * x**a * y**b
    return sp.expand(result)


def derive(data):
    if not isinstance(data, dict) or set(data) != {"matrix"}:
        raise ValueError("Input has exactly one field: matrix")
    rows = data["matrix"]
    if not isinstance(rows, list) or len(rows) != 2 or any(not isinstance(r, list) or len(r) != 2 for r in rows):
        raise ValueError("matrix must be 2 by 2")
    x, y, z = sp.symbols("x y z")
    matrix = sp.Matrix([[polynomial(p, x, y) for p in row] for row in rows])
    ideal = sp.groebner([x*x + y*y - 1], x, y, domain=sp.QQ)
    rem = lambda p: sp.expand(ideal.reduce(sp.expand(p))[1])
    a, b = rem(matrix[0, 0]), rem(matrix[0, 1])
    checks = {
        "symmetry": rem(matrix[1, 0] - b),
        "trace_zero": rem(matrix[1, 1] + a),
        "unit_phase": rem(a*a + b*b - 1),
    }
    if any(v != 0 for v in checks.values()):
        raise ValueError("Outside scope: matrix must be symmetric, traceless and square to I on the circle")

    # Degrees here bound negative Laurent powers after substitution.
    degree = max([sp.Poly(p, x, y).total_degree() for p in (a, b) if p != 0] + [0])
    substitute = {x: (z + 1/z)/2, y: (z - 1/z)/(2*sp.I)}
    f = sp.expand((a + sp.I*b).subs(substitute, simultaneous=True))
    shifted = sp.Poly(sp.expand(f * z**degree), z, domain=sp.QQ_I)
    terms = shifted.terms()
    if len(terms) != 1:
        raise AssertionError("Unit-modulus Laurent theorem failed exact check")
    (power,), c = terms[0]
    c = sp.expand(c)
    d = int(power - degree)
    if sp.simplify(c * sp.conjugate(c)) != 1:
        raise AssertionError("Phase coefficient is not unit")
    cr, ci = sp.re(c), sp.im(c)
    if cr == -1:
        u0, v0 = sp.Integer(0), sp.Integer(1)
    else:
        u0 = sp.sqrt((1 + cr)/2)
        v0 = sp.simplify(ci/(2*u0))
    if sp.simplify(u0*u0 + v0*v0) != 1 or sp.simplify((u0+sp.I*v0)**2-c) != 0:
        raise AssertionError("Initial square root certificate failed")

    perm = [0, 1] if d % 2 == 0 else [1, 0]
    return {
        "schema": "q187.circle.v1",
        "native_matrix": [[str(p) for p in row] for row in matrix.tolist()],
        "base_equation": "x^2+y^2=1",
        "witness_equations": ["A(x,y)*(u,v)^T=(u,v)^T", "u^2+v^2=1"],
        "normalization_checks": {k: str(v) for k, v in checks.items()},
        "derived_witness_relation": "(u+i*v)^2=a(x,y)+i*b(x,y)",
        "phase_polynomial": str(a + sp.I*b),
        "laurent_phase": str(c*z**d),
        "phase_coefficient": [str(cr), str(ci)],
        "degree": d,
        "initial_signed_vector": [str(u0), str(v0)],
        "branch_formula": "epsilon * R(degree*theta/2) * initial_signed_vector; epsilon in {+1,-1}",
        "endpoint_permutation": perm,
        "fixed_ports": [i for i, j in enumerate(perm) if i == j],
        "continuous_section_exists": d % 2 == 0,
        "meaning": {
            "port": "one signed unit eigenvector at the marked base setting",
            "strand": "unique continuous continuation along one cut circuit",
            "joined_endpoints": "equality of native signed vectors at the same setting",
            "lane_height": "a distinct choice label, not a vector coordinate",
            "crossing": "no native equality unless a junction is explicitly marked",
        },
        "cost": {
            "input_terms": sum(len(p) for row in rows for p in row),
            "maximum_native_total_degree": int(degree),
            "nonzero_laurent_terms_after_collection": len(terms),
            "root_ports": 2,
            "return_ports": 2,
            "continuation_paths": 2,
            "integer_degree_bits": max(1, abs(d).bit_length()),
        },
    }


def matrix_input(a_terms, b_terms):
    minus_a = [[str(-rational(c)), a, b] for c, a, b in a_terms]
    return {"matrix": [[a_terms, b_terms], [b_terms, minus_a]]}


def selftest():
    results = []
    for d in range(-9, 10):
        # Direct expansion with real symbols avoids any numerical phase test.
        xr, yr = sp.symbols("xr yr", real=True)
        p = sp.expand((xr + (sp.I if d >= 0 else -sp.I)*yr)**abs(d))
        real = sp.Poly(sp.re(p), xr, yr)
        imag = sp.Poly(sp.im(p), xr, yr)
        at = [[str(c), i, j] for (i, j), c in real.terms() if c]
        bt = [[str(c), i, j] for (i, j), c in imag.terms() if c]
        cert = derive(matrix_input(at, bt))
        assert cert["degree"] == d
        assert cert["continuous_section_exists"] == (d % 2 == 0)
        results.append(d)
    # A nontrivial constant phase checks root extraction as well as parity.
    assert derive(matrix_input([["3/5",0,0]], [["4/5",0,0]]))["degree"] == 0
    bad = matrix_input([[2,1,0]], [[1,0,1]])
    try:
        derive(bad)
    except ValueError:
        pass
    else:
        raise AssertionError("Non-unit matrix was accepted")
    return {"degrees_checked_exactly": results, "constant_phase_checked": True, "invalid_family_rejected": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", type=Path)
    parser.add_argument("output", nargs="?", type=Path)
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        print(json.dumps(selftest(), indent=2))
        return
    if args.input is None or args.output is None:
        parser.error("provide INPUT and OUTPUT, or --selftest")
    result = derive(json.loads(args.input.read_text()))
    args.output.write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
