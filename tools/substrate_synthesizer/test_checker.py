"""Independent checker tests for exact metrics, typing, and structural witnesses."""

from copy import deepcopy
import json
from pathlib import Path
import unittest

from checker import CheckError, check, _decode_relation_carrier, _geometry, _height_slot_minimum, _operation_laws, validate_raw_tables


def geometry(nodes=(), cells=(), edges=(), regions=()):
    node_records = [{"key": ["node", i], "x": x, "y": y} for i, (x, y) in enumerate(nodes)]
    cell_records = [{"key": ["cell", i], "x": x, "y": y, "value": value}
                    for i, (x, y, value) in enumerate(cells)]
    return {
        "nodes": node_records,
        "cells": cell_records,
        "edges": [{"a": ["node", a], "b": ["node", b], "directed": False} for a, b in edges],
        "regions": list(regions),
        "panes": [{"key": ["pane", 0], "nodes": [record["key"] for record in node_records],
                   "cells": [record["key"] for record in cell_records]}],
    }


class ExactGeometryTests(unittest.TestCase):
    def measure(self, value):
        return _geometry(value)[3]

    def test_region_equality_differs_from_strict_enclosure(self):
        tile_lists = [
            [[0, 0, 2, 2], [2, 0, 4, 2]],
            [[0, 0, 4, 2]],
            [[1, 0, 3, 2]],
            [[0, 0, 1, 1], [3, 0, 4, 1]],
            [],
        ]
        value = geometry(regions=[{"key": ["region", i], "tiles": tiles, "members": []}
                                  for i, tiles in enumerate(tile_lists)])
        measured = self.measure(value)
        self.assertEqual(measured["marks"], 6)
        self.assertEqual(measured["enclosure_pairs"], 4)
        self.assertEqual(measured["convex_regions"], 3)
        self.assertEqual(measured["compactness_sum"], [7, 2])

    def test_nonconvex_region_exact_rational_compactness(self):
        measured = self.measure(geometry(regions=[
            {"key": ["region", 0], "tiles": [[0, 0, 2, 1], [0, 1, 1, 2]], "members": []},
            {"key": ["region", 1], "tiles": [[0, 0, 2, 2]], "members": []},
        ]))
        self.assertEqual(measured["enclosure_pairs"], 1)
        self.assertEqual(measured["convex_regions"], 1)
        self.assertEqual(measured["compactness_sum"], [13, 7])

    def test_region_membership_includes_boundary(self):
        value = geometry(nodes=[(0, 0), (1, 1), (3, 3)], regions=[
            {"key": ["region", 0], "tiles": [[0, 0, 2, 2]], "members": [["node", 0], ["node", 1]]},
        ])
        self.measure(value)
        value["regions"][0]["members"].pop(0)
        with self.assertRaisesRegex(CheckError, "closed-point containment"):
            self.measure(value)

    def test_region_tile_interiors_must_be_disjoint(self):
        value = geometry(regions=[
            {"key": ["region", 0], "tiles": [[0, 0, 2, 2], [1, 1, 3, 3]], "members": []},
        ])
        with self.assertRaisesRegex(CheckError, "overlapping interiors"):
            self.measure(value)

    def test_crossing_removes_both_edges_from_clean_reachability(self):
        measured = self.measure(geometry(nodes=[(0, 0), (2, 2), (0, 2), (2, 0)], edges=[(0, 1), (2, 3)]))
        self.assertEqual(measured["proper_crossings"], 1)
        self.assertEqual(measured["node_edge_hits"], 0)
        self.assertEqual(measured["crossing_free_reach_pairs"], 0)

    def test_node_on_edge_is_not_a_proper_crossing(self):
        measured = self.measure(geometry(nodes=[(0, 0), (2, 0), (1, 0)], edges=[(0, 1)]))
        self.assertEqual(measured["proper_crossings"], 0)
        self.assertEqual(measured["node_edge_hits"], 1)
        self.assertEqual(measured["crossing_free_reach_pairs"], 0)

    def test_clean_paths_are_counted_without_direction(self):
        value = geometry(nodes=[(0, 0), (1, 0), (2, 1)], edges=[(0, 1), (1, 2)])
        value["edges"][0]["directed"] = True
        measured = self.measure(value)
        self.assertEqual(measured["crossing_free_reach_pairs"], 3)
        self.assertEqual(measured["proper_crossings"], 0)

    def test_fixed_level_circle_order_forces_one_crossing(self):
        # Four class slots in two levels; all four lower-to-upper covers.
        value = geometry(nodes=[(0, 0), (10, 0), (0, 10), (10, 10)],
                         edges=[(0, 2), (0, 3), (1, 2), (1, 3)])
        nodes, _, edges, measured = _geometry(value)
        self.assertEqual(measured["proper_crossings"], 1)
        self.assertEqual(_height_slot_minimum(nodes, edges), 1)

    def test_fixed_level_slot_permutation_removes_incidental_crossing(self):
        value = geometry(nodes=[(0, 0), (10, 0), (0, 10), (10, 10)],
                         edges=[(0, 3), (1, 2)])
        nodes, _, edges, measured = _geometry(value)
        self.assertEqual(measured["proper_crossings"], 1)
        self.assertEqual(_height_slot_minimum(nodes, edges), 0)

    def test_coincident_sites_are_reported(self):
        measured = self.measure(geometry(nodes=[(0, 0), (0, 0), (1, 0)]))
        self.assertEqual(measured["coincidences"], 1)
        self.assertEqual(measured["grid_alignment_pairs"], 3)

    def test_square_symmetry_alignment_and_translation(self):
        measured = self.measure(geometry(nodes=[(0, 0), (0, 1), (1, 0), (1, 1)]))
        self.assertEqual(measured["reflection_matches"], 4)
        self.assertEqual(measured["translation_matches"], 2)
        self.assertEqual(measured["grid_alignment_pairs"], 4)

    def test_scalar_decoration_distinguishes_boolean_from_integer(self):
        measured = self.measure(geometry(cells=[(0, 0, True), (1, 0, 1)]))
        self.assertEqual(measured["translation_matches"], 0)

    def test_single_site_reflection_counts_fixed_site(self):
        measured = self.measure(geometry(nodes=[(4, 7)]))
        self.assertEqual(measured["reflection_matches"], 1)
        self.assertEqual(measured["translation_matches"], 0)

    def test_panes_must_partition_sites(self):
        value = geometry(nodes=[(0, 0), (1, 1)])
        value["panes"][0]["nodes"] = [["node", 0], ["node", 0]]
        with self.assertRaisesRegex(CheckError, "partition node"):
            self.measure(value)

    def test_geometry_rejects_boolean_coordinates(self):
        value = geometry(nodes=[(0, 0)])
        value["nodes"][0]["x"] = False
        with self.assertRaisesRegex(CheckError, "coordinates must be integers"):
            self.measure(value)


class BinaryLawTests(unittest.TestCase):
    def normalized(self, table):
        size = len(table)
        return {"sizes": [size], "relations": [], "operations": [
            {"inputs": [0, 0], "output": 0,
             "table": [{"args": [a, b], "value": table[a][b]}
                       for a in range(size) for b in range(size)]},
        ]}

    def test_group_translation_composites(self):
        table = [[(a + b) % 5 for b in range(5)] for a in range(5)]
        record = _operation_laws(self.normalized(table))[0]
        self.assertTrue(record["commutative"])
        self.assertTrue(record["associative"])
        self.assertTrue(record["row_bijective"])
        self.assertTrue(record["column_bijective"])
        self.assertEqual(record["identities"], [0])
        self.assertEqual(len(record["translation_closure"]["compositions"]), 25)
        self.assertTrue(all(item["composed"] == item["direct"]
                            for item in record["translation_closure"]["compositions"]))

    def test_loop_closure_witness_and_association_sides(self):
        table = [[0, 1, 2, 3, 4], [1, 0, 3, 4, 2], [2, 3, 4, 0, 1],
                 [3, 4, 1, 2, 0], [4, 2, 0, 1, 3]]
        record = _operation_laws(self.normalized(table))[0]
        self.assertFalse(record["associative"])
        self.assertTrue(record["row_bijective"])
        self.assertTrue(record["column_bijective"])
        self.assertEqual(record["identities"], [0])
        self.assertEqual(record["associativity_witness"], {"a": 1, "b": 1, "c": 2, "left": 2, "right": 4})
        self.assertEqual(record["translation_closure"]["witness"], {"a": 1, "b": 1, "c": 2, "left": 4, "right": 2})

    def test_partial_binary_operation_is_not_labeled_total(self):
        value = self.normalized([[0, 1], [1, 0]])
        value["operations"][0]["table"].pop()
        self.assertEqual(_operation_laws(value), [])

    def test_validation_rejects_duplicate_partial_rows(self):
        raw = {
            "sorts": [{"id": "s", "elements": ["a", "b"]}], "relations": [],
            "operations": [{"id": "f", "inputs": ["s"], "output": "s",
                            "table": [{"args": ["a"], "value": "a"}, {"args": ["a"], "value": "b"}]}],
            "tasks": [{"id": "q", "variables": [], "expression": {"and": []}}],
        }
        with self.assertRaisesRegex(CheckError, "repeats an argument tuple"):
            validate_raw_tables(raw)


class SceneSemanticMembershipTests(unittest.TestCase):
    def test_region_carrier_rejects_site_count_above_frozen_bound(self):
        code = {"relation": 0, "sorts": [0, 1], "classes": [[0], [1]], "site_count": 9,
                "masks": [[0], [1]], "generators": [[], [0, 1]]}
        with self.assertRaisesRegex(CheckError, "between one and eight"):
            _decode_relation_carrier("order_regions", code)

    def test_rejects_unrelated_cells_inside_fibre_even_with_recomputed_quality(self):
        from evaluate import measure, compare_quality
        from synth import synthesize

        raw = json.loads((Path(__file__).parent / "inputs" / "z4.json").read_text())
        bundle = synthesize(raw)
        self.assertTrue(check(raw, bundle)["accepted"])
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == "fiber_bundle")
        quotient_cells = [cell for cell in scene["geometry"]["cells"] if cell["key"][:2] == ["q", 0]]
        dx, dy = 103 - quotient_cells[0]["x"], 102 - quotient_cells[0]["y"]
        for cell in quotient_cells:
            cell["x"] += dx
            cell["y"] += dy
        for region in scene["geometry"]["regions"]:
            region["members"] = [site["key"] for site in scene["geometry"]["nodes"] + scene["geometry"]["cells"]
                                 if any(x0 <= site["x"] <= x1 and y0 <= site["y"] <= y1
                                        for x0, y0, x1, y1 in region["tiles"])]
        bundle["quality"] = measure(bundle["normalized"], bundle["tasks"], bundle["scenes"])
        bundle["comparisons"] = compare_quality(bundle["quality"], len(bundle["tasks"]))
        with self.assertRaisesRegex(CheckError, "semantic region membership"):
            check(raw, bundle)


class InputObligationLedgerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from synth import synthesize
        cls.raw = json.loads((Path(__file__).parent / "inputs" / "z4.json").read_text())
        cls.bundle = synthesize(cls.raw)

    def test_missing_input_obligation_catalogue_is_rejected(self):
        bundle = deepcopy(self.bundle)
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == "symmetric_table")
        del scene["ledger"]["input_obligations"]
        with self.assertRaisesRegex(CheckError, "obligation catalogue"):
            check(self.raw, bundle)

    def test_external_associativity_cannot_borrow_commutativity_proof(self):
        bundle = deepcopy(self.bundle)
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == "symmetric_table")
        obligation = next(record for record in scene["ledger"]["input_obligations"] if record["law"] == "associative")
        self.assertEqual(obligation["enforcement"], "external")
        obligation["enforcement"] = "absorbed"
        obligation["proof_rules"] = ["unordered_arguments"]
        with self.assertRaisesRegex(CheckError, "discovered-input law obligations"):
            check(self.raw, bundle)

    def test_missing_registered_input_property_is_rejected(self):
        bundle = deepcopy(self.bundle)
        bundle["scenes"][0]["ledger"]["input_obligations"].pop()
        with self.assertRaisesRegex(CheckError, "discovered-input law obligations"):
            check(self.raw, bundle)

    def test_omitted_input_scope_cannot_be_declared_retained(self):
        bundle = deepcopy(self.bundle)
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == "sign_rail")
        obligation = scene["ledger"]["input_obligations"][0]
        self.assertEqual(obligation["enforcement"], "omitted")
        obligation["enforcement"] = "external"
        with self.assertRaisesRegex(CheckError, "discovered-input law obligations"):
            check(self.raw, bundle)


if __name__ == "__main__":
    unittest.main()
