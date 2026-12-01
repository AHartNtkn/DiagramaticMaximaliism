import importlib.util
import unittest


class LinearSceneContracts(unittest.TestCase):
    def api(self):
        self.assertIsNotNone(importlib.util.find_spec('linear_scene'), 'linear scene analyzer absent')
        import linear_scene
        return linear_scene

    def fixture(self):
        return {'mode': 'linear', 'name': 'diagonal', 'variables': ['a', 'b'],
                'center': ['1/2', '1/2'], 'radius': ['1/2', '1/2'],
                'query_rows': [[1, -1]],
                'points': {'p': [[0, 1, 0], [0, 0, 0]], 'q': [[0, 0, 0], [0, 0, 1]]},
                'symbols': {},
                'site_selectors': [{'id': 'a', 'kind': 'coordinate', 'point': 'p', 'axis': 0},
                                   {'id': 'b', 'kind': 'coordinate', 'point': 'q', 'axis': 1}],
                'reflection': {'id': 'diagonal', 'matrix': [[0, 1], [1, 0]], 'offset': [0, 0],
                               'points': ['p', 'q'], 'permutation': {'p': 'q', 'q': 'p'}}}

    def test_full_continuous_scalar_cost_and_geometric_query(self):
        r = self.api().analyze_linear_scene(self.fixture())
        self.assertEqual(r['sequential']['cost'], 2)
        self.assertEqual(r['parallel_cost'], 1)
        self.assertEqual(r['geometry']['equivalent_to_query'], True)

    def test_false_geometric_equivalence_rejected(self):
        spec = self.fixture()
        spec['query_rows'] = [[1, 0]]
        with self.assertRaises(ValueError):
            self.api().analyze_linear_scene(spec)

    def test_false_point_permutation_rejected(self):
        spec = self.fixture()
        spec['reflection']['permutation'] = {'p': 'p', 'q': 'q'}
        with self.assertRaises(ValueError):
            self.api().analyze_linear_scene(spec)


if __name__ == '__main__':
    unittest.main()
