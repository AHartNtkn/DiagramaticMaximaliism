"""Exact regression tests for the table-only structural detectors."""

import itertools
import unittest

from structural import discover


def ring(n):
    return {
        "sizes": [n],
        "relations": [],
        "operations": [
            {
                "inputs": [0, 0],
                "output": 0,
                "table": [
                    {"args": [a, b], "value": operation(a, b) % n}
                    for a, b in itertools.product(range(n), repeat=2)
                ],
            }
            for operation in (lambda a, b: a + b, lambda a, b: a * b)
        ],
    }


def incidence(n, extensions):
    return {
        "sizes": [n, len(extensions)],
        "operations": [],
        "relations": [{"sorts": [0, 1], "tuples": [
            [point, attribute]
            for attribute, extension in enumerate(extensions)
            for point in extension
        ]}],
    }


def graph(n, edges):
    return {
        "sizes": [n],
        "operations": [],
        "relations": [{"sorts": [0, 0], "tuples": [
            pair for a, b in edges for pair in ([a, b], [b, a])
        ]}],
    }


class AlgebraTests(unittest.TestCase):
    def test_z6_exact_congruences_and_product(self):
        result = discover(ring(6))["algebras"][0]
        self.assertEqual(result["partitions_examined"], 203)
        self.assertEqual(result["operations"], [0, 1])
        self.assertEqual({tuple(c["map"]) for c in result["congruences"]}, {
            (0, 0, 0, 0, 0, 0), (0, 1, 0, 1, 0, 1),
            (0, 1, 2, 0, 1, 2), (0, 1, 2, 3, 4, 5),
        })
        self.assertEqual(len(result["products"]), 1)
        product = result["products"][0]
        left = result["congruences"][product["left"]]
        right = result["congruences"][product["right"]]
        self.assertEqual(sorted([len(left["blocks"]), len(right["blocks"])]), [2, 3])
        self.assertEqual(len({tuple(p) for p in product["coordinates"]}), 6)
        for quotient in left["quotients"] + right["quotients"]:
            self.assertEqual(quotient["inputs"], 2)
            self.assertEqual(len(quotient["table"]),
                             (len(left["blocks"]) if quotient in left["quotients"]
                              else len(right["blocks"])) ** 2)

    def test_z4_has_only_one_nontrivial_congruence(self):
        result = discover(ring(4))["algebras"][0]
        self.assertEqual(result["partitions_examined"], 15)
        self.assertEqual([c["map"] for c in result["congruences"]], [
            [0, 0, 0, 0], [0, 1, 0, 1], [0, 1, 2, 3],
        ])
        self.assertEqual(result["products"], [])

    def test_partial_definedness_is_respected(self):
        spec = {"sizes": [4], "relations": [], "operations": [{
            "inputs": [0], "output": 0,
            "table": [{"args": [0], "value": 1}, {"args": [1], "value": 0}],
        }]}
        result = discover(spec)["algebras"][0]
        self.assertEqual({tuple(c["map"]) for c in result["congruences"]}, {
            (0, 0, 1, 1), (0, 0, 1, 2), (0, 1, 2, 2), (0, 1, 2, 3),
        })
        self.assertEqual(result["congruences"][0]["quotients"][0]["table"], [
            {"args": [0], "value": 0},
        ])
        self.assertEqual(result["products"], [])

    def test_all_partial_product_pairs_are_enumerated(self):
        spec = {"sizes": [4], "relations": [], "operations": [{
            "inputs": [0, 0], "output": 0, "table": [],
        }]}
        result = discover(spec)["algebras"][0]
        self.assertEqual(len(result["congruences"]), 15)
        self.assertEqual(len(result["products"]), 3)
        for product in result["products"]:
            self.assertEqual(len({tuple(p) for p in product["coordinates"]}), 4)

    def test_heterogeneous_operations_do_not_trigger_algebra_analysis(self):
        spec = {"sizes": [2, 2], "relations": [], "operations": [{
            "inputs": [0], "output": 1,
            "table": [{"args": [0], "value": 1}],
        }]}
        self.assertEqual(discover(spec)["algebras"], [])

    def test_nullary_operations_trigger_analysis(self):
        spec = {"sizes": [2], "relations": [], "operations": [{
            "inputs": [], "output": 0, "table": [{"args": [], "value": 1}],
        }]}
        result = discover(spec)["algebras"][0]
        self.assertEqual(len(result["congruences"]), 2)
        self.assertEqual(result["congruences"][0]["quotients"][0], {
            "operation": 0, "inputs": 0, "table": [{"args": [], "value": 0}],
        })

    def test_operational_scope_is_explicit(self):
        spec = {"sizes": [9], "relations": [], "operations": [{
            "inputs": [], "output": 0, "table": [],
        }]}
        with self.assertRaisesRegex(ValueError, "8"):
            discover(spec)


class IncidenceTests(unittest.TestCase):
    def test_sierpinski(self):
        result = discover(incidence(2, [[], [1], [0, 1]]))["incidences"][0]
        self.assertEqual(result["attribute_extents"], [[], [1], [0, 1]])
        self.assertEqual(result["object_intents"], [[2], [1, 2]])
        self.assertEqual(result["concepts"], [
            {"extent": [], "intent": [0, 1, 2]},
            {"extent": [1], "intent": [1, 2]},
            {"extent": [0, 1], "intent": [2]},
        ])
        self.assertEqual(result["covers"], [[0, 1], [1, 2]])
        self.assertEqual(result["preorder"], [[0, 0], [0, 1], [1, 1]])
        self.assertEqual(result["point_classes"], [[0], [1]])
        self.assertEqual(result["point_covers"], [[0, 1]])
        self.assertTrue(result["topology"])
        self.assertIsNone(result["topology_obstruction"])

    def test_finite_four_point_circle(self):
        opens = [[], [2], [3], [2, 3], [0, 2, 3], [1, 2, 3], [0, 1, 2, 3]]
        result = discover(incidence(4, opens))["incidences"][0]
        self.assertEqual([c["extent"] for c in result["concepts"]], opens)
        self.assertEqual(result["point_covers"], [[0, 2], [0, 3], [1, 2], [1, 3]])
        self.assertTrue(result["topology"])

    def test_duplicate_attributes_and_indistinguishable_points(self):
        result = discover(incidence(3, [[], [0, 1], [0, 1], [0, 1, 2]]))["incidences"][0]
        self.assertTrue(result["topology"])
        self.assertEqual(result["point_classes"], [[0, 1], [2]])
        self.assertEqual(result["point_covers"], [[1, 0]])
        self.assertEqual(result["attribute_extents"][1], result["attribute_extents"][2])
        self.assertEqual(len(result["concepts"]), 3)

    def test_missing_empty_witness(self):
        result = discover(incidence(2, [[0, 1]]))["incidences"][0]
        self.assertFalse(result["topology"])
        self.assertEqual(result["topology_obstruction"], {"type": "missing_empty", "required": []})

    def test_missing_full_witness(self):
        result = discover(incidence(2, [[], [0]]))["incidences"][0]
        self.assertEqual(result["topology_obstruction"], {"type": "missing_full", "required": [0, 1]})

    def test_union_obstruction(self):
        result = discover(incidence(3, [[], [0], [1], [0, 1, 2]]))["incidences"][0]
        self.assertEqual(result["topology_obstruction"], {
            "type": "union_not_closed", "left": [0], "right": [1], "result": [0, 1],
        })

    def test_intersection_obstruction(self):
        result = discover(incidence(3, [[], [0, 1], [1, 2], [0, 1, 2]]))["incidences"][0]
        self.assertEqual(result["topology_obstruction"], {
            "type": "intersection_not_closed", "left": [0, 1], "right": [1, 2], "result": [1],
        })


class GraphTests(unittest.TestCase):
    def test_path_has_three_exact_coordinates(self):
        result = discover(graph(4, [(0, 1), (1, 2), (2, 3)]))["graphs"][0]
        self.assertEqual(result["cuts"], [[0], [0, 1], [0, 1, 2]])
        self.assertEqual(result["coordinates"], [[0, 0, 0], [1, 0, 0], [1, 1, 0], [1, 1, 1]])
        self.assertIsNone(result["obstruction"])
        self.assertEqual(result["distances"][0], [0, 1, 2, 3])

    def test_square_has_two_exact_coordinates(self):
        result = discover(graph(4, [(0, 1), (1, 2), (2, 3), (3, 0)]))["graphs"][0]
        self.assertEqual(result["cuts"], [[0, 1], [0, 3]])
        self.assertEqual(result["coordinates"], [[0, 0], [0, 1], [1, 1], [1, 0]])
        self.assertIsNone(result["obstruction"])

    def test_diagonal_square_tie_is_exact(self):
        result = discover(graph(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]))["graphs"][0]
        self.assertEqual(result["obstruction"], {
            "type": "tie", "edge": [0, 1], "vertex": 2, "distances": [1, 1],
        })
        self.assertEqual(result["cuts"], [])
        self.assertEqual(result["coordinates"], [[], [], [], []])

    def test_k23_retains_all_nonisometric_cuts(self):
        result = discover(graph(5, list(itertools.product(range(2), range(2, 5)))))["graphs"][0]
        self.assertEqual(len(result["cuts"]), 6)
        self.assertEqual(len(result["coordinates"]), 5)
        self.assertTrue(all(len(row) == 6 for row in result["coordinates"]))
        self.assertEqual(result["obstruction"], {
            "type": "distance_mismatch", "pair": [0, 1],
            "graph_distance": 2, "hamming_distance": 6,
        })

    def test_ineligible_graphs_still_receive_fca(self):
        cases = [graph(4, [(0, 1), (2, 3)]), graph(2, [(0, 0)]), graph(2, [])]
        asymmetric = graph(2, [(0, 1)])
        asymmetric["relations"][0]["tuples"] = [[0, 1]]
        cases.append(asymmetric)
        for spec in cases:
            with self.subTest(spec=spec):
                result = discover(spec)
                self.assertEqual(result["graphs"], [])
                self.assertEqual(len(result["incidences"]), 1)

    def test_two_point_edge(self):
        result = discover(graph(2, [(0, 1)]))["graphs"][0]
        self.assertEqual(result["cuts"], [[0]])
        self.assertEqual(result["coordinates"], [[0], [1]])
        self.assertIsNone(result["obstruction"])


if __name__ == "__main__":
    unittest.main()
