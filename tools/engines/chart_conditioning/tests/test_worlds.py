import importlib
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))


class WorldTests(unittest.TestCase):
    def worlds(self):
        self.assertTrue((ROOT/'make_instances.py').exists(),'contrasting systems must be encoded')
        return importlib.import_module('make_instances').make_all()

    def test_three_worlds_and_no_prefreeze_holdout(self):
        cases=self.worlds()
        self.assertEqual(set(s['world'] for s in cases),{'W1','W2','W3'})
        self.assertGreaterEqual(len(cases),16)

    def test_incidence_configuration_counts(self):
        cases={s['id']:s for s in self.worlds()}
        for name,n in [('pappus_1',9),('desargues_64',10)]:
            s=cases[name]
            pairs=s['structures'][0]['pairs']
            self.assertEqual(len(s['points']),n)
            self.assertEqual(len(s['lines']),n)
            self.assertEqual(len(pairs),3*n)
            self.assertTrue(all(sum(p==point['id'] for p,l in pairs)==3 for point in s['points']))
            self.assertTrue(all(sum(l==line['id'] for p,l in pairs)==3 for line in s['lines']))

    def test_optimal_packing_and_exponential_class(self):
        import analyzer
        cases={s['id']:s for s in self.worlds()}
        for k in [3,5]:
            r=analyzer.analyze(cases['grid_'+str(k)])
            self.assertEqual(F(r['candidates'][0]['mu']),F(1,2*(k-1)))
            self.assertEqual(F(r['optima'][0]['value']),F(1,2*(k-1)))
        for n in [4,10]:
            r=analyzer.analyze(cases['chain_'+str(n)])
            self.assertEqual(F(r['candidates'][0]['mu']),F(1,2**(n+1)))
            self.assertEqual(F(r['optima'][0]['value']),F(1,2**(n+1)))

    def test_root_zoom_attains_half_and_log_gain(self):
        import analyzer
        cases={s['id']:s for s in self.worlds()}
        for name in ['roots_64','roots_4096','roots_phase']:
            r=analyzer.analyze(cases[name]);best=next(c for c in r['candidates'] if c['id']==r['best'])
            self.assertEqual(best['mu'],'1/2')
        r=analyzer.analyze(cases['powers_two_16'])
        raw=r['candidates'][0];best=next(c for c in r['candidates'] if c['id']==r['best'])
        self.assertEqual(F(best['mu'])/F(raw['mu']),F(8192,3))

    def test_logarithmic_rows_have_continuous_upper_certificates(self):
        import analyzer
        cases={s['id']:s for s in self.worlds()}
        for name in ['powers_two_16','powers_ten_6']:
            r=analyzer.analyze(cases[name])
            best=next(c for c in r['candidates'] if c['id']==r['best'])
            self.assertEqual(len(r['optima']),1)
            self.assertEqual(r['optima'][0]['value'],best['mu'])


if __name__=='__main__':
    unittest.main()
