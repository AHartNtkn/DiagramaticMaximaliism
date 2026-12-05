#!/usr/bin/env python3
"""Targeted tests of independent certificate validation; no producer imports."""
from __future__ import annotations

import itertools
import json
import unittest
from pathlib import Path

import checker


ROOT = Path(__file__).resolve().parent


class CertificateTests(unittest.TestCase):
    def load(self, name):
        return json.loads((ROOT / "results" / (name + ".json")).read_text())

    def rejected(self, data):
        with self.assertRaises((checker.Invalid, KeyError, IndexError, TypeError)):
            checker.check(data, ROOT / "PROTOCOL.md")

    def test_all_saved_results(self):
        for path in sorted((ROOT / "results").glob("*.json")):
            with self.subTest(path=path.name):
                self.assertTrue(checker.check(json.loads(path.read_text()), ROOT / "PROTOCOL.md")["valid"])

    def test_omitted_maximum_bridge(self):
        data = self.load("knowledge")
        data["bridges"].pop()
        data["bridge_search"]["retained_bridges"] -= 1
        self.rejected(data)

    def test_omitted_shortest_probe(self):
        data = self.load("knowledge")
        data["bridges"][0]["probes"].pop()
        self.rejected(data)

    def test_omitted_lift_assignment(self):
        data = self.load("groups")
        data["bridges"][0]["probes"][0]["left_lifts"].pop()
        self.rejected(data)

    def test_false_native_action_witness(self):
        data = self.load("heldout")
        record = data["bridges"][0]["probes"][0]["left_lifts"][0]
        record["certificate"]["full_output"] = "invented_native_state"
        self.rejected(data)

    def test_false_native_measurement_witness(self):
        data = self.load("knowledge")
        records = [r for b in data["bridges"] for p in b["probes"] for r in p["left_lifts"]]
        record = next(r for r in records if not r["equal"])
        record["certificate"]["indices"] = [0, 0]
        self.rejected(data)

    def test_changed_native_primitive(self):
        data = self.load("knowledge")
        readouts = data["right"]["source"]["readouts"]
        name = next(iter(readouts))
        readouts[name] = [0] * len(readouts[name])
        self.rejected(data)

    def test_changed_multiplication(self):
        data = self.load("heldout")
        data["left"]["table"][1][1] = 1
        self.rejected(data)

    def test_false_all_lengths_claim(self):
        data = self.load("knowledge")
        data["bridges"][0]["all_lengths_agree"] = True
        self.rejected(data)

    def test_grounding_violation(self):
        data = self.load("heldout")
        data["grounding"] = [{"kind": "align_primitives", "left": "pulse", "right": "orient_north"}]
        # The ungrounded family retains both assignments. One violates the anchor.
        self.rejected(data)

    def test_congruence_closure_against_exhaustive_three_element_monoids(self):
        # Independent tiny oracle: enumerate every equivalence relation directly,
        # and every possible 3-element multiplication with identity fixed at 0.
        # This tests the checker's closure-lattice enumeration, not the producer.
        monoids = 0
        for entries in itertools.product(range(3), repeat=4):
            table = [[0, 1, 2], [1, entries[0], entries[1]], [2, entries[2], entries[3]]]
            if not all(table[table[a][b]][c] == table[a][table[b][c]]
                       for a, b, c in itertools.product(range(3), repeat=3)):
                continue
            monoids += 1
            expected = set()
            for labels in itertools.product(range(3), repeat=3):
                normalized = checker.normal_labels(labels)
                if all((normalized[a] != normalized[b]) or
                       (normalized[table[a][x]] == normalized[table[b][x]] and
                        normalized[table[x][a]] == normalized[table[x][b]])
                       for a, b, x in itertools.product(range(3), repeat=3)):
                    expected.add(normalized)
            self.assertEqual(set(checker.all_congruences(table)), expected)
        self.assertGreater(monoids, 0)
        print(f"Congruence oracle checked all {monoids} labeled three-element monoids with identity 0.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
