import unittest
from itertools import combinations

from draw import display_residues, residue_table


class PacketThresholdTests(unittest.TestCase):
    def test_all_small_generator_sets(self):
        for count in range(1, 5):
            for sizes in combinations(range(1, 11), count):
                threshold, witness = residue_table(sizes)
                attainable = {0}
                for total in range(1, 151):
                    if any(total - step in attainable for step in sizes):
                        attainable.add(total)
                for residue in range(sizes[0]):
                    expected = min((x for x in attainable if x % sizes[0] == residue), default=None)
                    self.assertEqual(threshold(residue), expected)
                    if expected is not None:
                        quantities = witness(residue)
                        self.assertEqual(sum(s * n for s, n in quantities.items()), expected)

    def test_large_board_still_includes_target(self):
        modulus = 10**12 + 1
        selected = modulus - 3
        rows = display_residues(modulus, selected)
        self.assertIn(selected, rows)
        self.assertLessEqual(len(rows), 16)
        threshold, _ = residue_table([modulus, modulus + 1])
        self.assertEqual(threshold(selected), selected * (modulus + 1))


if __name__ == "__main__":
    unittest.main()
