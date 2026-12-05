from copy import deepcopy
from itertools import product
from pathlib import Path
import unittest

from quotients import task_frontier, verify_task_frontier
import snapshot
from workbench import load


class RepairTests(unittest.TestCase):
    def test_every_binary_task_on_a_six_position_rotor(self):
        n = 6
        orders = [[(phase + i) % n for i in range(n)] for phase in range(n)]
        for answers in product((0, 1), repeat=n):
            # Two phases can share a retained state only if all six later readings agree.
            signatures = {tuple(answers[(j + d) % n] for d in range(n)) for j in range(n)}
            source = {"degree": n, "generators": [orders[1]], "queries": [{
                "kind": "table", "name": "flag",
                "entries": [{"order": order, "value": value} for order, value in zip(orders, answers)]
            }]}
            result = task_frontier(source)
            verify_task_frontier(result)
            channel, = [x for x in result["frontier"] if "flag" in x["supported_queries"]]
            self.assertEqual(channel["state_count"], len(signatures))
            for j in range(n):
                state, = [i for i, group in enumerate(channel["states"]) if orders[j] in group]
                for d in range(n):
                    self.assertEqual(channel["native_readbacks"]["flag"][state], answers[(j + d) % n])
                    state = channel["primitive_actions"][0][state]

    def test_pairing_and_point_need_twelve_joint_states(self):
        result = task_frontier(load(Path(__file__).parent / "examples/four-points.json"))
        self.assertEqual({tuple(r["supported_queries"]): r["state_count"] for r in result["frontier"]},
                         {(): 1, ("matching",): 3, ("first_point",): 4, ("first_point", "matching"): 12})

    def test_irreversible_return(self):
        source = load(Path(__file__).parent / "examples/single-specimen.json")
        self.assertEqual(snapshot.solve(source)["minimum_states"], 2)
        replay = deepcopy(source)
        replay["cases"][0]["on_return"] = ["left"]
        self.assertEqual(snapshot.solve(replay)["minimum_states"], 1)
        source["cases"][0]["at_save"] = "right"
        result = snapshot.solve(source)
        self.assertIsNone(result["minimum_states"])
        self.assertEqual(result["obstruction"], ["left-marked", "right-marked"])

    def test_graph_coloring_needs_three_values_on_an_odd_cycle(self):
        n = 5
        cases = [{"id": str(i), "at_save": str(i), "answer": str(i),
                  "on_return": [str(i), str((i+1)%n)]} for i in range(n)]
        result = snapshot.solve({"cases": cases})
        self.assertEqual(result["minimum_states"], 3)
        decoder = {(r["saved"], r["reply"]): r["answer"] for r in result["decoder"]}
        for c in cases:
            self.assertTrue(all(decoder[result["save"][c["at_save"]], r] == c["answer"] for r in c["on_return"]))
