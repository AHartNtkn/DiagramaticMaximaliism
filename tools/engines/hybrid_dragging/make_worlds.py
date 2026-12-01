#!/usr/bin/env python3
"""Author the declared training controls. This is data preparation, not compilation.

No holdout is selected or encoded here. The synthesizer and checker never import
this module or inspect a world ID.
"""
import itertools
import json
from pathlib import Path
from fractions import Fraction as F
import algebra as A


def add(*xs): return ['add',*xs]
def sub(x,y): return ['sub',x,y]
def mul(*xs): return ['mul',*xs]
def sq(x): return ['pow',x,2]
def allg(*gs): return {'all':list(gs)}
def anyg(*gs): return {'any':list(gs)}
def sg(w,*signs): return {'wall':w,'in':list(signs)}
def norm2(a,b): return add(sq(sub(a[0],b[0])),sq(sub(a[1],b[1])))
def inv(name,expr,relation='>'): return {'id':name,'expr':expr,'relation':relation}
def path(name,vertices,invariants=()): return {'id':name,'vertices':vertices,'invariants':list(invariants)}


def base(name,title,variables,bounds):
    return {'schema':'q72-1','id':name,'title':title,'variables':variables,'bounds':bounds,'eta':'1/8',
            'walls':[],'facts':[],'samples':[],'paths':[],'homotopies':[],'traces':[],'corners':[],
            'scene':{'points':[],'segments':[],'polygons':[],'handles':[],'view':[-4,4,-4,4]},'notes':[]}


def permutation_sign(order):
    return -1 if sum(order[i]>order[j] for i in range(len(order)) for j in range(i+1,len(order)))%2 else 1


def ordered_guard(prefix,indices,wanted):
    ids=tuple(sorted(indices))
    name=prefix+'_'.join(map(str,ids))
    return sg(name,*(s*permutation_sign(indices) for s in wanted))


def delaunay(n):
    if n==4:
        coords=[[-2,0],[2,0],[0,2],['u','v']]; names=['A','B','C','D']
        bounds=[[-3,3],[-3,3]]
    else:
        coords=[[-2,0],[0,-2],[2,0],[1,3],['u','v']];names=['A','B','C','E','D']
        bounds=[[-3,3],[-3,4]]
    spec=base('delaunay'+str(n),str(n)+' sites · empty-circle cells and hull walls',['u','v'],bounds)
    for triple in itertools.combinations(range(n),3):
        spec['walls'].append({'id':'o'+'_'.join(map(str,triple)),
          'expr':['det',[[*coords[i],1] for i in triple]],'scale':1})
    for quad in itertools.combinations(range(n),4):
        spec['walls'].append({'id':'i'+'_'.join(map(str,quad)),
          'expr':['det',[[*coords[i],add(sq(coords[i][0]),sq(coords[i][1])),1] for i in quad]],'scale':8})
    for i,j in itertools.combinations(range(n),2):
        spec['walls'].append({'id':f'd{i}_{j}','expr':norm2(coords[i],coords[j]),'scale':1})
    # Every convex cyclic subset is a possible maximal empty-circle face.
    # Canonical cyclic order starts at its least index; convexity chooses orientation.
    for size in range(3,n+1):
        for subset in itertools.combinations(range(n),size):
            for tail in itertools.permutations(subset[1:]):
                order=(subset[0],)+tail
                guards=[]
                for i,j in zip(order,order[1:]+order[:1]):
                    for k in order:
                        if k not in (i,j):
                            guards.append(ordered_guard('o',(i,j,k),(1,)))
                a,b,c=order[:3]
                for d in order[3:]:
                    guards.append(ordered_guard('i',(a,b,c,d),(0,)))
                for d in range(n):
                    if d not in subset:
                        guards.append(ordered_guard('i',(a,b,c,d),(-1,)))
                name='cell_'+'_'.join(names[i] for i in order)
                guard={'all':guards}
                spec['facts'].append({'id':name,'guard':guard,'vertices':[names[i] for i in order]})
                spec['scene']['polygons'].append({'id':name,'vertices':[names[i] for i in order],'guard':guard})
    for i,j in itertools.combinations(range(n),2):
        spec['facts'].append({'id':f'collision_{names[i]}_{names[j]}','guard':sg(f'd{i}_{j}',0)})
    spec['scene']['points']=[{'id':name,'xy':xy,'label':name} for name,xy in zip(names,coords)]
    spec['scene']['handles']=[{'point':'D','variables':[0,1]}]
    grid=['-5/2','-3/2','-1/2','1/3','1','5/2']
    # Deduplicate exact sign vectors for the sample ledger; this is not a CAD.
    polys=[A.parse(w['expr'],spec['variables']) for w in spec['walls']]
    seen=set()
    for x,y in itertools.product(grid,repeat=2):
        pt=[F(x),F(y)]; signs=tuple(A.sign(A.evaluate(p,pt)) for p in polys)
        if signs not in seen and 0 not in signs:
            seen.add(signs)
            spec['samples'].append({'id':'patch_'+str(len(seen)),'point':[x,y]})
    separation=[inv(f'distinct_{names[i]}_D',norm2(coords[i],coords[-1])) for i in range(n-1)]
    if n==4:
        flip=path('circle_flip',[['-1','-2'],['1','-1']],separation)
        hull=path('hull_membership',[[0,-1],[0,1]],separation)
        corner=path('excluded_collision_corner',[[-2,-1],[-2,0],[-1,0]],separation)
        spec['paths']=[flip,hull,corner]
        spec['samples'] += [{'id':'cocircular_cell','point':[0,-2]},
                            {'id':'excluded_corner','point':[-2,0]}]
        spec['homotopies']=[{'id':'positive_triangle_motion','candidates':[{'vertices':[[0,-1],['1/2','-3/2']]}],
            'invariants':separation+[inv('ABD_positive',['neg',['det',[[*coords[0],1],[*coords[1],1],[*coords[3],1]]]])]}]
        jitter=[[0,-3],[0,'-201/100'],[0,'-199/100'],[0,'-201/100'],[0,'-199/100'],[0,-1]]
        spec['notes']=['At a cocircular tie, maximal empty-circle polygons replace overlapping candidate triangles.',
          'The four-site cocircular/collinear intersection occurs at a repeated site in this slice and is rejected by separation.',
          'Sign samples certify local patches; the empty-circle theorem covers every generic configuration.']
    else:
        loop=[['-1/4','7/4'],['1/3','7/4'],['1/3','9/4'],['-1/4','9/4'],['-1/4','7/4']]
        spec['paths']=[path('five_site_drag',[['-3/2','1/3'],['3/2','1/3']],separation),
                       path('cocircular_hull_corner_loop',loop,separation),
                       path('through_corner',[['-1/2',1],['1/2',3]],separation),
                       path('wall_following_to_collision',[[-1,1],[1,3]],separation)]
        spec['samples'] += [{'id':'active_cocircular_collinear_corner','point':[0,2]}]
        spec['homotopies']=[{'id':'separated_site_motion','candidates':[{'vertices':[['-3/2','1/3'],['3/2','1/3']]}],
                            'invariants':separation}]
        jitter=[['-1/4','7/4'],['1/100','199/100'],['-1/100','201/100'],['1/100','199/100'],['1/3','9/4']]
        spec['notes']=['At D=(0,2), A,B,C,D are cocircular and A,D,E collinear, with all sites distinct.',
          'The corner changes hull combinatorics; no unsupported commuting flip law is assigned.',
          'Positive areas and nonoverlap follow from the exposed lower-face proof, not from independent area signs alone.']
    spec['traces']=[{'id':'wall_jitter','points':jitter},
                     {'id':'loop_or_drag','points':spec['paths'][0]['vertices']}]
    return spec


def artin(n):
    gens={}
    inverses=[]
    for k in range(1,n):
        plus=[[i] for i in range(1,n+1)];minus=[[i] for i in range(1,n+1)]
        plus[k-1]=[k,k+1,-k];plus[k]=[k]
        minus[k-1]=[k+1];minus[k]=[-(k+1),k,k+1]
        gens[f's{k}']=plus;gens[f'S{k}']=minus;inverses.append([f's{k}',f'S{k}'])
    return gens,inverses


def strands(n):
    if n==3:
        coords=[['u',1],['v',0],[0,-1]]; bounds=[[-3,3],[-3,3]]
        lhs=[[-2,-1],[1,-1],[2,1]];rhs=[[-2,-1],[-2,1],[2,1]]
        word_l=['s1','s2','s1'];word_r=['s2','s1','s2']
    else:
        coords=[['u',2],[-1,1],['v',-1],[2,-2]];bounds=[[-3,4],[-3,4]]
        lhs=[[-2,1],[0,1],[0,3]];rhs=[[-2,1],[-2,3],[0,3]]
        word_l=['s1','s3'];word_r=['s3','s1']
    spec=base('strands'+str(n),str(n)+' tokens · projection crossings and signed braid transport',['u','v'],bounds)
    for i,j in itertools.combinations(range(n),2):
        spec['walls'] += [{'id':f'x{i}_{j}','expr':sub(coords[i][0],coords[j][0]),'scale':1},
                          {'id':f'y{i}_{j}','expr':sub(coords[i][1],coords[j][1]),'scale':1}]
    def xless(i,j):
        return sg(f'x{min(i,j)}_{max(i,j)}',-1 if i<j else 1)
    for order in itertools.permutations(range(n)):
        guard=allg(*(xless(i,j) for i,j in zip(order,order[1:])))
        spec['facts'].append({'id':'order_'+'_'.join(str(i+1) for i in order),'guard':guard})
        for k,(i,j) in enumerate(zip(order,order[1:]),1):
            wall=f'x{min(i,j)}_{max(i,j)}'
            # The left strand's greater y is positive/over; smaller y is inverse.
            positive=sg(f'y{min(i,j)}_{max(i,j)}',1 if i<j else -1)
            negative=sg(f'y{min(i,j)}_{max(i,j)}',-1 if i<j else 1)
            spec.setdefault('event_rules',[]).extend([
                {'wall':wall,'before':guard,'at':positive,'action':f's{k}'},
                {'wall':wall,'before':guard,'at':negative,'action':f'S{k}'}])
    for i,j in itertools.combinations(range(n),2):
        spec['facts'].append({'id':f'projection_tie_{i+1}_{j+1}','guard':sg(f'x{i}_{j}',0)})
    separation=[inv(f'no_collision_{i+1}_{j+1}',norm2(coords[i],coords[j])) for i,j in itertools.combinations(range(n),2)]
    spec['paths']=[path('lhs_route',lhs,separation),path('rhs_route',rhs,separation)]
    if n==3:
        spec['paths'].append(path('simultaneous_triple_projection',[[-2,-1],[2,1]],separation))
    gens,inverses=artin(n)
    name='yang_baxter_signed' if n==3 else 'disjoint_signed'
    spec['corners']=[{'id':name,'kind':'free_group_action','degree':n,'generators':gens,
                     'inverses':inverses,'lhs':word_l,'rhs':word_r,'expect':'equal',
                     'lhs_path':'lhs_route','rhs_path':'rhs_route'}]
    perms={}
    for k in range(1,n):
        p=list(range(n));p[k-1],p[k]=p[k],p[k-1];perms[f's{k}']=p
    spec['corners'].append({'id':'permutation_endpoint','kind':'finite_action','degree':n,
                           'generators':perms,'lhs':word_l,'rhs':word_r,'expect':'equal'})
    if n==3:
        spec['corners'].append({'id':'mixed_sign_false_relation','kind':'free_group_action','degree':3,
          'generators':gens,'inverses':inverses,'lhs':['s1','S2','s1'],'rhs':['s2','S1','s2'],'expect':'equal'})
    spec['homotopies']=[{'id':'continuous_crossing_motion','candidates':[{'vertices':lhs},{'vertices':rhs}],
                        'invariants':separation}]
    spec['scene']['points']=[{'id':f'T{i+1}','xy':xy,'label':f'{i+1}'} for i,xy in enumerate(coords)]
    spec['scene']['handles']=[{'point':'T1','variables':[0,-1]},
                             {'point':'T2' if n==3 else 'T3','variables':[1,-1]}]
    # The second handle changes its x coordinate through parameter 1.
    spec['scene']['handles'][1]['variables']=[1,-1]
    for index,p in enumerate(lhs+rhs):
        spec['samples'].append({'id':'route_sample_'+str(index),'point':p})
    spec['traces']=[{'id':'lhs','points':lhs},{'id':'rhs','points':rhs},
                   {'id':'projection_jitter','points':[lhs[0],['-101/100',-1],['-99/100',-1],['-101/100',-1],lhs[-1]]}]
    spec['notes']=['Distinct fixed heights prevent actual marker collisions, including triple x projection ties.',
                   'Geometric event words are bound to the corner action, with adjacent rank and over/under certified by sign guards.',
                   'A simultaneous triple projection event has no arbitrarily chosen braid word.']
    return spec


def collision_control():
    spec=base('marker_exchange','Marker exchange · illegal straight line and legal detour',['u','v'],[[-2,2],[-2,2]])
    a=['u','v'];b=[['neg','u'],['neg','v']]
    separation=norm2(a,b)
    spec['walls']=[{'id':'horizontal_order','expr':'u','scale':1},{'id':'collision','expr':separation,'scale':1}]
    spec['facts']=[{'id':'A_left','guard':sg('horizontal_order',-1)},{'id':'A_right','guard':sg('horizontal_order',1)},
                   {'id':'illegal_collision','guard':sg('collision',0)}]
    spec['homotopies']=[{'id':'exchange','search':{'start':[-1,0],'end':[1,0],'subdivisions':4},
                        'invariants':[inv('markers_separated',separation)]}]
    spec['paths']=[path('naive_between',[[-1,0],[1,0]],[inv('markers_separated',separation)]),
                   path('detour',[[-1,0],[-1,1],[1,1],[1,0]],[inv('markers_separated',separation)])]
    spec['samples']=[{'id':'left','point':[-1,0]},{'id':'collision','point':[0,0]},{'id':'right','point':[1,0]}]
    spec['traces']=[{'id':'detour','points':spec['paths'][1]['vertices']}]
    spec['scene']['points']=[{'id':'A','xy':a,'label':'A'},{'id':'B','xy':b,'label':'B'}]
    spec['scene']['handles']=[{'point':'A','variables':[0,1]}]
    spec['notes']=['At t=1/2, straight exchange gives A=B=(0,0). An exact grid search synthesizes a legal one-waypoint detour from the endpoints alone.']
    return spec


def polygon_lp():
    vertices=[[-2,-1],[1,-1],[2,1],[0,2],[-2,1]]
    spec=base('polygon_lp','Polygon LP · objective fan and optimizer discontinuity',['u','v','t'],[[-3,3],[-3,3],[0,1]])
    scores=[add(mul('u',x),mul('v',y)) for x,y in vertices]
    for i,j in itertools.combinations(range(len(vertices)),2):
        scale=abs(vertices[i][0]-vertices[j][0])+abs(vertices[i][1]-vertices[j][1])
        spec['walls'].append({'id':f'g{i}_{j}','expr':sub(scores[i],scores[j]),'scale':scale})
    for i in range(len(vertices)):
        guard=allg(*(sg(f'g{min(i,j)}_{max(i,j)}',0,1 if i<j else -1) for j in range(len(vertices)) if j!=i))
        spec['facts'].append({'id':f'optimal_vertex_{i}','guard':guard})
        spec['scene']['points'].append({'id':f'V{i}','xy':vertices[i],'label':f'v{i}'})
        spec['scene']['points'].append({'id':f'Opt{i}','xy':vertices[i],'label':f'optimal v{i}','guard':guard})
    spec['scene']['polygons']=[{'id':'feasible_polygon','vertices':[f'V{i}' for i in range(len(vertices))]}]
    spec['scene']['points'] += [{'id':'objective','xy':['u','v'],'label':'c'},
                               {'id':'probe','xy':[add(-2,mul(3,'t')),-1],'label':'primal probe'}]
    spec['scene']['handles']=[{'point':'objective','variables':[0,1]}]
    x=add(-2,mul(3,'t')); probe_score=add(mul('u',x),mul('v',-1))
    optimal=[inv(f'optimality_gap_{i}',sub(probe_score,score),'>=') for i,score in enumerate(scores)]
    feasible=[inv('t_lower','t','>='),inv('t_upper',sub(1,'t'),'>=')]
    spec['homotopies']=[{'id':'optimal_face_motion','candidates':[{'vertices':[[0,-1,0],[0,-1,1]]}],
                        'invariants':optimal+feasible},
                       {'id':'forced_continuous_optimizer','candidates':[{'vertices':[['-1/4',-1,0],['1/4',-1,1]]}],
                        'invariants':optimal+feasible}]
    loop=[[2,1,'1/2'],[1,2,'1/2'],[-1,2,'1/2'],[-2,1,'1/2'],[-2,-1,'1/2'],[-1,-2,'1/2'],[1,-2,'1/2'],[2,-1,'1/2'],[2,1,'1/2']]
    spec['paths']=[path('normal_fan_loop',loop,feasible),path('zero_objective',[[1,1,'1/2'],[0,0,'1/2'],[-1,-1,'1/2']],feasible)]
    spec['samples']=[{'id':'direction_'+str(i),'point':p} for i,p in enumerate(loop[:-1])]+[{'id':'all_vertices_tied','point':[0,0,'1/2']}]
    spec['traces']=[{'id':'normal_fan_loop','points':loop},
       {'id':'optimality_delay','points':[['-1/4',-1,'1/2'],['1/32',-1,'1/2'],['-1/32',-1,'1/2'],['1/4',-1,'1/2']]}]
    spec['notes']=['Only tied maximizing scores define active normal-fan walls; other pairwise equalities are auxiliary cuts.',
                   'At c=(0,-1), the full bottom edge is optimal and supports a legal between path.',
                   'Across c1=0, a unique-vertex optimizer cannot move continuously while staying exactly optimal. Hysteresis labels can be nonoptimal.']
    return spec


def cubic():
    spec=base('cubic','Cubic coefficients · fold walls and triple-root cusp',['p','q'],[[-4,2],[-4,4]])
    disc=add(mul(4,['pow','p',3]),mul(27,sq('q')))
    spec['walls']=[{'id':'discriminant','expr':disc,'scale':27},{'id':'p_zero','expr':'p','scale':1},{'id':'q_zero','expr':'q','scale':1}]
    cusp=allg(sg('p_zero',0),sg('q_zero',0))
    spec['facts']=[{'id':'three_distinct_real_roots','guard':sg('discriminant',-1)},
                   {'id':'one_real_root','guard':sg('discriminant',1)},
                   {'id':'double_and_simple_root','guard':allg(sg('discriminant',0),{'not':cusp})},
                   {'id':'triple_root','guard':cusp}]
    spec['samples']=[{'id':'three','point':[-3,0]},{'id':'one','point':[1,1]},
                    {'id':'fold','point':[-3,2]},{'id':'cusp','point':[0,0]}]
    spec['paths']=[path('two_folds',[[-3,-3],[-3,3]]),path('cusp_crossing',[[1,0],[-1,0]]),
                   path('tangent_contact',[[-3,2],[-3,2]])]
    spec['homotopies']=[{'id':'constant_root_count_obstruction','candidates':[{'vertices':[[-3,0],[1,0]]}],
                        'invariants':[inv('three_distinct_roots',['neg',disc])]}]
    spec['traces']=[{'id':'fold_jitter','points':[[-3,1],[-3,'199/100'],[-3,'201/100'],[-3,'199/100'],[-3,3]]}]
    spec['scene']['points']=[{'id':'coefficient','xy':['p','q'],'label':'(p,q)'}]
    spec['scene']['handles']=[{'point':'coefficient','variables':[0,1]}]
    spec['notes']=['The discriminant is zero exactly when a repeated complex root exists; here real coefficients imply a repeated real root.',
                   'Root-count births/deaths are nonbijective transitions. A branch permutation cannot encode them.']
    return spec


def branch_cover():
    spec=base('branch_cover','Punctured plane · explicit finite-cover monodromy',['u','v'],[[-2,2],[-2,2]])
    radius=add(sq('u'),sq('v'))
    spec['walls']=[{'id':'x_zero','expr':'u','scale':1},{'id':'y_zero','expr':'v','scale':1},{'id':'branch_point','expr':radius,'scale':1}]
    spec['facts']=[{'id':'off_branch_point','guard':sg('branch_point',1)},
                   {'id':'branch_point','guard':sg('branch_point',0)},
                   {'id':'negative_ray_cut','guard':allg(sg('x_zero',-1),sg('y_zero',0))}]
    spec['event_rules']=[{'wall':'y_zero','before':sg('y_zero',1),'at':sg('x_zero',-1),'action':'turn'},
                         {'wall':'y_zero','before':sg('y_zero',-1),'at':sg('x_zero',-1),'action':'inverse_turn'}]
    loop=[[1,1],[-1,1],[-1,-1],[1,-1],[1,1]]
    spec['paths']=[path('one_turn',loop,[inv('avoid_origin',radius)]),
                   path('two_turns',loop+loop[1:],[inv('avoid_origin',radius)]),
                   path('reverse_turn',loop[::-1],[inv('avoid_origin',radius)]),
                   path('turn_and_reverse',loop+loop[-2::-1],[inv('avoid_origin',radius)]),
                   path('constant',[[1,1],[1,1]],[inv('avoid_origin',radius)])]
    spec['corners']=[{'id':'one_turn_two_sheets','kind':'finite_action','degree':2,
                     'generators':{'turn':[1,0],'inverse_turn':[1,0]},'inverses':[['turn','inverse_turn']],
                     'lhs':['turn'],'rhs':[],'expect':'different','lhs_path':'one_turn','rhs_path':'constant'},
                    {'id':'two_turns_two_sheets','kind':'finite_action','degree':2,
                     'generators':{'turn':[1,0],'inverse_turn':[1,0]},'inverses':[['turn','inverse_turn']],
                     'lhs':['turn','turn'],'rhs':[],'expect':'equal','lhs_path':'two_turns','rhs_path':'constant'},
                    {'id':'one_turn_three_sheets','kind':'finite_action','degree':3,
                     'generators':{'turn':[1,2,0],'inverse_turn':[2,0,1]},'inverses':[['turn','inverse_turn']],
                     'lhs':['turn'],'rhs':[],'expect':'different','lhs_path':'one_turn','rhs_path':'constant'},
                    {'id':'reverse_cancels_three_sheets','kind':'finite_action','degree':3,
                     'generators':{'turn':[1,2,0],'inverse_turn':[2,0,1]},'inverses':[['turn','inverse_turn']],
                     'lhs':['turn','inverse_turn'],'rhs':[],'expect':'equal','lhs_path':'turn_and_reverse','rhs_path':'constant'}]
    spec['samples']=[{'id':'start','point':[1,1]},{'id':'singular','point':[0,0]}]
    spec['homotopies']=[{'id':'puncture_avoidance','candidates':[{'vertices':[[1,1],[-1,-1]]},
                              {'vertices':[[1,1],[-1,1],[-1,-1]]}], 'invariants':[inv('avoid_origin',radius)]}]
    spec['traces']=[{'id':'one_turn','points':loop}]
    spec['scene']['points']=[{'id':'base','xy':['u','v'],'label':'base z'},
                            {'id':'origin','xy':[0,0],'label':'branch point'}]
    spec['scene']['handles']=[{'point':'base','variables':[0,1]}]
    spec['notes']=['The cut is a chart boundary, not a singularity of the cover away from zero.',
                   'A closed base loop changes the two-sheet branch bit; a three-sheet cover requires three distinguishable branch states.',
                   'Only the prescribed checked loops have certified path words; endpoint chamber lookup forgets their holonomy.']
    return spec


def main():
    destination=Path(__file__).resolve().parent/'worlds'
    destination.mkdir(exist_ok=True)
    specs=[delaunay(4),delaunay(5),strands(3),strands(4),collision_control(),polygon_lp(),cubic(),branch_cover()]
    for spec in specs:
        (destination/(spec['id']+'.json')).write_text(json.dumps(spec,indent=2)+'\n')
    print(json.dumps({'authored':[s['id'] for s in specs],'holdout_authored':False}))


if __name__=='__main__':main()
