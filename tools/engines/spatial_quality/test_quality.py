import importlib.util
import unittest


class QualityContracts(unittest.TestCase):
    def api(self):
        self.assertIsNotNone(importlib.util.find_spec('quality'), 'quality comparator absent')
        import quality
        return quality

    def test_rank_inversion_retains_both_pareto_options(self):
        q = self.api()
        self.assertEqual(q.pareto_front({'table': [2, 2, 0, 0], 'geometry': [4, 1, 0, 0]}),
                         ['table', 'geometry'])

    def test_dominated_option_removed_without_weighting(self):
        q = self.api()
        self.assertEqual(q.pareto_front({'a': [2, 1, 0, 0], 'b': [3, 2, 0, 1], 'c': [2, 1, 0, 0]}),
                         ['a', 'c'])

    def test_infinite_cost_kept_distinct_from_zero(self):
        q = self.api()
        self.assertEqual(q.pareto_front({'unreadable': [None, 1, 0, 0], 'readable': [3, 1, 0, 0]}),
                         ['readable'])


if __name__ == '__main__':
    unittest.main()
