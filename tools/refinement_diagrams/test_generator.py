import copy
import importlib.util
import unittest


class GeneratorContract(unittest.TestCase):
    def compile(self, data, **kw):
        spec = importlib.util.find_spec('generator')
        self.assertIsNotNone(spec, 'The requested executable generator must exist')
        import generator
        return generator.compile_input(data, **kw)

    def test_implication_and_bit_flip(self):
        data = {'kind':'finite','objects':['a','b','c'],
                'predicates':{'P':[1,0,0], 'Q':[1,1,0]},
                'queries':[{'premises':['P'],'conclusion':'Q'}]}
        result = self.compile(data)
        q = result['algebra']['queries'][0]
        self.assertIsNone(q['witness'])
        self.assertEqual(q['plans'][0]['r'], ['0','1','0'])
        self.assertIn('REFINE',[x['rule'] for x in result['trace']])
        changed = copy.deepcopy(data)
        changed['predicates']['Q'][0] = 0
        q = self.compile(changed)['algebra']['queries'][0]
        self.assertEqual(q['witness'], 0)
        self.assertEqual(q['plans'][0]['r'][0], '-1')

    def test_quadratic_shear_and_singular(self):
        out = self.compile({'kind':'quadratic','A':[[0,1],[1,0]]})
        self.assertIsNotNone(out['algebra']['negative_index'])
        out = self.compile({'kind':'quadratic','A':[[1,1],[1,1]]})
        self.assertIsNone(out['algebra']['negative_index'])
        self.assertEqual(len(out['algebra']['kernel_basis']), 1)

    def test_empty_premises_and_vacuity(self):
        data={'kind':'finite','objects':['x'],'predicates':{'F':[0],'T':[1]},
              'queries':[{'premises':[],'conclusion':'T'},
                         {'premises':['F'],'conclusion':'F'},
                         {'premises':[],'conclusion':'F'}]}
        qs=self.compile(data)['algebra']['queries']
        self.assertEqual([q['witness'] for q in qs], [None,None,0])

    def test_general_maps_tag_disabled(self):
        data={'kind':'system','S':['one','two'],'T':['disabled'],
              'pi':['disabled','disabled'],'edits':{'step':{'one':'two'}}}
        a=self.compile(data)['algebra']['operations'][0]
        self.assertEqual(a['outcome_codes'], [0,1])
        self.assertEqual([g['code'] for g in a['fibers'][0]['groups']], [0,1])

    def test_refine_ablation(self):
        data={'kind':'quadratic','A':[[2,1],[1,2]]}
        self.compile(data)
        import generator
        with self.assertRaises(generator.SearchExhausted):
            generator.compile_input(data, disabled=['REFINE'])

    def test_rational_parsing_strict_ascii_and_positive_denominator(self):
        import generator
        from fractions import Fraction
        self.assertEqual(generator.rational('-1/2'), Fraction(-1, 2))
        self.assertEqual(generator.rational('+3/4'), Fraction(3, 4))
        self.assertEqual(generator.rational(0), Fraction(0))
        for bad in ('1/-2', '1/+2', '١/٢', '1/0', '1/2\n', '1.5', True, 1.5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    generator.rational(bad)
                with self.assertRaises(ValueError):
                    generator.compile_input({'kind': 'quadratic', 'A': [[bad]]})

    def test_cli_rejects_duplicate_json_keys(self):
        import json
        import subprocess
        import sys
        import tempfile
        from pathlib import Path
        root = Path(__file__).resolve().parent
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / 'dup.json'
            out = Path(tmp) / 'out'
            inp.write_text('{"kind": "quadratic", "A": [[1]], "A": [[-1]]}\n', encoding='utf-8')
            run = subprocess.run(
                [sys.executable, str(root / 'generator.py'), str(inp), '--out', str(out)],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(run.returncode, 2)
            payload = json.loads(run.stdout)
            self.assertIn('duplicate JSON key', payload['error'])


if __name__ == '__main__':
    unittest.main()
