#!/usr/bin/env python3
"""Q63 exact certificate analyzer and synthesizer. No external dependencies."""
import argparse
import itertools
import json
from pathlib import Path

import braid_generate
import graph_generate
import incidence_generate
import protocol
import fano_motion


def levi_bridge(incidence, graph):
    n=len(incidence['points']);pindex={p:i for i,p in enumerate(incidence['points'])}
    edge_set={tuple(sorted(e)) for e in graph['edges']}
    neighborhoods={frozenset(u if v==j else v for u,v in edge_set if j in (u,v)):j for j in range(n,2*n)}
    for perm in itertools.permutations(range(n)):
        line_vertices=[]
        for block in incidence['blocks']:
            neighbors=frozenset(perm[pindex[p]] for p in block['points'])
            if neighbors not in neighborhoods:break
            line_vertices.append(neighborhoods[neighbors])
        else:
            return {'point_vertices':list(perm),'block_vertices':line_vertices}
    raise ValueError('No typed Levi isomorphism')


def induced_group(group, bridge):
    vertices=bridge['point_vertices'];back={v:i for i,v in enumerate(vertices)}
    return sorted([back[p[v]] for v in vertices] for p in group if all(p[v] in back for v in vertices))


def spatial_graph(c):
    n=c['n'];points=[[i,i*i,i*i*i] for i in range(n)]
    return {'kind':'spatial_graph','id':c['id']+'_R3','n':n,'edges':c['edges'],
            'points':points,'crossings':0,'ambient_dimension':3}


def spatial_symmetries(graph, points):
    def d(a,b):return sum((x-y)**2 for x,y in zip(points[a],points[b]))
    return [p for p in graph['symmetry']['automorphisms'] if all(d(i,j)==d(p[i],p[j]) for i in range(len(points)) for j in range(i))]


def make_comparisons(incidences, graphs, readers, bridge, spatial):
    fano=incidences[0];heawood=next(g for g in graphs if g['id']=='Heawood');rows=[]
    for i,view in enumerate(fano['realizations']):
        reader=readers[i]['workloads'][0]['result']['reader']
        rows.append({'id':view['id'],'costs':[view['intersection_counts']['unmarked_pair_crossings'],view['curved_count'],0,2,0,reader['scalar'],reader['scalar_plus_spatial']],
                     'laws':[],'symmetries':view['symmetry']['euclidean']['permutations'],
                     'source':{'kind':'incidence','id':fano['id'],'realization':view['id'],'symmetry_group':'Euclidean isometries'}})
    lr=readers[0]['workloads'][1]['result']['reader']
    for medium,crossings,genus,group in [
        ('Levi_plane',heawood['planar']['claimed_crossings'],0,heawood['symmetry']['color_preserving_plane_automorphisms']),
        ('Levi_torus',0,heawood['surface']['genus'],heawood['symmetry']['color_preserving_surface_automorphisms'])]:
        rows.append({'id':medium,'costs':[crossings,0,genus,2,7,lr['scalar'],lr['scalar_plus_spatial']],
                     'laws':[],'symmetries':induced_group(group,bridge),
                     'source':{'kind':'graph','id':'Heawood','symmetry_group':'typed cellular-map homeomorphisms'}})
    comparisons=[{'id':'Fano_media','subject':fano['id'],
                  'cost_axes':['unmarked_crossings','curved_direct_supports','handles','ambient_dimension','missing_direct_line_supports','scalar_calls','spatial_calls'],
                  'candidates':rows,'frontier':protocol.pareto(rows)}]
    for g,s in zip(graphs,spatial):
        rows=[{'id':'plane','costs':[g['planar']['claimed_crossings'],0,2], 'laws':[],
               'symmetries':g['symmetry']['plane_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'plane-map homeomorphisms fixing outer face'}},
              {'id':'surface','costs':[0,g['surface']['genus'],2],'laws':[],
               'symmetries':g['symmetry']['surface_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'surface-map homeomorphisms'}},
              {'id':'R3','costs':[0,0,3],'laws':[],'symmetries':spatial_symmetries(g,s['points']),
               'source':{'kind':'spatial_graph','id':s['id'],'symmetry_group':'Euclidean isometries'}}]
        comparisons.append({'id':g['id']+'_media','subject':g['id'],
                            'cost_axes':['nonvertex_crossings','handles','ambient_dimension'],
                            'candidates':rows,'frontier':protocol.pareto(rows)})
    braid_rows=[{'id':'plane_R2_pair','costs':[2,2], 'laws':['far_commutativity'],'symmetries':[[0,1,2]],
                 'source':{'kind':'braid','id':'B3_removable_R2_pair','symmetry_group':'pointwise-fixed labeled endpoints'}},
                {'id':'plane_identity','costs':[0,2], 'laws':['far_commutativity'],'symmetries':[[0,1,2]],
                 'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}},
                {'id':'spatial_identity','costs':[0,3], 'laws':['far_commutativity','inverse_cancellation','Artin_R3'],'symmetries':[[0,1,2]],
                 'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}}]
    comparisons.append({'id':'identity_braid_media','subject':'identity_in_B3',
                        'cost_axes':['removable_projection_crossing_excess','ambient_dimension'],
                        'candidates':braid_rows,'frontier':protocol.pareto(braid_rows)})
    return comparisons


def finite_protocols():
    model={'states':[{'id':'x','semantic':'s','burden':2,'answer':0,'cues':[True,True,True]},
                     {'id':'y','semantic':'s','burden':1,'answer':0,'cues':[True,False,True]},
                     {'id':'z','semantic':'s','burden':0,'answer':0,'cues':[True,False,False]},
                     {'id':'w','semantic':'t','burden':1,'answer':1,'cues':[True,True,False]}],
           'moves':[['x','y'],['y','x']],'edits':[['x','w'],['x','y']],
           'scalar_probes':[[0,0,0,1],[1,0,0,1]],'spatial_probes':[[0,0,0,1]],'target':'x'}
    result=[{'id':'finite_move_sector','model':model,'result':protocol.analyze_protocol(model)}]
    for task in [0,1]:
        states=[{'id':str(a)+str(b),'semantic':str(a)+str(b),'burden':0,'answer':[a,b][task],
                 'cues':[a==1,b==1,True]} for a,b in itertools.product(range(2),repeat=2)]
        model={'states':states,'moves':[],'edits':[['11','01']],'scalar_probes':[[0,0,1,1],[0,1,0,1]],'spatial_probes':[],'target':'11'}
        result.append({'id':'warrant_task_'+str(task),'model':model,'result':protocol.analyze_protocol(model)})
    return result


def build():
    incidences=incidence_generate.generate_all()
    graphs=graph_generate.graph_generate_controls()['certificates']
    braid=braid_generate.braid_generate()
    bridge=levi_bridge(incidences[0],next(g for g in graphs if g['id']=='Heawood'))
    readers=[{'realization':r['id'],'workloads':protocol.incidence_readers(incidences[0],i)} for i,r in enumerate(incidences[0]['realizations'])]
    spatial=[spatial_graph(g) for g in graphs]
    return {'schema':'q63.bundle.v1','incidence':incidences,'graphs':graphs,'braids':braid,
            'levi_bridge':bridge,'readers':readers,'spatial_graphs':spatial,
            'finite_protocols':finite_protocols(),'fano_motion':fano_motion.certificate(),
            'comparisons':make_comparisons(incidences,graphs,readers,bridge,spatial)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path(__file__).with_name('reports')/'training.json')
    parser.add_argument('--graph',type=Path,help='synthesize an unlabelled simple connected graph from an input JSON')
    parser.add_argument('--crossing-budget',type=int,default=4)
    args=parser.parse_args()
    if args.graph:
        x=json.loads(args.graph.read_text())
        result=graph_generate.synthesize_graph(x['n'],x['edges'],x.get('vertex_colors'),x.get('id','anonymous'),args.crossing_budget)
    else:result=build()
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'written':str(args.output),'status':result.get('status','CERTIFICATE_PRODUCED')}))
    return 2 if result.get('status')=='UNKNOWN' else 0


if __name__=='__main__':raise SystemExit(main())
