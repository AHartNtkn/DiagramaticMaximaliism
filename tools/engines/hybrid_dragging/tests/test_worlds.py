import itertools
import json
from pathlib import Path
import unittest
from fractions import Fraction as F
import synthesizer
import algebra

ROOT=Path(__file__).resolve().parents[1]


def read_world(name):
    path=ROOT/'worlds'/(name+'.json')
    if not path.exists():
        return None
    return json.loads(path.read_text())


class WorldTests(unittest.TestCase):
    def test_delaunay_four_and_five_are_real_geometric_states(self):
        for name in ('delaunay4','delaunay5'):
            spec=read_world(name)
            self.assertIsNotNone(spec,'Delaunay raw input is required')
            compiler=synthesizer.Compiler(spec)
            for sample in spec['samples']:
                p=compiler.point(sample['point']); vals=compiler.values(p)
                if any(v==0 for v in vals):
                    continue
                active=compiler.states([algebra.sign(v) for v in vals])
                cells=[f for f in spec['facts'] if f['id'] in active and f['id'].startswith('cell_')]
                self.assertTrue(cells)
                self.assertTrue(all(len(f['vertices'])==3 for f in cells))

    def test_braid_corner_paths_have_same_endpoint_and_true_signed_relation(self):
        spec=read_world('strands3')
        self.assertIsNotNone(spec,'Strand raw input is required')
        cert=synthesizer.compile_spec(spec)
        corner=next(c for c in cert['corners'] if c['id']=='yang_baxter_signed')
        self.assertTrue(corner['holds'])
        self.assertTrue(corner['path_binding']['holds'])
        self.assertEqual(corner['path_binding']['lhs_actions'],['s1','s2','s1'])
        self.assertEqual(corner['path_binding']['rhs_actions'],['s2','s1','s2'])
        self.assertFalse(next(c for c in cert['corners'] if c['id']=='mixed_sign_false_relation')['holds'])

    def test_disjoint_strand_crossings_commute(self):
        spec=read_world('strands4')
        self.assertIsNotNone(spec)
        corner=next(c for c in synthesizer.compile_spec(spec)['corners'] if c['id']=='disjoint_signed')
        self.assertTrue(corner['holds'])

    def test_lp_interpolation_is_optimal_only_on_the_correct_face(self):
        spec=read_world('polygon_lp')
        self.assertIsNotNone(spec)
        hs={h['id']:h for h in synthesizer.compile_spec(spec)['homotopies']}
        self.assertEqual(hs['optimal_face_motion']['selected'],0)
        self.assertIsNone(hs['forced_continuous_optimizer']['selected'])

    def test_cubic_fold_and_cusp_and_nontrivial_monodromy(self):
        spec=read_world('cubic')
        self.assertIsNotNone(spec)
        c=synthesizer.compile_spec(spec)
        fold=next(p for p in c['paths'] if p['id']=='two_folds')
        w=next(w for w in fold['edges'][0]['walls'] if w['id']=='discriminant')
        self.assertEqual(len(w['analysis']['roots']),2)
        cover=read_world('branch_cover')
        self.assertIsNotNone(cover)
        cc=synthesizer.compile_spec(cover)
        self.assertTrue(all(x['holds'] for x in cc['corners']))
        self.assertFalse(next(x for x in cc['corners'] if x['id']=='one_turn_two_sheets')['equal'])

    def test_reverse_three_sheet_transport_is_inverse(self):
        spec=read_world('branch_cover')
        cert=synthesizer.compile_spec(spec)
        loop=next(p for p in spec['paths'] if p['id']=='one_turn')
        reverse={'id':'temporary_reverse','vertices':loop['vertices'][::-1],'invariants':loop['invariants']}
        compiler=synthesizer.Compiler(spec)
        events=[e for edge in compiler.edges(reverse['vertices'],reverse['invariants']) for e in edge['joint']['events']]
        actions=[a for e in events for a in e['actions']]
        self.assertEqual(actions,['inverse_turn'])
        cover=next(x for x in spec['corners'] if x['id']=='one_turn_three_sheets')
        self.assertEqual(synthesizer.compose_word('finite_action',3,cover['generators'],['turn']+actions),[0,1,2])


if __name__=='__main__':
    unittest.main()
