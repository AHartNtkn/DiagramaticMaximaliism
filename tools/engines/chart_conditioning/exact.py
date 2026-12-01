"""Exact arithmetic and small-dimensional rational linear optimization."""
from fractions import Fraction as F
from itertools import combinations
import hashlib
import json


def rational(value):
    if not isinstance(value, str):
        raise ValueError('rational must be a canonical string')
    answer = F(value)
    if str(answer) != value:
        raise ValueError('noncanonical rational')
    return answer


def vector(xs):
    return [rational(x) for x in xs]


def dot(a, b):
    if len(a) != len(b):
        raise ValueError('dimension mismatch')
    return sum((x*y for x, y in zip(a,b)), F(0))


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True).encode('ascii')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def solve(matrix, rhs):
    n=len(rhs)
    if len(matrix)!=n or any(len(row)!=n for row in matrix):
        raise ValueError('square system required')
    rows=[list(map(F,row))+[F(y)] for row,y in zip(matrix,rhs)]
    for col in range(n):
        pivot=next((i for i in range(col,n) if rows[i][col]), None)
        if pivot is None:
            return None
        rows[col],rows[pivot]=rows[pivot],rows[col]
        scale=rows[col][col]
        rows[col]=[v/scale for v in rows[col]]
        for i in range(n):
            if i!=col and rows[i][col]:
                scale=rows[i][col]
                rows[i]=[v-scale*w for v,w in zip(rows[i],rows[col])]
    return [row[-1] for row in rows]


def inverse(matrix):
    n=len(matrix)
    columns=[solve(matrix,[F(i==j) for i in range(n)]) for j in range(n)]
    if any(column is None for column in columns):
        return None
    return [list(row) for row in zip(*columns)]


def determinant(m):
    if len(m)==2:
        return m[0][0]*m[1][1]-m[0][1]*m[1][0]
    if len(m)==3:
        return sum((m[0][j]*(m[1][(j+1)%3]*m[2][(j+2)%3]-m[1][(j+2)%3]*m[2][(j+1)%3]) for j in range(3)),F(0))
    raise ValueError('determinant supports dimensions 2 and 3')


def maximize(A,b,c):
    """Return a verified primal/dual optimum; no floating point solver is used.

    Enumerates bases, so cost is combinatorial in dimension. An optimum is
    returned only with an explicit dual upper bound. Infeasible/unbounded/no-
    vertex problems are rejected rather than assigned a fictitious optimum.
    """
    A=[list(map(F,row)) for row in A]; b=list(map(F,b)); c=list(map(F,c))
    n=len(c)
    if not n or len(A)!=len(b) or any(len(row)!=n for row in A):
        raise ValueError('invalid LP dimensions')
    best=None; best_value=None
    for active in combinations(range(len(A)), n):
        p=solve([A[i] for i in active],[b[i] for i in active])
        if p is None or any(dot(row,p)>bound for row,bound in zip(A,b)):
            continue
        value=dot(c,p)
        if best is None or value>best_value:
            best,best_value=p,value
    if best is None:
        raise ValueError('LP has no feasible vertex')
    active=[i for i,(row,bound) in enumerate(zip(A,b)) if dot(row,best)==bound]
    if all(v==0 for v in c):
        return best,[F(0)]*len(A),best_value
    for chosen in combinations(active,n):
        y=solve([[A[j][i] for j in chosen] for i in range(n)],c)
        if y is None or any(v<0 for v in y):
            continue
        dual=[F(0)]*len(A)
        for j,v in zip(chosen,y):
            dual[j]=v
        if dot(b,dual)!=best_value:
            raise AssertionError('internal dual gap')
        return best,dual,best_value
    raise ValueError('LP has no dual-certified finite optimum')


def region_lp(region):
    A=[];b=[]
    for halfplane in region['halfplanes']:
        normal=vector(halfplane['a'])
        if len(normal)!=2 or not any(normal):
            raise ValueError('invalid halfplane normal')
        A.append(normal+[sum(map(abs,normal))]);b.append(rational(halfplane['b']))
    A.extend([[F(1),F(0),F(1)],[-F(1),F(0),F(1)],[F(0),F(1),F(1)],[F(0),-F(1),F(1)],[F(0),F(0),-F(1)]])
    b.extend([F(1),F(0),F(1),F(0),F(0)])
    return A,b,[F(0),F(0),F(1)]
