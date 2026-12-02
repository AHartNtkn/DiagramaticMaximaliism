import importlib.util
import pathlib
import unittest

P = pathlib.Path(__file__).with_name('algebra_part.py')

def run(job):
    if not P.exists():
        raise RuntimeError('Exact algebra implementation is absent')
    spec = importlib.util.spec_from_file_location('algebra_part', P)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ra_dispatch(job)

class AlgebraTests(unittest.TestCase):
    def test_complex_root_rank_is_not_real_count(self):
        result = run({'kind':'univariate','f':['1','0','1'],'g':['1']})
        self.assertEqual(result['hermite']['matrix'], [['2','0'],['0','-2']])
        self.assertEqual(result['hermite']['inertia'], [1,1,0])
        self.assertEqual(result['hermite']['signature'], 0)
        self.assertEqual(result['real_root_count'], 0)

    def test_irrational_roots_and_signs(self):
        result = run({'kind':'univariate','f':['-2','0','1'],'g':['0','1']})
        self.assertEqual(result['real_root_count'], 2)
        self.assertEqual([r['g_sign'] for r in result['roots']], [-1,1])
        self.assertEqual(result['tarski_query'], 0)

    def test_repeated_root_and_zero_weight(self):
        result = run({'kind':'univariate','f':['1','-2','1'],'g':['-1','1']})
        self.assertEqual(result['real_root_count'], 1)
        self.assertEqual(result['hermite']['inertia'], [0,0,2])
        self.assertEqual(result['roots'][0]['g_sign'], 0)
        self.assertEqual(result['roots'][0]['multiplicity'], 2)
        self.assertEqual(result['roots'][0]['first_nonzero_derivative_sign'], 1)

    def test_irrational_parameter_sections(self):
        result = run({'kind':'cad','variables':['x','y'],
            'polynomials':[[['1',2,0],['1',0,2],['-2',0,0]]],
            'formula':{'op':'=','poly':0}, 'root_polynomial':0})
        counts = {c['root_count'] for c in result['cells'] if c['level']==1}
        self.assertEqual(counts, {0,1,2})
        critical = [c for c in result['cells'] if c['level']==1 and c['root_count']==1]
        self.assertEqual(len(critical), 2)
        self.assertTrue(all(isinstance(c['sample'][0], dict) for c in critical))

    def test_two_irrational_coordinate_tower(self):
        result = run({'kind':'cad','variables':['x','y'],
            'polynomials':[[['1',2,0],['-2',0,0]],[['1',0,2],['-1',1,0]]],
            'formula':{'op':'and','args':[{'op':'=','poly':0},{'op':'=','poly':1}]}})
        points = [c for c in result['cells'] if c['level']==2 and c.get('truth')]
        self.assertEqual(len(points), 2)
        self.assertTrue(all(c['dimension']==0 for c in points))

    def test_exact_discriminant(self):
        result = run({'kind':'cad','variables':['a','b','x'],
            'polynomials':[[['1',0,0,4],['1',1,0,2],['1',0,1,0]]]})
        self.assertEqual(result['elimination']['polynomials'][0]['discriminant'],
                         [['256',0,3],['-128',2,2],['16',4,1]])

    def test_reject_unknown_job_key(self):
        with self.assertRaises(ValueError):
            run({'kind':'univariate','f':['1','0','1'],'claimed_count':2})

    def test_quantifier_alternation(self):
        result = run({'kind':'cad','variables':['a','x'],
            'polynomials':[[['1',0,2],['-1',1,0]]], 'formula':{'op':'=','poly':0},
            'quantifiers':[{'var':'a','kind':'forall'},{'var':'x','kind':'exists'}]})
        self.assertFalse(result['cells'][0]['truth'])

    def test_univariate_offdiagonal_congruence(self):
        result = run({'kind':'univariate','f':['-1','0','1'],'g':['0','1']})
        self.assertEqual(result['hermite']['matrix'], [['0','2'],['2','0']])
        self.assertEqual(result['hermite']['inertia'], [1,1,0])
        self.assertEqual(result['hermite']['block_ldlt']['D'], [['0','2'],['2','0']])
        self.assertEqual(result['hermite']['block_ldlt']['L'], [['1','0'],['0','1']])
        self.assertEqual(result['hermite']['block_ldlt']['permutation'], [0,1])

    def test_acnode_section_preserved(self):
        result = run({'kind':'cad','variables':['x','y'],
            'polynomials':[[['1',0,2],['-1',3,0],['1',2,0]]],
            'formula':{'op':'=','poly':0}, 'root_polynomial':0})
        points = [c for c in result['cells'] if c['level']==2 and c['dimension']==0 and c.get('truth')]
        self.assertGreaterEqual(len(points), 2)

    def test_nullification(self):
        result = run({'kind':'cad','variables':['a','x'],
            'polynomials':[[['1',1,1]]],
            'formula':{'op':'=','poly':0},
            'quantifiers':[{'var':'x','kind':'exists'}]})
        self.assertTrue(all(c['truth'] for c in result['cells'] if c['level']==1))

    def test_quartic_counts(self):
        result = run({'kind':'cad','variables':['a','b','x'],
            'polynomials':[[['1',0,0,4],['1',1,0,2],['1',0,1,0]]],
            'root_polynomial':0})
        counts = {c['root_count'] for c in result['cells'] if c['level']==2}
        self.assertEqual(counts, {0,1,2,3,4})

    def test_universal_cubic(self):
        result = run({'kind':'cad','variables':['a','b','x'],
            'polynomials':[[['1',0,0,3],['1',1,0,1],['1',0,1,0]],[['1',0,0,1]]],
            'formula':{'op':'implies','args':[{'op':'>=','poly':1},{'op':'>=','poly':0}]},
            'quantifiers':[{'var':'x','kind':'forall'}]})
        answers = {c['truth'] for c in result['cells'] if c['level']==2}
        self.assertEqual(answers, {False,True})

if __name__ == '__main__':
    unittest.main()
