import copy
import unittest
from fractions import Fraction as F
import continuous_backend as C
import polynomial as P


class PolynomialTests(unittest.TestCase):
    def test_sturm_repeated_and_irrational_roots(self):
        # (t^2-2)^2 has precisely two distinct real roots.
        p = [F(4), F(0), F(-4), F(0), F(1)]
        roots = P.isolate(p, F(-2), F(2))
        self.assertEqual(len(roots), 2)
        self.assertTrue(F(roots[0]['interval'][1]) < 0 < F(roots[1]['interval'][0]))
        for root in roots:
            self.assertEqual(P.sign_at_root(p, root, P.squarefree(p)), 0)
    def test_endpoint_roots_and_singleton(self):
        self.assertEqual(len(P.isolate([0, -1, 1], F(0), F(1))), 2)
        self.assertEqual(P.isolate([0,1], F(0), F(0))[0]['rational'], '0')
    def test_no_roots(self):
        self.assertEqual(P.isolate([1,0,1],F(-3),F(3)), [])
    def test_rational_string_polynomial_arithmetic(self):
        self.assertEqual(P.add(['1'],['2']),[F(3)])
        self.assertEqual(P.sub(['1'],['2']),[F(-1)])


class ContinuousTests(unittest.TestCase):
    def setUp(self):
        self.prob = dict(id='prob',title='Probability',kind='probability',layout_enabled=True)
        self.mech = dict(id='mechanics',title='Mechanics',kind='mechanical',a='1',b='1',layout_enabled=True)
    def test_probability_full_fiber_pairwise_identical(self):
        base = C.initial(self.prob)
        expected = C.observe(self.prob,base)['pairs']
        for t in ['-1','-1/2','0','1/2','1']:
            s=C.step(self.prob,base,dict(type='fiber',value=t))
            v=C.observe(self.prob,s)
            self.assertEqual(v['pairs'],expected)
            self.assertEqual(v['interaction_sign'],0 if t=='0' else -1)
        self.assertEqual(sum(map(F,C.observe(self.prob,base)['probabilities'])),1)
    def test_copy_markov_endpoints_and_positive_interaction(self):
        for t in ['0','1/2','1']:
            s=C.step(self.prob,C.initial(self.prob),dict(type='copy',value=t))
            v=C.observe(self.prob,s)
            self.assertEqual(v['markov'],t in ['0','1'])
            self.assertEqual(v['interaction_sign'],0 if t=='0' else 1)
    def test_reset_is_in_every_law_ledger_and_can_break_markov(self):
        for spec in (self.prob,self.mech):
            for law in C.analyze(spec)['laws']: self.assertIn('reset',law['gestures'])
        uniform=C.step(self.prob,C.initial(self.prob),dict(type='fiber',value='0'))
        self.assertTrue(C.observe(self.prob,uniform)['markov'])
        self.assertFalse(C.observe(self.prob,C.step(self.prob,uniform,dict(type='reset')))['markov'])
    def test_probability_derived_nullspace(self):
        a=C.analyze(self.prob)
        self.assertEqual(a['derived']['rank'],7)
        self.assertEqual(a['derived']['nullity'],1)
        self.assertEqual(a['derived']['fiber_zero'],'0')
    def test_energy_and_damping_strata(self):
        s=C.initial(self.mech)
        for e,k in [('-1/2','empty'),('-1/4','two_points'),('-1/8','two_loops'),('0','figure_eight'),('1','one_loop')]:
            x=C.step(self.mech,s,dict(type='energy',value=e))
            self.assertEqual(C.observe(self.mech,x)['level_type'],k)
        for g,k in [('0','center'),('2','focus'),('3','node')]:
            x=C.step(self.mech,s,dict(type='damping',value=g))
            self.assertEqual(C.observe(self.mech,x)['well_type'],k)
        m=dict(self.mech,a='1/2')
        x=C.step(m,C.initial(m),dict(type='damping',value='2'))
        self.assertEqual(C.observe(m,x)['well_type'],'critical_node')
    def test_phase_guard_and_sheet(self):
        s=C.initial(self.mech)
        original=copy.deepcopy(s)
        with self.assertRaises(ValueError): C.step(self.mech,s,dict(type='phase',q='-1',sheet=1))
        with self.assertRaises(ValueError): C.step(self.mech,s,dict(type='phase',q='1',sheet=-1))
        self.assertEqual(s,original)
        v=C.observe(self.mech,C.step(self.mech,s,dict(type='phase',q='11/10',sheet=1)))
        self.assertTrue(v['marker_valid'])
    def test_locked_layout_reports_failure(self):
        p=dict(self.prob,layout_enabled=False)
        a=C.analyze(p)
        row=next(x for x in a['exposure']['catalogue'] if x['id']=='label_collinearity')
        self.assertEqual(row['warrant'],'Incidental')
        self.assertFalse(row['exposed'])
        self.assertEqual(row['missing_gesture'],dict(type='layout',value='1'))
        with self.assertRaises(ValueError): C.step(p,C.initial(p),dict(type='layout',value='1'))
    def test_action_and_state_grammar_are_exact(self):
        s=C.initial(self.prob)
        for action in [dict(type='fiber',value='0.5'),dict(type='fiber',value='1e-2'),dict(type='fiber',value='١'),dict(type='fiber',value='\u00851'),dict(type='fiber',value='\ufeff1'),dict(type='fiber',value='\u00a01'),dict(type='fiber',value='0',extra=True),dict(type='reset',value='0')]:
            with self.assertRaises(ValueError): C.step(self.prob,s,action)
        for state in [dict(s,u='2'),dict(s,arm='bad'),dict(s,u='2/2'),dict(s,extra=0)]:
            with self.assertRaises(ValueError): C.observe(self.prob,state)
        for spec in [dict(self.prob,id=''),dict(self.prob,title='')]:
            with self.assertRaises(ValueError): C.validate(spec)
    def test_locked_layout_has_no_relative_jump(self):
        p=C.analyze(dict(self.prob,layout_enabled=False))
        self.assertEqual(p['strata']['layout'],[])
        self.assertEqual(p['strata']['dimension']['accessibility_dimension'],1)
        self.assertNotIn('layout',p['laws'][0]['gestures'])
    def test_polynomial_exact_boundary_and_exposure(self):
        spec=dict(id='path',title='Path',kind='polynomial_path',domain=['-1','1'],initial='0',
            points=[dict(id='A',x=['-1'],y=['0']),dict(id='B',x=['1'],y=['0']),dict(id='C',x=['0'],y=['0','1'])],
            predicates=[dict(id='flat',type='collinear',points=['A','B','C']),dict(id='fixed',type='coincident',points=['A','A'])],
            task=dict(predicate='fixed'),layout_enabled=False)
        a=C.analyze(spec)
        self.assertEqual(len(a['strata']['jumps']),1)
        c=next(c for c in a['exposure']['catalogue'] if c['id']=='flat')
        self.assertEqual(c['warrant'],'Incidental')
        self.assertTrue(c['exposed'])
    def test_parallel_zero_segment_is_false(self):
        spec=dict(id='path',title='Path',kind='polynomial_path',domain=['0','1'],initial='0',
            points=[dict(id='A',x=['0'],y=['0']),dict(id='B',x=['0','1'],y=['0']),dict(id='C',x=['2'],y=['0'])],
            predicates=[dict(id='parallel',type='parallel',segments=[['A','B'],['A','C']])],
            task=dict(predicate='parallel'),layout_enabled=False)
        self.assertFalse(C.observe(spec,C.initial(spec))['task'])
        self.assertTrue(C.observe(spec,C.step(spec,C.initial(spec),dict(type='parameter',value='1')))['task'])
    def test_polynomial_source_arrays_do_not_accept_strings(self):
        source=dict(id='grammar',title='Exact source grammar',kind='polynomial_path',domain=['0','1'],initial='0',
            points=[dict(id='A',x=['0'],y=['0']),dict(id='B',x=['1'],y=['0']),dict(id='C',x=['0'],y=['0','1'])],
            predicates=[dict(id='flat',type='collinear',points=['A','B','C'])],
            task=dict(predicate='flat'),layout_enabled=False)
        cases=[]
        for key,value in [('domain','01'),('points','ABC'),('predicates','flat'),('task','predicate')]:
            candidate=copy.deepcopy(source);candidate[key]=value;cases.append(candidate)
        candidate=copy.deepcopy(source);candidate['points'][0]['x']='0';cases.append(candidate)
        candidate=copy.deepcopy(source);candidate['predicates'][0]['points']='ABC';cases.append(candidate)
        candidate=copy.deepcopy(source);candidate['predicates'][0]=dict(id='flat',type='coincident',points='AB');cases.append(candidate)
        for segments in ['ABCD',['AB',['A','C']]]:
            candidate=copy.deepcopy(source);candidate['predicates'][0]=dict(id='flat',type='parallel',segments=segments);cases.append(candidate)
        for pairs in ['ABCC',['AB',['C','C']]]:
            candidate=copy.deepcopy(source);candidate['predicates'][0]=dict(id='flat',type='reflection',axis='vertical',pairs=pairs);cases.append(candidate)
        for candidate in cases:
            with self.subTest(source=candidate):
                with self.assertRaises(ValueError): C.validate(candidate)
    def test_adjacent_isolators_have_a_valid_shared_endpoint_sample(self):
        spec=dict(id='near',title='Close irrational roots',kind='polynomial_path',domain=['-1','1'],initial='0',
            points=[dict(id='A',x=['0'],y=['0']),dict(id='B',x=['1'],y=['0']),dict(id='C',x=['0'],y=['-1/50000000','0','1'])],
            predicates=[dict(id='flat',type='collinear',points=['A','B','C'])],
            task=dict(predicate='flat'),layout_enabled=False)
        analysis=C.analyze(spec)
        self.assertEqual(len(analysis['strata']['jumps']),2)
        self.assertTrue(any(c['sample']=='0' and c['kind']=='interval' for c in analysis['derived']['cells']))
    def test_algebraic_exposure_inside_root_isolator_moves_toward_root(self):
        spec=dict(id='prefix',title='Prefix witness',kind='polynomial_path',domain=['1','2'],initial='14141/10000',
            points=[dict(id='A',x=['0'],y=['0']),dict(id='B',x=['1'],y=['0']),dict(id='C',x=['0'],y=['4','0','-4','0','1'])],
            predicates=[dict(id='above',type='orientation',points=['A','B','C'],relation='positive'),dict(id='fixed',type='coincident',points=['A','A'])],
            task=dict(predicate='fixed'),layout_enabled=False)
        analysis=C.analyze(spec)
        cue=next(c for c in analysis['exposure']['catalogue'] if c['id']=='above')
        endpoint=F(cue['witness']['actions'][0]['value'])
        self.assertGreater(endpoint,F(spec['initial']))
        self.assertGreater(endpoint*endpoint,2)


if __name__=='__main__': unittest.main()
