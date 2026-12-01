from fractions import Fraction as Q
import unittest
import synth as S

class ExactAlgebra(unittest.TestCase):
    def test_even_multiplicity_is_not_first_failure(self):
        # (t-1/4)^2*(3/4-t): touching 1/4 is not a failure.
        q=S.umul(S.upow([-Q(1,4),Q(1)],2),[Q(3,4),-Q(1)])
        roots=S.roots_on_unit(q)
        self.assertEqual(roots,[dict(kind='rational',value='1/4'),dict(kind='rational',value='3/4')])
        self.assertEqual(S.first_negative_threshold(q,roots),roots[1])

    def test_multiple_truth_reentries(self):
        q=S.umul(S.umul([-Q(1,4),Q(1)],[-Q(1,2),Q(1)]),[Q(3,4),-Q(1)])
        roots=S.roots_on_unit(q)
        self.assertEqual([r['value'] for r in roots],['1/4','1/2','3/4'])
        self.assertEqual(S.first_negative_threshold(q,roots),roots[0])
        self.assertEqual([S.ueval(q,t)>=0 for t in map(Q,['0','1/3','2/3','1'])],[True,False,True,False])

    def test_root_zero_immediate_failure(self):
        q=[Q(0),-Q(1)]
        self.assertEqual(S.first_negative_threshold(q,S.roots_on_unit(q)),dict(kind='rational',value='0'))

    def test_irrational_threshold_exact_isolation(self):
        q=[Q(1),Q(0),-Q(2)]
        roots=S.roots_on_unit(q)
        self.assertEqual(len(roots),1)
        a,b=map(Q,[roots[0]['lo'],roots[0]['hi']])
        self.assertGreater(S.ueval(q,a),0)
        self.assertLess(S.ueval(q,b),0)
        self.assertLessEqual(b-a,Q(1,65536))

    def test_close_roots_do_not_depend_on_python_recursion_depth(self):
        a=2**62-1
        p={(1,10):Q(1),(0,10):-Q(1,2),(3,0):Q(-2*a*a),
           (2,0):Q(5*a*a-4*a),(1,0):Q(-4*a*a+6*a-2),(0,0):Q((a-1)**2)}
        q=S.restrict(p,[Q(0),Q(1,2**127)],[Q(1),Q(0)])
        roots=S.roots_on_unit(q)
        self.assertEqual(len(roots),3)
        self.assertEqual(roots[0],dict(kind='rational',value='1/2'))
        from test_checker import CHECKER
        CHECKER.check_roots(q,roots)

    def test_polynomial_line_identity(self):
        p={(3,2):Q(7,3),(0,4):-Q(2),(0,0):Q(5)}
        a,b=[Q(1,3),Q(-1,2)],[Q(-2,3),Q(3,2)]
        q=S.restrict(p,a,b)
        for t in [Q(0),Q(1,17),Q(1,2),Q(1)]:
            self.assertEqual(S.ueval(q,t),S.evaluate(p,[x+t*(y-x) for x,y in zip(a,b)]))

    def test_non_psd_has_no_false_sos(self):
        self.assertIsNone(S.sos_proof({(2,0):Q(1),(0,2):Q(-1)}))

    def test_linear_nonconstant_is_not_sos(self):
        self.assertIsNone(S.sos_proof({(1,0):Q(1)}))

    def test_odd_cycle_all_edge_subsets(self):
        edges=[(0,1),(1,2),(2,3),(3,4),(0,4)]
        for mask in range(1<<5):
            e=[a for j,a in enumerate(edges) if mask>>j&1]
            self.assertEqual(S.coloring(5,e) is None,mask==31)

    def test_farkas_normalization_prevents_scaling_margin(self):
        rows=[(Q(1),Q(0),Q(0),Q(0)),(Q(0),Q(1),Q(0),Q(0)),(Q(-1),Q(-1),Q(0),Q(-1))]
        self.assertEqual(S.farkas_circuits(rows),[(Q(1,3),)*3])
        self.assertEqual(S.weighted_rhs(rows,(Q(1,3),)*3,Q(1)),-Q(1,3))

    def test_strict_pair_excludes_boundary_only_intersection(self):
        rows=[(Q(1),Q(0),Q(0),Q(0)),(Q(-1),Q(0),Q(0),Q(0)),(Q(0),Q(1),Q(1),Q(0)),(Q(0),Q(-1),Q(1),Q(0))]
        self.assertIsNotNone(S.feasible_point(rows,Q(0)))
        self.assertIsNone(S.strict_point(rows,Q(0)))

    def test_empty_rectangle_rejected(self):
        c=dict(schema='q74-claim-v1',id='bad',title='bad',kind='polynomial',terms=[dict(c='1',e=[0,0])],domain=[['0','0'],['0','1']],search_height=1,deceptive=['0','0'])
        with self.assertRaises(ValueError): S.synthesize(c)

    def test_rational_alias_and_float_rejected(self):
        for x in ['2/2','0/1','0.5','+1',1,0.5]:
            with self.assertRaises((ValueError,TypeError)): S.rational(x)

    def test_pareto_keeps_unweighted_tradeoff(self):
        xs=[(0,1,Q(1),1,'a'),(1,2,Q(3),1,'b'),(2,3,Q(2),2,'c')]
        self.assertEqual([r[2] for r in S.pareto(xs)],['a','b'])

    def test_search_exhaustion_is_not_proof(self):
        c=dict(schema='q74-claim-v1',id='small',title='Bounded search',kind='graph',max_vertices=2,max_degree=2)
        r=S.synthesize(c)
        self.assertEqual(r['status'],'bounded_unknown')
        self.assertIsNone(r['proof'])

if __name__=='__main__': unittest.main()
