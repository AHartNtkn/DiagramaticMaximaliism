"""Training claims and negative controls. Discovery never imports this file."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path

def add(*xs): return ['add',*xs]
def mul(*xs): return ['mul',*xs]
def power(x,p): return ['pow',x,p]
def sub(x,y): return add(x,mul(-1,y))
def real(left,right,variables=None):
    return {'kind':'real','variables':variables or {'a':'nonnegative','b':'nonnegative'},'hypotheses':[],
            'conclusion':{'rel':'ge','left':left,'right':right}}
def count(left,right,variables):
    return {'kind':'count','variables':variables,'conclusion':{'rel':'eq','left':left,'right':right}}
def profile(h,tiles,coefficients=(1,1),initial=(1,1),checkerboard=False):
    board={'height':h,'length':'n','tiles':tiles}
    if checkerboard: board['coloring']='checkerboard'
    return {'kind':'tiling_recurrence','variables':{'n':'nonnegative_integer'},'board':board,
            'conclusion':{'coefficients':list(coefficients),'initial':list(initial)}}
def linear(A,b,goal):
    return {'kind':'linear','A':A,'b':b,'conclusion':{'rel':goal}}

def training_items():
    items=[]
    def put(ident,family,title,claim,expected='proved'):
        items.append({'id':ident,'family':family,'title':title,'claim':claim,'expected':expected})
    two={'a':'nonnegative','b':'nonnegative'}
    mean=mul('1/2',add('a','b'))
    put('A01','A','Arithmetic–geometric mean',real(mean,power(mul('a','b'),'1/2')))
    put('A02','A','Root mean square versus arithmetic mean',real(power(mul('1/2',add(power('a',2),power('b',2))),'1/2'),mean))
    for ident,w,title in [('A03','w','Weighted root mean square: variable weight'),('A04','1/5','Weighted root mean square: one fifth'),('A05','3/4','Weighted root mean square: three quarters')]:
        variables=dict(two)
        if w=='w': variables['w']=['interval',0,1]
        L=power(add(mul(w,power('a',2)),mul(sub(1,w),power('b',2))),'1/2')
        R=add(mul(w,'a'),mul(sub(1,w),'b'))
        put(ident,'A',title,real(L,R,variables))
    for i,p in enumerate([Fraction(2),Fraction(3,2),Fraction(4,3),Fraction(5,3),Fraction(7,3)],6):
        q=p/(p-1)
        put('A%02d'%i,'A','Conjugate powers p='+str(p)+', q='+str(q),
            real(add(mul(str(1/p),power('a',str(p))),mul(str(1/q),power('b',str(q)))),mul('a','b')))
    for i,w in enumerate([Fraction(1,3),Fraction(2,5)],11):
        put('A%02d'%i,'A','Weighted arithmetic–geometric mean, weight '+str(w),
            real(add(mul(str(w),'a'),mul(str(1-w),'b')),mul(power('a',str(w)),power('b',str(1-w)))))
    for i,d in [(13,2),(14,3)]:
        xs=['x'+str(j) for j in range(d)]; ys=['y'+str(j) for j in range(d)]
        put('A%02d'%i,'A','Cauchy–Schwarz in dimension '+str(d),
            real(mul(add(*(power(x,2) for x in xs)),add(*(power(y,2) for y in ys))),
                 power(add(*(mul(x,y) for x,y in zip(xs,ys))),2),{v:'real' for v in xs+ys}))
    put('A15','A','Symmetric quadratic in three variables',real(add(power('a',2),power('b',2),power('c',2)),
         add(mul('a','b'),mul('b','c'),mul('c','a')),{'a':'nonnegative','b':'nonnegative','c':'nonnegative'}))
    put('A16','A','Asymmetric quadratic in three variables',real(add(mul(2,power('a',2)),mul(3,power('b',2)),mul(4,power('c',2))),
         add(mul(2,'a','b'),mul(2,'b','c')),{'a':'nonnegative','b':'nonnegative','c':'nonnegative'}))
    put('A17','A','Quartic product comparison',real(power(add(power('a',2),power('b',2)),2),mul(4,power('a',2),power('b',2))))
    for item in list(items):
        c=deepcopy(item['claim']); c['conclusion']['left'],c['conclusion']['right']=c['conclusion']['right'],c['conclusion']['left']
        put(item['id']+'F','A',item['title']+' — reversed false claim',c,'counterexample')
    put('B01','B','Successive odd rows form a square',count(['sum','k',1,'n',add(mul(2,'k'),-1)],power('n',2),{'n':'positive_integer'}))
    put('B02','B','Two triangular arrays form a rectangle',count(mul(2,['sum','k',1,'n','k']),mul('n',add('n',1)),{'n':'positive_integer'}))
    put('B03','B','Square of two lengths',count(power(add('a','b'),2),add(power('a',2),mul(2,'a','b'),power('b',2)),{'a':'nonnegative_real','b':'nonnegative_real'}))
    put('B04','B','Square of three lengths',count(power(add('a','b','c'),2),add(power('a',2),power('b',2),power('c',2),mul(2,'a','b'),mul(2,'a','c'),mul(2,'b','c')),{'a':'nonnegative_real','b':'nonnegative_real','c':'nonnegative_real'}))
    put('B05','B','One-row monomino–domino recurrence',profile(1,[[[0,0]],[[0,0],[1,0]]]))
    put('B06','B','Two-row checkerboard domino recurrence',profile(2,[[[0,0],[1,0]],[[0,0],[0,1]]],checkerboard=True))
    put('B07','B','Scaled border with an empty size-zero case',count(['sum','k',1,'n',add(mul(12,'k'),-6)],mul(6,power('n',2)),{'n':'nonnegative_integer'}))
    for ident in ['B01','B03']:
        item=next(x for x in items if x['id']==ident); c=deepcopy(item['claim'])
        c['conclusion']['right']=add(c['conclusion']['right'],1)
        put(ident+'F','B',item['title']+' — one extra unit',c,'counterexample')
    c=profile(1,[[[0,0]],[[0,0],[1,0]]],coefficients=(1,2)); put('B05F','B','False recurrence coefficient',c,'counterexample')
    c=profile(2,[[[0,0],[1,0]],[[0,0],[0,1]]],initial=(1,2),checkerboard=True); put('B06F','B','False checkerboard initial count',c,'counterexample')
    A=[[int(bool(i&j)) for j in range(1,8)] for i in range(1,8)]
    put('C01','C','XOR: no nonnegative Venn-region measure',linear(A,[1,1,2,1,2,2,2],'infeasible'))
    put('C02','C','Copied bit: a nonnegative Venn measure exists',linear(A,[1]*7,'feasible'))
    put('C03','C','Independent bits: a nonnegative Venn measure exists',linear(A,[i.bit_count() for i in range(1,8)],'feasible'))
    put('C04','C','Planar cone: constructive membership',linear([[1,0,1],[0,1,1]],[2,3],'feasible'))
    put('C05','C','Planar cone: separating normal',linear([[1,0,1],[0,1,1]],[-1,2],'infeasible'))
    for ident,removed,title in [('C06',set(),'Full checkerboard: nonnegative domino cover'),('C07',{(0,0),(3,3)},'Two same-color corners removed: no nonnegative domino cover')]:
        cells=[(x,y) for y in range(4) for x in range(4) if (x,y) not in removed]
        placements=[]
        for x,y in cells:
            for q in [(x+1,y),(x,y+1)]:
                if q in cells: placements.append({(x,y),q})
        incidence=[[int(cell in d) for d in placements] for cell in cells]
        put(ident,'C',title,linear(incidence,[1]*len(cells),'infeasible' if removed else 'feasible'))
    put('C08','C','Four singleton exposed faces in the plane',{'kind':'exposed_faces','table':[[i==j for j in range(4)] for i in range(4)],'dimension':2,'conclusion':{'rel':'feasible'}})
    put('C09','C','Four complementary faces force dimension at least three',{'kind':'exposed_faces','table':[[i!=j for j in range(4)] for i in range(4)],'dimension':2,'conclusion':{'rel':'infeasible'}})
    put('C10','C','Repeated rows and improper exposed faces',{'kind':'exposed_faces','table':[[True,False,True,False],[True,False,True,False],[False,True,True,False]],'dimension':2,'conclusion':{'rel':'feasible'}})
    for ident in ['C01','C02','C08','C09']:
        item=next(x for x in items if x['id']==ident); c=deepcopy(item['claim'])
        c['conclusion']['rel']='feasible' if c['conclusion']['rel']=='infeasible' else 'infeasible'
        put(ident+'F','C',item['title']+' — false existence assertion',c,'counterexample')
    put('X01','X','A true cubic identity outside the rectangle proof grammar',count(power('a',3),mul('a','a','a'),{'a':'nonnegative_real'}),'no_proof_in_grammar')
    return items

def main():
    path=Path(__file__).resolve().parent/'claims'/'training.json'
    path.parent.mkdir(exist_ok=True)
    items=training_items(); path.write_text(json.dumps({'schema':'q62.training.v1','items':items},indent=2)+'\n')
    print(json.dumps({'training_claims':len(items),'path':str(path)}))

if __name__=='__main__': main()
