"""Independent-checker contract and adversarial controls (stdlib only)."""
import copy
import importlib.util
import json
import itertools
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as F

CHECKER = Path(__file__).resolve().parents[1] / "checker.py"
checker = None
if CHECKER.exists():
    spec = importlib.util.spec_from_file_location("isolated_q72_checker", CHECKER)
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)


def base():
    return {
        "schema": "q72-1", "id": "test", "variables": ["x", "y"],
        "bounds": [["-2", "2"], ["-2", "2"]], "eta": "1/4",
        "walls": [{"id": "x0", "expr": "x", "scale": "1"},
                  {"id": "y0", "expr": "y", "scale": "1"}],
        "facts": [{"id": "both_positive", "guard": {"all": [
            {"wall": "x0", "in": [1]}, {"wall": "y0", "in": [1]}]}}],
        "samples": [{"id": "interior", "point": ["1", "1"]}],
        "paths": [], "homotopies": [], "traces": [], "corners": [],
    }


def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.assertIsNotNone(checker, "standalone checker implementation is missing")

    def test_forged_expanded_wall_is_rejected(self):
        raw = base()
        cert = checker.derive(raw)
        cert["walls"][0]["terms"][0][0] = "9"
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_determinant_origin_and_lipschitz_are_exact(self):
        raw = base()
        raw["walls"] = [{"id": "det", "scale": "2", "expr":
            ["det", [["x", "y"], ["y", "x"]]]}]
        raw["facts"] = []
        cert = checker.derive(raw)
        self.assertEqual(cert["walls"][0]["terms"], [["-1", [0, 2]], ["1", [2, 0]]])
        self.assertEqual(cert["walls"][0]["derivative_bounds"], ["2", "2"])
        self.assertEqual(cert["walls"][0]["lipschitz"], "4")
        self.assertEqual(cert["samples"][0]["patch_radius"], "0")

    def test_four_by_four_incircle_origin_is_expanded_independently(self):
        raw = base()
        raw["facts"] = []
        raw["walls"] = [{"id": "circle", "scale": "2", "expr": ["det", [
            [-1, 0, 1, 1], [0, 1, 1, 1], [1, 0, 1, 1],
            ["x", "y", ["add", ["pow", "x", 2], ["pow", "y", 2]], 1]]]}]
        cert = checker.derive(raw)
        self.assertEqual(cert["walls"][0]["terms"], [["-2", [0, 0]], ["2", [0, 2]], ["2", [2, 0]]])
        self.assertEqual(cert["walls"][0]["derivative_bounds"], ["4", "4"])
        self.assertEqual(cert["samples"][0]["values"], ["1"])
        self.assertEqual(cert["samples"][0]["patch_radius"], "1/16")

    def test_atomic_latch_rejects_independently_updated_wall_bit(self):
        raw = base()
        raw["traces"] = [{"id": "t", "points": [
            ["-1", "1"], ["1", "-1/8"], ["1", "-1/4"], ["0", "1"]]}]
        cert = checker.derive(raw)
        states = cert["traces"][0]["states"]
        self.assertEqual([s["retained_signs"] for s in states], [[-1, 1], [-1, 1], [1, -1], [1, -1]])
        self.assertEqual([s["updated"] for s in states], [True, False, True, False])
        states[1]["retained_signs"] = [1, 1]
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_initial_zero_label_is_preserved_until_atomic_update(self):
        raw = base()
        states = checker.trace_states(raw, [["0", "1"], ["1/8", "1"], ["1/4", "1"]])
        self.assertEqual([s["retained_signs"] for s in states], [[0, 1], [0, 1], [1, 1]])

    def test_illegal_tangent_homotopy_cannot_be_relabelled_legal(self):
        raw = base()
        raw["homotopies"] = [{"id": "avoid_collision", "invariants": [
            {"id": "distance2", "expr": ["add", ["pow", "x", 2], ["pow", "y", 2]], "relation": ">"}],
            "candidates": [{"vertices": [["-1", "0"], ["1", "0"]]},
                           {"vertices": [["-1", "0"], ["-1", "1"], ["1", "1"], ["1", "0"]]}]}]
        cert = checker.derive(raw)
        h = cert["homotopies"][0]
        self.assertEqual(h["selected"], 1)
        self.assertFalse(h["candidates"][0]["legal"])
        inv = h["candidates"][0]["edges"][0]["invariants"][0]
        self.assertEqual(inv["analysis"]["roots"][0]["multiplicity"], 2)
        self.assertEqual(inv["analysis"]["roots"][0]["event"], "tangency")
        inv["holds"] = True
        h["candidates"][0]["legal"] = True
        h["selected"] = 0
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_endpoint_search_synthesizes_first_legal_grid_detour(self):
        raw = base()
        raw["homotopies"] = [{"id": "automatic", "search": {
            "start": ["-1", "0"], "end": ["1", "0"], "subdivisions": 4},
            "invariants": [{"id": "avoid_origin", "expr": ["add", ["pow", "x", 2], ["pow", "y", 2]], "relation": ">"}]}]
        try:
            cert = checker.derive(raw)
        except checker.CheckError as exc:
            self.fail("endpoint search must be supported: " + str(exc))
        result = cert["homotopies"][0]
        self.assertEqual(len(result["candidates"]), 8)
        self.assertEqual(result["selected"], 1)
        self.assertEqual(result["candidates"][0]["vertices"], [["-1", "0"], ["1", "0"]])
        self.assertEqual(result["candidates"][1]["vertices"], [["-1", "0"], ["-1", "-1"], ["1", "0"]])
        self.assertFalse(result["candidates"][0]["legal"])
        self.assertTrue(result["candidates"][1]["legal"])
        cert["homotopies"][0]["candidates"][1]["vertices"][1] = ["1", "1"]
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)
        raw["homotopies"][0]["search"]["subdivisions"] = 2
        result = checker.derive(raw)["homotopies"][0]
        self.assertIsNone(result["selected"])
        self.assertEqual(result["status"], "no_legal_candidate")

    def test_homotopy_search_shape_and_catalogue_exclusivity_are_checked(self):
        for subdivision in [1, 9, "4", True]:
            raw = base()
            raw["homotopies"] = [{"id": "bad", "search": {
                "start": ["-1", "0"], "end": ["1", "0"], "subdivisions": subdivision}}]
            with self.subTest(subdivision=subdivision):
                with self.assertRaises(checker.CheckError):
                    checker.derive(raw)
        raw = base()
        raw["homotopies"] = [{"id": "bad", "candidates": [], "search": {
            "start": ["-1", "0"], "end": ["1", "0"], "subdivisions": 4}}]
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)

    def test_homotopy_candidates_cannot_change_the_transition_endpoints(self):
        raw = base()
        raw["homotopies"] = [{"id": "different_target", "candidates": [
            {"vertices": [[-1, 0], [1, 0]]},
            {"vertices": [[-1, 0], [0, 1]]}]}]
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)
        raw["homotopies"][0]["candidates"][1]["vertices"] = [["-2/2", "0/1"], [0, 1], ["2/2", 0]]
        result = checker.derive(raw)["homotopies"][0]
        self.assertTrue(all(candidate["legal"] for candidate in result["candidates"]))
        self.assertEqual(result["candidates"][1]["vertices"], [["-1", "0"], ["0", "1"], ["1", "0"]])

    def test_exact_sign_analysis_resolves_hidden_negative_interval(self):
        analysis = checker.analyze([F(2, 9), -1, 1])
        self.assertEqual(analysis["endpoint_signs"], [1, 1])
        self.assertEqual(analysis["signs"], [-1, 0, 1])
        self.assertEqual(len(analysis["roots"]), 2)

    def test_irrational_event_and_strict_versus_weak_relation(self):
        analysis = checker.analyze([F(-1, 2), 0, 1])
        self.assertEqual(analysis["roots"], [{"exact": None, "interval": ["0", "1"], "multiplicity": 1, "event": "crossing"}])
        raw = base()
        raw["paths"] = [{"id": "weak", "vertices": [["-1", "1"], ["1", "1"]],
            "invariants": [{"id": "weak", "expr": ["pow", "x", 2], "relation": ">="},
                           {"id": "strict", "expr": ["pow", "x", 2], "relation": ">"}]}]
        invs = checker.derive(raw)["paths"][0]["edges"][0]["invariants"]
        self.assertEqual([i["holds"] for i in invs], [True, False])

    def test_endpoints_repeated_root_and_identically_zero(self):
        p = pmul(pmul([0, 0, 1], [-1, 3, -3, 1]), [F(1, 4), -1, 1])
        a = checker.analyze(p)
        self.assertEqual([(r["exact"], r["multiplicity"], r["event"]) for r in a["roots"]],
                         [("0", 2, "endpoint"), ("1/2", 2, "tangency"), ("1", 3, "endpoint")])
        self.assertEqual(a["signs"], [-1, 0])
        self.assertEqual(checker.analyze([]), {"kind": "identically_zero", "roots": [], "signs": [0], "endpoint_signs": [0, 0]})

    def test_sturm_isolation_against_independently_known_exact_factors(self):
        values = [F(-1), F(0), F(1, 8), F(1, 3), F(1, 2), F(2, 3), F(3, 4), F(1), F(2)]
        for case, pair in enumerate(itertools.combinations(values, 2)):
            multiplicities = [1 + case % 3, 1 + (case // 3) % 3]
            poly = [F(-1 if case % 2 else 1), 0, F(-1 if case % 2 else 1)]
            for root, multiplicity in zip(pair, multiplicities):
                for unused in range(multiplicity):
                    poly = pmul(poly, [-root, 1])
            analysis = checker.analyze(poly)
            expected_roots = [(r, m) for r, m in zip(pair, multiplicities) if 0 <= r <= 1]
            self.assertEqual(len(analysis["roots"]), len(expected_roots))
            for recorded, (root, multiplicity) in zip(analysis["roots"], expected_roots):
                lo, hi = map(F, recorded["interval"])
                self.assertTrue(lo == root == hi if recorded["exact"] is not None else lo < root < hi)
                self.assertEqual(recorded["multiplicity"], multiplicity)
            cuts = sorted({F(0), F(1)} | {r for r, m in expected_roots})
            samples = cuts + [(a+b)/2 for a, b in zip(cuts, cuts[1:])]
            expected_signs = set()
            for point in samples:
                value = sum(coefficient * point**i for i, coefficient in enumerate(poly))
                expected_signs.add((value > 0) - (value < 0))
            self.assertEqual(analysis["signs"], sorted(expected_signs))

    def test_wall_following_is_not_discrete_events(self):
        raw = base()
        raw["paths"] = [{"id": "along", "vertices": [["0", "-1"], ["0", "1"]]}]
        edge = checker.derive(raw)["paths"][0]["edges"][0]
        self.assertEqual(edge["walls"][0]["stratum"], "wall_following")
        self.assertEqual(edge["walls"][0]["analysis"]["roots"], [])

    def test_joint_partition_orders_irrational_events_and_keeps_ties(self):
        raw = base()
        raw["facts"] = []
        raw["walls"] = [
            {"id": "early", "expr": ["sub", ["pow", "x", 2], "1/2"], "scale": "1"},
            {"id": "late", "expr": ["sub", ["pow", "x", 2], "3/4"], "scale": "1"},
            {"id": "same", "expr": ["sub", ["pow", "x", 2], "1/2"], "scale": "1"},
            {"id": "along", "expr": 0, "scale": "1"}]
        raw["paths"] = [{"id": "p", "vertices": [["0", "1"], ["1", "1"]]}]
        edge = checker.derive(raw)["paths"][0]["edges"][0]
        self.assertIn("joint", edge)
        joint = edge["joint"]
        self.assertEqual(joint["polynomial"], ["3/8", "0", "-5/4", "0", "1"])
        self.assertEqual(joint["wall_following"], ["along"])
        self.assertEqual([event["walls"] for event in joint["events"]], [["early", "same"], ["late"]])
        self.assertEqual(joint["events"][0]["before_signs"], [-1, -1, -1, 0])
        self.assertEqual(joint["events"][0]["at_signs"], [0, -1, 0, 0])
        self.assertEqual(joint["events"][0]["after_signs"], [1, -1, 1, 0])
        self.assertEqual(joint["events"][1]["after_signs"], [1, 1, 1, 0])

    def test_geometric_event_rules_bind_corner_words(self):
        raw = base()
        raw["event_rules"] = [
            {"wall": "x0", "before": {"wall": "x0", "in": [-1]}, "action": "a"},
            {"wall": "x0", "before": {"wall": "x0", "in": [1]}, "action": "b"}]
        raw["paths"] = [
            {"id": "forward", "vertices": [["-1", "1"], ["1", "1"]]},
            {"id": "other", "vertices": [["-1", "1"], ["1", "1"]]}]
        raw["corners"] = [{"id": "bound", "kind": "finite_action", "degree": 2,
            "generators": {"a": [1, 0], "b": [1, 0]}, "lhs": ["a"], "rhs": ["a"],
            "expect": "equal", "lhs_path": "forward", "rhs_path": "other"}]
        cert = checker.derive(raw)
        self.assertIn("joint", cert["paths"][0]["edges"][0])
        self.assertEqual(cert["paths"][0]["edges"][0]["joint"]["events"][0]["actions"], ["a"])
        self.assertEqual(cert["corners"][0]["path_binding"], {
            "lhs_path": "forward", "rhs_path": "other", "lhs_actions": ["a"], "rhs_actions": ["a"], "holds": True})
        cert["corners"][0]["path_binding"]["lhs_actions"] = ["b"]
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)
        raw["corners"][0]["lhs"] = ["b"]
        self.assertFalse(checker.derive(raw)["corners"][0]["holds"])

    def test_endpoint_event_has_no_outward_state_or_transition_action(self):
        raw = base()
        raw["event_rules"] = [{"wall": "x0", "action": "a"}]
        raw["paths"] = [{"id": "start", "vertices": [["0", "1"], ["1", "1"]]}]
        edge = checker.derive(raw)["paths"][0]["edges"][0]
        self.assertIn("joint", edge)
        event = edge["joint"]["events"][0]
        self.assertIsNone(event["before_signs"])
        self.assertIsNone(event["before_state"])
        self.assertEqual(event["at_signs"], [0, 1])
        self.assertEqual(event["after_signs"], [1, 1])
        self.assertEqual(event["actions"], [])

    def test_bound_corner_rejects_unsupported_vertex_event_deduplication(self):
        raw = base()
        raw["paths"] = [{"id": "p", "vertices": [["-1", "1"], ["0", "1"], ["1", "1"]]}]
        raw["corners"] = [{"id": "c", "kind": "finite_action", "degree": 1,
            "generators": {}, "lhs": [], "rhs": [], "expect": "equal", "lhs_path": "p", "rhs_path": "p"}]
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)

    def test_corner_binding_requires_matching_generic_endpoints(self):
        for left, right in [
            ([["-1", "1"], ["1", "1"]], [["1", "1"], ["-1", "1"]]),
            ([["0", "1"], ["1", "1"]], [["0", "1"], ["1", "1"]]),
        ]:
            raw = base()
            raw["paths"] = [{"id": "p", "vertices": left}, {"id": "q", "vertices": right}]
            raw["corners"] = [{"id": "c", "kind": "finite_action", "degree": 1,
                "generators": {}, "lhs": [], "rhs": [], "expect": "equal", "lhs_path": "p", "rhs_path": "q"}]
            with self.subTest(left=left, right=right):
                with self.assertRaises(checker.CheckError):
                    checker.derive(raw)

    def test_corner_path_binding_requires_both_geometric_paths_legal(self):
        raw = base()
        raw["paths"] = [
            {"id": "illegal", "vertices": [["-1", "1"], ["1", "1"]],
             "invariants": [{"id": "separate_x", "expr": ["pow", "x", 2], "relation": ">"}]},
            {"id": "legal", "vertices": [["-1", "1"], ["1", "1"]]}]
        raw["corners"] = [{"id": "c", "kind": "finite_action", "degree": 1,
            "generators": {}, "lhs": [], "rhs": [], "expect": "equal", "lhs_path": "illegal", "rhs_path": "legal"}]
        for lhs_path, rhs_path in [("illegal", "legal"), ("legal", "illegal")]:
            raw["corners"][0].update(lhs_path=lhs_path, rhs_path=rhs_path)
            certificate = checker.derive(raw)
            self.assertFalse(certificate["paths"][0]["legal"])
            self.assertTrue(certificate["paths"][1]["legal"])
            self.assertTrue(certificate["corners"][0]["equal"])
            self.assertFalse(certificate["corners"][0]["path_binding"]["holds"])
            self.assertFalse(certificate["corners"][0]["holds"])

    def test_simultaneous_actions_are_diagnosed_without_invented_order(self):
        raw = base()
        raw["event_rules"] = [{"wall": "x0", "action": "a"}, {"wall": "y0", "action": "b"}]
        raw["paths"] = [{"id": "p", "vertices": [["-1", "-1"], ["1", "1"]]}]
        raw["corners"] = [{"id": "c", "kind": "finite_action", "degree": 2,
            "generators": {"a": [1, 0], "b": [1, 0]}, "lhs": ["a", "b"], "rhs": ["a", "b"],
            "expect": "equal", "lhs_path": "p", "rhs_path": "p"}]
        cert = checker.derive(raw)
        event = cert["paths"][0]["edges"][0]["joint"]["events"][0]
        self.assertIn("action_status", event)
        self.assertEqual(event["action_status"], "ambiguous_simultaneous")
        self.assertEqual(event["before_state"], [])
        self.assertEqual(event["at_state"], [])
        self.assertEqual(event["after_state"], ["both_positive"])
        self.assertFalse(cert["corners"][0]["path_binding"]["holds"])
        self.assertFalse(cert["corners"][0]["holds"])
        raw["event_rules"][1]["wall"] = "x0"
        cert = checker.derive(raw)
        event = cert["paths"][0]["edges"][0]["joint"]["events"][0]
        self.assertEqual(event["action_status"], "ambiguous_rules")
        self.assertFalse(cert["corners"][0]["holds"])

    def test_unknown_event_guard_ids_and_scene_semantics_are_rejected(self):
        raw = base()
        raw["event_rules"] = [{"wall": "x0", "action": "a", "before": {"all": [True, {"wall": "missing", "in": [-1]}]}}]
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)
        for scene in [
            {"points": [{"id": "p", "xy": ["x", "y"], "guard": {"wall": "missing", "in": [0]}}]},
            {"points": [{"id": "p", "xy": [True, "y"]}]},
            {"points": [{"id": "p", "xy": [["add", "x", 1], "y"]}], "handles": [{"point": "p", "variables": [0, 1]}]},
        ]:
            raw = base()
            raw["scene"] = scene
            with self.subTest(scene=scene):
                with self.assertRaises(checker.CheckError):
                    checker.derive(raw)

    def test_handle_cannot_assign_both_coordinates_to_one_parameter(self):
        raw = base()
        raw["scene"] = {"points": [{"id": "p", "xy": ["x", "x"]}],
                        "handles": [{"point": "p", "variables": [0, 0]}]}
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)
        raw["scene"]["handles"][0]["variables"] = [0, -1]
        checker.derive(raw)

    def test_certificate_float_and_boolean_numeric_forgery_are_rejected(self):
        raw = base()
        cert = checker.derive(raw)
        cert["samples"][0]["signs"][0] = 1.0
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)
        cert = checker.derive(raw)
        cert["samples"][0]["signs"][0] = True
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_bad_corner_claim_is_rejected_over_entire_register(self):
        raw = base()
        raw["corners"] = [{"id": "noncommuting", "kind": "finite_action", "degree": 3,
            "generators": {"a": [1, 0, 2], "b": [0, 2, 1]},
            "lhs": ["a", "b"], "rhs": ["b", "a"], "expect": "different"}]
        cert = checker.derive(raw)
        self.assertTrue(cert["corners"][0]["holds"])
        self.assertFalse(cert["corners"][0]["equal"])
        cert["corners"][0]["rhs"] = cert["corners"][0]["lhs"]
        cert["corners"][0]["equal"] = True
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_free_group_artin_relation_and_inverse_check(self):
        raw = base()
        raw["corners"] = [{"id": "braid", "kind": "free_group_action", "degree": 3,
            "generators": {"a": [[1, 2, -1], [1], [3]],
                           "ai": [[2], [-2, 1, 2], [3]],
                           "b": [[1], [2, 3, -2], [2]]},
            "lhs": ["a", "b", "a"], "rhs": ["b", "a", "b"],
            "expect": "equal", "inverses": [["a", "ai"]]}]
        c = checker.derive(raw)["corners"][0]
        self.assertTrue(c["holds"])
        self.assertTrue(c["equal"])
        self.assertEqual(c["inverse_checks"][0]["left"], [[1], [2], [3]])

    def test_spec_binding_and_six_operations_are_checked(self):
        raw = base()
        cert = checker.derive(raw)
        raw["eta"] = "1/3"
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)
        cert = checker.derive(raw)
        cert["behavior"].pop()
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_unproved_certificate_safety_promises_are_rejected(self):
        raw = base()
        cert = checker.derive(raw)
        cert["guarantees"] = {"global_wall_location_lag": "1/8", "all_continuous_paths_searched": True}
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)
        cert = checker.derive(raw)
        cert["walls"][0]["metric"] = "euclidean_signed_distance"
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_positive_patch_radius_is_sound_and_checked(self):
        raw = base()
        cert = checker.derive(raw)
        self.assertEqual(cert["samples"][0]["patch_radius"], "1/2")
        cert["samples"][0]["patch_radius"] = "3/2"
        with self.assertRaises(checker.CheckError):
            checker.verify(raw, cert)

    def test_floats_invalid_bounds_and_unknown_operators_fail_closed(self):
        for key, val in [("eta", 0.25), ("eta", "0"), ("bounds", [["2", "-2"], ["-2", "2"]]),
                         ("variables", ["x", "x"])]:
            raw = base()
            raw[key] = val
            with self.subTest(key=key, val=val):
                with self.assertRaises(checker.CheckError):
                    checker.derive(raw)
        raw = base()
        raw["walls"][0]["expr"] = ["divide", "x", 2]
        with self.assertRaises(checker.CheckError):
            checker.derive(raw)

    def test_isolated_cli_needs_no_sibling_module(self):
        raw = base()
        cert = checker.derive(raw)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)
            (p / "checker.py").write_text(CHECKER.read_text())
            (p / "raw.json").write_text(json.dumps(raw))
            (p / "cert.json").write_text(json.dumps(cert))
            result = subprocess.run([sys.executable, "-I", str(p / "checker.py"), str(p / "raw.json"), str(p / "cert.json")], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            cert["walls"][0]["lipschitz"] = "0"
            (p / "cert.json").write_text(json.dumps(cert))
            result = subprocess.run([sys.executable, "-I", str(p / "checker.py"), str(p / "raw.json"), str(p / "cert.json")], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)


if __name__ == "__main__":
    unittest.main()
