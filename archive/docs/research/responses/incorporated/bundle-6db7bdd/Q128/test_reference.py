#!/usr/bin/env python3
"""Native-only controls; no producer is imported by this test module."""
from __future__ import annotations

import copy
from itertools import product
import unittest

from reference_model import (achievement, eligible_scopes, evaluate, native_model,
                             polynomial_tables, response, substitute)


def boolean_circuit(first=6, second=None, values=("0", "0", "0"), repeated=False):
    domain = ("0", "1")

    def operation(name, number):
        return {"id": name, "arguments": ["bit", "bit"], "result": "bit",
                "table": [{"arguments": list(pair), "value": str((number >> i) & 1)}
                          for i, pair in enumerate(product(domain, repeat=2))]}

    inputs = [{"id": iid, "sort": "bit", "value": value, "editable": True}
              for iid, value in zip(("p", "q", "r"), values)]
    nodes = [{"id": "inner", "operation": "f", "arguments": [{"input": "p"}, {"input": "p" if repeated else "q"}]}]
    operations = [operation("f", first)]
    output = {"node": "inner"}
    if second is not None:
        operations.append(operation("g", second))
        nodes.append({"id": "outer", "operation": "g", "arguments": [{"node": "inner"}, {"input": "r"}]})
        output = {"node": "outer"}
    return {"schema": "q128-04.native-circuit/1", "name": "Boolean control",
            "sorts": [{"id": "bit", "values": list(domain)}], "operations": operations,
            "inputs": inputs, "nodes": list(reversed(nodes)), "output": output,
            "use": {"scope_permission": "uniform_equal_inputs"}}


def word_control():
    domains = {"letter": ["A", "B"], "word2": ["".join(x) for x in product("AB", repeat=2)],
               "word4": ["".join(x) for x in product("AB", repeat=4)]}
    operations = []
    for oid, arg, result in (("join1", "letter", "word2"), ("join2", "word2", "word4")):
        operations.append({"id": oid, "arguments": [arg, arg], "result": result,
                           "table": [{"arguments": [a, b], "value": a + b}
                                     for a, b in product(domains[arg], repeat=2)]})
    return {"schema": "q128-04.native-circuit/1", "name": "ABAB conformance control",
            "sorts": [{"id": sid, "values": values} for sid, values in domains.items()],
            "operations": operations,
            "inputs": [{"id": f"p{i}", "sort": "letter", "value": value, "editable": True}
                       for i, value in enumerate("ABAB")],
            "nodes": [{"id": "whole", "operation": "join2", "arguments": [{"node": "left"}, {"node": "right"}]},
                      {"id": "left", "operation": "join1", "arguments": [{"input": "p0"}, {"input": "p1"}]},
                      {"id": "right", "operation": "join1", "arguments": [{"input": "p2"}, {"input": "p3"}]}],
            "output": {"node": "whole"}, "use": {"scope_permission": "uniform_equal_inputs"}}


class NativeReferenceTests(unittest.TestCase):
    def test_total_native_tables_and_order_independent_dag(self):
        model = native_model(boolean_circuit(6, 8, ("1", "0", "1")))
        self.assertEqual(evaluate(model), "1")
        self.assertEqual(set(eligible_scopes(model)), {("p",), ("q",), ("r",), ("p", "r")})
        self.assertEqual(evaluate(model, {"p": "0", "q": "1", "r": "0"}), "0")

    def test_scope_permission_and_locked_native_records(self):
        source = boolean_circuit()
        source["inputs"][2]["editable"] = False
        model = native_model(source)
        self.assertEqual(eligible_scopes(model), (("p",), ("q",), ("p", "q")))
        source["use"]["scope_permission"] = "single_only"
        self.assertEqual(eligible_scopes(native_model(source)), (("p",), ("q",)))
        with self.assertRaises(ValueError):
            substitute(model, None, ("r",), "1")

    def test_actual_scope_lift_is_stricter_than_polynomial_bank(self):
        source = boolean_circuit()
        source["output"] = {"constant": {"sort": "bit", "value": "0"}}
        model = native_model(source)
        self.assertIn(("1", "1"), polynomial_tables(model, "bit")["bit"])
        answer = achievement(model, "p", ["1"], genuine_change=True)
        self.assertEqual(answer["realizations"], [])
        self.assertEqual(answer["minimal_scopes"], [])

    def test_equal_response_does_not_determine_native_update(self):
        model = native_model(boolean_circuit(6, repeated=True))
        self.assertEqual(response(model, ("p",)), response(model, ("p", "q")))
        once = substitute(model, None, ("p",), "1")
        pair = substitute(model, None, ("p", "q"), "1")
        self.assertEqual(once["output"], pair["output"])
        self.assertNotEqual(once["assignment"], pair["assignment"])

    def test_achievement_preserves_all_realizations_and_reports_minima(self):
        model = native_model(boolean_circuit(14))
        answer = achievement(model, "p", ["1"], genuine_change=True)
        self.assertEqual({r["scope"] for r in answer["realizations"]}, {("p",), ("p", "q"), ("p", "r"), ("p", "q", "r")})
        self.assertEqual(answer["minimal_scopes"], [("p",)])
        singleton = achievement(model, "p", ["1"], commitment="one", genuine_change=True)
        self.assertEqual(len(singleton["realizations"]), 1)

    def test_ABAB_old_scope_is_not_a_new_shortest_role(self):
        model = native_model(word_control())
        self.assertEqual(evaluate(model), "ABAB")
        self.assertEqual(response(model, ("p0",)), ("ABAB", "BBAB"))
        self.assertEqual(response(model, ("p0", "p2")), ("ABAB", "BBBB"))
        completed = substitute(model, None, ("p0", "p2"), "B")
        retained = substitute(model, completed["assignment"], ("p0", "p2"), "A")
        reinterpreted = substitute(model, completed["assignment"], ("p0", "p1", "p2", "p3"), "A")
        self.assertEqual(retained["output"], "ABAB")
        self.assertEqual(reinterpreted["output"], "AAAA")

    def test_stale_scope_can_cease_to_be_homogeneous(self):
        model = native_model(word_control())
        changed = substitute(model, None, ("p0",), "B")
        with self.assertRaises(ValueError):
            response(model, ("p0", "p2"), changed["assignment"])

    def test_boolean_polynomial_closure(self):
        xor = polynomial_tables(native_model(boolean_circuit(6)), "bit")["bit"]
        conjunction = polynomial_tables(native_model(boolean_circuit(8)), "bit")["bit"]
        self.assertEqual(xor, frozenset(product(("0", "1"), repeat=2)))
        self.assertEqual(conjunction, {("0", "0"), ("1", "1"), ("0", "1")})

    def test_duplicate_map_rows_are_semantic_duplicates(self):
        source = boolean_circuit()
        source["operations"][0]["table"].append(copy.deepcopy(source["operations"][0]["table"][0]))
        native_model(source)
        source["operations"][0]["table"][-1]["value"] = "1"
        with self.assertRaises(ValueError):
            native_model(source)

    def test_validation_cycles_partial_operations_and_distinct_sorts(self):
        source = boolean_circuit()
        partial = copy.deepcopy(source)
        partial["operations"][0]["table"].pop()
        with self.assertRaises(ValueError):
            native_model(partial)
        cyclic = copy.deepcopy(source)
        cyclic["nodes"][0]["arguments"][0] = {"node": "inner"}
        with self.assertRaises(ValueError):
            native_model(cyclic)
        source["sorts"].append({"id": "other", "values": ["0", "1"]})
        source["inputs"][2]["sort"] = "other"
        model = native_model(source)
        self.assertNotIn(("p", "r"), eligible_scopes(model))

    def test_nullary_and_empty_native_input_set(self):
        source = {"schema": "q128-04.native-circuit/1", "name": "",
                  "sorts": [{"id": "", "values": [""]}],
                  "operations": [{"id": "", "arguments": [], "result": "", "table": [{"arguments": [], "value": ""}]}],
                  "inputs": [], "nodes": [{"id": "", "operation": "", "arguments": []}],
                  "output": {"node": ""}, "use": {"scope_permission": "single_only"}}
        model = native_model(source)
        self.assertEqual(evaluate(model), "")
        self.assertEqual(eligible_scopes(model), ())


if __name__ == "__main__":
    unittest.main()
