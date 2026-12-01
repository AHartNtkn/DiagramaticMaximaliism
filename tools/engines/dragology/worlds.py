#!/usr/bin/env python3
"""Domain adapters for the three pre-freeze Q69 benchmark worlds.

No analyzer dispatch depends on these identifiers. Render records, transitions,
and analytic descriptors are the sole interface to the frozen generic engine.
"""
import argparse
import copy
import itertools
import json
from fractions import Fraction
from pathlib import Path


def q(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else str(x)


def mark(x, y, text='', kind='point', w=12, h=12, **extra):
    return dict(x=q(x), y=q(y), w=q(w), h=q(h), text=str(text), kind=kind, **extra)


def line(x, y, xx, yy, **extra):
    return mark(x, y, kind='line', w=1, h=1, x2=q(xx), y2=q(yy), **extra)


def base_finite(name, world, models, handles):
    states = list(models)
    return dict(version=1, kind='finite', id=name, world=str(world),
                states=states, initial=states[0], handles=handles,
                models=models, labels={s:s for s in states}, transitions=[],
                layouts=[], normalization={'coordinate_bound':'1000',
                    'candidate_family':'exactly the listed layouts; no unrestricted rescaling'})


def edge(d, a, h, b):
    e = dict(source=a, handle=h, target=b)
    if e not in d['transitions']:
        d['transitions'].append(e)


def add_self(d):
    for s in d['states']:
        for h in d['handles']:
            edge(d,s,h,s)


def perm_id(p):
    return ''.join(map(str,p))


def cycles(p):
    unseen=set(range(1,len(p)+1)); out=[]
    while unseen:
        a=min(unseen); c=[]
        while a in unseen:
            c.append(a); unseen.remove(a); a=p[a-1]
        out.append(c)
    return out


def permutation_render(p, family, generator='adjacent'):
    n=len(p); r={}
    pos={v:i for i,v in enumerate(p)}
    if family=='two_line':
        for i,v in enumerate(p):
            r['top'+str(i+1)]=mark(100+100*i,80,i+1,'rect',42,34)
            r['m'+str(v)]=mark(100+100*i,190,v,'rect',42,34)
            r['h'+str(v)]=mark(100+100*i,190,'','point',10,10)
    elif family=='matrix':
        for i in range(n+1):
            r['gridv'+str(i)]=line(60+80*i,40,60+80*i,40+60*n)
            r['gridh'+str(i)]=line(60,40+60*i,60+80*n,40+60*i)
        for i,v in enumerate(p):
            r['m'+str(v)]=mark(100+80*i,70+60*(v-1),v,'rect',25,25)
            r['h'+str(v)]=mark(100+80*i,70+60*(v-1),'','point',10,10)
        r['diag0']=mark(100,70,'','point',0,0)
        r['diag1']=mark(100+80*(n-1),70+60*(n-1),'','point',0,0)
    elif family=='wiring':
        for v in range(1,n+1):
            x=100+100*(v-1); xx=100+100*pos[v]
            r['wire'+str(v)]=line(x,65,xx,235)
            r['top'+str(v)]=mark(x,45,v,'text',30,24)
            r['m'+str(v)]=mark(xx,235,v,'rect',36,30)
            r['h'+str(v)]=mark(xx,235,'','point',10,10)
    elif family=='cycles':
        offsets={1:[(0,0)],2:[(-42,0),(42,0)],
                 3:[(0,-50),(50,35),(-50,35)],
                 4:[(-42,-42),(42,-42),(42,42),(-42,42)]}
        for j,c in enumerate(cycles(p)):
            cx=100+170*j; cy=165
            ps=[(cx+x,cy+y) for x,y in offsets[len(c)]]
            for k,v in enumerate(c):
                x,y=ps[k]; xx,yy=ps[(k+1)%len(c)]
                r['edge'+str(v)]=line(x,y,xx,yy)
                r['m'+str(v)]=mark(x,y,v,'rect',32,28)
                r['h'+str(v)]=mark(x,y,'','point',10,10)
    elif family=='permutohedron':
        def projection(a):
            # Coordinates belong to token identities: token j receives its
            # current position a^{-1}(j). Adjacent-position swaps exchange
            # consecutive coordinate values, hence traverse permutohedron edges.
            v=[a.index(j)+1 for j in range(1,n+1)]
            if n==3: return (260+40*(v[0]-v[1]),170+25*(v[0]+v[1]-2*v[2]))
            return (260+40*(v[0]-v[1]),170+40*(v[2]-v[3]))
        allp=list(itertools.permutations(range(1,n+1)))
        swaps=[(i,i+1) for i in range(n-1)] if generator=='adjacent' else [(0,j) for j in range(1,n)]
        for a in allp:
            x,y=projection(a)
            r['vertex'+perm_id(a)]=mark(x,y,'','point',4,4)
            for i,j in swaps:
                b=list(a);b[i],b[j]=b[j],b[i]; b=tuple(b)
                if a<b:
                    xx,yy=projection(b)
                    r['edge'+perm_id(a)+'_'+perm_id(b)]=line(x,y,xx,yy)
        x,y=projection(p)
        for v in range(1,n+1):
            r['m'+str(v)]=mark(x+12*(v-1),y,v,'point',16,16)
            r['h'+str(v)]=mark(x+12*(v-1),y,'','point',8,8)
        r['summary']=mark(270,15,perm_id(p),'text',90,24)
    else:
        raise ValueError(family)
    return r


def disambiguated(base, ids, handles, spacing):
    renders=copy.deepcopy(base)
    for rank,s in enumerate(ids):
        for h in handles:
            # The main glyph keeps its mathematical position. The same tagged
            # drag anchor is relocated to a disclosed state-indexed rail.
            renders[s][h]['y']=q(360+spacing*rank)
            renders[s][h]['w']=renders[s][h]['h']='10'
    return renders


def permutations_world(n, generator):
    ps=list(itertools.permutations(range(1,n+1)))
    models={perm_id(p):list(p) for p in ps}
    handles=['h'+str(i) for i in range(1,n+1)]
    d=base_finite(f'permutation_S{n}_{generator}',1,models,handles)
    swaps=[(i,i+1) for i in range(n-1)] if generator=='adjacent' else [(0,j) for j in range(1,n)]
    add_self(d)
    for s,p in models.items():
        for i,j in swaps:
            a=p.copy();a[i],a[j]=a[j],a[i]
            for h in handles: edge(d,s,h,perm_id(a))
    for family in ('two_line','matrix','cycles','wiring','permutohedron'):
        renders={s:permutation_render(p,family,generator) for s,p in models.items()}
        contract={}
        if family=='wiring':
            contract={'native_contract':dict(type='boundary_matching',
                lines=['wire'+str(i) for i in range(1,n+1)],
                left=[[q(100+100*i),'65'] for i in range(n)],
                right=[[q(100+100*i),'235'] for i in range(n)])}
        d['layouts'].append(dict(id=family,renders=renders,**contract))
        for spacing in (2,6):
            d['layouts'].append(dict(id=f'{family}_rail_{spacing}',
                renders=disambiguated(renders,d['states'],handles,spacing),**copy.deepcopy(contract)))
    d['views']=[dict(id='permutation',values=models),
                dict(id='cycles',values={s:cycles(p) for s,p in models.items()}),
                dict(id='parity',values={s:sum(p[i]>p[j] for i in range(n) for j in range(i+1,n))%2 for s,p in models.items()})]
    d['lift_queries']=[dict(view='parity',value=0),dict(view='parity',value=2)]
    d['reader']=dict(answers={s:p==list(range(1,n+1)) for s,p in models.items()},
        sequential=[dict(kind='x',record='m'+str(i)) for i in range(1,n+1)]+[dict(kind='text',record='summary')],
        spatial=[dict(kind='collinear',records=['diag0','diag1']+['m'+str(i) for i in range(1,n+1)]),
                 dict(kind='any_crossing',records=['wire'+str(i) for i in range(1,n+1)])])
    d['native_profile']={
        'subject':'bijections of an explicitly ordered n-element set',
        'wiring':'Perfect boundary matching with gluing/path tracing modulo subdivision: bijection, composition associativity, unit, inverse are ambient (PROOFS.md §9).',
        'matrix':'One mark in every row and every column is a declared well-formedness restriction. Raw independent cells would require external enforcement.',
        'cycles':'Directed cycles partitioning all labels enforce bijectivity; composition is not a primitive of this display.',
        'rails':'Added drag coordinates are arbitrary layout data; their spacing proves no new mathematical law.',
        'spatial_warrant':'No proper crossing in endpoint wires iff identity permutation; all matrix marks lie on fixed diagonal iff identity (PROOFS.md).'}
    return d


def evaluate_word(w,n=3):
    p=list(range(1,n+1))
    for i in w: p[i],p[i+1]=p[i+1],p[i]
    return p


def history_world():
    models={'empty':[], 'backtrack':[0,0], 'one':[0], 'one_extended':[0,0,0],
            'braid_left':[0,1,0], 'braid_right':[1,0,1]}
    d=base_finite('permutation_histories',1,models,['h'])
    # This particular gesture selects one of the explicitly declared histories.
    for a,b in itertools.product(d['states'],repeat=2): edge(d,a,'h',b)
    endpoints={s:evaluate_word(w) for s,w in models.items()}
    base={}
    for s,p in endpoints.items():
        r=permutation_render(p,'wiring')
        for k in list(r):
            if k.startswith('h'): del r[k]
        r['h']=mark(100+100*p.index(1),235,'','point',10,10)
        base[s]=r
    d['layouts'].append(dict(id='evaluated_endpoint',renders=base))
    for gap in (10,30):
        d['layouts'].append(dict(id=f'history_sheet_{gap}',
            renders=disambiguated(base,d['states'],['h'],gap)))
    # Actual history view: each stage traces the token's current position.
    traced={}
    for rank,(s,w) in enumerate(models.items()):
        r={};p=[1,2,3]
        for j,i in enumerate(w):
            a=p.copy();p[i],p[i+1]=p[i+1],p[i]
            for token in (1,2,3):
                r[f'track{j}_{token}']=line(90+90*a.index(token),60+55*j,90+90*p.index(token),60+55*(j+1))
        r['history_label']=mark(280,20,'e' if not w else ' '.join('s'+str(i+1) for i in w),'text',220,24)
        r['h']=mark(420,60+40*rank,'','point',12,12)
        traced[s]=r
    d['layouts'].append(dict(id='retained_history',renders=traced))
    d['law_pairs']=[dict(id='involution',left='empty',right='backtrack'),
                    dict(id='cancel_suffix',left='one',right='one_extended'),
                    dict(id='braid',left='braid_left',right='braid_right')]
    d['views']=[dict(id='evaluated_permutation',values=endpoints),dict(id='retained_word',values=models)]
    d['lift_queries']=[dict(view='evaluated_permutation',value=[1,2,3]),
                       dict(view='evaluated_permutation',value=[2,3,1])]
    d['native_profile']={'endpoint':'Evaluation erases history by the quotient map; it cannot recover which history was selected.',
        'history':'Literal word concatenation, with local cancellation/braid moves; equality of evaluations is not literal word identity.',
        'incompatibility':'Rendering through evaluation forces identical anchors on each evaluation fibre (PROOFS.md §9).'}
    return d


def term_text(t):
    if isinstance(t,str): return t
    return '('+term_text(t[1])+t[0]+term_text(t[2])+')'


def leaves(t):
    return 1 if isinstance(t,str) else leaves(t[1])+leaves(t[2])


def tree_records(t,prefix,xmin,xmax,y=110,dy=65):
    r={}
    def visit(node,path,lo,hi,yy):
        x=(lo+hi)/2; key=prefix+'node'+path
        r[key]=mark(x,yy,node if isinstance(node,str) else node[0],'rect',28,25)
        if not isinstance(node,str):
            a,b=node[1],node[2]; mid=lo+(hi-lo)*Fraction(leaves(a),leaves(a)+leaves(b))
            lx,ly=visit(a,path+'0',lo,mid,yy+dy)
            rx,ry=visit(b,path+'1',mid,hi,yy+dy)
            r[prefix+'edge'+path+'0']=line(x,yy,lx,ly)
            r[prefix+'edge'+path+'1']=line(x,yy,rx,ry)
        return x,yy
    visit(t,'',Fraction(xmin),Fraction(xmax),Fraction(y))
    return r


def expression_world():
    models={
        'sum_left':['+',['+','a','b'],'c'],
        'sum_right':['+','a',['+','b','c']],
        'sum_comm':['+',['+','b','a'],'c'],
        'factored':['*','a',['+','b','c']],
        'expanded':['+',['*','a','b'],['*','a','c']],
        'factor_comm':['*',['+','b','c'],'a']}
    d=base_finite('expression_rules',2,models,['root'])
    add_self(d)
    evidence=[('sum_left','sum_right','associativity',''),
              ('sum_left','sum_comm','commutativity','0'),
              ('factored','expanded','distributivity',''),
              ('factored','factor_comm','commutativity','')]
    for a,b,rule,path in evidence:
        edge(d,a,'root',b);edge(d,b,'root',a)
    d['rewrite_evidence']=[dict(source=a,target=b,rule=rule,path=path) for a,b,rule,path in evidence]
    renders={}
    for s,t in models.items():
        r=tree_records(t,'',50,650)
        r['root']=mark(350,110,'','point',12,12)
        renders[s]=r
    d['layouts'].append(dict(id='naive_tree',renders=renders))
    for gap in (8,24):
        d['layouts'].append(dict(id=f'tree_rail_{gap}',renders=disambiguated(renders,d['states'],['root'],gap)))
    canonical={}
    for s in models:
        label='a + b + c' if s.startswith('sum') else 'ab + ac'
        canonical[s]={'polynomial':mark(350,180,label,'text',240,32),
                      'root':mark(350,180,'','point',12,12)}
    d['layouts'].append(dict(id='evaluated_polynomial',renders=canonical))
    d['law_pairs']=[dict(id=rule+'_'+str(i),left=a,right=b) for i,(a,b,rule,path) in enumerate(evidence)]
    d['views']=[dict(id='polynomial',values={s:'a+b+c' if s.startswith('sum') else 'ab+ac' for s in models}),
                dict(id='syntax',values=models)]
    d['native_profile']={'tree':'Ordered binary syntax; assoc/comm/distrib are local rewrite schemas, not ambient geometric equality.',
        'evaluated_polynomial':'Canonical polynomial labels are computed externally by distributive normalization; equality of labels is an observed finite equation, not a proof of ambient absorption.',
        'duplicates':'The two a leaves in expanded have distinct path-indexed records and equal variable denotation; there is no pointer aliasing.'}
    d['labels']={s:term_text(t) for s,t in models.items()}
    return d


LEFT=[['+',['+','a','b'],'c'],['+','a',['+','b','c']]]
RIGHT=[['*','d',['+','e','f']],['+',['*','d','e'],['*','d','f']]]


def square_transitions(d):
    for a,b in itertools.product((0,1),repeat=2):
        s=f'{a}{b}'
        edge(d,s,'hL',f'{1-a}{b}');edge(d,s,'hR',f'{a}{1-b}')
    add_self(d)


def square_spec(left_support,right_support):
    return [dict(id='independent_redex_square',source='00',left='10',right='01',join='11',
        left_handle='hL',right_handle='hR',left_support=sorted(left_support),right_support=sorted(right_support),
        left_region=['20','25','340','345'],right_region=['390','25','740','345'])]


def independent_tree_world():
    models={f'{a}{b}':[LEFT[a],RIGHT[b]] for a,b in itertools.product((0,1),repeat=2)}
    d=base_finite('independent_tree_rewrites',2,models,['hL','hR']);square_transitions(d)
    naive={};regional={};local={}
    for s,(lt,rt) in models.items():
        a,b=map(int,s);total=leaves(lt)+leaves(rt)
        split=Fraction(40)+Fraction(660*leaves(lt),total)
        r=tree_records(lt,'L',40,split)
        r.update(tree_records(rt,'R',split,700))
        r['hL']=mark((40+split)/2,110,'','point',12,12)
        r['hR']=mark((split+700)/2,110,'','point',12,12)
        naive[s]=r
        rr=tree_records(lt,'L',45,315)
        rr.update(tree_records(rt,'R',415,715))
        rr['hL']=mark(180,110,'','point',12,12);rr['hR']=mark(565,110,'','point',12,12)
        regional[s]=rr
        rr=copy.deepcopy(rr)
        rr['hL']=mark(70+90*a,55,'','point',12,12)
        rr['hR']=mark(440+90*b,55,'','point',12,12)
        local[s]=rr
    d['layouts']=[dict(id='global_tree_layout',renders=naive),dict(id='fixed_regions',renders=regional),dict(id='local_disambiguated',renders=local)]
    allids=set().union(*(set(r) for r in local.values()))
    d['squares']=square_spec([i for i in allids if i.startswith('L') or i=='hL'],[i for i in allids if i.startswith('R') or i=='hR'])
    d['views']=[dict(id='left_syntax',values={s:t[0] for s,t in models.items()}),dict(id='right_syntax',values={s:t[1] for s,t in models.items()})]
    d['native_profile']={'independence':'Product transition system; each rule changes one coordinate only.',
        'geometry':'fixed_regions preserves complement records but aliases each rewrite with the self target; local_disambiguated additionally separates each action with an anchor in its own region.',
        'homotopy':'Linear interpolation of tagged coordinates in disjoint convex regions; text decorations use endpoint crossfades for the geometric homotopy claim.'}
    return d


def independent_braid_world():
    chunks=['aba','bab'];models={f'{a}{b}':[chunks[a],chunks[b]] for a,b in itertools.product((0,1),repeat=2)}
    d=base_finite('independent_braid_rewrites',2,models,['hL','hR']);square_transitions(d)
    base={};local={}
    for s,(left,right) in models.items():
        r={}
        for prefix,chunk,offset in [('L',left,60),('R',right,430)]:
            for i,ch in enumerate(chunk):r[prefix+str(i)]=mark(offset+70*i,150,ch,'rect',38,36)
        r['hL']=mark(130,150,'','point',12,12);r['hR']=mark(500,150,'','point',12,12)
        base[s]=r;rr=copy.deepcopy(r)
        rr['hL']=mark(80+90*int(s[0]),70,'','point',12,12)
        rr['hR']=mark(450+90*int(s[1]),70,'','point',12,12);local[s]=rr
    d['layouts']=[dict(id='fixed_string_slots',renders=base),dict(id='local_disambiguated',renders=local)]
    d['squares']=square_spec(['L0','L1','L2','hL'],['R0','R1','R2','hR'])
    d['views']=[dict(id='word',values={s:''.join(v) for s,v in models.items()})]
    d['native_profile']={'rule':'aba ↔ bab at disjoint substrings [0,3) and [3,6).',
        'independence':'The intervals are disjoint, so substituting either substring leaves the other interval unchanged.'}
    return d


def critical_braid_world():
    models={'source':'ababa','left':'babba','right':'abbab'}
    d=base_finite('overlapping_braid_pair',2,models,['h']);add_self(d)
    for t in ('left','right'):edge(d,'source','h',t);edge(d,t,'h','source')
    r={}
    for s,w in models.items():
        rr={f'letter{i}':mark(100+80*i,160,ch,'rect',44,36) for i,ch in enumerate(w)}
        rr['h']=mark(260,160,'','point',12,12);r[s]=rr
    d['layouts']=[dict(id='overlap_slots',renders=r),dict(id='overlap_disambiguated',renders=disambiguated(r,d['states'],['h'],40))]
    d['critical_pairs']=[dict(source='source',left='left',right='right',left_interval=[0,3],right_interval=[2,5],
        orientation='aba -> bab',joinable_oriented=False,reason='Both distinct results have no aba substring. With inverse rewrites both return to source; no independent-square assertion follows.')]
    d['views']=[dict(id='literal_word',values=models)]
    return d


def constrained_sync_world():
    # Two coupled bits with equal values; a third coordinate records one of two
    # witnesses. Forgetting the witness gives two lifts, conflicting bits none.
    models={'000':[0,0,0],'001':[0,0,1],'110':[1,1,0],'111':[1,1,1]}
    d=base_finite('coupled_constraint_lifts',1,models,['h'])
    for a,b in itertools.product(models,repeat=2):edge(d,a,'h',b)
    r={s:{'h':mark(140+260*v[0],140+80*v[2],str(v[2]),'rect',35,30),
          'left':mark(140,70,str(v[0]),'text',60,30),'right':mark(400,70,str(v[1]),'text',60,30)} for s,v in models.items()}
    d['layouts']=[dict(id='witness_retained',renders=r)]
    d['views']=[dict(id='pair',values={s:v[:2] for s,v in models.items()}),dict(id='witness',values={s:v[2] for s,v in models.items()})]
    d['lift_queries']=[dict(view='pair',value=[0,0]),dict(view='pair',value=[0,1]),dict(view='witness',value=0)]
    d['native_profile']={'constraint':'S={(a,b,w) in {0,1}^3 : a=b}; pair projection has two lifts for 00/11 and no lift for 01/10.'}
    return d


def continuous_worlds():
    def case(name,candidates,queries,**extra):
        return dict(version=1,kind='continuous',id=name,world='3',
                    candidates=[dict(id=i,geometry=g) for i,g in candidates],
                    queries=[[q(x),q(y)] for x,y in queries],**extra)
    return [
        case('ordered_control_point',[('horizontal',dict(type='segment',a=['1','0'],b=['3','0'])),
                                      ('diagonal',dict(type='segment',a=['1','1'],b=['3','3']))],
             [(-1,0),(1,0),(2,1),(3,0),(5,1)],
             parameter_contract='Fixed neighbours t_left=1,t_right=3; moving t obeys 1≤t≤3. Each candidate is an injective affine image of that same interval.'),
        case('ordered_pair_polytope',[('triangle',dict(type='polygon',vertices=[['0','0'],['1','1'],['0','1']]))],
             [(0,0),(1,1),(0,1),(Fraction(1,4),Fraction(3,4)),(1,0),(2,2)],
             parameter_contract='Full filled feasible set 0≤t1≤t2≤1, not its boundary; projection enforces ordered parameters.'),
        case('circle_and_cover',[('injective_R1',dict(type='circle',center=['0','0'],radius='1',cover=1)),
                                 ('double_R1',dict(type='circle',center=['0','0'],radius='1',cover=2)),
                                 ('injective_R2',dict(type='circle',center=['0','0'],radius='2',cover=1))],
             [(0,0),(1,0),(0,1),(-1,0),(0,-1),(3,4)],
             parameter_contract='Source circle; r(z)=R z^k. Radius and k are the complete finite candidate family; image reach and parameter fibres are different diagnostics.'),
        case('folded_parabola',[('parabola',dict(type='parabola'))],
             [(0,0),(0,Fraction(1,2)),(0,1),(0,2),(Fraction(1,100),1),(Fraction(-1,100),1),(1,0),(2,2)],
             parameter_contract='Full curve (t,t²), t∈R. Medial ray x=0,y>1/2; focal endpoint excluded from the multivalued set.'),
        case('corner_v',[('positive_rays',dict(type='v'))],
             [(0,0),(1,1),(Fraction(1,100),Fraction(1,100)),(-1,-1),(2,1),(1,2)],
             parameter_contract='Two nonnegative coordinate rays. A local model for the corner of a convex polygon boundary; reach zero.'),
        case('parallel_branches',[('gap2',dict(type='parallel_lines',gap='2')),('gap4',dict(type='parallel_lines',gap='4'))],
             [(0,0),(3,0),(0,Fraction(1,100)),(0,Fraction(-1,100)),(2,1),(2,-1)],
             parameter_contract='Two labelled copies of R mapped to y=±gap/2; complete medial line y=0.')
    ]


def all_worlds():
    return [permutations_world(n,g) for n in (3,4) for g in ('adjacent','star')]+[
        history_world(),constrained_sync_world(),expression_world(),independent_tree_world(),
        independent_braid_world(),critical_braid_world()]+continuous_worlds()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',default='data')
    args=p.parse_args(); dest=Path(args.output_dir);dest.mkdir(parents=True,exist_ok=True)
    generated=[]
    for d in all_worlds():
        path=dest/(d['id']+'.json');path.write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
        generated.append(dict(id=d['id'],path=str(path),kind=d['kind']))
    print(json.dumps(dict(status='ok',systems=generated),sort_keys=True))


if __name__=='__main__':main()
