"""Compare the diagram with direct evaluation on named elements of native models."""
import itertools
import json
from pathlib import Path
import unittest

from check_proof import verify
from quotients import compile_brief
from specimen import read_native

EXAMPLES = Path(__file__).with_name("examples")


def example(name):
    return json.loads((EXAMPLES / f"{name}.json").read_text())


class ModelInferencesTest(unittest.TestCase):
    def test_equality_marks_on_all_small_fourth_root_permutations(self):
        source = example("rotation")
        report = compile_brief(source)
        self.assertTrue(verify(source, report)["verified"])
        phases_by_quotient = {w["id"]: set() for w in report["worlds"]}
        for n in range(1, 6):
            for p in itertools.permutations(range(n)):
                if any(p[p[p[p[x]]]] != x for x in range(n)):
                    continue
                for x in range(n):
                    fixture = {"algebra": {"size": n, "operations": {"step": {"arity": 1, "table": list(p)}}},
                               "valuation": {"x": x}}
                    reading = read_native(report, fixture)
                    values = dict(zip(("x", "once", "twice", "thrice"), (x, p[x], p[p[x]], p[p[p[x]]])))
                    self.assertEqual(reading["display_native_indices"], values)
                    self.assertEqual(reading["whole_algebra_certified"], len(set(values.values())) == n)
                    quotient = reading["certificate_world"]
                    phases_by_quotient[quotient].add(len(set(values.values())))
                    for rule in report["candidates"]:
                        self.assertEqual(quotient in rule["positive_worlds"],
                                         values[rule["display_left"]] == values[rule["display_right"]])
        self.assertEqual(sorted(map(sorted, phases_by_quotient.values())), [[1], [2], [4]])

    def test_changing_class_licenses_a_new_reading(self):
        source = example("rotation")
        initial = compile_brief(source)
        source["generators"][0].update(size=2, operations={"step": {"arity": 1, "table": [1, 0]}})
        new = compile_brief(source)
        self.assertTrue(verify(source, new)["verified"])
        before, after = (next(r for r in report["candidates"] if r["id"] == "eq:x:twice")
                         for report in [initial, new])
        self.assertEqual((before["status"], after["status"]), ("conditional", "forced"))
        self.assertEqual((before["decision_tree"]["depth"], after["decision_tree"]["depth"]), (1, 0))
        with self.assertRaises(ValueError):
            read_native(new, example("position"))

    def test_ambient_atomhood_is_invisible_to_generated_terms(self):
        def embed(x):
            return (3 if x & 1 else 0) | ((x & 6) << 1)
        for x, y in itertools.product(range(8), repeat=2):
            self.assertEqual(embed(x & y), embed(x) & embed(y))
            self.assertEqual(embed(x | y), embed(x) | embed(y))
            self.assertEqual(x == y, embed(x) == embed(y))
        self.assertEqual((embed(0), embed(7)), (0, 15))
        self.assertTrue(all(i & 1 != i for i in range(2, 8)))
        self.assertEqual(1 & embed(1), 1)
        self.assertTrue(0 < 1 < embed(1))
