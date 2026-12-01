"""Regression checks for endpoint claims independent of the claimed transition history."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
location = importlib.util.spec_from_file_location("q76_review_checker", ROOT / "checker.py")
checker = importlib.util.module_from_spec(location)
location.loader.exec_module(checker)


class TilingCertificate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (ROOT / "specs/gcd.json").read_bytes()
        cls.spec = checker.loads(cls.raw)

    def genuine(self, a, b):
        run = checker.execute(self.spec, {"a": a, "b": b})
        run["spec_sha256"] = hashlib.sha256(self.raw).hexdigest()
        self.assertTrue(checker.verify(self.raw, json.dumps(run).encode(), certificate_only=True)["ok"])
        return run

    def check_forgery(self, run, state):
        # Rebuild all redundant readings without calling snapshot(), which enforces
        # the very invariant under test. The sole false claims concern the tiling.
        env = {"i": run["input"], "s": state}
        for name, expression in self.spec["derived"]:
            env[name] = checker.evaluate(expression, env)
        last = run["snapshots"][-1]
        last["state"] = state
        last["scene"] = checker.evaluate(self.spec["scene"], env)
        run["certificate"] = checker.evaluate(self.spec["certificate"], env)
        with self.assertRaises(checker.Rejected) as error:
            checker.verify(self.raw, json.dumps(run).encode(), certificate_only=True)
        self.assertIn(error.exception.witness["code"], ("invariant", "postcondition"))

    def test_certificate_rejects_quotients_disagreeing_with_tiles(self):
        run = self.genuine(1071, 462)
        state = copy.deepcopy(run["snapshots"][-1]["state"])
        self.assertEqual([p["count"] for p in state["tiles"]], [2, 3, 7])
        state["quotients"] = [42]
        self.check_forgery(run, state)

    def test_certificate_rejects_bezout_row_not_read_from_tiles(self):
        run = self.genuine(1071, 462)
        state = copy.deepcopy(run["snapshots"][-1]["state"])
        first, second = state["B"]
        state["B"][0] = [x + y for x, y in zip(first, second)]
        self.assertEqual(state["B"][0], [19, -44])
        self.assertEqual(19 * 1071 - 44 * 462, run["certificate"]["g"])
        self.check_forgery(run, state)

    def test_certificate_rejects_nonmaximal_tile_packet_with_exact_partition(self):
        run = self.genuine(6, 2)
        state = copy.deepcopy(run["snapshots"][-1]["state"])
        (packet,) = state["tiles"]
        self.assertEqual(packet["count"], 3)
        state["tiles"] = [packet | {"count": 1}, packet | {"x": 2, "count": 2}]
        state["quotients"] = [1, 2]
        self.check_forgery(run, state)


if __name__ == "__main__":
    unittest.main()
