"""Exact transport, directional conversion, and source-maintenance controls."""
from pathlib import Path
import unittest

from compare_presentations import compare, inspection_depth
from display_json import read


def example():
    return read(Path(__file__).parent / "examples/presentations.json")


class PresentationTests(unittest.TestCase):
    def test_shared_feasibility_separate_source_costs(self):
        pair = example()
        report = compare(pair)
        self.assertEqual(report["post_loading_status"], "feasible")
        for side, reads, writes in (("left", 2, 1), ("right", 1, 2)):
            costs = report[side]["source_costs"]
            self.assertEqual(costs["direct_query_reads"]["prefix2"], reads)
            self.assertEqual(costs["peak_source_bits_changed"]["flip1"], writes)
        pair["budget"]["query_reads"] = 0
        report = compare(pair)
        for side in ("left", "right"):
            self.assertEqual(report[side]["verification"]["status"], "verified_infeasible")
            self.assertNotIn("load_selected_design", report[side]["source_costs"])

    def test_both_operations_and_typed_answers_must_transport(self):
        pair = example()
        pair["right"]["queries"]["prefix1"][0] = False
        with self.assertRaisesRegex(ValueError, "queries.prefix1"):
            compare(pair)
        pair = example()
        pair["right"]["updates"]["flip1"][0] = 0
        with self.assertRaisesRegex(ValueError, "updates.flip1"):
            compare(pair)

    def test_conversion_reads_are_directional_under_promised_input(self):
        binary = ["00", "01", "10", "11"]
        one_hot = ["1000", "0100", "0010", "0001"]
        self.assertEqual(inspection_depth(binary, one_hot), 2)
        self.assertEqual(inspection_depth(one_hot, binary), 3)
        self.assertEqual(inspection_depth([""], [False]), 0)
