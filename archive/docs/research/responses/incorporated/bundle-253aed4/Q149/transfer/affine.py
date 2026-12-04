#!/usr/bin/env python3
"""One exact integer compatibility solver, checker, and obligation-cut search.

Both native frontends compile to A z = b over Z.  No subject-specific fixed-
point, graph-flow, or Euler decision is called here.  Smith transformations
give native-decoded solutions, divisibility contradictions, and the exact
order of the obstruction class [b] in Z^rows / im(A).
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

import sympy as S
from sympy import ZZ
from sympy.polys.matrices import DomainMatrix
from sympy.polys.matrices.normalforms import smith_normal_decomp


def integer_data(matrix, rhs, nvars=None):
    if not isinstance(matrix,list) or not isinstance(rhs,list) or len(matrix)!=len(rhs):
        raise ValueError('A and b must be integer row arrays of equal height')
    m=len(rhs)
    n=(len(matrix[0]) if m else 0) if nvars is None else nvars
    if type(n) is not int or n<0:
        raise ValueError('nvars must be a nonnegative integer')
    if any(not isinstance(row,list) or len(row)!=n or any(type(x) is not int for x in row)
           for row in matrix) or any(type(x) is not int for x in rhs):
        raise ValueError('A and b require literal integers and a rectangular shape')
    return m,n


def smatrix(rows,m,n):
    return S.Matrix(m,n,[x for row in rows for x in row])


def list_matrix(a):
    return [[int(a[i,j]) for j in range(a.cols)] for i in range(a.rows)]


def obstruction_order(diagonal, beta, rank):
    if any(beta[i] for i in range(rank,len(beta))):
        return 'infinite'
    order=1
    for i in range(rank):
        d=abs(diagonal[i])
        order=math.lcm(order,d//math.gcd(d,abs(beta[i])))
    return order


def solve_integer(matrix,rhs,nvars=None):
    m,n=integer_data(matrix,rhs,nvars)
    a=DomainMatrix([[ZZ(x) for x in row] for row in matrix],(m,n),ZZ)
    d,u,v=smith_normal_decomp(a)
    d,u,v=d.to_Matrix(),u.to_Matrix(),v.to_Matrix()
    for i in range(min(m,n)):
        if d[i,i]<0:
            d[i,:]=-d[i,:]
            u[i,:]=-u[i,:]
    diagonal=[int(d[i,i]) for i in range(min(m,n))]
    rank=sum(x!=0 for x in diagonal)
    beta=[int(x) for x in u*S.Matrix(m,1,rhs)]
    result={'format':'q149-integer-compatibility-1','shape':[m,n],
            'normal_form':{'left':list_matrix(u),'right':list_matrix(v),
                           'diagonal':diagonal,'transformed_rhs':beta},
            'obstruction_order':obstruction_order(diagonal,beta,rank)}
    bad=next((i for i in range(m)
              if (i<rank and beta[i]%diagonal[i]) or (i>=rank and beta[i])),None)
    if bad is not None:
        result.update(verdict='NO',obstruction={
            'row_combination':[int(u[bad,j]) for j in range(m)],
            'modulus':diagonal[bad] if bad<rank else 0,
            'value':beta[bad], 'smith_row':bad})
    else:
        y=S.zeros(n,1)
        for i in range(rank): y[i]=beta[i]//diagonal[i]
        z=v*y
        result.update(verdict='YES',solution=[int(x) for x in z],
                      kernel_generators=[[int(v[i,j]) for i in range(n)]
                                         for j in range(rank,n)])
    return result


def check_obstruction(matrix,rhs,obstruction,nvars=None):
    m,n=integer_data(matrix,rhs,nvars)
    ell=obstruction.get('row_combination')
    d=obstruction.get('modulus')
    value=obstruction.get('value')
    if not isinstance(ell,list) or len(ell)!=m or any(type(x) is not int for x in ell):
        raise ValueError('Invalid integer row combination')
    if type(d) is not int or d<0 or type(value) is not int:
        raise ValueError('Invalid obstruction modulus or value')
    row=[sum(ell[i]*matrix[i][j] for i in range(m)) for j in range(n)]
    actual=sum(ell[i]*rhs[i] for i in range(m))
    if actual!=value:
        raise ValueError('The claimed right-hand-side combination is false')
    if d==0:
        valid=not any(row) and value!=0
    else:
        valid=all(x%d==0 for x in row) and value%d!=0
    if not valid:
        raise ValueError('The combination is not a contradiction over the integers')
    return {'verified':True,'combined_left':row,'modulus':d,'combined_right':value}


def check_integer(matrix,rhs,certificate,nvars=None):
    m,n=integer_data(matrix,rhs,nvars)
    shape=certificate.get('shape')
    if certificate.get('format')!='q149-integer-compatibility-1' or shape!=[m,n] \
            or any(type(x) is not int for x in shape):
        raise ValueError('Wrong integer certificate format or dimensions')
    nf=certificate.get('normal_form',{})
    left,right=nf.get('left'),nf.get('right')
    integer_data(left,[0]*m,m)
    integer_data(right,[0]*n,n)
    u,v=smatrix(left,m,m),smatrix(right,n,n)
    if abs(u.det())!=1 or abs(v.det())!=1:
        raise ValueError('Smith transformations are not unimodular')
    a=smatrix(matrix,m,n)
    d=u*a*v
    diagonal=nf.get('diagonal')
    if not isinstance(diagonal,list) or len(diagonal)!=min(m,n) or any(type(x) is not int or x<0 for x in diagonal):
        raise ValueError('Invalid Smith diagonal')
    if any(d[i,j]!=(diagonal[i] if i==j else 0) for i in range(m) for j in range(n)):
        raise ValueError('The claimed Smith identity U A V = D is false')
    nonzero=[x for x in diagonal if x]
    rank=len(nonzero)
    if diagonal[:rank]!=nonzero or any(nonzero[i+1]%nonzero[i] for i in range(max(0,rank-1))):
        raise ValueError('Smith invariants are not divisibility ordered')
    beta=[int(x) for x in u*S.Matrix(m,1,rhs)]
    claimed_beta=nf.get('transformed_rhs')
    if not isinstance(claimed_beta,list) or any(type(x) is not int for x in claimed_beta) \
            or claimed_beta!=beta:
        raise ValueError('Incorrect transformed right-hand side')
    order=obstruction_order(diagonal,beta,rank)
    claimed_order=certificate.get('obstruction_order')
    if claimed_order!=order or (order!='infinite' and type(claimed_order) is not int):
        raise ValueError('Incorrect obstruction order')
    verdict=certificate.get('verdict')
    if verdict=='YES':
        z=certificate.get('solution')
        if not isinstance(z,list) or len(z)!=n or any(type(x) is not int for x in z):
            raise ValueError('A solution must give every integer variable')
        if list(a*S.Matrix(n,1,z))!=rhs:
            raise ValueError('The solution does not satisfy the integer equations')
        expected=[[int(v[i,j]) for i in range(n)] for j in range(rank,n)]
        kernel=certificate.get('kernel_generators')
        integer_data(kernel,[0]*len(expected),n)
        if kernel!=expected:
            raise ValueError('Wrong generators for all remaining integer choices')
        if order!=1:
            raise ValueError('A solved system cannot have a nonzero obstruction')
    elif verdict=='NO':
        obstruction=certificate.get('obstruction',{})
        check_obstruction(matrix,rhs,obstruction,n)
        if 'smith_row' in obstruction:
            i=obstruction['smith_row']
            if type(i) is not int or not 0<=i<m:
                raise ValueError('Invalid Smith-row provenance')
            modulus=diagonal[i] if i<rank else 0
            if obstruction['row_combination']!=left[i] \
                    or obstruction['value']!=beta[i] \
                    or obstruction['modulus']!=modulus:
                raise ValueError('The contradiction does not match its claimed Smith row')
        if order==1:
            raise ValueError('A zero obstruction class cannot certify impossibility')
    else:
        raise ValueError('The certificate verdict must be YES or NO')
    return {'verified':True,'verdict':verdict,'rows':m,'columns':n,
            'obstruction_order':order}


def obligation_blocks(row_blocks,nrows):
    if not isinstance(row_blocks,list): raise ValueError('Blocks must be a list')
    ids=[b.get('id') for b in row_blocks]
    if len(set(ids))!=len(ids) or any(not isinstance(x,str) for x in ids):
        raise ValueError('Block IDs must be distinct strings')
    listed=[]
    for block in row_blocks:
        rows=block.get('rows')
        if not isinstance(rows,list) or any(type(i) is not int or not 0<=i<nrows for i in rows):
            raise ValueError('Invalid obligation row list')
        listed.extend(rows)
    if sorted(listed)!=list(range(nrows)):
        raise ValueError('Obligation blocks must partition the equation rows')
    return ids


def reduced_system(matrix,rhs,row_blocks,removed):
    ids=obligation_blocks(row_blocks,len(rhs))
    if len(set(removed))!=len(removed) or not set(removed)<=set(ids):
        raise ValueError('Unknown or duplicate removed obligation')
    deleted={i for b in row_blocks if b['id'] in removed for i in b['rows']}
    retained=[i for i in range(len(rhs)) if i not in deleted]
    return [matrix[i] for i in retained],[rhs[i] for i in retained],retained


def minimum_block_repairs(matrix,rhs,row_blocks,nvars=None):
    """Enumerate all smallest sets of native obligation blocks to release.

    No timeout or size cap is interpreted as a mathematical negative answer.
    This search is exponential in the number of derived native obligations.
    Records certify every examined deletion through the first feasible size.
    """
    _,n=integer_data(matrix,rhs,nvars)
    ids=obligation_blocks(row_blocks,len(rhs))
    records=[]
    for size in range(len(ids)+1):
        repairs=[]
        for chosen in itertools.combinations(ids,size):
            a,b,retained=reduced_system(matrix,rhs,row_blocks,list(chosen))
            cert=solve_integer(a,b,n)
            rec={'removed':list(chosen),'retained_rows':retained,'integer_certificate':cert}
            records.append(rec)
            if cert['verdict']=='YES':
                repairs.append(dict(rec,solution=cert['solution']))
        if repairs:
            return {'minimum_deleted':size,'repairs':repairs,'records':records,
                    'metric':'number of derived native obligation blocks released'}
    raise AssertionError('Deleting all rows must leave a solvable system')


def check_repairs(matrix,rhs,row_blocks,result,nvars=None):
    _,n=integer_data(matrix,rhs,nvars)
    ids=obligation_blocks(row_blocks,len(rhs))
    size=result.get('minimum_deleted')
    if type(size) is not int or not 0<=size<=len(ids): raise ValueError('Invalid minimum cut size')
    expected=[list(c) for k in range(size+1) for c in itertools.combinations(ids,k)]
    records=result.get('records')
    if not isinstance(records,list) or [r.get('removed') for r in records]!=expected:
        raise ValueError('Missing deletion cases in minimality/completeness evidence')
    accepted=[]
    for rec in records:
        a,b,retained=reduced_system(matrix,rhs,row_blocks,rec['removed'])
        if rec.get('retained_rows')!=retained: raise ValueError('Wrong retained equation rows')
        check_integer(a,b,rec['integer_certificate'],n)
        if rec['integer_certificate']['verdict']=='YES':
            if len(rec['removed'])!=size: raise ValueError('A smaller successful repair exists')
            accepted.append(dict(rec,solution=rec['integer_certificate']['solution']))
    if not accepted or result.get('repairs')!=accepted:
        raise ValueError('Incorrect collection of minimum repairs')
    return {'verified':True,'minimum_deleted':size,'repair_count':len(accepted),
            'examined_deletions':len(records)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('problem')
    p.add_argument('certificate')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    data=json.loads(Path(args.problem).read_text())
    a,b,n=data['matrix'],data['rhs'],data.get('nvars')
    cert=json.loads(Path(args.certificate).read_text()) if args.check else solve_integer(a,b,n)
    receipt=check_integer(a,b,cert,n)
    if not args.check: Path(args.certificate).write_text(json.dumps(cert,indent=2)+'\n')
    print(json.dumps(receipt,sort_keys=True))


if __name__=='__main__': main()
