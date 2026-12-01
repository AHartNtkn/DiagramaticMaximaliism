"""Black-box checker tests with hand-derived certificates, never producer output."""

import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
CHECKER = ROOT / "checker.py"
AFFINE_LAWS = sorted([
    "incidence", "collinearity", "convexity", "face_lattice",
    "affine_combination", "segment_topology", "order_x", "orientation",
    "euclidean_similarity", "root_order",
])


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True).encode()).hexdigest()


def fixture():
    instance = {
        "schema": "q75.instance.v1", "id": "checker-fixture", "world": "test",
        "title": "Hand-derived independent certificate",
        "points": [{"id": "a", "xy": ["1/4", "1/2"]},
                   {"id": "b", "xy": ["3/4", "1/2"]}],
        "lines": [{"id": "l", "abc": ["1", "0", "0"]}],
        "predicates": [{"id": "left", "kind": "line_side", "point": "a", "line": "l", "sign": 1},
                       {"id": "order", "kind": "order", "left": "a", "right": "b", "axis": 0},
                       {"id": "pick", "kind": "d2", "sites": ["a", "b"]}],
        "charts": [{"id": "identity", "kind": "affine", "matrix": [["1", "0"], ["0", "1"]],
                    "offset": ["0", "0"]}],
        "required_laws": ["incidence"], "structures": [],
        "regions": [{"id": "square", "halfplanes": []}],
        "programs": [{"id": "interval", "A": [["1"], ["-1"]],
                      "b": ["3/4", "-1/4"], "c": ["1"]}],
        "grid_resolutions": [1, 2, 3, 4],
    }
    candidate = {"id": "identity", "valid": True, "points": copy.deepcopy(instance["points"]),
                 "lines": copy.deepcopy(instance["lines"]), "ledger": list(AFFINE_LAWS),
                 "margins": [{"id": name, "value": "1/4"} for name in ["left", "order", "pick"]],
                 "mu": "1/4", "kappa": "4", "grid_safe_N": 3,
                 "snaps": [{"N": 1, "failed": ["left"]}] +
                          [{"N": n, "failed": []} for n in [2, 3, 4]]}
    report = {"schema": "q75.certificate.v1", "id": instance["id"],
              "instance_sha256": digest(instance), "candidates": [candidate], "best": "identity",
              "optima": [{"id": "region:square", "primal": ["1/2", "1/2", "1/2"],
                          "dual": ["1/2", "1/2", "0", "0", "0"], "value": "1/2"},
                         {"id": "program:interval", "primal": ["3/4"], "dual": ["1", "0"],
                          "value": "3/4"}]}
    return instance, report


class CheckerTests(unittest.TestCase):
    def run_checker(self, instance, report, query=None, raw_instance=None):
        with tempfile.TemporaryDirectory() as tmp:
            ip, rp = Path(tmp) / "instance.json", Path(tmp) / "report.json"
            ip.write_text(raw_instance if raw_instance is not None else json.dumps(instance))
            rp.write_text(json.dumps(report))
            args = [sys.executable, "-I", str(CHECKER)]
            if query is not None:
                args += ["--query"]
            args += [str(ip), str(rp)]
            if query is not None:
                args += list(query)
            result = subprocess.run(args, text=True, capture_output=True, timeout=20)
            self.assertTrue(result.stdout.strip().startswith("{"),
                            "Checker must return a structured outcome: " + result.stderr)
            return result, json.loads(result.stdout)

    def assert_rejects(self, instance, report, **kwargs):
        result, payload = self.run_checker(instance, report, **kwargs)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(payload["status"], "rejected")

    def assert_accepts(self, instance, report):
        result, payload = self.run_checker(instance, report)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(payload["status"], "ok")

    def test_hand_derived_certificate_and_dual_optimum(self):
        self.assert_accepts(*fixture())

    def test_query_uses_strict_margin_and_fresh_half_up_snapping(self):
        instance, report = fixture()
        for epsilon, n, robust, failed in [("1/4", "1", False, ["left"]),
                                          ("249/1000", "2", True, []),
                                          ("0", "1", True, ["left"])]:
            result, payload = self.run_checker(instance, report, ("identity", epsilon, n))
            self.assertEqual(result.returncode, 0, result.stdout)
            self.assertEqual(payload, {"robust": robust, "failed": failed})

    def test_forged_radius_is_rejected_even_with_matching_aggregate(self):
        instance, report = fixture()
        candidate = report["candidates"][0]
        candidate["margins"] = [{"id": p["id"], "value": "1/2"} for p in instance["predicates"]]
        candidate.update(mu="1/2", kappa="2", grid_safe_N=2)
        self.assert_rejects(instance, report)

    def test_false_grid_claim_and_snap_witness_are_rejected(self):
        for field, value in [("grid_safe_N", 2), ("snaps", [{"N": n, "failed": []} for n in [1, 2, 3, 4]])]:
            instance, report = fixture()
            report["candidates"][0][field] = value
            self.assert_rejects(instance, report)

    def test_fake_primal_optimum_is_rejected(self):
        instance, report = fixture()
        report["optima"][1].update(primal=["1/2"], value="1/2")
        self.assert_rejects(instance, report)

    def test_negative_dual_and_wrong_stationarity_are_rejected(self):
        for dual in [["-1", "-2"], ["0", "0"], ["1", "1"]]:
            instance, report = fixture()
            report["optima"][1]["dual"] = dual
            self.assert_rejects(instance, report)

    def test_out_of_bounds_primal_and_missing_lp_rows_are_rejected(self):
        instance, report = fixture()
        report["optima"][1].update(primal=["1"], value="1")
        self.assert_rejects(instance, report)
        instance, report = fixture()
        report["optima"][0]["dual"] = ["1/2", "1/2", "0", "0"]
        self.assert_rejects(instance, report)

    def test_missing_duplicate_and_reordered_candidates_are_rejected(self):
        for mutation in [lambda r: r.update(candidates=[]),
                         lambda r: r["candidates"].append(copy.deepcopy(r["candidates"][0])),
                         lambda r: r.update(best="absent")]:
            instance, report = fixture()
            mutation(report)
            self.assert_rejects(instance, report)

    def test_schema_hash_ids_and_types_are_strict(self):
        mutations = [lambda i: i.update(schema="q75.instance.v2"),
                     lambda i: i["points"][0].update(xy=[0.25, "1/2"]),
                     lambda i: i["points"][0].update(xy=["2/8", "1/2"]),
                     lambda i: i["points"][0].update(xy=["-0", "1/2"]),
                     lambda i: i["points"].append(copy.deepcopy(i["points"][0])),
                     lambda i: i["predicates"][1].update(axis=True),
                     lambda i: i["predicates"][1].update(kind="distance"),
                     lambda i: i.update(required_laws=["invented_law"])]
        for mutation in mutations:
            instance, report = fixture()
            mutation(instance)
            report["instance_sha256"] = digest(instance)
            self.assert_rejects(instance, report)
        instance, report = fixture()
        report["instance_sha256"] = "0" * 64
        self.assert_rejects(instance, report)

    def test_duplicate_json_keys_are_rejected(self):
        instance, report = fixture()
        raw = json.dumps(instance).replace('"id": "checker-fixture"',
                                           '"id": "checker-fixture", "id": "checker-fixture"', 1)
        self.assert_rejects(instance, report, raw_instance=raw)

    def test_outside_viewport_and_false_baseline_cannot_be_self_certified(self):
        for xy in [["-1/4", "1/2"], ["3/4", "1/2"]]:
            instance, report = fixture()
            instance["points"][0]["xy"] = xy
            report["candidates"][0]["points"][0]["xy"] = xy
            report["instance_sha256"] = digest(instance)
            self.assert_rejects(instance, report)

    def test_unsafe_affine_scaling_is_rejected_with_exact_reason(self):
        instance, report = fixture()
        instance["charts"].append({"id": "unsafe", "kind": "affine",
                                   "matrix": [["2", "0"], ["0", "2"]], "offset": ["0", "0"]})
        report["candidates"].append({"id": "unsafe", "valid": False, "reason": "viewport"})
        report["instance_sha256"] = digest(instance)
        self.assert_accepts(instance, report)
        report["candidates"][1]["reason"] = "singular"
        self.assert_rejects(instance, report)

    def test_affine_line_transport_and_similarity_ledger(self):
        instance, report = fixture()
        instance["charts"] = [{"id": "stretch", "kind": "affine", "matrix": [["1/2", "0"], ["0", "1"]],
                               "offset": ["1/4", "0"]}]
        report["best"] = "stretch"
        report["instance_sha256"] = digest(instance)
        report["candidates"] = [{"id": "stretch", "valid": True,
                                  "points": [{"id": "a", "xy": ["3/8", "1/2"]}, {"id": "b", "xy": ["5/8", "1/2"]}],
                                  "lines": [{"id": "l", "abc": ["2", "0", "-1/2"]}],
                                  "ledger": [law for law in AFFINE_LAWS if law != "euclidean_similarity"],
                                  "margins": [{"id": p["id"], "value": "1/8"} for p in instance["predicates"]],
                                  "mu": "1/8", "kappa": "8", "grid_safe_N": 5,
                                  "snaps": [{"N": 1, "failed": ["left"]}, {"N": 2, "failed": ["order", "pick"]},
                                            {"N": 3, "failed": []}, {"N": 4, "failed": []}]}]
        self.assert_accepts(instance, report)
        report["candidates"][0]["ledger"] = AFFINE_LAWS
        self.assert_rejects(instance, report)

    def test_projective_exact_coordinates_and_law_restrictions(self):
        instance, report = fixture()
        instance["charts"] = [{"id": "perspective", "kind": "projective",
                               "matrix": [["1", "0", "0"], ["0", "1", "0"], ["1", "0", "1"]]}]
        report["best"] = "perspective"
        report["instance_sha256"] = digest(instance)
        report["candidates"] = [{"id": "perspective", "valid": True,
                                  "points": [{"id": "a", "xy": ["1/5", "2/5"]}, {"id": "b", "xy": ["3/7", "2/7"]}],
                                  "lines": copy.deepcopy(instance["lines"]),
                                  "ledger": sorted(["incidence", "collinearity", "convexity", "face_lattice", "orientation", "segment_topology"]),
                                  "margins": [{"id": "left", "value": "1/5"}, {"id": "order", "value": "4/35"},
                                              {"id": "pick", "value": "2/21"}],
                                  "mu": "2/21", "kappa": "21/2", "grid_safe_N": 6,
                                  "snaps": [{"N": 1, "failed": ["left", "order", "pick"]}, {"N": 2, "failed": ["left"]},
                                            {"N": 3, "failed": ["order", "pick"]}, {"N": 4, "failed": []}]}]
        self.assert_accepts(instance, report)
        instance["required_laws"] = ["affine_combination"]
        report["instance_sha256"] = digest(instance)
        self.assert_rejects(instance, report)

    def test_exact_orientation_and_clearance_radii(self):
        instance, report = fixture()
        instance.update(points=[{"id": name, "xy": xy} for name, xy in [
            ("a", ["0", "0"]), ("b", ["1", "0"]), ("c", ["0", "1"]), ("d", ["1", "1"])]],
            lines=[], required_laws=[],
            predicates=[{"id": "turn", "kind": "orientation", "points": ["a", "b", "c"], "sign": 1},
                        {"id": "ve", "kind": "vertex_edge", "point": "c", "edge": ["a", "b"]},
                        {"id": "ee", "kind": "edge_edge", "edges": [["a", "b"], ["c", "d"]]},
                        {"id": "pick", "kind": "d2", "sites": ["a", "b", "c", "d"]}])
        candidate = report["candidates"][0]
        candidate.update(points=copy.deepcopy(instance["points"]), lines=[],
                         margins=[{"id": "turn", "value": "1/4"}, {"id": "ve", "value": "1/2"},
                                  {"id": "ee", "value": "1/2"}, {"id": "pick", "value": "1/2"}],
                         snaps=[{"N": n, "failed": []} for n in instance["grid_resolutions"]])
        report["instance_sha256"] = digest(instance)
        self.assert_accepts(instance, report)
        candidate["margins"][0]["value"] = "1/2"
        self.assert_rejects(instance, report)

    def test_true_source_structures_and_forged_structures(self):
        instance, report = fixture()
        instance["structures"] = [{"kind": "polynomial_roots", "points": ["a", "b"],
                                   "coefficients": ["3/16", "-1", "1"]}]
        report["instance_sha256"] = digest(instance)
        self.assert_accepts(instance, report)
        instance["structures"][0]["coefficients"][0] = "1/16"
        report["instance_sha256"] = digest(instance)
        self.assert_rejects(instance, report)

    def test_exact_log_chart_and_transported_product_ledger(self):
        instance, report = fixture()
        instance.update(points=[{"id": name, "xy": [x, "1/2"]} for name, x in [("a", "1/8"), ("b", "1/4"), ("c", "1/2")]],
                        lines=[], required_laws=["order_x", "log_product"],
                        predicates=[{"id": "ab", "kind": "order", "left": "a", "right": "b", "axis": 0},
                                    {"id": "bc", "kind": "order", "left": "b", "right": "c", "axis": 0},
                                    {"id": "pick", "kind": "d2", "sites": ["a", "b", "c"]}],
                        charts=[{"id": "log", "kind": "log_x", "base": "2", "exponent_min": -3, "exponent_max": -1}],
                        structures=[{"kind": "geometric_sequence", "points": ["a", "b", "c"], "base": "2", "exponents": [-3, -2, -1]}],
                        grid_resolutions=[1, 2])
        report.update(best="log", instance_sha256=digest(instance))
        report["candidates"] = [{"id": "log", "valid": True,
                                  "points": [{"id": name, "xy": [x, "1/2"]} for name, x in [("a", "0"), ("b", "1/2"), ("c", "1")]],
                                  "lines": [], "ledger": sorted(["order_x", "root_order", "log_product", "segment_topology"]),
                                  "margins": [{"id": name, "value": "1/4"} for name in ["ab", "bc", "pick"]],
                                  "mu": "1/4", "kappa": "4", "grid_safe_N": 3,
                                  "snaps": [{"N": 1, "failed": ["bc", "pick"]}, {"N": 2, "failed": []}]}]
        self.assert_accepts(instance, report)
        report["candidates"][0]["ledger"].append("convexity")
        self.assert_rejects(instance, report)

    def test_certified_program_can_use_an_alternative_optimal_dual(self):
        instance, report = fixture()
        report["optima"][0]["dual"] = ["0", "0", "1/2", "1/2", "0"]
        self.assert_accepts(instance, report)

    def test_incidence_affine_chain_and_boolean_equations_bind_coordinates(self):
        structure_cases = [
            ([{"id": "a", "xy": ["0", "0"]}, {"id": "b", "xy": ["1", "0"]}],
             [{"kind": "incidences", "pairs": [["a", "l"]]}],
             lambda i: i["structures"][0].update(pairs=[["b", "l"]])),
            ([{"id": "o", "xy": ["0", "0"]}, {"id": "a", "xy": ["1", "1"]},
              {"id": "b", "xy": ["1/2", "1/2"]}],
             [{"kind": "affine_chain", "origin": "o", "points": ["a", "b"], "ratio": "1/2"}],
             lambda i: i["structures"][0].update(ratio="1/3")),
            ([{"id": name, "xy": xy} for name, xy in [
                ("a", ["0", "0"]), ("b", ["1", "0"]), ("c", ["0", "1"]), ("d", ["1", "1"])]],
             [{"kind": "boolean_hull", "points": ["a", "b", "c", "d"],
               "bits": [[0, 0], [1, 0], [0, 1], [1, 1]], "origin": ["0", "0"],
               "basis": [["1", "0"], ["0", "1"]], "primitive_faces": ["upper_x", "upper_y"]}],
             lambda i: i["structures"][0].update(basis=[["1", "0"], ["0", "1/2"]])),
        ]
        for points, structures, mutate in structure_cases:
            instance, report = fixture()
            instance.update(points=points, predicates=[], structures=structures)
            if structures[0]["kind"] == "boolean_hull":
                instance["lines"] += [{"id": "upper_x", "abc": ["1", "0", "-1"]},
                                      {"id": "upper_y", "abc": ["0", "1", "-1"]}]
            report["instance_sha256"] = digest(instance)
            report["candidates"][0].update(points=copy.deepcopy(points), lines=copy.deepcopy(instance["lines"]),
                                           margins=[], mu="1", kappa="1",
                                           grid_safe_N=1, snaps=[{"N": n, "failed": []} for n in instance["grid_resolutions"]])
            self.assert_accepts(instance, report)
            mutate(instance)
            report["instance_sha256"] = digest(instance)
            self.assert_rejects(instance, report)

    def test_chart_rejection_reasons_are_reconstructed_not_trusted(self):
        chart_cases = [
            ({"id": "bad", "kind": "affine", "matrix": [["0", "0"], ["0", "1"]], "offset": ["0", "0"]}, "singular"),
            ({"id": "bad", "kind": "projective", "matrix": [["1", "0", "0"], ["0", "1", "0"], ["0", "0", "-1"]]}, "projective_horizon"),
            ({"id": "bad", "kind": "log_x", "base": "1", "exponent_min": -2, "exponent_max": 0}, "log_parameters"),
            ({"id": "bad", "kind": "log_x", "base": "2", "exponent_min": -2, "exponent_max": 0}, "log_lines"),
            ({"id": "bad", "kind": "affine", "matrix": [["-1", "0"], ["0", "1"]], "offset": ["1", "0"]}, "predicate_false:order"),
        ]
        for chart, reason in chart_cases:
            instance, report = fixture()
            instance["charts"] = [chart]
            report.update(best=None, candidates=[{"id": "bad", "valid": False, "reason": reason}],
                          instance_sha256=digest(instance))
            self.assert_accepts(instance, report)
            report["candidates"][0]["reason"] = "viewport" if reason != "viewport" else "singular"
            self.assert_rejects(instance, report)

    def test_projective_line_at_infinity_is_not_an_affine_line(self):
        instance, report = fixture()
        instance["predicates"] = [instance["predicates"][1]]
        instance["lines"] = [{"id": "horizon", "abc": ["1", "0", "1"]}]
        instance["charts"] = [{"id": "perspective", "kind": "projective",
                               "matrix": [["1", "0", "0"], ["0", "1", "0"], ["1", "0", "1"]]}]
        report.update(best=None, candidates=[{"id": "perspective", "valid": False,
                                             "reason": "projective_line_at_infinity"}],
                      instance_sha256=digest(instance))
        self.assert_accepts(instance, report)

    def test_skew_segments_require_interior_distance_minimizers(self):
        instance, report = fixture()
        instance.update(points=[{"id": name, "xy": xy} for name, xy in [
            ("a", ["0", "0"]), ("b", ["1", "1"]), ("c", ["0", "1"]), ("d", ["1/4", "1"])]],
            lines=[], required_laws=[], grid_resolutions=[4],
            predicates=[{"id": "ve", "kind": "vertex_edge", "point": "c", "edge": ["a", "b"]},
                        {"id": "ee", "kind": "edge_edge", "edges": [["a", "b"], ["c", "d"]]}])
        report["instance_sha256"] = digest(instance)
        report["candidates"][0].update(points=copy.deepcopy(instance["points"]), lines=[],
            margins=[{"id": "ve", "value": "1/4"}, {"id": "ee", "value": "3/16"}],
            mu="3/16", kappa="16/3", grid_safe_N=3, snaps=[{"N": 4, "failed": []}])
        self.assert_accepts(instance, report)

    def test_touching_or_crossing_segments_fail_the_source_predicate(self):
        instance, report = fixture()
        instance.update(points=[{"id": name, "xy": xy} for name, xy in [
            ("a", ["0", "0"]), ("b", ["1", "1"]), ("c", ["0", "1"]), ("d", ["1", "0"])]],
            lines=[], required_laws=[],
            predicates=[{"id": "crossing", "kind": "edge_edge", "edges": [["a", "b"], ["c", "d"]]}])
        report["instance_sha256"] = digest(instance)
        self.assert_rejects(instance, report)

    def test_lp_nonaxis_halfplane_contributes_its_dual_l1_norm(self):
        instance, report = fixture()
        instance["regions"] = [{"id": "triangle", "halfplanes": [{"a": ["1", "1"], "b": "1"}]}]
        report["instance_sha256"] = digest(instance)
        # The square of radius 1/4 centered at (1/4,1/4) fits x+y<=1,x>=0,y>=0.
        report["optima"][0] = {"id": "region:triangle", "primal": ["1/4", "1/4", "1/4"],
                                "dual": ["1/4", "0", "1/4", "0", "1/4", "0"], "value": "1/4"}
        self.assert_accepts(instance, report)
        report["optima"][0].update(primal=["1/3", "1/3", "1/3"], value="1/3")
        self.assert_rejects(instance, report)

    def test_output_floats_boolean_counts_and_extra_fields_are_rejected(self):
        for mutation in [lambda c: c.update(mu=0.25), lambda c: c.update(grid_safe_N=True),
                         lambda c: c.update(unknown="data"), lambda c: c.update(valid=1)]:
            instance, report = fixture()
            mutation(report["candidates"][0])
            self.assert_rejects(instance, report)

    def test_query_rejects_negative_or_noncanonical_parameters(self):
        instance, report = fixture()
        for query in [("identity", "-1/4", "4"), ("identity", "2/8", "4"),
                      ("identity", "0", "0"), ("identity", "0", "03"), ("absent", "0", "4")]:
            self.assert_rejects(instance, report, query=query)

    def test_malformed_metadata_and_unknown_source_fields_are_rejected(self):
        mutations = [lambda i: i.update(notes=7), lambda i: i.update(provenance="not a record"),
                     lambda i: i.update(world=1), lambda i: i.update(title=False),
                     lambda i: i.update(provenance={"claimed_margin": 0.25}),
                     lambda i: i.update(unchecked_law="Euclidean"),
                     lambda i: i["points"][0].update(hidden_copy=["1/2", "1/2"]),
                     lambda i: i["lines"][0].update(normalization="arbitrary"),
                     lambda i: i["charts"][0].update(preserve_everything=True)]
        for mutate in mutations:
            instance, report = fixture()
            mutate(instance)
            report["instance_sha256"] = digest(instance)
            self.assert_rejects(instance, report)
        instance, report = fixture()
        instance.update(notes="No computational effect", provenance={"source": "hand-derived", "revision": 1})
        report.update(notes="Verified separately", provenance={"run": 2}, instance_sha256=digest(instance))
        self.assert_accepts(instance, report)

    def test_line_margin_is_invariant_under_fractional_equation_scaling(self):
        for coefficient, sign in [("3/7", 1), ("-5/11", -1)]:
            instance, report = fixture()
            instance["lines"][0]["abc"] = [coefficient, "0", "0"]
            instance["predicates"][0]["sign"] = sign
            report["instance_sha256"] = digest(instance)
            report["candidates"][0]["lines"] = copy.deepcopy(instance["lines"])
            self.assert_accepts(instance, report)
            # Equal geometric zero-sets do not excuse false claimed H^-T coefficients.
            report["candidates"][0]["lines"][0]["abc"] = ["1", "0", "0"]
            self.assert_rejects(instance, report)

    def test_certificate_cannot_omit_repeat_or_relabel_target_records(self):
        mutations = [lambda c: c["points"].pop(), lambda c: c["points"].append(copy.deepcopy(c["points"][0])),
                     lambda c: c["points"][0].update(id="another"), lambda c: c["points"].reverse(),
                     lambda c: c["lines"].clear(), lambda c: c["lines"].append(copy.deepcopy(c["lines"][0])),
                     lambda c: c["margins"].pop(), lambda c: c["margins"].append(copy.deepcopy(c["margins"][0])),
                     lambda c: c["margins"][0].update(id="non_target"), lambda c: c["margins"].reverse(),
                     lambda c: c["snaps"].pop(), lambda c: c["snaps"].append(copy.deepcopy(c["snaps"][0])),
                     lambda c: c["ledger"].append(c["ledger"][0])]
        for mutate in mutations:
            instance, report = fixture()
            mutate(report["candidates"][0])
            self.assert_rejects(instance, report)

    def test_source_cannot_repeat_predicates_or_use_missing_references(self):
        for mutate in [lambda i: i["predicates"].append(copy.deepcopy(i["predicates"][0])),
                       lambda i: i["predicates"][0].update(point="absent"),
                       lambda i: i["predicates"][0].update(line="absent"),
                       lambda i: i["lines"][0].update(abc=["0", "0", "1"]),
                       lambda i: i["charts"].append(copy.deepcopy(i["charts"][0])),
                       lambda i: i["regions"].append(copy.deepcopy(i["regions"][0])),
                       lambda i: i["programs"].append(copy.deepcopy(i["programs"][0]))]:
            instance, report = fixture()
            mutate(instance)
            report["instance_sha256"] = digest(instance)
            self.assert_rejects(instance, report)

    def test_log_chart_requires_the_declared_one_dimensional_scene(self):
        instance, report = fixture()
        instance["points"] = [{"id": "a", "xy": ["1/4", "1/4"]}, {"id": "b", "xy": ["1/2", "3/4"]}]
        instance["lines"] = []
        instance["predicates"] = instance["predicates"][1:]
        instance["required_laws"] = ["order_x", "segment_topology"]
        instance["charts"] = [{"id": "log", "kind": "log_x", "base": "2", "exponent_min": -2, "exponent_max": -1}]
        report.update(instance_sha256=digest(instance), best=None,
                      candidates=[{"id": "log", "valid": False, "reason": "log_not_1d"}])
        self.assert_accepts(instance, report)

    def test_boolean_primitive_faces_must_bind_the_named_bits(self):
        for mode in ["missing", "duplicate", "wrong_offset", "wrong_normal", "swapped"]:
            instance, report = fixture()
            instance.update(points=[{"id": name, "xy": xy} for name, xy in [
                ("a", ["0", "0"]), ("b", ["1", "0"]), ("c", ["0", "1"]), ("d", ["1", "1"])]],
                predicates=[], lines=[{"id": "fx", "abc": ["1", "0", "-1"]},
                                      {"id": "fy", "abc": ["0", "1", "-1"]}],
                structures=[{"kind": "boolean_hull", "points": ["a", "b", "c", "d"],
                             "bits": [[0, 0], [1, 0], [0, 1], [1, 1]], "origin": ["0", "0"],
                             "basis": [["1", "0"], ["0", "1"]], "primitive_faces": ["fx", "fy"]}])
            if mode == "missing":
                del instance["structures"][0]["primitive_faces"]
            elif mode == "duplicate":
                instance["structures"][0]["primitive_faces"] = ["fx", "fx"]
            elif mode == "wrong_offset":
                instance["lines"][0]["abc"][2] = "0"
            elif mode == "wrong_normal":
                instance["lines"][0]["abc"][1] = "1"
            else:
                instance["structures"][0]["primitive_faces"] = ["fy", "fx"]
            report["instance_sha256"] = digest(instance)
            report["candidates"][0].update(points=copy.deepcopy(instance["points"]), lines=copy.deepcopy(instance["lines"]),
                margins=[], mu="1", kappa="1", grid_safe_N=1,
                snaps=[{"N": n, "failed": []} for n in instance["grid_resolutions"]])
            self.assert_rejects(instance, report)


if __name__ == "__main__":
    unittest.main()
