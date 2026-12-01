"""Exact positive, obstruction, and mutation tests for the discrete verifier."""

import copy
import importlib.util
import itertools
import json
import os
import pathlib
import unittest


_local = pathlib.Path(__file__).with_name("discrete_code.py")
_default = _local if _local.exists() else pathlib.Path(__file__).resolve().parent.parent / "Q67-verifier.py"
_path = pathlib.Path(os.environ.get("Q67_VERIFIER_PATH", _default))
_spec = importlib.util.spec_from_file_location("q67_discrete_under_test", _path)
d = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(d)


class d_DiscreteTests(unittest.TestCase):
    def setUp(self):
        self.cases = {case["id"]: case for case in d.d_cases()}

    def result(self, name):
        return d.d_analyze(self.cases[name])

    def test_all_builtin_cases_and_json_roundtrip(self):
        for spec in self.cases.values():
            with self.subTest(spec=spec["id"]):
                report = d.d_analyze(json.loads(json.dumps(spec)))
                self.assertTrue(report["claims_verified"], report["claim_failures"])
                self.assertTrue(d.d_exact_equal(report, json.loads(json.dumps(report))))

    def test_names_do_not_affect_computation(self):
        for spec in self.cases.values():
            renamed = copy.deepcopy(spec)
            renamed["id"] = "unseen opaque label"
            self.assertEqual(d.d_analyze(spec), d.d_analyze(renamed))

    def test_crt_is_a_single_ring_product(self):
        result = self.result("Z6_CRT")
        self.assertEqual(result["minimum_coordinates"], 2)
        self.assertEqual(result["field_product_classification"]["minimum_field_coordinates"], 2)
        coords = result["minimum_embedding"]["coordinates"]
        self.assertEqual(coords, [[x % 2, x % 3] for x in range(6)])
        self.assertEqual(len(result["congruences"]), 4)
        self.assertEqual(len(result["nontrivial_product_decompositions"]), 1)
        for x, (a, b) in enumerate(coords):
            self.assertEqual((3 * a + 4 * b) % 6, x)
        for x, y in itertools.product(range(6), repeat=2):
            self.assertEqual(coords[(x + y) % 6], [(coords[x][0] + coords[y][0]) % 2, (coords[x][1] + coords[y][1]) % 3])
            self.assertEqual(coords[(x * y) % 6], [(coords[x][0] * coords[y][0]) % 2, (coords[x][1] * coords[y][1]) % 3])

    def test_nilpotence_obstruction_is_relative(self):
        reduced = self.result("Z4_reduced_factor_obstruction")
        native = self.result("Z4_native_factor")
        self.assertFalse(reduced["coordinate_embedding_exists"])
        self.assertEqual(reduced["source_ring"]["nonzero_nilpotents"], [{"element": 2, "exponent": 2}])
        self.assertIn([0, 2], reduced["unseparated_pairs"])
        self.assertEqual(reduced["nontrivial_product_decompositions"], [])
        self.assertTrue(native["coordinate_embedding_exists"])
        self.assertEqual(native["minimum_coordinates"], 1)
        self.assertTrue(native["minimum_embedding"]["full_product_coverage"])
        self.assertIsNone(native["field_product_classification"]["minimum_field_coordinates"])
        self.assertFalse(native["field_product_classification"]["canonical_injective"])
        self.assertTrue(native["field_product_classification"]["canonical_surjective"])

    def test_complete_finite_ring_field_product_classification(self):
        roles = {key: key for key in ["add", "mul", "neg", "zero", "one"]}
        product = {"size": 4, "operations": [
            {"symbol": "add", "arity": 2, "table": [x ^ y for x in range(4) for y in range(4)]},
            {"symbol": "mul", "arity": 2, "table": [x & y for x in range(4) for y in range(4)]},
            {"symbol": "neg", "arity": 1, "table": list(range(4))},
            {"symbol": "zero", "arity": 0, "table": [0]},
            {"symbol": "one", "arity": 0, "table": [3]}]}
        result = d.d_analyze({"kind": "algebra", "source": product, "allowed_factors": [], "ring_roles": roles})
        classification = result["field_product_classification"]
        self.assertTrue(classification["isomorphic_to_field_product"])
        self.assertEqual(classification["field_quotient_count"], 2)
        self.assertEqual(classification["minimum_field_coordinates"], 2)
        self.assertEqual(set(classification["primitive_orthogonal_idempotents"]), {1, 2})
        self.assertEqual(classification["primitive_factor_cardinalities"], [2, 2])
        self.assertFalse(result["coordinate_embedding_exists"])
        dual = copy.deepcopy(product)
        dual["operations"][1]["table"] = [((x & 1) & (y & 1)) | ((((x & 1) & (y >> 1)) ^ ((x >> 1) & (y & 1))) << 1)
                                                 for x in range(4) for y in range(4)]
        dual["operations"][4]["table"] = [1]
        result = d.d_analyze({"kind": "algebra", "source": dual, "allowed_factors": [], "ring_roles": roles})
        classification = result["field_product_classification"]
        self.assertFalse(classification["embeds_in_some_field_product"])
        self.assertIsNone(classification["minimum_field_coordinates"])
        self.assertEqual(classification["field_quotient_count"], 1)
        self.assertEqual(classification["canonical_zero_fiber"], [0, 2])
        self.assertEqual(result["source_ring"]["nonzero_nilpotents"], [{"element": 2, "exponent": 2}])

    def test_zero_ring_is_the_empty_field_product(self):
        roles = {key: key for key in ["add", "mul", "neg", "zero", "one"]}
        result = d.d_analyze({"kind": "algebra", "source": d.d_modular_ring(1), "allowed_factors": [], "ring_roles": roles})
        classification = result["field_product_classification"]
        self.assertTrue(classification["isomorphic_to_field_product"])
        self.assertEqual(classification["minimum_field_coordinates"], 0)
        self.assertEqual(classification["canonical_coordinates"], [[]])
        self.assertEqual(classification["primitive_orthogonal_idempotents"], [])

    def test_ring_reduct_does_not_claim_extra_operation_preservation(self):
        roles = {key: key for key in ["add", "mul", "neg", "zero", "one"]}
        expanded = {"size": 4, "operations": [
            {"symbol": "add", "arity": 2, "table": [x ^ y for x in range(4) for y in range(4)]},
            {"symbol": "mul", "arity": 2, "table": [x & y for x in range(4) for y in range(4)]},
            {"symbol": "neg", "arity": 1, "table": list(range(4))},
            {"symbol": "zero", "arity": 0, "table": [0]},
            {"symbol": "one", "arity": 0, "table": [3]},
            {"symbol": "swap", "arity": 1, "table": [0, 2, 1, 3]}]}
        result = d.d_analyze({"kind": "algebra", "source": expanded, "allowed_factors": [], "ring_roles": roles})
        classification = result["field_product_classification"]
        self.assertEqual(len(result["congruences"]), 2)
        self.assertEqual(classification["ring_reduct_congruence_count"], 4)
        self.assertEqual(classification["extra_operations_not_claimed"], ["swap"])
        self.assertEqual(classification["minimum_field_coordinates"], 2)

    def test_subdirect_embedding_is_not_full_product(self):
        spec = {"kind": "algebra", "source": {"size": 3, "operations": []},
                "allowed_factors": [{"size": 2, "operations": []}]}
        result = d.d_analyze(spec)
        self.assertEqual(result["minimum_coordinates"], 2)
        self.assertFalse(result["minimum_embedding"]["full_product_coverage"])
        self.assertEqual(result["minimum_embedding"]["product_cardinality"], 4)
        self.assertFalse(result["full_allowed_product_exists"])
        self.assertEqual(result["nontrivial_product_decompositions"], [])

    def test_homomorphism_kernel_is_a_reported_congruence(self):
        for name in ["Z6_CRT", "Z4_native_factor", "Z4_reduced_factor_obstruction"]:
            report = self.result(name)
            partitions = [item["partition"] for item in report["congruences"]]
            for hom in report["homomorphisms"]:
                self.assertIn(hom["kernel"], partitions)

    def test_unknown_factor_operations_are_rejected(self):
        spec = copy.deepcopy(self.cases["Z6_CRT"])
        spec["allowed_factors"][0]["operations"][0]["symbol"] = "different operation"
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_bad_operation_table_rejected(self):
        spec = copy.deepcopy(self.cases["Z6_CRT"])
        spec["source"]["operations"][0]["table"][0] = 6
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_cube_minima_and_distance_witnesses(self):
        for name, expected in [("circle_hasse_metric", 2), ("cycle_6", 3)]:
            result = self.result(name)
            self.assertEqual(result["minimum_dimension"], expected)
            for x, y in itertools.product(range(len(result["coordinates"])), repeat=2):
                self.assertEqual(sum(a != b for a, b in zip(result["coordinates"][x], result["coordinates"][y])), result["distances"][x][y])
        path = d.d_analyze({"kind": "graph", "size": 4, "edges": [[0,1],[1,2],[2,3]]})
        self.assertEqual(path["minimum_dimension"], 3)
        point = d.d_analyze({"kind": "graph", "size": 1, "edges": []})
        self.assertEqual(point["minimum_dimension"], 0)

    def test_partial_cube_obstruction_certificates(self):
        k23 = self.result("K23_not_partial_cube")
        self.assertEqual(k23["obstruction"]["type"], "nonconvex_semicube")
        x, z, y = k23["obstruction"]["geodesic_triple"]
        self.assertIn(x, k23["obstruction"]["side"])
        self.assertIn(y, k23["obstruction"]["side"])
        self.assertNotIn(z, k23["obstruction"]["side"])
        self.assertEqual(k23["distances"][x][z] + k23["distances"][z][y], k23["distances"][x][y])
        triangle = self.result("triangle_not_partial_cube")
        self.assertEqual(triangle["obstruction"]["type"], "not_bipartite")

    def test_graph_mutation_rejects_old_claim(self):
        spec = copy.deepcopy(self.cases["circle_hasse_metric"])
        spec["edges"].append([0,1])
        report = d.d_analyze(spec)
        self.assertFalse(report["partial_cube"])
        self.assertFalse(report["claims_verified"])

    def test_circle_order_and_topology_are_distinct_interfaces(self):
        result = self.result("finite_circle_order")
        self.assertEqual(result["dimension"], 2)
        self.assertEqual(result["linear_extension_count"], 4)
        self.assertEqual(len(result["alexandrov_open_sets"]), 7)
        self.assertFalse(result["hausdorff"])
        self.assertEqual(result["hasse_edges"], [[0,2],[0,3],[1,2],[1,3]])

    def test_order_dimension_of_standard_example_three(self):
        order = [[i,i] for i in range(6)] + [[i,j+3] for i in range(3) for j in range(3) if i != j]
        result = d.d_analyze({"kind": "poset", "size": 6, "order": order})
        self.assertEqual(result["dimension"], 3)

    def test_nontransitive_relation_rejected(self):
        with self.assertRaises(ValueError):
            d.d_analyze({"kind": "poset", "size": 3, "order": [[0,0],[1,1],[2,2],[0,1],[1,2]]})

    def test_loop_and_latin_net_boundary(self):
        c5 = self.result("cyclic_loop_5")
        loop = self.result("nonassociative_loop_5")
        self.assertTrue(c5["faithful_composition_matching_exists"])
        self.assertEqual(c5["minimum_permutation_degree"], 5)
        self.assertTrue(loop["loop"])
        self.assertTrue(loop["three_net_incidence_valid"])
        self.assertFalse(loop["faithful_composition_matching_exists"])
        self.assertEqual(loop["laws"]["counterexamples"]["associativity"], [1,1,2,2,4])

    def test_exact_action_minimum_is_not_merely_regular_degree(self):
        c6 = d.d_analyze({"kind": "loop", "table": [[(x+y)%6 for y in range(6)] for x in range(6)]})
        self.assertEqual(c6["minimum_permutation_degree"], 5)
        v4 = d.d_analyze({"kind": "loop", "table": [[x^y for y in range(4)] for x in range(4)]})
        self.assertEqual(v4["minimum_permutation_degree"], 4)
        permutations = list(itertools.permutations(range(3)))
        lookup = {p: i for i, p in enumerate(permutations)}
        table = [[lookup[tuple(p[q[x]] for x in range(3))] for q in permutations] for p in permutations]
        s3 = d.d_analyze({"kind": "loop", "table": table})
        self.assertEqual(s3["minimum_permutation_degree"], 3)

    def test_latin_single_cell_mutation(self):
        spec = copy.deepcopy(self.cases["nonassociative_loop_5"])
        spec["table"][1][1] = 1
        result = d.d_analyze(spec)
        self.assertFalse(result["latin"])
        self.assertFalse(result["claims_verified"])

    def test_permutation_row_countercode(self):
        result = self.result("permutation_row_countercode")
        self.assertTrue(result["laws"]["left_cancellation"])
        for law in ["right_cancellation", "commutativity", "associativity", "idempotence", "right_self_distributivity"]:
            self.assertFalse(result["laws"][law], law)
        self.assertEqual(result["laws"]["two_sided_identities"], [])

    def test_category_minimal_and_yoneda_witnesses(self):
        spec = self.cases["split_retraction"]
        result = d.d_analyze(spec)
        self.assertEqual(result["defined_compositions"], 13)
        self.assertEqual(result["minimum_typed_function_realization"]["total_elements"], 3)
        self.assertEqual(result["minimum_typed_function_realization"]["sizes"], [2,1])
        self.assertEqual(result["yoneda"]["sizes"], [3,2])
        self.assertEqual(result["generated_native_arrow_count"], 5)
        self.assertTrue(result["native_generator_exact_coverage"])
        self.assertTrue(d.d_functor_check(spec, result["yoneda"]["sizes"], result["yoneda"]["maps"]))
        for trial in result["lower_size_search"]:
            if sum(trial["sizes"]) < 3:
                self.assertFalse(trial["exists"])

    def test_category_composition_mutation(self):
        spec = copy.deepcopy(self.cases["split_retraction"])
        spec["composition"][3][2] = 0
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_category_forged_faithful_maps_rejected(self):
        spec = self.cases["split_retraction"]
        result = d.d_analyze(spec)["minimum_typed_function_realization"]
        bad_maps = copy.deepcopy(result["maps"])
        bad_maps[4] = [0,1]
        self.assertFalse(d.d_functor_check(spec, result["sizes"], bad_maps))

    def test_category_missing_native_generators_breaks_coverage(self):
        for generators, expected_count in [([], 2), ([2], 3), ([3], 3)]:
            spec = copy.deepcopy(self.cases["split_retraction"])
            spec["native_generators"] = generators
            result = d.d_analyze(spec)
            self.assertEqual(result["generated_native_arrow_count"], expected_count)
            self.assertFalse(result["native_generator_exact_coverage"])
            self.assertFalse(result["claims_verified"])
        spec.pop("native_generators")
        self.assertFalse(d.d_analyze(spec)["native_generator_exact_coverage"])

    def test_category_invalid_native_generators_rejected(self):
        for generators in [[5], [-1], [True], "i,r"]:
            spec = copy.deepcopy(self.cases["split_retraction"])
            spec["native_generators"] = generators
            with self.assertRaises(ValueError):
                d.d_analyze(spec)

    def test_discrete_category_q01_control(self):
        spec = {"kind": "category", "objects": 2, "source": [0,1], "target": [0,1],
                "identities": [0,1], "composition": [[0,None],[None,1]]}
        self.assertTrue(d.d_analyze(spec)["q01_one_copy_glue_ground_realization"])

    def test_tetrahedral_alexander_laws_and_dimension(self):
        result = self.result("tetrahedral_alexander")
        self.assertTrue(result["latin"])
        self.assertTrue(result["laws"]["idempotence"])
        self.assertTrue(result["laws"]["right_cancellation"])
        self.assertTrue(result["laws"]["right_self_distributivity"])
        self.assertFalse(result["laws"]["associativity"])
        self.assertTrue(result["scalar_field_verified"]["field"])
        self.assertEqual(result["native_dimension"]["minimum_affine_coordinates"], 1)
        self.assertEqual(result["native_dimension"]["minimum_prime_field_coordinates"], 2)
        self.assertEqual(result["native_dimension"]["automorphism_matrix_over_prime_field"], [[0,1],[1,1]])

    def test_alexander_is_not_tied_to_four_element_example(self):
        for n, latin in [(3, True), (4, False)]:
            result = d.d_analyze({"kind": "alexander", "addition": [[(x+y)%n for y in range(n)] for x in range(n)],
                                  "zero": 0, "automorphism": [(-x)%n for x in range(n)]})
            self.assertTrue(result["laws"]["right_self_distributivity"])
            self.assertEqual(result["latin"], latin)

    def test_forged_alexander_table_rejected(self):
        spec = copy.deepcopy(self.cases["tetrahedral_alexander"])
        spec["claimed_table"][0][0] = 1
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_false_automorphism_rejected(self):
        spec = copy.deepcopy(self.cases["tetrahedral_alexander"])
        spec["automorphism"] = [1,0,2,3]
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_forged_scalar_field_rejected(self):
        spec = copy.deepcopy(self.cases["tetrahedral_alexander"])
        spec["scalar_field"]["multiplication"][2][2] = 2
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_claimed_alexander_table_rejects_boolean_entries(self):
        for entry, replacement in [((0, 0), False), ((0, 2), True)]:
            spec = copy.deepcopy(self.cases["tetrahedral_alexander"])
            spec["claimed_table"][entry[0]][entry[1]] = replacement
            with self.assertRaises(ValueError):
                d.d_analyze(spec)

    def test_alexander_scalar_requires_scalar_field(self):
        spec = copy.deepcopy(self.cases["tetrahedral_alexander"])
        del spec["scalar_field"]
        with self.assertRaises(ValueError):
            d.d_analyze(spec)

    def test_claim_paths_reject_scalar_traversal_and_nonindices(self):
        spec = copy.deepcopy(self.cases["Z4_native_factor"])
        spec["claims"] = [
            {"path": ["kind", 0], "equals": "a"},
            {"path": ["minimum_embedding", "coordinates", -1], "equals": [3]},
            {"path": ["minimum_embedding", "coordinates", True], "equals": [1]}]
        result = d.d_analyze(spec)
        self.assertEqual(len(result["claim_failures"]), 3)

    def test_singleton_order_dimension_and_coordinate_dimension_differ(self):
        result = d.d_analyze({"kind": "poset", "size": 1, "order": [[0, 0]]})
        self.assertEqual(result["dimension"], 1)
        self.assertEqual(result["minimum_coordinate_dimension"], 0)
        self.assertEqual(result["minimum_coordinate_embedding"], [[]])
        chain = d.d_analyze({"kind": "poset", "size": 2, "order": [[0, 0], [1, 1], [0, 1]]})
        self.assertEqual(chain["minimum_coordinate_dimension"], 1)

    def test_tetrahedral_affine_structure_synthesized_from_table(self):
        table = self.cases["tetrahedral_alexander"]["claimed_table"]
        result = d.d_analyze({"kind": "latin_affine", "table": table})
        self.assertTrue(result["latin_affine_realization_exists"])
        self.assertEqual(result["recovered_addition"], [[x ^ y for y in range(4)] for x in range(4)])
        self.assertEqual(result["recovered_automorphism"], [0, 2, 3, 1])
        self.assertTrue(result["reconstruction_verified"])
        self.assertEqual(result["prime_field_coordinates"]["minimum_dimension"], 2)
        self.assertEqual(result["prime_field_coordinates"]["characteristic"], 2)

    def test_latin_affine_reconstruction_is_renaming_and_origin_invariant(self):
        table = self.cases["tetrahedral_alexander"]["claimed_table"]
        for rename in itertools.permutations(range(4)):
            renamed = [[0] * 4 for _ in range(4)]
            for x, y in itertools.product(range(4), repeat=2):
                renamed[rename[x]][rename[y]] = rename[table[x][y]]
            for origin in range(4):
                result = d.d_analyze({"kind": "latin_affine", "table": renamed, "origin": rename[origin]})
                self.assertTrue(result["latin_affine_realization_exists"])
                for x, y in itertools.product(range(4), repeat=2):
                    self.assertEqual(result["recovered_addition"][rename[x]][rename[y]], rename[x ^ y ^ origin])

    def test_idempotent_latin_table_can_obstruct_every_affine_module(self):
        table = [[0,2,1,4,3], [3,1,4,2,0], [4,3,2,0,1], [1,4,0,3,2], [2,0,3,1,4]]
        result = d.d_analyze({"kind": "latin_affine", "table": table})
        self.assertTrue(result["source_laws"]["idempotence"])
        self.assertTrue(result["source_laws"]["left_cancellation"])
        self.assertTrue(result["source_laws"]["right_cancellation"])
        self.assertFalse(result["latin_affine_realization_exists"])
        self.assertEqual(result["obstruction"]["law"], "addition_commutativity")
        self.assertEqual(result["obstruction"]["witness"], [1, 2, 4, 3])
        for origin in range(5):
            self.assertFalse(d.d_analyze({"kind": "latin_affine", "table": table, "origin": origin})["latin_affine_realization_exists"])

    def test_inverse_affine_synthesis_beyond_elementary_abelian_groups(self):
        for n, characteristic in [(5, 5), (9, None)]:
            table = [[(2 * x - y) % n for y in range(n)] for x in range(n)]
            result = d.d_analyze({"kind": "latin_affine", "table": table, "origin": 2})
            self.assertTrue(result["latin_affine_realization_exists"])
            self.assertEqual(result["recovered_addition"], [[(x+y-2)%n for y in range(n)] for x in range(n)])
            self.assertEqual(result["prime_field_coordinates"]["characteristic"], characteristic)
            if n == 9:
                self.assertFalse(result["prime_field_coordinates"]["exists"])

    def test_inverse_affine_rejects_nonidempotence_and_invalid_origin(self):
        table = [[(x+y)%3 for y in range(3)] for x in range(3)]
        result = d.d_analyze({"kind": "latin_affine", "table": table})
        self.assertFalse(result["latin_affine_realization_exists"])
        self.assertEqual(result["obstruction"]["law"], "idempotence")
        for origin in [True, -1, 3]:
            with self.assertRaises(ValueError):
                d.d_analyze({"kind": "latin_affine", "table": table, "origin": origin})

    def test_singleton_affine_inverse_has_zero_vector_dimension(self):
        result = d.d_analyze({"kind": "latin_affine", "table": [[0]]})
        self.assertTrue(result["latin_affine_realization_exists"])
        self.assertEqual(result["prime_field_coordinates"]["minimum_dimension"], 0)
        self.assertEqual(result["prime_field_coordinates"]["coordinates"], [[]])

    def test_nonprime_additive_group_gets_native_cyclic_arithmetic(self):
        table = [[(2*x-y)%9 for y in range(9)] for x in range(9)]
        result = d.d_analyze({"kind": "latin_affine", "table": table, "origin": 2})
        native = result["cyclic_coordinates"]
        self.assertEqual(native["moduli"], [9])
        self.assertEqual(native["automorphism_matrix"], [[2]])
        self.assertEqual(native["automorphism_inverse_matrix"], [[5]])
        self.assertEqual(native["one_minus_automorphism_matrix"], [[8]])
        self.assertEqual(native["one_minus_automorphism_inverse_matrix"], [[8]])
        self.assertEqual(native["full_product_cardinality"], 9)
        self.assertTrue(native["native_operation_reconstruction_verified"])
        self.assertTrue(native["coordinate_count_is_claimed_minimum"])
        self.assertEqual(native["minimum_cyclic_coordinates"], 1)
        self.assertEqual(native["p_torsion_lower_bound"]["prime"], 3)
        self.assertEqual(native["p_torsion_lower_bound"]["states"], [2, 5, 8])
        self.assertEqual(native["p_torsion_lower_bound"]["cardinality"], 3)
        self.assertEqual(len({tuple(row) for row in native["coordinates"]}), 9)
        for x, y in itertools.product(range(9), repeat=2):
            ux, uy = native["coordinates"][x][0], native["coordinates"][y][0]
            self.assertEqual((2*ux-uy)%9, native["coordinates"][table[x][y]][0])

    def test_unequal_cyclic_moduli_and_residue_matrix_periods(self):
        # C3 x C9 with a coupled triangular T is Latin but not a vector space.
        n = 27
        table = [[((2*(x%3)+(x//3)-(y%3)-(y//3))%3) + 3*((2*(x//3)-(y//3))%9)
                  for y in range(n)] for x in range(n)]
        result = d.d_analyze({"kind": "latin_affine", "table": table})
        native = result["cyclic_coordinates"]
        self.assertEqual(native["moduli"], [9, 3])
        self.assertEqual(native["automorphism_matrix"], [[2, 0], [1, 2]])
        self.assertFalse(result["prime_field_coordinates"]["exists"])
        self.assertTrue(native["matrix_periods_verified"])
        for i, modulus in enumerate(native["moduli"]):
            for j, source_modulus in enumerate(native["moduli"]):
                self.assertEqual(source_modulus * native["automorphism_matrix"][i][j] % modulus, 0)
        self.assertEqual(native["full_product_cardinality"], n)
        self.assertEqual(len(native["decoding"]), n)
        self.assertEqual(native["minimum_cyclic_coordinates"], 2)
        self.assertTrue(native["invariant_factor_divisibility_verified"])
        self.assertEqual(native["p_torsion_lower_bound"]["prime"], 3)
        self.assertEqual(native["p_torsion_lower_bound"]["cardinality"], 9)

    def test_empty_cyclic_product_exactly_realizes_singleton(self):
        result = d.d_analyze({"kind": "latin_affine", "table": [[0]]})
        native = result["cyclic_coordinates"]
        self.assertEqual(native["moduli"], [])
        self.assertEqual(native["coordinates"], [[]])
        self.assertEqual(native["decoding"], [{"coordinates": [], "state": 0}])
        self.assertEqual(native["automorphism_matrix"], [])
        self.assertEqual(native["full_product_cardinality"], 1)
        self.assertEqual(native["minimum_cyclic_coordinates"], 0)
        self.assertIsNone(native["p_torsion_lower_bound"])

    def test_forged_minimum_and_absorption_claims_rejected(self):
        mutations = [
            ("Z6_CRT", ["minimum_coordinates"], 1),
            ("Z4_reduced_factor_obstruction", ["coordinate_embedding_exists"], True),
            ("nonassociative_loop_5", ["faithful_composition_matching_exists"], True),
            ("finite_circle_order", ["dimension"], 1),
            ("K23_not_partial_cube", ["partial_cube"], True),
            ("split_retraction", ["q01_one_copy_glue_ground_realization"], True),
            ("permutation_row_countercode", ["laws", "right_self_distributivity"], True),
        ]
        for name, path, value in mutations:
            spec = copy.deepcopy(self.cases[name])
            spec["claims"] = [{"path": path, "equals": value}]
            with self.subTest(name=name):
                self.assertFalse(d.d_analyze(spec)["claims_verified"])

    def test_claim_type_and_unknown_path_rejected(self):
        spec = copy.deepcopy(self.cases["Z4_native_factor"])
        spec["claims"] = [{"path": ["coordinate_embedding_exists"], "equals": 1},
                          {"path": ["fabricated conclusion"], "equals": True}]
        result = d.d_analyze(spec)
        self.assertEqual(len(result["claim_failures"]), 2)
        self.assertFalse(d.d_exact_equal({"a": [True]}, {"a": [1]}))


if __name__ == "__main__":
    unittest.main()
