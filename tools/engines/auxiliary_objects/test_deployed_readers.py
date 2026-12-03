from copy import deepcopy
from itertools import combinations
import unittest

from check_readers import verify
from choose import choose
from read_design import Reader, frame_from_spec
from synthesize import synthesize


def plan(spec):
    return choose([spec], [synthesize(spec)])["decisions"][0]


class DeploymentTests(unittest.TestCase):
    def test_witness_search_and_one_inspection_on_the_same_table(self):
        pairs = [set(pair) for pair in combinations(range(5), 2)]
        spec = {"name": "compatibility", "signature": "symmetric_irreflexive_relation",
                "states": [str(i) for i in range(len(pairs))],
                "matrix": [[int(a != b and bool(a & b)) for b in pairs] for a in pairs]}
        decision = plan(spec)
        profiles = decision["profiles"]
        self.assertEqual(profiles["data_fields"]["minimum_variable_data_fields"], 25)
        self.assertEqual(profiles["one_inspection"]["minimum_variable_data_fields"], 45)
        by_id = {d["id"]: d for d in decision["designs"]}
        for profile, inspections in [("data_fields", 4), ("one_inspection", 1)]:
            winner, = profiles[profile]["winner_ids"]
            reader = Reader(frame_from_spec(spec), by_id[winner])
            pos = reader.query([0, 1])
            self.assertTrue(pos["answer"])
            self.assertEqual(pos["cost"]["field_inspections"], inspections)
            self.assertEqual(len(pos["witnesses"]), int(profile == "data_fields"))
        self.assertEqual(verify(spec, decision)["queries"], 100 * len(by_id))

    def test_nullary_and_empty_sorts(self):
        for sorts, positive, count in [([], [], 1), ([], [[]], 1), ([[], ["a", "b"]], [], 0)]:
            with self.subTest(sorts=sorts, positive=positive):
                spec = {"name": "truth", "signature": "finite_relation", "sorts": sorts,
                        "true_tuples": positive}
                decision = plan(spec)
                self.assertEqual(verify(spec, decision)["queries"], count * len(decision["designs"]))
                if not sorts:
                    for d in decision["designs"]:
                        self.assertEqual(Reader(frame_from_spec(spec), d).query([])["answer"], bool(positive))

    def test_enabled_identity_and_independent_blocker(self):
        spec = {"name": "use", "signature": "partial_unary_operations",
                "states": ["available", "used"], "commands": ["use", "wait"],
                "delta": [[1, 0], [None, 1]]}
        decision = plan(spec)
        verify(spec, decision)
        for d in decision["designs"]:
            if d["constructor"] != "coordinate_probe":
                continue
            reader = Reader(frame_from_spec(spec), d)
            reader.initialize(0)
            idle = reader.step(1)
            self.assertTrue(idle["enabled"])
            self.assertEqual(idle["witnesses"], [])
            self.assertEqual(reader.step(0)["endpoint"], 1)
            marking = reader.get_state()
            blocked = reader.step(0)
            self.assertFalse(blocked["enabled"])
            self.assertEqual(len(blocked["blockers"]), 1)
            self.assertEqual(reader.get_state(), marking)

    def test_applicable_comparisons_must_account_for_all_ties(self):
        spec = {"name": "empty", "signature": "symmetric_irreflexive_relation",
                "states": ["a", "b"], "matrix": [[0, 0], [0, 0]]}
        decision = plan(spec)
        verify(spec, decision)
        for change in ("drop_tie", "wrong_scope"):
            with self.subTest(change=change):
                alternate = deepcopy(decision)
                p = alternate["profiles"]["one_inspection"]
                if change == "drop_tie":
                    p["winner_ids"].pop()
                else:
                    p["status"] = "not_applicable"
                with self.assertRaises(AssertionError):
                    verify(spec, alternate)


if __name__ == "__main__":
    unittest.main()
