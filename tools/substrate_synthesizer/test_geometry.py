"""Hand-derived tests for the revision-2 geometry and SVG contract."""

import json
import unittest
from xml.etree import ElementTree

try:
    import geometry
except ModuleNotFoundError:
    geometry = None


def scene_geometry(nodes=(), cells=(), edges=(), regions=(), panes=None):
    nodes, cells = list(nodes), list(cells)
    if panes is None:
        panes = [{"key": ["pane", 0], "nodes": [n["key"] for n in nodes],
                  "cells": [c["key"] for c in cells]}]
    return {"nodes": nodes, "cells": cells, "edges": list(edges),
            "regions": list(regions), "panes": panes}


def node(index, x, y, role="v"):
    return {"key": [role, index], "x": x, "y": y}


def cell(index, x, y, value, role="c"):
    return {"key": [role, index], "x": x, "y": y, "value": value}


def edge(a, b, directed=False):
    return {"a": ["v", a], "b": ["v", b], "directed": directed}


def region(index, tiles):
    return {"key": ["r", index], "tiles": tiles, "members": []}


class GeometryMetricsTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(geometry, "the exact geometry implementation is missing")

    def test_empty_geometry_has_no_spatial_evidence(self):
        self.assertEqual(geometry.measure(scene_geometry(panes=[])), {
            "marks": 0, "proper_crossings": 0, "node_edge_hits": 0,
            "coincidences": 0, "enclosure_pairs": 0, "convex_regions": 0,
            "compactness_sum": [0, 1], "grid_alignment_pairs": 0,
            "reflection_matches": 0, "translation_matches": 0,
            "crossing_free_reach_pairs": 0,
        })

    def test_union_inclusion_excludes_equal_and_empty_regions(self):
        g = scene_geometry(regions=[
            region(0, [[0, 0, 2, 2], [2, 0, 4, 2]]),
            region(1, [[0, 0, 4, 2]]),
            region(2, [[1, 0, 3, 2]]),
            region(3, [[0, 0, 1, 1], [3, 0, 4, 1]]),
            region(4, []),
        ])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["marks"], 6)
        self.assertEqual(metrics["enclosure_pairs"], 4)
        self.assertEqual(metrics["convex_regions"], 3)
        self.assertEqual(metrics["compactness_sum"], [7, 2])

    def test_l_shape_compactness_uses_convex_hull_not_bounding_rectangle(self):
        g = scene_geometry(regions=[
            region(0, [[0, 0, 2, 1], [0, 1, 1, 2]]),
            region(1, [[0, 0, 2, 2]]),
        ])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["enclosure_pairs"], 1)
        self.assertEqual(metrics["convex_regions"], 1)
        self.assertEqual(metrics["compactness_sum"], [13, 7])

    def test_crossed_edges_are_removed_before_reachability(self):
        g = scene_geometry(
            nodes=[node(0, 0, 0), node(1, 4, 4), node(2, 0, 4),
                   node(3, 4, 0), node(4, 6, 0)],
            edges=[edge(0, 1), edge(2, 3), edge(3, 4, True)],
        )
        metrics = geometry.measure(g)
        self.assertEqual(metrics["proper_crossings"], 1)
        self.assertEqual(metrics["node_edge_hits"], 0)
        self.assertEqual(metrics["crossing_free_reach_pairs"], 1)
        self.assertEqual(metrics["marks"], 8)

    def test_nonincident_node_hits_include_equal_center_endpoints(self):
        g = scene_geometry(
            nodes=[node(0, 0, 0), node(1, 4, 0), node(2, 2, 0), node(3, 0, 0)],
            cells=[cell(0, 0, 0, True)], edges=[edge(0, 1)],
        )
        metrics = geometry.measure(g)
        self.assertEqual(metrics["node_edge_hits"], 2)
        self.assertEqual(metrics["proper_crossings"], 0)
        self.assertEqual(metrics["coincidences"], 3)
        self.assertEqual(metrics["grid_alignment_pairs"], 10)
        self.assertEqual(metrics["crossing_free_reach_pairs"], 0)

    def test_incident_edges_do_not_cross_and_reachability_is_undirected(self):
        g = scene_geometry(
            nodes=[node(0, 0, 0), node(1, 2, 0), node(2, 2, 2)],
            edges=[edge(0, 1, True), edge(2, 1, True)],
        )
        metrics = geometry.measure(g)
        self.assertEqual(metrics["proper_crossings"], 0)
        self.assertEqual(metrics["node_edge_hits"], 0)
        self.assertEqual(metrics["crossing_free_reach_pairs"], 3)

    def test_rectangle_reflection_and_nonzero_translation_match_sites(self):
        g = scene_geometry(nodes=[node(0, 0, 0), node(1, 3, 0),
                                  node(2, 0, 2), node(3, 3, 2)])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["grid_alignment_pairs"], 4)
        self.assertEqual(metrics["reflection_matches"], 4)
        self.assertEqual(metrics["translation_matches"], 2)

    def test_symmetry_decorations_distinguish_bool_int_and_roles(self):
        g = scene_geometry(cells=[cell(0, 0, 0, True), cell(1, 2, 0, 1),
                                  cell(2, 0, 2, False), cell(3, 2, 2, 0)])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["reflection_matches"], 2)
        self.assertEqual(metrics["translation_matches"], 0)
        different_roles = scene_geometry(nodes=[node(0, 0, 0, "a"), node(1, 2, 0, "b")])
        self.assertEqual(geometry.measure(different_roles)["translation_matches"], 0)

    def test_matching_uses_multiplicity_and_sums_independent_panes(self):
        nodes = [node(0, 0, 0), node(1, 0, 0), node(2, 2, 0),
                 node(3, 2, 0), node(4, 2, 0)]
        cells = [cell(0, 7, 9, True)]
        g = scene_geometry(nodes=nodes, cells=cells, panes=[
            {"key": ["p", 0], "nodes": [n["key"] for n in nodes], "cells": []},
            {"key": ["p", 1], "nodes": [], "cells": [cells[0]["key"]]},
        ])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["coincidences"], 4)
        self.assertEqual(metrics["grid_alignment_pairs"], 10)
        self.assertEqual(metrics["reflection_matches"], 6)
        self.assertEqual(metrics["translation_matches"], 2)

    def test_cross_pane_edges_participate_in_global_connectivity(self):
        nodes = [node(0, 0, 0), node(1, 4, 0), node(2, 8, 0)]
        g = scene_geometry(nodes=nodes, edges=[edge(0, 1), edge(1, 2)], panes=[
            {"key": ["p", i], "nodes": [n["key"]], "cells": []}
            for i, n in enumerate(nodes)
        ])
        metrics = geometry.measure(g)
        self.assertEqual(metrics["grid_alignment_pairs"], 0)
        self.assertEqual(metrics["reflection_matches"], 3)
        self.assertEqual(metrics["translation_matches"], 0)
        self.assertEqual(metrics["crossing_free_reach_pairs"], 3)


class SvgTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(geometry, "the SVG renderer implementation is missing")

    def test_svg_preserves_every_mark_and_has_midpoint_direction_arrows(self):
        g = scene_geometry(
            nodes=[node(0, -25, 10), node(1, 90, 70)],
            cells=[cell(0, -10, 100, "<&\""), cell(1, 30, 100, False),
                   cell(2, -10, 140, None), cell(3, 30, 140, 0)],
            edges=[edge(0, 1, True)],
            regions=[{"key": ["r", "<&"], "tiles": [[-30, 0, 100, 80]],
                      "members": [["v", 0], ["v", 1]]}],
        )
        scene = {"id": 0, "substrate": "generic <& diagram", "geometry": g, "data": {}}
        output = geometry.render_svg(scene, {}, {})
        root = ElementTree.fromstring(output)
        marks = [element for element in root.iter() if element.get("data-mark")]
        self.assertEqual(len(marks), geometry.measure(g)["marks"])
        edges = [element for element in marks if element.get("data-mark") == "edge"]
        self.assertEqual(len(edges), 1)
        self.assertIn("marker-mid", edges[0].attrib)
        self.assertNotIn("marker-end", edges[0].attrib)
        self.assertEqual(len([e for e in root.iter() if e.get("data-axis") == "row"]), 2)
        self.assertEqual(len([e for e in root.iter() if e.get("data-axis") == "column"]), 2)
        text = " ".join(root.itertext())
        self.assertIn('<&"', text)
        self.assertIn("generic <& diagram", text)
        metadata = root.find("{http://www.w3.org/2000/svg}metadata")
        self.assertEqual(json.loads(metadata.text)["geometry"], g)
        viewbox = list(map(float, root.get("viewBox").split()))
        self.assertLess(viewbox[0], -30)
        self.assertLess(viewbox[1], 0)

    def test_svg_maps_known_operation_values_without_losing_null_or_false(self):
        g = scene_geometry(cells=[
            {"key": ["op", 0, 0, 0], "x": 0, "y": 0, "value": 1},
            {"key": ["op", 0, 0, 1], "x": 60, "y": 0, "value": None},
        ])
        scene = {"id": 0, "substrate": "operation", "geometry": g, "data": {}}
        maps = {"elements": [["left<&", "right"]], "operations": ["combine"], "relations": []}
        structure = {"operations": [{"inputs": [0, 0], "output": 0}], "relations": []}
        root = ElementTree.fromstring(geometry.render_svg(scene, maps, structure))
        text = " ".join(root.itertext())
        self.assertIn("right", text)
        self.assertIn("left<&", text)
        self.assertIn("combine", text)
        self.assertIn("null", text)


if __name__ == "__main__":
    unittest.main()
