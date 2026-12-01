#!/usr/bin/env python3
"""Deterministic W1-W3 inputs. World 4 is deliberately absent."""
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path
import json
import sys
from exact import dot, inverse


def affine(id='raw',sx=F(1),sy=F(1),tx=F(0),ty=F(0)):
    return {'id':id,'kind':'affine','matrix':[[str(sx),'0'],['0',str(sy)]],'offset':[str(tx),str(ty)]}


def base(id,world,title):
    return {'schema':'q75.instance.v1','id':id,'world':world,'title':title,
            'points':[],'lines':[],'predicates':[],'charts':[affine()],
            'required_laws':[],'structures':[],'regions':[],'programs':[],
            'grid_resolutions':[1,2,3,8,32,128,1024,4096]}


def point(id,xy):
    return {'id':id,'xy':list(map(str,xy))}


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def join(a,b):
    return cross(tuple(a)+(F(1),),tuple(b)+(F(1),))


def meet(a,b):
    h=cross(a,b)
    if not h[2]:
        raise ValueError('construction has an intersection at infinity')
    return (h[0]/h[2],h[1]/h[2])


def incidence_predicates(scene):
    pairs=[]
    for p in scene['points']:
        xy=list(map(F,p['xy']))
        for l in scene['lines']:
            value=dot(list(map(F,l['abc'])),xy+[F(1)])
            if value==0:
                pairs.append([p['id'],l['id']])
            else:
                scene['predicates'].append({'id':p['id']+'_'+l['id'],'kind':'line_side','point':p['id'],'line':l['id'],'sign':1 if value>0 else -1})
    scene['structures'].insert(0,{'kind':'incidences','pairs':pairs})


def polygon(id,world,title,coords,edges,with_orientation=True):
    s=base(id,world,title)
    s['points']=[point(key,xy) for key,xy in coords.items()]
    s['lines']=[{'id':'f'+str(i),'abc':list(map(str,join(coords[a],coords[b])))} for i,(a,b) in enumerate(edges)]
    incidence_predicates(s)
    if with_orientation:
        for j,ids in enumerate(combinations(coords,3)):
            a,b,c=(coords[key] for key in ids)
            det=dot(join(a,b),list(c)+[F(1)])
            if det:
                s['predicates'].append({'id':'o'+str(j),'kind':'orientation','points':list(ids),'sign':1 if det>0 else -1})
    s['predicates'].append({'id':'targets','kind':'d2','sites':list(coords)})
    return s


def boolean_hull(thin):
    width=F(1);height=F(1,thin);y0=F(0) if thin==1 else F(1,2)
    coords={'v00':(F(0),y0),'v10':(width,y0),'v11':(width,y0+height),'v01':(F(0),y0+height)}
    s=polygon('boolean_square' if thin==1 else 'boolean_sliver_'+str(thin),'W1','Boolean exposed faces · '+('unit square' if thin==1 else 'height 1/'+str(thin)),coords,[('v00','v10'),('v10','v11'),('v11','v01'),('v01','v00')])
    s['required_laws']=['incidence','convexity','face_lattice','affine_combination']
    s['structures'].append({'kind':'boolean_hull','points':list(coords),'bits':[[0,0],[1,0],[1,1],[0,1]],'origin':['0',str(y0)],'basis':[['1','0'],['0',str(height)]],'primitive_faces':['f1','f2']})
    s['charts'].append(affine('affine_normalize',sy=1/height,ty=-y0/height))
    s['charts'].append({'id':'illegal_log','kind':'log_x','base':'2','exponent_min':-20,'exponent_max':0})
    s['charts'].append({'id':'projective_changes_mixtures','kind':'projective','matrix':[['1','0','0'],['0','1','0'],['1','0','1']]})
    s['regions']=[{'id':'raw_rectangle','halfplanes':[{'a':['-1','0'],'b':'0'},{'a':['1','0'],'b':'1'},{'a':['0','-1'],'b':str(-y0)},{'a':['0','1'],'b':str(y0+height)}]},
                  {'id':'normalized_rectangle','halfplanes':[]}]
    s['notes']='Primitive Boolean rows are bound affinely to vertices. Face incidence is structural; positive nonincidence, orientations and target discrimination have typed noise margins. Projective charts are forbidden when native affine combinations are required.'
    return s


def incidence_configuration(name,thin):
    if name=='pappus':
        coords={'A':(F(0),F(0)),'B':(F(1),F(0)),'C':(F(3),F(0)),
                'a':(F(0),F(1)),'b':(F(2),F(1)),'c':(F(6),F(1))}
        pairs=[('A','b'),('a','B'),('A','c'),('a','C'),('B','c'),('b','C')]
        for name_,u,v in [('X',0,1),('Y',2,3),('Z',4,5)]:
            coords[name_]=meet(join(*(coords[k] for k in pairs[u])),join(*(coords[k] for k in pairs[v])))
        line_pairs=[('A','B'),('a','b')]+pairs+[('X','Y')]
    else:
        coords={'O':(F(0),F(0)),'A':(F(1),F(0)),'B':(F(0),F(1)),'C':(F(1),F(2)),
                'a':(F(2),F(0)),'b':(F(0),F(3)),'c':(F(4),F(8))}
        sides=[('A','B'),('a','b'),('B','C'),('b','c'),('A','C'),('a','c')]
        for name_,u,v in [('X',0,1),('Y',2,3),('Z',4,5)]:
            coords[name_]=meet(join(*(coords[k] for k in sides[u])),join(*(coords[k] for k in sides[v])))
        line_pairs=[('O','A'),('O','B'),('O','C')]+sides+[('X','Y')]
    lo=[min(p[j] for p in coords.values()) for j in range(2)]
    span=[max(p[j] for p in coords.values())-lo[j] for j in range(2)]
    coords={k:((v[0]-lo[0])/span[0],(v[1]-lo[1])/span[1]/thin) for k,v in coords.items()}
    s=base(name+'_'+str(thin),'W1',name.capitalize()+' incidence · vertical scale 1/'+str(thin))
    s['points']=[point(k,v) for k,v in coords.items()]
    s['lines']=[{'id':'L'+str(i),'abc':list(map(str,join(coords[a],coords[b])))} for i,(a,b) in enumerate(line_pairs)]
    incidence_predicates(s)
    s['required_laws']=['incidence','collinearity']
    s['charts'] += [affine('affine_normalize',sy=F(thin)),
                    {'id':'projective','kind':'projective','matrix':[['1','0','0'],['0',str(thin),'0'],['1','0','1']]},
                    {'id':'horizon','kind':'projective','matrix':[['1','0','0'],['0','1','0'],['-1','0','1']]}]
    s['notes']='Every point-line pair is classified by exact substitution. The n_3 incidence equations are structural. The reported nonincidence radius lets each point move with the supporting lines fixed; arbitrary independent noise on true incidences has radius zero.'
    return s


def projective_square(thin):
    t=F(1,thin)
    coords={'a':(F(0),F(0)),'b':(t,F(0)),'c':(t,t),'d':(F(0),F(1))}
    s=polygon('projective_square_'+str(thin),'W1','Projective face lattice · compressed trapezoid',coords,[('a','b'),('b','c'),('c','d'),('d','a')])
    s['required_laws']=['incidence','face_lattice','convexity']
    H=[[t,F(0),F(0)],[F(0),t,F(0)],[1-t,F(0),t]]
    s['charts'].append({'id':'projective_restore','kind':'projective','matrix':[list(map(str,row)) for row in inverse(H)]})
    s['charts'].append(affine('affine_horizontal',sx=1/t))
    s['notes']='Positive-chart projective transport preserves segment incidence and the face lattice. It does not preserve barycentric coefficients; affine_combination is deliberately not a required law in this system.'
    return s


def grid(k):
    s=base('grid_'+str(k),'W2',str(k)+' × '+str(k)+' optimal D2 packing')
    s['points']=[point('p'+str(i)+'_'+str(j),(F(i,k-1),F(j,k-1))) for i in range(k) for j in range(k)]
    s['predicates']=[{'id':'targets','kind':'d2','sites':[p['id'] for p in s['points']]}]
    s['required_laws']=['euclidean_similarity']
    s['charts'].append(affine('centered_half',sx=F(1,2),sy=F(1,2),tx=F(1,4),ty=F(1,4)))
    s['programs']=[{'id':'packing_step','A':[[str(k-1),'0'],['-1','0'],['-1/2','1'],['0','-1']], 'b':['1','0','0','0'],'c':['0','1']}]
    s['notes']='Theorem: for N targets in the unit square, Euclidean nearest-site selection under L∞ pointer noise has exact optimal radius 1/(2(ceil(sqrt(N))-1)). This grid attains it; the LP independently certifies its spacing subfamily.'
    return s


def chain(n):
    s=base('chain_'+str(n),'W2','Affine midpoint chain · '+str(n)+' halvings')
    s['points']=[point('o',(F(0),F(1,2)))]+[point('p'+str(i),(F(1,2**i),F(1,2))) for i in range(n+1)]
    s['structures']=[{'kind':'affine_chain','origin':'o','points':['p'+str(i) for i in range(n+1)],'ratio':'1/2'}]
    s['predicates']=[{'id':'targets','kind':'d2','sites':[p['id'] for p in s['points']]}]
    ordered=['o']+['p'+str(i) for i in reversed(range(n+1))]
    s['predicates'] += [{'id':a+'_'+b,'kind':'order','left':a,'right':b,'axis':0} for a,b in zip(ordered,ordered[1:])]
    s['required_laws']=['affine_combination','order_x']
    s['charts'] += [affine('centered_half',sx=F(1,2),sy=F(1,2),tx=F(1,4),ty=F(1,4)),affine('forbidden_scale',sx=F(2)),
                    {'id':'log_destroys_midpoints','kind':'log_x','base':'2','exponent_min':-n,'exponent_max':0}]
    s['programs']=[{'id':'affine_span','A':[['-1','0','0'],['1','1','0'],['0','-1','0'],['0',str(-F(1,2**(n+1))),'1'],['0','0','-1']], 'b':['0','1','0','0','0'],'c':['0','0','1']}]
    s['grid_resolutions']=sorted(set([1,2,8,2**(n-1)-1,2**(n-1),3*2**(n-2),2**n,2**n+1]))
    s['notes']='Every permitted affine realization retains the midpoint equations. The global optimum is 2^(-n-1), proved over all two-dimensional affine orientations. A different chart law or multiple target panes is necessary above this threshold. The midpoint equations themselves are not positive-radius predicates under independent coordinate noise.'
    return s


def nested_triangles(n):
    s=base('nested_triangles_'+str(n),'W2','Planar nested triangles · prescribed half-scale')
    center=(F(1,2),F(1,3));outer=[(F(0),F(0)),(F(1),F(0)),(F(1,2),F(1))]
    s['points']=[point('o',center)];rings=[]
    for level in range(n+1):
        ids=[]
        for j,p in enumerate(outer):
            key='v'+str(level)+'_'+str(j);ids.append(key)
            s['points'].append(point(key,tuple(center[k]+(p[k]-center[k])/2**level for k in range(2))))
        rings.append([(ids[i],ids[(i+1)%3]) for i in range(3)])
        s['predicates'].append({'id':'triangle_'+str(level),'kind':'orientation','points':ids,'sign':1})
    for j in range(3):
        s['structures'].append({'kind':'affine_chain','origin':'o','points':['v'+str(level)+'_'+str(j) for level in range(n+1)],'ratio':'1/2'})
    for i,j in combinations(range(n+1),2):
        for u,e in enumerate(rings[i]):
            for v,f in enumerate(rings[j]):
                s['predicates'].append({'id':'clear_'+str(i)+'_'+str(j)+'_'+str(u)+'_'+str(v),'kind':'edge_edge','edges':[list(e),list(f)]})
    s['required_laws']=['affine_combination','orientation']
    s['charts'].append(affine('forbidden_global_zoom',sx=F(2),sy=F(2),tx=-F(1,2),ty=-F(1,3)))
    s['notes']='This is a planar straight-line family with prescribed affine contractions. All disjoint triangle-edge pairs have exact clearance certificates; exponential contraction follows from the added equations, not from the abstract planar graph alone.'
    return s


def roots(denominator=None):
    a=F(1,2) if denominator else F(49,100)
    b=a+F(1,denominator) if denominator else F(51,100)
    gap=b-a
    s=base('roots_'+str(denominator) if denominator else 'roots_phase','W3','Two real roots · gap '+str(gap))
    s['points']=[point('r1',(a,F(1,2))),point('r2',(b,F(1,2)))]
    s['structures']=[{'kind':'polynomial_roots','points':['r1','r2'],'coefficients':[str(a*b),str(-a-b),'1']}]
    s['predicates']=[{'id':'root_order','kind':'order','left':'r1','right':'r2','axis':0},{'id':'root_targets','kind':'d2','sites':['r1','r2']}]
    s['required_laws']=['root_order']
    s['charts'].append(affine('root_zoom',sx=1/gap,tx=-a/gap))
    s['regions']=[{'id':'root_strip','halfplanes':[{'a':['-1','0'],'b':str(-a)},{'a':['1','0'],'b':str(b)}]}]
    s['programs']=[{'id':'two_root_chart','A':[['-1','0','0'],['0','1','0'],['1','-1','2'],['0','0','-1']], 'b':['0','1','0','0'],'c':['0','0','1']}]
    s['grid_resolutions']=sorted(set([1,2,3,8,32,128,1024,4096,denominator//2 if denominator else 25,denominator if denominator else 50]))
    s['notes']='The polynomial is bound exactly to the two distinct displayed roots. The zoom transports root order and interval topology. The certificate concerns root coordinates; arbitrary coefficient noise has a different discriminant threshold.'
    return s


def powers(base_number,span,step):
    s=base('powers_'+('two' if base_number==2 else 'ten')+'_'+str(span),'W3','Geometric scales · base '+str(base_number))
    exponents=list(range(-span,1,step));names=['p'+str(i) for i in range(len(exponents))]
    s['points']=[point(key,(F(base_number)**e,F(1,2))) for key,e in zip(names,exponents)]
    s['structures']=[{'kind':'geometric_sequence','points':names,'base':str(base_number),'exponents':exponents}]
    s['predicates']=[{'id':'order_'+str(i),'kind':'order','left':a,'right':b,'axis':0} for i,(a,b) in enumerate(zip(names,names[1:]))]
    s['predicates'].append({'id':'targets','kind':'d2','sites':names})
    s['required_laws']=['order_x']
    s['charts'].append({'id':'logarithmic','kind':'log_x','base':str(base_number),'exponent_min':-span,'exponent_max':0})
    s['programs']=[{'id':'ordered_row_spacing','A':[[str(len(names)-1),'0'],['-1','0'],['-1/2','1'],['0','-1']], 'b':['1','0','0','0'],'c':['0','1']}]
    s['grid_resolutions']=[1,2,3,8,32,128,1024,65536,1000000]
    s['notes']='All source x values are verified integral powers of the rational base, so logarithmic output is exact rational. Products correspond to sums after the disclosed offset/scale; barycentric mixtures and metric ratios are changed.'
    return s


def make_all():
    return [boolean_hull(1),boolean_hull(1024),incidence_configuration('pappus',1),incidence_configuration('pappus',128),incidence_configuration('desargues',64),projective_square(128),grid(3),grid(5),chain(4),chain(10),nested_triangles(3),roots(64),roots(4096),roots(),powers(2,16,2),powers(10,6,1)]


def main():
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'instances'
    out.mkdir(parents=True,exist_ok=True)
    for s in make_all():
        (out/(s['id']+'.json')).write_text(json.dumps(s,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'status':'ok','systems':len(make_all()),'worlds':['W1','W2','W3']}))


if __name__=='__main__':
    main()
