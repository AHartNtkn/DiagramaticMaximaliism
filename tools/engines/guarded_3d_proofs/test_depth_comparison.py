import unittest
import checker
import engine
from depth_probe import request, planar_cover
from model import Problem, read_dag


class DepthComparisonTests(unittest.TestCase):
    def test_base_depth_two_is_exhaustively_obstructed(self):
        result = engine.solve(request())
        self.assertEqual(result['status'],'NO_COVER_WITHIN_BUDGET')
        self.assertTrue(checker.verify(result))

    def test_same_planar_signature_has_total_depth_eight_construction(self):
        for scale in (1,2,'3/2'):
            spec = request(scale,8)
            cover = planar_cover()
            result = engine.audit(spec,cover)
            self.assertEqual(result['status'],'PROVED',result)
            self.assertTrue(checker.verify(result))
            self.assertEqual(read_dag(Problem(spec),cover[0]['dag'])['X'].depth,8)

    def test_extension_synthesizes_at_two_and_not_one(self):
        result = engine.solve(request(lifted=True))
        self.assertEqual(result['status'],'PROVED')
        self.assertTrue(checker.verify(result))
        one = engine.solve(request(depth=1,lifted=True))
        self.assertEqual(one['status'],'NO_COVER_WITHIN_BUDGET')
        self.assertTrue(checker.verify(one))


if __name__ == '__main__':
    unittest.main()
