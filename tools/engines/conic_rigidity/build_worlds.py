#!/usr/bin/env python3
"""The three pre-freeze worlds and parameter states; no blind data lives here."""
import itertools
import json
from fractions import Fraction as F
from pathlib import Path
import synth


def case(name, kind, inp, description):
    return {'id': name, 'kind': kind, 'description': description, 'input': inp}


def worlds():
    square = [[0,0],[1,0],[1,1],[0,1]]
    cycle = [[0,1],[1,2],[2,3],[0,3]]
    K4 = [list(e) for e in itertools.combinations(range(4),2)]
    eq3 = [[int(i != j) for j in range(3)] for i in range(3)]
    eq4 = [[int(i != j) for j in range(4)] for i in range(4)]
    ellip = [[[1,0,0],[0,1,0],[0,0,1]],[[0,1,0],[1,0,0],[0,0,0]],[[0,0,1],[0,0,0],[1,0,0]]]
    weak2 = [[[0,1],[1,0]],[[0,0],[0,1]]]
    weak3 = [[[0,0,0],[0,0,1],[0,1,0]],[[0,0,1],[0,1,0],[1,0,0]],[[0,0,0],[0,0,0],[0,0,1]]]
    arms = [[0,0],[1,0],[2,0],[0,1],[0,2]]
    armsedges = [[0,1],[0,2],[1,2],[0,3],[0,4],[3,4]]
    cs = [
        case('right_triangle','edm',{'D':synth.squared_distances([[0,0],[3,0],[0,4]]),'target_dimension':2},'Rational 3-4-5 coordinates'),
        case('equilateral','edm',{'D':eq3,'target_dimension':2},'Rational Gram; no rational coordinates in dimension 2'),
        case('tetrahedron','edm',{'D':eq4,'target_dimension':2},'Minimum dimension 3 obstructs dimension 2'),
        case('claw','edm',{'D':[[0,1,1,1],[1,0,4,4],[1,4,0,4],[1,4,4,0]]},'Tree metric is not Euclidean'),
        case('elliptope','lmi',{'A':ellip,'point':[0,0]},'Correlation slice z=0, strict at origin'),
        case('elliptope_boundary','lmi',{'A':ellip,'point':[1,0]},'Same slice, singular rational feasible point'),
        case('strong','lmi',{'A':[[[-1,0],[0,1]],[[0,1],[1,0]]]},'One strict PSD separating witness'),
        case('weak2','lmi',{'A':weak2,'curve':{'x':[{'2':'1'}], 'factor':[[{'-1':'1'}],[{'1':'1'}]]}},'One face reduction then affine contradiction'),
        case('weak3','lmi',{'A':weak3,'curve':{'x':[{'-2':'1'},{'2':'1'}], 'factor':[[{'-3':'1'}],[{'-1':'1'}],[{'1':'1'}]]}},'Two face reductions then affine contradiction'),
        case('square','rigidity',{'points':square,'edges':cycle},'One nontrivial infinitesimal flex; finite four-bar motion'),
        case('two_triangles','rigidity',{'points':[[0,0],[2,0],[2,1],[0,1]], 'edges':cycle+[[0,2]], 'alternate':[[0,0],[2,0],[2,1],['4/5','-3/5']]},'Infinitesimally rigid, noncongruent edge-equivalent flip'),
        case('k4','rigidity',{'points':square,'edges':K4,'stress_weights':[1,-1,1,1,-1,1]},'Universal rigidity from rank-one PSD stress and no conic at infinity'),
        case('singular_k33','rigidity',{'points':[[-3,9],[1,1],[2,4],[3,9],[-1,1],[-2,4]], 'edges':[[i,j] for i in range(3) for j in range(3,6)], 'stress_weights':[1,-15,24,-15,-75,40,24,40,-24]},'Laman graph on a parabola: accidental infinitesimal flex, finite motion not inferred'),
        case('missing_conic_condition','rigidity',{'points':arms,'edges':armsedges,'stress_weights':[2,-1,2,2,-1,2]},'Maximal PSD stress rank alone does not prove universal rigidity')
    ]
    return {'schema':'q86-v1','cases':cs}


def interactive():
    cs = []
    for k in range(1,9):
        t = F(k,4)
        c,s = (1-t*t)/(1+t*t),2*t/(1+t*t)
        cs.append(case('flex_'+str(k),'rigidity',{'points':[[0,0],[1,0],[1+c,s],[c,s]],'edges':[[0,1],[1,2],[2,3],[0,3]]},'Four-bar state t='+str(t)))
    for k,(x,y) in enumerate([(0,0),(F(1,2),F(1,2)),(F(3,5),F(4,5)),(1,0),(1,1),(2,0)]):
        cs.append(case('correlation_'+str(k),'lmi',{'A':[[[1,x,y],[x,1,0],[y,0,1]]]},'Fixed correlation matrix x='+str(x)+', y='+str(y)))
    for k,delta in enumerate([F(-1,4),F(0),F(1,3)]):
        cs.append(case('poke_'+str(k),'rigidity',{'points':[[0,0],[1,0],[1+delta,1],[0,1]],'edges':[[0,1],[1,2],[2,3],[0,3],[0,2]]},'Rational vertex poke changes bar lengths'))
    return {'schema':'q86-v1','cases':cs}


def main():
    root = Path(__file__).resolve().parent
    for name,source in [('worlds',worlds()),('interactive',interactive())]:
        (root/'data'/f'{name}-input.json').write_text(json.dumps(synth.encode(source),indent=2)+'\n')
        (root/'data'/f'{name}.json').write_text(json.dumps(synth.synthesize(source),indent=2)+'\n')
    print(json.dumps({'worlds':14,'interactive':17}))


if __name__ == '__main__':
    main()
