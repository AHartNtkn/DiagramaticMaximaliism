from copy import deepcopy
import unittest

import checker
import memory
import observations
import producer
import workbench


def source():
    moves = ("hold", "first", "second")
    return {"degree": 3, "vertices": ["dial"], "initial_vertex": "dial", "task": "selected",
            "horizon": 2, "answer_times": [2], "edges": [
                {"id": name, "src": "dial", "dst": "dial", "times": [0],
                 "perm": [(i + step) % 3 for i in range(3)]} for step, name in enumerate(moves)
            ] + [{"id": "rest", "src": "dial", "dst": "dial", "times": [1], "perm": [0, 1, 2]}],
            "modes": [{"id": "watch", "times": [0], "span": 1, "read_cost": 2,
                       "emit": dict(zip(moves, (["x"], ["y"], ["z"])))},
                      {"id": "wait", "span": 1, "read_cost": 0}]}


class CheckedEvidence(unittest.TestCase):
    def test_policy_checks_every_branch_and_actual_hidden_alternative(self):
        raw = source()
        plan = producer.solve(raw)
        self.assertEqual(checker.verify(raw, plan)["optimal_cost"], 2)
        incomplete = deepcopy(plan)
        root = next(n for n in incomplete["nodes"] if n["id"] == incomplete["root"])
        action = next(a for a in root["actions"] if a["mode"] == "watch")
        self.assertEqual(len(action["children"]), 3)
        action["children"].pop()
        with self.assertRaisesRegex(ValueError, "omits or invents an observation branch"):
            checker.verify(raw, incomplete)

        raw["modes"].pop(0)
        hidden = producer.solve(raw)
        self.assertIsNone(checker.verify(raw, hidden)["optimal_cost"])
        self.assertEqual(len(hidden["example"]["alternatives"]), 3)
        for field in ("alternatives", "arcs"):
            damaged = deepcopy(hidden)
            record = damaged["example"] if field == "alternatives" else damaged["example"]["source_dag"]
            record[field].pop()
            with self.assertRaises(ValueError):
                checker.verify(raw, damaged)

    def test_register_addresses_words_and_displays_are_typed(self):
        raw = source()
        cert = memory.minimum(raw)
        self.assertEqual(workbench.check(raw, cert)["minimum_states"], 3)
        for field, value in (("observation", "x"), ("register", False)):
            bad = deepcopy(cert)
            bad["controller"]["layers"][0]["actions"][0]["next"][0][field] = value
            with self.assertRaises(ValueError):
                workbench.check(raw, bad)
        bad = deepcopy(cert)
        bad["controller"]["layers"][0]["slots"][0]["answer"] = ["dial", [99]]
        with self.assertRaises(ValueError):
            workbench.check(raw, bad)

    def test_explicit_transcript_binds_which_claim_is_checked(self):
        raw = source()
        watch = [{"time": 0, "mode": "watch", "observation": ["x"]}]
        with self.assertRaisesRegex(ValueError, "trace certificate"):
            workbench.check(raw, producer.solve(raw), watch)
        cert = observations.produce(raw, watch)
        self.assertTrue(workbench.check(raw, cert, watch)["required_checkpoints_exact"])
        cert["answers"][0][1][0] = False
        with self.assertRaisesRegex(ValueError, "answer set"):
            workbench.check(raw, cert, watch)


if __name__ == "__main__":
    unittest.main()
