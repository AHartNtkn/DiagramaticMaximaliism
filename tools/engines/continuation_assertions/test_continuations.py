from itertools import combinations, product
from pathlib import Path
import sys
import unittest

from workbench import build, check, load_source, trace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "selection_identities"))
from contextual import FiniteAlgebra, Operation, derive as bookmark


class ContinuationTests(unittest.TestCase):
    def test_two_engines_and_direct_words(self):
        # Rotations plus a reset, varied over every terminal marking on a four-dial.
        for bits in product("01", repeat=4):
            states = list("abcd")
            spec = {"kind": "table", "states": states, "actions": ["turn", "stop"],
                    "transitions": [[states[(i+1) % 4], "a"] for i in range(4)],
                    "observations": list(bits)}
            model, _, _ = load_source(spec)
            result = build(spec)
            check(spec, result)
            classes = result["reading"]["class_of"]
            sorts = {"state": states, "mark": sorted(set(bits))}
            operations = [Operation(action, ("state",), "state",
                                    {(s,): states[model.transition[i][a]] for i,s in enumerate(states)})
                          for a,action in enumerate(spec["actions"])]
            operations.append(Operation("look", ("state",), "mark", {(s,):bits[i] for i,s in enumerate(states)}))
            identity = bookmark(FiniteAlgebra(sorts, operations, ["mark"]))
            obtained = {frozenset(states[i] for i in part) for part in result["reading"]["classes"]}
            self.assertEqual(obtained, set(map(frozenset, identity.classes("state"))))
            for i,j in combinations(range(4), 2):
                self.assertEqual(classes[i] == classes[j], all(bits[(i+k)%4] == bits[(j+k)%4] for k in range(4)))

    def test_exact_reading_cannot_name_a_source_path(self):
        source = {"kind":"forest", "vertices":4, "preserve_degrees":True, "insertion":"distinct"}
        first = [[1,2],[2,3],[3,4]]
        other = [[1,3],[2,3],[2,4]]
        report = build(source)
        names, classes = report["native"]["states"], report["reading"]["class_of"]
        self.assertEqual(classes[names.index(first)], classes[names.index(other)])
        # Each native tree has its own unique old path from 1 to 4.
        self.assertEqual(set(map(tuple,first)) & set(map(tuple,other)), {(2,3)})
        for start in [first, other]:
            self.assertEqual(trace(report,start,["1-4"])["new_observation"], ["failed"])
        source["insertion"] = "idempotent"
        updated = build(source)
        self.assertNotEqual(trace(updated,first,["1-2"])["new_observation"],
                            trace(updated,other,["1-2"])["new_observation"])

    def test_word_or_histogram(self):
        source = {"kind":"words","alphabet":"ab","bound":3,"removal":"head"}
        report = build(source)
        evidence = trace(report,"aba",["a","b"])
        self.assertEqual(evidence["path"],["aba","ba","a"])
        self.assertEqual(len(evidence["old_possible_observations"]), 2)
        source["removal"] = "first-matching"
        updated = build(source)
        self.assertEqual(len(trace(updated,"aba",["a","b"])["old_possible_observations"]),1)
        self.assertEqual(updated["checks"]["proper_refinements"], 0)
