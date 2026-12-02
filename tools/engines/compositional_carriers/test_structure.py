import importlib.util
import unittest
from itertools import product


class StructuralTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(importlib.util.find_spec('structure'), 'structural implementation is required')
        import structure
        self.m = structure

    def chain(self):
        return {'schema':'q106.spec/1',
                'sorts':[{'id':'s','elements':['a','b','c']}],
                'operations':[{'id':'m','inputs':['s','s'],'output':'s',
                               'table':[min(x,y) for x,y in product(range(3),repeat=2)]},
                              {'id':'j','inputs':['s','s'],'output':'s',
                               'table':[max(x,y) for x,y in product(range(3),repeat=2)]}],
                'relations':[{'id':'r','inputs':['s'],'table':[1,0,1]}],
                'policy':{'max_factors':2}}

    def test_chain_complete_congruences_and_minimal_relational_failure(self):
        report=self.m.analyze(self.chain())['sorts'][0]
        partitions=[tuple(c['partition']) for c in report['congruences']]
        self.assertEqual(set(partitions),{(0,0,0),(0,0,1),(0,1,1),(0,1,2)})
        a,b=partitions.index((0,0,1)),partitions.index((0,1,1))
        d=next(d for d in report['decompositions'] if d['quotients']==sorted([a,b]))
        self.assertFalse(d['direct'])
        self.assertEqual(d['relations'][0],{'id':'r','lifts':False,'strong':[False,False],
                         'image_sizes':[2,2],'witness':[1]})
        self.assertTrue(report['congruences'][a]['si'])
        self.assertTrue(report['congruences'][b]['si'])
        self.assertFalse(report['congruences'][partitions.index((0,1,2))]['si'])

    def test_boolean_square_direct_quotients(self):
        spec=self.chain();spec['sorts'][0]['elements']=['a','b','c','d'];spec['relations']=[]
        spec['operations'][0]['table']=[x&y for x,y in product(range(4),repeat=2)]
        spec['operations'][1]['table']=[x|y for x,y in product(range(4),repeat=2)]
        report=self.m.analyze(spec)['sorts'][0]
        self.assertEqual(len(report['congruences']),4)
        self.assertTrue(any(d['direct'] and len(d['quotients'])==2 and
                            all(report['congruences'][i]['quotient_size']==2 for i in d['quotients'])
                            for d in report['decompositions']))

    def test_cross_map_requires_kernel_inclusion(self):
        spec=self.chain();spec['sorts'].append({'id':'t','elements':['u','v']})
        spec['operations'].append({'id':'f','inputs':['s'],'output':'t','table':[0,1,0]})
        report=self.m.analyze(spec)
        source=report['sorts'][0]['congruences'];target=report['sorts'][1]['congruences']
        a=next(i for i,c in enumerate(source) if c['partition']==[0,0,1])
        b=next(i for i,c in enumerate(target) if c['partition']==[0,1])
        record=next(x for x in report['cross_descent'] if x['id']=='f' and x['inputs']==[a] and x['output']==b)
        self.assertEqual(record['descends'],False)
        self.assertEqual(record['witness'],[[0],[1]])

    def test_singleton_and_empty_relation(self):
        spec={'schema':'q106.spec/1','sorts':[{'id':'s','elements':['a']}],
              'operations':[],'relations':[{'id':'r','inputs':['s'],'table':[0]}],'policy':{'max_factors':2}}
        r=self.m.analyze(spec)['sorts'][0]
        self.assertEqual(len(r['congruences']),1)
        self.assertFalse(r['congruences'][0]['si'])
        self.assertTrue(r['decompositions'][0]['direct'])
        self.assertTrue(r['decompositions'][0]['relations'][0]['lifts'])

    def test_redundant_views_are_not_greedily_discarded(self):
        r=self.m.analyze(self.chain())['sorts'][0]
        ident=next(i for i,c in enumerate(r['congruences']) if c['partition']==[0,1,2])
        self.assertTrue(any(d['quotients']==[ident,ident] for d in r['decompositions']))


if __name__=='__main__':
    unittest.main()
