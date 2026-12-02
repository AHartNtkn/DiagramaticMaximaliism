"""Exact finite-incidence countermodel probes; generators are fixture code."""
from copy import deepcopy
from itertools import combinations
import random
import unittest

try:
    import incidence_models as im
except ModuleNotFoundError:
    im = None


def make_nearfield_plane():
    """Order-nine projective plane, with the complete incidence table returned."""
    def add(x, y):
        return (x % 3 + y % 3) % 3 + 3 * ((x // 3 + y // 3) % 3)

    def multiply(x, y):
        a, b, c, d = x % 3, x // 3, y % 3, y // 3
        return (a * c + 2 * b * d) % 3 + 3 * ((a * d + b * c) % 3)

    def near_multiply(x, y):
        if y in {0, 1, 2, 3, 6}:
            return multiply(x, y)
        return multiply(multiply(multiply(x, x), x), y)

    lines = [
        [9 * x + add(near_multiply(x, m), b) for x in range(9)] + [81 + m]
        for m in range(9) for b in range(9)
    ]
    lines += [[9 * a + y for y in range(9)] + [90] for a in range(9)]
    lines += [list(range(81, 91))]
    return {
        "sorts": {"point": list(range(91)), "line": list(range(91))},
        "relations": {
            "I": {
                "sorts": ["point", "line"],
                "tuples": [[p, l] for l, points in enumerate(lines) for p in points],
            }
        },
    }


def make_desargues_countermodel_spec():
    def col(a, b, c):
        return ["exists", "l", "line", ["and", ["incidence", a, "l"],
                ["incidence", b, "l"], ["incidence", c, "l"]]]

    def different(*names):
        return [["not", ["eq", a, b]] for a, b in combinations(names, 2)]

    def meet(point, a, b, aa, bb):
        return ["and", col(point, a, b), col(point, aa, bb),
                ["not", col(a, b, aa)], ["not", col(a, b, bb)]]

    names = ["O", "A", "B", "C", "Ap", "Bp", "Cp", "P", "Q", "R"]
    return {
        "mode": "incidence_countermodel",
        "geometry": {"point_sort": "point", "line_sort": "line", "incidence_relation": "I"},
        "variables": {name: "point" for name in names},
        "premises": ["and", *different("O", "A", "B", "C", "Ap", "Bp", "Cp"),
                     ["not", col("A", "B", "C")], ["not", col("Ap", "Bp", "Cp")],
                     col("O", "A", "Ap"), col("O", "B", "Bp"), col("O", "C", "Cp"),
                     meet("P", "A", "B", "Ap", "Bp"),
                     meet("Q", "A", "C", "Ap", "Cp"),
                     meet("R", "B", "C", "Bp", "Cp"), *different("P", "Q", "R")],
        "conclusion": col("P", "Q", "R"),
    }


def countermodel_assignment():
    return {"O": 0, "A": 61, "B": 19, "C": 24, "Ap": 17, "Bp": 76,
            "Cp": 41, "P": 27, "Q": 30, "R": 20}


class IncidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model = make_nearfield_plane()
        cls.spec = make_desargues_countermodel_spec()
        cls.assignment = countermodel_assignment()

    def require_api(self):
        self.assertIsNotNone(im, "incidence_models implementation is required")

    def test_complete_countermodel(self):
        self.require_api()
        result = im.verify_countermodel(self.spec, self.model, self.assignment)
        self.assertTrue(result["valid"])
        self.assertEqual(result["point_count"], 91)
        self.assertEqual(result["line_count"], 91)
        self.assertEqual(result["point_pairs_checked"], 4095)
        self.assertEqual(result["line_pairs_checked"], 4095)
        self.assertTrue(result["premises"])
        self.assertFalse(result["conclusion"])
        self.assertEqual(len(result["quadrangle"]), 4)

    def test_incidence_axiom_failure(self):
        self.require_api()
        model = deepcopy(self.model)
        model["relations"]["I"]["tuples"].pop()
        with self.assertRaises(im.InvalidCertificate):
            im.verify_countermodel(self.spec, model, self.assignment)

    def test_true_conclusion_is_not_countermodel(self):
        self.require_api()
        spec = deepcopy(self.spec)
        spec["conclusion"] = ["eq", "O", "O"]
        with self.assertRaises(im.InvalidCertificate):
            im.verify_countermodel(spec, self.model, self.assignment)

    def test_false_premises_are_not_countermodel(self):
        self.require_api()
        assignment = dict(self.assignment, P=0)
        with self.assertRaises(im.InvalidCertificate):
            im.verify_countermodel(self.spec, self.model, assignment)

    def test_all_formula_operators_and_quantified_axiom(self):
        self.require_api()
        spec = deepcopy(self.spec)
        spec["axioms"] = [["forall", "p", "point", ["exists", "l", "line", ["rel", "I", "p", "l"]]]]
        spec["premises"] = ["and", spec["premises"],
            ["or", ["false"], ["eq", "O", ["const", "point", 0]]],
            ["implies", ["false"], ["true"]], ["not", ["false"]]]
        self.assertTrue(im.verify_countermodel(spec, self.model, self.assignment)["valid"])

    def test_type_checks_unreached_branch(self):
        self.require_api()
        spec = deepcopy(self.spec)
        spec["premises"] = ["or", ["true"], ["incidence", "A", "B"]]
        with self.assertRaises(im.InvalidCertificate):
            im.verify_countermodel(spec, self.model, self.assignment)

    def test_missing_and_extra_assignments_rejected(self):
        self.require_api()
        for assignment in ({k: v for k, v in self.assignment.items() if k != "O"},
                           dict(self.assignment, extra=0)):
            with self.assertRaises(im.InvalidCertificate):
                im.verify_countermodel(self.spec, self.model, assignment)

    def test_label_bijection_invariance(self):
        self.require_api()
        rng = random.Random(107)
        for _ in range(4):
            point_permutation = list(range(91))
            line_permutation = list(range(91))
            rng.shuffle(point_permutation)
            rng.shuffle(line_permutation)
            model = deepcopy(self.model)
            model["relations"]["I"]["tuples"] = [[point_permutation[p], line_permutation[l]]
                    for p, l in self.model["relations"]["I"]["tuples"]]
            assignment = {k: point_permutation[v] for k, v in self.assignment.items()}
            self.assertTrue(im.verify_countermodel(self.spec, model, assignment)["valid"])

    def test_generic_many_sorted_formula(self):
        self.require_api()
        model = {"sorts": {"s": ["u", "v"]}, "relations": {
            "R": {"sorts": ["s", "s"], "tuples": [["u", "v"], ["v", "u"]]}}}
        formula = ["forall", "x", "s", ["exists", "y", "s",
            ["and", ["not", ["eq", "x", "y"]], ["rel", "R", "x", "y"]]]]
        self.assertTrue(im.evaluate_formula(formula, model, {}, {}))

    def test_boolean_and_float_ids_rejected(self):
        self.require_api()
        for invalid in (True, 0.0):
            model = {"sorts": {"s": [invalid]}, "relations": {}}
            with self.assertRaises(im.InvalidCertificate):
                im.evaluate_formula(["true"], model, {}, {})


if __name__ == "__main__":
    unittest.main()
