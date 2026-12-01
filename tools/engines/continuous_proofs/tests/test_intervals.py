import importlib.util
import unittest
from fractions import Fraction as F
from pathlib import Path


class RationalLogTests(unittest.TestCase):
    def api(self):
        self.assertTrue((Path(__file__).resolve().parents[1]/'intervals.py').exists(),
                        'certified logarithm intervals are not implemented')
        from intervals import log_bounds
        return log_bounds

    def test_log_two_tight_rational_enclosure(self):
        lo,hi=self.api()(F(2),40)
        self.assertLess(lo,hi)
        self.assertLess(hi-lo,F(1,10**35))
        self.assertGreater(lo,F(6931471805599453,10**16))
        self.assertLess(hi,F(6931471805599454,10**16))

    def test_reciprocal_and_extreme_range(self):
        f=self.api()
        lo,hi=f(F(2**1000),40)
        a,b=f(F(2),40)
        self.assertEqual((lo,hi),(1000*a,1000*b))
        c,d=f(F(1,2),40)
        self.assertEqual((c,d),(-b,-a))

    def test_zero_is_not_logarithm(self):
        with self.assertRaises(ValueError):self.api()(F(0),40)


if __name__=='__main__': unittest.main()
