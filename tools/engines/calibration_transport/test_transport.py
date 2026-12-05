import json
from fractions import Fraction
from pathlib import Path
import unittest
from physical import signal, transport
from workbench import compare_history


def example(name):
    return json.loads((Path(__file__).parent / "examples" / (name+".json")).read_text())


class TransferTests(unittest.TestCase):
    def test_threshold_equality_changes_which_calibration_transfers(self):
        src = example("exposures")
        tree = transport(src)
        self.assertEqual(tree["least_worst_case_extra_trials"], 1)
        self.assertEqual(tree["result"]["trial"], "widened stroke")
        src["trials"] = src["trials"][:1]
        result = transport(src)
        self.assertIsNone(result["least_worst_case_extra_trials"])
        failed = result["result"]
        self.assertEqual(failed["trial_transcript"], {"thin stroke":1})
        for bit, gains in failed["opposing_gains"].items():
            west,east = map(Fraction,gains)
            self.assertEqual(west+east,1)
            self.assertGreaterEqual(west,Fraction(1,2))
            self.assertEqual(int(east>=Fraction(1,2)),int(bit))
        src["observations"].append(dict(src["trials"][0],bit=0))
        self.assertEqual(transport(src)["result"]["identified_target_bit"],1)

    def test_registration_and_inconsistent_observations(self):
        src = example("exposures")
        target = src["target"]
        target["at"][0] -= 2
        self.assertEqual(signal(target,src["tap_groups"]), (0,(0,0)))
        self.assertEqual(transport(src)["result"],{"identified_target_bit":0})
        src["observations"][0]["raw"] = 3
        with self.assertRaises(ValueError):
            transport(src)

    def test_swap_history_changed_task_without_buying_an_extra_reading(self):
        src = example("history")
        high = compare_history(src)["optima"][0]
        expected = tuple(a^b for a,b in zip(src["first"],src["second"]))
        self.assertEqual((high["medium"],high["native_endpoints"]),("wire",expected))
        del src["source_trial_bits"]
        self.assertEqual(compare_history(src)["needed_trial"],"D")
        for reports, expected_span in [({"D":0,"C":0},16), ({"D":0,"C":1},17)]:
            design = compare_history(dict(src,source_trial_bits=reports))["optima"][0]
            self.assertEqual((design["medium"],design["positions"][-1]+1), ("grid",expected_span))
        result = compare_history(dict(src,task="hull"))
        positives = [i+1 for i,b in enumerate(expected) if b]
        self.assertEqual((result["native_hull"],result["positions"][-1]+1),
                         ((min(positives),max(positives)),13))
