import itertools
import json
from pathlib import Path
import unittest

from evidence import audit
from summaries import discover
from workbench import figure


def stations(name):
    return json.loads((Path(__file__).parent / "examples" / f"{name}.json").read_text())


class SummaryTest(unittest.TestCase):
    def test_successor_and_exchange(self):
        # An equivalence on a finite cycle stable under successor has cosets
        # of a subgroup as blocks. Test exactly the residue partitions.
        for name, modulus in (("stations", 2), ("exchange", 3)):
            subject = stations(name)
            result = discover(subject)
            audit(subject, result)
            expected = []
            for divisor in (1, 2, 3, 6):
                partition = [x % divisor for x in range(6)]
                if all(partition[x] != partition[y] or
                       partition[op["table"][x]] == partition[op["table"][y]]
                       for op in subject["operations"] for x, y in itertools.product(range(6), repeat=2)):
                    expected.append(partition)
            self.assertCountEqual(result["congruences"], expected)
            view, = result["quotients"]
            self.assertEqual(view["partition"], [x % modulus for x in range(6)])
            self.assertEqual(view["minimum_closure_size"], 6)
            self.assertFalse(view["section_indices"])
            drawing = figure(result)
            self.assertIn(f"{modulus} summary marks", drawing)
            self.assertIn("advance (F) → A → mark 0", drawing)

    def test_conflicting_exchange_and_routes_on_a_simple_algebra(self):
        subject = stations("exchange")
        subject["operations"].append({"name": "swap", "arity": 1, "table": [1, 0, 2, 3, 4, 5]})
        result = discover(subject)
        self.assertEqual(result["quotients"], [])
        self.assertIn("No proper nonconstant", figure(result))
        for jump in (False, True):
            ops = [{"name": "advance", "arity": 1, "table": [1, 2, 3, 4, 0]}]
            if jump:
                ops.append({"name": "jump", "arity": 1, "table": [2, 3, 4, 0, 1]})
            cycle = {"name": "five", "elements": list("ABCDE"), "operations": ops}
            self.assertEqual(discover(cycle)["quotients"], [])
            outcomes = {o["table"][0] for o in ops}
            self.assertEqual(2 in outcomes, jump)
            self.assertEqual(ops[0]["table"][ops[0]["table"][0]], 2)

    def test_independent_binary_coordinates(self):
        source = {"name": "switches", "elements": ["none", "a", "b", "ab"],
                  "operations": [{"name": "off", "arity": 0, "table": [0]},
                                 {"name": "toggle", "arity": 2,
                                  "table": [i ^ j for i in range(4) for j in range(4)]}]}
        report = discover(source)
        audit(source, report)
        self.assertEqual(len(report["quotients"]), 3)
        joint, = report["generated_joint_views"]
        self.assertEqual(joint["minimum_closure_size"], 4)
        self.assertEqual(len(joint["source_quotient_pairs"]), 3)
        self.assertIn("Joint reading 1", figure(report))

    def test_model_class_for_realized_summary(self):
        from summary_inferences import compare
        for subject, valid, result in (("cyclic_addition", False, "10"), ("bit_addition", True, "00")):
            compared = compare(stations(subject), stations("twice"))
            cases = compared["model_classes"]
            self.assertTrue(cases["summary"]["rules"][0]["universally_valid"])
            for family in ("native", "both"):
                self.assertEqual(cases[family]["rules"][0]["universally_valid"], valid)
                self.assertEqual(cases[family]["specimens"]["source"]["twice"], result)
                self.assertEqual(cases[family]["specimens"]["marks"]["twice"], "{00, 10}")
