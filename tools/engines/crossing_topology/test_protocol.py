import copy
import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).with_name('protocol.py')

class ProtocolTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.impl = None
        if PATH.exists():
            spec = importlib.util.spec_from_file_location('protocol_under_test', PATH)
            cls.impl = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.impl)

    def api(self):
        self.assertIsNotNone(self.impl, 'protocol.py implementation has not been written')
        return self.impl

    def fixture(self):
        return {
            'states': [
                {'id':'x','semantic':'s','burden':2,'answer':0,'cues':[True,True,True]},
                {'id':'y','semantic':'s','burden':1,'answer':0,'cues':[True,False,True]},
                {'id':'z','semantic':'s','burden':0,'answer':0,'cues':[True,False,False]},
                {'id':'w','semantic':'t','burden':1,'answer':1,'cues':[True,True,False]}],
            'moves':[['x','y'],['y','x']],
            'edits':[['x','w'],['x','y']],
            'scalar_probes': [[0,0,0,1],[1,0,0,1]],
            'spatial_probes': [[0,0,0,1]],
            'target':'x'
        }

    def test_exact_three_term_decomposition(self):
        a=self.api().analyze_protocol(self.fixture())
        self.assertEqual(a['states']['x'], {'fiber_minimum':0,'sector_minimum':1,'sector_gap':1,'removable_excess':1,'path_to_minimum':['x','y']})

    def test_edit_sensitivity_is_not_removability(self):
        a=self.api().analyze_protocol(self.fixture())
        self.assertEqual(a['edits'], [True,False])

    def test_warrant_minimal_certificates(self):
        a=self.api().analyze_protocol(self.fixture())
        self.assertEqual(a['warrant'], ['Universal','Incidental','Discriminative'])
        self.assertEqual(a['minimal_certificates'], [[2]])

    def test_reader_exact_and_unanswerable(self):
        p=self.api()
        self.assertEqual(p.reader_depth([0,1,1,0], [[0,0,1,1],[0,1,0,1]]),2)
        self.assertIsNone(p.reader_depth([0,1], [[0,0]]))
        self.assertEqual(p.reader_depth([0,0], []),0)

    def test_parallel_and_scalar_ranking(self):
        p=self.api()
        answers=[int(a and b) for a in range(2) for b in range(2)]
        self.assertEqual(p.reader_depth(answers,[[0,0,1,1],[0,1,0,1]]),2)
        self.assertEqual(p.reader_depth(answers,[[0,0,1,1],[0,1,0,1],answers]),1)

    def test_reject_semantics_changing_legal_move(self):
        p=self.api(); c=self.fixture(); c['moves'].append(['x','w'])
        with self.assertRaises(ValueError): p.analyze_protocol(c)

    def test_duplicate_states_and_negative_counts(self):
        p=self.api(); c=self.fixture(); c['states'][1]['id']='x'
        with self.assertRaises(ValueError): p.analyze_protocol(c)
        c=self.fixture(); c['states'][0]['burden']=-1
        with self.assertRaises(ValueError): p.analyze_protocol(c)

    def test_boolean_is_not_integer_count(self):
        p=self.api(); c=self.fixture(); c['states'][0]['burden']=True
        with self.assertRaises(ValueError): p.analyze_protocol(c)

    def test_relabeling_equivariance(self):
        p=self.api(); c=self.fixture(); d=copy.deepcopy(c)
        ren={'x':'a','y':'b','z':'c','w':'d'}
        for s in d['states']:s['id']=ren[s['id']]
        d['moves']=[[ren[a],ren[b]] for a,b in d['moves']]
        d['edits']=[[ren[a],ren[b]] for a,b in d['edits']]
        d['target']=ren[d['target']]
        a=p.analyze_protocol(c); b=p.analyze_protocol(d)
        self.assertEqual(a['warrant'],b['warrant'])
        self.assertEqual(a['reader'],b['reader'])
        self.assertEqual(a['states']['x']['sector_gap'],b['states']['a']['sector_gap'])

    def test_group_inclusion_not_order(self):
        p=self.api()
        e=(0,1,2); a=(1,0,2); b=(0,2,1)
        c=[{'id':'a','costs':[1,0],'laws':['i'],'symmetries':[e,a]},
           {'id':'b','costs':[1,0],'laws':['i'],'symmetries':[e,b]}]
        self.assertEqual(p.pareto(c),['a','b'])

    def test_pareto_laws_and_costs(self):
        p=self.api();e=[(0,1)]
        c=[{'id':'a','costs':[1,0],'laws':['i'],'symmetries':e},
           {'id':'b','costs':[0,0],'laws':['i'],'symmetries':e},
           {'id':'c','costs':[2,0],'laws':['i','r2'],'symmetries':e}]
        self.assertEqual(p.pareto(c),['b','c'])

    def test_independent_protocol_verifier_rejects_false_minimum(self):
        p=self.api()
        path=PATH.with_name('protocol_verify_fragment.py')
        spec=importlib.util.spec_from_file_location('independent_protocol',path)
        v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
        model=self.fixture();cert={'id':'finite_test','model':model,'result':p.analyze_protocol(model)}
        self.assertEqual(v.verify_protocol(cert)['states'],4)
        cert['result']['states']['x']['fiber_minimum']=1
        with self.assertRaises(ValueError):v.verify_protocol(cert)

    def test_reader_incidence_is_geometric_and_not_a_stored_answer(self):
        p=self.api()
        cert={'points':['a','b','c'], 'blocks':[{'id':'L','points':['a','b']}],
              'realizations':[{'id':'view','points':{'a':['0','0'],'b':['2','0'],'c':['1','1']},
                               'primitives':{'L':{'kind':'segment','endpoints':['a','b']}}}]}
        result=p.incidence_readers(cert)
        self.assertEqual(result[0]['model']['spatial_probes'],[[True,True,False]])
        self.assertEqual(result[0]['result']['reader']['scalar_plus_spatial'],1)
        forged=copy.deepcopy(cert);forged['blocks'][0]['points'].append('c')
        with self.assertRaises(ValueError):p.incidence_readers(forged)

if __name__=='__main__':unittest.main()
