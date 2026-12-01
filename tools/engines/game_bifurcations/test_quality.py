import unittest

class QualityTests(unittest.TestCase):
    def test_exact_spatial_bridge_and_reader_costs(self):
        from quality import comparison
        for n in range(1,4):
            r=comparison(n)
            self.assertEqual(r['cases_checked'],2**(2*n))
            self.assertEqual(r['raw_matrix']['sequential'],2*n)
            self.assertEqual(r['raw_matrix']['spatial'],2*n)
            self.assertEqual(r['geometry']['sequential'],2*n)
            self.assertEqual(r['geometry']['spatial'],1)
            self.assertEqual(r['margin_summary']['sequential'],n)
            self.assertEqual(r['margin_summary']['spatial'],n)
            if n>1:
                self.assertEqual(r['geometry_vs_summary'],'incomparable')

    def test_polygon_boundary_is_not_strict_membership(self):
        from quality import strict_inside
        P=[(0,0),(2,0),(2,2),(0,2)]
        self.assertTrue(strict_inside((1,1),P))
        self.assertFalse(strict_inside((0,1),P))
        self.assertFalse(strict_inside((3,1),P))

    def test_rational_obstructions(self):
        from verify_obstructions import verify
        result=verify()
        self.assertTrue(result['unique_irrational_three_player_equilibrium'])
        self.assertTrue(result['one_entry_cannot_connect_all_four_regimes'])

if __name__=='__main__':
    unittest.main()
