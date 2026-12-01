import itertools
import unittest
import engine
import worlds


class WorldsTests(unittest.TestCase):
    def test_three_worlds_use_one_generic_report_and_have_expected_controls(self):
        reports={s['id']:engine.analyze(s) for s in worlds.all_worlds()}
        w=reports['world1_order_simplex'];cs={c['id']:c for c in w['candidates']}
        self.assertEqual(cs['naive_near']['metrics']['mu'],'1/2002')
        self.assertEqual(cs['naive_collision']['metrics']['mu'],'0')
        self.assertEqual(cs['precondition_half']['metrics']['mu'],'1/4')
        self.assertEqual(cs['precondition_order_fan']['metrics']['mu'],'1/8')
        self.assertEqual(cs['precondition_half']['reader']['depth'],1)
        self.assertEqual(cs['precondition_order_fan']['reader']['depth'],2)
        self.assertEqual(cs['precondition_order_fan']['a_count'],3)
        self.assertGreater(cs['crossing_control']['spatial_crossings'],0)
        self.assertIn('precondition_half',w['pareto']);self.assertIn('precondition_order_fan',w['pareto'])
        self.assertEqual(reports['world2_flat']['atlas']['minimum_block_count'],1)
        for k in ['world2_scale_holonomy','world2_mobius']:
            self.assertFalse(reports[k]['atlas']['global_affine']);self.assertTrue(reports[k]['atlas']['admissible'])
            self.assertEqual(reports[k]['atlas']['minimum_block_count'],2)
        self.assertFalse(reports['world2_invalid_cocycle']['atlas']['admissible'])
        w=reports['world3_lens_sync']
        self.assertTrue(w['couplings'][0]['laws']['PutPut'])
        self.assertFalse(w['couplings'][1]['laws']['PutPut'])
        self.assertFalse(w['couplings'][2]['closed'])
        self.assertTrue(w['sequential'][0]['laws']['PutPut'])
        self.assertFalse(reports['world3_gluing_bleed']['pushout']['faithful'])

    def test_S3_requires_three_coordinate_orders(self):
        # Independent exhaustive order-dimension check: coordinate order yields an
        # intersection of linear extensions; conversely ranks give coordinates.
        labels=range(6);required={(i,3+j) for i in range(3) for j in range(3) if i!=j}
        extensions=[]
        for perm in itertools.permutations(labels):
            pos={x:i for i,x in enumerate(perm)}
            relation={(i,j) for i in labels for j in labels if i!=j and pos[i]<pos[j]}
            if required<=relation:extensions.append(relation)
        self.assertEqual(len(extensions),48)
        self.assertFalse(any(a&b==required for a,b in itertools.combinations_with_replacement(extensions,2)))
        self.assertTrue(any(a&b&c==required for a,b,c in itertools.combinations(extensions,3)))
        a=engine.analyze(worlds.s3_obstruction())
        self.assertTrue(a['pushout']['valid_poset']);self.assertTrue(a['pushout']['faithful'])
        self.assertTrue(a['affine']['faithful'])
        self.assertTrue(a['candidates'][0]['admitted'])
        self.assertEqual([r['tier'] for r in a['candidates'][0]['ledger']],['A','L','E'])
        self.assertEqual(a['candidates'][0]['anchors'][-1],['-16/5','29/5'])
        self.assertTrue(all(c['ledger'][1]['tier']=='A' for c in a['components']))

    def test_world_names_do_not_change_mathematical_results(self):
        s=worlds.world1();a=engine.analyze(s);s['id']='unrelated';s['title']='opaque'
        for c in s['components']:c['family']='arbitrary descriptive label'
        self.assertEqual(engine.analyze(s),a)


if __name__=='__main__':unittest.main()
