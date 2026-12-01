"""Independent checker tests.  Run with python3 -m unittest checker_tests -v."""

import copy
import ast
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction


HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("q88_independent_checker", HERE / "checker.py")
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def small_subject():
    x = ["var", "x"]
    return {
        "schema": "q88-subject-1", "id": "independent_fixture",
        "title": "One Boolean membership bit", "description": "Independent checker fixture",
        "variables": [{"name": "x", "domain": [0, 1]}], "constraint": True,
        "entities": [
            {"id": "mark", "label": "Membership", "kind": "point", "value": x, "incidence": []},
            {"id": "ref", "label": "Reference", "kind": "point", "value": 1, "incidence": []},
        ],
        "witnesses": [{"id": "proof", "label": "Membership proof", "kind": "membership",
                       "when": ["eq", x, 1], "value": ["list", x, ["rat", 1, 2]],
                       "incidence": ["mark", "ref"]}],
        "actions": [{"id": "toggle", "label": "Toggle", "guard": True,
                     "updates": {"x": ["sub", 1, x]}, "witnesses": ["proof"]}],
        "tasks": [{"id": "member", "label": "Is a member", "expr": ["eq", x, 1]}],
        "laws": [{"id": "binary", "expr": ["or", ["eq", x, 0], ["eq", x, 1]]}],
        "summary": ["One membership marker"],
        "layouts": [{
            "id": "spatial", "label": "Spatial", "epsilon": 2,
            "attrs": {
                "mark": {"x": 0, "y": x, "hue": ["if", ["eq", x, 1], "red", "green"],
                         "number": None, "shape": 0},
                "ref": {"x": 1, "y": 1, "hue": "black", "number": None, "shape": 0},
            },
            "visual": [{"id": "aligned", "op": "same_y", "entities": ["mark", "ref"]},
                       {"id": "shape", "op": "attr", "entity": "mark", "attr": "shape"}],
            "sequential": [{"id": "read_shape", "op": "attr", "entity": "mark", "attr": "shape", "site": "m"}],
            "access": {"root": "r", "nodes": [{"id": "r", "children": ["m"]},
                                                  {"id": "m", "children": ["f"]},
                                                  {"id": "f", "children": []}],
                       "entity_sites": {"mark": "m", "ref": "f"}},
            "redundancy": [{"id": "shape_x", "entity": "mark", "expr": x}],
            "claims": [{"id": "alignment_warrants_membership", "probe": "aligned", "task": "member", "answer": True}],
        }],
    }


class ExpressionTests(unittest.TestCase):
    def test_exact_arithmetic_and_typed_equality(self):
        self.assertEqual(checker.evaluate(["add", ["rat", 1, 3], ["rat", 2, 3]], {}), 1)
        self.assertTrue(checker.evaluate(["eq", ["rat", 2, 2], 1], {}))
        self.assertFalse(checker.evaluate(["eq", True, 1], {}))
        self.assertFalse(checker.evaluate(["eq", "1/2", ["rat", 1, 2]], {}))
        self.assertEqual(checker.semantic_json(Fraction(1, 2)), {"rational": "1/2"})

    def test_lazy_conditional(self):
        self.assertEqual(checker.evaluate(["if", True, 7, ["div", 1, 0]], {}), 7)

    def test_boolean_arithmetic_rejected(self):
        for expr in (["add", True, 1], ["mod", 2, False], ["rat", True, 2], ["xor", 1, False]):
            with self.subTest(expr=expr), self.assertRaises(checker.Rejection):
                checker.evaluate(expr, {})

    def test_bad_json_rejected(self):
        for text in ('{"x":1,"x":2}', '{"x":1.2}', '{"x":NaN}'):
            with self.subTest(text=text), self.assertRaises(checker.Rejection):
                checker.load_json_text(text)

    def test_unknown_operation_in_dead_branch_rejected(self):
        subject = small_subject()
        subject["tasks"][0]["expr"] = ["if", True, False, ["load_file", "x"]]
        with self.assertRaises(checker.Rejection):
            checker.Model(subject)

    def test_all_expression_operations(self):
        fixtures = [
            (["var", "x"], 3), (["not", False], True), (["ne", 1, True], True),
            (["lt", ["rat", 1, 2], 1], True), (["le", 1, ["rat", 2, 2]], True),
            (["sub", 3, 5], -2), (["div", 3, 2], Fraction(3, 2)),
            (["mod", ["rat", 9, 1], 4], 1), (["xor", True, False], True),
            (["add"], 0), (["mul"], 1), (["mul", 2, 3, 4], 24),
            (["min", 3, 1, 2], 1), (["max", 3, 1, 2], 3),
            (["and"], True), (["or"], False), (["list", 1, True, None], (1, True, None)),
        ]
        for expr, expected in fixtures:
            with self.subTest(expr=expr):
                self.assertTrue(checker.semantic_equal(checker.evaluate(expr, {"x": 3}), expected))

    def test_source_has_only_standard_library_imports(self):
        tree = ast.parse((HERE / "checker.py").read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".")[0], sys.stdlib_module_names)
            elif isinstance(node, ast.ImportFrom):
                self.assertEqual(node.level, 0)
                self.assertIn(node.module.split(".")[0], sys.stdlib_module_names)
            elif isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                self.assertNotIn(node.func.id, ("eval", "exec", "__import__"))

    def test_geometric_predicates_handle_repeated_positions(self):
        scene = {
            "a": {"x": "0/1", "y": "0/1", "hue": "red", "number": None, "shape": 0},
            "b": {"x": "0/1", "y": "0/1", "hue": "red", "number": None, "shape": 0},
            "c": {"x": "1/1", "y": "0/1", "hue": "red", "number": None, "shape": 0},
            "d": {"x": "0/1", "y": "1/1", "hue": "red", "number": None, "shape": 0},
        }
        self.assertFalse(checker.primitive({"op": "collinear", "entities": list(scene)}, scene))
        self.assertTrue(checker.primitive({"op": "collinear", "entities": ["a", "b", "c"]}, scene))
        self.assertTrue(checker.primitive({"op": "same_x", "entities": ["a", "d"]}, scene))
        self.assertTrue(checker.primitive({"op": "same_hue", "entities": list(scene)}, scene))
        self.assertTrue(checker.primitive({"op": "le_x", "left": "a", "right": "c"}, scene))
        self.assertTrue(checker.primitive({"op": "le_y", "left": "a", "right": "d"}, scene))
        self.assertTrue(checker.primitive({"op": "in_rect", "point": "b", "low": "a", "high": "d"}, scene))
        with self.assertRaises(checker.Rejection):
            checker.primitive({"op": "in_rect", "point": "b", "low": "d", "high": "a"}, scene)


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.model = checker.Model(small_subject())

    def test_exact_costs_repair_and_collision(self):
        cert = self.model.expected_certificate()
        result = cert["layouts"][0]
        self.assertEqual(result["repair"], ["shape_x"])
        self.assertEqual(result["minimal_repairs"], [["shape_x"]])
        self.assertEqual(result["costs"], {"vis": [1], "seq": [2], "coarse": [1]})
        self.assertEqual(result["vector"], [1, 2, 1])
        self.assertEqual(result["audits"]["both/raw"]["collisions"],
                         [{"left": 0, "right": 1, "tasks": ["member"]}])
        claim = result["audits"]["both/raw"]["claims"][0]
        self.assertEqual(claim, {"id": "alignment_warrants_membership", "sound": False, "counterexample": 0})
        self.assertTrue(result["audits"]["both/repaired"]["adequate"])

    def test_lens_and_summary(self):
        cert = self.model.expected_certificate()
        lens = cert["layouts"][0]["lens"]
        self.assertEqual(lens["get"], [0, 1])
        self.assertEqual(lens["put"], [[0, 1], [0, 1]])
        for key in ("getput", "putget", "putput", "inverse", "actions_commute"):
            self.assertIs(lens[key], True)
        self.assertEqual(cert["summary"]["collisions"],
                         [{"left": 0, "right": 1, "tasks": ["member"], "witnesses": ["proof"]}])

    def test_exact_certificate_scope_and_scope_forgeries(self):
        cert = self.model.expected_certificate()
        self.assertEqual(cert["scope"], {
            "mathematical": "Exact finite declared states, native calls, projections, costs, candidate layouts, and guarded edits.",
            "empirical_assumptions": [], "empirical_claims": [],
            "optimality_domain": "Declared repaired layouts; per-task worst-case costs summed with fresh starts.",
            "bridge_domain": "Canonical full structured editing views, not projected viewport observations.",
        })
        mutations = [
            lambda c: c.pop("scope"),
            lambda c: c["scope"].update(empirical_claims=["Human reading time is one second."]),
            lambda c: c["scope"].update(empirical_assumptions=None),
            lambda c: c["scope"].update(optimality_domain="All possible diagrams."),
            lambda c: c["scope"].update(bridge_domain="Projected viewport observations."),
        ]
        for mutate in mutations:
            forged = copy.deepcopy(cert)
            mutate(forged)
            with self.subTest(mutation=mutate), self.assertRaises(checker.Rejection):
                checker.verify_certificate(self.model, forged)

    def test_view_and_action_oracle(self):
        view = self.model.query({"kind": "view", "layout": "spatial", "state": 0})
        self.assertEqual(view["visual"]["actions"][0]["anchor"], ["80/1", "420/1"])
        self.assertEqual(view["answers"], [False])
        self.assertEqual(self.model.query({"kind": "step", "layout": "spatial", "state": 0, "action": "toggle"}),
                         {"state": 1, "accepted": True, "action": "toggle", "reason": "legal"})
        self.assertEqual(self.model.query({"kind": "step", "layout": "spatial", "state": 0, "action": "absent"}),
                         {"state": 0, "accepted": False, "action": None, "reason": "illegal"})

    def test_pointer_exact_tie_and_rational_distance(self):
        request = {"kind": "pointer", "layout": "spatial", "state": 0, "x": 50, "y": 420}
        result = self.model.query(request)
        self.assertEqual(result["reason"], "tie")
        self.assertEqual(result["distances"], [{"action": "noop", "distance": "900/1"},
                                                {"action": "toggle", "distance": "900/1"}])
        request["x"] = "159/2"
        result = self.model.query(request)
        self.assertEqual(result["action"], "toggle")
        self.assertEqual(result["distances"][1]["distance"], "1/4")

    def test_navigation_contract(self):
        base = {"kind": "navigate", "layout": "spatial", "state": 0}
        self.assertEqual(self.model.query(dict(base, site="r", key="first_child")),
                         {"site": "m", "cost": 1, "accepted": True})
        self.assertEqual(self.model.query(dict(base, site="r", key="parent")),
                         {"site": "r", "cost": 0, "accepted": False})
        self.assertEqual(self.model.query(dict(base, focus="e:mark", key="End")), {"focus": "a:toggle"})

    def test_negative_grid_floor(self):
        subject = small_subject()
        subject["layouts"][0]["attrs"]["mark"]["x"] = ["rat", -1, 2]
        model = checker.Model(subject)
        view = model.query({"kind": "view", "layout": "spatial", "state": 0, "projection": "grid"})
        self.assertEqual(view["scene"]["mark"]["x"], "-1/1")

    def test_integral_rational_expression_outputs(self):
        subject = small_subject()
        subject["actions"][0]["updates"]["x"] = ["div", ["sub", 1, ["var", "x"]], 1]
        subject["layouts"][0]["attrs"]["mark"]["number"] = ["rat", 2, 1]
        subject["layouts"][0]["attrs"]["ref"]["shape"] = ["rat", 0, 1]
        subject["layouts"][0]["redundancy"][0]["expr"] = ["div", ["var", "x"], 1]
        result = checker.Model(subject).expected_certificate()
        self.assertEqual(result["layouts"][0]["vector"], [1, 2, 1])
        self.assertIs(type(result["layouts"][0]["scenes"]["raw"][0]["mark"]["number"]), int)

    def test_impossibility_is_distinct_from_zero_cost(self):
        raw = self.model.layout_data["spatial"]["raw"]
        rows = self.model.observation_rows("spatial", raw, "seq")
        costs, policies = self.model.optimal_readers("spatial", "seq", rows)
        self.assertEqual(costs, [None])
        self.assertEqual(policies, [{"impossible": True, "cost": None}])

    def test_branch_scan_distances_and_optimal_read_order(self):
        subject = small_subject()
        subject["variables"].append({"name": "z", "domain": [0, 1]})
        subject["tasks"][0]["expr"] = ["xor", ["eq", ["var", "x"], 1], ["eq", ["var", "z"], 1]]
        subject["entities"][1]["value"] = ["var", "z"]
        layout = subject["layouts"][0]
        layout["claims"] = []
        layout["attrs"]["ref"]["y"] = ["var", "z"]
        layout["access"]["nodes"] = [{"id": "r", "children": ["f", "p", "m"]},
                                      {"id": "f", "children": []}, {"id": "p", "children": []},
                                      {"id": "m", "children": []}]
        layout["sequential"].append({"id": "read_z", "op": "attr", "entity": "ref", "attr": "shape", "site": "f"})
        layout["visual"].append({"id": "shape_z", "op": "attr", "entity": "ref", "attr": "shape"})
        layout["redundancy"].append({"id": "shape_z", "entity": "ref", "expr": ["var", "z"]})
        model = checker.Model(subject)
        result = model.expected_certificate()["layouts"][0]
        self.assertEqual(result["costs"]["seq"], [5])
        self.assertEqual(result["policies"]["seq"][0]["probe"], "read_z")
        self.assertEqual(model.layout_data["spatial"]["distance"]["m"]["f"], 2)
        request = {"kind": "navigate", "layout": "spatial", "state": 0, "site": "r", "key": "child:2"}
        self.assertEqual(model.query(request), {"site": "m", "cost": 3, "accepted": True})

    def test_summary_ignores_context_only_differences(self):
        subject = small_subject()
        subject["variables"].append({"name": "unused", "domain": [0, 1]})
        subject["actions"] = []
        subject["summary"] = [["var", "x"]]
        summary = checker.Model(subject).expected_certificate()["summary"]
        self.assertEqual(summary["collisions"], [])

    def test_summary_state_collisions_with_equal_semantic_action_records(self):
        subject = small_subject()
        subject["variables"].append({"name": "z", "domain": [0, 1]})
        subject["actions"][0]["updates"]["z"] = 0
        subject["summary"] = [["var", "x"]]
        model = checker.Model(subject)
        cert = model.expected_certificate()
        self.assertEqual(cert["summary"]["collisions"], [])
        self.assertIs(cert["summary"]["state_injective"], False)
        self.assertEqual(cert["summary"]["state_collisions"], [{"left": 0, "right": 1}, {"left": 2, "right": 3}])
        for field, value in (("state_injective", True), ("state_collisions", [])):
            forged = copy.deepcopy(cert)
            forged["summary"][field] = value
            with self.subTest(field=field), self.assertRaises(checker.Rejection):
                checker.verify_certificate(model, forged)

    def test_queries_reject_boolean_state_and_noncanonical_rationals(self):
        requests = [
            {"kind": "view", "layout": "spatial", "state": False},
            {"kind": "view", "layout": "spatial", "state": 0, "repaired": 1},
            {"kind": "view", "layout": "spatial", "state": 0, "world": "wrong"},
            {"kind": "pointer", "layout": "spatial", "state": 0, "x": "2/2", "y": 0},
            {"kind": "pointer", "layout": "spatial", "state": 0, "x": True, "y": 0},
        ]
        for request in requests:
            with self.subTest(request=request), self.assertRaises(checker.Rejection):
                self.model.query(request)

    def test_bad_types_references_updates_and_laws(self):
        mutations = [
            lambda s: s["variables"][0].update(domain=[False, 1]),
            lambda s: s["entities"][1].update(id="mark"),
            lambda s: s["actions"][0].update(updates={"x": 2}),
            lambda s: s["laws"][0].update(expr=False),
            lambda s: s["layouts"][0]["sequential"][0].update(site="r"),
            lambda s: s["layouts"][0]["access"]["nodes"][2].update(children=["r"]),
        ]
        for mutate in mutations:
            subject = small_subject()
            mutate(subject)
            with self.subTest(mutation=mutate), self.assertRaises(checker.Rejection):
                checker.Model(subject)

    def test_all_minimal_repairs_reported(self):
        subject = small_subject()
        layout = subject["layouts"][0]
        layout["visual"].append({"id": "other_shape", "op": "attr", "entity": "ref", "attr": "shape"})
        layout["sequential"].append({"id": "read_other", "op": "attr", "entity": "ref", "attr": "shape", "site": "f"})
        layout["redundancy"].append({"id": "shape_x_other", "entity": "ref", "expr": ["var", "x"]})
        result = checker.Model(subject).expected_certificate()["layouts"][0]
        self.assertEqual(result["repair"], ["shape_x"])
        self.assertEqual(result["minimal_repairs"], [["shape_x"], ["shape_x_other"]])

    def test_semantic_forgeries_rejected(self):
        cert = self.model.expected_certificate()
        checker.verify_certificate(self.model, cert)
        mutations = [
            lambda c: c["layouts"][0]["audits"]["both/raw"].update(adequate=True),
            lambda c: c["layouts"][0]["costs"]["seq"].__setitem__(0, True),
            lambda c: c["layouts"][0]["policies"]["seq"][0].update(cost=1),
            lambda c: c["layouts"][0]["bridge"][0]["linear"]["children"][1].update(children=[]),
            lambda c: c["layouts"][0]["lens"]["put"][0].__setitem__(1, 0),
            lambda c: c["pareto"].update(simultaneous=[]),
        ]
        for mutate in mutations:
            forged = copy.deepcopy(cert)
            mutate(forged)
            with self.subTest(mutation=mutate), self.assertRaises(checker.Rejection):
                checker.verify_certificate(self.model, forged)

    def test_isolated_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            subject_file = Path(directory) / "subject.json"
            certificate_file = Path(directory) / "certificate.json"
            subject_file.write_text(json.dumps(small_subject()), encoding="utf-8")
            certificate_file.write_text(json.dumps(self.model.expected_certificate()), encoding="utf-8")
            result = subprocess.run([sys.executable, "-I", str(HERE / "checker.py"),
                                     str(subject_file), str(certificate_file)],
                                    capture_output=True, text=True, cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertIs(json.loads(result.stdout)["ok"], True)


if __name__ == "__main__":
    unittest.main()
