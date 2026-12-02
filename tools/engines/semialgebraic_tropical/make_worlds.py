#!/usr/bin/env python3
"""Construct the disclosed baseline inputs. The holdout is not constructed here."""
import json
from fractions import Fraction
from pathlib import Path


def write(path, jobs):
    value = {'schema': 'q89.exact.v1', 'jobs': jobs}
    path.write_text(json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n', encoding='ascii')


def univariate(f, g=None):
    job = {'kind': 'univariate', 'f': [str(a) for a in f]}
    if g is not None:
        job['g'] = [str(a) for a in g]
    return job


def main():
    root = Path(__file__).resolve().parent
    data = root / 'data'
    data.mkdir(exist_ok=True)
    quartic = [['1',0,0,4],['1',1,0,2],['1',0,1,0]]
    w1 = [
        univariate([1,0,1]),
        univariate([1,0,1],[0,1]),
        univariate([1,-2,1]),
        univariate([0,-1,0,1],[0,1]),
        univariate([0,-1,0,1],[0,0,1]),
    ]
    for a,b in [(-3,1),(-1,1),(1,1),(3,1),(0,-1),(-2,1),(2,1),(-1,0),(1,0),(0,0)]:
        w1.append(univariate([b,0,a,0,1]))
    w1.extend([
      {'kind':'cad','variables':['a','b','x'],'polynomials':[quartic], 'formula':{'op':'=','poly':0}, 'quantifiers':[{'var':'x','kind':'exists'}], 'root_polynomial':0},
      {'kind':'cad','variables':['a','x'],'polynomials':[[['1',1,1],['-1',0,0]]], 'formula':{'op':'=','poly':0},'quantifiers':[{'var':'x','kind':'exists'}],'root_polynomial':0},
      {'kind':'cad','variables':['x','y'],'polynomials':[[['1',0,2],['-1',3,0],['1',2,0]]], 'formula':{'op':'=','poly':0}, 'root_polynomial':0},
      {'kind':'cad','variables':['x','y'],'polynomials':[[['1',2,0],['1',0,2]]], 'formula':{'op':'=','poly':0}},
      {'kind':'cad','variables':['x'],'polynomials':[[['1',2],['-2',0]]], 'formula':{'op':'=','poly':0}},
      {'kind':'cad','variables':['a','x'],'polynomials':[[['1',0,2],['-1',2,0]]], 'formula':{'op':'=','poly':0}, 'root_polynomial':0},
    ])
    w1.append({'kind':'plane_double_cover','h':['0','0','-1','1']})
    w1.append({'kind':'cad','variables':['x','y','z'],'polynomials':[[['1',2,0,0],['-1',0,2,1]],[['1',0,0,1]]],'formula':{'op':'and','args':[{'op':'=','poly':0},{'op':'<','poly':1}]}})
    write(data/'world1.input.json',w1)
    cubic = [['1',0,0,3],['1',1,0,1],['1',0,1,0]]
    x = [['1',0,0,1]]
    a = [['1',1,0,0]]
    b = [['1',0,1,0]]
    d = [['4',3,0,0],['27',0,2,0]]
    w2 = [{'kind':'cad','variables':['a','b','x'], 'polynomials':[cubic,x,a,b,d], 'formula':{'op':'implies','args':[{'op':'>=','poly':1},{'op':'>=','poly':0}]}, 'quantifiers':[{'var':'x','kind':'forall'}], 'root_polynomial':0}]
    for av,bv in [(0,0),(1,1),(-3,2),(-3,1),(1,-1),(-3,3)]:
        w2.append(univariate([bv,av,0,1]))
    write(data/'world2.input.json',w2)
    examples = json.loads((root/'tropical_examples.json').read_text(encoding='utf-8'))
    jobs = [examples['examples'][i]['job'] for i in [0,1,5]]
    for k in ['-7/4','-2','-9/4']:
        jobs.append(univariate([k,'-3','0','1']))
        jobs.append({'kind':'plane_double_cover','h':[k,'-3','0','1']})
        target = [[str(-1-Fraction(k)),0,0],['-7',0,1],['-5',0,2],['-1',0,3],['-9',1,0],['-12',1,1],['-3',1,2],['-6',2,0],['-3',2,1],['-1',3,0]]
        jobs.append({'kind':'affine_pullback','source':[['1',0,2],['-1',3,0],['3',1,0],[str(-Fraction(k)),0,0]],'map':[['2','1','1'],['1','0','1']],'target':target})
        jobs.append({'kind':'tropical','terms':[[i,j,c,str(i*i+i*j+j*j)] for c,i,j in target]})
        jobs.append({'kind':'cad','variables':['x','y'],'polynomials':[[['1',0,2],['-1',3,0],['3',1,0],[str(-Fraction(k)),0,0]]], 'formula':{'op':'=','poly':0},'root_polynomial':0})
    # An explicit finite patchworking parameter, with its uniform sign bounds.
    t=Fraction(1,16)
    terms=[[i,j,str((-1 if (i,j)==(1,1) else 1)*t**(i*i+i*j+j*j)),str(i*i+i*j+j*j)] for i in range(4) for j in range(4-i)]
    jobs.append({'kind':'tropical','terms':terms})
    jobs.append({'kind':'univariate','f':['4','1024','-3584','257']})
    jobs.append({'kind':'univariate','f':['-4608','253']})
    # Multiplication by t^3 clears all denominators in the rational family.
    def poly(*terms): return {'op':'poly','terms':list(terms)}
    def add(*args): return {'op':'add','args':list(args)}
    def mul(*args): return {'op':'mul','args':list(args)}
    def power(base,n): return {'op':'pow','base':base,'exponent':n}
    def con(c): return poly([str(c),0,0,0])
    tv,sv,dv=poly(['1',1,0,0]),poly(['1',0,1,0]),poly(['1',0,0,1])
    uv=mul(con('1/2'),add(sv,dv))
    vv=mul(con('1/2'),add(sv,mul(con(-1),dv)))
    left=mul(con(4),add(mul(power(tv,3),add(con(1),power(uv,3),power(vv,3))),mul(tv,add(uv,vv,power(uv,2),power(vv,2),mul(power(uv,2),vv),mul(uv,power(vv,2)))),mul(con(-1),uv,vv)))
    rt=add(mul(tv,add(con(1),power(tv,2)),power(sv,3)),mul(add(mul(con(2),tv),con(-1)),power(sv,2)),mul(con(4),tv,sv),mul(con(4),power(tv,3)))
    lt=add(mul(tv,add(con(1),mul(con(-3),power(tv,2))),sv),mul(con(-1),add(con(1),mul(con(2),tv))))
    jobs.append({'kind':'polynomial_identity','variables':['t','s','d'],'left':left,'right':add(rt,mul(con(-1),lt,power(dv,2)))})
    bounds=[[['1',1]],[['1',0],['-16',1]],[['1',0],['-7',1],['-5',3]],[['1',0],['-3',2]],[['1',0],['1',1],['-1',2]],[['1',0],['-6',1],['-3',3]]]
    jobs.append({'kind':'cad','variables':['t'],'polynomials':bounds,'formula':{'op':'implies','args':[{'op':'and','args':[{'op':'>','poly':0},{'op':'>=','poly':1}]},{'op':'and','args':[{'op':'>','poly':i} for i in range(2,6)]}]},'quantifiers':[{'var':'t','kind':'forall'}]})
    write(data/'world3.input.json',jobs)


if __name__ == '__main__':
    main()
