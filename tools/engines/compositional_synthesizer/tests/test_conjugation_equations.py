import copy
import unittest

try:
    import conjugation_equations as equations
except ModuleNotFoundError:
    equations = None

from kernel import decode_term


def evaluate(term, assignment, table):
    if isinstance(term, str):
        return assignment[term]
    return table[evaluate(term[0], assignment, table)][evaluate(term[1], assignment, table)]


class ConjugationEquationTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(equations, "the complete conjugation-equation solver is missing")

    def assertRefuted(self, equation):
        result = equations.decide(equation)
        self.assertEqual(result["decision"], "invalid")
        table = decode_term(result["countercode"])["table"]
        self.assertNotEqual(evaluate(equation[0], result["assignment"], table),
                            evaluate(equation[1], result["assignment"], table))
        self.assertTrue(equations.verify(equation, result))
        return result

    def test_idempotence_has_a_free_group_proof(self):
        equation = [["a", "a"], "a"]
        result = equations.decide(equation)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(equations.verify(equation, result))

    def test_left_self_distributivity_has_a_free_group_proof(self):
        equation = [["a", ["b", "c"]], [["a", "b"], ["a", "c"]]]
        result = equations.decide(equation)
        self.assertEqual(result["decision"], "valid")
        self.assertTrue(equations.verify(equation, result))

    def test_right_self_distributivity_is_refuted(self):
        self.assertRefuted([[["a", "b"], "c"], [["a", "c"], ["b", "c"]]])

    def test_associativity_is_refuted(self):
        self.assertRefuted([[["a", "b"], "c"], ["a", ["b", "c"]]])

    def test_commutativity_is_refuted(self):
        self.assertRefuted([["a", "b"], ["b", "a"]])

    def test_distinct_variables_are_not_identified(self):
        self.assertRefuted(["a", "b"])

    def test_path_permutations_separate_an_arbitrary_reduced_word(self):
        word = [("a", 1), ("b", -1), ("a", -1), ("b", 1), ("a", 1)]
        maps = equations.path_generators(word, ["a", "b"])
        point = 0
        for variable, sign in reversed(word):
            permutation = maps[variable]
            point = permutation[point] if sign == 1 else permutation.index(point)
        self.assertEqual(point, 5)

    def test_resource_failure_is_not_a_mathematical_verdict(self):
        with self.assertRaises(equations.ResourceLimitError):
            equations.decide(["a", "b"], limit=1)

    def test_forged_proof_word_is_rejected(self):
        equation = [["a", "a"], "a"]
        result = equations.decide(equation)
        result["proof"]["left_word"] = []
        with self.assertRaises(ValueError):
            equations.verify(equation, result)

    def test_forged_assignment_is_rejected(self):
        equation = ["a", "b"]
        result = self.assertRefuted(equation)
        forged = copy.deepcopy(result)
        forged["assignment"]["b"] = forged["assignment"]["a"]
        with self.assertRaises(ValueError):
            equations.verify(equation, forged)

    def test_malformed_equation_is_rejected(self):
        for equation in (None, [], ["a"], [True, "a"], [["a", "b", "c"], "a"]):
            with self.subTest(equation=equation), self.assertRaises(ValueError):
                equations.decide(equation)


if __name__ == "__main__":
    unittest.main()
