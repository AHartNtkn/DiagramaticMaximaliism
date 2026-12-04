import json
from fractions import Fraction
from pathlib import Path
import unittest

from affine import FixtureOracle, run
from workbench import check, figure

EXAMPLES = Path(__file__).parent / "examples"


def example(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text())


class RefinementTest(unittest.TestCase):
    def test_joint_cheap_reads_beat_single_step_gain(self):
        source, fixture = example("sum"), example("specimen")
        source["probes"][2]["cost"] = "8"
        trace = run(source, FixtureOracle(source, fixture))
        self.assertEqual(check(source, trace), "certified")
        self.assertEqual(trace["costs"]["native_cost"], "34")
        self.assertEqual(trace["panels"][-1]["task_intervals"]["sum"], ["1/16", "3/16"])
        # Buy the same three initial reads, then refine the two cheap probes.
        oracle = FixtureOracle(source, fixture)
        for probe in ("U", "V", "S"):
            oracle.read(probe, 0)
        for level in range(1, 5):
            lower = sum(Fraction(oracle.read(probe, level)["interval"][0])
                        for probe in ("U", "V"))
        self.assertGreater(lower, 0)
        self.assertLess(10 + 4 * 2, int(trace["costs"]["native_cost"]))
        self.assertIn("1/16", figure(trace))

    def test_changed_law_settles_difference_before_acquisition(self):
        source, fixture = example("difference"), example("specimen")
        source["laws"] = {"A": [[1, -1]], "b": [0]}
        fixture["hidden_values"] = ["1/4", "1/4"]
        trace = run(source, FixtureOracle(source, fixture))
        self.assertEqual(check(source, trace), "certified")
        self.assertEqual(trace["panels"][-1]["task_intervals"]["difference"], ["0", "0"])
        self.assertEqual(trace["costs"]["native_calls"], 0)

    def test_zero_preview_and_intrinsic_invisibility(self):
        source, fixture = example("difference"), example("specimen")
        fixture["hidden_values"] = ["0", "0"]
        trace = run(source, FixtureOracle(source, fixture), 5)
        self.assertEqual(check(source, trace), "unresolved_finite_preview")
        source["probes"] = [source["probes"][2]]
        trace = run(source, FixtureOracle(source, fixture), 5)
        self.assertEqual(check(source, trace), "intrinsic_access_limit")
