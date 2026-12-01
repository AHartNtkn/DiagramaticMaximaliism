#!/usr/bin/env python3
"""Reproduce the three disclosed training worlds and their negative controls.

This file never defines the post-freeze fourth world.
"""
import argparse
import copy
import itertools
import json
from pathlib import Path


def affine(a=((1,0),(0,1)), b=(0,0)):
    return {'matrix':[list(r) for r in a],'offset':list(b)}


def query_catalogue():
    return [
        {'id':'semantic_equality','semantic':'equality','native':['coincident'],'local':True,'external':True},
        {'id':'semantic_order','semantic':'order','native':['coordinate_order'],'local':True,'external':True},
        {'id':'semantic_order_without_paths','semantic':'order','native':['coordinate_order'],'local':False,'external':True}]


def reader_family():
    return {'cases':[{'id':f'{x}{y}','answer':int(x==y),
                      'points':{'0:o':[0,0],'0:u':[1,x],'1:o':[0,0],'1:v':[1,y]}}
                     for x,y in itertools.product(range(2),repeat=2)],
            'probes':[{'id':'left_value','kind':'coordinate','points':['0:u'],'axis':1},
                      {'id':'right_value','kind':'coordinate','points':['1:v'],'axis':1},
                      {'id':'seam_parallel','kind':'parallel','points':['0:o','0:u','1:o','1:v']}]}


def bridge(bid, right, kind='explicit', contract='affine'):
    maps=[affine(),affine(right)]
    if kind=='frame':
        for m in maps:m['frame']=['o','u','v']
    return {'id':bid,'kind':kind,'maps':maps,'contract':contract,
            'reader_probes':['left_value','right_value','seam_parallel']}


def world1():
    left={'id':'finite_order','family':'finite Hasse poset','states':['o','u','v'],
          'anchors':{'o':[0,0],'u':[1,0],'v':[0,1]},'order_edges':[['o','u'],['o','v']],
          'draw_edges':[['o','u'],['o','v'],['u','v']]}
    right=copy.deepcopy(left);right.update(id='continuous_simplex',family='continuous rational simplex',simplex=['o','u','v'])
    return {'schema':'q81-1','id':'world1_order_simplex','title':'World 1 · finite order / continuous simplex',
            'components':[left,right],'interface':[{'id':'origin','left':'o','right':'o'}],
            'queries':query_catalogue(),'reader':reader_family(),
            'bridges':[
                bridge('naive_near',[['1001/1000',0],[0,'1001/1000']],contract='similarity'),
                bridge('naive_collision',[[1,0],[0,1]],contract='isometry'),
                bridge('precondition_half',[['1/2',0],[0,'1/2']],kind='frame',contract='similarity'),
                bridge('precondition_opposite',[[-1,0],[0,-1]],kind='frame',contract='isometry'),
                bridge('precondition_order_fan',[['3/4','1/4'],['1/4','3/4']],kind='frame'),
                bridge('crossing_control',[['3/4','1/4'],['3/4','1/8']],kind='frame')]}


def atlas_worlds():
    base=world1();base['id']='world2_flat';base['title']='World 2 · flat three-chart frame system'
    base['bridges']=[base['bridges'][0],base['bridges'][3]]
    base['atlas']={'dimension':2,'charts':['A','B','C'],'metric':'affine','faces':[],
        'edges':[{'id':'AB','source':'A','target':'B',**affine([[2,0],[0,1]])},
                 {'id':'BC','source':'B','target':'C',**affine([[1,1],[0,1]])},
                 {'id':'CA','source':'C','target':'A',**affine([['1/2','-1/2'],[0,1]])}]}
    scale=copy.deepcopy(base);scale['id']='world2_scale_holonomy';scale['title']='World 2 · nontrivial scale holonomy'
    scale['atlas']['edges'][2]['matrix']=[['1/3','-1/3'],[0,1]]
    mobius=copy.deepcopy(base);mobius['id']='world2_mobius';mobius['title']='World 2 · orientation-reversing loop'
    mobius['atlas']['metric']='euclidean'
    for e in mobius['atlas']['edges']:e['matrix']=[[1,0],[0,1]]
    mobius['atlas']['edges'][2]['matrix']=[[1,0],[0,-1]]
    mobius['atlas']['edges'][2]['offset']=[3,0]
    cocycle=copy.deepcopy(scale);cocycle['id']='world2_invalid_cocycle';cocycle['title']='World 2 · invalid contractible overlap loop'
    cocycle['atlas']['faces']=[[{'edge':e,'reverse':False} for e in ['AB','BC','CA']]]
    return [base,scale,mobius,cocycle]


def product_lens(lid, complements):
    states=[str(v)+c for v in range(3) for c in complements]
    return {'id':lid,'states':states,'views':['0','1','2'],'get':[v for v in range(3) for c in complements],
            'put':[[2*v+s%2 for v in range(3)] for s in range(6)]}


def world3():
    left_lens=product_lens('left_product',['a','b']);right_lens=product_lens('right_product',['x','y'])
    cs=[]
    for k,l in enumerate([left_lens,right_lens]):
        cs.append({'id':l['id'],'family':'finite automaton with retained complement' if k==0 else 'affine multi-view simplex',
                   'states':l['states'],'anchors':{s:[i//2,i%2] for i,s in enumerate(l['states'])},
                   'order_edges':[[l['states'][i],l['states'][j]] for i in range(6) for j in range(6)
                                  if i!=j and i//2<=j//2 and i%2<=j%2],
                   'draw_edges':[[l['states'][i],l['states'][i+2]] for i in range(4)] +
                                [[l['states'][i],l['states'][i+1]] for i in [0,2,4]]})
    cs[1]['simplex']=['0x','2x','0y']
    pairs=[[2*v+c,2*v+d] for v in range(3) for c in range(2) for d in range(2)]
    vp=[[v,v] for v in range(3)]
    sync=[[pairs.index([2*v+i%2,2*v+j%2]) for v in range(3)] for i,j in pairs]
    bad=[[pairs.index([2*v+(i%2 if v==i//2 else 1-i%2),2*v+j%2]) for v in range(3)] for i,j in pairs]
    restricted=pairs[:4]+[pairs[4],pairs[8]]
    partial=[]
    for i,j in restricted:
        row=[]
        for v in range(3):
            t=[2*v+i%2,2*v+j%2];row.append(restricted.index(t) if t in restricted else None)
        partial.append(row)
    maps=[affine([['1/1000',0],[0,1]]) for _ in range(2)]
    normalized=[{'frame':[l['states'][0],l['states'][2],l['states'][1]],**affine()} for l in [left_lens,right_lens]]
    return {'schema':'q81-1','id':'world3_lens_sync','title':'World 3 · synchronized and stale-complement lens gluing',
            'components':cs,'interface':[{'id':f'pair{i}','left':left_lens['states'][i],'right':right_lens['states'][i]} for i in range(6)],
            'queries':query_catalogue(),'bridges':[
                {'id':'naive_skinny','kind':'explicit','maps':maps,'contract':'affine','reader_probes':[]},
                {'id':'precondition_grid','kind':'frame','maps':normalized,'contract':'affine','reader_probes':[]}],
            'lenses':[left_lens,right_lens,{'id':'identity_view','states':['0','1','2'],'views':['0','1','2'],
                                         'get':[0,1,2],'put':[[0,1,2] for _ in range(3)]}],
            'couplings':[{'id':'constant_complement_sync','left':0,'right':1,'pairs':pairs,'view_pairs':vp,'put':sync},
                         {'id':'unsynchronized_toggle','left':0,'right':1,'pairs':pairs,'view_pairs':vp,'put':bad},
                         {'id':'nonclosed_allowed_subset','left':0,'right':1,'pairs':restricted,'view_pairs':vp,'put':partial}],
            'sequential':[{'id':'ordinary_sequential_composition','first':0,'second':2}]}


def bleed_world():
    return {'schema':'q81-1','id':'world3_gluing_bleed','title':'World 3 · unsaturated interface identifies distinct states',
            'components':[{'id':'two','family':'discrete ordered states','states':['a','b'],
                           'anchors':{'a':[0,0],'b':[1,0]},'order_edges':[['a','b']]},
                          {'id':'one','family':'point simplex','states':['x'],'anchors':{'x':[0,0]},'simplex':['x']}],
            'interface':[{'id':'i','left':'a','right':'x'},{'id':'j','left':'b','right':'x'}],
            'queries':query_catalogue(),'bridges':[{'id':'attempted_identity','kind':'explicit','maps':[affine(),affine()],
                                                   'contract':'affine','reader_probes':[]}]}


def s3_obstruction():
    left={'id':'left_S3','family':'coordinate-order poset','states':['b1','b2','b3','a1','a2'],
          'anchors':{'b1':[0,2],'b2':[2,0],'b3':['6/5','6/5'],'a1':[1,0],'a2':[0,1]},
          'order_edges':[['a1','b2'],['a1','b3'],['a2','b1'],['a2','b3']]}
    right={'id':'right_S3','family':'coordinate-order poset','states':['b1','b2','b3','a3'],
           'anchors':{'b1':[0,2],'b2':['6/5','6/5'],'b3':[2,0],'a3':[0,1]},'order_edges':[['a3','b1'],['a3','b2']]}
    return {'schema':'q81-1','id':'world1_planar_order_obstruction','title':'World 1 · local planar orders force dimension three after gluing',
            'components':[left,right],'interface':[{'id':s,'left':s,'right':s} for s in ['b1','b2','b3']],
            'queries':query_catalogue(),'bridges':[{'id':'affine_seam','kind':'frame','maps':[
                {'frame':['b1','b2','b3'],**affine([[2,'6/5'],[-2,'-4/5']],[0,2])} for _ in range(2)],
                                                 'contract':'affine','reader_probes':[]}]}


def affine_rank_obstruction():
    cs=[]
    for k,tip in enumerate([2,3]):
        cs.append({'id':str(k),'family':'affine line with three marked points','states':['p0','p1','p2'],
                   'anchors':{'p0':[0,0],'p1':[1,0],'p2':[tip,0]},
                   'order_edges':[['p0','p1'],['p1','p2']],'simplex':['p0','p2']})
    return {'schema':'q81-1','id':'world1_affine_rank_obstruction','title':'World 1 · incompatible affine midpoint equations',
            'components':cs,'interface':[{'id':s,'left':s,'right':s} for s in ['p0','p1','p2']],
            'queries':query_catalogue(),'bridges':[{'id':'rank_collision','kind':'explicit','maps':[affine(),affine()],
                                                 'contract':'affine','reader_probes':[]}]}


def all_worlds():
    return [world1(),s3_obstruction(),affine_rank_obstruction(),*atlas_worlds(),world3(),bleed_world()]


def write_worlds(directory):
    path=Path(directory);path.mkdir(parents=True,exist_ok=True);paths=[]
    for spec in all_worlds():
        target=path/(spec['id']+'.json');target.write_text(json.dumps(spec,indent=2)+'\n',encoding='utf-8');paths.append(target)
    return paths


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--out',default='inputs');a=p.parse_args()
    print(json.dumps({'inputs':[str(x) for x in write_worlds(a.out)]},indent=2))
