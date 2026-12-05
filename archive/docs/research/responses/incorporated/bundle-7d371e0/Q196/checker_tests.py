#!/usr/bin/env python3
"""Reject corruptions of the Q196-r2 mathematical and interpretive certificates."""
import copy
import itertools as it
import json
import unittest
from pathlib import Path
import checker

ROOT = Path(__file__).resolve().parent


class ExactComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = {name: json.loads((ROOT/"results"/(name+".json")).read_text()) for name in checker.CASES}
        cls.transport = json.loads((ROOT/"results"/"redescription-transport.json").read_text())

    def altered(self):
        return copy.deepcopy(self.cases["transfer"])

    def reject(self, changed):
        with self.assertRaises(checker.Invalid):
            checker.check(changed, ROOT/"PROTOCOL.md")

    def test_all_outputs_and_full_controls(self):
        for name, data in self.cases.items():
            with self.subTest(case=name):
                self.assertTrue(checker.check(data, ROOT/"PROTOCOL.md")["valid"])
        self.assertTrue(checker.verify_controls(self.cases, self.transport)["valid"])

    def test_gf2_elimination_against_independent_image_count(self):
        # Exhaust all binary matrices of sizes 0..3 by 0..3. This oracle is
        # independent of Gaussian elimination and is confined to its test.
        count = 0
        for height in range(4):
            for width in range(4):
                for values in it.product((0, 1), repeat=height*width):
                    matrix = [values[j*width:(j+1)*width] for j in range(height)]
                    image = {checker.matrix_times(matrix, bits) for bits in it.product((0, 1), repeat=width)}
                    self.assertEqual(1 << checker.gf2_rank(matrix, width), len(image))
                    count += 1
        self.assertEqual(count, 689)

    def test_omitted_native_assignment(self):
        data = self.altered()
        data["staffing"]["configurations"].pop()
        self.reject(data)

    def test_wrong_receiver_equation_evaluation(self):
        data = self.altered()
        data["telemetry"]["configurations"][0]["received"]["L"] = 1
        self.reject(data)

    def test_probable_recovery_substituted_for_guarantee(self):
        data = self.altered()
        data["telemetry"]["queries"][9]["guaranteed_recovery"] = True
        self.reject(data)

    def test_false_collision(self):
        data = self.altered()
        collision = data["telemetry"]["queries"][9]["first_collision"]
        collision["configuration_ids"][1] = collision["configuration_ids"][0]
        self.reject(data)

    def test_false_decoder(self):
        data = self.altered()
        data["telemetry"]["queries"][3]["decoder"][0]["message"]["copper"] = 1
        self.reject(data)

    def test_omitted_interpretation(self):
        data = self.altered()
        data["interpretations"].pop()
        self.reject(data)

    def test_commissioning_evidence_ignored(self):
        data = self.altered()
        mapping = data["interpretations"][0]["mapping"]
        mapping["Birch"], mapping["Maple"] = mapping["Maple"], mapping["Birch"]
        self.reject(data)

    def test_wrong_implication_direction(self):
        data = self.altered()
        data["interpretations"][0]["comparison"]["left_implies_right"] = True
        self.reject(data)

    def test_missing_shortest_consequential_query(self):
        data = self.altered()
        data["interpretations"][0]["all_minimum_discrepancies"] = []
        self.reject(data)

    def test_fake_unary_adequacy(self):
        data = self.altered()
        data["interpretations"][0]["unary_false_positives"] = []
        self.reject(data)

    def test_wrong_joint_obstruction(self):
        data = self.altered()
        data["interpretations"][0]["minimum_obstructions"]["10"] = [[1]]
        self.reject(data)

    def test_capacity_display_omits_identity_specific_constraint(self):
        data = self.altered()
        basis = data["interpretations"][0]["exact_display_basis"]
        basis["minimum_clause_count"] = 1
        basis["all_minimum_bases"] = [[0]]
        self.reject(data)

    def test_exact_but_nonminimum_display_basis(self):
        data = self.altered()
        basis = data["staffing_display_basis"]
        basis["minimum_clause_count"] = 4
        basis["all_minimum_bases"] = [[1, 2, 3, 4]]
        self.reject(data)

    def test_omitted_optimal_calibration(self):
        data = self.altered()
        data["full_policy_observation_plan"]["plan"]["optimal_tests"].pop()
        self.reject(data)

    def test_impossibly_cheap_full_policy_calibration(self):
        data = self.altered()
        data["full_policy_observation_plan"]["plan"]["cost"] = 1
        self.reject(data)

    def test_installation_correlation_lost_between_branches(self):
        data = self.altered()
        plan = data["query_decisions"][6]["observation_plan"]["plan"]
        plan["optimal_tests"][0]["branches"][0]["continuation"]["world_ids"] = [0, 5]
        self.reject(data)

    def test_unresolved_bridge_reported_as_certain(self):
        data = self.altered()
        data["query_decisions"][6]["telemetry_answers"] = [True]
        self.reject(data)

    def test_wrong_native_redescription(self):
        transport = copy.deepcopy(self.transport)
        mapping = transport["channel_map"]
        mapping["gold"], mapping["copper"] = mapping["copper"], mapping["gold"]
        with self.assertRaises(checker.Invalid):
            checker.verify_controls(self.cases, transport)


if __name__ == "__main__":
    unittest.main(verbosity=2)
