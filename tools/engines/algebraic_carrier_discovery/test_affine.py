"""Mathematical tests for the exact matrix-affine envelope and checker."""

import copy
import importlib.util
import random
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def load_module(name):
    path = ROOT / (name + ".py")
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_spec(n, operations, equations=(), relations=()):
    return {
        "schema": "q105.spec/1",
        "elements": ["opaque-" + str(i) for i in range(n)],
        "operations": operations,
        "relations": list(relations),
        "equations": list(equations),
    }


def vector_group(p, rank):
    n = p ** rank
    vectors = []
    for a in range(n):
        digits = []
        for _ in range(rank):
            digits.append(a % p)
            a //= p
        vectors.append(tuple(digits))
    index = {v: i for i, v in enumerate(vectors)}
    plus = [index[tuple((x + y) % p for x, y in zip(a, b))]
            for a in vectors for b in vectors]
    minus = [index[tuple(-x % p for x in a)] for a in vectors]
    x, y, z = ["v", 0], ["v", 1], ["v", 2]
    equations = [
        {"variables": 3,
         "left": ["op", "s", ["op", "s", x, y], z],
         "right": ["op", "s", x, ["op", "s", y, z]]},
        {"variables": 1, "left": ["op", "s", x, ["op", "o"]],
         "right": x},
        {"variables": 1, "left": ["op", "s", x, ["op", "j", x]],
         "right": ["op", "o"]},
    ]
    return make_spec(n, [
        {"symbol": "s", "arity": 2, "table": plus},
        {"symbol": "j", "arity": 1, "table": minus},
        {"symbol": "o", "arity": 0, "table": [0]},
    ], equations)


def by_domain(report):
    return {record["domain"].get("p", "Q"): record
            for record in report["summary"]["affine_quotients"]}


class AffineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = load_module("affine")
        cls.checker = load_module("verify_affine")

    def setUp(self):
        self.assertIsNotNone(self.engine, "affine.py must implement discovery")
        self.assertIsNotNone(self.checker, "verify_affine.py must implement verification")

    def checked(self, spec):
        report = self.engine.discover(spec)
        self.assertTrue(self.checker.verify(spec, report))
        return report

    def test_prime_vector_group_detects_characteristic_and_dimension(self):
        report = self.checked(vector_group(3, 2))
        records = by_domain(report)
        self.assertEqual({p: r["dimension"] for p, r in records.items()},
                         {"Q": 0, 2: 0, 3: 2, 5: 0, 7: 0})
        candidates = [c for c in report["candidates"]
                      if c["domain"] == {"kind": "Fp", "p": 3}]
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]["dimension"], 2)
        self.assertEqual(candidates[0]["absorbed"], [0, 1, 2])

    def test_scalar_projection_separates_nine_states_in_one_rational_coordinate(self):
        n = 9
        spec = make_spec(n, [
            {"symbol": "f", "arity": 2,
             "table": [a for a in range(n) for _ in range(n)]},
        ], [{"variables": 2,
             "left": ["op", "f", ["v", 0], ["v", 1]],
             "right": ["v", 0]}],
            [{"symbol": "r", "arity": 2,
              "table": [int(a == b) for a in range(n) for b in range(n)]}])
        report = self.checked(spec)
        rational = next(c for c in report["candidates"] if c["domain"]["kind"] == "Q")
        self.assertEqual(by_domain(report)["Q"]["dimension"], 8)
        self.assertEqual(rational["dimension"], 1)
        self.assertEqual(rational["proof"]["minimal_dimension"], 1)
        self.assertEqual(len({tuple(row[0]) for row in rational["coordinates"]}), n)

    def test_free_scalar_finite_quotient_attains_the_cardinality_lower_bound(self):
        spec = make_spec(9, [{"symbol": "f", "arity": 2,
                             "table": [a for a in range(9) for _ in range(9)]}])
        report = self.checked(spec)
        dimensions = {c["domain"].get("p", "Q"): c["dimension"]
                      for c in report["candidates"]}
        self.assertEqual(dimensions, {"Q": 1, 2: 4, 3: 2, 5: 2, 7: 2})
        self.assertTrue(all(c["proof"].get("minimal_dimension") == c["dimension"]
                            for c in report["candidates"]))

    def test_nonscalar_admission_is_invariant_under_base_point_reindexing(self):
        first = make_spec(4, [{"symbol": "f", "arity": 1, "table": [0, 2, 3, 1]}])
        second = make_spec(4, [{"symbol": "g", "arity": 1, "table": [2, 1, 3, 0]}])
        reports = [self.checked(spec) for spec in (first, second)]
        self.assertEqual([report["candidates"] for report in reports], [[], []])
        self.assertTrue(all(r["dimension"] == 3 and r["faithful"]
                            for report in reports for r in by_domain(report).values()))
        self.assertTrue(all(note["kind"] == "unsupported_basis_optimization"
                            for report in reports for note in report["notes"]))

    def test_rational_offsets_are_exact_geometric_constants_without_small_integer_bound(self):
        spec = make_spec(4, [{"symbol": "c" + str(i), "arity": 0, "table": [i]}
                            for i in range(4)])
        report = self.checked(spec)
        rational = next(c for c in report["candidates"] if c["domain"]["kind"] == "Q")
        self.assertEqual(rational["dimension"], 1)
        self.assertTrue(any(abs(op["offset"][0][0]) > 2 for op in rational["operations"]))

    def test_dihedral_eight_has_partial_not_full_universal_collapse(self):
        spec = make_spec(8, [{"symbol": "q", "arity": 2,
                            "table": [(2*b-a) % 8 for a in range(8) for b in range(8)]}])
        report = self.checked(spec)
        records = by_domain(report)
        self.assertEqual(records["Q"]["dimension"], 1)
        self.assertEqual(records["Q"]["collisions"], [[0, 2, 4, 6], [1, 3, 5, 7]])
        self.assertEqual(records[2]["dimension"], 2)
        self.assertEqual(records[2]["collisions"], [[0, 4], [1, 5], [2, 6], [3, 7]])
        self.assertEqual(report["candidates"], [])
        self.assertEqual(len(report["obstructions"]), 5)

    def test_invariant_closure_propagates_binary_defect_through_unary_operation(self):
        spec = make_spec(3, [
            {"symbol": "b", "arity": 2, "table": [0, 0, 0, 0, 1, 0, 0, 0, 0]},
            {"symbol": "u", "arity": 1, "table": [0, 2, 2]},
        ])
        report = self.checked(spec)
        self.assertTrue(all(r["dimension"] == 0 for r in by_domain(report).values()))

    def test_unknown_relation_is_unsupported_not_algebraic_impossibility(self):
        n = 4
        spec = make_spec(n, [], relations=[
            {"symbol": "r", "arity": 2,
             "table": [int(a < b) for a in range(n) for b in range(n)]},
        ])
        report = self.checked(spec)
        self.assertTrue(all(r["faithful"] for r in by_domain(report).values()))
        self.assertEqual(report["candidates"], [])
        self.assertEqual(report["obstructions"], [])
        self.assertTrue(report["notes"])

    def test_two_point_characteristic_two_candidate_uses_one_port(self):
        report = self.checked(vector_group(2, 1))
        candidate = next(c for c in report["candidates"] if c["domain"].get("p") == 2)
        self.assertEqual(candidate["dimension"], 1)

    def test_opaque_element_operation_reindexing_preserves_invariants(self):
        original = vector_group(3, 2)
        n = len(original["elements"])
        new_to_old = list(range(n))
        random.Random(105).shuffle(new_to_old)
        old_to_new = {a: i for i, a in enumerate(new_to_old)}
        renamed = copy.deepcopy(original)
        renamed["elements"] = ["unrelated-" + str(i * 47) for i in range(n)]
        names = {"s": "zz17", "j": "xx31", "o": "ww73"}
        for op in renamed["operations"]:
            old_table = op["table"]
            op["symbol"] = names[op["symbol"]]
            if op["arity"] == 0:
                op["table"] = [old_to_new[old_table[0]]]
            elif op["arity"] == 1:
                op["table"] = [old_to_new[old_table[a]] for a in new_to_old]
            else:
                op["table"] = [old_to_new[old_table[a*n+b]]
                               for a in new_to_old for b in new_to_old]
        def rename_term(term):
            if term[0] == "v":
                return term
            return ["op", names[term[1]]] + [rename_term(t) for t in term[2:]]
        for eq in renamed["equations"]:
            eq["left"] = rename_term(eq["left"])
            eq["right"] = rename_term(eq["right"])
        renamed["operations"].reverse()
        a, b = by_domain(self.checked(original)), by_domain(self.checked(renamed))
        self.assertEqual({p: (r["dimension"], r["faithful"]) for p, r in a.items()},
                         {p: (r["dimension"], r["faithful"]) for p, r in b.items()})

    def test_checker_rejects_a_larger_than_least_kernel(self):
        spec = make_spec(3, [])
        report = self.engine.discover(spec)
        r = report["summary"]["affine_quotients"][0]
        r["kernel_basis"] = [[[1, 1], [0, 1]], [[0, 1], [1, 1]]]
        r["dimension"] = 0
        r["coordinates"] = [[], [], []]
        r["collisions"] = [[0, 1, 2]]
        r["faithful"] = False
        with self.assertRaises(ValueError):
            self.checker.verify(spec, report)

    def test_checker_requires_the_supported_family_for_every_mathematical_entry(self):
        spec = vector_group(3, 1)
        original = self.engine.discover(spec)
        self.assertTrue(original["candidates"])
        self.assertTrue(original["obstructions"])
        for category in ("candidates", "obstructions"):
            with self.subTest(category=category):
                report = copy.deepcopy(original)
                report[category][0]["family"] = "unsupported_affine_family"
                with self.assertRaises(ValueError):
                    self.checker.verify(spec, report)

    def test_checker_rejects_an_absorbed_equation_that_fails_as_an_affine_identity(self):
        spec = vector_group(3, 1)
        report = self.engine.discover(spec)
        spec["equations"].append({"variables": 1,
                                  "left": ["op", "j", ["v", 0]],
                                  "right": ["v", 0]})
        for candidate in report["candidates"]:
            candidate["absorbed"].append(3)
        with self.assertRaises(ValueError):
            self.checker.verify(spec, report)

    def test_false_and_true_relations_are_evaluated_on_every_source_tuple(self):
        spec = vector_group(3, 1)
        spec["relations"] = [
            {"symbol": "a", "arity": 1, "table": [0, 0, 0]},
            {"symbol": "b", "arity": 3, "table": [1] * 27},
        ]
        report = self.checked(spec)
        candidate = next(c for c in report["candidates"] if c["domain"].get("p") == 3)
        self.assertEqual([r["kind"] for r in candidate["relations"]], ["false", "true"])


if __name__ == "__main__":
    unittest.main()
