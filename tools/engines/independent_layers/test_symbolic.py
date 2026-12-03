import itertools
import unittest
from symbolic import pack, bitset_join, endpoints, endpoint_join, known_partner_table


class SymbolicTests(unittest.TestCase):
    def test_both_symbolic_joins(self):
        for n in range(1, 7):
            rows = list(itertools.product((0,1), repeat=n))
            for a in rows:
                for b in rows:
                    for successor in (False,True):
                        actual={(i+1,j+1) for i in range(n) for j in range(n)
                                if a[i] and b[j] and (j==i or successor and j==i+1)}
                        answers=[bitset_join(pack(a,3),pack(b,3),successor),
                                 endpoint_join(endpoints(a),endpoints(b),successor)]
                        for result in answers:
                            if actual:
                                self.assertIn(tuple(result['pair']),actual)
                            else:
                                self.assertEqual(result['kind'],'negative')

    def test_catalogue_replacement(self):
        r=[[1,1,0],[0,1,1],[0,0,1]]
        catalogue=[[1,0,0],[0,1,0]]
        self.assertEqual(known_partner_table(r,catalogue,[0,1,0])['records'],[[1,2],[2,2]])
        self.assertEqual(known_partner_table(r,catalogue,[0,0,1])['records'],[None,[2,3]])


if __name__=='__main__':
    unittest.main()
