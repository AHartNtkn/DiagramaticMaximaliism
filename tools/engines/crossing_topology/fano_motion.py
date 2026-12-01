"""Exact one-parameter Fano layout and its sign certificates."""
from fractions import Fraction
from math import comb


def bernstein(coefficients, left, right):
    a,b=Fraction(left),Fraction(right);c=list(map(Fraction,coefficients));n=len(c)-1
    powers=[sum(c[i]*comb(i,j)*a**(i-j)*(b-a)**j for i in range(j,n+1)) for j in range(n+1)]
    return [str(sum(powers[j]*Fraction(comb(k,j),comb(n,j)) for j in range(k+1))) for k in range(n+1)]


def layout(t):
    t=Fraction(t);y=4*(1-t)
    coords={'A':(0,4),'B':(-3,0),'C':(3,0),'D':(0,0),
            'E':(3*t,y),'F':(-3*t,y),'O':(0,y/(1+t))}
    coefficient=(25*t*t-32*t+16)/(4*(1-t))
    return {'points':{p:[str(Fraction(x)),str(Fraction(y))] for p,(x,y) in coords.items()},
            'circle':['0',str(-coefficient),'0']}


def certificate():
    polynomials={'t':['0','1'],'one_minus_t':['1','-1'],
                 'one_plus_t':['1','1'],'apex_outside':['16','-25'],
                 'center_inside':['16','-23','25']}
    return {'kind':'fano_motion','parameter_interval':['2/5','1/2'],
            'start_parameter':'1/2','end_parameter':'2/5',
            'start':layout('1/2'),'end':layout('2/5'),
            'positive_polynomials':{k:{'power_coefficients':v,'bernstein_coefficients':bernstein(v,'2/5','1/2')} for k,v in polynomials.items()},
            'triangle_family_minimum_crossings':2,'outside_apices_sector_minimum':3,
            'start_crossings':5,'end_crossings':3,
            'decomposition':[2,1,2],
            'lower_witness_parameter':'5/6','lower_witness':layout('5/6')}


if __name__=='__main__':
    import json
    print(json.dumps(certificate(),indent=2,sort_keys=True))
