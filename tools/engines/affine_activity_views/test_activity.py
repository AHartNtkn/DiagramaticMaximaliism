import json
import unittest
from copy import deepcopy
from functools import lru_cache
from itertools import product
from pathlib import Path

from check import verify
from synthesis import query_plan, run_program, shift_plan, synthesize


def bits(mask):
    return [i for i in range(mask.bit_length()) if mask >> i & 1]


def parity(mask):
    return mask.bit_count() % 2


def optimal_depth(rows, answers):
    @lru_cache(None)
    def solve(cases):
        if len({answers[i] for i in cases}) == 1:
            return 0
        candidates = []
        for column in zip(*rows):
            left = tuple(i for i in cases if column[i] == 0)
            right = tuple(i for i in cases if column[i] == 1)
            if left and right:
                candidates.append(1 + max(solve(left), solve(right)))
        return min(candidates)
    return solve(tuple(range(len(rows))))


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.source = json.loads((Path(__file__).parent / "examples/ledger.json").read_text())
        self.cert = synthesize(self.source)

    def test_original_state_questions_and_changes(self):
        states = [s for s in range(16) if parity(s) == 1]
        for view in self.cert["views"]:
            rows = [tuple(parity(s & r) ^ c for r,c in zip(view["row_source"], view["row_constants"]))
                    for s in states]
            for q in range(16):
                answers = [parity(q & s) for s in states]
                plan = query_plan(self.cert, view, q)
                self.assertEqual(len(plan["cells"]), optimal_depth(rows, answers))
                for display, expected in zip(rows, answers):
                    self.assertEqual((sum(display[i] for i in plan["cells"]) % 2) ^ plan["constant"], expected)
            for i, s in enumerate(states):
                for j, t in enumerate(states):
                    count = sum(a != b for a,b in zip(rows[i], rows[j]))
                    self.assertEqual(count, len(shift_plan(self.cert, view, s ^ t)["cells"]))
        self.assertTrue(verify(self.source, self.cert)["verified"])

    def test_many_maps_on_same_source(self):
        for r,s in product(range(8), repeat=2):
            src = deepcopy(self.source)
            src["maps"][0]["rows"] = [bits(r), bits(s)]
            self.assertTrue(verify(src, synthesize(src))["verified"])
        zero = {"name": "Empty vector", "variables": [], "instance": [], "maps": []}
        self.assertEqual(verify(zero, synthesize(zero))["dimension"], 0)

    def test_output_order_can_change_proposals(self):
        src = {"name":"Coordinates", "variables":["a","b"], "instance":[1,0],
               "maps":[{"name":"forms","outputs":["a","b","a+b"],"rows":[[0],[1],[0,1]]}]}
        identity_split = synthesize(src)
        self.assertEqual(identity_split["witnesses"], [])
        src["maps"][0]["rows"].reverse()
        src["maps"][0]["outputs"].reverse()
        changed = synthesize(src)
        self.assertEqual(changed["views"][1]["rows"], [3,2])
        self.assertEqual(len(changed["witnesses"]), 4)
        verify(src, changed)

    def test_changing_constraint_or_naming_observation(self):
        named = dict(self.source, definitions={"corner":{"kind":"affine","terms":[1,2]}})
        cert = synthesize(named)
        self.assertEqual(self.cert["views"], cert["views"])
        a = run_program(cert, cert["views"][1], {"return":[{"name":"corner"}]})
        b = run_program(cert, cert["views"][1], {"return":[{"terms":[1,2]}]})
        self.assertEqual(a["answers"], b["answers"])
        with self.assertRaises(ValueError):
            shift_plan(cert, cert["views"][1], 1)
        constant = deepcopy(self.source)
        constant["equations"].append({"terms":[0,1],"value":1})
        c = synthesize(constant)
        self.assertEqual(query_plan(c, c["views"][1], 3)["cells"], [])
        verify(constant,c)


if __name__ == "__main__":
    unittest.main()
