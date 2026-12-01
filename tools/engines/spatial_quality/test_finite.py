import importlib.util
import unittest


class FiniteContracts(unittest.TestCase):
    def api(self):
        self.assertIsNotNone(importlib.util.find_spec('finite'), 'finite analyzer is absent')
        import finite
        return finite

    def test_set_cover_depth_and_negative_certificate(self):
        f = self.api()
        rows = [[0, 0, 0], [1, 1, 0], [0, 1, 1], [1, 0, 1]]
        result = f.solve(rows, [0, 1, 1, 1], ['a', 'b', 'c'])
        self.assertEqual(result['cost'], 2)
        self.assertEqual(f.minimal_certificates(rows, [0, 1, 1, 1], 0), [[0, 1], [0, 2], [1, 2]])

    def test_indistinguishable_opposite_answers_are_infinite(self):
        f = self.api()
        self.assertIsNone(f.solve([[1], [1]], [0, 1], ['p'])['cost'])
        self.assertEqual(f.minimal_certificates([[1], [1]], [0, 1], 0), [])

    def test_duplicate_evidence_and_constant_answer(self):
        f = self.api()
        self.assertEqual(f.minimal_certificates([[0, 0], [1, 1]], [0, 1], 0), [[0], [1]])
        self.assertEqual(f.minimal_certificates([[0], [1]], [1, 1], 0), [[]])
        self.assertEqual(f.solve([[0], [1]], [1, 1], ['p'])['cost'], 0)

    def test_empty_family_rejected(self):
        f = self.api()
        with self.assertRaises(ValueError):
            f.solve([], [], [])

    def test_nonbinary_sites_and_weights(self):
        f = self.api()
        self.assertEqual(f.solve([['a'], ['b'], ['c']], [0, 1, 2], ['s'], [3])['cost'], 3)

    def test_layout_removable_discriminative_cue_retains_both_axes(self):
        f = self.api()
        result = f.classify([[True, 1], [False, 1], [False, 0]], [1, 1, 0],
                            ['a', 'b', 'c'], ['I', 'I', 'J'], ['p', 'site'], cue_names=['p'])
        self.assertEqual(len(result[0]['cues']), 1)
        self.assertEqual(result[0]['cues'][0]['class'], 'discriminative')
        self.assertEqual(result[0]['cues'][0]['layout_counterexample'], 'b')
        self.assertEqual(result[0]['unwarranted_burden'], 0)

    def test_restricted_edit_cannot_expose_accident(self):
        f = self.api()
        rows = [[True], [False]]
        classifications = f.classify(rows, [1, 1], ['a', 'b'], ['I', 'J'], ['p'])
        result = f.edit_report(rows, ['a', 'b'], ['p'], [], classifications)
        self.assertTrue(result['invariant']['p'])
        self.assertEqual(result['exposure'][0]['artifacts'], 1)
        self.assertEqual(result['exposure'][0]['exposed'], 0)


if __name__ == '__main__':
    unittest.main()
