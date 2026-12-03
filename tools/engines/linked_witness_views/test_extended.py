from copy import deepcopy
from itertools import product
import unittest
import examples
import synth


class ExtendedTests(unittest.TestCase):
    def test_target_only_lift_preview_keeps_source_pairs(self):
        self.assertTrue(hasattr(synth,'preview_lift_finite'),'Target-only lift preview is missing')
        b=examples.pointed_subsets()['brief']
        result=synth.preview_lift_finite(b,'12','retarget','23')
        self.assertEqual(result['pairs'],[['12@1','23@2'],['12@1','23@3'],['12@2','23@2']])
        self.assertEqual([x['source'] for x in result['source_results']],['12@1','12@2'])
        self.assertEqual([x['result']['forced_loss'] for x in result['source_results']],[['chosen'],[]])

    def test_nonproduct_symmetry_unique_lift_and_forced_loss(self):
        b=examples.pointed_subsets()['brief']
        result=synth.lift_finite(b,'1@1','retarget','23')
        self.assertEqual(result['eligible'],['23@2','23@3'])
        self.assertEqual(result['status'],'ambiguous')
        self.assertEqual(result['forced_loss'],['chosen'])
        self.assertEqual(len(result['symmetry_obstruction']['stabilizer']),2)
        unique=synth.lift_finite(b,'12@1','retarget','13')
        self.assertEqual(unique['selected'],'13@1')
        self.assertTrue(unique['joint_preservable'])
        self.assertIsNone(unique['symmetry_obstruction'])
        self.assertEqual(synth.lift_finite(b,'1@1','retarget','2')['selected'],'2@2')

    def test_individual_and_simultaneous_loss_are_distinct(self):
        b={'W':['s','x','y'],'V':['S','T'],'p':{'s':'S','x':'T','y':'T'},'edits':{},
           'source_readings':{'a':{'s':0,'x':0,'y':1},'b':{'s':0,'x':1,'y':0}},
           'target_readings':{},'tasks':{'source':['a','b'],'target':[], 'retain':['a','b'],'exact':False},
           'lifts':{'go':[['s','x'],['s','y']]}}
        r=synth.lift_finite(b,'s','go','T')
        self.assertEqual(r['forced_loss'],[])
        self.assertFalse(r['joint_preservable'])

    def test_count_only_needs_no_complement(self):
        specs=examples.all_specs()
        self.assertEqual(synth.generate(specs['count-only'])['view']['minimum_fixed_task_bits'],0)
        self.assertEqual(synth.generate(specs['count-retained'])['view']['minimum_fixed_task_bits'],1)

    def test_future_observation_refines_current_equality(self):
        b=examples.finite_trace()['brief']
        b['tasks']={'source':[],'target':[],'retain':[],'exact':False}
        self.assertEqual(synth.stable_quotient(b),[['a0'],['a1'],['b0'],['b1'],['c']])

    def test_general_seed_rank_is_bijective(self):
        seed=examples.REFINED
        for n in range(1,6):
            seen={}
            for x in product(seed['A'],repeat=n):
                h=synth.histogram(seed,x)
                r=synth.rank_word(seed,x)
                self.assertEqual(synth.unrank_word(seed,h,r),list(x))
                seen.setdefault(tuple(h),set()).add(r)
            for h,ranks in seen.items():
                self.assertEqual(ranks,set(range(synth.fibre_size(seed,h))))

    def test_first_mismatch_is_distinct_from_later_disabled(self):
        b=examples.finite_trace()['brief']
        r=synth.preview_finite(b,{'selected':'a0'},['e','f'],['A','C','C'])
        run=r['executions'][0]
        self.assertEqual(run['failure']['step'],2)
        self.assertEqual(run['mismatch']['step'],1)
        self.assertEqual(r['certificate']['reasons'][0]['reason']['kind'],'projection-mismatch')

    def test_long_finite_sequence(self):
        a=synth.preview_uniform(examples.BINARY,1,[1,0],[[0,'flip']]*2000,selected=['0'])
        self.assertEqual(a['result']['success']['count'],1)
        self.assertEqual(a['result']['selected_trace']['states'][-1],['0'])
        self.assertEqual(sum(x['count'] for x in a['result']['failures']),0)

    def test_unique_and_explicit_policy(self):
        b=examples.pointed_subsets()['brief']
        b['relabellings']=[]
        b['policies']={'specified':{'retarget':{'1@1':{'23':'23@3'}}}}
        self.assertEqual(synth.lift_finite(b,'1@1','retarget','23',policy='specified')['selected'],'23@3')
        with self.assertRaises(ValueError):
            synth.lift_finite(b,'1@1','retarget','23',choice='1@1')

    def test_asymmetric_policy_invalidates_claimed_automorphism(self):
        b=examples.pointed_subsets()['brief']
        b['policies']={'specified':{'retarget':{'1@1':{'23':'23@2'}}}}
        with self.assertRaisesRegex(ValueError,'policy'):
            synth.compile_finite(b)

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            synth.preview_uniform(examples.BINARY,0,[0,0],[])
        with self.assertRaises(ValueError):
            synth.preview_uniform(examples.BINARY,2,[1,1],[[2,'up']])
        with self.assertRaises(ValueError):
            synth.preview_uniform(examples.BINARY,2,[1,1],[],selected=['0','0'])
        b=deepcopy(examples.finite_trace()['brief'])
        b['p']['c']='missing'
        with self.assertRaises(ValueError):
            synth.compile_finite(b)


if __name__=='__main__':
    unittest.main()
