"""Build disclosed controls. Holdout selection is deliberately absent."""
import json
from pathlib import Path
from worlds import build_worlds


def product_world():
    states = [{'id': f'{v}{r}', 'views': [v, [v, r]],
               'features': [{'v': v}, {'v': v, 'r': r}], 'metric': [v, r]}
              for v in (0, 1) for r in (0, 1)]
    return {'id': 'constant_complement', 'title': 'Nonbijective lawful lens · preserved complement',
            'domain': 'Four states (v,r); changing v preserves the complement r by the declared L1 metric.',
            'panes': [{'id':'base','label':'Projected value','marks':['v'],'targets':[0,1]},
                      {'id':'full','label':'Value and retained complement','marks':['v','r'],
                       'targets':[[0,0],[0,1],[1,0],[1,1]]}],
            'states':states, 'distance':{'kind':'l1'}}


def symmetry_control():
    ids = ['origin', 'left', 'right', 'center']
    views = [0, 1, 1, 1]
    action = {'origin':'origin','left':'right','right':'left','center':'center'}
    w = {'id':'unique_fixed_minimizer','title':'Unique symmetry-fixed minimizer among three nearest lifts',
         'domain':'Discrete distance; the involution exchanges left and right and fixes center.',
         'panes':[{'id':'base','marks':['v'],'targets':[0,1]},
                  {'id':'choice','marks':['choice'],'targets':ids}],
         'states':[{'id':a,'views':[v,a],'features':[{'v':v},{'choice':a}]} for a,v in zip(ids,views)],
         'distance':{'kind':'discrete'}, 'group':[]}
    for name, act in [('identity',{a:a for a in ids}),('reflection',action)]:
        w['group'].append({'id':name,'stateAction':act,
          'viewAction':[[[0,0],[1,1]],[[a,act[a]] for a in ids]],
          'markAction':[{'v':'v'},{'choice':'choice'}]})
    return w


def build_source():
    rectangle = {'A': [[1,0],[-1,0],[0,1],[0,-1]], 'b':[3,0,2,0], 'c':[1,1]}
    models = [
      {'id':'rectangle_unique','title':'Rectangle · unique optimal pair','model':rectangle},
      {'id':'rectangle_optimal_edge','title':'Rectangle · optimal primal edge','model':{**rectangle,'c':[1,0]}},
      {'id':'duplicate_constraints','title':'Duplicate constraints · dual optimal segment',
       'model':{'A':[[1,0],[1,0],[-1,0],[0,1],[0,-1]],'b':[3,3,0,2,0],'c':[1,1]}},
      {'id':'primal_infeasible','title':'Primal infeasible · dual unbounded',
       'model':{**rectangle,'b':[-1,0,2,0]}},
      {'id':'primal_unbounded','title':'Primal unbounded · dual infeasible',
       'model':{'A':[[-1,0],[0,-1]],'b':[0,0],'c':[1,1]}},
      {'id':'both_infeasible','title':'Both primal and dual infeasible',
       'model':{'A':[[1,0],[-1,0]],'b':[0,-1],'c':[0,1]}},
      {'id':'lower_dimensional','title':'Lower-dimensional feasible set and zero objective',
       'model':{**rectangle,'b':[0,0,1,0],'c':[0,0]}},
      {'id':'unconstrained_zero','title':'Whole plane · bounded zero objective',
       'model':{'A':[],'b':[],'c':[0,0]}},
      {'id':'slanted_polygon','title':'Slanted polygon · coupled constraint drag',
       'model':{'A':[[1,1],[-1,0],[0,-1],[1,0]],'b':[4,0,0,3],'c':[2,1]}},
    ]
    for item in models:
        item['dependency_indices'] = list(range(len(item['model']['A'])))
        item['nearest_queries'] = [{'x':[0,0], 'y':[0]*len(item['model']['A'])}]
    return {'schema':'q73-source-v1','worlds':build_worlds()+[product_world(),symmetry_control()],
            'lp_models':models}


if __name__ == '__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('output',nargs='?',default='fixtures/controls.json')
    args=p.parse_args();path=Path(args.output);path.parent.mkdir(parents=True,exist_ok=True)
    source=build_source();path.write_text(json.dumps(source,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'output':str(path),'finite_worlds':len(source['worlds']),
                      'states':sum(len(w['states']) for w in source['worlds']),
                      'lp_models':len(source['lp_models'])}))
