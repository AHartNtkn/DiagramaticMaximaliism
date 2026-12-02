import copy
import unittest
import engine


class DriverTests(unittest.TestCase):
    def test_high_degree_control_is_inconclusive(self):
        request = {'kind': 'semialgebraic', 'variables': ['s', 't'],
                   'constraints': [{'polynomial': [{'powers': [8, 0], 'coefficient': 1},
                                                   {'powers': [0, 10], 'coefficient': 1},
                                                   {'powers': [0, 0], 'coefficient': -1}],
                                    'relation': '<='}],
                   'task': 'continuous_retraction'}
        before = copy.deepcopy(request)
        output = engine.solve(request)
        self.assertEqual(output['status'], 'INCONCLUSIVE')
        self.assertEqual(request, before)
        self.assertEqual(output['request'], request)

    def test_floats_rejected(self):
        with self.assertRaises(ValueError):
            engine.read_json('{"kind":"curve","coefficient":0.5}')
        with self.assertRaises(ValueError):
            engine.read_json('{"kind":"curve","coefficient":NaN}')

    def test_unknown_kind_is_invalid(self):
        output = engine.solve({'kind': 'unrecognized'})
        self.assertEqual(output['status'], 'INVALID_INPUT')


if __name__ == '__main__':
    unittest.main()
