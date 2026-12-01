import copy
import json
from pathlib import Path
import unittest
import checker as K
from synthesize import build_certificate
from experiments import development_certificates,mutations


ROOT=Path(__file__).resolve().parents[1]


class IndependentCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.certificates=development_certificates()
    def test_every_development_certificate_is_independently_accepted(self):
        for name,cert in self.certificates.items():
            with self.subTest(name=name):
                self.assertEqual(K.check_certificate(cert,True)['status'],'accepted')
    def test_all_mathematical_mutations_are_rejected(self):
        for name,cert in mutations(self.certificates):
            with self.subTest(name=name):
                with self.assertRaises(K.Rejected): K.check_certificate(cert)
    def test_unexposed_cue_is_reported_and_strict_gate_refuses_it(self):
        for name in ('algebra','order','probability','mechanical'):
            with self.subTest(name=name):
                source=dict(self.certificates[name]['source'],layout_enabled=False)
                cert=build_certificate(source); result=K.check_certificate(cert)
                self.assertFalse(result['exposure_complete'])
                self.assertTrue(result['unexposed'])
                with self.assertRaises(K.Rejected): K.check_certificate(cert,True)
    def test_zero_transition_names_and_nonfirst_useful_toggle(self):
        for spec in [dict(id='antichain',title='Antichain',kind='order',n=3,relations=[],editable_pairs=[],layout_enabled=False),
                     dict(id='layered',title='Layered order',kind='order',n=6,relations=[[0,2],[0,3],[1,2],[1,3],[2,4],[2,5],[3,4],[3,5]],editable_pairs=[[0,4],[1,2]],layout_enabled=False)]:
            self.assertEqual(K.check_certificate(build_certificate(spec))['status'],'accepted')
    def test_incomplete_reflection_is_not_in_the_language(self):
        spec=copy.deepcopy(self.certificates['polynomial_probe']['source'])
        spec['predicates'][-1]['pairs']=[['A','A']]
        with self.assertRaises(K.Rejected): K.validate(spec)
    def test_disabled_gesture_does_not_shrink_warrant_state_universe(self):
        spec=dict(self.certificates['probability']['source'],layout_enabled=False)
        state=dict(K.initial(spec),layout='1');K.validate_state(spec,state)
        self.assertEqual(K.observe(spec,state)['layout'],'1')
        with self.assertRaises(K.Rejected): K.step(spec,state,dict(type='layout',value='0'))
    def test_inside_isolator_exposure_is_verified(self):
        spec=copy.deepcopy(self.certificates['polynomial_probe']['source'])
        spec['domain']=['1','2'];spec['initial']='14141/10000'
        self.assertEqual(K.check_certificate(build_certificate(spec))['status'],'accepted')
    def test_singleton_leaf_has_no_relative_jump(self):
        spec=copy.deepcopy(self.certificates['polynomial_probe']['source'])
        spec['domain']=['0','0'];spec['initial']='0'
        cert=build_certificate(spec)
        self.assertEqual(cert['analysis']['strata']['jumps'],[])
        self.assertEqual(K.check_certificate(cert)['status'],'accepted')
    def test_nonconstant_coincidence_atoms_agree_with_certificate_convention(self):
        spec=dict(id='coincidence',title='Moving point coincidence',kind='polynomial_path',
                  layout_enabled=False,domain=['-1','1'],initial='0',
                  points=[dict(id='A',x=['0'],y=['0']),dict(id='B',x=['0','1'],y=['0','2'])],
                  predicates=[dict(id='meet',type='coincident',points=['A','B'])],task=dict(predicate='meet'))
        cert=build_certificate(spec)
        self.assertEqual(K.check_certificate(cert,True)['status'],'accepted')
        self.assertEqual(len(cert['analysis']['strata']['jumps']),1)
        self.assertEqual(cert['analysis']['strata']['jumps'][0]['parameter']['rational'],'0')
    def test_previous_frozen_holdout_is_an_explicit_regression(self):
        spec=json.loads((ROOT/'regressions/cubic_tracer_folding_gate.json').read_text())
        cert=build_certificate(spec)
        self.assertEqual(K.check_certificate(cert,True)['status'],'accepted')
        self.assertEqual(len(cert['analysis']['strata']['jumps']),7)
        self.assertEqual(cert['analysis']['exposure']['minimal_certificates'],[['tracer_above_axis']])


if __name__=='__main__': unittest.main()
