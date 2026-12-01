import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import benchmarks
import engine
import checker

class EngineTests(unittest.TestCase):
    def reseal(self,r):
        r['claim_sha256']=checker._qhash(r['claim'])
        r['accounting']['supplied_by_claim']=copy.deepcopy(r['claim'])
        r['accounting']['derived_by_engine']['certificate_sha256']=checker._qhash(r['certificate'])
        r['rules_used']=[x['rule'] for x in r['trace']]
        r['accounting']['derived_by_engine']['rules']=r['rules_used']
        return r

    def test_all_training_outcomes_have_independent_certificates(self):
        for item in benchmarks.training_items():
            with self.subTest(item=item['id']):
                r=engine.solve(item['claim'])
                self.assertEqual(r['status'],item['expected'])
                checker.verify_record(r,item['claim'])

    def test_disabled_root_rule_never_fires(self):
        for ident in ['A02F','A03F','A04F']:
            c=next(x['claim'] for x in benchmarks.training_items() if x['id']==ident)
            r=engine.solve(c,{'R_LIFT'})
            self.assertNotIn('R_LIFT',r['rules_used'])
            checker.verify_record(r,c)

    def test_unsupported_semantic_fields_are_not_discarded(self):
        c=next(x['claim'] for x in benchmarks.training_items() if x['id']=='B01F')
        c=copy.deepcopy(c); c['hypotheses']=[{'rel':'lt','left':'n','right':0}]
        with self.assertRaises(ValueError): engine.solve(c)
        c.pop('hypotheses'); c['domain_override']='negative integers'
        with self.assertRaises(ValueError): engine.solve(c)

    def test_titles_cannot_change_search(self):
        c=benchmarks.training_items()[0]['claim']; r=engine.solve(c)
        labelled=copy.deepcopy(c); labelled.update(title='invented method hint',name='unrelated',id='unused')
        self.assertEqual(r,engine.solve(labelled))

    def test_undefined_radical_is_not_certified_after_symbolic_simplification(self):
        c=benchmarks.real(['pow',['pow','x','1/2'],4],0,{'x':'real'})
        r=engine.solve(c)
        self.assertEqual(r['status'],'unknown')
        self.assertFalse(checker.verify_record(r,c)['mathematical_certificate_checked'])

    def test_algebraic_coefficient_is_lifted_or_honestly_unsupported(self):
        c=benchmarks.real(['mul',['pow',2,'1/2'],'x'],0,{'x':'nonnegative'})
        r=engine.solve(c)
        checker.verify_record(r,c)
        self.assertIn(r['status'],('proved','unknown'))

    def test_noncanonical_scalar_rejected(self):
        c=benchmarks.real(['add','a','01'],0,{'a':'nonnegative'})
        with self.assertRaises(ValueError): engine.solve(c)

    def test_source_rebinding_rejected(self):
        c=benchmarks.training_items()[0]['claim']; r=engine.solve(c)
        altered=copy.deepcopy(c); altered['conclusion']['left']=0
        with self.assertRaises(ValueError): checker.verify_record(r,altered)

    def test_standalone_source_schema_does_not_ignore_new_constraints(self):
        c=next(x['claim'] for x in benchmarks.training_items() if x['id']=='C02')
        for field in ['top','conclusion']:
            r=engine.solve(c)
            if field=='top': r['claim']['integer_weights_required']=True
            else: r['claim']['conclusion']['integer_weights_required']=True
            self.reseal(r)
            with self.assertRaises(ValueError): checker.verify_record(r)

    def test_boolean_is_not_the_same_source_byte_value_as_integer(self):
        c=next(x['claim'] for x in benchmarks.training_items() if x['id']=='C02')
        r=engine.solve(c); changed=copy.deepcopy(c); changed['A'][0][0]=True
        with self.assertRaises(ValueError): checker.verify_record(r,changed)

    def test_false_triggers_and_reordered_steps_rejected_after_rehash(self):
        for ident in ['A01','A07','B01','C01','C08']:
            c=next(x['claim'] for x in benchmarks.training_items() if x['id']==ident)
            r=engine.solve(c); r['trace'][0]['trigger']='unrelated invented trigger'
            with self.assertRaises(ValueError): checker.verify_record(self.reseal(r),c)
            r=engine.solve(c); r['trace'].reverse()
            with self.assertRaises(ValueError): checker.verify_record(self.reseal(r),c)

    def test_mixed_certificate_discriminator_rejected(self):
        c=next(x['claim'] for x in benchmarks.training_items() if x['id']=='C02')
        r=engine.solve(c); r['certificate']['type']='real_counterexample'
        with self.assertRaises(ValueError): checker.verify_record(self.reseal(r),c)

if __name__=='__main__': unittest.main()
