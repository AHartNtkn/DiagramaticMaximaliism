"""Example linked-view specifications. No special cases are used by the compiler."""
from copy import deepcopy
from itertools import combinations


def finite_trace(repaired=False):
    W = ['a0','a1','b0','b1','c']
    brief = {'kind':'finite', 'name':'repaired-trace' if repaired else 'incompatible-trace',
             'W':W, 'V':['A','B','C'],
             'p':dict(zip(W,['A','A','B','B','C'])),
             'edits':{'e':{'a0':'b0'},'f':{'b1':'c', **({'b0':'c'} if repaired else {})}},
             'source_readings':{'identity':{w:w for w in W}},
             'target_readings':{'name':{v:v for v in ['A','B','C']}},
             'tasks':{'source':['identity'],'target':['identity'],'retain':['identity'],'exact':True},
             'lifts':{}}
    return {'kind':'finite','brief':brief,'previews':[
        {'start':{'target':'A'},'script':['e','f'],'requested':['A','B','C']},
        {'start':{'selected':'a1'},'script':['e','f'],'requested':None},
        {'start':{'target':'B'},'script':['f'],'requested':['B','C']}], 'requests':[]}


def pointed_subsets():
    sets = [tuple(c) for size in range(1,4) for c in combinations([1,2,3],size)]
    target = lambda S: ''.join(map(str,S))
    witness = lambda S,i: target(S)+'@'+str(i)
    W = [witness(S,i) for S in sets for i in S]
    V = [target(S) for S in sets]
    p = {witness(S,i):target(S) for S in sets for i in S}
    edits = {'choose:'+str(j):{witness(S,i):witness(S,j) for S in sets if j in S for i in S}
             for j in [1,2,3]}
    pairs = [[witness(S,i),witness(T,j)] for S in sets for i in S for T in sets for j in T
             if (j == i if i in T else True)]
    b = {'kind':'finite','name':'pointed-nonempty-subsets','W':W,'V':V,'p':p,'edits':edits,
         'source_readings':{'chosen':{witness(S,i):'atom:'+str(i) for S in sets for i in S}},
         'target_readings':{'cardinality':{target(S):len(S) for S in sets},
                            **{'has:'+str(j):{target(S):j in S for S in sets} for j in [1,2,3]}},
         'tasks':{'source':['chosen'],'target':['chosen'],'retain':['chosen'],'exact':True},
         'lifts':{'retarget':pairs,'blocked':[]},'relabellings':[]}
    for permutation in [{1:2,2:1,3:3},{1:1,2:3,3:2}]:
        rename_set = lambda S: tuple(sorted(permutation[i] for i in S))
        b['relabellings'].append({
            'W':{witness(S,i):witness(rename_set(S),permutation[i]) for S in sets for i in S},
            'V':{target(S):target(rename_set(S)) for S in sets},
            'edits':{'choose:'+str(i):'choose:'+str(permutation[i]) for i in [1,2,3]},
            'target_readings':{'cardinality':'cardinality',
                               **{'has:'+str(i):'has:'+str(permutation[i]) for i in [1,2,3]}},
            'values':{'chosen':{'atom:'+str(i):'atom:'+str(permutation[i]) for i in [1,2,3]}}})
    return {'kind':'finite','brief':b,
            'previews':[{'start':{'selected':'12@1'},'script':['choose:2','choose:3'],'requested':None}],
            'lift_previews':[{'start_target':'12','lift':'retarget','target':'23'},
                             {'start_target':'12','lift':'blocked','target':'23'}],
            'requests':[
                {'source':'1@1','lift':'retarget','target':'23','choice':None},
                {'source':'12@1','lift':'retarget','target':'13','choice':None},
                {'source':'1@1','lift':'retarget','target':'2','choice':None},
                {'source':'1@1','lift':'retarget','target':'23','choice':'23@3'},
                {'source':'1@1','lift':'blocked','target':'23','choice':None}]}


BINARY = {'A':['0','1'],'B':['0','1'],'q':{'0':'0','1':'1'},
          'edits':{'up':{'0':'1'},'down':{'1':'0'},'flip':{'0':'1','1':'0'}},
          'readings':{'bit':{'0':'0','1':'1'}}}


REFINED = {'A':['a0','a1','b'],'B':['A','B'],'q':{'a0':'A','a1':'A','b':'B'},
           'edits':{'reveal':{'a0':'b'},'reset':{'b':'a1'},'swap':{'a0':'a1','a1':'a0'}},
           'readings':{'local-identity':{'a0':'a0','a1':'a1','b':'b'},
                       'is-hidden-one':{'a0':False,'a1':True,'b':False}}}


def all_specs():
    specs = {'trace-impossible':finite_trace(), 'trace-repaired':finite_trace(True),
             'nonproduct':pointed_subsets(),
             'binary-preview':{'kind':'uniform','seed':BINARY,'n':4,'start_hist':[2,2],
                 'script':[[0,'up'],[1,'down']], 'requested':[[2,2],[1,3],[2,2]],
                 'selected':['0','1','0','1']},
             'binary-failure':{'kind':'uniform','seed':BINARY,'n':4,'start_hist':[2,2],
                 'script':[[0,'up'],[0,'up']], 'requested':None,'selected':None},
             'binary-large':{'kind':'uniform','seed':BINARY,'n':64,'start_hist':[32,32],
                 'script':[[0,'up'],[1,'down'],[0,'down'],[1,'up']],
                 'requested':[[32,32],[31,33],[32,32],[33,31],[32,32]],'selected':None},
             'refined-local':{'kind':'uniform','seed':REFINED,'n':5,'start_hist':[3,2],
                 'script':[[0,'reveal'],[0,'reset'],[0,'reveal']],
                 'requested':None,'selected':['a0','a1','a0','b','b']}}
    count = {'kind':'finite','name':'count-only','W':['00','01','10','11'],'V':['0','1','2'],
             'p':{'00':'0','01':'1','10':'1','11':'2'},'edits':{},'source_readings':{},
             'target_readings':{'count':{'0':0,'1':1,'2':2}},
             'tasks':{'source':[],'target':[],'retain':[],'exact':False},'lifts':{}}
    specs['count-only'] = {'kind':'finite','brief':count,'previews':[],'requests':[]}
    one = deepcopy(count)
    one['name']='count-with-position-readings-and-retention'
    one['source_readings']={str(i):{w:int(w[i]) for w in one['W']} for i in range(2)}
    one['tasks']={'source':['0','1'],'target':['0','1'],'retain':['0','1'],'exact':True}
    one['lifts']={'increase':[[x,y] for x in one['W'] for y in one['W']
                            if sum(a != b for a,b in zip(x,y)) == 1 and y.count('1') == x.count('1')+1]}
    specs['count-retained']={'kind':'finite','brief':one,'previews':[], 'requests':[
        {'source':'00','lift':'increase','target':'1','choice':None},
        {'source':'01','lift':'increase','target':'2','choice':None}]}
    return specs
