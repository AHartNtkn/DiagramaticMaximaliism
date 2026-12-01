"""Independent checker tests: exact mathematics and hostile input behavior."""
import importlib.util
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

HERE = pathlib.Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('q74_checker_test_target', HERE / 'checker.py')
CHECKER = None
if (HERE / 'checker.py').exists():
    CHECKER = importlib.util.module_from_spec(SPEC)
    SPEC.loader.exec_module(CHECKER)


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(CHECKER, 'Independent checker implementation is not present')
        self.c = CHECKER

    def test_canonical_rationals(self):
        for s in ('0', '-3', '2/7', '-19/11'):
            self.assertEqual(str(self.c.rat(s)), s)

    def test_polygon_deceptive_pairs_must_be_strict(self):
        claim={'schema':'q74-claim-v1','kind':'polygons','id':'thin-start','title':'Thin start',
               'bound':'3','parameter':['-1','1'],'deceptive':'0','search_height':1,
               'polygons':[[['1','0','0','0']],[['-1','0','0','0']],[]]}
        with self.assertRaises(self.c.CheckError): self.c.parse_claim(claim)

    def test_polygon_custom_row_limit(self):
        claim={'schema':'q74-claim-v1','kind':'polygons','id':'too-many','title':'Too many',
               'bound':'3','parameter':['-1','1'],'deceptive':'0','search_height':1,
               'polygons':[[['1','0','1','0']]*9,[],[]]}
        with self.assertRaises(self.c.CheckError): self.c.parse_claim(claim)

    def test_reject_noncanonical_rationals(self):
        for s in ('00', '-0', '2/2', '+1', '1.0', '01/2', '0/5', '1/-2', ' 1', 1, True):
            with self.subTest(s=s), self.assertRaises(self.c.CheckError):
                self.c.rat(s)

    def test_duplicate_json_keys(self):
        with self.assertRaises(self.c.CheckError):
            self.c.loads('{"x":1,"x":2}')

    def test_float_and_nonfinite_json_rejected(self):
        for s in ('{"x":1.0}', '{"x":1e4}', '{"x":NaN}', '{"x":Infinity}'):
            with self.subTest(s=s), self.assertRaises(self.c.CheckError):
                self.c.loads(s)

    def test_sturm_distinct_repeated_roots(self):
        # (t-1/4)^2*(t-3/4), with a repeated root that must be retained once.
        p = [F(-3,64), F(7,16), F(-5,4), F(1)]
        self.assertEqual(self.c.root_count(p, F(0), F(1)), 2)
        self.assertEqual(self.c.root_count(p, F(1,4), F(3,4)), 0)

    def test_sturm_endpoint_roots(self):
        self.assertEqual(self.c.root_count([F(0), F(-1), F(1)], F(0), F(1)), 0)
        self.assertEqual(self.c.closed_root_count([F(0), F(-1), F(1)], F(0), F(1)), 2)

    def test_algebraic_root_certificate(self):
        roots = [{'kind':'algebraic','lo':'1/2','hi':'3/4'}]
        self.c.check_roots([F(-1,2), F(0), F(1)], roots)

    def test_missing_even_root_rejected(self):
        p = [F(-3,64), F(7,16), F(-5,4), F(1)]
        with self.assertRaises(self.c.CheckError):
            self.c.check_roots(p, [{'kind':'rational','value':'3/4'}])

    def test_duplicate_root_rejected(self):
        with self.assertRaises(self.c.CheckError):
            self.c.check_roots([F(-1,2), F(1)], [{'kind':'rational','value':'1/2'}] * 2)

    def test_narrow_wrong_isolator_rejected(self):
        with self.assertRaises(self.c.CheckError):
            self.c.check_roots([F(-1,2), F(0), F(1)], [{'kind':'algebraic','lo':'1/4','hi':'1/2'}])

    def test_reader_depth(self):
        # AND of all three hidden bits needs three bit queries, one aggregate query.
        states = list(range(8))
        target = [s == 7 for s in states]
        scalar = [[(s >> b) & 1 for s in states] for b in range(3)]
        self.assertEqual(self.c.decision_depth(target, scalar), 3)
        self.assertEqual(self.c.decision_depth(target, scalar + [target]), 1)

    def test_constant_reader_depth_zero(self):
        self.assertEqual(self.c.decision_depth([True, True], [[0,1]]), 0)

    def test_rational_grid_is_complete(self):
        self.assertEqual(self.c.grid(2, F(-1), F(1)), [F(-1,2), F(0), F(1,2)])

    def test_polynomial_line_restriction(self):
        terms = {(2,0):F(1), (1,1):F(-2), (0,2):F(1), (0,0):F(1,4)}
        self.assertEqual(self.c.restrict_polynomial(terms, [F(1),F(1)], [F(0),F(1)]), [F(1,4),F(0),F(1)])

    def test_exact_gradient_bound(self):
        terms = {(2,0):F(1), (1,1):F(-2), (0,2):F(1)}
        self.assertEqual(self.c.gradient_bound(terms, [[F(-2),F(1)],[F(-1),F(3)]]), F(20))

    def test_square_strip_recognition(self):
        terms = {(0,0):F(1,4), (2,0):F(-1), (1,1):F(2), (0,2):F(-1)}
        self.assertEqual(self.c.square_strip(terms), (F(1,4), F(1), (F(1),F(-1),F(0))))

    def test_unrelated_quadratic_not_strip(self):
        self.assertIsNone(self.c.square_strip({(0,0):F(1), (2,0):F(-1), (0,2):F(-1)}))

    def test_exact_quadratic_psd(self):
        self.assertTrue(self.c.is_psd([[F(1),F(1),F(0)],[F(1),F(1),F(0)],[F(0),F(0),F(2)]]))
        self.assertFalse(self.c.is_psd([[F(0),F(1)],[F(1),F(0)]]))

    def test_triangle_bipartiteness(self):
        self.assertFalse(self.c.bipartite(3, [(0,1),(0,2),(1,2)]))
        self.assertTrue(self.c.bipartite(3, [(0,1),(0,2)]))

    def test_critical_odd_cycle(self):
        self.assertTrue(self.c.critical_graph(3, [(0,1),(0,2),(1,2)]))
        self.assertFalse(self.c.critical_graph(4, [(0,1),(0,2),(1,2)]))

    def test_triangle_frustration(self):
        self.assertEqual(self.c.frustration(3, [(0,1),(0,2),(1,2)]), 1)

    def test_exact_lp_pair_interior(self):
        rows = [(F(1),F(0),F(1)),(F(-1),F(0),F(1)),(F(0),F(1),F(1)),(F(0),F(-1),F(1))]
        self.assertEqual(self.c.max_slack(rows), (F(1), (F(0),F(0))))

    def test_lp_empty_and_boundary(self):
        empty = [(F(1),F(0),F(0)),(F(-1),F(0),F(-1)),(F(0),F(1),F(1)),(F(0),F(-1),F(1))]
        self.assertLess(self.c.max_slack(empty)[0], 0)
        boundary = [(F(1),F(0),F(0)),(F(-1),F(0),F(0)),(F(0),F(1),F(1)),(F(0),F(-1),F(1))]
        self.assertEqual(self.c.max_slack(boundary)[0], 0)

    def test_farkas_circuit_normalization(self):
        rows = [(F(1),F(0),F(0)),(F(0),F(1),F(0)),(F(-1),F(-1),F(-1))]
        dual = self.c.farkas_vertices(rows)
        self.assertIn((F(1,3),F(1,3),F(1,3)), dual)
        self.assertTrue(any(sum(w*r[2] for w,r in zip(v,rows)) < 0 for v in dual))

    def test_pareto_keeps_equal_vector_first(self):
        records = [('a',(2,F(1),1)),('b',(2,F(1),1)),('c',(3,F(2),1)),('d',(3,F(1),2))]
        self.assertEqual(self.c.pareto(records), records[:1]+records[2:3])

    def test_hash_binds_all_claim_fields(self):
        a = {'schema':'x','title':'A'}
        b = {'title':'A','schema':'x'}
        self.assertEqual(self.c.digest(a), self.c.digest(b))
        b['title']='B'
        self.assertNotEqual(self.c.digest(a), self.c.digest(b))

    def test_no_sibling_imports(self):
        import ast
        tree = ast.parse((HERE/'checker.py').read_text())
        standard = set(sys.stdlib_module_names)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for name in node.names:
                    self.assertIn(name.name.split('.')[0], standard)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertIn(node.module.split('.')[0], standard)

    def verify(self, *args):
        method = getattr(self.c, "verify", None)
        self.assertTrue(callable(method), "Full certificate verification is not implemented")
        return method(*args)

    def poly_claim(self):
        return {'schema':'q74-claim-v1','id':'check-poly','title':'Strip test','kind':'polynomial','terms':[{'c':'1/4','e':[0,0]},{'c':'-1','e':[2,0]},{'c':'2','e':[1,1]},{'c':'-1','e':[0,2]}],'domain':[['-1','1'],['-1','1']],'search_height':2,'deceptive':['0','0']}

    def poly_result(self):
        claim = self.poly_claim()
        root = {'kind':'rational','value':'1/2'}
        cert = {'witness':['-1/2','1/2'],'quality':{'simplicity':2,'margin':'3/4','depth':1},'basin':{'radius':'1/24','lipschitz':'8','guaranteed_margin':'5/12'},'path':{'start':['0','0'],'end':['-1/2','1/2'],'q':['1/4','0','-1'],'roots':[root],'threshold':root},'structure':{'kind':'affine_square','lambda':'1','constant':'1/4','affine':['1','-1','0']},'reader':{'model':'q74-unit-call-v1','family':'rational_grid','spatial_depth':1,'scalar_depth':2,'primitive':'strip_enclosure'}}
        return {'schema':'q74-result-v1','claim':claim,'claim_sha256':self.c.digest(claim),'status':'refuted','search':{'candidates':9,'negative':2},'front':[cert],'selected':0,'proof':None}

    def test_complete_polynomial_certificate(self):
        result = self.poly_result()
        self.assertEqual(self.verify(result,result['claim']), {'ok':True,'kind':'polynomial','front_size':1})

    def test_reject_forged_polynomial_fields(self):
        mutations = [('claim_sha256','0'*64),('selected',1),('status','proved')]
        for key,value in mutations:
            result = self.poly_result()
            result[key] = value
            with self.subTest(key=key), self.assertRaises(self.c.CheckError):
                self.verify(result,self.poly_claim())
        mutations = [('basin','radius','1'),('basin','lipschitz','0'),('quality','margin','4/5'),('quality','simplicity',1),('reader','spatial_depth',0),('reader','primitive','coordinate_reads')]
        for record,key,value in mutations:
            result = self.poly_result()
            result['front'][0][record][key] = value
            with self.subTest(record=record,key=key), self.assertRaises(self.c.CheckError):
                self.verify(result,self.poly_claim())

    def test_reject_incomplete_pareto_front(self):
        result = self.poly_result()
        result.update(status='bounded_unknown',front=[],selected=None)
        with self.assertRaises(self.c.CheckError):
            self.verify(result,self.poly_claim())

    def test_reject_fake_first_threshold(self):
        result = self.poly_result()
        result['front'][0]['path']['threshold'] = {'kind':'rational','value':'1/3'}
        with self.assertRaises(self.c.CheckError):
            self.verify(result,self.poly_claim())

    def test_reject_claim_substitution(self):
        result = self.poly_result()
        claim = self.poly_claim()
        claim['terms'][0]['c'] = '1'
        with self.assertRaises(self.c.CheckError):
            self.verify(result,claim)

    def test_polynomial_exact_states(self):
        result = self.poly_result()
        samples = [{'front':0,'t':s} for s in ('0','1/2','1')]
        states = self.verify(result,result['claim'],samples)['states']
        self.assertEqual([s['truth'] for s in states],[True,True,False])
        self.assertEqual([s['boundary'] for s in states],[False,True,False])
        self.assertEqual(states[2]['values'],{'point':['-1/2','1/2'],'f':'-3/4'})

    def test_true_polynomial_sos(self):
        claim = self.poly_claim()
        claim['terms'] = [{'c':'1','e':[2,0]},{'c':'1','e':[0,2]}]
        proof = {'kind':'sos','squares':[{'weight':'1','terms':[{'c':'1','e':[1,0]}]},{'weight':'1','terms':[{'c':'1','e':[0,1]}]}]}
        result = {'schema':'q74-result-v1','claim':claim,'claim_sha256':self.c.digest(claim),'status':'proved','search':{'candidates':9,'negative':0},'front':[],'selected':None,'proof':proof}
        self.verify(result,claim)
        result['proof']['squares'][0]['weight'] = '-1'
        with self.assertRaises(self.c.CheckError):
            self.verify(result,claim)

    def test_unknown_claim_field_rejected(self):
        result = self.poly_result()
        result['claim']['reader'] = 'free-oracle'
        result['claim_sha256'] = self.c.digest(result['claim'])
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def graph_result(self):
        claim = {'schema':'q74-claim-v1','id':'check-graph','title':'Degree two','kind':'graph','max_vertices':3,'max_degree':2}
        edges = [[0,1],[0,2],[1,2]]
        structure = {'kind':'critical_odd_cycle','edge_deletions':[{'edge':[0,1],'colors':[0,0,1]},{'edge':[0,2],'colors':[0,1,0]},{'edge':[1,2],'colors':[0,1,1]}],'vertex_deletions':[{'vertex':0,'colors':[None,0,1]},{'vertex':1,'colors':[0,None,1]},{'vertex':2,'colors':[0,1,None]}]}
        cert = {'witness':{'n':3,'edges':edges,'cycle':[0,1,2]},'quality':{'simplicity':3,'margin':'1','depth':1},'basin':{'metric':'edge_edit','radius':'1'},'path':{'kind':'edge_add','start_edges':edges[:2],'end_edges':edges,'added_edge':[1,2],'threshold':{'kind':'step','index':1}},'structure':structure,'reader':{'model':'q74-unit-call-v1','family':'cycle_edge_subsets','spatial_depth':1,'scalar_depth':3,'primitive':'double_cover_connectivity'}}
        return {'schema':'q74-result-v1','claim':claim,'claim_sha256':self.c.digest(claim),'status':'refuted','search':{'graphs':12,'eligible':12,'false_graphs':1,'critical':1},'front':[cert],'selected':0,'proof':None}

    def test_complete_graph_certificate(self):
        result = self.graph_result()
        self.verify(result,result['claim'])

    def test_bad_deletion_coloring_rejected(self):
        result = self.graph_result()
        result['front'][0]['structure']['edge_deletions'][0]['colors'] = [0,0,0]
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def test_missing_vertex_deletion_rejected(self):
        result = self.graph_result()
        result['front'][0]['structure']['vertex_deletions'].pop()
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def test_graph_discrete_states(self):
        result = self.graph_result()
        states = self.verify(result,result['claim'],[{'front':0,'t':'999/1000'},{'front':0,'t':'1'}])['states']
        self.assertEqual([s['truth'] for s in states],[True,False])
        self.assertEqual([s['boundary'] for s in states],[False,True])
        self.assertEqual([s['values']['monochromatic_min'] for s in states],[0,1])

    def test_standalone_isolated_cli(self):
        result = self.poly_result()
        with tempfile.TemporaryDirectory() as d:
            destination = pathlib.Path(d)
            (destination/'checker.py').write_text((HERE/'checker.py').read_text())
            (destination/'result.json').write_text(json.dumps(result))
            (destination/'claim.json').write_text(json.dumps(result['claim']))
            run = subprocess.run([sys.executable,'-I',str(destination/'checker.py'),str(destination/'result.json'),'--claim',str(destination/'claim.json')],capture_output=True,text=True,cwd=d)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertTrue(run.stdout.strip(), 'Checker CLI did not produce a verification result')
            self.assertTrue(json.loads(run.stdout)['ok'])

    def polygon_result(self):
        claim = {'schema':'q74-claim-v1','id':'check-polygons','title':'Three halfplanes','kind':'polygons','bound':'2','parameter':['0','3'],'deceptive':'0','search_height':2,'polygons':[[['-1','0','0','0']],[['0','-1','0','0']],[['1','1','1','-1']]]}
        pairs = [{'indices':[0,1],'point':['1','1'],'slack':'1'},{'indices':[0,2],'point':['1/3','-5/3'],'slack':'1/3'},{'indices':[1,2],'point':['-5/3','1/3'],'slack':'1/3'}]
        start_pairs = [{'indices':[0,1],'point':['1','1'],'slack':'1'},{'indices':[0,2],'point':['1','-1'],'slack':'1'},{'indices':[1,2],'point':['-1','1'],'slack':'1'}]
        weights = ['1/3' if i in (0,5,10) else '0' for i in range(15)]
        cert = {'witness':{'parameter':'2','pairs':pairs},'quality':{'simplicity':2,'margin':'1/3','depth':1},'basin':{'radius':'1/12','parameter_slack':'1','pair_slack':'1/3','rhs_slope':'-1/3','max_rhs_slope':'1','guaranteed_pairwise':'1/4','guaranteed_gap':'11/36'},'path':{'kind':'affine_parameter','start':'0','end':'2','threshold':{'kind':'rational','value':'1/2'},'boundary_point':['0','0'],'start_common':['0','0'],'start_pairs':start_pairs,'end_pairs':pairs,'multipliers':weights,'rhs_start':'1/3','rhs_end':'-1/3'},'structure':{'multipliers':weights,'normal_sum':['0','0'],'rhs_start':'1/3','rhs_end':'-1/3'},'reader':{'model':'q74-unit-call-v1','family':'parameter_grid','spatial_depth':1,'scalar_depth':1,'primitive':'halfplane_separation'}}
        return {'schema':'q74-result-v1','claim':claim,'claim_sha256':self.c.digest(claim),'status':'refuted','search':{'candidates':3,'pairwise_strict':3,'negative':1},'front':[cert],'selected':0,'proof':None}

    def test_complete_polygon_certificate(self):
        result = self.polygon_result()
        self.verify(result,result['claim'])

    def test_polygon_exact_boundary_states(self):
        result = self.polygon_result()
        states = self.verify(result,result['claim'],[{'front':0,'t':'0'},{'front':0,'t':'1/2'},{'front':0,'t':'1'}])['states']
        self.assertEqual([s['truth'] for s in states],[True,True,False])
        self.assertEqual([s['boundary'] for s in states],[False,True,False])
        self.assertEqual(states[2]['values'],{'parameter':'2','separation_gap':'1/3'})

    def test_false_pairwise_interior_rejected(self):
        result = self.polygon_result()
        result['front'][0]['witness']['pairs'][1]['point'] = ['0','0']
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def test_false_farkas_multiplier_rejected(self):
        result = self.polygon_result()
        result['front'][0]['structure']['multipliers'][0] = '2/3'
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def test_fake_polygon_prefix_rejected(self):
        result = self.polygon_result()
        result['front'][0]['path']['boundary_point'] = ['1','1']
        with self.assertRaises(self.c.CheckError):
            self.verify(result,result['claim'])

    def test_embedded_claim_boolean_alias_rejected(self):
        result = self.poly_result()
        original = self.poly_claim()
        result['claim']['terms'][0]['e'][0] = False
        with self.assertRaises(self.c.CheckError):
            self.verify(result,original)

    def test_touching_open_root_isolators(self):
        roots = [{'kind':'algebraic','lo':'0','hi':'1/2'},{'kind':'algebraic','lo':'1/2','hi':'1'}]
        self.c.check_roots([F(3,16),F(-1),F(1)],roots)

    def test_first_failure_after_even_root(self):
        p = [F(3,64), F(-7,16), F(5,4), F(-1)]
        roots = [{'kind':'rational','value':'1/4'},{'kind':'rational','value':'3/4'}]
        self.assertEqual(self.c.first_failure(p,roots),1)

    def test_first_failure_zero(self):
        self.assertEqual(self.c.first_failure([F(0),F(-1)],[{'kind':'rational','value':'0'}]),0)

    def test_one_crossing_excludes_return_to_truth_at_zero(self):
        method = getattr(self.c,'polynomial_one_crossing',None)
        self.assertTrue(callable(method),'Exact one-crossing classifier is not implemented')
        roots = [{'kind':'rational','value':'1/4'},{'kind':'rational','value':'3/4'}]
        # An even root in the initially nonnegative interval does not break one crossing.
        self.assertTrue(method([F(3,64),F(-7,16),F(5,4),F(-1)],roots))
        # -(t-1/4)*(t-3/4)^2 is negative after 1/4 except the later zero at 3/4.
        self.assertFalse(method([F(9,64),F(-15,16),F(7,4),F(-1)],roots))

    def test_y_only_affine_square(self):
        self.assertEqual(self.c.square_strip({(0,0):F(-3),(0,1):F(-4),(0,2):F(-1)}),(F(1),F(1),(F(0),F(1),F(2))))

    def test_reader_deceptive_point_outside_grid(self):
        claim = self.poly_claim()
        claim['terms'] = [{'c':'1','e':[2,0]},{'c':'-1/4','e':[0,0]}]
        claim['search_height'] = 1
        claim['deceptive'] = ['1','0']
        parsed = self.c.parse_claim(claim)
        audited = self.c.polynomial_search(parsed)
        self.assertEqual(audited['reader']['scalar_depth'],1)
        self.assertEqual(audited['reader']['spatial_depth'],1)

    def test_nonconstant_quadratic_sos_identity(self):
        proof = {'kind':'sos','squares':[{'weight':'2','terms':[{'c':'3','e':[0,0]},{'c':'1','e':[1,0]},{'c':'-2','e':[0,1]}]}]}
        terms = {(0,0):F(18),(2,0):F(2),(0,2):F(8),(1,0):F(12),(0,1):F(-24),(1,1):F(-8)}
        self.c.check_sos(proof,terms)
        terms[(1,1)] = F(-7)
        with self.assertRaises(self.c.CheckError):
            self.c.check_sos(proof,terms)

if __name__ == '__main__':
    unittest.main()
