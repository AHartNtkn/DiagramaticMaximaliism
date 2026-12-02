#!/usr/bin/env python3
"""Integration tests for the unified toolkit (`tools/dm.py` and `tools/pipeline.py`)."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import pipeline  # noqa: E402


class ToolkitIntegrationTests(unittest.TestCase):
    def test_dm_doctor_all_43_engines_present(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "doctor"],
            capture_output=True,
            text=True,
            check=True,
        )
        data = json.loads(proc.stdout)
        self.assertTrue(data["ok"], data)
        self.assertEqual(data["engine_count"], 43)
        self.assertEqual(data["missing_files"], [])
        self.assertTrue(all(e["entrypoint_ok"] and e["checker_ok"] for e in data["engines"]))

    def test_dm_list_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(TOOLS_DIR / "dm.py"), "list", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        items = json.loads(proc.stdout)
        self.assertEqual(len(items), 43)
        names = {i["name"] for i in items}
        for required in (
            "substrate_synthesizer",
            "compositional_synthesizer",
            "dragology",
            "hybrid_dragging",
            "bidirectional_lenses",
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
        ):
            self.assertIn(required, names)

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
        self.assertTrue(rep["isolated_checker_verified"])
        self.assertGreaterEqual(rep["scene_count"], 3)
        self.assertEqual(rep["qualifying_d2_well_posed_count"], rep["scene_count"])
        self.assertTrue(len(rep["joint_pareto_scene_ids"]) >= 1)
        # Scene 3 (full 4-law absorption) exhibits measurable Q75 affine preconditioning gain > 2.0
        by_id = {s["scene_id"]: s for s in rep["scenes"]}
        self.assertEqual(by_id[3]["absorption"]["absorbed_laws"], 4)
        self.assertGreater(by_id[3]["geometry_audit"]["preconditioning_gain"], 2.0)

    def test_pipeline_q55_loop5_latin(self) -> None:
        inp = TOOLS_DIR / "substrate_synthesizer" / "inputs" / "loop5.json"
        rep = pipeline.run_pipeline(inp, engine_name="q55", verify=True)
        self.assertTrue(rep["isolated_checker_verified"])
        self.assertGreaterEqual(rep["scene_count"], 2)
        by_carrier = {s["carrier"]: s for s in rep["scenes"]}
        self.assertIn("latin_table", by_carrier)
        self.assertTrue(by_carrier["latin_table"]["absorption"]["qualifies"])
        self.assertGreaterEqual(by_carrier["latin_table"]["absorption"]["absorbed_laws"], 1)
        self.assertTrue(by_carrier["latin_table"]["geometry_audit"]["d2_well_posed"])


if __name__ == "__main__":
    unittest.main()
