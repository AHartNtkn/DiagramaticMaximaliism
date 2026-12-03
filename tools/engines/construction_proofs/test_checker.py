#!/usr/bin/env python3
"""Independent examples of valid and invalid mathematical claims."""

import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import checker


def planar_certificate():
    return {
        "version": 1,
        "source": {
            "species": ["first", "second"],
            "rules": [
                {"u": [0, 0], "v": [2, 2]},
                {"u": [0, 0], "v": [1, 2]},
                {"u": [0, 0], "v": [2, 3]},
            ],
        },
        "charts": [{
            "kind": "production2",
            "period_rules": [0, 1],
            "orders": [{"rule": 2, "h": 2, "coeff": [1, 2]}],
            "bases": [
                {"digits": [0], "value": [0, 0]},
                {"digits": [1], "value": [2, 3]},
            ],
        }],
    }


def summary45():
    return {
        "empty": False, "g": 1, "b": 4, "w": [0, 5, 10, 15],
        "pred": [None, {"residue": 0, "yield": 1},
                 {"residue": 1, "yield": 1}, {"residue": 2, "yield": 1}],
    }


def summary610():
    return {
        "empty": False, "g": 2, "b": 3, "w": [0, 10, 5],
        "pred": [None, {"residue": 2, "yield": 1},
                 {"residue": 0, "yield": 1}],
    }


def singleton_summary(g):
    return {"empty": False, "g": g, "b": 1, "w": [0], "pred": [None]}


def counter_certificate():
    return {
        "version": 1,
        "source": {
            "species": ["units", "M0", "M1", "N0", "N1", "Idle"],
            "rules": [
                {"u": [0, 1, 0, 0, 0, 0], "v": [0, 0, 1, 0, 0, 0]},
                {"u": [0, 0, 1, 0, 0, 0], "v": [0, 1, 0, 0, 0, 0]},
                {"u": [0, 1, 0, 0, 0, 0], "v": [4, 1, 0, 0, 0, 0]},
                {"u": [0, 0, 1, 0, 0, 0], "v": [5, 0, 1, 0, 0, 0]},
                {"u": [0, 0, 0, 1, 0, 0], "v": [0, 0, 0, 0, 1, 0]},
                {"u": [0, 0, 0, 0, 1, 0], "v": [0, 0, 0, 1, 0, 0]},
                {"u": [0, 0, 0, 1, 0, 0], "v": [6, 0, 0, 1, 0, 0]},
                {"u": [0, 0, 0, 0, 1, 0], "v": [10, 0, 0, 0, 1, 0]},
                {"u": [1, 2, 0, 0, 0, 0], "v": [0, 0, 2, 0, 0, 0]},
                {"u": [0, 0, 0, 0, 0, 0], "v": [0, 0, 0, 0, 0, 0]},
            ],
        },
        "charts": [{
            "kind": "counter", "counter": 0,
            "components": [
                {"vertices": [1, 2], "root": 1,
                 "out_tree": [{"vertex": 2, "parent": 1, "rule": 0}],
                 "in_tree": [{"vertex": 2, "parent": 1, "rule": 1}],
                 "yield_rules": [2, 3], "summary": summary45()},
                {"vertices": [3, 4], "root": 3,
                 "out_tree": [{"vertex": 4, "parent": 3, "rule": 4}],
                 "in_tree": [{"vertex": 4, "parent": 3, "rule": 5}],
                 "yield_rules": [6, 7], "summary": summary610()},
                {"vertices": [5], "root": 5, "out_tree": [], "in_tree": [],
                 "yield_rules": [], "summary": {"empty": True}},
            ],
            "global_rules": [], "zero_summary": {"empty": True},
            "dormant_rules": [8],
        }],
    }


def enabling_certificate(guarded=True):
    source = {
        "species": ["a", "c"],
        "rules": [
            {"u": [0, 0], "v": [2, 0]},
            {"u": [0, 1] if guarded else [0, 0],
             "v": [1, 1] if guarded else [1, 0]},
        ],
    }
    return {
        "version": 1, "source": source,
        "charts": [{
            "kind": "counter", "counter": 0,
            "components": [{
                "vertices": [1], "root": 1, "out_tree": [], "in_tree": [],
                "yield_rules": [1] if guarded else [],
                "summary": singleton_summary(1),
            }],
            "global_rules": [0] if guarded else [0, 1],
            "zero_summary": singleton_summary(2 if guarded else 1),
            "dormant_rules": [],
        }],
    }


class CheckerTests(unittest.TestCase):
    def assert_invalid(self, cert):
        with self.assertRaises(ValueError):
            checker.check_certificate(cert)

    def test_planar_normal_form_is_accepted(self):
        self.assertIsNone(checker.check_certificate(planar_certificate()))

    def test_missing_planar_base_is_rejected(self):
        cert = planar_certificate()
        cert["charts"][0]["bases"].pop()
        self.assert_invalid(cert)

    def test_wrong_planar_base_value_is_rejected(self):
        cert = planar_certificate()
        cert["charts"][0]["bases"][1]["value"] = [1, 1]
        self.assert_invalid(cert)

    def test_nonminimal_planar_order_is_rejected(self):
        cert = planar_certificate()
        chart = cert["charts"][0]
        chart["orders"][0].update(h=4, coeff=[2, 4])
        chart["bases"] = [
            {"digits": [0], "value": [0, 0]},
            {"digits": [1], "value": [2, 3]},
            {"digits": [2], "value": [4, 6]},
            {"digits": [3], "value": [6, 9]},
        ]
        self.assert_invalid(cert)

    def test_false_planar_relation_is_rejected(self):
        cert = planar_certificate()
        cert["charts"][0]["orders"][0]["coeff"] = [1, 1]
        self.assert_invalid(cert)

    def test_falsified_production_guard_is_rejected(self):
        cert = planar_certificate()
        cert["source"]["rules"][2]["u"] = [1, 0]
        self.assert_invalid(cert)

    def test_counter_components_and_dormant_rule_are_accepted(self):
        self.assertIsNone(checker.check_certificate(counter_certificate()))

    def test_unattained_threshold_is_rejected(self):
        cert = counter_certificate()
        cert["charts"][0]["components"][0]["summary"]["w"][3] = 11
        self.assert_invalid(cert)

    def test_attained_but_nonminimal_threshold_is_rejected(self):
        cert = counter_certificate()
        cert["source"]["rules"].append(
            {"u": [0, 1, 0, 0, 0, 0], "v": [7, 1, 0, 0, 0, 0]})
        cert["charts"][0]["components"][0]["yield_rules"].append(10)
        # All old predecessors still witness their displayed values. The new
        # yield 7 disproves the displayed threshold 15 at residue 3.
        self.assert_invalid(cert)

    def test_missing_yield_rule_is_rejected(self):
        cert = counter_certificate()
        cert["charts"][0]["components"][0]["yield_rules"] = [2]
        self.assert_invalid(cert)

    def test_false_component_split_is_rejected(self):
        cert = counter_certificate()
        comp = cert["charts"][0]["components"]
        comp[0:1] = [
            {"vertices": [1], "root": 1, "out_tree": [], "in_tree": [],
             "yield_rules": [2], "summary": singleton_summary(4)},
            {"vertices": [2], "root": 2, "out_tree": [], "in_tree": [],
             "yield_rules": [3], "summary": singleton_summary(5)},
        ]
        self.assert_invalid(cert)

    def test_missing_return_tree_is_rejected(self):
        cert = counter_certificate()
        cert["charts"][0]["components"][0]["in_tree"] = []
        self.assert_invalid(cert)

    def test_falsified_counter_guard_is_rejected(self):
        cert = counter_certificate()
        cert["source"]["rules"][2]["u"][0] = 1
        self.assert_invalid(cert)

    def test_dormant_rule_must_preserve_marker_total(self):
        cert = counter_certificate()
        cert["source"]["rules"][8]["v"][2] = 3
        self.assert_invalid(cert)

    def test_missing_dormant_rule_is_rejected(self):
        cert = counter_certificate()
        cert["charts"][0]["dormant_rules"] = []
        self.assert_invalid(cert)

    def test_global_and_guarded_yields_have_different_zero_layers(self):
        first, second = enabling_certificate(True), enabling_certificate(False)
        checker.check_certificate(first)
        checker.check_certificate(second)
        self.assertFalse(checker.member(first["charts"][0]["zero_summary"], 1))
        self.assertTrue(checker.member(second["charts"][0]["zero_summary"], 1))
        for cert in (first, second):
            self.assertTrue(checker.member(cert["charts"][0]["components"][0]["summary"], 1))

    def test_renaming_and_rule_permutation_preserve_validity(self):
        cert = counter_certificate()
        source, chart = cert["source"], cert["charts"][0]
        source["species"] = ["z9", "z8", "z7", "z6", "z5", "z4"]
        for rule in source["rules"]:
            rule["u"].reverse()
            rule["v"].reverse()
        chart["counter"] = 5
        for comp in chart["components"]:
            comp["vertices"] = [5 - v for v in comp["vertices"]]
            comp["root"] = 5 - comp["root"]
            for edge in comp["in_tree"] + comp["out_tree"]:
                edge["vertex"] = 5 - edge["vertex"]
                edge["parent"] = 5 - edge["parent"]
                edge["rule"] = 9 - edge["rule"]
            comp["yield_rules"] = [9 - r for r in comp["yield_rules"]]
        chart["dormant_rules"] = [1]
        source["rules"].reverse()
        self.assertIsNone(checker.check_certificate(cert))

    def test_membership_matches_hand_checked_gaps(self):
        for k in range(50):
            with self.subTest(k=k, yields="4,5"):
                self.assertEqual(checker.member(summary45(), k),
                                 k not in {1, 2, 3, 6, 7, 11})
            with self.subTest(k=k, yields="6,10"):
                self.assertEqual(checker.member(summary610(), k),
                                 k % 2 == 0 and k not in {2, 4, 8, 14})
        self.assertTrue(checker.member({"empty": True}, 0))
        self.assertFalse(checker.member({"empty": True}, 1))
        self.assertFalse(checker.member(summary45(), -1))

    def test_positive_counter_arc_may_change_marker(self):
        cert = counter_certificate()
        cert["source"]["rules"].append(
            {"u": [0, 1, 0, 0, 0, 0], "v": [4, 0, 1, 0, 0, 0]})
        cert["charts"][0]["components"][0]["yield_rules"].append(10)
        self.assertIsNone(checker.check_certificate(cert))

    def test_true_source_history_and_zero_steps(self):
        source = enabling_certificate(True)["source"]
        self.assertIsNone(checker.verify_history(source, [0, 1], [0, 1, 1], [4, 1]))
        self.assertIsNone(checker.verify_history(source, [0, 1], [], [0, 1]))

    def test_history_rejects_disabled_guard(self):
        source = enabling_certificate(True)["source"]
        with self.assertRaises(ValueError):
            checker.verify_history(source, [0, 0], [1], [1, 0])

    def test_history_rejects_wrong_target(self):
        source = enabling_certificate(True)["source"]
        with self.assertRaises(ValueError):
            checker.verify_history(source, [0, 1], [0], [1, 1])

    def test_composite_retains_catalyst_guard(self):
        source = enabling_certificate(True)["source"]
        self.assertEqual(checker.compose(source, 0, 1), {"u": [0, 1], "v": [3, 1]})
        self.assertEqual(checker.compose(source, 0, 0), {"u": [0, 0], "v": [4, 0]})

    def test_composite_exact_enabling_with_partial_resource_overlap(self):
        source = {"species": ["p", "q"], "rules": [
            {"u": [2, 1], "v": [1, 3]},
            {"u": [4, 2], "v": [0, 5]},
        ]}
        self.assertEqual(checker.compose(source, 0, 1), {"u": [5, 1], "v": [0, 6]})
        checker.verify_history(source, [5, 1], [0, 1], [0, 6])
        for start in ([4, 1], [5, 0]):
            with self.assertRaises(ValueError):
                checker.verify_history(source, start, [0, 1], [0, 6])

    def test_malformed_source_and_unknown_chart_are_rejected(self):
        changes = [
            lambda c: c["source"]["rules"][0]["u"].__setitem__(0, True),
            lambda c: c["source"]["rules"][0]["v"].__setitem__(0, -1),
            lambda c: c["charts"][0].__setitem__("kind", "unchecked"),
            lambda c: c.__setitem__("version", True),
        ]
        for mutate in changes:
            cert = planar_certificate()
            mutate(cert)
            self.assert_invalid(cert)

    def test_no_chart_means_no_certified_fragment(self):
        cert = planar_certificate()
        cert["charts"] = []
        self.assertIsNone(checker.check_certificate(cert))

    def test_cli_verifies_all_local_yields(self):
        path = Path(__file__).with_name("checker.py")
        with tempfile.TemporaryDirectory() as directory:
            cert_path = Path(directory) / "certificate.json"
            cert = counter_certificate()
            cert_path.write_text(json.dumps(cert), encoding="utf-8")
            source_path = Path(directory) / "source.json"
            source_path.write_text(json.dumps(cert["source"]))
            good = subprocess.run([sys.executable, str(path), str(source_path), str(cert_path)],
                                  capture_output=True, text=True, check=False)
            self.assertEqual(good.returncode, 0, good.stderr)
            cert["charts"][0]["components"][0]["yield_rules"] = []
            cert_path.write_text(json.dumps(cert), encoding="utf-8")
            bad = subprocess.run([sys.executable, str(path), str(source_path), str(cert_path)],
                                 capture_output=True, text=True, check=False)
            self.assertNotEqual(bad.returncode, 0)

    def test_cli_source_binding_rejects_valid_certificate_for_different_rules(self):
        path = Path(__file__).with_name("checker.py")
        with tempfile.TemporaryDirectory() as directory:
            cert_path = Path(directory) / "certificate.json"
            source_path = Path(directory) / "original.json"
            original = enabling_certificate(True)
            substituted = enabling_certificate(False)
            source_path.write_text(json.dumps(original["source"], sort_keys=True), encoding="utf-8")
            cert_path.write_text(json.dumps(original), encoding="utf-8")
            matching = subprocess.run(
                [sys.executable, str(path), str(source_path), str(cert_path)],
                capture_output=True, text=True, check=False)
            self.assertEqual(matching.returncode, 0, matching.stderr)
            cert_path.write_text(json.dumps(substituted), encoding="utf-8")
            wrong_source = subprocess.run(
                [sys.executable, str(path), str(source_path), str(cert_path)],
                capture_output=True, text=True, check=False)
            self.assertNotEqual(wrong_source.returncode, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
