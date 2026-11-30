"""Reject geometry changes that contradict the spatial reading rules."""

from copy import deepcopy
from pathlib import Path
import json
import unittest

from checker import CheckError, check
from synth import synthesize


ROOT = Path(__file__).resolve().parent


class SpatialReadingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = {
            name: json.loads((ROOT / "inputs" / (name + ".json")).read_text(encoding="utf-8"))
            for name in ("sierpinski", "square4", "diagonal4", "z6", "z4")
        }
        cls.bundles = {name: synthesize(raw) for name, raw in cls.raw.items()}

    def permuted_cells(self, name, substrate, prefix_length):
        bundle = deepcopy(self.bundles[name])
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == substrate)
        cells = scene["geometry"]["cells"]
        for first_index, first in enumerate(cells):
            for second in cells[first_index + 1:]:
                same_pane = first["key"][:prefix_length] == second["key"][:prefix_length]
                same_row = first["key"][prefix_length] == second["key"][prefix_length]
                if same_pane and same_row and first["value"] != second["value"]:
                    first["x"], second["x"] = second["x"], first["x"]
                    first["y"], second["y"] = second["y"], first["y"]
                    return bundle
        self.fail("fixture has no differently valued cells in one row of one pane")

    def reject_permutation(self, name, substrate, prefix_length):
        bundle = self.permuted_cells(name, substrate, prefix_length)
        with self.assertRaisesRegex(CheckError, "table (rows|columns)"):
            check(self.raw[name], bundle)

    def test_incidence_matrix_rejects_cell_center_permutation(self):
        self.reject_permutation("sierpinski", "incidence_matrix", 2)

    def test_cut_panel_rejects_cell_center_permutation(self):
        self.reject_permutation("square4", "cut_panel", 1)

    def test_distance_panel_rejects_cell_center_permutation(self):
        self.reject_permutation("diagonal4", "distance_panel", 1)

    def test_factor_tables_reject_cell_center_permutation(self):
        self.reject_permutation("z6", "product_grid", 3)

    def test_quotient_tables_reject_cell_center_permutation(self):
        self.reject_permutation("z4", "quotient_fibres", 2)

    def test_concept_hasse_rejects_downward_covers(self):
        bundle = deepcopy(self.bundles["sierpinski"])
        scene = next(scene for scene in bundle["scenes"] if scene["substrate"] == "concept_hasse")
        self.assertTrue(scene["geometry"]["edges"])
        for node in scene["geometry"]["nodes"]:
            node["y"] = 400 - node["y"]
        with self.assertRaisesRegex(CheckError, "concept cover must rise"):
            check(self.raw["sierpinski"], bundle)

    def test_generated_geometries_remain_accepted(self):
        for name, bundle in self.bundles.items():
            with self.subTest(input=name):
                self.assertTrue(check(self.raw[name], bundle)["accepted"])


if __name__ == "__main__":
    unittest.main()
