#!/usr/bin/env python3
"""Construct the three disclosed specifications as data; not part of execution."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent

def O(op, *xs): return [op, *xs]
def V(name): return O('var', name)
def G(x, key): return O('get', x, key)
def I(key): return G(V('i'), key)
def S(key): return G(V('s'), key)
def L(*xs): return O('list', *xs)
def lit(x): return O('lit', x)
def add(*xs): return O('add', *xs)
def sub(x,y): return O('sub',x,y)
def mul(*xs): return O('mul',*xs)
def eq(x,y): return O('eq',x,y)
def ne(x,y): return O('ne',x,y)
def lt(x,y): return O('lt',x,y)
def le(x,y): return O('le',x,y)
def gt(x,y): return O('gt',x,y)
def ge(x,y): return O('ge',x,y)
def iff(p,x,y): return O('if',p,x,y)
def And(*xs): return O('and',*xs)
def Or(*xs): return O('or',*xs)
def Not(x): return O('not',x)
def length(x): return O('len',x)
def rng(*xs): return O('range',*xs)
def mp(k,x,e): return O('map',k,x,e)
def fil(k,x,e): return O('filter',k,x,e)
def all_(k,x,e): return O('all',k,x,e)
def any_(k,x,e): return O('any',k,x,e)
def summ(x): return O('sum',x)
def cat(*xs): return O('concat',*xs)
def append(xs,x): return O('append',xs,x)
def member(x,xs): return O('in',x,xs)
def text(*xs): return O('join','',L(*[O('str',x) for x in xs]))
def assertion(name,expr): return {'id':name,'expr':expr}
def pred(name,expr): return {'id':name,'kind':'predicate','expr':expr}
def node(tag,attrs,label=None):
    out={'tag':tag,'attrs':attrs}
    if label is not None: out['text']=label
    return out

def label(x,y,value,size=16,fill='#dce7f5'):
    return node('text',{'x':x,'y':y,'font-size':size,'fill':fill,'font-family':'monospace'},value)

def base(identifier,title):
    return {'format':'q76-spec-v1','id':identifier,'title':title,'pre':[], 'initial':{},
            'derived':[],'choices':L(),'guards':[],'ops':L(),'invariants':[],
            'potential':0,'terminal':True,'certificate':{},'post':[],'work':1,
            'scene':{'width':800,'height':400,'nodes':L()},'illegal':L(),'examples':[]}


def gcd_spec():
    z=base('euclidean-tiling','Euclid — exact rectangle dissection')
    a,b=I('a'),I('b'); x,y=G(S('v'),0),G(S('v'),1)
    r=S('rect'); rx,ry,rw,rh,axis=[G(r,k) for k in ('x','y','w','h','axis')]
    q=V('q'); scale=V('scale'); aa=V('A'); bb=V('B0')
    z['pre']=[assertion('positive_inputs',And(gt(a,0),gt(b,0)))]
    z['initial']={'v':L(O('max',L(a,b)),O('min',L(a,b))),
        'B':iff(ge(a,b),lit([[1,0],[0,1]]),lit([[0,1],[1,0]])),
        'rect':{'x':0,'y':0,'w':O('max',L(a,b)),'h':O('min',L(a,b)),'axis':0},
        'tiles':L(),'quotients':L()}
    t=V('t')
    rect_of_tile={'x':G(t,'x'),'y':G(t,'y'),
        'w':mul(G(t,'side'),iff(eq(G(t,'axis'),0),G(t,'count'),1)),
        'h':mul(G(t,'side'),iff(eq(G(t,'axis'),1),G(t,'count'),1))}
    z['derived']=[['A',O('max',L(a,b))],['B0',O('min',L(a,b))],
        ['scale',O('max',L(1,O('div',700,V('A'))))],
        ['q',iff(gt(y,0),O('div',x,y),0)],
        ['strips',mp('t',S('tiles'),rect_of_tile)],
        ['rectangles',append(V('strips'),{'x':rx,'y':ry,'w':rw,'h':rh})]]
    z['choices']=iff(gt(y,0),L(q),L())
    z['guards']=[assertion('positive_divisor',gt(y,0)),assertion('positive_quotient',gt(V('a'),0)),
                 assertion('cut_fits',le(mul(V('a'),y),x)),assertion('maximal_cut',eq(V('a'),q))]
    remainder=sub(x,mul(V('a'),y))
    packet={'x':rx,'y':ry,'side':y,'count':V('a'),'axis':axis}
    next_rect={'x':iff(eq(axis,0),add(rx,mul(V('a'),y)),rx),
               'y':iff(eq(axis,1),add(ry,mul(V('a'),y)),ry),
               'w':iff(eq(axis,0),remainder,y),'h':iff(eq(axis,1),remainder,y),'axis':sub(1,axis)}
    z['ops']=L({'op':'unimodular','field':'v','basis':'B','matrix':L(L(0,1),L(1,O('neg',V('a'))))},
               {'op':'assign','values':{'tiles':append(S('tiles'),packet),'quotients':append(S('quotients'),V('a')),'rect':next_rect}})
    rr=V('rr'); rectangles=V('rectangles'); u=G(rectangles,V('u')); v=G(rectangles,V('v'))
    disjoint=Or(le(add(G(u,'x'),G(u,'w')),G(v,'x')),le(add(G(v,'x'),G(v,'w')),G(u,'x')),
                le(add(G(u,'y'),G(u,'h')),G(v,'y')),le(add(G(v,'y'),G(v,'h')),G(u,'y')))
    partition=And(
        all_('t',S('tiles'),And(gt(G(t,'side'),0),gt(G(t,'count'),0),member(G(t,'axis'),lit([0,1])))),
        all_('rr',rectangles,And(ge(G(rr,'x'),0),ge(G(rr,'y'),0),ge(G(rr,'w'),0),ge(G(rr,'h'),0),
              le(add(G(rr,'x'),G(rr,'w')),aa),le(add(G(rr,'y'),G(rr,'h')),bb))),
        all_('u',rng(length(rectangles)),all_('v',rng(add(V('u'),1),length(rectangles)),disjoint)),
        eq(summ(mp('rr',rectangles,mul(G(rr,'w'),G(rr,'h')))),mul(a,b)))
    z['invariants']=[{'id':'integer_ideal_and_bezout_rows','kind':'lattice','field':'v','basis':'B','reference':L(a,b)},
        pred('oriented_remaining_rectangle',And(gt(x,0),ge(y,0),ge(x,y),member(axis,lit([0,1])),
             eq(rw,iff(eq(axis,0),x,y)),eq(rh,iff(eq(axis,0),y,x)))),pred('exact_area_partition',partition)]
    # Reconstruct execution from the actual ordered tile packets, independently of
    # the supplied quotient log, coefficient rows, and residual rectangle.
    hist=V('hist'); hv=G(hist,'v'); hm=G(hist,'B'); hr=G(hist,'rect')
    hx,hy=G(hv,0),G(hv,1); hq=V('hq'); rem=V('rem'); ha=G(hr,'axis')
    expected_packet={'x':G(hr,'x'),'y':G(hr,'y'),'side':hy,'count':hq,'axis':ha}
    history_step=iff(And(G(hist,'ok'),gt(hy,0)),
        O('let',[['hq',O('div',hx,hy)],['rem',O('mod',hx,hy)]],
          {'ok':eq(V('packet'),expected_packet),'v':L(hy,rem),
           'B':L(G(hm,1),L(sub(G(G(hm,0),0),mul(hq,G(G(hm,1),0))),sub(G(G(hm,0),1),mul(hq,G(G(hm,1),1))))),
           'rect':{'x':iff(eq(ha,0),add(G(hr,'x'),mul(hq,hy)),G(hr,'x')),
                   'y':iff(eq(ha,1),add(G(hr,'y'),mul(hq,hy)),G(hr,'y')),
                   'w':iff(eq(ha,0),rem,hy),'h':iff(eq(ha,1),rem,hy),'axis':sub(1,ha)},
           'qs':append(G(hist,'qs'),hq)}),O('merge',hist,{'ok':False}))
    history_seed={'ok':True,'v':z['initial']['v'],'B':z['initial']['B'],'rect':z['initial']['rect'],'qs':L()}
    provenance=O('let',[['reconstructed',O('fold','hist','packet',S('tiles'),history_seed,history_step)]],
        And(G(V('reconstructed'),'ok'),eq(S('v'),G(V('reconstructed'),'v')),
            eq(S('B'),G(V('reconstructed'),'B')),eq(S('rect'),G(V('reconstructed'),'rect')),
            eq(S('quotients'),G(V('reconstructed'),'qs'))))
    z['invariants'].append(pred('tiling_execution_provenance',provenance))
    z['potential']=mul(x,y)
    z['terminal']=eq(y,0)
    z['work']=V('a')
    last=G(S('tiles'),sub(length(S('tiles')),1))
    z['certificate']={'g':x,'coefficients':G(S('B'),0),'quotients':S('quotients'),
        'tile_side':G(last,'side'),'area':mul(a,b)}
    c=V('c'); coeff=G(c,'coefficients'); g=G(c,'g')
    z['post']=[assertion('positive_terminal_square',And(gt(g,0),eq(G(c,'tile_side'),g),eq(y,0))),
        assertion('common_divisor',And(eq(O('mod',a,g),0),eq(O('mod',b,g),0))),
        assertion('bezout_warrant',eq(add(mul(G(coeff,0),a),mul(G(coeff,1),b)),g)),
        assertion('total_area',eq(G(c,'area'),mul(a,b)))]
    tile=V('tile'); k=V('k'); side=mul(G(tile,'side'),scale)
    tx=add(30,mul(add(G(tile,'x'),iff(eq(G(tile,'axis'),0),mul(k,G(tile,'side')),0)),scale))
    ty=add(60,mul(add(G(tile,'y'),iff(eq(G(tile,'axis'),1),mul(k,G(tile,'side')),0)),scale))
    squares=O('fold','out','tile',S('tiles'),L(),cat(V('out'),
        O('fold','out2','k',rng(G(tile,'count')),L(),cat(V('out2'),
            L(node('rect',{'x':tx,'y':ty,'width':side,'height':side,'fill':iff(eq(G(tile,'axis'),0),'#256775','#725293'),'stroke':'#dce7f5','stroke-width':1})),
            iff(ge(side,28),L(label(add(tx,5),add(ty,20),text(G(tile,'side')),14)),L())))))
    foot=add(90,mul(bb,scale))
    z['scene']={'width':O('max',L(850,add(60,mul(aa,scale)))),'height':O('max',L(370,add(mul(bb,scale),230))),
        'nodes':cat(L(label(30,28,text('Original area ',a,' × ',b,' = ',mul(a,b))),
                       node('rect',{'x':30,'y':60,'width':mul(aa,scale),'height':mul(bb,scale),'fill':'#182e42','stroke':'#afcce8','stroke-width':2})),
                    squares,
                    L(node('rect',{'x':add(30,mul(rx,scale)),'y':add(60,mul(ry,scale)),'width':mul(rw,scale),'height':mul(rh,scale),'fill':'#e9ac49','stroke':'#ffe1a5','stroke-width':2}),
                      label(30,foot,text('Remaining pair: (',x,', ',y,') · area ',mul(x,y))),
                      label(30,add(foot,28),text('Bézout row: [',G(G(S('B'),0),0),', ',G(G(S('B'),0),1),']')),
                      label(30,add(foot,56),text('Quotients: ',O('join',', ',mp('z',S('quotients'),O('str',V('z')))))),
                      label(30,add(foot,84),iff(eq(y,0),text('Certified final square side: ',x),'Gold rectangle is the remaining untiled region.'))))}
    z['illegal']=L(iff(gt(y,0),add(q,1),1))
    z['examples']=[{'name':'gcd-1071-462','input':{'a':1071,'b':462},'policy':'first'},
                   {'name':'gcd-swapped','input':{'a':462,'b':1071},'policy':'first'},
                   {'name':'gcd-square','input':{'a':13,'b':13},'policy':'first'},
                   {'name':'gcd-coprime','input':{'a':55,'b':34},'policy':'first'}]
    return z


def sorting_spec():
    z=base('adjacent-inversions','Sorting — eliminate proper wire crossings')
    p=S('p'); n=V('n'); index=V('a'); j=V('j'); k=V('k')
    inversion=lambda a,b: gt(G(p,a),G(p,b))
    z['pre']=[assertion('permutation_1_to_n',eq(O('sort',I('permutation')),rng(1,add(length(I('permutation')),1))))]
    z['initial']={'p':I('permutation'),'cursor':0}
    z['derived']=[['n',length(p)],['inv',summ(mp('j',rng(n),summ(mp('k',rng(add(j,1),n),iff(inversion(j,k),1,0)))))] ]
    z['choices']=fil('j',rng(sub(n,1)),inversion(j,add(j,1)))
    z['guards']=[assertion('adjacent_index',And(ge(index,0),lt(index,sub(n,1)))),assertion('proper_inversion',inversion(index,add(index,1)))]
    z['ops']=L({'op':'swap','field':'p','i':index,'j':add(index,1)},{'op':'assign','values':{'cursor':index}})
    z['invariants']=[{'id':'wire_bijection','kind':'permutation','field':'p','reference':I('permutation')},
                     pred('cursor_domain',And(ge(S('cursor'),0),lt(S('cursor'),O('max',L(1,sub(n,1))))))]
    z['potential']=V('inv'); z['terminal']=eq(V('inv'),0)
    z['work']=add(1,O('abs',sub(index,S('cursor'))))
    z['certificate']={'sorted':p,'proper_crossings':V('inv')}
    z['post']=[assertion('identity_endpoint_order',eq(G(V('c'),'sorted'),rng(1,add(n,1)))),assertion('zero_proper_crossings',eq(G(V('c'),'proper_crossings'),0))]
    yy=add(80,mul(40,j)); yt=add(80,mul(40,sub(G(p,j),1)))
    wires=mp('j',rng(n),node('line',{'x1':120,'y1':yy,'x2':660,'y2':yt,'stroke':G(lit(['#54c8d9','#edb465','#b79df7','#a5d87a','#ef8b9d']),O('mod',G(p,j),5)),'stroke-width':3}))
    labels=O('fold','out','j',rng(n),L(),cat(V('out'),L(label(28,add(yy,6),text('wire ',G(p,j)),15),label(680,add(yy,6),text(add(j,1)),15))))
    z['scene']={'width':820,'height':O('max',L(320,add(180,mul(40,n)))),
        'nodes':cat(L(label(28,28,'Current positions → fixed target ranks'),label(28,54,text('Proper crossing pairs: ',V('inv')))),wires,labels,
                    L(label(28,add(115,mul(40,n)),iff(eq(V('inv'),0),'Zero crossings: identity order certified.','Choose any adjacent inversion to resolve its crossing.')),
                      label(28,add(142,mul(40,n)),text('Cursor gap index: ',S('cursor'),' · work = 1 + cursor travel'))))}
    ascending=fil('j',rng(sub(n,1)),Not(inversion(j,add(j,1))))
    z['illegal']=iff(ge(n,2),L(O('let',[['ascending',ascending]],iff(gt(length(V('ascending')),0),G(V('ascending'),0),n))),L())
    z['examples']=[{'name':'sorting-first','input':{'permutation':[4,2,5,1,3]},'policy':'first'},
                   {'name':'sorting-last','input':{'permutation':[4,2,5,1,3]},'policy':'last'},
                   {'name':'sorting-three-first','input':{'permutation':[3,2,1]},'policy':'first'},
                   {'name':'sorting-three-last','input':{'permutation':[3,2,1]},'policy':'last'},
                   {'name':'sorting-empty','input':{'permutation':[]},'policy':'first'},
                   {'name':'sorting-singleton','input':{'permutation':[1]},'policy':'first'}]
    return z


def maxflow_spec():
    z=base('integral-augmenting-paths','Max flow — path conservation and a cut certificate')
    edges=I('edges'); n=I('n'); source=I('source'); sink=I('sink'); f=S('f'); j=V('j'); edge=G(edges,j)
    u,v,cap=[G(edge,k) for k in range(3)]
    pos=I('positions')
    z['pre']=[assertion('distinct_terminals',And(ge(n,2),ge(source,0),lt(source,n),ge(sink,0),lt(sink,n),ne(source,sink))),
        assertion('capacity_network',all_('e',edges,And(eq(length(V('e')),3),ge(G(V('e'),0),0),lt(G(V('e'),0),n),ge(G(V('e'),1),0),lt(G(V('e'),1),n),ge(G(V('e'),2),0)))),
        assertion('node_positions',And(eq(length(pos),n),all_('p',pos,And(eq(length(V('p')),2),ge(G(V('p'),0),35),le(G(V('p'),0),620),ge(G(V('p'),1),65),le(G(V('p'),1),600)))))]
    z['initial']={'f':mp('e',edges,0)}
    residual=O('fold','out','j',rng(length(edges)),L(),cat(V('out'),L(
        {'edge':add(j,1),'u':u,'v':v,'r':sub(cap,G(f,j))},
        {'edge':O('neg',add(j,1)),'u':v,'v':u,'r':G(f,j)})))
    path=V('p'); arc=V('arc')
    extended=mp('arc',fil('arc',V('residual'),And(eq(G(arc,'u'),G(path,'v')),Not(member(G(arc,'v'),G(path,'vertices'))))),
        {'v':G(arc,'v'),'vertices':append(G(path,'vertices'),G(arc,'v')),'path':append(G(path,'path'),G(arc,'edge')),'caps':append(G(path,'caps'),G(arc,'r'))})
    start={'v':source,'vertices':L(source),'path':L(),'caps':L()}
    all_paths=O('fold','acc','iteration',rng(sub(n,1)),{'front':L(start),'all':L(start)},
        O('let',[['next',O('fold','out','p',G(V('acc'),'front'),L(),cat(V('out'),extended))]],
          {'front':V('next'),'all':cat(G(V('acc'),'all'),V('next'))}))
    z['derived']=[['m',length(edges)],['residual',fil('arc',residual,gt(G(arc,'r'),0))],
        ['paths_all',G(all_paths,'all')],['paths',fil('p',V('paths_all'),eq(G(path,'v'),sink))],
        ['reachable',O('unique',mp('p',V('paths_all'),G(path,'v')))],
        ['value',summ(mp('j',rng(V('m')),sub(iff(eq(u,source),G(f,j),0),iff(eq(v,source),G(f,j),0))))],
        ['upper',summ(mp('j',rng(V('m')),iff(eq(u,source),cap,0)))],
        ['cutcap',summ(mp('j',rng(V('m')),iff(And(member(u,V('reachable')),Not(member(v,V('reachable')))),cap,0)))]]
    action_path=G(V('a'),'path'); delta=G(V('a'),'delta')
    choice_of=lambda pp: {'path':G(pp,'path'),'delta':O('min',G(pp,'caps'))}
    z['choices']=mp('p',V('paths'),choice_of(path))
    selected=G(fil('p',V('paths'),eq(G(path,'path'),action_path)),0)
    z['guards']=[assertion('positive_augmentation',gt(delta,0)),
        assertion('residual_simple_path',any_('p',V('paths'),eq(G(path,'path'),action_path))),
        assertion('exact_bottleneck',eq(delta,O('min',G(selected,'caps'))))]
    z['ops']=L({'op':'chain_add','field':'f','edges':edges,'source':source,'sink':sink,'path':action_path,'amount':delta})
    z['invariants']=[{'id':'internal_incidence_balance','kind':'boundary','field':'f','edges':edges,'n':n,'source':source,'sink':sink},
        pred('edge_capacity_bounds',all_('j',rng(V('m')),And(ge(G(f,j),0),le(G(f,j),cap)))),
        pred('flow_value_bounds',And(ge(V('value'),0),le(V('value'),V('upper'))))]
    z['potential']=sub(V('upper'),V('value')); z['terminal']=eq(length(V('paths')),0); z['work']=length(action_path)
    z['certificate']={'S':O('sort',V('reachable')),'T':fil('j',rng(n),Not(member(j,V('reachable')))),
        'value':V('value'),'capacity':V('cutcap'),'flow':f,
        'forward_cut_edges':fil('j',rng(V('m')),And(member(u,V('reachable')),Not(member(v,V('reachable'))))),
        'backward_cut_edges':fil('j',rng(V('m')),And(Not(member(u,V('reachable'))),member(v,V('reachable'))))}
    cut=G(V('c'),'S')
    z['post']=[assertion('separates_terminals',And(member(source,cut),Not(member(sink,cut)))),
        assertion('certificate_binding',And(eq(G(V('c'),'flow'),f),eq(G(V('c'),'value'),V('value')),
            eq(G(V('c'),'T'),fil('j',rng(n),Not(member(j,cut)))),
            eq(G(V('c'),'capacity'),summ(mp('j',rng(V('m')),iff(And(member(u,cut),Not(member(v,cut))),cap,0)))))),
        assertion('primal_dual_equality',eq(G(V('c'),'value'),G(V('c'),'capacity'))),
        assertion('saturated_forward_cut',all_('j',rng(V('m')),iff(And(member(u,cut),Not(member(v,cut))),eq(G(f,j),cap),True))),
        assertion('zero_backward_cut',all_('j',rng(V('m')),iff(And(Not(member(u,cut)),member(v,cut)),eq(G(f,j),0),True)))]
    pu,pv=G(pos,u),G(pos,v); ux,uy=G(pu,0),G(pu,1); vx,vy=G(pv,0),G(pv,1)
    flowlines=O('fold','out','j',rng(V('m')),L(),cat(V('out'),L(
        node('line',{'x1':ux,'y1':uy,'x2':vx,'y2':vy,'stroke':'#455468','stroke-width':mul(2,cap)}),
        node('line',{'x1':ux,'y1':uy,'x2':vx,'y2':vy,'stroke':'#4bc9d6','stroke-width':mul(2,G(f,j))}),
        label(add(O('div',add(ux,vx),2),8),sub(O('div',add(uy,vy),2),12),text('e',add(j,1),': ',u,'→',v,'  ',G(f,j),'/',cap),12))))
    pp=G(pos,j)
    nodes=O('fold','out','j',rng(n),L(),cat(V('out'),L(
        node('circle',{'cx':G(pp,0),'cy':G(pp,1),'r':20,'fill':iff(member(j,V('reachable')),'#775c2b','#324e77'),'stroke':'#dce7f5','stroke-width':2}),
        label(sub(G(pp,0),5),add(G(pp,1),6),text(j),16))))
    cutx=lambda vertex: iff(member(vertex,V('reachable')),800,1130)
    cuty=lambda vertex: add(105,mul(75,vertex))
    cutlines=O('fold','out','j',rng(V('m')),L(),cat(V('out'),L(
        node('line',{'x1':cutx(u),'y1':cuty(u),'x2':cutx(v),'y2':cuty(v),'stroke':iff(And(member(u,V('reachable')),Not(member(v,V('reachable')))),'#edb465','#53667d'),'stroke-width':2}),
        label(add(O('div',add(cutx(u),cutx(v)),2),8),sub(O('div',add(cuty(u),cuty(v)),2),8),text('e',add(j,1),' ',u,'→',v,' ',G(f,j),'/',cap),11))))
    cutnodes=O('fold','out','j',rng(n),L(),cat(V('out'),L(
        node('circle',{'cx':cutx(j),'cy':cuty(j),'r':16,'fill':iff(member(j,V('reachable')),'#775c2b','#324e77'),'stroke':'#dce7f5','stroke-width':1}),
        label(sub(cutx(j),5),add(cuty(j),5),text(j),14))))
    foot=O('max',L(430,add(145,mul(75,n))))
    balances=mp('j',rng(n),label(30,add(foot,mul(24,j)),text('vertex ',j,' : in − out = ',
       summ(mp('k',rng(V('m')),sub(iff(eq(G(G(edges,V('k')),1),j),G(f,V('k')),0),iff(eq(G(G(edges,V('k')),0),j),G(f,V('k')),0))))),14))
    rows_start=add(foot,mul(24,n),25)
    rowy=add(rows_start,mul(25,j))
    edge_rows=O('fold','out','j',rng(V('m')),L(),cat(V('out'),L(
        label(30,add(rowy,12),text('e',add(j,1),' ',u,'→',v,'  ',G(f,j),'/',cap),13),
        node('rect',{'x':260,'y':rowy,'width':mul(12,cap),'height':14,'fill':'#455468','stroke':'#91a3b8','stroke-width':1}),
        node('rect',{'x':260,'y':rowy,'width':mul(12,G(f,j)),'height':14,'fill':'#4bc9d6'}))))
    bary=add(rows_start,mul(25,V('m')),35)
    z['scene']={'width':O('max',L(1290,add(80,mul(12,V('upper'))),add(300,mul(12,O('max',append(mp('e',edges,G(V('e'),2)),0)))))),'height':add(bary,85),
        'nodes':cat(L(label(30,28,text('Flow value ',V('value'),' / source upper bound ',V('upper'))),label(730,28,'Reachability cut: S | T'),
            label(730,54,iff(eq(length(V('paths')),0),'Terminal: cut certifies optimality.','Current residual cut; sink may still be in S.')),
            node('line',{'x1':965,'y1':65,'x2':965,'y2':sub(foot,30),'stroke':'#edb465','stroke-width':2,'stroke-dasharray':'6 6'})),flowlines,nodes,cutlines,cutnodes,balances,
            L(label(730,foot,text('cut capacity = ',V('cutcap'))),label(730,add(foot,26),text('flow value   = ',V('value'))),
              label(730,add(foot,52),'Forward cut edges saturate; backward cut flow is zero.',12)),edge_rows,
            L(label(30,sub(bary,9),text('Exact headroom U−|f| = ',sub(V('upper'),V('value')),' (12 SVG units per flow unit)')),
              node('rect',{'x':30,'y':bary,'width':mul(12,V('value')),'height':20,'fill':'#4bc9d6'}),
              node('rect',{'x':add(30,mul(12,V('value'))),'y':bary,'width':mul(12,sub(V('upper'),V('value'))),'height':20,'fill':'#edb465'})))}
    z['illegal']=L(iff(gt(length(V('paths')),0),O('let',[['p',G(V('paths'),0)]],{'path':G(path,'path'),'delta':add(O('min',G(path,'caps')),1)}),{'path':L(),'delta':1}))
    network={'n':4,'source':0,'sink':3,'edges':[[0,1,8],[0,2,8],[1,3,8],[2,3,8],[1,2,1]],'positions':[[90,190],[300,90],[300,290],[510,190]]}
    z['examples']=[{'name':'flow-shortest','input':network,'policy':'min_work'},
                   {'name':'flow-zigzag','input':network,'policy':'max_work'},
                   {'name':'flow-disconnected','input':{'n':3,'source':0,'sink':2,'edges':[[0,1,4]],'positions':[[90,190],[300,90],[510,190]]},'policy':'first'},
                   {'name':'flow-parallel-antiparallel','input':{'n':3,'source':0,'sink':2,'edges':[[0,1,2],[0,1,3],[1,0,2],[1,2,4],[0,2,1]],'positions':[[90,190],[300,90],[510,190]]},'policy':'first'}]
    return z


def main():
    for filename,specification in [('gcd.json',gcd_spec()),('maxflow.json',maxflow_spec()),('sorting.json',sorting_spec())]:
        (ROOT/'specs'/filename).write_text(json.dumps(specification,indent=2,ensure_ascii=False)+'\n')
        print(filename)

if __name__=='__main__': main()
