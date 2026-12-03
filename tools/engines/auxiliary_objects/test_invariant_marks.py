from itertools import combinations, permutations
import unittest

from invariant_marks import invariant_marks


def subject(matrix, unique=False):
    return {"name": "graph", "signature": "symmetric_irreflexive_relation",
            "states": [f"v{i}" for i in range(len(matrix))], "matrix": matrix,
            "unique_evidence": unique}


class InvariantMarksTests(unittest.TestCase):
    def test_pair_intersection_symmetry(self):
        pairs = list(combinations(range(4), 2))
        matrix = [[int(x != y and bool(set(x) & set(y))) for y in pairs] for x in pairs]
        for unique, marks, fields in ((False, 8, 32), (True, 12, 36)):
            result = invariant_marks(subject(matrix, unique))
            self.assertEqual(result["automorphisms"], 48)
            self.assertEqual(result["minimum_records"]["unrestricted"], 4)
            self.assertEqual(len(result["minimum_records"]["unrestricted_families"]), 2)
            self.assertEqual(result["minimum_records"]["invariant"], marks)
            self.assertEqual(result["minimum_data_cells"]["invariant"], fields)

    def test_every_graph_on_three_vertices_by_direct_enumeration(self):
        pairs = list(combinations(range(3), 2))
        for mask in range(8):
            edges = {frozenset(e) for i,e in enumerate(pairs) if mask >> i & 1}
            matrix = [[int(frozenset((a,b)) in edges) for b in range(3)] for a in range(3)]
            perms = [p for p in permutations(range(3))
                     if all(matrix[i][j] == matrix[p[i]][p[j]] for i,j in pairs)]
            cliques = [frozenset(c) for k in (2,3) for c in combinations(range(3),k)
                       if all(frozenset(e) in edges for e in combinations(c,2))]
            families = [frozenset(f) for k in range(len(cliques)+1) for f in combinations(cliques,k)
                        if all(any(e <= c for c in f) for e in edges)]
            fixed = [f for f in families if all(
                frozenset(frozenset(p[v] for v in c) for c in f) == f for p in perms)]
            result = invariant_marks(subject(matrix))
            self.assertEqual(result["minimum_records"]["invariant"], min(map(len, fixed)))
            self.assertEqual(result["minimum_data_cells"]["invariant"],
                             min(sum(1 + len(c) for c in f) for f in fixed))
