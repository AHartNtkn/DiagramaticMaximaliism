"""Exercise source changes, ordered transport, retained memory and actual sensor reports."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

import checker
import producer
import workbench

EXAMPLES = Path(__file__).resolve().parent / "examples"


def example(name):
    return json.loads((EXAMPLES / (name + ".json")).read_text())


class TrackingTests(unittest.TestCase):
    def test_same_loop_counts_different_selected_root(self):
        raw = example("cubic")
        with tempfile.TemporaryDirectory() as temp:
            ends = []
            for letters in ("ab", "ba"):
                transcript = [{"time": i, "mode": "read", "observation": [edge]} for i, edge in enumerate(letters)]
                directory = Path(temp) / letters
                verdict = workbench.build(raw, directory, "trace", transcript=transcript)
                self.assertTrue(verdict["required_checkpoints_exact"])
                report = producer.load(directory / "certificate.json")
                ends.append(report["answers"][0][1][0])
                self.assertIn("<polyline", (directory / "diagram.html").read_text())
            self.assertEqual(ends, [1, 2])
            for task, optimum in (("selected", 3), ("all", 6)):
                raw["task"] = task
                verdict = workbench.build(raw, Path(temp) / task, "memory")
                self.assertEqual(verdict["minimum_states"], optimum)

    def test_counterfactual_head_change_justifies_distinct_source_histories(self):
        raw, observed = example("guarded"), example("missed-observation")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            loss = workbench.build(raw, root / "loss", "trace", transcript=observed)
            self.assertEqual(loss["first_unresolved_required_time"], 5)
            report = producer.load(root / "loss" / "certificate.json")
            self.assertEqual({row["state"][1][0] for row in report["alternatives"]}, {10, 15})
            self.assertEqual(report["repair"], {"time": 3, "mode_used": "skip1", "report": [],
                             "guaranteed_alternatives": [{"mode": "probe1", "worst_remaining_cost": 8}]})
            fixed = copy.deepcopy(observed)
            fixed[3].update(mode="probe1", observation=["0"])
            repaired = workbench.build(raw, root / "fixed", "trace", transcript=fixed)
            self.assertTrue(repaired["required_checkpoints_exact"])
            self.assertEqual(producer.load(root / "fixed" / "certificate.json")["answers"], [["c3", [10]]])

    def test_branch_sensors_need_both_discriminations(self):
        # Three independent windings have different cube-root images. Each sensor
        # alone merges two routes; one change of address costs two.
        src = example("three-windings")
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plan = workbench.build(src, root / "plan", "plan")
            self.assertEqual(plan["optimal_cost"], 5)
            for i, (states, cost, feasible) in enumerate(((3, 4, False), (3, 5, True), (2, 5, False))):
                answer = workbench.build(src, root / str(i), "budget", registers=states, cost=cost)
                self.assertEqual(answer["feasible"], feasible)
            src["retarget_cost"] = 1
            self.assertEqual(workbench.build(src, root / "cheaper", "plan")["optimal_cost"], 4)

    def test_hidden_multi_tick_interval_preserves_order_and_deadlines(self):
        spec = {"degree": 2, "vertices": ["base"], "initial_vertex": "base", "task": "selected",
                "horizon": 2, "answer_times": [2], "edges": [
                    {"id": "swap", "src": "base", "dst": "base", "perm": [1,0]},
                    {"id": "idle", "src": "base", "dst": "base", "perm": [0,1]}],
                "modes": [{"id": "count", "span": 2, "read_cost": 1, "emit": {"swap": ["click"]}}]}
        a = producer.solve(spec)
        self.assertEqual(checker.verify(spec, a)["optimal_cost"], 1)
        spec["answer_times"] = [1,2]
        spec["modes"].append({"id": "wait", "span": 1, "read_cost": 0})
        a = producer.solve(spec)
        self.assertIsNone(checker.verify(spec, a)["optimal_cost"])
        with self.assertRaisesRegex(ValueError, "span"):
            workbench.tradeoff.decide(spec, 2, 1)
        del spec["answer_times"][0]
        spec["modes"][0]["config"] = "unpositioned"
        with self.assertRaisesRegex(ValueError, "initial sensor"):
            checker.verify(spec, a)


if __name__ == "__main__":
    unittest.main()
