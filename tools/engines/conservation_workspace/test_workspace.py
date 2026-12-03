"""Independent finite comparisons for a three-way competing dispatch."""
import copy
import json
import unittest
from itertools import combinations_with_replacement, product
from pathlib import Path

from build import build, compile_source, draw
from check import verify
from flow import Assertion, Refusal, Workspace
from serve import page


def source():
    return json.loads((Path(__file__).parent / "examples" / "dispatch.json").read_text())


class WorkspaceTests(unittest.TestCase):
    def test_every_partial_box_against_finished_equations(self):
        s = source()
        net = compile_source(s).network
        # The three source equations give north + south = trunk = 2 - bypass.
        possible = [(n, k-n, k, 2-k) for k in range(3) for n in range(k+1)]
        boxes = list(combinations_with_replacement(range(3), 2))
        for box in product(boxes, repeat=4):
            legal = [x for x in possible if all(lo <= v <= hi for v, (lo, hi) in zip(x, box))]
            records = []
            for i, (lo, hi) in enumerate(box):
                records.extend([Assertion(2*i+1, i, "lower", lo), Assertion(2*i+2, i, "upper", hi)])
            work = Workspace.open(net, records)
            self.assertEqual(isinstance(work, Refusal), not legal)
            if legal:
                self.assertIn(work.state.witness, legal)
                for i, (lo, hi) in enumerate(box):
                    self.assertEqual(work.menu.lower[i], any(x[i] > lo for x in legal))
                    self.assertEqual(work.menu.upper[i], any(x[i] < hi for x in legal))

    def test_reach_every_target_and_three_way_refusal(self):
        s = source()
        r = build(s)
        verify(s, r)
        cut = r["events"][2]["certificate"]
        self.assertEqual((cut["reason"], cut["balance"], cut["required_minimum"]), ("cut", 2, 3))
        self.assertEqual([a["id"] for a in r["frames"][-1]["assertions"]], [2, 3])
        self.assertIn("bypass", draw(r))
        self.assertIn("force at least 3", page(s, s["actions"][:3]))
        for k in range(3):
            for n in range(k+1):
                target = [n, k-n, k, 2-k]
                steps = []
                for edge, x in zip(s["quantities"], target):
                    steps.extend([{"raise_min": edge}]*x + [{"lower_max": edge}]*(2-x))
                spec = dict(s, actions=steps)
                report = build(spec)
                verify(spec, report)
                self.assertTrue(report["frames"][-1]["finished"])
                self.assertEqual(report["frames"][-1]["witness"], target)

    def test_change_source_balance(self):
        s = source()
        s["balances"].update(depot=3, client=3)
        s["actions"] = s["actions"][:3]
        r = build(s)
        verify(s, r)
        self.assertEqual([a["status"] for a in r["events"]], ["accepted"]*3)
        self.assertEqual(r["frames"][-1]["witness"], [1, 1, 2, 1])

    def test_unsupported_differs_from_infeasible_and_signed_feasible(self):
        s = source()
        s["balances"]["client"] = -2
        r = build(s)
        verify(s, r)
        self.assertEqual(r["status"], "infeasible")
        s["balances"] = dict.fromkeys(s["balances"], 0)
        s["actions"] = []
        for q in s["quantities"].values():
            q["bounds"] = [-2, 2]
        r = build(s)
        verify(s, r)
        self.assertEqual(r["status"], "ready")
        s["quantities"]["south"]["terms"]["hub"] = -1
        r = build(s)
        verify(s, r)
        self.assertEqual(r["status"], "unsupported")  # zero still solves every source equation

    def test_checker_binds_a_reported_menu_to_the_equations(self):
        s = source()
        r = build(s)
        wrong = copy.deepcopy(r)
        wrong["frames"][2]["raise_min"][-1] = True
        with self.assertRaises(ValueError):
            verify(s, wrong)
