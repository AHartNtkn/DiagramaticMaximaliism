"""Exact local-carrier behaviors, independent native evaluation, and controls."""
from fractions import Fraction
from itertools import permutations, product
import importlib
import importlib.util
import random
import unittest


POLICY = {"families": ["boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal", "projective"],
          "fields": ["Q", 2, 3, 5, 7], "scalar_limit": 6,
          "max_perm_degree": 8, "max_group_orbits": 2}


def discover(spec, **overrides):
    module_name = __package__ + ".carriers" if __package__ else "carriers"
    module = importlib.util.find_spec(module_name)
    if module is None:
        raise AssertionError("The complete native carrier discovery entry point is missing")
    return importlib.import_module(module_name).discover(spec, dict(POLICY, **overrides))


def lattice(n, meet, join, complement=None):
    ops = [{"symbol": "opaque-0", "arity": 2,
            "table": [meet(a, b) for a in range(n) for b in range(n)]},
           {"symbol": "opaque-1", "arity": 2,
            "table": [join(a, b) for a in range(n) for b in range(n)]}]
    if complement is not None:
        ops.append({"symbol": "opaque-2", "arity": 1,
                    "table": [complement(a) for a in range(n)]})
    return {"n": n, "operations": ops, "relations": []}


def symmetric_three():
    perms = list(permutations(range(3)))
    index = {p: i for i, p in enumerate(perms)}
    table = [index[tuple(a[b[j]] for j in range(3))] for a in perms for b in perms]
    return {"n": 6, "operations": [{"symbol": "opaque-product", "arity": 2, "table": table}],
            "relations": []}


def eval_native(candidate, desc, args):
    kind = desc["kind"]
    d = candidate["dimension"]
    if kind == "constant":
        return desc["value"]
    if kind == "projection":
        return args[desc["argument"]]
    if kind in ("min", "max"):
        return [(min if kind == "min" else max)(a, b) for a, b in zip(*args)]
    if kind == "complement":
        return [1-a for a in args[0]]
    if kind == "group_identity":
        return list(range(d))
    if kind == "group_inverse":
        return [args[0].index(i) for i in range(d)]
    if kind == "group_multiply":
        left, right = args[::-1] if desc.get("reverse") else args
        return [left[right[i]] for i in range(d)]
    if kind == "matrix_affine":
        rational = candidate["domain"]["kind"] == "Q"
        decode = (lambda x: Fraction(*x)) if rational else (lambda x: x)
        out = [decode(x) for x in desc["offset"]]
        for matrix, vector in zip(desc["matrices"], args):
            for i in range(d):
                out[i] += sum(decode(a)*decode(b) for a, b in zip(matrix[i], vector))
        return [[x.numerator, x.denominator] for x in out] if rational else [x % candidate["domain"]["p"] for x in out]
    if kind == "projective_linear":
        p = candidate["domain"]["characteristic"]
        out = [sum(a*b for a, b in zip(row, args[0])) % p for row in desc["matrix"]]
        scale = pow(next(x for x in out if x), -1, p)
        return [x*scale % p for x in out]
    raise AssertionError("Unknown native descriptor: " + kind)


def assert_native(test, spec, candidate):
    coords = candidate["coordinates"]
    test.assertEqual(len(coords), spec["n"])
    test.assertEqual(len({tuple(tuple(x) if isinstance(x, list) else x for x in row) for row in coords}), spec["n"])
    test.assertTrue(all(len(row) == candidate["dimension"] for row in coords))
    test.assertEqual(len(candidate["operations"]), len(spec["operations"]))
    for op, desc in zip(spec["operations"], candidate["operations"]):
        test.assertEqual((op["symbol"], op["arity"]), (desc["symbol"], desc["arity"]))
        for args, target in zip(product(range(spec["n"]), repeat=op["arity"]), op["table"]):
            test.assertEqual(eval_native(candidate, desc, [coords[a] for a in args]), coords[target])


class CarrierTests(unittest.TestCase):
    def test_boolean_cube_has_both_order_orientations(self):
        spec = lattice(8, lambda a, b: a & b, lambda a, b: a | b, lambda a: a ^ 7)
        result = discover(spec, families=["boolean", "birkhoff", "chain"])
        boolean = [c for c in result["candidates"] if c["family"] == "boolean"]
        self.assertEqual(len(boolean), 2)
        self.assertEqual({c["dimension"] for c in boolean}, {3})
        for candidate in result["candidates"]:
            assert_native(self, spec, candidate)
        self.assertFalse(any(c["family"] == "chain" for c in result["candidates"]))

    def test_chain_preserves_scalar_and_birkhoff_alternatives(self):
        spec = lattice(3, min, max)
        result = discover(spec, families=["birkhoff", "chain", "affine"], fields=["Q"])
        self.assertEqual(sorted((c["family"], c["dimension"]) for c in result["candidates"]),
                         [("birkhoff", 2), ("birkhoff", 2), ("chain", 1), ("chain", 1)])
        self.assertTrue(any(o["kind"] == "universal_affine_collision" for o in result["obstructions"]))

    def test_bare_three_keeps_all_scalar_rank_assignments_and_simplex(self):
        result = discover({"n": 3, "operations": [], "relations": []}, families=["affine"], fields=["Q"])
        scalar = [c for c in result["candidates"] if c["proof"]["kind"] == "scalar_rank"]
        self.assertEqual({tuple(Fraction(*row[0]) for row in c["coordinates"]) for c in scalar},
                         set(permutations(range(3))))
        self.assertEqual(len(scalar), 6)
        universal = [c for c in result["candidates"] if c["proof"]["kind"] == "universal_affine"]
        self.assertEqual(len(universal), 1)
        self.assertEqual(universal[0]["dimension"], 2)

    def test_unary_three_cycle_needs_rational_dimension_two(self):
        spec = {"n": 3, "operations": [{"symbol": "s", "arity": 1, "table": [1, 2, 0]}], "relations": []}
        result = discover(spec, families=["affine"], fields=["Q"])
        self.assertEqual([c["dimension"] for c in result["candidates"]], [2])
        assert_native(self, spec, result["candidates"][0])

    def test_cyclic_group_field_sensitive_universal_quotient(self):
        spec = {"n": 3, "operations": [{"symbol": "s", "arity": 2,
                                        "table": [(a+b) % 3 for a in range(3) for b in range(3)]}], "relations": []}
        result = discover(spec, families=["affine"], fields=["Q", 3])
        self.assertEqual([(c["domain"], c["dimension"]) for c in result["candidates"]], [({"kind": "Fp", "p": 3}, 1)])
        assert_native(self, spec, result["candidates"][0])

    def test_affine_defect_space_is_closed_under_unary_operations(self):
        spec = {"n": 4, "operations": [
            {"symbol": "a", "arity": 2, "table": [a ^ b for a in range(4) for b in range(4)]},
            {"symbol": "b", "arity": 1, "table": [0, 0, 0, 1]}], "relations": []}
        result = discover(spec, families=["affine"], fields=[2])
        self.assertEqual(result["candidates"], [])
        obstruction = next(o for o in result["obstructions"] if o["kind"] == "universal_affine_collision")
        self.assertEqual(obstruction["proof"]["kernel_basis"], [[1, 0, 0], [0, 1, 1]])
        self.assertEqual(obstruction["proof"]["collision"], [0, 1])

    def test_symmetric_group_keeps_degree_three_regular_and_fixed_orbits(self):
        spec = symmetric_three()
        result = discover(spec, families=["permutation"], max_perm_degree=7, max_group_orbits=2)
        candidates = result["candidates"]
        self.assertTrue(any(c["dimension"] == 3 for c in candidates))
        self.assertTrue(any(c["dimension"] == 6 and len(c["proof"]["subgroups"]) == 1 for c in candidates))
        self.assertTrue(any(c["dimension"] == 7 and sorted(c["proof"]["degrees"]) == [1, 6] for c in candidates))
        self.assertEqual(sum(c["dimension"] == 3 for c in candidates), 3)
        for candidate in candidates:
            assert_native(self, spec, candidate)

    def test_group_bound_failure_is_scoped_catalogue_empty(self):
        result = discover(symmetric_three(), families=["permutation"], max_perm_degree=2, max_group_orbits=2)
        self.assertEqual(result["candidates"], [])
        self.assertIn({"family": "permutation", "kind": "catalogue_empty",
                       "scope": "declared_structural_catalogue"}, result["obstructions"])

    def test_subgroup_enumeration_includes_three_generator_stabilizers(self):
        spec = {"n": 16, "operations": [{"symbol": "a", "arity": 2,
                                         "table": [a ^ b for a in range(16) for b in range(16)]}], "relations": []}
        result = discover(spec, families=["permutation"], max_perm_degree=10, max_group_orbits=2)
        actual = {tuple(h) for c in result["candidates"] for h in c["proof"]["subgroups"] if len(h) == 8}
        expected = {tuple(a for a in range(16) if (a & mask).bit_count() % 2 == 0) for mask in range(1, 16)}
        self.assertEqual(actual, expected)

    def test_orthogonal_standard_representation_has_exact_gram(self):
        spec = symmetric_three()
        result = discover(spec, families=["orthogonal"], fields=["Q"], max_perm_degree=3, max_group_orbits=1)
        self.assertEqual(len(result["candidates"]), 3)
        for candidate in result["candidates"]:
            self.assertEqual(candidate["dimension"], 4)
            block = candidate["domain"]["blocks"][0]
            gram = [[Fraction(*x) for x in row] for row in block["gram"]]
            matrices = [[[Fraction(*candidate["coordinates"][g][2*i+j]) for j in range(2)] for i in range(2)] for g in range(6)]
            for matrix in matrices:
                self.assertEqual([[sum(matrix[k][i]*gram[k][l]*matrix[l][j] for k in range(2) for l in range(2))
                                   for j in range(2)] for i in range(2)], gram)
            for a in range(6):
                for b in range(6):
                    target = spec["operations"][0]["table"][a*6+b]
                    self.assertEqual([[sum(matrices[a][i][k]*matrices[b][k][j] for k in range(2))
                                       for j in range(2)] for i in range(2)], matrices[target])

    def test_fano_incidence_and_linear_operation(self):
        points = [v for v in product(range(2), repeat=3) if any(v)]
        index = {v: i for i, v in enumerate(points)}
        def det(a, b, c):
            return a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0])
        relation = {"symbol": "r", "arity": 3,
                    "table": [int(det(a, b, c) % 2 == 0) for a, b, c in product(points, repeat=3)]}
        spec = {"n": 7, "operations": [{"symbol": "u", "arity": 1,
                                        "table": [index[(v[1], v[2], v[0])] for v in points]}],
                "relations": [relation, {"symbol": "unrelated", "arity": 1, "table": [1, 0, 0, 0, 0, 0, 0]}]}
        result = discover(spec, families=["projective"], fields=[2])
        self.assertEqual(len(result["candidates"]), 1)
        candidate = result["candidates"][0]
        self.assertEqual(candidate["dimension"], 3)
        self.assertEqual(candidate["operations"][0]["kind"], "projective_linear")
        self.assertTrue(any(r["kind"] == "projective_collinear" for r in candidate["relations"]))
        assert_native(self, spec, candidate)

    def test_singleton_affine_dimension_zero(self):
        spec = {"n": 1, "operations": [{"symbol": "c", "arity": 0, "table": [0]}], "relations": []}
        result = discover(spec, families=["affine"], fields=["Q"])
        self.assertTrue(any(c["dimension"] == 0 for c in result["candidates"]))
        for c in result["candidates"]:
            assert_native(self, spec, c)

    def test_singleton_has_unconditional_trivial_carrier(self):
        spec = {"n": 1, "operations": [{"symbol": "t", "arity": 2, "table": [0]}], "relations": []}
        result = discover(spec, families=[])
        self.assertEqual(len(result["candidates"]), 1)
        self.assertEqual(result["candidates"][0]["family"], "trivial")
        self.assertEqual(result["candidates"][0]["coordinates"], [[]])
        assert_native(self, spec, result["candidates"][0])

    def test_scalar_enumeration_limit_is_explicit(self):
        result = discover({"n": 3, "operations": [], "relations": []}, families=["affine"], fields=["Q"], scalar_limit=2)
        self.assertEqual([c["proof"]["kind"] for c in result["candidates"]], ["universal_affine"])

    def test_element_and_symbol_renaming_preserves_family_dimension_multiset(self):
        for spec in (lattice(8, lambda a, b: a & b, lambda a, b: a | b), symmetric_three()):
            rng = random.Random(782)
            new_to_old = list(range(spec["n"]))
            rng.shuffle(new_to_old)
            old_to_new = {old: new for new, old in enumerate(new_to_old)}
            renamed = {"n": spec["n"], "operations": [], "relations": []}
            for i, op in enumerate(spec["operations"]):
                renamed["operations"].append({"symbol": "renamed-"+str(i), "arity": op["arity"],
                    "table": [old_to_new[op["table"][sum(new_to_old[a]*spec["n"]**(op["arity"]-j-1)
                                                          for j, a in enumerate(args))]]
                              for args in product(range(spec["n"]), repeat=op["arity"])]})
            policy = dict(families=["boolean", "birkhoff", "chain", "affine", "permutation", "orthogonal"], max_perm_degree=6)
            left = discover(spec, **policy)
            right = discover(renamed, **policy)
            self.assertEqual(sorted((c["family"], c["dimension"]) for c in left["candidates"]),
                             sorted((c["family"], c["dimension"]) for c in right["candidates"]))


if __name__ == "__main__":
    unittest.main()
