"""Independent mathematical-checker controls; stdlib unittest only."""
import copy
import importlib
import unittest


try:
    checker = importlib.import_module("q106.checker")
except ImportError:
    try:
        checker = importlib.import_module("checker")
    except ImportError:
        checker = None
try:
    verify_carriers = importlib.import_module("q106.verify_carriers")
except ImportError:
    try:
        verify_carriers = importlib.import_module("verify_carriers")
    except ImportError:
        verify_carriers = None
try:
    verify_coupling = importlib.import_module("q106.verify_coupling")
except ImportError:
    try:
        verify_coupling = importlib.import_module("verify_coupling")
    except ImportError:
        verify_coupling = None


def chain_local(n):
    return {"n": n, "operations": [
        {"symbol": "m", "arity": 2,
         "table": [min(a, b) for a in range(n) for b in range(n)]},
        {"symbol": "j", "arity": 2,
         "table": [max(a, b) for a in range(n) for b in range(n)]}],
        "relations": []}


class IndependentStructureTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(checker, "independent checker implementation is required")

    def test_three_chain_has_four_operation_congruences(self):
        local = chain_local(3)
        self.assertEqual(set(checker.all_congruences(3, local["operations"])),
                         {(0, 1, 2), (0, 0, 1), (0, 1, 1), (0, 0, 0)})

    def test_singleton_has_one_congruence(self):
        self.assertEqual(checker.all_congruences(1, []), [(0,)])

    def test_noncompatible_partition_has_exact_witness(self):
        operations = [{"symbol": "cycle", "arity": 1, "table": [1, 2, 0]}]
        self.assertIsNotNone(checker.compatibility_witness(3, operations, (0, 0, 1)))

    def test_relational_rectangular_closure_rejects_middle_point(self):
        result = checker.rectangular_lift([3], [1, 0, 1],
                                          [[[0, 0, 1], [0, 1, 1]]])
        self.assertFalse(result["holds"])
        self.assertEqual(result["counterexample"], [1])

    def test_empty_relation_lifts(self):
        result = checker.rectangular_lift([3], [0, 0, 0],
                                          [[[0, 0, 1], [0, 1, 1]]])
        self.assertTrue(result["holds"])

    def test_cross_kernel_noninclusion_witness(self):
        result = checker.kernel_descent([3], [0, 1, 2], [[0, 0, 1]], [0, 1, 2])
        self.assertFalse(result["holds"])
        self.assertEqual(result["left"], [0])
        self.assertEqual(result["right"], [1])

    def test_boolean_json_entries_are_not_integer_indices(self):
        source = {"schema": "q106.spec/1",
                  "sorts": [{"id": "s", "elements": ["a"]}],
                  "operations": [{"id": "u", "inputs": ["s"], "output": "s", "table": [True]}],
                  "relations": [], "policy": {}}
        with self.assertRaises(ValueError):
            checker.validate_source(source)


class NativeFormulaTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(verify_carriers, "independent carrier verification is required")

    def test_exact_rational_affine_evaluation(self):
        result = verify_carriers.evaluate(
            {"kind": "Q"},
            {"kind": "matrix_affine", "offset": [[1, 3]], "matrices": [[[[2, 3]]]]},
            [[[3, 2]]])
        self.assertEqual(result, [[4, 3]])

    def test_permutation_multiplication_convention(self):
        result = verify_carriers.evaluate(
            {"kind": "permutation", "degree": 3},
            {"kind": "group_multiply"}, [[1, 2, 0], [1, 0, 2]])
        self.assertEqual(result, [2, 1, 0])

    def test_projective_coordinates_are_normalized(self):
        result = verify_carriers.evaluate(
            {"kind": "projective", "characteristic": 3, "vector_dimension": 3},
            {"kind": "projective_linear", "matrix": [[2, 0, 0], [0, 1, 0], [0, 0, 1]]},
            [[1, 1, 0]])
        self.assertEqual(result, [1, 2, 0])

    def test_independent_affine_catalogue_keeps_six_scalar_orders(self):
        local = {"n": 3, "operations": [], "relations": []}
        result = verify_carriers.catalogue_keys(local, {
            "families": ["affine"], "fields": ["Q"], "scalar_limit": 3,
            "max_perm_degree": 3, "max_group_orbits": 1})
        self.assertEqual(len(result), 7)

    def test_independent_affine_catalogue_excludes_chain(self):
        result = verify_carriers.catalogue_keys(chain_local(3), {
            "families": ["affine"], "fields": ["Q", 2, 3], "scalar_limit": 3,
            "max_perm_degree": 3, "max_group_orbits": 1})
        self.assertEqual(result, [])

    def test_lattice_catalogue_recognizes_both_orientations(self):
        result = verify_carriers.catalogue_keys(chain_local(3), {
            "families": ["birkhoff", "chain"], "fields": [], "scalar_limit": 0,
            "max_perm_degree": 0, "max_group_orbits": 0})
        self.assertEqual(len(result), 4)

    def test_universal_cycle_quotient_depends_on_field(self):
        operation = {"symbol": "g", "arity": 2,
                     "table": [(a+b) % 3 for a in range(3) for b in range(3)]}
        q, _, _ = verify_carriers.universal_coordinates(3, [operation], 0)
        f3, _, _ = verify_carriers.universal_coordinates(3, [operation], 3)
        self.assertEqual(len({tuple(row) for row in q}), 1)
        self.assertEqual(len({tuple(row) for row in f3}), 3)

    def test_orthogonal_native_product_is_matrix_product(self):
        domain = {"kind": "orthogonal_blocks", "field": "Q",
                  "blocks": [{"size": 1, "gram": [[[2, 1]]]}], "action_rank": 1}
        result = verify_carriers.evaluate(domain, {"kind": "group_multiply"},
                                          [[[-1, 1]], [[-1, 1]]])
        self.assertEqual(result, [[1, 1]])


def factor(domain, coordinates):
    return {"carrier": {"domain": domain, "coordinates": coordinates,
                        "dimension": len(coordinates[0])},
            "coordinates": coordinates, "partition": list(range(len(coordinates)))}


class CouplingCheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(verify_coupling, "independent coupling verification is required")

    def test_nonlinear_three_point_scalar_map_has_no_affine_realization(self):
        points = factor({"kind": "Q"}, [[[0, 1]], [[1, 1]], [[2, 1]]])
        kinds = verify_coupling.primitive_kinds([3], [0, 1, 0], [[points]], points,
                                               {"coupling": ["affine"]})
        self.assertEqual(kinds, set())

    def test_scalar_cycle_fails_and_simplex_cycle_lifts(self):
        group = factor({"kind": "permutation", "degree": 3},
                       [[0, 1, 2], [1, 2, 0], [2, 0, 1]])
        line = factor({"kind": "Q"}, [[[0, 1]], [[1, 1]], [[2, 1]]])
        simplex = factor({"kind": "Q"}, [[[0, 1], [0, 1]], [[1, 1], [0, 1]], [[0, 1], [1, 1]]])
        table = [(a+b) % 3 for a in range(3) for b in range(3)]
        policy = {"coupling": ["simplex"]}
        self.assertEqual(verify_coupling.primitive_kinds([3, 3], table, [[group], [line]], line, policy), set())
        self.assertEqual(verify_coupling.primitive_kinds([3, 3], table, [[group], [simplex]], simplex, policy), {"simplex"})

    def test_permutation_action_uses_fixed_port_bijection(self):
        group = factor({"kind": "permutation", "degree": 3}, [[0, 1, 2]])
        cube = factor({"kind": "chain_product", "lengths": [2, 2, 2]}, [[0, 1, 1]])
        primitive = {"kind": "permute", "group": {"argument": 0, "factor": 0},
                     "target": {"argument": 1, "factor": 0}, "ports": [0, 1, 2]}
        actual = verify_coupling.evaluate_primitive(primitive, [[[1, 2, 0]], [[0, 1, 1]]], [[group], [cube]], cube)
        self.assertEqual(actual, [1, 0, 1])


class CertificateCheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertTrue(callable(getattr(checker, "check", None)), "whole-certificate check entry point is required")
        from pathlib import Path
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        self.engine = importlib.import_module("engine")

    def test_complete_singleton_certificate(self):
        source = {"schema": "q106.spec/1", "sorts": [{"id": "s", "elements": ["a"]}],
                  "operations": [{"id": "u", "inputs": ["s"], "output": "s", "table": [0]}],
                  "relations": [], "policy": {"families": []}}
        self.assertTrue(checker.check(source, self.engine.compile_spec(source)))

    def test_complete_coupled_scalar_simplex_frontier(self):
        source = {"schema": "q106.spec/1", "sorts": [
            {"id": "G", "elements": ["a", "b", "c"]},
            {"id": "T", "elements": ["x", "y", "z"]}],
            "operations": [{"id": "m", "inputs": ["G", "G"], "output": "G",
                            "table": [(a+b) % 3 for a in range(3) for b in range(3)]},
                           {"id": "act", "inputs": ["G", "T"], "output": "T",
                            "table": [(a+b) % 3 for a in range(3) for b in range(3)]}],
            "relations": [], "policy": {"families": ["permutation", "affine"], "fields": ["Q"],
                "max_factors": 1, "scalar_limit": 3, "max_perm_degree": 3, "max_group_orbits": 1,
                "coupling": ["affine", "simplex"]}}
        self.assertTrue(checker.check(source, self.engine.compile_spec(source)))

    def test_omitted_scalar_catalogue_alternative_is_detected(self):
        source = {"schema": "q106.spec/1", "sorts": [{"id": "s", "elements": ["a", "b"]}],
                  "operations": [], "relations": [], "policy": {"families": ["affine"], "fields": ["Q"], "max_factors": 1}}
        certificate = self.engine.compile_spec(source)
        certificate["factors"][-1]["candidates"].pop()
        with self.assertRaisesRegex(ValueError, "catalogue is not complete"):
            checker.check(source, certificate)


if __name__ == "__main__":
    unittest.main()
