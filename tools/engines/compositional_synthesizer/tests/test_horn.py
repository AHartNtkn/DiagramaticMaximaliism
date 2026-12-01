import copy
import json
import unittest

try:
    import horn
except ModuleNotFoundError:
    horn = None

from kernel import decode_term


def evaluate(term, assignment, table):
    if isinstance(term, str):
        return assignment[term]
    return table[evaluate(term[0], assignment, table)][evaluate(term[1], assignment, table)]


class HornTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(horn, "the complete Horn solver has not been implemented")

    def assertCounterexample(self, clause, pointed=False):
        result = horn.decide(clause, pointed)
        self.assertEqual(result["decision"], "invalid")
        table = decode_term(result["countercode"])["table"]
        n = len(table)
        self.assertTrue(all(sorted(row) == list(range(n)) for row in table))
        if pointed:
            self.assertTrue(all(table[a][a] == a for a in range(n)))
        for left, right in clause["premises"]:
            self.assertEqual(evaluate(left, result["assignment"], table),
                             evaluate(right, result["assignment"], table))
        left, right = clause["conclusion"]
        self.assertNotEqual(evaluate(left, result["assignment"], table),
                            evaluate(right, result["assignment"], table))
        self.assertTrue(horn.verify(clause, result))
        return result

    def test_row_cancellation_is_proved(self):
        clause = {"premises": [[["a", "b"], ["a", "c"]]], "conclusion": ["b", "c"]}
        for pointed in (False, True):
            result = horn.decide(clause, pointed)
            self.assertEqual(result["decision"], "valid")
            self.assertTrue(horn.verify(clause, result))

    def test_column_cancellation_gets_actual_counterexample(self):
        clause = {"premises": [[["a", "c"], ["b", "c"]]], "conclusion": ["a", "b"]}
        self.assertCounterexample(clause)
        self.assertCounterexample(clause, True)

    def test_associativity_is_not_inferred_from_matchings(self):
        clause = {"premises": [], "conclusion": [[["a", "b"], "c"], ["a", ["b", "c"]]]}
        self.assertCounterexample(clause)
        self.assertCounterexample(clause, True)

    def test_fixed_point_diagonal_changes_idempotence(self):
        clause = {"premises": [], "conclusion": [["a", "a"], "a"]}
        self.assertCounterexample(clause)
        result = horn.decide(clause, True)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_pointed_row_cancellation_uses_an_implicit_diagonal(self):
        clause = {"premises": [[["a", "b"], "a"]], "conclusion": ["b", "a"]}
        self.assertCounterexample(clause)
        result = horn.decide(clause, True)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_aliasing_creates_a_diagonal(self):
        clause = {"premises": [["a", "b"]], "conclusion": [["a", "b"], "a"]}
        result = horn.decide(clause, True)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_nested_functionality_follows_a_premise(self):
        clause = {"premises": [["a", "b"]],
                  "conclusion": [[["a", "c"], "d"], [["b", "c"], "d"]]}
        result = horn.decide(clause)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_idempotence_reduces_compound_terms(self):
        clause = {"premises": [],
                  "conclusion": [[["a", "a"], ["b", "b"]], ["a", "b"]]}
        self.assertCounterexample(clause)
        result = horn.decide(clause, True)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_empty_premises_do_not_merge_distinct_variables(self):
        clause = {"premises": [], "conclusion": ["a", "b"]}
        self.assertCounterexample(clause)
        self.assertCounterexample(clause, True)

    def test_reflexivity_needs_no_nontrivial_derivation(self):
        clause = {"premises": [], "conclusion": [["a", "b"], ["a", "b"]]}
        result = horn.decide(clause)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(horn.verify(clause, result))

    def test_certificate_is_json_serializable(self):
        clause = {"premises": [], "conclusion": [["a", "b"], ["b", "a"]]}
        result = json.loads(json.dumps(horn.decide(clause, True)))
        self.assertTrue(horn.verify(clause, result))

    def test_forged_proof_class_is_rejected(self):
        clause = {"premises": [[["a", "b"], ["a", "c"]]], "conclusion": ["b", "c"]}
        result = horn.decide(clause)
        forged = copy.deepcopy(result)
        forged["proof"]["classes"][0] = len(forged["proof"]["classes"]) + 1
        with self.assertRaises(ValueError):
            horn.verify(clause, forged)

    def test_forged_counterexample_assignment_is_rejected(self):
        clause = {"premises": [], "conclusion": ["a", "b"]}
        result = horn.decide(clause)
        result["assignment"]["b"] = result["assignment"]["a"]
        with self.assertRaises(ValueError):
            horn.verify(clause, result)

    def test_forged_counterexample_table_is_rejected(self):
        clause = {"premises": [], "conclusion": ["a", "b"]}
        result = horn.decide(clause)
        result["countercode"]["children"][0]["digits"][0] = 99
        with self.assertRaises(ValueError):
            horn.verify(clause, result)

    def test_malformed_clause_is_rejected(self):
        bad = [None, {}, {"premises": [], "conclusion": ["a"]},
               {"premises": [], "conclusion": [True, "a"]},
               {"premises": [], "conclusion": [["a", "b", "c"], "a"]},
               {"premises": ["a"], "conclusion": ["a", "b"]}]
        for clause in bad:
            with self.subTest(clause=clause), self.assertRaises(ValueError):
                horn.decide(clause)

    def test_cyclic_python_term_is_rejected(self):
        cyclic = ["a", None]
        cyclic[1] = cyclic
        with self.assertRaises(ValueError):
            horn.decide({"premises": [], "conclusion": [cyclic, "a"]})


if __name__ == "__main__":
    unittest.main()
