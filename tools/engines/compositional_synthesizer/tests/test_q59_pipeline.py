"""End-to-end obligations for the Q59 certificates, independently checked."""

import unittest

import verification


class Q59PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.context = verification.ValidationContext(include_existing_blind=False)

    def test_all_twenty_four_controls_are_fully_checked(self):
        report = verification.verify_controls(self.context)
        self.assertEqual(report["control_count"], 24)
        self.assertTrue(all(item["accepted"] for item in report["results"].values()))

    def test_every_external_law_has_a_checked_countercode(self):
        report = verification.verify_every_external_law(self.context)
        self.assertGreater(report["native_E"], 0)
        self.assertGreater(report["expanded_E"], 0)
        self.assertEqual(report["missing"], [])

    def test_control_edits_remove_the_specific_absorptions(self):
        report = verification.verify_sensitivity(self.context)
        self.assertEqual(report["tetra_native_scenes"], 15)
        self.assertEqual(report["tetra_maximum_simultaneous_A"], 5)
        self.assertEqual(report["category_identity_edit_scenes"], 1)
        self.assertEqual(report["category_associativity_edit_scenes"], 2)

    def test_exhaustive_minimum_edit_certificates(self):
        report = verification.verify_minimum_edits(self.context)
        self.assertEqual(report["minimum_nonquandle_rack_distance_left"], 9)
        self.assertEqual(report["minimum_nonquandle_rack_distance_right"], 9)
        self.assertTrue(report["all_48_single_entry_quandle_edits_checked"])

    def test_original_vectors_survive_exactly(self):
        report = verification.verify_regressions(self.context)
        self.assertEqual(report["pinned_regression_count"], 7)
        self.assertTrue(all(item["exact_legacy_bundle"] for item in report["controls"].values()))

    def test_corrupted_certificates_are_rejected(self):
        report = verification.verify_tampering(self.context)
        self.assertGreaterEqual(report["rejected_count"], 20)
        self.assertEqual(report["accepted_forgeries"], [])
        self.assertEqual(report["isolated_rejected_count"], report["rejected_count"])
        self.assertTrue(all(item["isolated"]["returncode"] == 1 for item in report["results"]))

    def test_all_opaque_and_alpha_renamings_are_invariant(self):
        report = verification.verify_invariance(self.context)
        self.assertEqual(report["control_relabel_cases"], 72)
        self.assertEqual(report["equal_size_sort_cases"], 3)
        self.assertEqual(report["alpha_cases"], 24)

    def test_isolated_checker_accepts_every_control(self):
        report = verification.verify_isolation(self.context)
        self.assertEqual(report["accepted_count"], 24)
        self.assertTrue(report["only_checker_input_bundle_copied"])

    def test_every_declared_primitive_is_ablated(self):
        report = verification.verify_ablations(self.context)
        self.assertEqual(len(report["primitives"]), 32)
        self.assertEqual(report["unexercised"], [])
        self.assertEqual(report["unexplained_no_effect"], [])
        self.assertEqual(report["isolated_accepted_count"], 32)
        self.assertTrue(all(item["isolated"]["returncode"] == 0 for item in report["primitives"].values()))

    def test_wrong_sort_is_rejected_before_search(self):
        report = verification.verify_invalid_inputs(self.context)
        self.assertEqual(report["rejected_count"], 1)

    def test_isolated_vertex_and_rectangular_binding_are_preserved(self):
        report = verification.verify_typed_edge_cases(self.context)
        self.assertTrue(report["isolated_vertex_preserved"])
        self.assertTrue(report["heterogeneous_roles_distinct"])


if __name__ == "__main__":
    unittest.main()
