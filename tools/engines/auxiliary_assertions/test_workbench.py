import copy
import unittest
from collections import deque
from pathlib import Path

import derive
from workbench import load, read, verify

EXAMPLES = Path(__file__).parent / "examples"


def build(source):
    cert = derive.jsonable(derive.synthesize(source))
    verify(source, cert)
    return cert


class AssertionsTest(unittest.TestCase):
    def test_changed_affine_step(self):
        source = load(EXAMPLES / "registers.json")
        cert = build(source)
        self.assertEqual(cert["span_rank"], 3)
        self.assertEqual(cert["failed_predecessors_separated"], [True])
        self.assertEqual(read(source, cert, load(EXAMPLES / "continuation.json"))["states"][-1], (3, 3, 6))
        changed = copy.deepcopy(source["operations"][0])
        changed["offset"][-1] = 2
        source["operations"].append(changed)
        cert = build(source)
        self.assertEqual(cert["span_rank"], 4)
        self.assertEqual(cert["equations"], [])
        self.assertEqual(cert["failed_predecessors_separated"], [False])

    def test_static_offset_changes_the_relation(self):
        source = {"kind":"static","source_ids":["p","q"],"output_ids":["u","v","w"],
                  "matrix":[[2,1],[1,-1],[3,0]],"offset":[1,2,3]}
        for delta in (0, 1):
            source["offset"][-1] = 3 + delta
            cert = build(source)
            self.assertEqual(len(cert["equations"]), 1)
            for p in range(-3, 4):
                for q in range(-3, 4):
                    result = read(source, cert, {"values":{"p":p, "q":q}})
                    u, v, w = result["outputs"].values()
                    self.assertEqual(w-u-v, delta)
                    self.assertEqual(result["equation_values"], [0])

    def test_modular_words_against_graph(self):
        for steps in ([6,10,-6], [6,12,-6], [], [-5,0]):
            src = {"kind":"modular", "modulus":30, "start":4, "increments":steps}
            cert = build(src)
            reached = {4}
            queue = deque([4])
            while queue:
                here = queue.popleft()
                for s in steps:
                    end = (here + s) % 30
                    if end not in reached:
                        queue.append(end)
                        reached.add(end)
            for i in range(30):
                self.assertEqual(read(src, cert, {"target": i})["reachable"], i in reached)

    def test_bound_status_and_later_refutation(self):
        source = {"kind":"affine","variables":["x","y"],"initial":[[1,0]],"degree":2,
                  "operations":[{"matrix":[[0,-1],[1,0]]}],
                  "goal":{"kind":"linear_upper","direction":[1,0],"bound":1}}
        # Four points admit additional quadratics; the basis-row bound search is incomplete.
        source["operations"].append({"matrix":[["3/5","-4/5"],["4/5","3/5"]]})
        self.assertTrue(build(source)["goal_certificate"]["proved"])
        source["operations"].append({"matrix":[[2,0],[0,2]]})
        cert = build(source)
        self.assertFalse(cert["goal_certificate"]["proved"])
        self.assertEqual(read(source, cert, {"initial":0,"steps":[]})["upper_bound"], "holds on this path only")
        result = read(source, cert, {"initial":0,"steps":[{"operation":2}]})
        self.assertEqual(result["violating_state_indices"], [1])

    def test_unsupported_guard_is_rejected(self):
        source = load(EXAMPLES / "registers.json")
        source["operations"][0]["guard"] = "u > 1"
        with self.assertRaises(ValueError):
            build(source)


if __name__ == "__main__":
    unittest.main()
