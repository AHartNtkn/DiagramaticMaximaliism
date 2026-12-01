import copy
import importlib.util
import unittest


def raw_empty():
    return dict(version=1, relations=[], operations=[], actions=[],
                algebras=[], pairings=[], linear_maps=[], maps=[])


class EngineTests(unittest.TestCase):
    def engine(self):
        self.assertIsNotNone(importlib.util.find_spec('engine'),
                             'The requested structural engine has not been implemented')
        import engine
        return engine

    def test_relation_closures_are_complete(self):
        raw = raw_empty()
        raw['relations'] = [dict(id='x',left=['a','b'],right=['c','d'],matrix=[[1,0],[0,1]])]
        out = self.engine().synthesize(raw)['results']
        self.assertEqual(out['relations'][0]['concepts'], [[0,3],[1,1],[2,2],[3,0]])
        self.assertEqual(len(out['relations'][0]['covers']), 4)

    def test_group_and_characteristic_are_distinct(self):
        raw = raw_empty()
        raw['operations'] = [dict(id='x',elements=list('abcd'),table=[[i^j for j in range(4)] for i in range(4)])]
        g = self.engine().synthesize(raw)['results']['groups'][0]
        self.assertEqual(g['normal'], [1,3,5,9,15])
        self.assertEqual(g['characteristic'], [1,15])
        self.assertEqual(len(g['automorphisms']), 6)

    def test_edited_group_table_loses_group_claim(self):
        raw = raw_empty()
        raw['operations'] = [dict(id='x',elements=list('ab'),table=[[0,1],[1,0]])]
        raw['operations'][0]['table'][1][1] = 1
        self.assertEqual(self.engine().synthesize(raw)['results']['groups'], [{'id':'x','valid':False}])

    def test_topology_specialization(self):
        raw = raw_empty()
        raw['relations'] = [dict(id='x',left=['a','b'],right=['c','d','e'],matrix=[[0,0,1],[0,1,1]])]
        top = self.engine().synthesize(raw)['results']['topologies'][0]
        self.assertEqual(top['order'], [3,2])
        self.assertEqual(top['opens'], [0,2,3])

    def test_invalid_incidence_shape_rejected(self):
        raw = raw_empty()
        raw['relations'] = [dict(id='x',left=['a'],right=['b'],matrix=[[]])]
        with self.assertRaises(ValueError):
            self.engine().synthesize(raw)

    def test_identifiers_are_opaque(self):
        raw = raw_empty()
        raw['relations'] = [dict(id='x',left=['a','b'],right=['c','d'],matrix=[[1,0],[0,1]])]
        first = self.engine().synthesize(raw)['results']
        renamed = copy.deepcopy(raw)
        renamed['relations'][0]['left'] = ['opaque 9','</script>']
        renamed['relations'][0]['right'] = ['V4','S3']
        self.assertEqual(first, self.engine().synthesize(renamed)['results'])

    def test_empty_enumerations_and_empty_identifiers(self):
        raw = raw_empty()
        raw['relations'] = [dict(id='', left=[], right=[], matrix=[])]
        raw['operations'] = [dict(id='', elements=[], table=[])]
        out = self.engine().synthesize(raw)['results']
        self.assertEqual(out['relations'][0]['concepts'], [[0,0]])
        self.assertFalse(out['groups'][0]['valid'])

    def test_zero_dimensional_trace_is_not_an_irreducible_character(self):
        raw = raw_empty()
        raw['operations'] = [dict(id='', elements=[''], table=[[0]])]
        raw['pairings'] = [dict(id='',operation='',rows=[''],cols=[''],
            cyclotomic=1,values=[[['0']]],weights=['1'],class_map=[0],
            representations=[[[]]],samples=[])]
        p = self.engine().synthesize(raw)['results']['pairings'][0]
        self.assertFalse(p['characters'])
        self.assertFalse(p['orthonormal'])


if __name__ == '__main__':
    unittest.main()
