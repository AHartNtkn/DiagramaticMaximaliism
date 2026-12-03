"""Structural discovery and independently checked optimality at the public boundaries."""
from itertools import combinations, product
from pathlib import Path
from random import Random
import unittest

from check import exhaustive_optima, verify
from display_json import read
from synthesize import minimum_covers, synthesize

EXAMPLES = Path(__file__).with_name("examples")


class CoverTests(unittest.TestCase):
    def test_weighted_optima_match_direct_selection(self):
        rng = Random(120)
        for _ in range(250):
            n = rng.randrange(6)
            masks = [rng.randrange(1 << n) for _ in range(rng.randrange(9))]
            prices = [rng.randrange(1, 11) for _ in masks]
            covers = [{b for b in range(n) if mask >> b & 1} for mask in masks]
            for exact in (False, True):
                families = []
                for k in range(len(masks) + 1):
                    for family in combinations(range(len(masks)), k):
                        counts = [sum(b in covers[i] for i in family) for b in range(n)]
                        if all(x == 1 if exact else x >= 1 for x in counts):
                            families.append(family)
                expected = []
                for costs in ([1] * len(masks), prices):
                    values = {f: sum(costs[i] for i in f) for f in families}
                    best = min(values.values(), default=None)
                    winners = {f for f, v in values.items() if v == best}
                    expected.append((best, winners))
                    self.assertEqual(minimum_covers(masks, costs, n, exact),
                                     {"value": best, "families": [list(f) for f in sorted(winners)]})
                self.assertEqual(exhaustive_optima(covers, set(range(n)), prices, exact), tuple(expected))

    def test_indispensable_candidates(self):
        n = 550
        masks = [1 << i for i in range(n)]
        expected = {"value": n, "families": [list(range(n))]}
        self.assertEqual(minimum_covers(masks, [1] * n, n, True), expected)
        covers = [{i} for i in range(n)]
        checked = exhaustive_optima(covers, set(range(n)), [1] * n, True)
        self.assertEqual(checked[0], (n, {tuple(range(n))}))

    def test_bad_cover_coordinates(self):
        for args in (([2], [1], 1), ([-1], [1], 1), ([1], [0], 1), ([1], [True], 1)):
            with self.assertRaises(ValueError):
                minimum_covers(*args)


class StructuralTests(unittest.TestCase):
    def checked(self, spec):
        result = synthesize(spec)
        self.assertTrue(verify(spec, result)["verified"])
        return result

    def test_name_is_an_identifier(self):
        graph = {"signature": "symmetric_irreflexive_relation", "name": "table_6",
                 "states": ["a", "b"], "matrix": [[0, 1], [1, 0]]}
        result = self.checked(graph)
        self.assertEqual(result["minimum_data_cells"], {"value": 3, "families": [[0]]})
        with self.assertRaises(ValueError):
            verify(dict(graph, name="renamed"), result)

    def test_degenerate_arities_and_empty_obligations(self):
        for sorts, rows, optimum in (([], [], 0), ([], [[]], 1), ([[]], [], 0)):
            result = self.checked({"name": "finite", "signature": "finite_relation",
                                   "sorts": sorts, "true_tuples": rows})
            self.assertEqual(result["minimum_data_cells"]["value"], optimum)
            if optimum == 0:
                self.assertEqual(result["minimum_records"]["families"], [[]])
        for spec in [
            {"name": "g", "signature": "symmetric_irreflexive_relation", "states": [], "matrix": []},
            {"name": "p", "signature": "partial_unary_operations", "states": [], "commands": ["u"], "delta": []},
        ]:
            self.assertEqual(self.checked(spec)["minimum_records"], {"value": 0, "families": [[]]})

    def test_ties_are_preserved_on_a_fixed_source(self):
        spec = read(EXAMPLES / "six-states.json")
        result = self.checked(spec)
        self.assertEqual(result["minimum_records"]["value"], 4)
        self.assertEqual(len(result["minimum_records"]["families"]), 2)
        result["minimum_records"]["families"].pop()
        with self.assertRaises(ValueError):
            verify(spec, result)

    def test_no_design_differs_from_empty_design(self):
        cycle = read(EXAMPLES / "cycle.json")
        blocked = self.checked(cycle)
        self.assertEqual(blocked["minimum_records"], {"value": None, "families": []})
        self.assertEqual(len(blocked["uncovered"]), 3)
        legal_only = self.checked(dict(cycle, identify_state=False))
        self.assertEqual(legal_only["minimum_records"], {"value": 0, "families": [[]]})
        self.assertEqual(legal_only["uncovered"], [])

    def test_every_two_state_one_command_table(self):
        for targets in product((None, 0, 1), repeat=2):
            for alphabet, identify in product(("pure", "all_boolean"), (False, True)):
                with self.subTest(targets=targets, alphabet=alphabet, identify=identify):
                    spec = {"name": "finite", "signature": "partial_unary_operations", "states": ["a", "b"],
                            "commands": ["u"], "delta": [[x] for x in targets],
                            "alphabet": alphabet, "identify_state": identify}
                    result = self.checked(spec)
                    # An unblocked partial map must return the encoded target at every source.
                    for field in ("minimum_records", "minimum_data_cells"):
                        for ids in result[field]["families"]:
                            records = [result["candidates"][i] for i in ids]
                            code = [tuple(r["bits"][i] for r in records) for i in range(2)]
                            self.assertTrue(not identify or code[0] != code[1])
                            for start in range(2):
                                after = tuple(r["effects"][0][v] for r, v in zip(records, code[start]))
                                if targets[start] is None:
                                    self.assertIn(None, after)
                                else:
                                    self.assertEqual(after, code[targets[start]])

    def test_type_sensitive_fields_in_certificates(self):
        cycle = read(EXAMPLES / "cycle.json")
        for field in ("obligations", "uncovered"):
            altered = synthesize(cycle)
            altered[field][0][1] = False
            with self.assertRaises(ValueError):
                verify(cycle, altered)
        spec = {"name": "r", "signature": "finite_relation", "sorts": [["a"]], "true_tuples": [[0]]}
        for path in (("obligations", 0, 0), ("source", "true_tuples", 0, 0), ("candidates", 0, "supports", 0, 0),
                     ("minimum_records", "families", 0, 0)):
            result = synthesize(spec)
            child = result
            for key in path[:-1]:
                child = child[key]
            child[path[-1]] = False
            with self.assertRaises(ValueError):
                verify(spec, result)

    def test_invalid_sources(self):
        spec = read(EXAMPLES / "cycle.json")
        bad = [{"alphabet": "typo"}, {"identify_state": "false"}, {"initial": False},
               {"delta": [[False], [2], [0]]}, {"states": ["a", "a", "b"]}, {"misspelt": True}]
        for change in bad:
            with self.assertRaises(ValueError):
                synthesize(dict(spec, **change))
        relation = {"name": "r", "signature": "finite_relation", "sorts": [["x"]], "true_tuples": [[0]]}
        for rows in ([[0], [0]], [[True]], [[1]], [[]]):
            with self.assertRaises(ValueError):
                synthesize(dict(relation, true_tuples=rows))


if __name__ == "__main__":
    unittest.main()
