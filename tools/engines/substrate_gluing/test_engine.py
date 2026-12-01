import copy
import importlib.util
import itertools
import json
import tempfile
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
if (HERE / 'engine.py').is_file():
    import engine
else:
    engine = None


def base_spec():
    return {'schema': 'q81-1', 'id': 'line_seam', 'title': 'Two line endpoints',
            'components': [
                {'id': 'L', 'family': 'order', 'states': ['o', 'a'],
                 'anchors': {'o': ['0', '0'], 'a': ['1', '0']}, 'order_edges': [['o', 'a']]},
                {'id': 'R', 'family': 'simplex', 'states': ['o', 'b'],
                 'anchors': {'o': ['0', '0'], 'b': ['1', '0']}, 'order_edges': [['o', 'b']],
                 'simplex': ['o', 'b']}],
            'interface': [{'id': 'origin', 'left': 'o', 'right': 'o'}],
            'bridges': [
                {'id': 'near', 'kind': 'explicit', 'maps': [
                    {'matrix': [[1, 0], [0, 1]], 'offset': [0, 0]},
                    {'matrix': [['1001/1000', 0], [0, '1001/1000']], 'offset': [0, 0]}],
                 'contract': 'similarity', 'reader_probes': []},
                {'id': 'opposite', 'kind': 'explicit', 'maps': [
                    {'matrix': [[1, 0], [0, 1]], 'offset': [0, 0]},
                    {'matrix': [[-1, 0], [0, -1]], 'offset': [0, 0]}],
                 'contract': 'similarity', 'reader_probes': []}],
            'queries': [{'id': 'order', 'semantic': 'order', 'native': ['coordinate_order'],
                         'local': True, 'external': True}]}


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(engine, 'The exact compiler has not been implemented')

    def test_scale_condition_does_not_bound_seam_margin(self):
        a = engine.analyze(base_spec())
        self.assertEqual([x['metrics']['mu'] for x in a['components']], ['1/2', '1/2'])
        self.assertEqual(a['candidates'][0]['condition_inf'], ['1', '1'])
        self.assertEqual(a['candidates'][0]['metrics']['delta2'], '1/1000000')
        self.assertEqual(a['candidates'][0]['metrics']['mu'], '1/2002')
        self.assertEqual(a['candidates'][1]['metrics']['mu'], '1/4')
        self.assertEqual(a['candidates'][1]['gain']['ratio'], '1001/2')

    def test_exact_collision_and_tie_are_not_hidden(self):
        s = base_spec(); s['bridges'][0]['maps'][1]['matrix'] = [[1, 0], [0, 1]]
        c = engine.certificate(s)
        self.assertEqual(c['analysis']['candidates'][0]['metrics']['mu'], '0')
        self.assertFalse(c['analysis']['candidates'][0]['eligible'])
        q = engine.query(s, c, [{'candidate': 'near', 'point': [1, 0]}])[0]
        self.assertEqual(q, {'ties': [1, 2], 'distance2': '0', 'selected': None})

    def test_common_scaling_has_no_normalized_gain(self):
        s = base_spec(); s['bridges'][1] = copy.deepcopy(s['bridges'][0]); s['bridges'][1]['id'] = 'scaled'
        for m in s['bridges'][1]['maps']:
            m['matrix'] = [[str(engine.Q(x) * 17) for x in row] for row in m['matrix']]
        a = engine.analyze(s)
        self.assertEqual(a['candidates'][1]['gain']['ratio'], '1')

    def test_pushout_kernel_bleed(self):
        s = base_spec(); s['interface'].append({'id': 'a', 'left': 'a', 'right': 'o'})
        a = engine.analyze(s)
        self.assertEqual(a['pushout']['bleed'], [[['o', 'a']], []])
        self.assertFalse(a['pushout']['faithful'])
        self.assertEqual(a['affine']['left_kernel_dim'], 1)
        self.assertEqual(a['affine']['right_kernel_dim'], 0)

    def test_declared_interface_saturation_is_separate(self):
        s = base_spec(); s['interface'].append({'id': 'again', 'left': 'o', 'right': 'o'})
        a = engine.analyze(s)
        self.assertTrue(a['pushout']['faithful']); self.assertFalse(a['pushout']['interface_exact'])
        s['interface_equivalence'] = [['origin', 'again']]
        self.assertTrue(engine.analyze(s)['pushout']['interface_exact'])

    def test_affine_pushout_dimension(self):
        a = engine.analyze(base_spec())
        self.assertEqual(a['affine'], {'relation_rank': 1, 'dimension': 4,
                          'left_kernel_dim': 0, 'right_kernel_dim': 0, 'faithful': True})

    def test_local_A_global_L_and_E(self):
        s = base_spec(); a = engine.analyze(s)
        self.assertEqual([c['ledger'][0]['tier'] for c in a['components']], ['A', 'A'])
        self.assertEqual(a['candidates'][0]['ledger'][0]['tier'], 'L')
        s['queries'][0]['local'] = False
        self.assertEqual(engine.analyze(s)['candidates'][0]['ledger'][0]['tier'], 'E')
        s['queries'][0]['external'] = False
        self.assertEqual(engine.analyze(s)['candidates'][0]['ledger'][0]['tier'], 'U')

    def test_exact_voronoi_Linf_formula(self):
        self.assertEqual(engine.metrics([[engine.Q(0),engine.Q(0)], [engine.Q(1),engine.Q(2)]])['rho'], '5/6')
        self.assertEqual(engine.metrics([[engine.Q(0),engine.Q(0)]])['mu'], '1')

    def test_holonomy_and_contractible_cocycle_differ(self):
        s=base_spec(); s['atlas']={'dimension': 1,'charts':['a','b','c'],'metric':'affine','faces':[],
            'edges':[{'id':'ab','source':'a','target':'b','matrix':[[2]],'offset':[0]},
                     {'id':'bc','source':'b','target':'c','matrix':[[3]],'offset':[0]},
                     {'id':'ca','source':'c','target':'a','matrix':[['1/5']],'offset':[0]}]}
        a=engine.analyze(s)['atlas']
        self.assertFalse(a['flat']); self.assertTrue(a['admissible']); self.assertEqual(a['minimum_block_count'],2)
        s['atlas']['faces']=[[{'edge':e,'reverse':False} for e in ['ab','bc','ca']]]
        self.assertFalse(engine.analyze(s)['atlas']['admissible'])
        s['atlas']['edges'][2]['matrix']=[['1/6']]
        a=engine.analyze(s)['atlas']; self.assertTrue(a['flat']); self.assertTrue(a['face_valid'])
        self.assertEqual(a['minimum_block_count'],1)

    def test_total_lens_counterexample_and_sequential_preservation(self):
        s=base_spec()
        good={'id':'p','states':['0a','0b','1a','1b','2a','2b'],'views':['0','1','2'],
              'get':[0,0,1,1,2,2],'put':[[2*v+i%2 for v in range(3)] for i in range(6)]}
        s['lenses']=[good, {'id':'id','states':['0','1','2'],'views':['0','1','2'],
                            'get':[0,1,2],'put':[[0,1,2]]*3}]
        s['sequential']=[{'id':'chain','first':0,'second':1}]
        a=engine.analyze(s)
        self.assertTrue(a['lenses'][0]['PutPut']); self.assertTrue(a['sequential'][0]['laws']['PutPut'])
        bad=copy.deepcopy(good); bad['put']=[[2*v+(i%2 if v==i//2 else 1-i%2) for v in range(3)] for i in range(6)]
        s['lenses']=[bad];s['sequential']=[]
        r=engine.analyze(s)['lenses'][0]
        self.assertTrue(r['GetPut']);self.assertTrue(r['PutGet']);self.assertFalse(r['PutPut'])
        self.assertEqual(r['witnesses']['PutPut'],[0,1,2])

    def test_empty_face_is_identity_and_self_loop_has_no_flat_partition(self):
        s=base_spec();s['atlas']={'dimension':1,'charts':['a'],'metric':'affine','faces':[[]],
            'edges':[{'id':'loop','source':'a','target':'a','matrix':[[2]],'offset':[0]}]}
        a=engine.analyze(s)['atlas']
        self.assertTrue(a['face_valid']);self.assertFalse(a['flat'])
        self.assertEqual(a['minimum_blocks'],[]);self.assertIsNone(a['minimum_block_count'])

    def test_reader_geometric_equality_saves_a_probe(self):
        s=base_spec();s['reader']={'cases':[], 'probes':[
            {'id':'x','kind':'coordinate','points':['0:u'],'axis':1},
            {'id':'y','kind':'coordinate','points':['1:v'],'axis':1},
            {'id':'eq','kind':'parallel','points':['0:o','0:u','1:o','1:v']}]}
        for x,y in itertools.product(range(2),repeat=2):
            s['reader']['cases'].append({'id':str(x)+str(y),'answer':int(x==y),
                'points':{'0:o':[0,0],'0:u':[1,x],'1:o':[0,0],'1:v':[1,y]}})
        for b in s['bridges']:b['reader_probes']=['x','y','eq']
        for c in engine.analyze(s)['candidates']:
            self.assertEqual(c['reader']['depth'],1);self.assertEqual(c['reader']['sequential_depth'],2)

    def test_frame_preconditioner_solves_actual_basis(self):
        s=base_spec()
        for c in s['components']:
            c['states'].append('z');c['anchors']['z']=[0,'1/1000']
        s['bridges']=[{'id':'frame','kind':'frame','contract':'affine','reader_probes':[],
            'maps':[{'frame':['o', c['states'][1],'z'],'matrix':[[1,0],[0,1]],'offset':[0,0]} for c in s['components']]}]
        s['bridges'][0]['maps'][1]['matrix']=[[-1,0],[0,-1]]
        a=engine.analyze(s)['candidates'][0]
        self.assertEqual(a['maps'][0]['matrix'],[['1','0'],['0','1000']])
        self.assertTrue(a['admitted'])
        s['components'][0]['anchors']['z']=[2,0]
        self.assertEqual(engine.analyze(s)['candidates'][0]['reasons'],['singular_frame'])

    def test_float_and_bad_state_are_rejected(self):
        s=base_spec();s['components'][0]['anchors']['a'][0]=0.1
        with self.assertRaises(ValueError):engine.analyze(s)

    def test_unknown_semantic_section_and_null_reader_rejected(self):
        s=base_spec();s['atlaz']={}
        with self.assertRaises(ValueError):engine.analyze(s)

    def test_order_reflection_detects_inconsistent_local_comparisons(self):
        s=base_spec();s['components'][0]['order_edges']=[]
        s['interface'].append({'id':'tip','left':'a','right':'b'})
        s['bridges'][0]['maps'][1]['matrix']=[[1,0],[0,1]]
        a=engine.analyze(s)
        self.assertEqual(a['pushout']['order_reflection'],[False,True])
        self.assertEqual(a['pushout']['order_reflection_witnesses'],[['o','a'],None])
        self.assertIn('order_extension',a['candidates'][0]['reasons'])

    def test_unmarked_continuous_point_can_collide_despite_positive_D2(self):
        s=base_spec();a=engine.analyze(s);c=a['candidates'][0]
        self.assertEqual(c['metrics']['mu'],'1/2002')
        self.assertFalse(c['continuous']['faithful'])
        self.assertEqual(c['continuous']['mark_collisions'][0]['barycentric'],['1/1001','1000/1001'])
        self.assertIn('continuous_collision',c['reasons'])
        self.assertTrue(a['candidates'][1]['continuous']['faithful'])

    def test_continuous_segments_meet_at_unmarked_point(self):
        s=base_spec();s['components'][0]['anchors']={'o':[-1,0],'a':[1,0]};s['components'][0]['simplex']=['o','a']
        s['components'][1]['anchors']={'o':[0,-1],'b':[0,1]};s['interface']=[]
        s['bridges'][0]['maps'][1]['matrix']=[[1,0],[0,1]]
        c=engine.analyze(s)['candidates'][0]
        self.assertEqual(c['continuous']['mark_collisions'],[])
        self.assertEqual(c['continuous']['hull_intersection'],{'vertices':[['0','0']],'dimension':0,'allowed':False})
        self.assertFalse(c['admitted'])

    def test_selected_flat_blocks_receive_independent_gauges(self):
        s=base_spec();s['atlas']={'dimension':1,'charts':['A','B','C'],'metric':'affine','faces':[],
            'edges':[{'id':n,'source':u,'target':v,'matrix':[[k]],'offset':[0]} for n,u,v,k in
                     [('ab1','A','B',1),('ab2','A','B',2),('ac1','A','C',1),('ac2','A','C',2),('bc','B','C',3)]]}
        a=engine.analyze(s)['atlas'];self.assertEqual(a['minimum_blocks'],[['A'],['B','C']])
        self.assertEqual(a['block_gauges'][2],{'chart':'C','block':1,'matrix':[['1/3']],'offset':['0']})
        self.assertEqual(a['block_bridges'][2]['matrix'],[['1/3']])

    def test_strict_pair_indices_and_duplicate_JSON_keys(self):
        import worlds
        s=worlds.world3();s['couplings'][0]['view_pairs'][0]=[False,False]
        with self.assertRaises(ValueError):engine.analyze(s)
        s=base_spec();s['interface_equivalence']={}
        with self.assertRaises(ValueError):engine.analyze(s)
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'ambiguous.json';p.write_text('{"schema":1,"schema":2}')
            with self.assertRaises(ValueError):engine.load_json(p)

    def test_malformed_declarations_and_orphan_queries(self):
        for change in ('null_component','unicode_digit','empty_id'):
            s=base_spec()
            if change=='null_component':s['components'][0]=None
            elif change=='unicode_digit':s['components'][0]['anchors']['a'][0]='١'
            else:s['id']=''
            with self.subTest(change=change),self.assertRaises(ValueError):engine.analyze(s)
        s=base_spec();c=engine.certificate(s)
        with self.assertRaises(ValueError):engine.query(s,c,[{'candidate':'near','point':[0,0],'state':0}])
        s=base_spec();s['reader']=None
        with self.assertRaises(ValueError):engine.analyze(s)
        s=base_spec();s['interface'][0]['left']='missing'
        with self.assertRaises(ValueError):engine.analyze(s)


if __name__=='__main__':unittest.main()
