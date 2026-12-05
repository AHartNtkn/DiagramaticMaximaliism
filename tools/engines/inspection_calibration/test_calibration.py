import json
import unittest
from itertools import combinations, product
from pathlib import Path
from experiments import plan_trials
from line import Device
from workbench import derive


def example(name):
    return json.loads((Path(__file__).parent / "examples" / (name + ".json")).read_text())


class CalibrationTests(unittest.TestCase):
    def test_line_optima_by_exhaustive_native_readback(self):
        for n in range(2, 8):
            src = dict(example("line"), size=n)
            result = derive(src)
            instrument = Device(14, 12)
            by_span = []
            for width in range(n, result["minimum_span"] + 1):
                for inner in combinations(range(1, width - 1), n-2):
                    sites = (0, *inner, width-1)
                    observations = {instrument.scan(bits, sites) for bits in product((0, 1), repeat=n)}
                    if len(observations) == 2**n:
                        by_span.append(width)
            self.assertEqual(by_span, [result["minimum_span"]] * result["number_of_optima"])
        self.assertEqual(derive(dict(src, task="hull"))["minimum_span"], 7)

    def test_single_available_physical_trial_changes_the_design(self):
        src = example("cross")
        result = derive(src)
        self.assertEqual(result["minimum_worst_case_trials"], 1)
        self.assertEqual(result["plan"]["pattern"], [0, 1, 1, 1, 1])
        self.assertEqual(result["plan"]["on_bit"], [{"choose":["cross"]},{"choose":["spaced"]}])
        src["layouts"][0]["calibrate"] = False
        blocked = derive(src)
        self.assertIsNone(blocked["minimum_worst_case_trials"])
        self.assertEqual(blocked["plan"]["indistinguishable_groups_with_no_common_decision"], [[0, 1]])

    def test_optimal_action_can_agree_before_devices_are_identified(self):
        optima = [{"a", "b"}, {"b", "c"}, {"c", "a"}]
        self.assertIsNone(plan_trials(optima, {})[0])
        query = {("test", (0,), 0): [0, 0, 1]}
        depth, plan = plan_trials(optima, query)
        self.assertEqual(depth, 1)
        self.assertEqual(plan["on_bit"][0], {"choose":["b"]})

    def test_line_trial_is_only_requested_when_it_changes_the_design(self):
        src = example("line")
        del src["four_neighbor_report"]
        self.assertEqual(derive(src)["load"], "11011")
        self.assertEqual(derive(dict(src, task="hull"))["positions"], list(range(9)))
        self.assertEqual(derive(dict(src, size=4))["positions"], list(range(4)))
