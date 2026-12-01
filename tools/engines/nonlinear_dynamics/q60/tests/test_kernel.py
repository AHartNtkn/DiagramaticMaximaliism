import unittest
from fractions import Fraction

from kernel import Kernel, Unsupported
from symbolic import parse_expr, symbol_table
from intervals import evaluate, log_bounds


class ExactKernelTests(unittest.TestCase):
    def setUp(self):
        self.spec = {'symbols': {'x': {'real': True}, 'y': {'real': True}, 'm': {'real': True}}}
        self.k = Kernel(self.spec)

    def test_parser_rejects_code_and_undeclared_names(self):
        for text in ['__import__("os")', 'x.__class__', 'lambda: 1', '[x][0]', 'unknown+1', '0.1*x']:
            with self.subTest(text=text), self.assertRaises(ValueError):
                self.k.p(text)

    def test_real_nonlinear_ideal_identity(self):
        x,y,m = [self.k.symbols[n] for n in ['x','y','m']]
        f=m*x-y-x*(x*x+y*y)
        g=x+m*y-y*(x*x+y*y)
        self.k.identity(x*g-y*f,x*x+y*y)
        self.assertEqual(self.k.trace[-1]['op'],'identity')
        with self.assertRaises(ValueError):
            self.k.identity(x*g-y*f,x*x+y*y+1)

    def test_derivative_and_nullspace_are_exact(self):
        x,y = self.k.symbols['x'], self.k.symbols['y']
        self.assertEqual(self.k.differentiate(x*x+y*y,x),2*x)
        ns=self.k.nullspace([[1,1,0],[0,1,1]])
        self.assertEqual(len(ns),1)
        self.assertEqual(list(ns[0]),[1,-1,1])

    def test_elimination_preserves_parameter_degeneracy(self):
        x,y,m = [self.k.symbols[n] for n in ['x','y','m']]
        gb=self.k.groebner([m*x-y,x*x+y*y],[x,y,m])
        self.assertEqual(gb.reduce(m*x-y)[1],0)

    def test_symbolic_nullspace_declares_generic_field_scope(self):
        self.assertEqual(self.k.nullspace([[self.k.p('m')]]),[])
        self.assertEqual(self.k.trace[-1]['specialization'],'generic_only')
        self.assertEqual(self.k.trace[-1]['field_generators'],['m'])

    def test_raw_cancelled_pole_is_rejected_before_simplification(self):
        for raw in ['x/x','(x**2-1)/(x-1)','log(x)-log(x)','sqrt(x)**2']:
            spec={**self.spec,'kind':'convex','variable':'x','dual_variable':'y','domain':[None,None],'expression':raw}
            with self.subTest(raw=raw),self.assertRaises(Unsupported):Kernel(spec)

    def test_independent_auditor_preserves_exact_nondyadic_roots(self):
        from audit_intervals import root_enclose
        self.assertEqual(root_enclose(Fraction(1,10**18),2),(Fraction(1,10**9),Fraction(1,10**9)))

    def test_ablation_prevents_real_primitive(self):
        for name in ['differentiate','nullspace','eliminate','interval']:
            k=Kernel(self.spec,disabled=[name])
            with self.subTest(name=name), self.assertRaises(Unsupported):
                {'differentiate':lambda:k.differentiate(k.p('x*x'),k.p('x')),
                 'nullspace':lambda:k.nullspace([[1,2]]),
                 'eliminate':lambda:k.groebner([k.p('x*x-1')],[k.p('x')]),
                 'interval':lambda:k.interval(k.p('log(2)'))}[name]()

    def test_log_bounds_are_rational_and_narrow(self):
        lo,hi=log_bounds(Fraction(2))
        self.assertLess(lo, Fraction(693147180560,10**12))
        self.assertGreater(hi,Fraction(693147180559,10**12))
        self.assertLess(hi-lo,Fraction(1,10**40))
        self.assertEqual(log_bounds(Fraction(1)),(Fraction(0),Fraction(0)))

    def test_intervals_reject_zero_crossing_denominator(self):
        with self.assertRaises(ValueError):
            self.k.interval(self.k.p('1/x'),{'x':['-1','1']})

    def test_square_and_root_interval(self):
        self.assertEqual(self.k.interval(self.k.p('x**2'),{'x':['-2','3']}),(Fraction(0),Fraction(9)))
        lo,hi=self.k.interval(self.k.p('sqrt(2)'))
        self.assertLessEqual(lo*lo,2)
        self.assertGreaterEqual(hi*hi,2)
        self.assertLess(hi-lo,Fraction(1,10**20))

    def test_entropy_sum_keeps_rational_logarithmic_vocabulary(self):
        expr=self.k.p('-(log(1/3)/3 + 2*log(2/3)/3)/log(2)')
        lo,hi=self.k.interval(expr)
        self.assertGreater(lo,Fraction(918295834054,10**12))
        self.assertLess(hi,Fraction(918295834055,10**12))


if __name__ == '__main__':
    unittest.main()
