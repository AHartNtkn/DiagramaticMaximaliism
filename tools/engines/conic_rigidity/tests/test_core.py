import importlib.util
import pathlib
import unittest
from fractions import Fraction as F

ROOT = pathlib.Path(__file__).resolve().parents[1]


class CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = ROOT / 'synth.py'
        if path.exists():
            spec = importlib.util.spec_from_file_location('synth', path)
            cls.s = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.s)
        else:
            cls.s = None

    def available(self):
        self.assertIsNotNone(self.s, 'exact synthesizer has not been implemented')
        return self.s

    def test_zero_diagonal_indefinite_pivot(self):
        s = self.available()
        self.assertEqual(s.ldl([[F(0), F(3)], [F(3), F(0)]])['inertia'], [1, 1, 0])

    def test_equilateral_minimum_dimension(self):
        s = self.available()
        c = s.edm({'D': [[0, 1, 1], [1, 0, 1], [1, 1, 0]]})
        self.assertEqual(c['rank'], 2)
        self.assertEqual(c['factor']['inertia'], [2, 0, 1])
        self.assertEqual(c['cayley_menger'], F(-3))

    def test_regular_tetrahedron_dimension_obstruction(self):
        s = self.available()
        c = s.edm({'D': [[int(i != j) for j in range(4)] for i in range(4)]})
        self.assertEqual(c['min_dimension'], 3)
        self.assertEqual(c['cayley_menger'], F(4))

    def test_claw_negative_direction(self):
        s = self.available()
        c = s.edm({'D': [[0, 1, 1, 1], [1, 0, 4, 4], [1, 4, 0, 4], [1, 4, 4, 0]]})
        self.assertEqual(c['factor']['inertia'], [2, 1, 1])
        self.assertEqual(sum(c['negative_vector']), 0)
        self.assertLess(s.quad(c['gram'], c['negative_vector']), 0)

    def test_square_and_complete_graph_ranks(self):
        s = self.available()
        p = [[0, 0], [1, 0], [1, 1], [0, 1]]
        c = s.rigidity({'points': p, 'edges': [[0, 1], [1, 2], [2, 3], [0, 3]]})
        self.assertEqual(c['rank'], 4)
        self.assertEqual(len(c['flexes']), 1)
        k = s.rigidity({'points': p, 'edges': [[i, j] for i in range(4) for j in range(i+1, 4)]})
        self.assertEqual(k['rank'], 5)
        self.assertTrue(k['stress']['universal'])
        self.assertEqual(k['stress']['factor']['inertia'], [1, 0, 3])

    def test_singular_laman_framework(self):
        s = self.available()
        p = [[-3, 9], [1, 1], [2, 4], [3, 9], [-1, 1], [-2, 4]]
        c = s.rigidity({'points': p, 'edges': [[i, j] for i in range(3) for j in range(3, 6)]})
        self.assertEqual(c['rank'], 8)
        self.assertTrue(c['laman'])
        self.assertEqual(len(c['flexes']), 1)
        self.assertEqual(len(c['left_kernel']), 1)

    def test_weak_slice_retains_offdiagonal_equation(self):
        s = self.available()
        c = s.lmi({'A': [[[0,1],[1,0]], [[0,0],[0,1]]]})
        self.assertEqual(len(c['steps']), 1)
        self.assertLess(sum(x*y for x,y in zip(c['final']['y'],c['b'])), 0)
        self.assertEqual(c['final']['Y'], [[F(0)]])

    def test_three_dimensional_two_reductions(self):
        s = self.available()
        c = s.lmi({'A': [[[0,0,0],[0,0,1],[0,1,0]], [[0,0,1],[0,1,0],[1,0,0]], [[0,0,0],[0,0,0],[0,0,1]]]})
        self.assertEqual(len(c['steps']), 2)

    def test_constant_indefinite_correlation_matrix(self):
        s = self.available()
        c = s.lmi({'A': [[[1,1,1],[1,1,0],[1,0,1]]]})
        self.assertEqual(c['status'], 'strong')
        self.assertEqual(c['steps'], [])

    def test_rejects_invalid_source_shapes_and_dimension(self):
        s = self.available()
        for action in [lambda:s.lmi({'A':[[]]}),
                       lambda:s.edm({'D':['04','40']}),
                       lambda:s.edm({'D':[[0]],'target_dimension':-1}),
                       lambda:s.rigidity({'points':[[0,0],[1,0],[0,1]],'edges':[[False,1]]})]:
            with self.subTest(action=action):
                with self.assertRaises(ValueError):
                    action()

    def test_rejects_invalid_symbolic_weak_curve(self):
        s = self.available()
        inp={'A':[[[0,1],[1,0]],[[0,0],[0,1]]],
             'curve':{'x':[{'3':'1'}],'factor':[[{'-1':'1'}],[{'1':'1'}]]}}
        with self.assertRaises(ValueError):
            s.lmi(inp)

    def test_rejects_fake_alternate(self):
        s=self.available()
        p=[[0,0],[2,0],[2,1],[0,1]]
        with self.assertRaises(ValueError):
            s.rigidity({'points':p,'edges':[[0,1],[1,2],[2,3],[0,3],[0,2]],'alternate':p})

    def test_json_parser_rejects_nonfinite_and_duplicate_keys(self):
        s=self.available()
        self.assertTrue(hasattr(s,'parse_json'),'strict source JSON parser missing')
        for text in ['{"x":NaN}','{"x":Infinity}','{"x":0.5}','{"x":1,"x":2}']:
            with self.assertRaises(ValueError):
                s.parse_json(text)


if __name__ == '__main__':
    unittest.main()
