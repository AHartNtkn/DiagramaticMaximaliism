import unittest
from pathlib import Path
import json,copy


class AnalyticTests(unittest.TestCase):
    def test_certificate_rejects_corrupted_root_and_sign(self):
        self.assertTrue((Path(__file__).resolve().parents[1]/'analytic_check.py').exists(),
                        'independent analytic checker is not implemented')
        import sympy as s
        from engine import derive
        from symbolic import Language
        from analytic_check import verify_slice_analytic
        spec=json.loads((Path(__file__).resolve().parents[1]/'specs/probability.json').read_text())
        lang=Language(spec)
        parse=lambda source,env:lang.parse(source,extra=tuple(env))
        sl=derive(spec)['probabilities'][0]['slices'][0]
        expression=lang.parse(sl['interaction'],extra=sl['parameters'])
        verify_slice_analytic(sl['analytic'],expression,sl['parameters'],parse)
        bad=copy.deepcopy(sl['analytic']);bad['edges'][0]['root_bracket']=['1/4','1/3']
        with self.assertRaises(ValueError):verify_slice_analytic(bad,expression,sl['parameters'],parse)
        bad=copy.deepcopy(sl['analytic']);bad['directions'][0]['positive_chart']['coefficients'][0]['coefficient']='-100'
        with self.assertRaises(ValueError):verify_slice_analytic(bad,expression,sl['parameters'],parse)


if __name__=='__main__':unittest.main()
