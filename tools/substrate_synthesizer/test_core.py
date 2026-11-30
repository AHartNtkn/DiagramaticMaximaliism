import copy
import itertools
import pathlib
import sys
import unittest

PACKAGE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(PACKAGE))
try:
    import core
except ModuleNotFoundError:
    core = None


def task(expression, variables=()):
    return {'id': 't', 'variables': list(variables), 'expression': expression}


def variable(name='x', sort=0):
    return {'id': name, 'sort': sort}


def atom(name='x'):
    return {'var': name}


def geom(nodes=(), edges=(), cells=()):
    return {'nodes': list(nodes), 'edges': list(edges), 'cells': list(cells)}


def cell(key, value):
    return {'key': key, 'x': 0, 'y': 0, 'value': value}


def node(key, x=0, y=0):
    return {'key': key, 'x': x, 'y': y}


def edge(a,b):
    return {'a': a, 'b': b}


def scene(kind, geometry, rels=(), ops=(), data=None):
    return {'id': 0, 'substrate': kind, 'focus': {'sorts': [0], 'relations': list(rels), 'operations': list(ops)}, 'data': data or {}, 'geometry': geometry}


class CoreContract(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(core, 'core.py must implement the declared API')

    def raw(self):
        return {'sorts': [{'id': 'left', 'elements': ['a','b']}, {'id': 'right', 'elements': ['a','b']}],
                'relations': [{'id': 'r', 'sorts': ['left','right'], 'tuples': [['a','a'],['a','b'],['b','b']]}],
                'operations': [], 'tasks': [task({'rel': {'symbol': 'r', 'args': [{'const': {'sort':'left','element':'b'}}, {'const': {'sort':'right','element':'a'}}]}})]}

    def test_canonical_tables_ignore_ids_and_orders(self):
        raw=self.raw()
        S,maps,tasks=core.normalize(raw)
        self.assertEqual(S, {'sizes':[2,2], 'relations':[{'sorts':[0,1],'tuples':[[0,0],[0,1],[1,0]]}], 'operations':[]})
        renamed={'sorts':[{'id':'z','elements':['q','p']},{'id':'y','elements':['n','m']}],
                 'relations':[{'id':'opaque','sorts':['y','z'],'tuples':[['n','q'],['m','q'],['m','p']]}],
                 'operations':[], 'tasks':[task({'rel':{'symbol':'opaque','args':[{'const':{'sort':'y','element':'n'}},{'const':{'sort':'z','element':'p'}}]}})]}
        S2,_,tasks2=core.normalize(renamed)
        self.assertEqual(S,S2)
        self.assertEqual(core.evaluate_tasks(S,tasks)[0]['answers'],[False])
        self.assertEqual(core.evaluate_tasks(S2,tasks2)[0]['answers'],[False])

    def test_rejects_schema_duplicates_extra_keys_and_unknown_terms(self):
        variants=[]
        a=self.raw();a['renderer']='matrix';variants.append(a)
        a=self.raw();a['relations'][0]['tuples'].append(['a','a']);variants.append(a)
        a=self.raw();a['sorts'][0]['elements']=['a','a'];variants.append(a)
        a=self.raw();a['tasks'][0]['expression']={'oracle':True};variants.append(a)
        a=self.raw();a['tasks'][0]['expression']={'eq':[{'const':{'sort':'left','element':'a'}},{'const':{'sort':'right','element':'a'}}]};variants.append(a)
        a=self.raw();a['tasks'][0]['expression']={'leq':[{'const':{'sort':'left','element':'a'}},{'const':{'sort':'left','element':'a'}}]};variants.append(a)
        for raw in variants:
            with self.subTest(raw=raw),self.assertRaises(ValueError):core.normalize(raw)

    def test_size_and_permutation_limits_are_enforced(self):
        raw={'sorts':[{'id':'a','elements':[str(x) for x in range(9)]}], 'relations':[], 'operations':[], 'tasks':[task({'and':[]})]}
        with self.assertRaises(ValueError):core.normalize(raw)
        raw['sorts']=[{'id':name,'elements':[str(x) for x in range(6)]} for name in ['a','b']]
        with self.assertRaises(ValueError):core.normalize(raw)

    def assert_pipeline_invariant(self, raw, changed):
        from checker import check
        from synth import synthesize
        first, second = synthesize(raw), synthesize(changed)
        self.assertTrue(check(raw, first)['accepted'])
        self.assertTrue(check(changed, second)['accepted'])
        for key in ['normalized', 'structural', 'quality', 'comparisons']:
            self.assertEqual(first[key], second[key], key)
        return first, second

    def test_task_selects_same_equivalent_sort_after_declaration_reversal(self):
        raw = {
            'sorts': [{'id':'a','elements':['x','y']}, {'id':'b','elements':['p','q']}],
            'relations': [],
            'operations': [
                {'id':'f','inputs':['a'],'output':'a','table':[{'args':['x'],'value':'y'},{'args':['y'],'value':'x'}]},
                {'id':'g','inputs':['b'],'output':'b','table':[{'args':['p'],'value':'q'},{'args':['q'],'value':'p'}]}],
            'tasks': [task({'op':{'symbol':'f','args':[atom('v')]}},[variable('v','a')])],
        }
        changed = copy.deepcopy(raw)
        changed['sorts'].reverse()
        changed['operations'].reverse()
        first, second = self.assert_pipeline_invariant(raw, changed)
        self.assertEqual(first['tasks'], second['tasks'])
        self.assertEqual(first['tasks'][0]['variables'][0]['sort'], 0)

    def test_duplicate_operation_symbols_follow_task_references(self):
        raw = {'sorts':[{'id':'a','elements':['x','y']}], 'relations':[],
               'operations': [{'id':name,'inputs':['a'],'output':'a',
                               'table':[{'args':['x'],'value':'y'},{'args':['y'],'value':'x'}]}
                              for name in ['f','g']],
               'tasks':[task({'op':{'symbol':'g','args':[atom()]}},[variable('x','a')])]}
        changed = copy.deepcopy(raw)
        changed['operations'].reverse()
        first, second = self.assert_pipeline_invariant(raw, changed)
        self.assertEqual(first['tasks'], second['tasks'])
        self.assertEqual(first['tasks'][0]['expression']['op']['symbol'], 0)
        self.assertEqual(len(first['normalized']['operations']), 2)

    def test_duplicate_relation_symbols_follow_task_references(self):
        raw = {'sorts':[{'id':'a','elements':['x','y']}], 'operations':[],
               'relations':[{'id':name,'sorts':['a','a'],'tuples':[['x','y']]} for name in ['r','s']],
               'tasks':[task({'rel':{'symbol':'s','args':[atom('u'),atom('v')]}},
                             [variable('u','a'),variable('v','a')])]}
        changed = copy.deepcopy(raw)
        changed['relations'].reverse()
        first, second = self.assert_pipeline_invariant(raw, changed)
        self.assertEqual(first['tasks'], second['tasks'])
        self.assertEqual(first['tasks'][0]['expression']['rel']['symbol'], 0)
        self.assertEqual(len(first['normalized']['relations']), 2)

    def test_selected_constant_breaks_only_structural_ties(self):
        raw = {'sorts':[{'id':'a','elements':['x','y','z','w']}], 'operations':[],
               'relations':[{'id':'r','sorts':['a','a'],
                             'tuples':[[a,b] for a,b in [('x','y'),('y','x'),('y','z'),('z','y'),('z','w'),('w','z')]]}],
               'tasks':[task({'distance':{'symbol':'r','args':[atom('v'),{'const':{'sort':'a','element':'x'}}]}},
                             [variable('v','a')])]}
        changed = copy.deepcopy(raw)
        changed['sorts'][0]['elements'].reverse()
        changed['relations'][0]['tuples'].reverse()
        first, second = self.assert_pipeline_invariant(raw, changed)
        self.assertEqual(first['tasks'], second['tasks'])
        other_task = copy.deepcopy(raw)
        other_task['tasks'][0]['expression']['distance']['args'][1]['const']['element']='y'
        from synth import synthesize
        other = synthesize(other_task)
        self.assertEqual(first['normalized'], other['normalized'])
        self.assertEqual(first['structural'], other['structural'])

    def test_alpha_renaming_and_all_mathematical_array_permutations(self):
        from test_pipeline import relabel_and_permute
        raw = {'sorts':[{'id':'a','elements':['x','y']}, {'id':'b','elements':['p','q']}],
               'relations':[],
               'operations':[{'id':name,'inputs':[sort],'output':sort,
                              'table':[{'args':[a],'value':b},{'args':[b],'value':a}]}
                             for name,sort,a,b in [('f','a','x','y'),('g','b','p','q'),('h','a','x','y')]],
               'tasks':[task({'eq':[{'op':{'symbol':'h','args':[atom('v')]}},
                                   {'const':{'sort':'a','element':'x'}}]},[variable('v','a')])]}
        for seed in range(8):
            changed = relabel_and_permute(raw, seed)
            changed['tasks'][0]['id']='irrelevant_'+str(seed)
            changed['tasks'][0]['variables'][0]['id']='binder_'+str(seed)
            changed['tasks'][0]['expression']['eq'][0]['op']['args'][0]={'var':'binder_'+str(seed)}
            first, second = self.assert_pipeline_invariant(raw, changed)
            left = copy.deepcopy(first['tasks'][0]); right = copy.deepcopy(second['tasks'][0])
            left.pop('id'); right.pop('id')
            right['variables'][0]['id']='v'
            right['expression']['eq'][0]['op']['args'][0]={'var':'v'}
            self.assertEqual(left,right)

    def test_eager_partial_operations_and_shadowing(self):
        S={'sizes':[2],'relations':[],'operations':[{'inputs':[0],'output':0,'table':[{'args':[0],'value':1}]}]}
        inner={'op':{'symbol':0,'args':[atom()]}}
        nested={'op':{'symbol':0,'args':[inner]}}
        t=task({'eq':[nested,nested]},[variable()])
        result=core.evaluate_tasks(S,[t])[0]
        self.assertEqual(result['answers'],[True,True]);self.assertEqual(result['costs'],[4,2])
        t=task({'forall':{'var':'x','sort':0,'body':{'exists':{'var':'x','sort':0,'body':{'eq':[atom(),atom()]}}}}},[variable()])
        self.assertEqual(core.evaluate_tasks(S,[t])[0]['answers'],[True,True])

    def test_nullary_and_heterogeneous_tables(self):
        raw={'sorts':[{'id':'s','elements':['a']},{'id':'t','elements':['b','c']}],
             'relations':[{'id':'r','sorts':[],'tuples':[[]]}],
             'operations':[{'id':'f','inputs':[],'output':'t','table':[{'args':[],'value':'c'}]}],
             'tasks':[task({'and':[{'rel':{'symbol':'r','args':[]}},{'eq':[{'op':{'symbol':'f','args':[]}},{'const':{'sort':'t','element':'c'}}]}]})]}
        S,_,ts=core.normalize(raw)
        self.assertEqual(core.evaluate_tasks(S,ts)[0]['answers'],[True])
        self.assertEqual(core.evaluate_tasks(S,ts)[0]['costs'],[2])

    def test_all_incidence_substrates_read_geometry(self):
        tuples=[[0,0],[1,0],[1,1]]
        S={'sizes':[2,2], 'relations':[{'sorts':[0,1],'tuples':tuples}], 'operations':[]}
        matrix=scene('incidence_matrix',geom(cells=[cell(['relation',0,p,q],[p,q] in tuples) for p,q in itertools.product(range(2),repeat=2)]),rels=[0])
        bipartite=scene('bipartite',geom(nodes=[node(['row',p]) for p in range(2)]+[node(['column',q]) for q in range(2)],edges=[edge(['row',p],['column',q]) for p,q in tuples]),rels=[0])
        hasse=scene('concept_hasse',geom(nodes=[node(['concept',i]) for i in range(2)],edges=[edge(['concept',0],['concept',1])],cells=[cell(['point_anchor',0],1),cell(['point_anchor',1],0),cell(['column_anchor',0],1),cell(['column_anchor',1],0)]),rels=[0])
        row=task({'row_leq':{'symbol':0,'args':[atom('x'),atom('y')]}},[variable('x'),variable('y')])
        closure=task({'adherence':{'symbol':0,'args':[atom('x'),atom('A')]}},[variable('x'),{'id':'A','subsets':0}])
        closure['id']='closure'
        for drawing,mult in [(matrix,1),(bipartite,1),(hasse,3)]:
            r,c=core.evaluate_tasks(S,[row,closure],drawing)
            self.assertEqual(r['answers'],[True,True,False,True]);self.assertEqual(r['costs'],[4*mult]*4)
            self.assertEqual(c['answers'],[False,True,True,True,False,False,True,True])
            self.assertEqual(c['costs'],[2*mult,4*mult,4*mult,6*mult]*2)
        altered=copy.deepcopy(matrix);altered['geometry']['cells'][3]['value']=False
        self.assertNotEqual(core.evaluate_tasks(S,[row],altered)[0]['answers'],core.evaluate_tasks(S,[row])[0]['answers'])

    def test_all_operation_substrates_read_geometry(self):
        S={'sizes':[4], 'relations':[], 'operations':[{'inputs':[0,0],'output':0,'table':[{'args':[a,b],'value':a^b} for a,b in itertools.product(range(4),repeat=2)]}]}
        t=task({'op':{'symbol':0,'args':[atom('x'),atom('y')]}},[variable('x'),variable('y')])
        table=scene('operation_table',geom(cells=[cell(['op',0,a,b],a^b) for a,b in itertools.product(range(4),repeat=2)]),ops=[0])
        product=scene('product_grid',geom(nodes=[node(['element',0,a],120+70*(a%2),100+70*(a//2)) for a in range(4)],cells=[cell(['factor',k,0,a,b],a^b) for k in range(2) for a,b in itertools.product(range(2),repeat=2)]),ops=[0])
        fibres=scene('quotient_fibres',geom(nodes=[node(['element',0,a]) for a in range(4)]+[node(['class',a]) for a in range(2)]+[node(['application',0,a,b]) for a,b in itertools.product(range(4),repeat=2)],edges=[edge(['application',0,a,b],['element',0,a^b]) for a,b in itertools.product(range(4),repeat=2)]+[edge(['class',a%2],['element',0,a]) for a in range(4)],cells=[cell(['quotient',0,a,b],a^b) for a,b in itertools.product(range(2),repeat=2)]),ops=[0])
        for drawing,cost in [(table,1),(product,5),(fibres,5)]:
            r=core.evaluate_tasks(S,[t],drawing)[0]
            self.assertEqual(r['answers'],[a^b for a,b in itertools.product(range(4),repeat=2)])
            self.assertEqual(r['costs'],[cost]*16)
        table['geometry']['cells'][0]['value']=3
        self.assertEqual(core.evaluate_tasks(S,[t],table)[0]['answers'][0],3)

    def test_all_graph_substrates_and_unsupported(self):
        S={'sizes':[3], 'relations':[{'sorts':[0,0],'tuples':[[0,1],[1,0],[1,2],[2,1]]}], 'operations':[]}
        ts=[task({kind:{'symbol':0,'args':[atom('x'),atom('y')]}},[variable('x'),variable('y')]) for kind in ['distance','rel']]
        ts[1]['id']='adjacency'
        nodelink=scene('node_link',geom(nodes=[node(['vertex',a]) for a in range(3)],edges=[edge(['vertex',0],['vertex',1]),edge(['vertex',1],['vertex',2])]),rels=[0])
        cut=scene('cut_panel',geom(cells=[cell(['bit',a,k],[[0,0],[1,0],[1,1]][a][k]) for a in range(3) for k in range(2)]),rels=[0])
        panel=scene('distance_panel',geom(cells=[cell(['distance',a,b],abs(a-b)) for a,b in itertools.product(range(3),repeat=2)]),rels=[0])
        for drawing,dcost,rcost in [(nodelink,3,1),(cut,4,4),(panel,1,1)]:
            d,r=core.evaluate_tasks(S,ts,drawing)
            self.assertEqual(d['answers'],[0,1,2,1,0,1,2,1,0]);self.assertEqual(d['costs'],[dcost]*9)
            self.assertEqual(r['answers'],[False,True,False,True,False,True,False,True,False]);self.assertEqual(r['costs'],[rcost]*9)
        missing=copy.deepcopy(nodelink);missing['focus']['relations']=[]
        self.assertEqual(core.evaluate_tasks(S,ts,missing)[0],{'task':0,'answers':None,'costs':None,'cases':9,'unsupported':True})
        directed=copy.deepcopy(S);directed['relations'][0]['tuples']=[[0,1],[1,2]]
        self.assertTrue(core.evaluate_tasks(directed,ts)[0]['unsupported'])


if __name__=='__main__':
    unittest.main(verbosity=2)
