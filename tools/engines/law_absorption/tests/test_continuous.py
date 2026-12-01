"""Exact and mutation tests for the continuous controls.

Run directly with python3 work/test_continuous.py. Set Q67_VERIFIER_PATH to test
the concatenated standalone verifier instead of work/continuous_code.py.
"""

import copy as c_copy
import importlib.util as c_importlib_util
import json as c_json
import os as c_os
import pathlib as c_pathlib
import unittest as c_unittest


def c_load_verifier():
    path = c_os.environ.get("Q67_VERIFIER_PATH")
    if path is None:
        local_module = c_pathlib.Path(__file__).with_name("continuous_code.py")
        standalone = c_pathlib.Path(__file__).resolve().parent.parent / "Q67-verifier.py"
        path = str(local_module if local_module.is_file() else standalone)
    spec = c_importlib_util.spec_from_file_location("q67_continuous_under_test", path)
    module = c_importlib_util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


c_v = c_load_verifier()


class c_ContinuousTests(c_unittest.TestCase):
    def setUp(self):
        self.c_cases = {case["id"]: case for case in c_v.c_cases()}

    def c_result(self, name):
        return c_v.c_analyze(self.c_cases[name])

    def test_all_cases_json_roundtrip(self):
        self.assertEqual(len(self.c_cases), 19)
        for spec in self.c_cases.values():
            with self.subTest(case=spec["id"]):
                result = c_v.c_analyze(c_json.loads(c_json.dumps(spec)))
                self.assertEqual(result, c_json.loads(c_json.dumps(result)))
                claimed = c_copy.deepcopy(spec)
                claimed["certificate"] = result
                self.assertEqual(result, c_v.c_analyze(claimed))

    def test_every_full_certificate_mutation_rejected(self):
        for spec in self.c_cases.values():
            with self.subTest(case=spec["id"]):
                claimed = c_copy.deepcopy(spec)
                claimed["certificate"] = c_v.c_analyze(spec)
                claimed["certificate"]["model"] = "forged_model"
                with self.assertRaises(ValueError):
                    c_v.c_analyze(claimed)

    def test_quartic_parameter_identity(self):
        result = self.c_result("quartic_parameter_identity")
        self.assertEqual(result["lie_derivatives"], [[["-1", [0, 2, 1]]]])
        self.assertEqual(result["divergence"], [["-1", [0, 0, 1]]])

    def test_quartic_three_parameter_strata(self):
        conservative = self.c_result("quartic_conservative")
        damped = self.c_result("quartic_damped")
        antidamped = self.c_result("quartic_antidamped")
        self.assertTrue(conservative["energy_conserved"])
        self.assertTrue(conservative["all_energy_sublevels_forward_invariant"])
        self.assertFalse(damped["energy_conserved"])
        self.assertTrue(damped["all_energy_sublevels_forward_invariant"])
        self.assertEqual(damped["lie_derivatives"], [[["-1", [0, 2]]]])
        self.assertFalse(antidamped["all_energy_sublevels_forward_invariant"])
        self.assertEqual(antidamped["derivative_at_q0_p1"], "1")
        self.assertEqual([e["energy"] for e in damped["equilibria"]], ["-1/4", "0", "-1/4"])

    def test_damping_conservation_claim_rejected_with_two_panes(self):
        spec = self.c_cases["quartic_damped"]
        spec["pane_count"] = 2
        spec["claims"] = {"energy_conserved": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_level_traces_do_not_absorb_timing(self):
        spec = self.c_cases["quartic_conservative"]
        spec["claims"] = {"timed_ode_absorbed_by_level_traces": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_quartic_forged_vector_field_rejected(self):
        spec = self.c_cases["quartic_damped"]
        spec["vector_field"][1].append(["1", [0, 0]])
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_rational_parameters_no_floating_point(self):
        result = c_v.c_analyze(c_v.c_quartic_case("rational_damping", "3/7"))
        self.assertEqual(result["lie_derivatives"], [[["-3/7", [0, 2]]]])
        result = c_v.c_analyze(c_v.c_hopf_case("rational_hopf", "5/13"))
        self.assertEqual(result["nonzero_periodic_orbit"]["radius_squared"], "5/13")
        spec = self.c_cases["hopf_positive"]
        spec["mu"] = 1.0
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_hopf_strata_and_singular_quotient(self):
        positive = self.c_result("hopf_positive")
        zero = self.c_result("hopf_zero")
        negative = self.c_result("hopf_negative")
        self.assertEqual(positive["nonzero_periodic_orbit"]["radius_squared"], "1")
        self.assertEqual(positive["nonzero_periodic_orbit"]["period"], "2*pi")
        self.assertIsNone(zero["nonzero_periodic_orbit"])
        self.assertIsNone(negative["nonzero_periodic_orbit"])
        self.assertEqual(zero["origin_regime"], "algebraic attraction")
        self.assertEqual(negative["origin_regime"], "exponential attraction")
        self.assertFalse(positive["quotient_submersion_at_origin"])
        self.assertFalse(positive["quotient_map_injective"])
        self.assertFalse(positive["global_real_angle_chart"])
        self.assertFalse(positive["first_integral_submersion_on_entire_cycle_neighborhood"])

    def test_hopf_parameter_identities(self):
        result = self.c_result("hopf_parameter_identity")
        x, y, mu = [c_v.c_var(3, i) for i in range(3)]
        radius = c_v.c_add(c_v.c_mul(x, x), c_v.c_mul(y, y))
        difference = c_v.c_add(radius, c_v.c_scale(-1, mu))
        expected_radial = c_v.c_scale(-2, c_v.c_mul(radius, difference))
        expected_lyapunov = c_v.c_scale(-4, c_v.c_mul(radius, c_v.c_mul(difference, difference)))
        self.assertEqual(result["lie_derivatives"], [c_v.c_jsonpoly(expected_radial), c_v.c_jsonpoly(expected_lyapunov)])
        self.assertEqual(result["divergence"], c_v.c_jsonpoly(c_v.c_add(c_v.c_scale(2, mu), c_v.c_scale(-4, radius))))
        field = c_v.c_vector(3, self.c_cases["hopf_parameter_identity"]["vector_field"])
        angular = c_v.c_add(c_v.c_mul(x, field[1]), c_v.c_scale(-1, c_v.c_mul(y, field[0])))
        self.assertEqual(angular, radius)
        self.assertEqual(c_v.c_bracket([c_v.c_scale(-1, y), x, {}], field), [{}, {}, {}])

    def test_hopf_native_forward_flow_symbolic(self):
        result = self.c_result("hopf_positive")["native_forward_flow"]
        self.assertEqual(result["time_derivative_numerator"], result["ode_right_hand_numerator"])
        for key in ("initial_condition_residual", "ode_residual", "semigroup_residual", "zero_mu_ode_residual", "zero_mu_semigroup_residual"):
            self.assertEqual(result[key], [])
        self.assertEqual(result["radial_numerator"], [["1", [1, 1, 0, 0]]])
        self.assertEqual(result["radial_denominator"], [["1", [0, 1, 1, 0]], ["1", [1, 0, 0, 0]], ["-1", [1, 0, 1, 0]]])
        self.assertEqual(result["zero_mu_radial_denominator"], [["1", [0, 0, 0]], ["2", [1, 1, 0]]])
        self.assertTrue(result["timed_ode_absorbed_by_declared_logistic_rotation_protocol"])

    def test_hopf_sos_recomputed(self):
        result = self.c_result("hopf_positive")
        total = {}
        for term in result["negative_lyapunov_derivative_sos"]:
            square = c_v.c_poly(2, term["square"])
            total = c_v.c_add(total, c_v.c_scale(c_v.c_fraction(term["weight"]), c_v.c_mul(square, square)))
        derivative = c_v.c_poly(2, result["radial_lyapunov_derivative"])
        self.assertEqual(total, c_v.c_scale(-1, derivative))

    def test_hopf_wrong_symmetry_or_hamiltonian_claims_rejected(self):
        for claim in ({"standard_area_hamiltonian": True}, {"quotient_map_injective": True}, {"global_real_angle_chart": True}):
            spec = c_copy.deepcopy(self.c_cases["hopf_positive"])
            spec["claims"] = claim
            with self.assertRaises(ValueError):
                c_v.c_analyze(spec)
        spec = self.c_cases["hopf_positive"]
        spec["vector_field"][0].append(["1", [0, 0]])
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_contact_bracket_obstruction(self):
        result = self.c_result("contact_bracket")
        self.assertEqual(result["bracket"], [[], [], [["1", [0, 0, 0]]]])
        self.assertEqual(result["bracket_annihilator_pairing"], [["1", [0, 0, 0]]])
        self.assertFalse(result["involutive"])
        self.assertFalse(result["local_level_set_foliation_at_every_point"])
        spec = self.c_cases["contact_bracket"]
        spec["claims"] = {"involutive": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_integrable_distribution_control(self):
        spec = self.c_cases["contact_bracket"]
        spec["id"] = "horizontal_planes"
        spec["frame"][1][2] = []
        spec["annihilator"][1] = []
        del spec["obstruction_point"]
        result = c_v.c_analyze(spec)
        self.assertTrue(result["involutive"])
        self.assertTrue(result["local_level_set_foliation_at_every_point"])

    def test_distribution_fake_annihilator_rejected(self):
        spec = self.c_cases["contact_bracket"]
        spec["annihilator"][1] = []
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_irrational_and_rational_torus(self):
        irrational = self.c_result("irrational_torus")
        rational = self.c_result("rational_torus")
        self.assertTrue(irrational["all_orbits_dense"])
        self.assertFalse(irrational["nonconstant_continuous_first_integral_exists"])
        self.assertFalse(irrational["hausdorff_leaf_quotient"])
        self.assertFalse(rational["all_orbits_dense"])
        self.assertTrue(rational["nonconstant_continuous_first_integral_exists"])
        self.assertTrue(rational["hausdorff_leaf_quotient"])
        self.assertFalse(rational["global_real_integral_submersion_exists"])
        spec = self.c_cases["irrational_torus"]
        spec["claims"] = {"nonconstant_continuous_first_integral_exists": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_projectable_is_weaker_than_equivariant(self):
        result = self.c_result("projectable_not_equivariant")
        self.assertTrue(result["projectable"])
        self.assertFalse(result["equivariant"])
        self.assertEqual(result["projected_derivative"], [["1", [0, 0]]])
        self.assertEqual(result["symmetry_bracket"], [[], [["1", [0, 0]]]])

    def test_translation_relation_has_complete_quotient_certificate(self):
        result = self.c_result("projectable_not_equivariant")["orbit_relation_certificate"]
        self.assertEqual(result["relation_equation"], [["-1", [0, 0, 1, 0]], ["1", [1, 0, 0, 0]]])
        self.assertEqual(result["equation_after_parameterization"], [])
        self.assertEqual(result["parameter_inverse_residuals"], [[], [], []])
        self.assertEqual(result["embedding_rank_minor"], [["1", [0, 0, 0]]])
        self.assertEqual(result["first_projection_rank_minor"], [["1", [0, 0, 0]]])
        self.assertEqual(result["second_projection_rank_minor"], [["1", [0, 0, 0]]])
        self.assertTrue(result["closed_embedded_relation"])
        self.assertTrue(result["both_projections_submersive"])
        self.assertEqual(result["relation_dimension"], 3)
        self.assertEqual(result["quotient_dimension"], 1)

    def test_mobius_closed_leaves_do_not_give_submersion_quotient(self):
        result = self.c_result("mobius_closed_leaf_obstruction")
        self.assertTrue(result["all_leaves_closed"])
        self.assertTrue(result["hausdorff_leaf_quotient"])
        self.assertTrue(result["leaf_relation_closed"])
        self.assertFalse(result["leaf_relation_embedded"])
        self.assertFalse(result["global_leaf_submersion_exists"])
        self.assertEqual(result["leaf_quotient_topology"], "[0,1)")
        self.assertEqual(result["transversal_branch_tangent_determinant"], "-2")
        self.assertEqual(result["differentiated_return_coefficient"], "-2")
        self.assertTrue(result["every_first_integral_derivative_zero_on_central_leaf"])
        spec = self.c_cases["mobius_closed_leaf_obstruction"]
        spec["claims"] = {"global_leaf_submersion_exists": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_untwisted_cylinder_has_global_submersion(self):
        result = self.c_result("cylinder_simple_foliation")
        self.assertTrue(result["all_leaves_closed"])
        self.assertTrue(result["hausdorff_leaf_quotient"])
        self.assertTrue(result["leaf_relation_embedded"])
        self.assertTrue(result["global_leaf_submersion_exists"])
        self.assertEqual(result["leaf_quotient_topology"], "(-1,1)")
        self.assertEqual(result["transversal_relation_dimension"], 1)
        self.assertEqual(result["central_leaf_period"], 1)
        self.assertEqual(result["noncentral_leaf_period"], 1)

    def test_circle_bundle_holonomy_is_explicit_and_checked(self):
        for sign in (True, 0, 2, "-1", -1.0):
            with self.subTest(sign=sign), self.assertRaises(ValueError):
                c_v.c_analyze({"kind": "continuous", "model": "circle_bundle_foliation", "holonomy_sign": sign})

    def test_hopf_spiral_leaf_relation_is_not_closed(self):
        result = self.c_result("hopf_positive")
        self.assertFalse(result["flow_leaf_relation_closed_near_cycle"])
        self.assertEqual(result["nonclosed_leaf_relation_sequence"]["times"], "2*pi*j, j -> infinity")
        self.assertTrue(result["nonclosed_leaf_relation_sequence"]["limit_point_on_distinct_cycle_leaf"])

    def test_nonprojectable_field_rejected_as_projectable(self):
        spec = self.c_cases["projectable_not_equivariant"]
        spec["vector_field"][0] = [["1", [0, 1]]]
        result = c_v.c_analyze(spec)
        self.assertFalse(result["projectable"])
        spec["claims"] = {"projectable": True}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_joint_integrals_rank_and_dimension(self):
        result = self.c_result("joint_integrals")
        self.assertTrue(result["all_integrals_preserved"])
        self.assertEqual(result["rank"]["maximal_minor_square_sum"], [["4", [0, 2, 0]], ["4", [2, 0, 0]]])
        self.assertTrue(result["rank"]["regular_domain_nonempty"])
        self.assertFalse(result["rank"]["global_submersion"])
        self.assertEqual(result["rank"]["fiber_dimension_on_regular_domain"], 1)

    def test_zero_integral_does_not_certify_independence(self):
        result = self.c_result("zero_integral_rank")
        self.assertTrue(result["all_integrals_preserved"])
        self.assertFalse(result["rank"]["regular_domain_nonempty"])
        self.assertIsNone(result["rank"]["fiber_dimension_on_regular_domain"])

    def test_zero_field_and_zero_dimension(self):
        result = self.c_result("zero_vector_full_integrals")
        self.assertTrue(result["all_integrals_preserved"])
        self.assertTrue(result["rank"]["global_submersion"])
        self.assertEqual(result["rank"]["fiber_dimension_on_regular_domain"], 0)
        result = self.c_result("zero_dimension")
        self.assertTrue(result["rank"]["global_submersion"])
        self.assertEqual(result["rank"]["ambient_dimension"], 0)
        self.assertEqual(result["rank"]["maximal_minor_square_sum"], [["1", []]])

    def test_too_many_integrals_cannot_be_submersion(self):
        spec = self.c_cases["zero_integral_rank"]
        spec["integrals"] = [[["1", [1]]], [["1", [2]]]]
        result = c_v.c_analyze(spec)
        self.assertFalse(result["rank"]["regular_domain_nonempty"])

    def test_singular_tangency_is_not_single_level_invariance(self):
        result = self.c_result("singular_level")
        self.assertEqual(result["derivative_on_singular_level"], "0")
        self.assertFalse(result["singular_level_invariant"])
        self.assertEqual(result["level_map_at_time_one"], "1")

    def test_fake_rank_drop_witness_rejected(self):
        spec = self.c_cases["joint_integrals"]
        spec["rank_drop_witness"] = ["1", "0", "0"]
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_canonical_polynomials_and_exact_derivatives(self):
        poly = c_v.c_poly(2, [["1/2", [2, 1]], ["1/3", [2, 1]], ["-5/6", [2, 1]], ["3/7", [1, 3]]])
        self.assertEqual(c_v.c_jsonpoly(poly), [["3/7", [1, 3]]])
        self.assertEqual(c_v.c_jsonpoly(c_v.c_diff(poly, 1)), [["9/7", [1, 2]]])
        self.assertEqual(c_v.c_eval(poly, [2, 3]), c_v.c_fraction("162/7"))

    def test_malformed_numbers_exponents_and_booleans_rejected(self):
        for coefficient in (True, 0.5, "1/0", "1e3", "nan", "0.5"):
            with self.subTest(coefficient=coefficient), self.assertRaises(ValueError):
                c_v.c_poly(1, [[coefficient, [1]]])
        for exponents in ([True], [-1], [1, 0], [0.5]):
            with self.subTest(exponents=exponents), self.assertRaises(ValueError):
                c_v.c_poly(1, [["1", exponents]])
        spec = self.c_cases["quartic_conservative"]
        spec["claims"] = {"energy_conserved": 1}
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)

    def test_unknown_classification_or_key_rejected(self):
        spec = self.c_cases["quartic_conservative"]
        spec["arbitrary_smooth_complete_classification"] = True
        with self.assertRaises(ValueError):
            c_v.c_analyze(spec)
        with self.assertRaises(ValueError):
            c_v.c_analyze({"kind": "continuous", "model": "all_smooth_flows"})


if __name__ == "__main__":
    c_unittest.main(verbosity=2)
