from copy import deepcopy
from itertools import product
from pathlib import Path
import unittest

import gates
import guide
import proof


def tables(values, zero, one, add, mul):
    return {"elements": [str(v) for v in values], "zero": values.index(zero), "one": values.index(one),
            "add": [[values.index(add(a, b)) for b in values] for a in values],
            "mul": [[values.index(mul(a, b)) for b in values] for a in values]}


def direct_values(calculus, diagram, values):
    r = calculus.semiring
    data = {(-1, i): x for i, x in enumerate(values)}
    inputs = {(t, j): (s, i) for s, i, t, j in diagram.edges}
    for i, node in enumerate(diagram.nodes):
        matrix = calculus.gate_named(node).matrix
        for j, row in enumerate(matrix.rows):
            x = r.zero
            for k, weight in enumerate(row):
                x = r.add[x][r.mul[weight][data[inputs[i, k]]]]
            data[i, j] = x
    return tuple(data[inputs[len(diagram.nodes), j]] for j in range(diagram.n))


class MatrixCalculus(unittest.TestCase):
    def setUp(self):
        self.example = guide.read(Path(__file__).parent / "examples/two-routes.json")

    def check_result(self, spec):
        result = guide.analyze(spec)
        guide.analyze(spec, result)
        return result

    def test_model_changes_local_rule_and_context_can_hide_failure(self):
        result = self.check_result(self.example)
        self.assertFalse(result["judgment"]["equal"])
        self.assertEqual(result["judgment"]["distinguishing_input"]["unit_input_at"], 0)
        context = {"m": 1, "n": 1, "nodes": ["$hole", "g_1_1_0"],
                   "edges": [[-1, 0, 0, 0], [0, 0, 1, 0], [1, 0, 2, 0]]}
        result = self.check_result(dict(self.example, context=context))
        self.assertFalse(result["patch_judgment"]["equal"])
        self.assertTrue(result["judgment"]["equal"])
        self.example["tables"]["add"][1][1] = 1
        result = self.check_result(dict(self.example, context=context))
        self.assertTrue(result["patch_judgment"]["one_bounded_rule"])

    def test_parallel_through_wires_and_nontrivial_context(self):
        c = gates.compile_tables(self.example["tables"])
        inner = gates.permutation([1, 0])
        context = gates.Graph(3, 3, ("$hole",), ((-1, 0, 0, 0), (-1, 2, 0, 1),
                              (0, 0, 1, 0), (-1, 1, 1, 2), (0, 1, 1, 1)))
        combined = gates.splice(c, context, inner)
        self.assertEqual(combined, gates.permutation([1, 2, 0]))
        invalid = gates.Graph(1, 1, ("$hole",), ((0, 0, 0, 0), (-1, 0, 1, 0)))
        with self.assertRaises(ValueError):
            gates.splice(c, invalid, gates.identity(1))

    def test_independent_non_field_model_and_renamed_coordinates(self):
        # Truncated natural arithmetic. The multiplicative unit is at index 2.
        spec = tables([2, 0, 1], 0, 1, lambda a, b: min(2, a+b), lambda a, b: min(2, a*b))
        c = gates.compile_tables(spec)
        lang = guide.proof_language(c.semiring)
        for name, left, right in gates.witness_basis(c):
            self.assertTrue(c.local_rule(left, right), name)
        for width in [(0, 0), (0, 2), (2, 0), (1, 1), (2, 1), (1, 2)]:
            for graph in gates.enumerate_graphs(c, *width, 2):
                lowered = guide.weighted(c, graph)
                trace = proof.normalize(lang, lowered)
                nf = proof.canonical_form(lang.semiring, proof.replay(lang, lowered, trace.steps))
                for inputs in product(range(3), repeat=graph.m):
                    answers = [spec["zero"]] * graph.n
                    for i, j, a in nf["entries"]:
                        coeff = spec["elements"].index(a)
                        answers[i] = spec["add"][answers[i]][spec["mul"][coeff][inputs[j]]]
                    self.assertEqual(tuple(answers), direct_values(c, graph, inputs))

    def test_unbounded_depth_and_rule_bound(self):
        c, (double, _) = guide.subject(self.example)
        graph = gates.sequence(*([double] * 28))
        zero = gates.atom(c.gate(1, 1, [[0]]))
        report = self.check_result(dict(self.example, left=graph.to_data(), right=zero.to_data()))
        self.assertTrue(report["judgment"]["equal"])
        self.assertFalse(report["judgment"]["one_bounded_rule"])
        self.assertLess(len(report["normalizations"][0]["steps"]), 500)

    def test_trivial_semiring_and_zero_width(self):
        t = tables(["z"], "z", "z", lambda a, b: a, lambda a, b: a)
        c = gates.compile_tables(t)
        self.assertEqual(len(c.generators), 9)
        for width in [(0, 0), (0, 3), (3, 0)]:
            graph = gates.identity(0) if width == (0, 0) else gates.atom(c.gate(*width, [[]] * width[1]))
            self.assertTrue(self.check_result({"tables": t, "left": graph.to_data(),
                                               "right": graph.to_data()})["judgment"]["equal"])

    def test_original_binding_and_local_steps(self):
        result = self.check_result(self.example)
        changes = [("source", "tables", "one"), ("judgment", "equal"),
                   ("calculus", "generators", 0, "m"), ("normalizations", 0, "normal_form", "inputs")]
        for path in changes:
            altered = deepcopy(result)
            child = altered
            for k in path[:-1]:
                child = child[k]
            child[path[-1]] = False if child[path[-1]] is not False else 0
            with self.assertRaises(ValueError):
                guide.analyze(self.example, altered)
        result["normalizations"][0]["steps"].pop()
        with self.assertRaises(ValueError):
            guide.analyze(self.example, result)

    def test_bad_subjects(self):
        bad = deepcopy(self.example)
        bad["left"]["edges"][0] = True
        with self.assertRaises(ValueError):
            guide.analyze(bad)
        bad = deepcopy(self.example)
        bad["tables"]["add"][0][1] = 0
        with self.assertRaises(ValueError):
            guide.analyze(bad)


if __name__ == "__main__":
    unittest.main()
