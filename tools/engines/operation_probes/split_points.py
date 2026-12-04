"""Discover ordinary rational evaluation points when the algebra is Q^n."""
import sympy as S
from core import json_matrix, matrix, linear_combination


def discover(A):
    if A.n==0:
        return None
    regular=A.regular_action()
    blocks=[S.eye(A.n)]
    for L in regular:
        revised=[]
        for B in blocks:
            coordinates=B.gauss_jordan_solve(L*B)[0]
            roots=coordinates.eigenvals()
            if any(not r.is_Rational for r in roots):
                return None
            sub=[]
            for root in sorted(roots):
                vectors=(coordinates-root*S.eye(B.cols)).nullspace()
                if vectors:
                    sub.append(B*S.Matrix.hstack(*vectors))
            if sum(C.cols for C in sub)!=B.cols:
                return None
            revised.extend(sub)
        blocks=revised
    if len(blocks)!=A.n or any(B.cols!=1 for B in blocks):
        return None
    P=S.Matrix.hstack(*blocks)
    inverse=P.inv()
    action=[inverse*L*P for L in regular]
    if any(any(m[i,j]!=0 for i in range(A.n) for j in range(A.n) if i!=j) for m in action):
        raise ArithmeticError("Simultaneous eigenvectors failed exact verification")
    evaluations=S.Matrix(A.n,A.n,lambda i,j:action[j][i,i])
    if evaluations.det()==0:
        raise ArithmeticError("Rational evaluations did not separate the source")
    return {"action":action,"reading":{"kind":"ordinary_rational_points",
             "source_evaluations":json_matrix(evaluations),
             "readback_matrix":json_matrix(evaluations.inv()),
             "rational_point_count":A.n}}


def check(A,data,action):
    E,R=matrix(data["source_evaluations"]),matrix(data["readback_matrix"])
    if E.shape!=(A.n,A.n) or E*R!=S.eye(A.n) or data["rational_point_count"]!=A.n:
        raise ValueError("Incorrect rational point readback")
    if E*A.unit!=S.ones(A.n,1):
        raise ValueError("A rational point does not preserve identity")
    for i in range(A.n):
        for j in range(A.n):
            if E*S.Matrix(A.table[i][j])!=E.col(i).multiply_elementwise(E.col(j)):
                raise ValueError("A rational point does not preserve multiplication")
    expected=[S.diag(*list(E.col(i))) for i in range(A.n)]
    if expected!=action:
        raise ValueError("Point values do not match the displayed action")
    return True
