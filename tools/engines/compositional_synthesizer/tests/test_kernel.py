import unittest

from kernel import decode_term, synthesize_terms, operation_laws, term_profile


class KernelTests(unittest.TestCase):
    def test_matching_family(self):
        term = {"op": "family", "children": [
            {"op": "matching", "digits": [0, 0]},
            {"op": "matching", "digits": [1, 0]},
        ]}
        value = decode_term(term)
        self.assertEqual(value["table"], [[0, 1], [1, 0]])
        self.assertIn("row_bijective", term_profile(term)["A"])
        self.assertNotIn("associative", term_profile(term)["A"])

    def test_fixed_matching_composition(self):
        term = {"op": "family", "children": [
            {"op": "fix", "point": 0, "child": {"op": "matching", "digits": [0]}},
            {"op": "fix", "point": 1, "child": {"op": "matching", "digits": [0]}},
        ]}
        self.assertEqual(decode_term(term)["table"], [[0, 1], [0, 1]])
        self.assertIn("idempotent", term_profile(term)["A"])
        self.assertNotIn("column_bijective", term_profile(term)["A"])

    def test_pullback_rejects_extra_selector(self):
        q = {"op": "quiver", "vertices": 2, "source": [0, 1], "target": [0, 1]}
        term = {"op": "choose", "child": {"op": "pullback", "child": q}, "digits": [0, 0, 0]}
        with self.assertRaises(ValueError):
            decode_term(term)

    def test_partial_composition(self):
        q = {"op": "quiver", "vertices": 2, "source": [0, 1], "target": [0, 1]}
        term = {"op": "choose", "child": {"op": "pullback", "child": q}, "digits": [0, 0]}
        self.assertEqual(decode_term(term)["table"], [[0, None], [None, 1]])
        self.assertIn("composable_domain", term_profile(term)["A"])

    def test_function_closure(self):
        term = {"op": "closure", "child": {"op": "functions", "sizes": [1, 2], "generators": [
            {"source": 0, "target": 1, "values": [0]},
            {"source": 1, "target": 0, "values": [0, 0]},
        ]}}
        value = decode_term(term)
        self.assertEqual(len(value["arrows"]), 5)
        self.assertIn("associative", term_profile(term)["A"])
        self.assertIn("identities", term_profile(term)["A"])

    def test_distinguish_left_right(self):
        rack = [[0, 3, 1, 2], [0, 2, 3, 1], [0, 2, 3, 1], [0, 2, 3, 1]]
        laws = operation_laws(rack)
        self.assertTrue(laws["left_self_distributive"])
        self.assertTrue(laws["row_bijective"])
        self.assertFalse(laws["idempotent"])
        self.assertFalse(laws["column_bijective"])


if __name__ == "__main__":
    unittest.main()
