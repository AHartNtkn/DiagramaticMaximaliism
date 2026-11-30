"""Exact regression tests for the table-only structural detectors."""

import itertools
import unittest
from copy import deepcopy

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


def binary_table(table):
    """A normalized operation, independently of fixture authoring helpers."""
    return {
        "sizes": [len(table)],
        "relations": [],
        "operations": [{
            "inputs": [0, 0], "output": 0,
            "table": [{"args": [a, b], "value": value}
                      for a, row in enumerate(table)
                      for b, value in enumerate(row)],
        }],
    }


LOOP5_TABLE = [
    [0, 1, 2, 3, 4],
    [1, 0, 3, 4, 2],
    [2, 3, 4, 0, 1],
    [3, 4, 1, 2, 0],
    [4, 2, 0, 1, 3],
]


class BinaryOperationLawTests(unittest.TestCase):
    """Catch false cancellation, wrong composition order, and missing witnesses."""

    def laws(self, table):
        result = discover(binary_table(table))
        self.assertIn("operation_laws", result)
        self.assertEqual(len(result["operation_laws"]), 1)
        return result["operation_laws"][0]

    def test_cyclic_five_has_exact_laws_and_compositions(self):
        table = [[(a + b) % 5 for b in range(5)] for a in range(5)]
        laws = self.laws(table)
        self.assertEqual((laws["operation"], laws["sort"]), (0, 0))
        self.assertTrue(laws["total"])
        self.assertTrue(laws["commutative"])
        self.assertTrue(laws["associative"])
        self.assertFalse(laws["idempotent"])
        self.assertTrue(laws["row_bijective"])
        self.assertTrue(laws["column_bijective"])
        self.assertEqual(laws["identities"], [0])
        self.assertEqual(laws["left_translations"], table)
        self.assertEqual(laws["right_translations"], table)
        self.assertIsNone(laws["associativity_witness"])
        closure = laws["translation_closure"]
        self.assertTrue(closure["holds"])
        self.assertIsNone(closure["witness"])
        self.assertEqual(len(closure["compositions"]), 25)
        self.assertEqual(closure["compositions"][2 * 5 + 4], {
            "a": 2, "b": 4, "product": 1,
            "composed": [1, 2, 3, 4, 0], "direct": [1, 2, 3, 4, 0],
        })

    def test_loop_has_latin_cancellation_but_explicit_closure_failure(self):
        laws = self.laws(LOOP5_TABLE)
        self.assertTrue(laws["row_bijective"])
        self.assertTrue(laws["column_bijective"])
        self.assertEqual(laws["identities"], [0])
        self.assertFalse(laws["commutative"])
        self.assertFalse(laws["associative"])
        self.assertEqual(laws["associativity_witness"], {
            "a": 1, "b": 1, "c": 2, "left": 2, "right": 4,
        })
        self.assertEqual(laws["left_translations"][2], [2, 3, 4, 0, 1])
        self.assertEqual(laws["right_translations"][2], [2, 3, 4, 1, 0])
        closure = laws["translation_closure"]
        self.assertFalse(closure["holds"])
        self.assertEqual(closure["witness"], {
            "a": 1, "b": 1, "c": 2, "left": 4, "right": 2,
        })
        self.assertEqual(closure["compositions"][6], {
            "a": 1, "b": 1, "product": 0,
            "composed": [0, 1, 4, 2, 3], "direct": [0, 1, 2, 3, 4],
        })

    def test_one_value_edit_loses_cancellation_without_losing_identity(self):
        table = deepcopy(LOOP5_TABLE)
        table[1][1] = 1
        laws = self.laws(table)
        self.assertFalse(laws["row_bijective"])
        self.assertFalse(laws["column_bijective"])
        self.assertEqual(laws["identities"], [0])
        self.assertEqual(laws["associativity_witness"], {
            "a": 1, "b": 1, "c": 2, "left": 3, "right": 4,
        })

    def test_row_and_column_cancellation_are_distinct_properties(self):
        left_projection = self.laws([[0, 0], [1, 1]])
        right_projection = self.laws([[0, 1], [0, 1]])
        self.assertEqual((left_projection["row_bijective"], left_projection["column_bijective"]), (False, True))
        self.assertEqual((right_projection["row_bijective"], right_projection["column_bijective"]), (True, False))
        for laws in (left_projection, right_projection):
            self.assertTrue(laws["associative"])
            self.assertTrue(laws["idempotent"])
            self.assertFalse(laws["commutative"])
            self.assertEqual(laws["identities"], [])

    def test_singleton_has_all_laws_and_its_unique_identity(self):
        laws = self.laws([[0]])
        for name in ("total", "commutative", "associative", "idempotent", "row_bijective", "column_bijective"):
            self.assertTrue(laws[name], name)
        self.assertEqual(laws["identities"], [0])
        self.assertEqual(laws["translation_closure"], {
            "holds": True, "witness": None,
            "compositions": [{"a": 0, "b": 0, "product": 0,
                              "composed": [0], "direct": [0]}],
        })

    def test_partial_nonbinary_and_heterogeneous_operations_are_excluded(self):
        spec = {"sizes": [2, 2], "relations": [], "operations": [
            {"inputs": [0, 0], "output": 0, "table": [{"args": [0, 0], "value": 0}]},
            {"inputs": [0], "output": 0, "table": [{"args": [a], "value": a} for a in range(2)]},
            {"inputs": [], "output": 0, "table": [{"args": [], "value": 0}]},
            {"inputs": [0, 0], "output": 1,
             "table": [{"args": [a, b], "value": (a + b) % 2}
                       for a, b in itertools.product(range(2), repeat=2)]},
        ]}
        result = discover(spec)
        self.assertIn("operation_laws", result)
        self.assertEqual(result["operation_laws"], [])
        self.assertEqual(result["algebras"][0]["operations"], [0, 1, 2])

    def test_each_eligible_operation_is_analyzed_in_declared_order(self):
        result = discover(ring(4))
        self.assertIn("operation_laws", result)
        addition, multiplication = result["operation_laws"]
        self.assertEqual((addition["operation"], multiplication["operation"]), (0, 1))
        self.assertEqual((addition["identities"], multiplication["identities"]), ([0], [1]))
        self.assertTrue(addition["row_bijective"])
        self.assertFalse(multiplication["row_bijective"])


class ExtendedFixtureTests(unittest.TestCase):
    """Check the opaque controls and their authored first-order tasks."""

    def test_all_old_controls_plus_loop_pair_and_literal_edit(self):
        from fixtures import fixture_suite, self_check
        suite = fixture_suite()
        self.assertEqual(set(suite), {
            "z6", "z4", "sierpinski", "circle", "circle_flip", "path4",
            "square4", "diagonal4", "k23", "c5", "loop5", "latin_flip",
        })
        self.assertEqual(self_check(suite), {"fixtures": 12, "tasks": 47, "assignments": 2359})

    def test_nonassociative_fixture_is_a_complete_reduced_latin_construction(self):
        from fixtures import fixture_suite
        suite = fixture_suite()
        self.assertIn("loop5", suite)
        raw = suite["loop5"]
        self.assertEqual(set(raw), {"sorts", "relations", "operations", "tasks"})
        self.assertEqual(len(raw["sorts"]), 1)
        self.assertEqual(raw["relations"], [])
        self.assertEqual(len(raw["operations"]), 1)
        elements = raw["sorts"][0]["elements"]
        indices = {element: index for index, element in enumerate(elements)}
        rows = {(indices[row["args"][0]], indices[row["args"][1]]): indices[row["value"]]
                for row in raw["operations"][0]["table"]}
        table = [[rows[(a, b)] for b in range(5)] for a in range(5)]
        self.assertEqual(table, LOOP5_TABLE)
        self.assertEqual(table[0], [0, 1, 2, 3, 4])
        self.assertEqual([row[0] for row in table], [0, 1, 2, 3, 4])
        for row in table:
            self.assertEqual(sorted(row), [0, 1, 2, 3, 4])
        for column in zip(*table):
            self.assertEqual(sorted(column), [0, 1, 2, 3, 4])
        self.assertEqual(table[table[1][1]][2], 2)
        self.assertEqual(table[1][table[1][2]], 4)

    def test_literal_edit_changes_exactly_one_value_and_preserves_tasks(self):
        from fixtures import fixture_suite
        suite = fixture_suite()
        self.assertIn("latin_flip", suite)
        before, after = suite["loop5"], suite["latin_flip"]
        edited = deepcopy(before)
        edited["operations"][0]["table"][6]["value"] = "aa11"
        self.assertEqual(edited, after)
        self.assertEqual(before["operations"][0]["table"][6], {
            "args": ["aa11", "aa11"], "value": "aa10",
        })

    def test_first_order_tasks_expose_the_concrete_obstruction(self):
        from fixtures import _RawTaskEvaluator, fixture_suite
        suite = fixture_suite()
        self.assertIn("loop5", suite)
        expected = {
            "c5": ([True], [True], 125, [True], [True]),
            "loop5": ([True], [True], 74, [False], [True]),
            "latin_flip": ([False], [False], 71, [False], [True]),
        }
        for name, (rows, columns, associative_triples, associative, identity) in expected.items():
            raw = suite[name]
            evaluator = _RawTaskEvaluator(raw)
            tasks = raw["tasks"]
            self.assertEqual(evaluator.answers(tasks[1]), rows)
            self.assertEqual(evaluator.answers(tasks[2]), columns)
            self.assertEqual(sum(evaluator.answers(tasks[3])), associative_triples)
            self.assertEqual(evaluator.answers(tasks[4]), associative)
            self.assertEqual(evaluator.answers(tasks[5]), identity)


if __name__ == "__main__":
    unittest.main()
