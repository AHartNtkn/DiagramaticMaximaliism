"""Independent certificate checks and Python/JavaScript agreement for Q73 LP."""
import copy
import importlib.util
import json
import pathlib
import subprocess
import unittest
from fractions import Fraction as F

HERE = pathlib.Path(__file__).resolve().parent


def dot(a, b):
    return sum((F(x) * F(y) for x, y in zip(a, b)), F(0))


def load_backend():
    path = HERE / "lp_backend.py"
    if not path.exists():
        return None
    spec = importlib.util.spec_from_file_location("q73_lp_test_backend", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ExactLPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lp = load_backend()

    def analyze(self, model):
        self.assertIsNotNone(self.lp, "Exact LP backend has not been implemented")
        result = self.lp.analyze(model)
        self.check_certificates(model, result)
        return result

    def check_certificates(self, model, r):
        A, b, c = model["A"], model["b"], model["c"]
        p, d = r["primal"], r["dual"]
        m = len(A)

        def primal_feasible(x):
            self.assertEqual(len(x), 2)
            for a, z in zip(A, b):
                self.assertLessEqual(dot(a, x), F(z))

        def dual_feasible(y):
            self.assertEqual(len(y), m)
            self.assertTrue(all(F(v) >= 0 for v in y))
            self.assertEqual([sum((F(A[j][k]) * F(y[j]) for j in range(m)), F(0)) for k in range(2)], list(map(F, c)))

        if p["status"] == "infeasible":
            y = p["farkas"]
            self.assertTrue(all(F(v) >= 0 for v in y))
            self.assertEqual([sum((F(A[j][k]) * F(y[j]) for j in range(m)), F(0)) for k in range(2)], [F(0), F(0)])
            self.assertLess(dot(b, y), 0)
        else:
            primal_feasible(p["feasible_point"])
        if d["status"] != "infeasible":
            dual_feasible(d["feasible_point"])
        if p["status"] == "unbounded":
            ray = p["improving_ray"]
            self.assertTrue(all(dot(a, ray) <= 0 for a in A))
            self.assertGreater(dot(c, ray), 0)
        if d["status"] == "unbounded":
            ray = d["improving_ray"]
            self.assertTrue(all(F(v) >= 0 for v in ray))
            self.assertEqual([sum((F(A[j][k]) * F(ray[j]) for j in range(m)), F(0)) for k in range(2)], [F(0), F(0)])
            self.assertLess(dot(b, ray), 0)
        if p["status"] == "optimal":
            x, y = p["optimal_point"], d["optimal_point"]
            primal_feasible(x)
            dual_feasible(y)
            self.assertEqual(dot(c, x), dot(b, y))
            self.assertEqual(dot(c, x), F(p["value"]))
            self.assertEqual(p["value"], d["value"])
            for j in range(m):
                self.assertEqual(F(y[j]) * (F(b[j]) - dot(A[j], x)), 0)

    def lift(self, model, witness):
        self.assertTrue(hasattr(self.lp, "lift"), "Exact Euclidean lift has not been implemented")
        result = self.lp.lift(model, witness, {"metric": "euclidean"})
        if result["status"] == "feasible":
            pair = result["witness"]
            self.assertTrue(self.lp.membership(model, pair["x"], pair["y"])["valid"])
            cost = sum((F(x) - F(y)) ** 2 for key in ("x", "y") for x, y in zip(pair[key], witness[key]))
            self.assertEqual(F(result["distance_squared"]), cost)
        return result

    def test_bounded_unique_optimum(self):
        r = self.analyze({"A": [[1, 0], [0, 1], [-1, 0], [0, -1]], "b": [2, 3, 0, 0], "c": [1, 1]})
        self.assertEqual(r["primal"]["optimal_point"], ["2", "3"])
        self.assertEqual(r["primal"]["value"], "5")
        self.assertEqual(r["coupling"]["classification"], "unique_sync")

    def test_unbounded_has_feasible_base_and_improving_ray(self):
        r = self.analyze({"A": [[-1, 0], [0, -1]], "b": [0, 0], "c": [1, 1]})
        self.assertEqual((r["primal"]["status"], r["dual"]["status"]), ("unbounded", "infeasible"))

    def test_infeasible_primal_dual_unbounded(self):
        r = self.analyze({"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]})
        self.assertEqual((r["primal"]["status"], r["dual"]["status"]), ("infeasible", "unbounded"))

    def test_both_infeasible(self):
        r = self.analyze({"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [0, 1]})
        self.assertEqual((r["primal"]["status"], r["dual"]["status"]), ("infeasible", "infeasible"))

    def test_empty_rows_and_zero_objective(self):
        r = self.analyze({"A": [], "b": [], "c": [0, 0]})
        self.assertEqual(r["primal"]["optimal_face"]["dimension"], 2)
        self.assertEqual(r["dual"]["optimal_point"], [])
        self.assertEqual(r["coupling"]["classification"], "ambiguous_multi_lift")
        self.assertEqual(self.analyze({"A": [], "b": [], "c": [1, 0]})["primal"]["status"], "unbounded")

    def test_line_optimal_face_has_no_vertex_but_nontrivial_rays(self):
        r = self.analyze({"A": [[1, 0], [-1, 0]], "b": [1, 0], "c": [1, 0]})
        face = r["primal"]["optimal_face"]
        self.assertEqual(face["dimension"], 1)
        self.assertEqual(face["vertices"], [])
        self.assertTrue(any(F(v[1]) > 0 for v in face["rays"]))
        self.assertTrue(any(F(v[1]) < 0 for v in face["rays"]))

    def test_active_does_not_imply_positive_dual_coordinate(self):
        r = self.analyze({"A": [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1]], "b": [0, 0, 0, 0, 0], "c": [1, 0]})
        self.assertEqual(r["primal"]["optimal_face"]["dimension"], 0)
        self.assertTrue(any(z["active"] and not z["positive"] for z in r["complementary_slackness"]))

    def test_rational_and_decimal_parsing(self):
        r = self.analyze({"A": [["0.5", 0], [0, "1/3"], [-1, 0], [0, -1]], "b": ["1/3", "0.2", 0, 0], "c": ["1.25", "-0.5"]})
        self.assertEqual(r["primal"]["value"], "5/6")
        self.assertEqual(r["model"]["A"][0][0], "1/2")

    def test_zero_constraint_farkas_support(self):
        r = self.analyze({"A": [[0, 0]], "b": [-1], "c": [0, 0]})
        self.assertEqual(r["primal"]["status"], "infeasible")
        self.assertEqual(r["dual"]["status"], "unbounded")

    def test_membership_and_bidirectional_parameter_edits(self):
        model = {"A": [[1, 0], [0, 1], [-1, 0], [0, -1]], "b": [2, 3, 0, 0], "c": [1, 1]}
        r = self.analyze(model)
        self.assertTrue(self.lp.membership(model, [2, 3], [1, 1, 0, 0])["valid"])
        self.assertFalse(self.lp.membership(model, [1, 3], [1, 1, 0, 0])["valid"])
        a = self.lp.edit(model, "primal", 0, "5/2")
        z = self.lp.edit(model, "dual", 0, "5/2")
        self.assertEqual(a, z)
        self.assertEqual(a["b"][0], "5/2")
        self.assertEqual(self.lp.edit(a, "dual", 0, 2), r["model"])

    def test_exact_parameter_partition_covers_boundary_and_changes(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]}
        self.analyze(model)
        dep = self.lp.dependencies(model, 0)
        self.assertEqual(dep["scope"], "all_rational_fixed_complement_optimal_pairs")
        self.assertIn("0", dep["critical_values"])
        self.assertIn(0, dep["dependent"]["dual_objective"])
        self.assertIn(0, dep["dependent"]["primal_coordinates"])
        self.assertIn(1, dep["dependent"]["dual_coordinates"])
        self.assertNotIn(2, dep["dependent"]["dual_coordinates"])
        self.assertTrue(any(cell["coupled_status"] == "infeasible" for cell in dep["cells"]))
        self.assertTrue(any(cell["coupled_status"] == "feasible" for cell in dep["cells"]))

    def test_finite_interval_witness_is_not_claimed_global(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 1]}
        self.analyze(model)
        event = self.lp.counterfactual(model, 0, "3/2")
        self.assertEqual(event["scope"], "specified_rational_intervention")
        self.assertEqual(event["after"]["primal"]["value"], "5/2")
        self.assertEqual(event["changed"]["dual_objective"], [0])
        self.assertEqual(event["changed"]["primal_coordinates"], [0])

    def test_javascript_matches_python_exactly(self):
        models = [
            {"A": [[1, 0], [0, 1], [-1, 0], [0, -1]], "b": [2, 3, 0, 0], "c": [1, 1]},
            {"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]},
            {"A": [[-1, 0], [0, -1]], "b": [0, 0], "c": [1, 1]},
            {"A": [], "b": [], "c": [0, 0]},
            {"A": [["0.5", 0], [0, "1/3"], [-1, 0], [0, -1]], "b": ["1/3", "0.2", 0, 0], "c": ["1.25", "-0.5"]},
            {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]},
        ]
        expected = [self.analyze(m) for m in models]
        script = "const lp=require(process.argv[1]);const fs=require('fs');process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(m=>lp.analyze(m))));"
        cp = subprocess.run(["node", "-e", script, str(HERE / "lp_runtime.js")], input=json.dumps(models), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(cp.stdout), expected)

    def test_javascript_global_provenance_matches_python(self):
        model = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [1, 0]}
        self.analyze(model)
        expected = self.lp.dependencies(model, 0)
        script = "const lp=require(process.argv[1]);const fs=require('fs');process.stdout.write(JSON.stringify(lp.dependencies(JSON.parse(fs.readFileSync(0,'utf8')),0)));"
        cp = subprocess.run(["node", "-e", script, str(HERE / "lp_runtime.js")], input=json.dumps(model), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(cp.stdout), expected)

    def test_strict_infeasibility_certificate_uses_no_numeric_epsilon(self):
        self.assertIsNotNone(self.lp, "Exact LP backend has not been implemented")
        result = self.lp._feasible([[F(1)], [F(-1)]], [F(0), F(0)], [True, False])
        self.assertIsNone(result["point"])
        self.assertTrue(self.lp.verify_infeasibility([[1], [-1]], [0, 0], [True, False], result["infeasibility"]))
        self.assertFalse(self.lp.verify_infeasibility([[1], [-1]], [0, 0], [False, False], result["infeasibility"]))

    def test_three_row_positive_circuit_is_listed(self):
        r = self.analyze({"A": [[1, 0], [0, 1], [-1, -1]], "b": [0, 0, -1], "c": [0, 0]})
        self.assertIn(["1/3", "1/3", "1/3"], r["dual"]["rays"])
        self.assertEqual(r["dual"]["status"], "unbounded")

    def test_euclidean_primal_projection_is_exact_fraction(self):
        model = {"A": [[1, 1], [-1, 0], [0, -1]], "b": [1, 0, 0], "c": [1, 1]}
        r = self.lift(model, {"x": [0, 0], "y": [1, 0, 0]})
        self.assertEqual(r["witness"], {"x": ["1/2", "1/2"], "y": ["1", "0", "0"]})
        self.assertEqual(r["distance_squared"], "1/2")
        self.assertEqual(r["classification"], "canonical_equivariant_lift")

    def test_euclidean_dual_projection_resolves_redundant_constraint_face(self):
        model = {"A": [[1, 0], [1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 1, 0, 0, 0], "c": [1, 0]}
        r = self.lift(model, {"x": [0, 0], "y": [0, 0, 0, 0, 0]})
        self.assertEqual(r["witness"]["x"], ["1", "0"])
        self.assertEqual(r["witness"]["y"], ["1/2", "1/2", "0", "0", "0"])
        self.assertEqual(r["distance_squared"], "3/2")

    def test_euclidean_metric_is_explicit_and_preserves_existing_pair(self):
        model = {"A": [], "b": [], "c": [0, 0]}
        witness = {"x": ["1/3", "-2/5"], "y": []}
        r = self.lift(model, witness)
        self.assertEqual(r["witness"], witness)
        self.assertEqual(r["distance_squared"], "0")
        with self.assertRaises(ValueError):
            self.lp.lift(model, witness)

    def test_euclidean_projection_reports_empty_and_singleton_fibers(self):
        bad = {"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]}
        r = self.lift(bad, {"x": [0, 0], "y": [1, 0]})
        self.assertEqual(r["classification"], "coupled_infeasible")
        self.assertIsNone(r["witness"])
        good = {"A": [[1, 0], [0, 1], [-1, 0], [0, -1]], "b": [2, 3, 0, 0], "c": [1, 1]}
        self.assertEqual(self.lift(good, {"x": [0, 0], "y": [0, 0, 0, 0]})["classification"], "unique_sync")

    def test_euclidean_putget_getput_hold_but_putput_fails(self):
        initial = {"A": [[1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 0, 1, 0], "c": [0, 0]}
        witness = {"x": [1, 0], "y": [0, 0, 0, 0]}
        direct = self.lift(initial, witness)
        self.assertEqual(direct["witness"]["x"], ["1", "0"])
        tightened = self.lp.edit(initial, "primal", 0, 0)
        first = self.lift(tightened, witness)
        self.assertEqual(first["witness"]["x"], ["0", "0"])
        sequential = self.lift(initial, first["witness"])
        self.assertNotEqual(sequential["witness"], direct["witness"])

    def test_euclidean_lift_commutes_with_axis_swap_isometry(self):
        model = {"A": [[1, 2], [-1, 0], [0, -1]], "b": [2, 0, 0], "c": [1, 2]}
        witness = {"x": [0, 0], "y": [1, 0, 0]}
        r = self.lift(model, witness)
        swapped = {"A": [list(reversed(a)) for a in model["A"]], "b": model["b"], "c": list(reversed(model["c"]))}
        rr = self.lift(swapped, witness)
        self.assertEqual(rr["witness"]["x"], list(reversed(r["witness"]["x"])))
        self.assertEqual(rr["witness"]["y"], r["witness"]["y"])

    def test_javascript_euclidean_lifts_match_python(self):
        requests = [
            {"model": {"A": [[1, 1], [-1, 0], [0, -1]], "b": [1, 0, 0], "c": [1, 1]}, "witness": {"x": [0, 0], "y": [1, 0, 0]}},
            {"model": {"A": [[1, 0], [1, 0], [-1, 0], [0, 1], [0, -1]], "b": [1, 1, 0, 0, 0], "c": [1, 0]}, "witness": {"x": [0, 0], "y": [0, 0, 0, 0, 0]}},
            {"model": {"A": [], "b": [], "c": [0, 0]}, "witness": {"x": ["1/3", "-2/5"], "y": []}},
            {"model": {"A": [[1, 0], [-1, 0]], "b": [0, -1], "c": [1, 0]}, "witness": {"x": [0, 0], "y": [1, 0]}},
        ]
        expected = [self.lift(r["model"], r["witness"]) for r in requests]
        script = "const lp=require(process.argv[1]),fs=require('fs');process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(r=>lp.lift(r.model,r.witness,{metric:'euclidean'}))));"
        cp = subprocess.run(["node", "-e", script, str(HERE / "lp_runtime.js")], input=json.dumps(requests), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(cp.stdout), expected)

    def test_portable_rational_input_grammar_matches_javascript(self):
        valid = ["1/-2", "-1/-2", "+3/ +4", ".5", "1e-3", "9007199254740992", 9007199254740991]
        expected = ["-1/2", "1/2", "3/4", "1/2", "1/1000", "9007199254740992", "9007199254740991"]
        self.assertEqual([str(self.lp._q(value)) for value in valid], expected)
        invalid = [True, False, 0.5, 9007199254740992, "1_000", "١", "１２", "1e", "1/0", None, "\u00851\u0085", "1\u0085/2", "\ufeff1\ufeff", "\x1c1\x1c", "1\x1c/2"]
        for value in invalid:
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.lp._q(value)
        script = "const lp=require(process.argv[1]),fs=require('fs');const r=JSON.parse(fs.readFileSync(0,'utf8'));process.stdout.write(JSON.stringify({valid:r.valid.map(lp.rational),invalid:r.invalid.map(v=>{try{lp.rational(v);return false}catch(e){return true}})}));"
        cp = subprocess.run(["node", "-e", script, str(HERE / "lp_runtime.js")], input=json.dumps({"valid": valid, "invalid": invalid}), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(cp.stdout), {"valid": expected, "invalid": [True] * len(invalid)})

    def test_edit_indices_are_integers_not_booleans(self):
        model = {"A": [[1, 0]], "b": [1], "c": [1, 0]}
        for pane, index in (("c", True), ("A", [False, 0]), ("A", [0, True])):
            with self.subTest(pane=pane, index=index), self.assertRaises(ValueError):
                self.lp.edit(model, pane, index, 2)

    def test_display_ratio_avoids_infinity_divided_by_infinity(self):
        requests = [str(10 ** 400 + 1) + "/" + str(10 ** 400 + 3), "-" + str(10 ** 400 + 1) + "/" + str(10 ** 400 + 3), "1/" + str(10 ** 400), str(10 ** 400), str(10 ** 308)]
        script = "const lp=require(process.argv[1]),fs=require('fs');process.stdout.write(JSON.stringify(JSON.parse(fs.readFileSync(0,'utf8')).map(v=>{const n=lp.displayNumber(v);return Number.isNaN(n)?'NaN':n===Infinity?'Infinity':n===-Infinity?'-Infinity':n})));"
        cp = subprocess.run(["node", "-e", script, str(HERE / "lp_runtime.js")], input=json.dumps(requests), text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(cp.stdout), [1, -1, 0, "Infinity", float("1e308")])


if __name__ == "__main__":
    unittest.main()
