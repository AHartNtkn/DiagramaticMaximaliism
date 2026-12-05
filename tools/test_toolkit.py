#!/usr/bin/env python3
"""Integration tests for the unified toolkit (`tools/dm.py` and `tools/pipeline.py`)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import pipeline  # noqa: E402


class ToolkitIntegrationTests(unittest.TestCase):
    def test_semialgebraic_design_keeps_source_claim_and_counterexample(self) -> None:
        from design import run_design
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            brief = {"schema": "dm.design/1",
                     "subject": {"kind": "semialgebraic_model", "variables": ["x"],
                                 "units": {"x": "1"}, "window": {"x": ["-1", "1"]},
                                 "initial": {"x": "1"}},
                     "task": {"kind": "prove_with_edits", "claim": {">=": "x"},
                              "hypotheses": {">=": "x+1"}}}
            source = root / "input.json"
            source.write_text(json.dumps(brief))
            out = root / "output"
            report = run_design(source, out)
            self.assertEqual(report["status"], "REFUTED")
            self.assertEqual(report["verdict"]["status"], "DISPROVED")
            self.assertNotEqual(report["verdict"]["counterexample"], {"x": "1"})
            self.assertTrue((out / report["diagram"]).is_file())
            self.assertTrue((out / report["counterexample_diagram"]).is_file())
            native = json.loads((out / "root-diagram/source.json").read_text())
            self.assertEqual(native["hypotheses"], brief["task"]["hypotheses"])
            self.assertEqual(native["task"]["claim"], brief["task"]["claim"])
            self.assertTrue(all((out / name).is_file() for name in report["artifacts"]))

    def test_task_design_public_examples_and_native_audit(self) -> None:
        briefs = TOOLS_DIR / "examples" / "briefs"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for name, status in (("finite-implication", "REFUTED"), ("quadratic", "CHECKED"),
                                 ("history-undo", "CHECKED"), ("calibration", "CHECKED")):
                with self.subTest(brief=name):
                    directory = root / name
                    result = subprocess.run([sys.executable, str(TOOLS_DIR / "dm.py"), "design",
                                             str(briefs / f"{name}.json"), "--out", str(directory), "--json"],
                                            capture_output=True, text=True, check=True)
                    report = json.loads(result.stdout)
                    self.assertTrue(report["verified"])
                    self.assertEqual(report["status"], status)
                    self.assertEqual(report, json.loads((directory / "report.json").read_text()))
                    self.assertTrue(all((directory / f).is_file() for f in report["artifacts"]))
                    if name == "calibration":
                        self.assertTrue(report["comparisons"])
                    else:
                        check = subprocess.run(
                            [sys.executable, "-I", str(TOOLS_DIR / "refinement_diagrams" / "checker.py"),
                             *(str(directory / f) for f in ("input.json", "construction.json", "observations.json"))],
                            capture_output=True, text=True, check=True)
                        self.assertTrue(json.loads(check.stdout)["valid"])
                    if name == "history-undo":
                        fibre = next(f for f in report["results"][0]["fibers"] if f["target_name"] == "(1,1)")
                        self.assertEqual({(o["source_witness"], o["target"]) for o in fibre["outcomes"]},
                                         {("AB", "(1,0)"), ("BA", "(0,1)")})
            audited = subprocess.run([sys.executable, str(TOOLS_DIR / "dm.py"), "audit",
                                      str(TOOLS_DIR / "examples" / "calibration_readings.json"),
                                      "--json", "--out", str(root / "audit")], capture_output=True, text=True, check=True)
            audit = json.loads(audited.stdout)
            self.assertTrue(audit["verified"])
            self.assertEqual(audit["report"]["comparisons"],
                             json.loads((root / "calibration" / "report.json").read_text())["comparisons"])

    def test_task_design_distinguishes_obstruction_and_unsupported_handoff(self) -> None:
        from design import run_design

        examples = TOOLS_DIR / "engines" / "continuous_carrier_discovery" / "probes"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for filename, expected in (("01_circle", "UNSUPPORTED_HANDOFF"), ("06_elliptic", "NO_ELIGIBLE_CHART"),
                                       ("09_high_degree", "INCONCLUSIVE")):
                subject = json.loads((examples / f"{filename}.json").read_text())
                variables = subject["variables"]
                power = [1] + [0] * (len(variables) - 1)
                native = {"subject": subject, "window": {variables[0]: [0, 1]},
                          "tasks": [{"id": "read_axis", "observables": [[[1, power]]], "tolerance": 0}],
                          "profiles": [{"id": "coordinate", "h": 0, "sensor": "identity"}]}
                path = root / f"{filename}.json"
                path.write_text(json.dumps(native))
                result = run_design(path, root / filename)
                self.assertEqual(result["status"], expected)
                self.assertTrue(result["verified"])
                self.assertFalse(result["comparisons"])
                if expected == "NO_ELIGIBLE_CHART":
                    self.assertEqual(result["carrier_status"], "OBSTRUCTED")
                    self.assertTrue(result["obstructions"])

    def test_design_rejects_unimplemented_nested_semantics(self) -> None:
        from design import run_design

        examples = TOOLS_DIR / "examples" / "briefs"
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input.json"
            for name, location, key, value in (
                ("finite-implication", ("task", "queries", 0), "negated", True),
                ("calibration", ("task", "profiles", 0), "hidden_coordinates", ["loss"]),
                ("calibration", ("task", "tasks", 0), "relative_tolerance", True),
                ("calibration", ("task",), "search", {"unknown_budget": 1}),
                ("calibration", ("subject",), "policy", {"only_local": True}),
                ("calibration", ("subject", "equations", 0), "relation", "gt"),
                ("calibration", ("subject",), "inequalities", [{"id": "positive", "poly": [], "relation": "gt"}]),
                ("calibration", ("subject", "laws", 0), "except_at", 0),
                ("calibration", ("subject",), "operations", [{"kind": "mixture", "id": "op", "weight": 1}]),
                ("calibration", ("subject",), "symmetries", [{"kind": "linear_flow", "id": "g",
                                                              "generator": [[0, 1], [0, 0]], "period": 2}]),
                ("calibration", ("task", "tasks", 0), "observables", [{"terms": [], "except_at": 0}]),
            ):
                with self.subTest(location=location, key=key):
                    brief = json.loads((examples / f"{name}.json").read_text())
                    record = brief
                    for step in location:
                        record = record[step]
                    record[key] = value
                    source.write_text(json.dumps(brief))
                    with self.assertRaises(ValueError):
                        run_design(source, root / "invalid")
                    self.assertFalse((root / "invalid").exists())

    def test_native_reading_audit_rejects_unknown_profile_field_without_traceback(self) -> None:
        native = json.loads((TOOLS_DIR / "examples" / "calibration_readings.json").read_text())
        native["profiles"][0]["hidden_coordinates"] = ["loss"]
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary) / "brief.json"
            source.write_text(json.dumps(native))
            cmd = [sys.executable, "-B", str(TOOLS_DIR / "dm.py"), "audit", str(source)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertIn("hidden_coordinates", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_task_design_declines_unsupported_and_preserves_existing_output(self) -> None:
        from design import run_design

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "brief.json"
            brief = {"schema": "dm.design/1", "subject": {"kind": "quadratic_form", "A": [[-2]]},
                     "task": {"kind": "nonnegativity"}}
            path.write_text(json.dumps(brief))
            out = root / "result"
            report = run_design(path, out)
            self.assertEqual(report["status"], "REFUTED")
            self.assertLess(int(report["results"][0]["value"]), 0)
            with self.assertRaises(ValueError):
                run_design(path, out)
            self.assertEqual(json.loads((out / "report.json").read_text()), report)

            for task, expected in (("edit_outcomes", "INCOMPATIBLE"), ("train_human_reader", "UNSUPPORTED")):
                brief["task"] = {"kind": task}
                path.write_text(json.dumps(brief))
                result = run_design(path, root / task)
                self.assertEqual(result["status"], expected)
                self.assertFalse(result["verified"])
                self.assertFalse((root / task / "diagram.html").exists())

            brief["task"] = {"kind": "nonnegativity", "restricted_domain": "positive orthant"}
            path.write_text(json.dumps(brief))
            with self.assertRaises(ValueError):
                run_design(path, root / "invalid")
            self.assertFalse((root / "invalid").exists())

    def test_dm_doctor_all_registered_engines_present(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "doctor"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"], data)
        self.assertEqual(data["engine_count"], 123)
        self.assertEqual(data["missing_files"], [])
        self.assertTrue(all(e["entrypoint_ok"] and e["checker_ok"] for e in data["engines"]))

    def test_action_raster_examples_retain_the_justified_distinctions(self) -> None:
        script = TOOLS_DIR.parent / "docs" / "domain-problems" / "action_raster_readings.py"
        with tempfile.TemporaryDirectory() as root:
            output = Path(root) / "trial"
            subprocess.run([sys.executable, str(script), str(output)], capture_output=True, check=True)
            for display, expected in (("incidence", 3), ("color-pair", 2), ("first-row", "infinity")):
                report = json.loads((output / f"{display}-full-report.json").read_text())
                self.assertEqual(report["modes"]["cells"]["reader"]["cost"], expected)
                self.assertTrue((output / f"{display}.svg").is_file())

    def test_action_raster_names_the_source_words_on_a_noninvertible_action(self) -> None:
        script = TOOLS_DIR.parent / "docs/domain-problems/action_raster_readings.py"
        with tempfile.TemporaryDirectory() as root:
            source = Path(root) / "source.json"
            source.write_text(json.dumps({"states": ["a", "b", "c"], "commands": [
                {"name": "reset-c", "table": [0, 1, 0]}]}))
            output = Path(root) / "trial"
            subprocess.run([sys.executable, str(script), str(output), "--source", str(source),
                            "--selected", "b"], capture_output=True, check=True)
            summary = json.loads((output / "comparison.json").read_text())
            self.assertEqual(summary["row_order"], ["b", "a", "c"])
            cells = next(row for row in summary["comparisons"]
                         if row["display"] == "color-pair" and row["reading"] == "full")
            self.assertEqual(cells["cost"], "infinity")
            witnesses = cells["indistinguishable_actions"]
            self.assertEqual({tuple(row["word"]) for row in witnesses}, {(), ("reset-c",)})
            self.assertEqual({tuple(row["images"]) for row in witnesses}, {("a", "b", "c"), ("a", "b", "a")})

    def test_checked_witness_readings_survive_only_in_the_supported_media(self) -> None:
        script = TOOLS_DIR.parent / "docs/domain-problems/witness_layouts.py"
        source = TOOLS_DIR / "examples/briefs/auxiliary-witnesses.json"
        with tempfile.TemporaryDirectory() as root:
            output = Path(root) / "gallery"
            subprocess.run([sys.executable, str(script), "build", str(source), str(output),
                            "--resolution", "3"], capture_output=True, check=True)
            subprocess.run([sys.executable, str(script), "check", str(output)], capture_output=True, check=True)
            summary = json.loads((output / "readings.json").read_text())
            self.assertEqual(len(summary["families"]), 2)
            for family in summary["families"]:
                visible = {name: sum(pair["related"] is not None for pair in view["source_pairs"])
                           for name, view in family["designs"].items()}
                self.assertEqual(visible, {"Listed order": 0, "Reversed order": 0, "Incidence matrix": 15})

    def test_matrix_calculus_public_subcommands(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            evidence = Path(temporary) / "routes.json"
            cli = [sys.executable, str(TOOLS_DIR / "dm.py")]
            example = "examples/two-routes.json"
            subprocess.run([*cli, "run", "diagram_calculus", example, "--out", str(evidence)],
                           capture_output=True, check=True)
            check = subprocess.run([*cli, "check", "diagram_calculus", example, str(evidence)],
                                   capture_output=True, text=True, check=True)
            result = json.loads(check.stdout)
            self.assertTrue(result["verified"])
            self.assertFalse(result["equal"])
            self.assertEqual(result["distinguishing_input"]["left"], "off")

    def test_dm_list_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "list", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        items = json.loads(proc.stdout)
        self.assertEqual(len(items), 123)
        names = {i["name"] for i in items}
        for required in (
            "natural_correspondences",
            "selection_tracking",
            "source_interventions",
            "operation_probes",
            "pinned_readings",
            "proof_transfer",
            "replacement_diagrams",
            "visible_symmetries",
            "budgeted_motion",
            "portfolio_requirements",
            "substrate_synthesizer",
            "compositional_synthesizer",
            "compositional_carriers",
            "guarded_3d_proofs",
            "task_carrier_synthesis",
            "nonlinear_repair",
            "dragology",
            "hybrid_dragging",
            "bidirectional_lenses",
            "linked_witness_views",
            "root_coordinate_proofs",
            "task_display_discovery",
            "auxiliary_objects",
            "lattice_languages",
            "measurement_evidence",
            "affine_activity_views",
            "conservation_workspace",
            "independent_layers",
            "mixed_constraint_views",
            "construction_proofs",
            "shared_command_views",
            "action_views",
            "raster_evidence",
            "formula_edits",
            "quadratic_spatial_warrants",
            "proof_orders",
            "spatial_readings",
            "coherent_views",
            "diagram_calculus",
            "discovered_readings",
            "affine_handles",
            "prefix_gestures",
            "sonc_proofs",
            "visual_counterexamples",
            "chart_conditioning",
            "parametric_zoom",
            "algorithm_geometry",
            "functorial_diagrams",
            "probabilistic_diagrams",
            "higher_categories",
            "spectral_operators",
            "substrate_gluing",
            "homological_diagrams",
            "universal_realizability",
            "curved_symplectic",
            "symmetry_representations",
            "conic_rigidity",
            "law_enforcement",
            "multimodal_access",
            "semialgebraic_tropical",
            "concurrent_processes",
            "doctrine_coupling",
            "spatial_primitives",
            "algebraic_fields",
            "carrier_discovery",
            "interior_unification",
            "free_visual_proofs",
            "candidate_auditor",
            "multipoint_carrier_discovery",
            "symbolic_auditor",
            "interactive_repair",
            "multistep_visual_proofs",
            "algebraic_carrier_discovery",
        ):
            self.assertIn(required, names)

    def test_checked_certificates_for_native_schemas(self) -> None:
        probes = {
            "continuous_carrier_discovery": "probes/01_circle.json",
            "continuous_task_charts": "probes/01_compression_refinement.json",
            "cross_stage_composition": "probes/01_clean.json",
            "parametric_families": "probes/01_deception.json",
            "stochastic_robustness": "probes/01_lumpability_repair.json",
            "dynamic_proof_repair": "probes/01a_construction_singularity.json",
            "lemmatized_proofs_repair": "evidence/01_claim_only_spatial_incidence.request.json",
        }
        with tempfile.TemporaryDirectory() as directory:
            for route, probe in probes.items():
                with self.subTest(route=route):
                    source = TOOLS_DIR / "engines" / route / probe
                    proc = subprocess.run(
                        [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(source),
                         "--out", directory, "--json"], capture_output=True, text=True,
                    )
                    self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
                    data = json.loads(proc.stdout)
                    self.assertEqual(data["route"], route)
                    self.assertTrue(data["verified"], data["checker"])
                    saved = Path(directory) / f"{route}_result.json"
                    self.assertEqual(json.loads(saved.read_text()), data["report"])

    def test_checked_inconclusive_and_invalid_input(self) -> None:
        engine = TOOLS_DIR / "engines" / "lemmatized_proofs_repair"
        source = engine / "evidence" / "09_topology_inconclusive_control.request.json"
        cmd = [sys.executable, str(TOOLS_DIR / "dm.py")]
        checked = subprocess.run(cmd + ["audit", str(source), "--json"], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        result = json.loads(checked.stdout)
        self.assertTrue(result["verified"])
        self.assertEqual(result["report"]["status"], "INCONCLUSIVE")
        with tempfile.TemporaryDirectory() as directory:
            workbench = Path(directory) / "example.html"
            build = subprocess.run(cmd + ["build", str(source), "-o", str(workbench)],
                                   capture_output=True, text=True)
            self.assertNotEqual(build.returncode, 0)
            self.assertIn("dm.py audit", build.stderr)
            self.assertFalse(workbench.exists())
            invalid = Path(directory) / "invalid.json"
            invalid.write_text('{"schema":"q115-v1", "parameters":[]}', encoding="utf-8")
            failure = subprocess.run(cmd + ["audit", str(invalid), "--out", directory],
                                     capture_output=True, text=True)
            self.assertNotEqual(failure.returncode, 0)
            self.assertFalse((Path(directory) / "dynamic_proof_repair_result.json").exists())

    def test_audit_scene_geometry_collision_and_preconditioning(self) -> None:
        # Coincident points fail D2 well-posedness (Q69)
        colliding = {
            "geometry": {
                "nodes": [
                    {"key": "a", "x": 0, "y": 0},
                    {"key": "b", "x": 0, "y": 0},
                    {"key": "c", "x": 10, "y": 0},
                ],
                "cells": [],
            }
        }
        res_col = pipeline.audit_scene_geometry(colliding)
        self.assertFalse(res_col["d2_well_posed"])
        self.assertEqual(res_col["collision_pairs"], 1)
        self.assertEqual(res_col["voronoi_margin"], 0.0)

        # Stretched 10:1 grid improves strictly under lawful affine preconditioning (Q75)
        stretched = {
            "geometry": {
                "nodes": [
                    {"key": "a", "x": 0, "y": 0},
                    {"key": "b", "x": 100, "y": 0},
                    {"key": "c", "x": 0, "y": 10},
                    {"key": "d", "x": 100, "y": 10},
                ],
                "cells": [],
            }
        }
        res_str = pipeline.audit_scene_geometry(stretched)
        self.assertTrue(res_str["d2_well_posed"])
        self.assertEqual(res_str["collision_pairs"], 0)
        self.assertAlmostEqual(res_str["normalized_margin"], 0.1, places=5)
        self.assertAlmostEqual(res_str["preconditioned_margin"], 1.0, places=5)
        self.assertAlmostEqual(res_str["preconditioning_gain"], 10.0, places=4)

    def test_pipeline_q59_split_retraction_category(self) -> None:
        inp = TOOLS_DIR / "substrate_synthesizer" / "inputs" / "transfer_05.json"
        rep = pipeline.run_pipeline(inp, engine_name="q59", verify=True)
        self.assertTrue(rep["verified"])
        self.assertGreaterEqual(rep["scene_count"], 3)
        self.assertEqual(rep["qualifying_d2_well_posed_count"], rep["scene_count"])
        self.assertTrue(len(rep["joint_pareto_scene_ids"]) >= 1)
        by_id = {s["scene_id"]: s for s in rep["scenes"]}
        self.assertEqual(by_id[3]["absorption"]["absorbed_laws"], 4)
        self.assertGreater(by_id[3]["geometry_audit"]["preconditioning_gain"], 2.0)

    def test_pipeline_q55_loop5_latin(self) -> None:
        inp = TOOLS_DIR / "substrate_synthesizer" / "inputs" / "loop5.json"
        rep = pipeline.run_pipeline(inp, engine_name="q55", verify=True)
        self.assertTrue(rep["verified"])
        self.assertGreaterEqual(rep["scene_count"], 2)
        by_carrier = {s["carrier"]: s for s in rep["scenes"]}
        self.assertIn("latin_table", by_carrier)
        self.assertTrue(by_carrier["latin_table"]["absorption"]["qualifies"])
        self.assertGreaterEqual(by_carrier["latin_table"]["absorption"]["absorbed_laws"], 1)
        self.assertTrue(by_carrier["latin_table"]["geometry_audit"]["d2_well_posed"])

    def test_pipeline_exact_law_set_incomparability(self) -> None:
        # Distinct law sets {L1, L2} vs {L3} must remain Pareto-incomparable (never compared by count)
        rows = [
            {
                "scene_id": "many_laws",
                "absorption": {"qualifies": True, "absorbed_laws": 2, "absorbed_law_set": ["L1", "L2"]},
                "geometry_audit": {
                    "d2_well_posed": True,
                    "preconditioned_margin_sq": "1/3",
                    "point_count": 4,
                },
            },
            {
                "scene_id": "other_law",
                "absorption": {"qualifies": True, "absorbed_laws": 1, "absorbed_law_set": ["L3"]},
                "geometry_audit": {
                    "d2_well_posed": True,
                    "preconditioned_margin_sq": "333333/1000000",
                    "point_count": 4,
                },
            },
            {
                "scene_id": "strictly_dominated",
                "absorption": {"qualifies": True, "absorbed_laws": 1, "absorbed_law_set": ["L1"]},
                "geometry_audit": {
                    "d2_well_posed": True,
                    "preconditioned_margin_sq": "333333/1000000",
                    "point_count": 4,
                },
            },
        ]
        front = pipeline._pareto_nondominated(rows)
        self.assertEqual(front, ["many_laws", "other_law"])

    def test_audit_mixing_hull_bundle(self) -> None:
        spec_path = TOOLS_DIR / "examples" / "mixing_hull_audit.json"
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(spec_path), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["verified"])
        self.assertEqual(data["route"], "fixed_candidate_auditor")

        audits = {a["id"]: a for a in data["report"]["audits"]}
        bad = audits["mixing_defective"]
        good = audits["mixing_sound"]

        # Bug 1: unwarranted cue on off-diagonal outside corners
        self.assertEqual(len(bad["cues"][0]["warrant_bad"]), 2)
        self.assertTrue(len(bad["cues"][0]["refutations"]) >= 1)
        self.assertEqual(good["cues"][0]["warrant_bad"], [])

        # Bug 2: non-commuting summary_pane repair vs commuting repair
        self.assertEqual(bad["coupling"]["views"][0]["status"], "fail")
        self.assertEqual(good["coupling"]["views"][0]["status"], "pass")

        # Bug 3: coarse grid collision on defective vs adequate grid on sound
        bad_mods = {m["id"]: m for m in bad["modalities"]}
        good_mods = {m["id"]: m for m in good["modalities"]}
        self.assertFalse(bad_mods["grid"]["adequate"])
        self.assertTrue(good_mods["grid"]["adequate"])
        self.assertEqual(bad["conditioning"]["grid_margin"]["value"], "0")
        self.assertEqual(good["conditioning"]["grid_margin"]["value"], "1")

        # Exact 21-axis comparison certifies mixing_sound dominates mixing_defective
        comp = data["report"]["comparisons"][0]
        self.assertEqual(comp["verdict"], "right_dominates")

    def test_audit_rejects_floats_in_exact_specs(self) -> None:
        import tempfile
        import audit as dm_audit

        bad_doc = '{"schema":"dm.candidate/1","id":"f","space":{"axes":[[0,0.5]]},"semantic":["x0"],"task":["x0"],"observation":["x0"]}'
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "float_spec.json"
            p.write_text(bad_doc, encoding="utf-8")
            with self.assertRaises(dm_audit.AuditSpecError):
                dm_audit.run_audit(p)

    def test_audit_auto_routes_visual_proof_and_carrier_discovery(self) -> None:
        vp_probe = TOOLS_DIR / "engines" / "free_visual_proofs" / "probes" / "midpoint.json"
        vp_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(vp_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        vp_data = json.loads(vp_proc.stdout)
        self.assertTrue(vp_data["verified"])
        self.assertEqual(vp_data["route"], "free_visual_proofs")
        self.assertEqual(vp_data["checker"]["verdict"], "CERTIFIED_FREE_THEOREM")

        cd_probe = TOOLS_DIR / "engines" / "carrier_discovery" / "probes" / "01_rectangular.spec.json"
        cd_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(cd_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        cd_data = json.loads(cd_proc.stdout)
        self.assertTrue(cd_data["verified"])
        self.assertEqual(cd_data["route"], "carrier_discovery")
        self.assertEqual(cd_data["checker"]["pareto_points"], 6)

    def test_audit_auto_routes_multipoint_and_symbolic(self) -> None:
        mp_probe = TOOLS_DIR / "engines" / "multipoint_carrier_discovery" / "probes" / "p001.json"
        mp_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(mp_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        mp_data = json.loads(mp_proc.stdout)
        self.assertTrue(mp_data["verified"])
        self.assertEqual(mp_data["route"], "multipoint_carrier_discovery")
        self.assertEqual(mp_data["checker"]["profiles"], 31)

        sym_probe = TOOLS_DIR / "engines" / "symbolic_auditor" / "probes" / "04-premise-synthesis.json"
        sym_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(sym_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        sym_data = json.loads(sym_proc.stdout)
        self.assertTrue(sym_data["verified"])
        self.assertEqual(sym_data["route"], "symbolic_auditor")
        self.assertEqual(sym_data["checker"]["status"], "ACCEPTED_CERTIFICATE")

    def test_audit_ergonomic_continuous_and_proof_specs(self) -> None:
        proof_spec = TOOLS_DIR / "examples" / "metric_positivity_proof.json"
        pr_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(proof_spec), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        pr_data = json.loads(pr_proc.stdout)
        self.assertTrue(pr_data["verified"])
        proofs = {p["id"]: p for p in pr_data["report"]["result"]["proofs"]}
        self.assertEqual(proofs["with_positive_metric"]["status"], "CERTIFIED_FREE_THEOREM")
        self.assertEqual(proofs["with_positive_metric"]["minimal_supports"], [["metric_nonnegative"]])
        self.assertEqual(proofs["without_metric_axiom"]["status"], "REJECTED_INSUFFICIENT_SUBSTRATE")

        cont_spec = TOOLS_DIR / "examples" / "mixing_hull_continuous_audit.json"
        ct_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(cont_spec), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        ct_data = json.loads(ct_proc.stdout)
        self.assertTrue(ct_data["verified"])
        audits = {a["id"]: a for a in ct_data["report"]["result"]["audits"]}
        bad = audits["orbitope_defective"]
        good = audits["orbitope_sound"]
        bad_cues = {c["id"]: c for c in bad["cues"]}
        good_cues = {c["id"]: c for c in good["cues"]}
        self.assertFalse(bad_cues["positive_mixture_cue"]["warrant"]["holds"])
        self.assertTrue(good_cues["positive_mixture_cue"]["warrant"]["holds"])
        self.assertFalse(bad["views"][0]["commutes"])
        self.assertTrue(good["views"][0]["commutes"])
        self.assertEqual(ct_data["report"]["result"]["comparisons"][0]["verdict"], "right_dominates")

    def test_audit_auto_routes_repair_multistep_and_algebraic(self) -> None:
        rep_probe = TOOLS_DIR / "engines" / "interactive_repair" / "probes" / "finite_02_fiber.json"
        rep_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(rep_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        rep_data = json.loads(rep_proc.stdout)
        self.assertTrue(rep_data["verified"])
        self.assertEqual(rep_data["route"], "interactive_repair")
        self.assertEqual(rep_data["report"]["status"], "tradeoff_only")

        ms_probe = TOOLS_DIR / "engines" / "multistep_visual_proofs" / "evidence" / "probes" / "01-projection-depth2.json"
        ms_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(ms_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        ms_data = json.loads(ms_proc.stdout)
        self.assertTrue(ms_data["verified"])
        self.assertEqual(ms_data["route"], "multistep_visual_proofs")
        self.assertEqual(ms_data["report"]["status"], "PROVED")

        alg_probe = TOOLS_DIR / "engines" / "algebraic_carrier_discovery" / "probes" / "s4.spec.json"
        alg_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(alg_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        alg_data = json.loads(alg_proc.stdout)
        self.assertTrue(alg_data["verified"])
        self.assertEqual(alg_data["route"], "algebraic_carrier_discovery")
        self.assertTrue(alg_data["checker"]["verified"])
        self.assertIn("groups:0", alg_data["report"]["frontier"])
        g0 = alg_data["report"]["families"]["groups"]["candidates"][0]
        self.assertEqual(g0["family"], "permutation")
        self.assertEqual(g0["dimension"], 4)

    def test_build_interactive_workbenches(self) -> None:
        import re
        import shutil
        import tempfile

        # (spec_path, expected_mode, expected_route, repair_flag)
        cases = [
            (TOOLS_DIR / "examples" / "mixing_hull_audit.json", "finite_workbench", "fixed_candidate_auditor", False),
            (TOOLS_DIR / "examples" / "mixing_hull_audit.json", "finite_workbench", "interactive_repair", True),
            (TOOLS_DIR / "engines" / "interactive_repair" / "probes" / "finite_02_fiber.json", "finite_workbench", "interactive_repair", False),
            (TOOLS_DIR / "examples" / "mixing_hull_continuous_audit.json", "continuous_workbench", "symbolic_auditor", False),
            (TOOLS_DIR / "engines" / "multistep_visual_proofs" / "evidence" / "probes" / "01-projection-depth2.json", "proof_dag_workbench", "multistep_visual_proofs", False),
            (TOOLS_DIR / "engines" / "algebraic_carrier_discovery" / "probes" / "fano.spec.json", "algebraic_carrier_workbench", "algebraic_carrier_discovery", False),
            (TOOLS_DIR / "engines" / "algebraic_carrier_discovery" / "probes" / "s4.spec.json", "algebraic_carrier_workbench", "algebraic_carrier_discovery", False),
            (TOOLS_DIR / "engines" / "compositional_carriers" / "probes" / "symmetry_on_boolean.json", "compositional_workbench", "compositional_carriers", False),
            (TOOLS_DIR / "engines" / "compositional_carriers" / "probes" / "greedy_cycle.json", "compositional_workbench", "compositional_carriers", False),
            (TOOLS_DIR / "engines" / "guarded_3d_proofs" / "evidence" / "reciprocal_guarded.request.json", "guarded_3d_workbench", "guarded_3d_proofs", False),
            (TOOLS_DIR / "engines" / "guarded_3d_proofs" / "evidence" / "paraboloid_graph.request.json", "guarded_3d_workbench", "guarded_3d_proofs", False),
            (TOOLS_DIR / "engines" / "task_carrier_synthesis" / "probes" / "02-three-media.json", "task_carrier_workbench", "task_carrier_synthesis", False),
            (TOOLS_DIR / "engines" / "task_carrier_synthesis" / "probes" / "03-modality-flip.json", "task_carrier_workbench", "task_carrier_synthesis", False),
            (TOOLS_DIR / "engines" / "task_carrier_synthesis" / "probes" / "04-linked.json", "task_carrier_workbench", "task_carrier_synthesis", False),
            (TOOLS_DIR / "engines" / "nonlinear_repair" / "probes" / "01_disk.json", "nonlinear_repair_workbench", "nonlinear_repair", False),
            (TOOLS_DIR / "engines" / "nonlinear_repair" / "probes" / "02_folded_view.json", "nonlinear_repair_workbench", "nonlinear_repair", False),
            (TOOLS_DIR / "engines" / "nonlinear_repair" / "probes" / "03_curved_cue.json", "nonlinear_repair_workbench", "nonlinear_repair", False),
        ]

        dom_harness = r"""
const fs = require("fs");
const vm = require("vm");
const html = fs.readFileSync(process.argv[2], "utf8");
const mPay = html.match(/<script id="dm-payload" type="application\/json">([\s\S]*?)<\/script>/);
const mJs = html.match(/<script>([\s\S]*?)<\/script>/);
if (!mPay || !mJs) throw new Error("Missing embedded payload or workbench script");
const payloadText = mPay[1].replace(/<\\\//g, "</");

class MockNode {
  constructor(tag, ns) {
    this.tagName = tag.toUpperCase();
    this.ns = ns || null;
    this.attrs = {};
    this.children = [];
    this.listeners = {};
    this._text = "";
    this.className = "";
    this.value = "";
    this.selected = false;
  }
  setAttribute(k, v) { this.attrs[k] = String(v); if (k === "value") this.value = String(v); }
  getAttribute(k) { return this.attrs[k] ?? null; }
  appendChild(c) { this.children.push(c); return c; }
  addEventListener(ev, fn) { (this.listeners[ev] = this.listeners[ev] || []).push(fn); }
  setPointerCapture() {}
  getBoundingClientRect() { return { left: 0, top: 0, width: 620, height: 430 }; }
  set innerHTML(v) { this.children = []; this._text = String(v); }
  get innerHTML() { return this._text; }
  set textContent(v) { this._text = String(v); }
  get textContent() { return this._text + this.children.map(c => c.textContent).join(" "); }
  dispatch(ev, evtObj) {
    for (const fn of (this.listeners[ev] || []).slice()) {
      fn(evtObj || { target: this, clientX: 240, clientY: 180, pointerId: 1 });
    }
  }
}

const payloadEl = new MockNode("script");
payloadEl.textContent = payloadText;
const toolbar = new MockNode("div");
const root = new MockNode("main");

const document = {
  getElementById(id) {
    if (id === "dm-payload") return payloadEl;
    if (id === "dm-toolbar") return toolbar;
    if (id === "dm-root") return root;
    return null;
  },
  createElement(tag) { return new MockNode(tag); },
  createElementNS(ns, tag) { return new MockNode(tag, ns); },
  createTextNode(txt) { const n = new MockNode("#text"); n.textContent = String(txt); return n; },
};

const ctx = vm.createContext({
  document, console, Math, Number, String, Array, Object, Map, Set, JSON,
  Boolean, RegExp, parseFloat, parseInt, isNaN, isFinite,
});
vm.runInContext(mJs[1], ctx);

function findTags(node, tag, acc = []) {
  if (node.tagName === tag) acc.push(node);
  for (const c of node.children) findTags(c, tag, acc);
  return acc;
}

const initSvgs = findTags(root, "SVG").length;
const initButtons = findTags(toolbar, "BUTTON").length;
const initText = toolbar.textContent + " " + root.textContent;

// Click every toolbar button and verify zero runtime errors
for (let i = 0; i < initButtons; i++) {
  const btns = findTags(toolbar, "BUTTON");
  if (i < btns.length) btns[i].dispatch("click");
}
// Exercise range sliders and select controls
for (const inp of findTags(toolbar, "INPUT")) {
  inp.value = "0.5";
  inp.dispatch("input", { target: inp });
}
for (const sel of findTags(root, "SELECT")) {
  if (sel.children.length > 1) {
    sel.value = sel.children[1].attrs.value || "1";
    sel.dispatch("change", { target: sel });
  }
}
// Exercise pointer dragging on the primary SVG stage
const svgsAfter = findTags(root, "SVG");
if (svgsAfter.length > 0) {
  const s = svgsAfter[0];
  s.dispatch("pointerdown", { clientX: 200, clientY: 160, pointerId: 1 });
  s.dispatch("pointermove", { clientX: 270, clientY: 220, pointerId: 1 });
  s.dispatch("pointerup", { clientX: 270, clientY: 220, pointerId: 1 });
}

console.log(JSON.stringify({
  svgs: initSvgs,
  buttons: initButtons,
  svgsAfter: svgsAfter.length,
  renderedText: initText,
}));
"""

        has_node = shutil.which("node") is not None
        seen_routes: set[str] = set()
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            harness_path = tmp_dir / "dom_harness.js"
            harness_path.write_text(dom_harness, encoding="utf-8")

            for idx, (spec_path, exp_mode, exp_route, repair_flag) in enumerate(cases):
                out_html = tmp_dir / f"wb_{idx}.html"
                cmd = [sys.executable, str(TOOLS_DIR / "dm.py"), "build", str(spec_path), "-o", str(out_html), "--json"]
                if repair_flag:
                    cmd.append("--repair")
                proc = subprocess.run(cmd, capture_output=True, text=True, check=True)
                meta = json.loads(proc.stdout)
                self.assertTrue(meta["verified"], msg=f"unverified build for {spec_path}")
                self.assertEqual(meta["mode"], exp_mode)
                self.assertEqual(meta["route"], exp_route)
                self.assertTrue(out_html.is_file())
                seen_routes.add(exp_route)

                text = out_html.read_text(encoding="utf-8")
                self.assertNotIn("sha256", text.lower())
                m_hdr = re.search(r"<header>(.*?)</header>", text, re.S)
                self.assertIsNotNone(m_hdr)
                self.assertEqual(re.findall(r"\b[Qq]\d+\b", m_hdr.group(1)), [], msg=f"Ticket ID leaked into UI header for {spec_path}")

                m_pay = re.search(r'<script id="dm-payload" type="application/json">(.*?)</script>', text, re.S)
                self.assertIsNotNone(m_pay)
                payload = json.loads(m_pay.group(1).replace("<\\/", "</"))
                self.assertTrue(payload["verified"])
                if exp_mode in ("finite_workbench", "continuous_workbench", "algebraic_carrier_workbench", "compositional_workbench", "task_carrier_workbench"):
                    self.assertGreater(len(payload["candidates"]), 0)
                if repair_flag:
                    self.assertGreaterEqual(len(payload["candidates"]), 2)
                    self.assertEqual(payload["candidates"][1]["defects"], [])
                if exp_mode == "guarded_3d_workbench":
                    self.assertGreater(len(payload["branches"]), 0)
                    if spec_path.name == "paraboloid_graph.request.json":
                        self.assertTrue(payload["has_3d"])
                        self.assertTrue(payload["uses_paraboloid"])
                if exp_mode == "nonlinear_repair_workbench":
                    self.assertGreater(len(payload["plans"]), 0)
                    self.assertIsNotNone(payload["geometry"])

                if has_node:
                    scripts = re.findall(r"<script>(.*?)</script>", text, re.S)
                    self.assertEqual(len(scripts), 1)
                    js_file = tmp_dir / f"wb_{idx}.js"
                    js_file.write_text(scripts[0], encoding="utf-8")
                    chk = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
                    self.assertEqual(chk.returncode, 0, msg=chk.stderr)

                    dom = subprocess.run(["node", str(harness_path), str(out_html)], capture_output=True, text=True)
                    self.assertEqual(dom.returncode, 0, msg=f"Headless DOM failure for {spec_path}: {dom.stderr}")
                    dom_out = json.loads(dom.stdout)
                    self.assertGreaterEqual(dom_out["svgs"], 1, msg=f"No SVG rendered for {spec_path}")
                    self.assertGreaterEqual(dom_out["svgsAfter"], 1, msg=f"SVG lost after interaction for {spec_path}")
                    self.assertEqual(
                        re.findall(r"\b[Qq]\d+\b", dom_out["renderedText"]),
                        [],
                        msg=f"Ticket ID leaked into rendered DOM text for {spec_path}",
                    )

        self.assertEqual(
            seen_routes,
            {
                "fixed_candidate_auditor",
                "interactive_repair",
                "symbolic_auditor",
                "multistep_visual_proofs",
                "algebraic_carrier_discovery",
                "compositional_carriers",
                "guarded_3d_proofs",
                "task_carrier_synthesis",
                "nonlinear_repair",
            },
        )

    def test_audit_auto_routes_compositional_guarded_task_nonlinear(self) -> None:
        comp_probe = TOOLS_DIR / "engines" / "compositional_carriers" / "probes" / "symmetry_on_boolean.json"
        comp_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(comp_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        comp_data = json.loads(comp_proc.stdout)
        self.assertTrue(comp_data["verified"])
        self.assertEqual(comp_data["route"], "compositional_carriers")

        g3d_probe = TOOLS_DIR / "engines" / "guarded_3d_proofs" / "evidence" / "reciprocal_guarded.request.json"
        g3d_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(g3d_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        g3d_data = json.loads(g3d_proc.stdout)
        self.assertTrue(g3d_data["verified"])
        self.assertEqual(g3d_data["route"], "guarded_3d_proofs")
        self.assertEqual(g3d_data["report"]["status"], "PROVED")

        task_probe = TOOLS_DIR / "engines" / "task_carrier_synthesis" / "probes" / "02-three-media.json"
        task_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(task_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        task_data = json.loads(task_proc.stdout)
        self.assertTrue(task_data["verified"])
        self.assertEqual(task_data["route"], "task_carrier_synthesis")

        nl_probe = TOOLS_DIR / "engines" / "nonlinear_repair" / "probes" / "01_disk.json"
        nl_proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "audit", str(nl_probe), "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        nl_data = json.loads(nl_proc.stdout)
        self.assertTrue(nl_data["verified"])
        self.assertEqual(nl_data["route"], "nonlinear_repair")
        self.assertEqual(nl_data["report"]["status"], "CERTIFIED")


if __name__ == "__main__":
    unittest.main()
