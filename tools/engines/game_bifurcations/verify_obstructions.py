#!/usr/bin/env python3
"""Check the exact algebra in the impossibility proofs in PROOFS.md."""
import json
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from algebra import RealField,evaluate

def verify():
    root=Path(__file__).resolve().parent
    game=json.loads((root/'controls'/'three_player_obstruction.json').read_text())
    expected=[]
    for a,b,c in product(range(2),repeat=3):
        expected.append([str(a*(F(1,3)-b*c)),str(b*(F(c)-F(a+1,3))),
                         str(c*(F(a+1,3)-b))])
    assert game['payoffs']==expected
    # The multilinear expectations of action-1 minus action-0 payoffs are
    # exactly 1/3-yz, z-(x+1)/3, (x+1)/3-y: a multilinear function is uniquely
    # determined by its values at the Boolean vertices just checked.
    assert 0<F(1,3)<=F(2,3)<1
    assert F(1,3)-F(1,3)**2==F(2,9)>0
    assert F(1,3)-F(2,3)**2==F(-1,9)<0
    field=RealField([-3,0,1],F(5,3),F(7,4)); alpha=field.generator()
    x=alpha-1; y=z=alpha/3
    assert all(0<v<1 for v in [x,y,z])
    assert F(1,3)-y*z==0 and z-(x+1)/3==0 and (x+1)/3-y==0
    # x^2+2x-2 is monic. Its rational roots would be among ±1,±2.
    assert all(evaluate([-2,2,1],F(v))!=0 for v in [-2,-1,1,2])
    pd=json.loads((root/'controls'/'atlas_anchor_0.json').read_text())
    A=[[F(v) for v in r] for r in pd['A']];B=[[F(v) for v in r] for r in pd['B']]
    assert all(A[1][j]>A[0][j] for j in range(2))
    assert all(B[i][1]>B[i][0] for i in range(2))
    # Modifying one player's payoff entry leaves the OTHER player's two
    # strict inequalities unchanged; that player cannot mix at equilibrium.
    mp=json.loads((root/'controls'/'atlas_anchor_3.json').read_text())
    assert all(F(mp['A'][i][j])==-F(mp['B'][i][j]) for i,j in product(range(2),repeat=2))
    return {'unique_irrational_three_player_equilibrium':True,
            'equilibrium_action_one_probabilities':[v.to_json() for v in [x,y,z]],
            'integer_minimal_polynomial_of_x':['-2','2','1'],
            'one_entry_cannot_connect_all_four_regimes':True,
            'scope':'The universal uniqueness arguments are written in PROOFS.md; this script checks their exact coefficients, endpoint signs, algebraic witness, and irreducibility.'}

def main():
    root=Path(__file__).resolve().parent
    result=verify()
    (root/'results').mkdir(exist_ok=True)
    (root/'results'/'obstructions.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result))

if __name__=='__main__':
    main()
