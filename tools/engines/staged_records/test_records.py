from itertools import product, permutations
import json
from pathlib import Path
import unittest

from workbench import compile_plan, check, run_specimen
import mixed_subject

EXAMPLES = Path(__file__).parent / "examples"


def example(name):
    return json.loads((EXAMPLES / (name + ".json")).read_text())


class Stages(unittest.TestCase):
    def test_selective_readback_against_direct_cofactors(self):
        variables = list("suv")
        mux = {"op": "or", "args": [
            {"op": "and", "args": ["s", "v"]},
            {"op": "and", "args": [{"op":"not","args":["s"]}, "u"]}]}
        for order in permutations(variables):
            spec = {"variables":variables, "read_order":list(order),"formula":mux}
            plan = compile_plan(spec)
            check(spec, plan)
            widths = []
            for t in range(4):
                values = set()
                for prefix in product((0, 1), repeat=t):
                    future = []
                    for suffix in product((0, 1), repeat=3-t):
                        a = dict(zip(order, prefix+suffix))
                        future.append(a["v"] if a["s"] else a["u"])
                    values.add(tuple(future))
                widths.append(len(values))
            self.assertEqual(plan["minimum_states"], max(widths))
            for bits in product((0,1), repeat=3):
                assignment = dict(zip(variables,bits))
                specimen = {"assignment":assignment, "panels":[1,0]}
                outcome = run_specimen(spec,plan,specimen)["execution"]
                self.assertEqual(outcome["answer"], 1-(bits[2] if bits[0] else bits[1]))

    def test_early_and_late_protocols(self):
        spec = example("panels")
        self.assertEqual(compile_plan(spec)["minimum_record_states"], 2)
        spec["mode_timing"] = "after_commit"
        self.assertIsNone(compile_plan(spec)["minimum_record_states"])

    def test_same_initial_tree_under_two_loading_contracts(self):
        specimen = example("specimen")
        for name, expected in (("corridor",8),("reorder",3)):
            spec = example(name)
            plan = compile_plan(spec)
            check(spec,plan)
            result = run_specimen(spec,plan,specimen)
            self.assertEqual(result["execution"]["answer"], mixed_subject.initial_denotation(spec,specimen))
            self.assertEqual(result["execution"]["peak_data_states"], expected)
            handoffs = [s for s in result["trace"] if s["event"] == "fresh_handoff"]
            self.assertEqual(len(handoffs), 3)
            self.assertTrue(all(s["past_flashes"] == "unavailable" for s in handoffs))
