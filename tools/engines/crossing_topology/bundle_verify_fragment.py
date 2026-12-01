import json as bv_json


def bv_need(condition,message):
    if not condition:raise ValueError('bundle: '+message)


def bv_equal(a,b):
    return bv_json.dumps(a,sort_keys=True,separators=(',',':'))==bv_json.dumps(b,sort_keys=True,separators=(',',':'))


def bv_levi(fano,graph,bridge):
    pmap=bridge['point_vertices'];bmap=bridge['block_vertices']
    n=len(fano['points'])
    bv_need(len(pmap)==n and len(bmap)==len(fano['blocks']), 'bridge arity')
    bv_need(all(type(x) is int for x in pmap+bmap) and sorted(pmap+bmap)==list(range(graph['n'])),'bridge not a typed vertex bijection')
    pindex={p:i for i,p in enumerate(fano['points'])}
    expected={tuple(sorted([pmap[pindex[p]],bmap[j]])) for j,b in enumerate(fano['blocks']) for p in b['points']}
    bv_need(expected==set(map(tuple,graph['edges'])),'Levi bridge changes incidence')
    colors=graph['vertex_colors']
    bv_need(all(colors[v]==0 for v in pmap) and all(colors[v]==1 for v in bmap),'Levi bridge ignores point/line types')


def bv_induce(group,bridge):
    vertices=bridge['point_vertices'];inverse={v:i for i,v in enumerate(vertices)}
    return sorted([inverse[p[v]] for v in vertices] for p in group if all(p[v] in inverse for v in vertices))


def bv_spatial_group(graph,spatial):
    pts=spatial['points'];n=len(pts)
    distances=[[sum((pts[i][k]-pts[j][k])**2 for k in range(3)) for j in range(n)] for i in range(n)]
    return [p for p in graph['symmetry']['automorphisms'] if all(distances[i][j]==distances[p[i]][p[j]] for i in range(n) for j in range(n))]


def bv_expected_comparisons(c):
    fano=c['incidence'][0];graphs=c['graphs'];heawood=next(g for g in graphs if g['id']=='Heawood');readers=c['readers'];bridge=c['levi_bridge']
    rows=[]
    for i,v in enumerate(fano['realizations']):
        cost=readers[i]['workloads'][0]['result']['reader']
        rows.append({'id':v['id'],'costs':[v['intersection_counts']['unmarked_pair_crossings'],v['curved_count'],0,2,0,cost['scalar'],cost['scalar_plus_spatial']],
                     'laws':[],'symmetries':v['symmetry']['euclidean']['permutations'],
                     'source':{'kind':'incidence','id':fano['id'],'realization':v['id'],'symmetry_group':'Euclidean isometries'}})
    lc=readers[0]['workloads'][1]['result']['reader']
    for medium,count,genus,group in [('Levi_plane',heawood['planar']['claimed_crossings'],0,heawood['symmetry']['color_preserving_plane_automorphisms']),
                                   ('Levi_torus',0,heawood['surface']['genus'],heawood['symmetry']['color_preserving_surface_automorphisms'])]:
        rows.append({'id':medium,'costs':[count,0,genus,2,7,lc['scalar'],lc['scalar_plus_spatial']],
                     'laws':[],'symmetries':bv_induce(group,bridge),
                     'source':{'kind':'graph','id':'Heawood','symmetry_group':'typed cellular-map homeomorphisms'}})
    expected=[{'id':'Fano_media','subject':fano['id'],'cost_axes':['unmarked_crossings','curved_direct_supports','handles','ambient_dimension','missing_direct_line_supports','scalar_calls','spatial_calls'],'candidates':rows}]
    for g,s in zip(graphs,c['spatial_graphs']):
        rows=[{'id':'plane','costs':[g['planar']['claimed_crossings'],0,2],'laws':[],
               'symmetries':g['symmetry']['plane_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'plane-map homeomorphisms fixing outer face'}},
              {'id':'surface','costs':[0,g['surface']['genus'],2],'laws':[],
               'symmetries':g['symmetry']['surface_automorphisms'],'source':{'kind':'graph','id':g['id'],'symmetry_group':'surface-map homeomorphisms'}},
              {'id':'R3','costs':[0,0,3],'laws':[],'symmetries':bv_spatial_group(g,s),
               'source':{'kind':'spatial_graph','id':s['id'],'symmetry_group':'Euclidean isometries'}}]
        expected.append({'id':g['id']+'_media','subject':g['id'],'cost_axes':['nonvertex_crossings','handles','ambient_dimension'],'candidates':rows})
    ex={r['id']:r for r in c['braids']['examples']}
    pair=ex['B3_removable_R2_pair'];identity=ex['B3_identity']
    bv_need(pair['crossing_bounds']['exact'] and pair['crossing_bounds']['lower']==0 and identity['word']==[],'braid comparison lacks exact zero minimum')
    ledger=c['braids']['law_ledger']
    ambient={medium:[r['law'] for r in ledger if r.get('medium')==medium and r.get('tier')=='A' and 'law' in r]
             for medium in ['plane_signed_projection','spatial_geometric_braid']}
    rows=[{'id':'plane_R2_pair','costs':[pair['crossing_count'],2],'laws':ambient['plane_signed_projection'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_removable_R2_pair','symmetry_group':'pointwise-fixed labeled endpoints'}},
          {'id':'plane_identity','costs':[0,2],'laws':ambient['plane_signed_projection'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}},
          {'id':'spatial_identity','costs':[0,3],'laws':ambient['spatial_geometric_braid'],'symmetries':[[0,1,2]],
           'source':{'kind':'braid','id':'B3_identity','symmetry_group':'pointwise-fixed labeled endpoints'}}]
    expected.append({'id':'identity_braid_media','subject':'identity_in_B3','cost_axes':['removable_projection_crossing_excess','ambient_dimension'],'candidates':rows})
    return expected


def verify_bundle(c):
    bv_need(c['schema']=='q63.bundle.v1','unknown schema')
    bv_need(set(c)=={'schema','incidence','graphs','braids','levi_bridge','readers','spatial_graphs','finite_protocols','fano_motion','comparisons'},'unknown/missing bundle fields')
    bv_need([x['id'] for x in c['incidence']]==['fano_pg_2_2','affine_ag_2_3','pappus_9_3','desargues_10_3'],'missing incidence controls')
    bv_need([x['id'] for x in c['graphs']]==['K4','K5','K33','Heawood','MobiusKantor'],'missing graph controls')
    for i,geometry,prime in [(0,'projective_plane',2),(1,'affine_plane',3)]:
        record=c['incidence'][i]
        bv_need('sg_obstruction' in record and record['finite_model']['geometry']==geometry and record['finite_model']['modulus']==prime,'mandatory SG/finite geometry control missing')
    for i,n in [(0,4),(1,5)]:
        g=c['graphs'][i]
        bv_need(g['n']==n and g['edges']==[[u,v] for u in range(n) for v in range(u+1,n)],'complete-graph control changed')
    g=c['graphs'][2]
    bv_need(g['n']==6 and g['edges']==[[u,v] for u in range(3) for v in range(3,6)],'K3,3 control changed')
    mk=sorted({tuple(sorted(e)) for i in range(8) for e in [(i,(i+1)%8),(i,i+8),(i+8,8+(i+3)%8)]})
    bv_need(c['graphs'][4]['n']==16 and c['graphs'][4]['edges']==list(map(list,mk)),'Mobius-Kantor control changed')
    incidence_reports=[verify_incidence(x) for x in c['incidence']]
    graph_reports=[verify_graph(x) for x in c['graphs']]
    braid_report=verify_braid(c['braids'])
    fano=c['incidence'][0];heawood=c['graphs'][3]
    bv_levi(fano,heawood,c['levi_bridge'])
    bv_need(len(c['readers'])==len(fano['realizations']),'reader realization coverage')
    reader_reports=[]
    for i,row in enumerate(c['readers']):
        bv_need(row['realization']==fano['realizations'][i]['id'],'wrong reader realization')
        reader_reports.append(verify_incidence_readers(fano,row['workloads'],i))
    motion=verify_fano_motion(c['fano_motion'],fano)
    bv_need(len(c['spatial_graphs'])==len(c['graphs']),'spatial witness coverage')
    for s,g in zip(c['spatial_graphs'],c['graphs']):
        bv_need(s['n']==g['n'] and bv_equal(s['edges'],g['edges']) and s['id']==g['id']+'_R3','spatial witness changes subject')
        verify_spatial_graph(s)
    finite=[verify_protocol(x) for x in c['finite_protocols']]
    expected=bv_expected_comparisons(c)
    bv_need(len(c['comparisons'])==len(expected),'Pareto comparison coverage')
    comparisons=[]
    for actual,wanted in zip(c['comparisons'],expected):
        fields={k:v for k,v in actual.items() if k!='frontier'}
        bv_need(bv_equal(fields,wanted),'Pareto row not derived from verified domain records')
        comparisons.append(verify_pareto(actual))
    return {'status':'VERIFIED','schema':c['schema'],'incidence':incidence_reports,'graphs':graph_reports,
            'braids':braid_report,'readers':reader_reports,'finite_protocols':finite,'fano_motion':motion,
            'comparisons':comparisons,'spatial_graphs':len(c['spatial_graphs'])}
