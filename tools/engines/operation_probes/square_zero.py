"""Discover and optimally pack a rational local square-zero algebra."""
from __future__ import annotations

import sympy as S

from core import column, json_matrix, linear_combination


def dimensions(d: int) -> tuple[int, int]:
    if d < 1:
        raise ValueError("A nonzero square-zero ideal is required")
    return min(((a, (d+a-1)//a) for a in range(1, d+1)),
               key=lambda ab: (sum(ab), abs(ab[0]-ab[1]), ab[0]))


def discover(algebra):
    """Return a checked structural candidate, or None if its hypotheses fail.

    No chosen scalar character is an input.  If the algebra has the requested
    form, trace(L_a)/dim(A) is its unique residue map and its kernel is the
    square-zero ideal.  We check all products in that kernel explicitly.
    """
    n = algebra.n
    if n < 2:
        return None
    regular = algebra.regular_action()
    trace = S.Matrix([[S.trace(m)/n for m in regular]])
    radical = trace.nullspace()
    if len(radical) != n-1 or (trace*algebra.unit)[0] != 1:
        return None
    if any(algebra.multiply(x,y) != S.zeros(n,1) for x in radical for y in radical):
        return None
    basis = S.Matrix.hstack(algebra.unit,*radical)
    if basis.det() == 0:
        return None
    inverse = basis.inv()
    a,b = dimensions(n-1)
    generators = [S.eye(a+b)]
    addresses = []
    for k in range(n-1):
        w,u = divmod(k,a)
        m = S.zeros(a+b)
        m[a+w,u] = 1
        generators.append(m)
        addresses.append([u,w])
    action = [linear_combination(inverse.col(i),generators) for i in range(n)]
    return {"kind":"square_zero", "action":action,
            "source_basis":basis, "inverse_basis":inverse,
            "metadata":{"ideal_dimension":n-1,"U":a,"W":b,
                        "minimum_faithful_dimension":a+b,"addresses":addresses,
                        "source_basis":json_matrix(basis),"inverse_basis":json_matrix(inverse)}}


def check(algebra, data):
    """Check the structural explanation without running discovery."""
    from core import matrix
    basis, inverse = matrix(data["source_basis"]), matrix(data["inverse_basis"])
    n = algebra.n
    if basis.shape != (n,n) or basis*inverse != S.eye(n):
        raise ValueError("Incorrect source-coordinate change")
    if basis.col(0) != algebra.unit:
        raise ValueError("The first structural coordinate is not the identity")
    if data["ideal_dimension"] != n-1:
        raise ValueError("Incorrect square-zero ideal dimension")
    for i in range(1,n):
        for j in range(1,n):
            if algebra.multiply(basis.col(i),basis.col(j)) != S.zeros(n,1):
                raise ValueError("The declared ideal is not square-zero")
    a,b = dimensions(n-1)
    if (data["U"],data["W"],data["minimum_faithful_dimension"]) != (a,b,a+b):
        raise ValueError("Incorrect optimal packing")
    if data["addresses"] != [[k%a,k//a] for k in range(n-1)]:
        raise ValueError("Incorrect direction-to-arrow translation")
    return True
