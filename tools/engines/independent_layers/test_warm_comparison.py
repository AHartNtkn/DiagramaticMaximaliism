"""Focused provenance, update and matched-probe checks for warm baselines."""

import unittest

from independent_check import AuditError, check_scenes
from warm_comparison import WarmBitmapReader, build_baselines
from layouts import ProbeDevice, compile_relation, load


class WarmBaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scenes, cls.report = build_baselines((16,))

    def test_every_scene_passes_unmodified_independent_checker(self):
        report = self.report["independent_verification"]
        self.assertEqual(report["status"], "passed")
        self.assertEqual(report["scene_count"], 32)
        self.assertEqual(report["operation_count"], 64)

    def test_bitmap_negative_probe_count_matches_candidate_count(self):
        records = self.report["drawing_queries"]
        for item in records:
            if item["mode"] == "bitmap" and item["case"] != "acquire_right" and item["result"]["kind"] == "negative":
                self.assertEqual(item["find_new_probes"], item["derived_candidate_count"])
        singleton = next(x for x in records if x["mode"] == "bitmap" and x["partner_kind"] == "singleton" and x["case"] == "fresh_empty")
        interval = next(x for x in records if x["mode"] == "bitmap" and x["partner_kind"] == "long_interval" and x["case"] == "fresh_empty")
        self.assertEqual(singleton["find_new_probes"], 2)
        self.assertEqual(interval["find_new_probes"], 9)

    def test_rank_reader_pays_all_new_left_code_bits(self):
        for item in self.report["drawing_queries"]:
            if item["mode"] == "runrank":
                self.assertEqual(item["find_new_probes"], item["data_cells"])
                self.assertEqual(item["named_verify_new_probes"], 0)

    def test_membership_edits_create_and_erase_only_witness_without_raw_reload(self):
        for item in self.report["drawing_queries"]:
            if item["case"] in ("create_only_witness", "erase_only_witness"):
                event = item["event"]
                self.assertEqual(event["new_raw_source_bits"], 0)
                expected = "witness" if item["case"].startswith("create") else "negative"
                self.assertEqual(item["result"]["kind"], expected)
                if expected == "witness":
                    self.assertEqual(item["result"]["pair"], [8, 9])
                if item["mode"] == "bitmap":
                    self.assertEqual(event["work"]["payload_cells_changed"], 1)
                    self.assertEqual(event["work"]["payload_cells_written"], 1)

    def test_warm_reader_rejects_unearned_partner_information(self):
        n = 8
        relation = [[int(j == i or j == i + 1) for j in range(n)] for i in range(n)]
        c = compile_relation(relation, "bitmap")
        left, right = load(c, "left", [0] * n), load(c, "right", [0, 0, 0, 1, 0, 0, 0, 0])
        reader = WarmBitmapReader(c, ProbeDevice(c, left, right))
        with self.assertRaises(ValueError):
            reader.operation("find")
        self.assertEqual(reader.probes, [])

    def test_named_positive_evidence_and_two_different_unique_pairs(self):
        for mode in ("bitmap", "runrank"):
            first = self.scenes[f"warm_16_{mode}_singleton_fresh_offdiagonal_singleton"]
            second = self.scenes[f"warm_16_{mode}_singleton_fresh_second_unique_pair"]
            self.assertEqual(first["operations"][0]["result"]["pair"], [8, 9])
            self.assertEqual(second["operations"][0]["result"]["pair"], [9, 9])
        # Remove a necessary first positive probe while making cache accounting
        # consistent.  The independent checker must still reject the certificate.
        from copy import deepcopy
        scenes = deepcopy(self.scenes)
        scene = scenes["warm_16_bitmap_singleton_fresh_offdiagonal_singleton"]
        operation = scene["operations"][0]
        removed = operation["probes"].pop()
        operation["new_probes"] -= 1
        operation["evidence_after"]["left"].pop(removed["address"])
        scene["operations"] = [operation]
        with self.assertRaises(AuditError):
            check_scenes(scenes)

    def test_symbolic_replacements_reuse_right_and_catalogue_has_fallback(self):
        for entry in self.report["symbolic_replacements"]:
            for query in entry["queries"]:
                self.assertEqual(query["bitset"]["right_source_bits_read_on_replacement"], 0)
                self.assertEqual(query["endpoints"]["right_source_bits_read_on_replacement"], 0)
                self.assertEqual(query["bitset"]["left_source_bits_read"], 16)
            catalogue = entry["known_catalogue"]
            self.assertEqual(catalogue["initial_right_table"]["public_catalogue_bits"], 48)
            self.assertTrue(any(not item["covered"] and item["fallback"] for item in catalogue["query_coverage"]))


if __name__ == "__main__":
    unittest.main()
