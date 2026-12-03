import copy
from itertools import combinations
import json
from pathlib import Path
import unittest

from lattice_witness import Coordinates, Poset, construct_certificate, synthesize, verify

EXAMPLES = Path(__file__).parent / "examples"


class LatticeTests(unittest.TestCase):
    def test_independent_lower_bound_and_promised_load(self):
        p = Poset.from_edges(tuple("abcxd"), [(0,3),(1,3),(3,2),(3,4)])
        cert = construct_certificate(p)
        axes = Coordinates(p, cert)
        antichains = (group for k in range(6) for group in combinations(range(5),k)
                      if all(not(p.leq[a][b] or p.leq[b][a]) for a,b in combinations(group,2)))
        self.assertEqual(axes.dimension,max(map(len,antichains)))
        for bits in range(32):
            source = frozenset(i for i in range(5) if bits & (1<<i))
            if p.is_ideal(source):
                reads = []
                def inspect(i):
                    reads.append(i)
                    return i in source
                cuts = axes.load_prefixes(inspect)
                self.assertEqual(axes.decode(cuts),source)
                self.assertLessEqual(len(reads),sum(len(c).bit_length() for c in cert.chains))

    def test_equivalent_inputs_and_typed_coordinates(self):
        table = json.loads((EXAMPLES / "lattice-tables.json").read_text())
        poset = json.loads((EXAMPLES / "lattice-poset.json").read_text())
        t, p = synthesize(table), synthesize(poset)
        self.assertEqual(verify(table,t)["dimension"], verify(poset,p)["dimension"])
        self.assertEqual(len(t["label_coordinates"]),8)
        self.assertNotIn([0,2], t["label_coordinates"].values())
        forged = copy.deepcopy(t)
        forged["label_coordinates"]["L0"][0] = False
        with self.assertRaisesRegex(ValueError,"coordinates"):
            verify(table,forged)
        t["antichain"] = t["chains"][0]
        with self.assertRaisesRegex(ValueError,"comparable"):
            verify(table,t)

    def test_labels_define_axes_and_cells(self):
        table = {"labels":["high","low"],"join":[[0,0],[0,1]],"meet":[[0,1],[1,1]]}
        cert = synthesize(table)
        self.assertEqual(cert["chains"], [["high"]])
        self.assertEqual(cert["label_coordinates"],{"high":[1],"low":[0]})
        self.assertTrue(verify(table,cert)["verified"])
        table["labels"].reverse()
        with self.assertRaises(ValueError):
            verify(table,cert)

    def test_zero_axes_and_succinct_poset(self):
        for source in ({"labels":[],"edges":[]},{"labels":["only"],"join":[[0]],"meet":[[0]]}):
            self.assertEqual(verify(source,synthesize(source))["dimension"],0)
        antichain = {"labels":list(map(str,range(32))), "edges":[]}
        cert = synthesize(antichain)
        self.assertNotIn("label_coordinates",cert)
        self.assertEqual(verify(antichain,cert)["dimension"],32)

    def test_invalid_tables_report_a_source_witness(self):
        # Five-element nondistributive diamond.
        labels = ["zero","a","b","c","one"]
        join = [[b if a==0 else a if b==0 or a==b else 4 for b in range(5)] for a in range(5)]
        meet = [[b if a==4 else a if b==4 or a==b else 0 for b in range(5)] for a in range(5)]
        with self.assertRaisesRegex(ValueError,"distributivity fails at 'a', 'b', 'c'"):
            synthesize({"labels":labels,"join":join,"meet":meet})

    def test_invalid_input_is_rejected(self):
        cases = [{"labels":["a"],"edges":[[False,0]]}, {"labels":["a"],"join":[[False]],"meet":[[0]]},
                 {"labels":["a","b"],"edges":[[0,1],[1,0]]},{"labels":["a","a"],"edges":[]},
                 {"labels":[],"join":[],"meet":[]},{"labels":[],"edges":[],"fixed_axes":0}]
        for s in cases:
            with self.subTest(s=s), self.assertRaises(ValueError):
                synthesize(s)


if __name__ == "__main__":
    unittest.main()
