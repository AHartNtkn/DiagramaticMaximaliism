#!/usr/bin/env python3
"""Unified CLI for the Diagrammatic Maximalism toolkit (`tools/`).

Provides one discoverable entry point across all live tools, integrated
research engines (`tools/engines/`), and the cross-module synthesis-to-
conditioning pipeline (`tools/pipeline.py`).
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

if __package__:
    from . import cad_catalog, subject_workspace
else:
    import cad_catalog
    import subject_workspace

TOOLS_DIR = Path(__file__).resolve().parent
ENGINES_DIR = TOOLS_DIR / "engines"


@dataclass(frozen=True)
class EngineSpec:
    name: str
    stage: str
    origin: str
    rel_dir: str
    entrypoint: str
    checker: str | None
    test_cmd: tuple[str, ...]
    optional_deps: tuple[str, ...]
    summary: str
    checker_args: tuple[str, ...] = ()
    entry_args: tuple[str, ...] = ()


REGISTRY: tuple[EngineSpec, ...] = (
    EngineSpec(
        name="lattice_mark_design",
        stage="Discovery & Synthesis",
        origin="Q162",
        rel_dir="engines/lattice_mark_design",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive necessary mark meanings and an organization for cooperating lattice operations",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="staged_records",
        stage="Discovery & Synthesis",
        origin="Q163",
        rel_dir="engines/staged_records",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive the bounded record and the later action it permits on one changing specimen",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="proof_interfaces",
        stage="Visual Proofs & Counterexamples",
        origin="Q164",
        rel_dir="engines/proof_interfaces",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive which evidence to expose and return a native proof for the requested use",
        checker_args=("check",),
    ),
    EngineSpec(
        name="observable_formulas",
        stage="Visual Proofs & Counterexamples",
        origin="Q166",
        rel_dir="engines/observable_formulas",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Compile quantified observations and recover a sufficient native witness or an access obstruction",
        checker_args=("check",),
    ),
    EngineSpec(
        name="purpose_encounters",
        stage="Discovery & Synthesis",
        origin="Q167",
        rel_dir="engines/purpose_encounters",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Find useful constructions and lost native readings, then decide whether to combine them or ask",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="calibration_transport",
        stage="Discovery & Synthesis",
        origin="Q168",
        rel_dir="engines/calibration_transport",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive what a calibration in one graphical medium warrants in another",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="path_permissions",
        stage="Discovery & Synthesis",
        origin="Q169",
        rel_dir="engines/path_permissions",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive which moves, reversals and comparisons a path drawing may license",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="witness_adapters",
        stage="Discovery & Synthesis",
        origin="Q170",
        rel_dir="engines/witness_adapters",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive a cut or route representation and decode actual returned witnesses",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="public_notations",
        stage="Discovery & Synthesis",
        origin="Q171",
        rel_dir="engines/public_notations",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive a notation that independent authors can compose and read from the page",
        checker_args=("check",),
    ),
    EngineSpec(
        name="cooperating_marks",
        stage="Discovery & Synthesis",
        origin="Q162",
        rel_dir="engines/cooperating_marks",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive messages that implement a coupled operation and decode them at the native registers",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="destructive_inspections",
        stage="Discovery & Synthesis",
        origin="Q163",
        rel_dir="engines/destructive_inspections",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive what must be observed and retained before a destructive reading",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="continuation_assertions",
        stage="Visual Proofs & Counterexamples",
        origin="Q164",
        rel_dir="engines/continuation_assertions",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive continuation tests and read their distinguishing native actions",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="repair_interpretations",
        stage="Discovery & Synthesis",
        origin="Q165",
        rel_dir="engines/repair_interpretations",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive alternative quotient meanings and compare their native uses",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="model_inferences",
        stage="Visual Proofs & Counterexamples",
        origin="Q166",
        rel_dir="engines/model_inferences",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive uniform comparison marks with guards and pointed countermodels",
        checker_args=("check",),
    ),
    EngineSpec(
        name="operation_summaries",
        stage="Discovery & Synthesis",
        origin="Q167",
        rel_dir="engines/operation_summaries",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Find small executable summaries and the least native state needed to realize them",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="inspection_calibration",
        stage="Discovery & Synthesis",
        origin="Q168",
        rel_dir="engines/inspection_calibration",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive a calibration trial and compare the repairs its outcomes warrant",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="native_path_spaces",
        stage="Discovery & Synthesis",
        origin="Q169",
        rel_dir="engines/native_path_spaces",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive positions and return native witnesses for legal routes",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="reader_operations",
        stage="Discovery & Synthesis",
        origin="Q155",
        rel_dir="engines/reader_operations",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive register meanings and independent local operations on marks",
        checker_args=("check",),
    ),
    EngineSpec(
        name="redraw_inspections",
        stage="Discovery & Synthesis",
        origin="Q156",
        rel_dir="engines/redraw_inspections",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive which aggregate readings survive splitting and reordering",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="subject_activities",
        stage="Discovery & Synthesis",
        origin="Q157",
        rel_dir="engines/subject_activities",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive activities and decide which can share an accessible display",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="view_dictionaries",
        stage="Discovery & Synthesis",
        origin="Q158",
        rel_dir="engines/view_dictionaries",
        entrypoint="engine.py",
        checker="engine.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Reconstruct joint interpretations across independently named views",
        entry_args=("derive",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="auxiliary_assertions",
        stage="Visual Proofs & Counterexamples",
        origin="Q159",
        rel_dir="engines/auxiliary_assertions",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive reusable equations or congruences from native premises and operations",
        checker_args=("check",),
    ),
    EngineSpec(
        name="joint_choices",
        stage="Discovery & Synthesis",
        origin="Q160",
        rel_dir="engines/joint_choices",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Find compatible plural selections and retain a chosen branch through motion",
        checker_args=("check",),
    ),
    EngineSpec(
        name="refinement_readings",
        stage="Discovery & Synthesis",
        origin="Q161",
        rel_dir="engines/refinement_readings",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Choose and replay refinements that warrant a native answer",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="representative_arguments",
        stage="Visual Proofs & Counterexamples",
        origin="Q148",
        rel_dir="engines/representative_arguments",
        entrypoint="engine.py",
        checker="engine.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=("sympy",),
        summary="Derive compatible witness panels or a positive evaluation argument",
        entry_args=("draw",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="compatible_choices",
        stage="Discovery & Synthesis",
        origin="Q149",
        rel_dir="engines/compatible_choices",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=("sympy",),
        summary="Construct compatible selections or exhibit a relation obstructing them",
        checker_args=("check",),
    ),
    EngineSpec(
        name="instance_languages",
        stage="Discovery & Synthesis",
        origin="Q150",
        rel_dir="engines/instance_languages",
        entrypoint="engine.py",
        checker="engine.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive threshold marks and group them into a minimum number of rulers",
        entry_args=("design",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="visual_relationships",
        stage="Discovery & Synthesis",
        origin="Q151",
        rel_dir="engines/visual_relationships",
        entrypoint="derive.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Discover combinations of measurements that warrant a reading and price the inspections",
    ),
    EngineSpec(
        name="design_clarifications",
        stage="Discovery & Synthesis",
        origin="Q152",
        rel_dir="engines/design_clarifications",
        entrypoint="design.py",
        checker="design.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive questions about intended use and stop when one design supports the answers",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="open_deductions",
        stage="Visual Proofs & Counterexamples",
        origin="Q153",
        rel_dir="engines/open_deductions",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive what a graphical fragment must expose for legal substitution",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="selection_identities",
        stage="Discovery & Synthesis",
        origin="Q154",
        rel_dir="engines/selection_identities",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive bookmark identities and native questions separating two records",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="source_interventions",
        stage="Discovery & Synthesis",
        origin="Q147",
        rel_dir="engines/source_interventions",
        entrypoint="design.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Compile named changes in an ordered calculation into editable interval cards and native evidence",
    ),
    EngineSpec(
        name="selection_tracking",
        stage="Interaction & Dynamics",
        origin="Q146",
        rel_dir="engines/selection_tracking",
        entrypoint="workbench.py",
        checker="workbench.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Plan observations that preserve a selection through hidden moves and recover compatible histories",
        checker_args=("check",),
    ),
    EngineSpec(
        name="natural_correspondences",
        stage="Visual Proofs & Counterexamples",
        origin="Q145",
        rel_dir="engines/natural_correspondences",
        entrypoint="engine.py",
        checker="engine.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Pair native items through label identifications or show incompatible partners",
        entry_args=("build",),
        checker_args=("check",),
    ),
    EngineSpec(
        name="operation_probes",
        stage="Discovery & Synthesis",
        origin="Q144",
        rel_dir="engines/operation_probes",
        entrypoint="producer.py",
        checker="producer.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=("sympy",),
        summary="Discover faithful probes on which algebraic operations can be drawn and composed",
        checker_args=("check",),
    ),
    EngineSpec(
        name="pinned_readings",
        stage="Discovery & Synthesis",
        origin="Q143",
        rel_dir="engines/pinned_readings",
        entrypoint="engine.py",
        checker="engine.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=("sympy",),
        summary="Show whether a reading is forced, fixed on one component, or movable under the selected pins",
        checker_args=("check",),
    ),
    EngineSpec(
        name="proof_transfer",
        stage="Visual Proofs & Counterexamples",
        origin="Q142",
        rel_dir="engines/proof_transfer",
        entrypoint="exchange.py",
        checker="exchange.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive exchange regions, transfer their proof and inspect a blocked combination",
        checker_args=("check",),
    ),
    EngineSpec(
        name="portfolio_requirements",
        stage="Discovery & Synthesis",
        origin="Q141",
        rel_dir="engines/portfolio_requirements",
        entrypoint="requirements.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Generate distinguishing readings and check coverage for a declared purpose on finite relations",
    ),
    EngineSpec(
        name="budgeted_motion",
        stage="Dragging, Lenses & Interaction",
        origin="Q140",
        rel_dir="engines/budgeted_motion",
        entrypoint="produce.py",
        checker="produce.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=("sympy",),
        summary="Compile exact movement conditions and check a path or separation under two limits",
        checker_args=("check",),
    ),
    EngineSpec(
        name="visible_symmetries",
        stage="Discovery & Synthesis",
        origin="Q139",
        rel_dir="engines/visible_symmetries",
        entrypoint="build.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Draw the exact joint symmetries of a sorted relation and inspect a placement",
    ),
    EngineSpec(
        name="replacement_diagrams",
        stage="Discovery & Synthesis",
        origin="Q138",
        rel_dir="engines/replacement_diagrams",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Discover a calculation hierarchy and read which replacements preserve an output",
        entry_args=("produce",),
    ),
    EngineSpec(
        name="construction_proofs",
        stage="Visual Proofs & Counterexamples",
        origin="Q136",
        rel_dir="engines/construction_proofs",
        entrypoint="producer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Compile reusable reachability proofs and read histories for multiset constructions",
    ),
    EngineSpec(
        name="shared_command_views",
        stage="Discovery & Synthesis",
        origin="Q137",
        rel_dir="engines/shared_command_views",
        entrypoint="discover.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Discover common command quotients and compare proposed state correspondences",
    ),
    EngineSpec(
        name="mixed_constraint_views",
        stage="Discovery & Synthesis",
        origin="Q134",
        rel_dir="engines/mixed_constraint_views",
        entrypoint="build.py",
        checker="check.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Discover cut diagrams and check partial commitments in trees of Boolean constraints",
    ),
    EngineSpec(
        name="independent_layers",
        stage="Realizability & Composition",
        origin="Q135",
        rel_dir="engines/independent_layers",
        entrypoint="layers.py",
        entry_args=("run",),
        checker="layers.py",
        checker_args=("check",),
        test_cmd=(sys.executable, "layers.py", "test"),
        optional_deps=(),
        summary="Prepare independent binary drawings and recover compatible pairs across updates",
    ),
    EngineSpec(
        name="lattice_languages",
        stage="Realizability & Composition",
        origin="Q130",
        rel_dir="engines/lattice_languages",
        entrypoint="compile.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_languages.py"),
        optional_deps=(),
        summary="Derive overlap marks, closure rules and their interpretation across finite bounded lattices",
    ),
    EngineSpec(
        name="measurement_evidence",
        stage="Visual Proofs & Counterexamples",
        origin="Q131",
        rel_dir="engines/measurement_evidence",
        entrypoint="build.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_evidence.py"),
        optional_deps=(),
        summary="Build and read noise-tolerant evidence for order and threshold queries on rational data",
    ),
    EngineSpec(
        name="affine_activity_views",
        stage="Discovery & Synthesis",
        origin="Q132",
        rel_dir="engines/affine_activity_views",
        entrypoint="synthesis.py",
        checker="check.py",
        entry_args=("build",),
        test_cmd=(sys.executable, "-m", "unittest", "test_activity.py"),
        optional_deps=(),
        summary="Derive coordinate views and exact read and toggle costs from affine binary structure",
    ),
    EngineSpec(
        name="conservation_workspace",
        stage="Discovery & Synthesis",
        origin="Q133",
        rel_dir="engines/conservation_workspace",
        entrypoint="build.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_workspace.py"),
        optional_deps=(),
        summary="Derive and check a graphical authoring workspace for bounded integer conservation equations",
    ),
    EngineSpec(
        name="action_views",
        stage="Discovery & Synthesis",
        origin="Q128",
        rel_dir="engines/action_views",
        entrypoint="discover.py",
        checker="discover.py",
        checker_args=("--verify",),
        test_cmd=(sys.executable, "-m", "unittest", "test_views.py"),
        optional_deps=(),
        summary="Derive effects, related objects and their witnessed translations from finite command tables",
    ),
    EngineSpec(
        name="raster_evidence",
        stage="Law Absorption & Quality",
        origin="Q129",
        rel_dir="engines/raster_evidence",
        entrypoint="analyze.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_evidence.py"),
        optional_deps=(),
        summary="Locate visual relations and compute what a calibrated raster reader can distinguish",
    ),
    EngineSpec(
        name="formula_edits",
        stage="Dragging, Lenses & Interaction",
        origin="Q125-request-03",
        rel_dir="engines/formula_edits",
        entrypoint="discover.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_edits.py"),
        optional_deps=("sympy",),
        summary="Discover competing gestures from minimum-size polynomial formula charts",
    ),
    EngineSpec(
        name="quadratic_spatial_warrants",
        stage="Visual Proofs & Counterexamples",
        origin="Q126",
        rel_dir="engines/quadratic_spatial_warrants",
        entrypoint="synthesis.py",
        checker="check_certificate.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_warrants.py"),
        optional_deps=(),
        summary="Derive planar point constructions and inspectable spatial evidence for rational quadratic laws",
    ),
    EngineSpec(
        name="proof_orders",
        stage="Realizability & Composition",
        origin="Q127",
        rel_dir="engines/proof_orders",
        entrypoint="build.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_orders.py"),
        optional_deps=(),
        summary="Derive faithful proof orders and compose them for recognized typed path presentations",
    ),
    EngineSpec(
        name="spatial_readings",
        stage="Visual Proofs & Counterexamples",
        origin="Q121",
        rel_dir="engines/spatial_readings",
        entrypoint="synthesize.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_geometry.py"),
        optional_deps=(),
        summary="Derive optimal affine comparison panels for projected difference constraints",
    ),
    EngineSpec(
        name="coherent_views",
        stage="Realizability & Composition",
        origin="Q122",
        rel_dir="engines/coherent_views",
        entrypoint="coherent.py",
        checker="verify.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_views.py"),
        optional_deps=(),
        summary="Derive minimum-cost compatible mark covers for a tree of finite graph contexts",
    ),
    EngineSpec(
        name="diagram_calculus",
        stage="Realizability & Composition",
        origin="Q123",
        rel_dir="engines/diagram_calculus",
        entrypoint="guide.py",
        checker="guide.py",
        entry_args=("run",),
        checker_args=("check",),
        test_cmd=(sys.executable, "-m", "unittest", "test_calculus.py"),
        optional_deps=(),
        summary="Derive a complete local calculus for matrices over a finite commutative semiring",
    ),
    EngineSpec(
        name="discovered_readings",
        stage="Discovery & Synthesis",
        origin="Q124",
        rel_dir="engines/discovered_readings",
        entrypoint="discovery.py",
        checker="verify_certificate.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_readings.py"),
        optional_deps=(),
        summary="Discover operation-preserving quotients and action readings from finite tables",
    ),
    EngineSpec(
        name="affine_handles",
        stage="Dragging, Lenses & Interaction",
        origin="Q125-request-01",
        rel_dir="engines/affine_handles",
        entrypoint="synthesize.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_handles.py"),
        optional_deps=(),
        summary="Derive selectable rails and legal paths for linear preservation requirements",
    ),
    EngineSpec(
        name="prefix_gestures",
        stage="Dragging, Lenses & Interaction",
        origin="Q125-request-02",
        rel_dir="engines/prefix_gestures",
        entrypoint="lattice_synth.py",
        checker="check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_prefix.py"),
        optional_deps=(),
        summary="Derive and optimize prefix gestures from ordered states and legal cover edits",
    ),
    # Core standalone & promoted tools
    EngineSpec(
        name="substrate_synthesizer",
        stage="Discovery & Synthesis",
        origin="Q55",
        rel_dir="substrate_synthesizer",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Tag-free 10-carrier uniform synthesizer with Q56 law ledgers & Q58 parallel fronts",
    ),
    EngineSpec(
        name="compositional_synthesizer",
        stage="Discovery & Synthesis",
        origin="Q59",
        rel_dir="engines/compositional_synthesizer",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_kernel.py", "tests/test_horn.py", "tests/test_conjugation_equations.py", "tests/test_checker_extension.py"),
        optional_deps=(),
        summary="32-primitive compositional carrier algebra resolving partial categories, quandles & actions",
    ),
    EngineSpec(
        name="coupled_dualities",
        stage="Discovery & Synthesis",
        origin="Q64",
        rel_dir="engines/coupled_dualities",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_engine.py", "test_fixtures.py", "test_invariance.py"),
        optional_deps=(),
        summary="Tag-free Galois, cyclotomic character, Alexandrov & graph-cut duality synthesizer",
    ),
    EngineSpec(
        name="law_absorption",
        stage="Law Absorption & Quality",
        origin="Q56 + Q67",
        rel_dir="engines/law_absorption",
        entrypoint="Q67-verifier.py",
        checker="Q67-verifier.py",
        checker_args=("verify",),
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Forward A/L/E/U absorption & inverse universal-substrate verifier (Latin, submodular, leaf quotients)",
    ),
    EngineSpec(
        name="spatial_quality",
        stage="Law Absorption & Quality",
        origin="Q58",
        rel_dir="engines/spatial_quality",
        entrypoint="analyze.py",
        checker="checker/check.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_finite.py", "test_geometry.py", "test_quality.py"),
        optional_deps=(),
        summary="Parallel spatial reader, visual warrant & manipulative invariant exposure analyzer",
    ),
    EngineSpec(
        name="crossing_topology",
        stage="Law Absorption & Quality",
        origin="Q63",
        rel_dir="engines/crossing_topology",
        entrypoint="analyzer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_braid.py", "test_incidence.py"),
        optional_deps=(),
        summary="3-term crossing/curvature burden decomposition, Sylvester-Gallai, Fano, graph genus & braids",
    ),
    EngineSpec(
        name="chart_conditioning",
        stage="Law Absorption & Quality",
        origin="Q75",
        rel_dir="engines/chart_conditioning",
        entrypoint="analyzer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_analyzer.py", "tests/test_math_witnesses.py", "tests/test_worlds.py"),
        optional_deps=(),
        summary="Scale-normalized epsilon-robust margins, condition numbers, LP optima & chart preconditioning",
    ),
    EngineSpec(
        name="dragology",
        stage="Dragging, Lenses & Interaction",
        origin="Q69",
        rel_dir="engines/dragology",
        entrypoint="synthesize.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Declarative Dragging (D2) well-posedness: Voronoi delta/2, Federer reach & render-for-draggability",
    ),
    EngineSpec(
        name="hybrid_dragging",
        stage="Dragging, Lenses & Interaction",
        origin="Q72",
        rel_dir="engines/hybrid_dragging",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Hybrid continuous-discrete D2 wall-crossing Sturm events, atomic hysteresis & between homotopies",
    ),
    EngineSpec(
        name="proof_dragging",
        stage="Dragging, Lenses & Interaction",
        origin="Q71",
        rel_dir="engines/proof_dragging",
        entrypoint="generate.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Sound, separated, paginated D2 proof-by-dragging workbench compiler with history/canonical certs",
    ),
    EngineSpec(
        name="linked_witness_views",
        stage="Dragging, Lenses & Interaction",
        origin="Q118",
        rel_dir="engines/linked_witness_views",
        entrypoint="synth.py",
        checker="semantic_checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Interactive finite witness and projection views with whole-trace, lift and uniform quota certificates",
    ),
    EngineSpec(
        name="bidirectional_lenses",
        stage="Dragging, Lenses & Interaction",
        origin="Q73",
        rel_dir="engines/bidirectional_lenses",
        entrypoint="compiler.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_core.py", "test_worlds.py", "test_lp.py"),
        optional_deps=(),
        summary="Certified bidirectional multi-view lenses (PutGet/GetPut/PutPut), lift obstructions & counterfactuals",
    ),
    EngineSpec(
        name="live_views",
        stage="Dragging, Lenses & Interaction",
        origin="Q61",
        rel_dir="engines/live_views",
        entrypoint="synthesize.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Certified live draggable multi-view HTML/SVG synthesizer with jump strata & law-survival verdicts",
    ),
    EngineSpec(
        name="refinement_diagrams",
        stage="Visual Proofs & Counterexamples",
        origin="Q54",
        rel_dir="refinement_diagrams",
        entrypoint="generator.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Residual-refinement proof & linked-view generator for finite implications, quadratics & surjections",
    ),
    EngineSpec(
        name="sonc_proofs",
        stage="Visual Proofs & Counterexamples",
        origin="Q70",
        rel_dir="engines/sonc_proofs",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Exact rational Newton-polytope / SONC circuit prover, rational-SOS fallback & cone obstructions",
    ),
    EngineSpec(
        name="visual_counterexamples",
        stage="Visual Proofs & Counterexamples",
        origin="Q74",
        rel_dir="engines/visual_counterexamples",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Pareto-optimal visual counterexample synthesis, critical obstructions & refutation-by-dragging",
    ),
    EngineSpec(
        name="proof_nets",
        stage="Visual Proofs & Counterexamples",
        origin="Q65",
        rel_dir="engines/proof_nets",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_mll.py", "tests/test_sharing.py", "tests/test_rewrite.py"),
        optional_deps=(),
        summary="MLL Danos-Regnier proof nets, 1-call spatial witnesses, sharing graphs & DPO confluence boundary",
    ),
    EngineSpec(
        name="parametric_zoom",
        stage="Scale, Algorithms, Functors & Probability",
        origin="Q68",
        rel_dir="engines/parametric_zoom",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_synth.py", "tests/test_checker.py", "tests/test_instances.py"),
        optional_deps=(),
        summary="Certified parametric schematics S(n), small-n deception rejection & hierarchical quotient/fiber zooming",
    ),
    EngineSpec(
        name="algorithm_geometry",
        stage="Scale, Algorithms, Functors & Probability",
        origin="Q76",
        rel_dir="engines/algorithm_geometry",
        entrypoint="compiler.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_checker.py", "tests/test_compiler.py", "tests/test_mathematics.py", "tests/test_worlds.py"),
        optional_deps=(),
        summary="Law-absorbing algorithm execution geometry (Euclid/Bezout, max-flow, wiring sort & Gale-Shapley)",
    ),
    EngineSpec(
        name="functorial_diagrams",
        stage="Scale, Algorithms, Functors & Probability",
        origin="Q77",
        rel_dir="engines/functorial_diagrams",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Simultaneous functorial substrates for exact sequences, Galois adjunctions & affine pullbacks",
    ),
    EngineSpec(
        name="probabilistic_diagrams",
        stage="Scale, Algorithms, Functors & Probability",
        origin="Q78",
        rel_dir="engines/probabilistic_diagrams",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Rank-1 conditioning mosaics, Kantorovich optimal-transport couplings & martingale barycenter trees",
    ),
    EngineSpec(
        name="higher_categories",
        stage="Higher Categories, Operators, Gluing & Topology",
        origin="Q79",
        rel_dir="engines/higher_categories",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_adversarial.py", "test_checker.py", "test_synthesis.py", "test_ui_contract.py"),
        optional_deps=(),
        summary="2D/3D/4D isotopy absorption, K4/K5 associahedra, P4 Zamolodchikov disks, Artin B3 & 3-cochain defects",
    ),
    EngineSpec(
        name="spectral_operators",
        stage="Higher Categories, Operators, Gluing & Topology",
        origin="Q80",
        rel_dir="engines/spectral_operators",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Linked SVD ellipsoids, Jordan flags, Kippenhahn W(A), exact pseudospectra & diabolic/EP monodromy",
    ),
    EngineSpec(
        name="substrate_gluing",
        stage="Higher Categories, Operators, Gluing & Topology",
        origin="Q81",
        rel_dir="engines/substrate_gluing",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"),
        optional_deps=(),
        summary="Heterogeneous substrate pushout gluing, flat-block holonomy atlases, lens sync & seam preconditioning",
    ),
    EngineSpec(
        name="homological_diagrams",
        stage="Higher Categories, Operators, Gluing & Topology",
        origin="Q82",
        rel_dir="engines/homological_diagrams",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_core.py", "test_worlds.py", "test_properties.py"),
        optional_deps=(),
        summary="Simplicial homology/cohomology, unimodular Z-SNF torsion, Mayer-Vietoris & persistent bottleneck stability",
    ),
    EngineSpec(
        name="universal_realizability",
        stage="Universal Theory, Curvature & Symmetry",
        origin="Q83",
        rel_dir="engines/universal_realizability",
        entrypoint="kernel.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Doctrine-parametric Substrate IR: Galois absorption, typed descent, primal-dual certificates & Pareto fronts",
    ),
    EngineSpec(
        name="curved_symplectic",
        stage="Universal Theory, Curvature & Symmetry",
        origin="Q84",
        rel_dir="engines/curved_symplectic",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"),
        optional_deps=(),
        summary="Cyclotomic metric meshes, discrete Gauss-Bonnet, parallel-transport holonomy & 2D/4D symplectic flows",
    ),
    EngineSpec(
        name="symmetry_representations",
        stage="Universal Theory, Curvature & Symmetry",
        origin="Q85",
        rel_dir="engines/symmetry_representations",
        entrypoint="synthesizer.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Cartan/Weyl chambers, Freudenthal weights, tensor decompositions & Chevalley-Shephard-Todd syzygy quotients",
    ),
    EngineSpec(
        name="conic_rigidity",
        stage="Conic Rigidity, Law Enforcement & Multi-Modality",
        origin="Q86",
        rel_dir="engines/conic_rigidity",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Exact rational Schoenberg EDMs, Liu-Pataki facial reduction, bar-joint rigidity & Connelly PSD stresses",
    ),
    EngineSpec(
        name="law_enforcement",
        stage="Conic Rigidity, Law Enforcement & Multi-Modality",
        origin="Q87",
        rel_dir="engines/law_enforcement",
        entrypoint="compiler.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"),
        optional_deps=(),
        summary="Universal A/L/E/U law-enforcement compiler: confluent rewrite synthesis, exact KKT/LP active repair & 3-way Pareto fronts",
    ),
    EngineSpec(
        name="multimodal_access",
        stage="Conic Rigidity, Law Enforcement & Multi-Modality",
        origin="Q88",
        rel_dir="engines/multimodal_access",
        entrypoint="compiler.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_core", "checker_tests", "test_pipeline"),
        optional_deps=(),
        summary="Multi-modality realizability (P_vis/P_seq/P_coarse), cost inversion, channel-collapse repair & visual-linear bridge",
    ),
    EngineSpec(
        name="semialgebraic_tropical",
        stage="Semialgebraic, Concurrency, Coupling, Primitives & Algebraic Fields",
        origin="Q89",
        rel_dir="engines/semialgebraic_tropical",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "algebra_unit_tests"),
        optional_deps=(),
        summary="Exact rational Hermite/Sturm 2D CAD, quantifier elimination, discriminant-wall classification, tropical curves & Viro patchworking",
    ),
    EngineSpec(
        name="concurrent_processes",
        stage="Semialgebraic, Concurrency, Coupling, Primitives & Algebraic Fields",
        origin="Q90",
        rel_dir="engines/concurrent_processes",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_checker_independent.py"),
        optional_deps=(),
        summary="Mazurkiewicz traces, prime event structures, Dilworth/Dushnik-Miller poset dimension, Birkhoff cuts & Petri-net invariants/spurious markings",
    ),
    EngineSpec(
        name="doctrine_coupling",
        stage="Semialgebraic, Concurrency, Coupling, Primitives & Algebraic Fields",
        origin="Q91",
        rel_dir="engines/doctrine_coupling",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "test_suite.py"),
        optional_deps=(),
        summary="Compositional multi-doctrine coupling, repair-projection commutation, interface-grouped Pareto & q91.receipt/1 receipt algebra",
    ),
    EngineSpec(
        name="spatial_primitives",
        stage="Semialgebraic, Concurrency, Coupling, Primitives & Algebraic Fields",
        origin="Q92",
        rel_dir="engines/spatial_primitives",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests.py"),
        optional_deps=(),
        summary="Table-free spatial-primitive realizability across affine, reflection, min-max & projective incidence media vs. forced-law obstructions",
    ),
    EngineSpec(
        name="algebraic_fields",
        stage="Semialgebraic, Concurrency, Coupling, Primitives & Algebraic Fields",
        origin="Q93",
        rel_dir="engines/algebraic_fields",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "discover", "-s", "tests"),
        optional_deps=(),
        summary="Exact ordered Q(alpha) arithmetic (deg 1-6), pivoted LDL^T over Q(alpha), irrational LMI closure, d_min < d_Q, Perles & heptagon obstructions",
    ),
    EngineSpec(
        name="carrier_discovery",
        stage="General Theory Core",
        origin="Q97",
        rel_dir="engines/carrier_discovery",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "theory_checks.py"),
        optional_deps=(),
        summary="Grammar-relative canonical carrier & representation discovery: residual separation, complete Horn obstructions, A/theta_K initiality & Pareto frontiers",
    ),
    EngineSpec(
        name="interior_unification",
        stage="General Theory Core",
        origin="Q98",
        rel_dir="engines/interior_unification",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "test_suite.py"),
        optional_deps=(),
        summary="Domain-agnostic interior realizability kernel: coherent normalizers, Galois polarity, Chu transport & non-collapse witness verification",
    ),
    EngineSpec(
        name="free_visual_proofs",
        stage="General Theory Core",
        origin="Q99",
        rel_dir="engines/free_visual_proofs",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-I", "-B", "test_suite.py"),
        optional_deps=(),
        summary="Policy-relative free-theorem & universal visual-proof auditor: non-leakage separation, all-codimension stratum/induction closure & minimal axiom supports",
    ),
    EngineSpec(
        name="candidate_auditor",
        stage="General Theory Core",
        origin="Q100",
        rel_dir="engines/candidate_auditor",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(
            sys.executable,
            "-B",
            "-I",
            "test_suite.py",
            "AuditTests.test_exact_task_radius_and_legal_drag",
            "AuditTests.test_hidden_invariant_is_not_observable",
            "AuditTests.test_discriminative_predicate_is_not_an_unseen_visual_cue",
            "AuditTests.test_illegal_move_does_not_refute_cue",
            "AuditTests.test_boolean_coordinate_index_is_rejected",
            "AuditTests.test_anchor_constraints_must_transport_on_whole_orbit",
            "AuditTests.test_local_external_and_unsupported_tiers_are_distinct",
            "AuditTests.test_grid_midpoint_ties_toward_positive_infinity",
            "AuditTests.test_bad_nearest_selection_has_negative_signed_margin",
            "AuditTests.test_empty_legal_domain_cannot_prove_laws_by_vacuity",
            "AuditTests.test_selected_lift_equivariance_is_checked",
            "AuditTests.test_lawful_lens_can_choose_nonequivariantly",
            "AuditTests.test_all_successful_minimal_hierarchy_witnesses",
            "AuditTests.test_strict_input_types_and_closed_fields",
            "AuditTests.test_short_circuit_does_not_evaluate_dead_division",
            "AuditTests.test_renaming_candidates_does_not_change_diagnostics",
        ),
        optional_deps=(),
        summary="Unified domain-agnostic fixed-candidate auditor: E0..E3 interactive epistemic hierarchy, table-freeness, repair commutation, conditioning & 21-axis Pareto",
    ),
    EngineSpec(
        name="multipoint_carrier_discovery",
        stage="General Theory Core",
        origin="Q101",
        rel_dir="engines/multipoint_carrier_discovery",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "theory_checks.py"),
        optional_deps=(),
        summary="31-profile non-Boolean, multi-point & controlled mixed-grammar carrier discovery with anti-one-hot barriers & complete obstructions",
    ),
    EngineSpec(
        name="symbolic_auditor",
        stage="General Theory Core",
        origin="Q102",
        rel_dir="engines/symbolic_auditor",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "tests/kernel_tests.py",
            "tests/synthesis_tests.py",
            "tests/general_geometry_tests.py",
            "tests/gesture_extension_tests.py",
        ),
        optional_deps=(),
        summary="Exact semialgebraic/continuous fixed-candidate auditor (arbitrary-dim CAD, jump strata, infima, quantizers) & premise-driven visual-proof synthesis",
    ),
    EngineSpec(
        name="interactive_repair",
        stage="General Theory Core",
        origin="Q103",
        rel_dir="engines/interactive_repair",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "test_checker", "test_lowering", "test_pl", "test_affine"),
        optional_deps=(),
        summary="Certified interactive diagram synthesis & automated defect repair across finite, continuous rational PL & unrestricted affine chart rescaling",
    ),
    EngineSpec(
        name="multistep_visual_proofs",
        stage="General Theory Core",
        origin="Q104",
        rel_dir="engines/multistep_visual_proofs",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(
            sys.executable,
            "-B",
            "-m",
            "unittest",
            "test_exact",
            "test_elimination",
            "test_geometry",
            "test_geometry_review",
            "test_model_review",
            "test_properties",
            "test_solver",
        ),
        optional_deps=(),
        summary="16-constructor planar DAG multi-step & nonlinear premise-driven visual-proof synthesizer with depth/family/cubic obstructions & 2^m support antichains",
    ),
    EngineSpec(
        name="algebraic_carrier_discovery",
        stage="General Theory Core",
        origin="Q105",
        rel_dir="engines/algebraic_carrier_discovery",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "test_theory.py", "test_affine.py", "test_suite.py"),
        optional_deps=(),
        summary="Algebraic & invariant-driven carrier discovery up to |A|=64: SI decomposition, matrix-affine, Birkhoff/Dilworth lattices, compressed group actions & PG(2,p)",
    ),
    EngineSpec(
        name="compositional_carriers",
        stage="Discovery & Synthesis",
        origin="Q106",
        rel_dir="engines/compositional_carriers",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", ".", "-p", "test*.py"),
        optional_deps=(),
        summary="Compositional & multi-family coupled carrier discovery: heterogeneous SI/congruence factorization, cross-family coupling & factor-vs.-joint Pareto trade-offs",
    ),
    EngineSpec(
        name="guarded_3d_proofs",
        stage="Visual Proofs & Counterexamples",
        origin="Q107",
        rel_dir="engines/guarded_3d_proofs",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "test_suite.py"),
        optional_deps=(),
        summary="Guarded multi-DAG visual-proof covers (guard non-leakage & branch minimal-support antichains) & 2D->3D ambient dimension-lifting synthesis (Desargues/paraboloid/cubic)",
    ),
    EngineSpec(
        name="auxiliary_objects",
        stage="Discovery & Synthesis",
        origin="Q120",
        rel_dir="engines/auxiliary_objects",
        entrypoint="guide.py",
        checker="guide.py",
        checker_args=("--check",),
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Derive shared witnesses and guarded resources, run their readers and compare direct and quotient alternatives",
    ),
    EngineSpec(
        name="task_display_discovery",
        stage="Discovery & Synthesis",
        origin="Q119",
        rel_dir="engines/task_display_discovery",
        entrypoint="guide.py",
        checker="guide.py",
        checker_args=("--check",),
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Discover and inspect source-bound memory layouts, interval-parity routes, chain coordinates and minimum monitors",
    ),
    EngineSpec(
        name="task_carrier_synthesis",
        stage="Discovery & Synthesis",
        origin="Q108",
        rel_dir="engines/task_carrier_synthesis",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "test_suite.py"),
        optional_deps=(),
        summary="Task-conditioned carrier synthesis & reader-driven medium selection: syntactic congruences, single-subject 3-task divergence, modality flips & linked two-view dominance",
    ),
    EngineSpec(
        name="nonlinear_repair",
        stage="Dragging, Lenses & Interaction",
        origin="Q109",
        rel_dir="engines/nonlinear_repair",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Nonlinear continuous interactive repair & topological obstructions: split-inclusion homology, jump-locus reach collars, Sturm fold enrichment, curved cues & 2D/3D charts",
    ),
    EngineSpec(
        name="continuous_carrier_discovery",
        stage="Discovery & Synthesis",
        origin="Q110",
        rel_dir="engines/continuous_carrier_discovery",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Polynomial and rational carriers under a declared bounded grammar, with scoped obstructions",
    ),
    EngineSpec(
        name="continuous_task_charts",
        stage="Discovery & Synthesis",
        origin="Q111",
        rel_dir="engines/continuous_task_charts",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Compare supplied continuous charts and linked readings for declared tasks and observers",
    ),
    EngineSpec(
        name="cross_stage_composition",
        stage="Realizability & Composition",
        origin="Q112",
        rel_dir="engines/cross_stage_composition",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Joint finite synthesis of carrier, proof and interaction choices under preservation requirements",
    ),
    EngineSpec(
        name="parametric_families",
        stage="Realizability & Composition",
        origin="Q113",
        rel_dir="engines/parametric_families",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="Exact all-size claims, failure indices and cost crossovers for a declared family language",
    ),
    EngineSpec(
        name="stochastic_robustness",
        stage="Dragging, Lenses & Interaction",
        origin="Q114",
        rel_dir="engines/stochastic_robustness",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "test_suite.py"),
        optional_deps=(),
        summary="Finite stochastic and nondeterministic observations, exact lumpability and rational robustness checks",
    ),
    EngineSpec(
        name="root_coordinate_proofs",
        stage="Visual Proofs & Counterexamples",
        origin="Q117",
        rel_dir="engines/root_coordinate_proofs",
        entrypoint="guide.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover"),
        optional_deps=(),
        summary="Generate and check real root-coordinate proof diagrams with source-bound polynomial edits and assignment choices",
    ),
    EngineSpec(
        name="dynamic_proof_repair",
        stage="Visual Proofs & Counterexamples",
        origin="Q115",
        rel_dir="engines/dynamic_proof_repair",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "-m", "unittest", "discover", "-s", "."),
        optional_deps=(),
        summary="One-parameter proof deformation, refutation and bounded hypothesis, branch and constructor repair",
    ),
    EngineSpec(
        name="lemmatized_proofs_repair",
        stage="Visual Proofs & Counterexamples",
        origin="Q116",
        rel_dir="engines/lemmatized_proofs_repair",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-B", "test_suite.py"),
        optional_deps=(),
        summary="Lemma-based spatial proof search and supported higher-degree curve, topology and chart certificates",
    ),
    EngineSpec(
        name="continuous_proofs",
        stage="Continuous & Symbolic (Optional SymPy)",
        origin="Q57",
        rel_dir="engines/continuous_proofs",
        entrypoint="synthesize.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_analytic.py", "tests/test_engine.py"),
        optional_deps=("sympy",),
        summary="Equation-to-geometry synthesizer for means, 3-var Venn/SSA & conservative/damped quartic ODEs",
    ),
    EngineSpec(
        name="nonlinear_dynamics",
        stage="Continuous & Symbolic (Optional SymPy)",
        origin="Q60",
        rel_dir="engines/nonlinear_dynamics/q60",
        entrypoint="synthesize.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_kernel.py", "tests/test_contract.py"),
        optional_deps=("sympy",),
        summary="Nonlinear Hopf/Lotka-Volterra cycles, Legendre-Fenchel duals, evolute caustics & Delta_7 fibers",
    ),
    EngineSpec(
        name="auxiliary_proofs",
        stage="Continuous & Symbolic (Optional SymPy)",
        origin="Q62",
        rel_dir="engines/auxiliary_proofs",
        entrypoint="engine.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "tests/test_real_checker.py", "tests/test_count_checker.py", "tests/test_linear.py"),
        optional_deps=("sympy",),
        summary="Claim-only automated auxiliary-construction discovery across real, tiling & incidence claims",
    ),
    EngineSpec(
        name="game_bifurcations",
        stage="Continuous & Symbolic (Optional SymPy)",
        origin="Q66",
        rel_dir="engines/game_bifurcations",
        entrypoint="synth.py",
        checker="checker.py",
        test_cmd=(sys.executable, "-m", "unittest", "test_synth.py", "test_checker.py", "test_parameters.py", "test_quality.py"),
        optional_deps=("sympy",),
        summary="Linked 2-player game tree, envelope, Nash & correlated-equilibrium algebraic bifurcations",
    ),
)

BY_NAME: dict[str, EngineSpec] = {spec.name: spec for spec in REGISTRY}


def _has_dep(pkg: str) -> bool:
    return importlib.util.find_spec(pkg) is not None


def _resolve_entry(spec: EngineSpec) -> Path:
    return TOOLS_DIR / spec.rel_dir / spec.entrypoint


def _resolve_checker(spec: EngineSpec) -> Path | None:
    if spec.checker is None:
        return None
    return TOOLS_DIR / spec.rel_dir / spec.checker


def cmd_list(as_json: bool = False) -> int:
    if as_json:
        payload = [
            {
                "name": s.name,
                "stage": s.stage,
                "origin": s.origin,
                "dir": f"tools/{s.rel_dir}",
                "entrypoint": s.entrypoint,
                "checker": s.checker,
                "checker_args": list(s.checker_args),
                "entry_args": list(s.entry_args),
                "optional_deps": list(s.optional_deps),
                "available": all(_has_dep(d) for d in s.optional_deps),
                "summary": s.summary,
            }
            for s in REGISTRY
        ]
        print(json.dumps(payload, indent=2))
        return 0
    current_stage = None
    for s in REGISTRY:
        if s.stage != current_stage:
            current_stage = s.stage
            print(f"\n== {current_stage} ==")
        deps = f" [requires: {', '.join(s.optional_deps)}]" if s.optional_deps else " [pure stdlib]"
        print(f"  {s.name:26s}{deps}")
        print(f"      {s.summary}")
    print("\nCross-module pipeline:  python3 tools/dm.py pipeline <input.json> [--engine compositional|uniform]")
    print("Fixed-candidate audit:  python3 tools/dm.py audit <spec.json> [--json] [--out DIR]")
    print("Interactive workbench:  python3 tools/dm.py build <spec.json> [-o OUT.html] [--repair] [--title TITLE]")
    return 0


def cmd_doctor() -> int:
    has_node = shutil.which("node") is not None
    has_sympy = _has_dep("sympy")
    missing: list[str] = []
    entries: list[dict[str, Any]] = []
    for s in REGISTRY:
        ep = _resolve_entry(s)
        ck = _resolve_checker(s)
        ep_ok = ep.is_file()
        ck_ok = (ck is None) or ck.is_file()
        if not ep_ok:
            missing.append(str(ep))
        if ck is not None and not ck_ok:
            missing.append(str(ck))
        entries.append(
            {
                "name": s.name,
                "origin": s.origin,
                "entrypoint_ok": ep_ok,
                "checker_ok": ck_ok,
                "deps_ready": all(_has_dep(d) for d in s.optional_deps),
            }
        )
    report = {
        "ok": len(missing) == 0,
        "python": sys.version.split()[0],
        "node_available": has_node,
        "sympy_available": has_sympy,
        "engine_count": len(REGISTRY),
        "missing_files": missing,
        "engines": entries,
    }
    print(json.dumps(report, indent=2))
    return 0 if report["ok"] else 1


def cmd_run(engine_name: str, extra_args: list[str], use_checker: bool = False) -> int:
    if engine_name not in BY_NAME:
        print(f"Unknown engine {engine_name!r}. Run `python3 tools/dm.py list`.", file=sys.stderr)
        return 2
    spec = BY_NAME[engine_name]
    missing_deps = [d for d in spec.optional_deps if not _has_dep(d)]
    if missing_deps and not use_checker:
        print(f"Engine {engine_name!r} requires optional package(s): {', '.join(missing_deps)}", file=sys.stderr)
        return 2
    target = _resolve_checker(spec) if use_checker else _resolve_entry(spec)
    if target is None or not target.is_file():
        print(f"Target script not found: {target}", file=sys.stderr)
        return 2
    native_args = spec.checker_args if use_checker else spec.entry_args
    cmd = [sys.executable, "-B", str(target), *native_args, *extra_args]
    proc = subprocess.run(cmd, cwd=TOOLS_DIR / spec.rel_dir)
    return proc.returncode


def cmd_test(target: str) -> int:
    specs = list(REGISTRY) if target == "all" else [BY_NAME[target]] if target in BY_NAME else None
    if specs is None:
        print(f"Unknown engine {target!r}. Use 'all' or run `python3 tools/dm.py list`.", file=sys.stderr)
        return 2
    failures = 0
    for s in specs:
        missing_deps = [d for d in s.optional_deps if not _has_dep(d)]
        if missing_deps:
            print(f"[SKIP] {s.name:26s} (missing optional deps: {', '.join(missing_deps)})")
            continue
        res = subprocess.run(list(s.test_cmd), cwd=TOOLS_DIR / s.rel_dir, capture_output=True, text=True)
        if res.returncode == 0:
            print(f"[PASS] {s.name:26s}")
        else:
            failures += 1
            print(f"[FAIL] {s.name:26s} rc={res.returncode}")
            tail = (res.stderr or res.stdout).strip().splitlines()[-8:]
            for line in tail:
                print(f"       {line}")
    return 0 if failures == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="dm.py",
        description="Unified CLI for the Diagrammatic Maximalism toolkit.",
    )
    sub = parser.add_subparsers(dest="cmd", required=True)
    cad_catalog.add_parser(sub)
    subject_workspace.add_parser(sub)

    p_list = sub.add_parser("list", help="List all integrated engines and capabilities.")
    p_list.add_argument("--json", action="store_true", help="Emit machine-readable JSON.")

    sub.add_parser("doctor", help="Check environment and verify all integrated engine files exist.")

    p_design = sub.add_parser("design", help="Derive a checked diagram or readings from a mathematical subject and task.")
    p_design.add_argument("input", type=Path, help="dm.design/1 brief or a supported native subject and task")
    p_design.add_argument("--out", type=Path, help="New directory for the report, diagram and replayable evidence")
    p_design.add_argument("--portable", action="store_true", help="Resolve the saved report’s output directory relative to that report.")
    p_design.add_argument("--json", action="store_true", help="Print the full design report")
    p_compare = sub.add_parser("compare", help="Compare the evidence visible in rendered SVG figures.")
    p_compare.add_argument("input", type=Path, help="A diagram comparison brief")
    p_compare.add_argument("--out", type=Path, help="New directory for the comparison and its SVG files")
    p_compare.add_argument("--json", action="store_true", help="Print a machine-readable summary")
    p_audit = sub.add_parser(
        "audit",
        help="Audit a fixed interactive diagram candidate, visual proof, or opaque finite structure.",
    )
    p_audit.add_argument("input", type=Path, help="Specification JSON file (`dm.candidate/1`, `dm.bundle/1`, visual proof, or finite model).")
    p_audit.add_argument("--json", action="store_true", dest="as_json", help="Emit full verified JSON report.")
    p_audit.add_argument("--out", type=Path, default=None, help="Optional directory to save lowered input and verified report.")

    p_build = sub.add_parser(
        "build",
        help="Compile an audited specification into a self-contained interactive HTML/SVG workbench.",
    )
    p_build.add_argument("input", type=Path, help="Specification JSON file across any of the 9 interactive, proof, or carrier-discovery routes.")
    p_build.add_argument("-o", "--out", type=Path, default=None, help="Output HTML file path.")
    p_build.add_argument("--title", type=str, default=None, help="Optional custom HTML page title.")
    p_build.add_argument(
        "--repair",
        action="store_true",
        help="Lower a finite candidate/bundle spec into automated interactive repair before building the workbench.",
    )
    p_build.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable build metadata.")

    p_pipe = sub.add_parser("pipeline", help="Run cross-module carrier synthesis + Voronoi/conditioning geometric audit.")
    p_pipe.add_argument("input", type=Path, help="Finite multi-sorted structure JSON input.")
    p_pipe.add_argument("--engine", choices=("compositional", "uniform", "q59", "q55"), default="compositional")
    p_pipe.add_argument("--out", type=Path, default=None)
    p_pipe.add_argument("--no-verify", action="store_true")

    p_run = sub.add_parser("run", help="Run an integrated engine entrypoint directly.")
    p_run.add_argument("engine", help="Engine name (see `list`).")
    p_run.add_argument("args", nargs=argparse.REMAINDER, help="Arguments passed through to the engine.")

    p_chk = sub.add_parser("check", help="Run the engine’s native certificate checker.")
    p_chk.add_argument("engine", help="Engine name (see `list`).")
    p_chk.add_argument("args", nargs=argparse.REMAINDER, help="Arguments passed through to the native checker.")

    p_test = sub.add_parser("test", help="Run unit tests for one engine or `all`.")
    p_test.add_argument("target", nargs="?", default="all", help="Engine name or `all`.")

    args = parser.parse_args(argv)
    if args.cmd == "subject":
        return subject_workspace.run(args)
    if args.cmd == "cad":
        return cad_catalog.run(args, REGISTRY, TOOLS_DIR)
    if args.cmd == "list":
        return cmd_list(as_json=args.json)
    if args.cmd == "doctor":
        return cmd_doctor()
    if args.cmd == "design":
        from design import format_design, run_design
        try:
            result = run_design(args.input, args.out, portable=args.portable)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            print(f"design error: {exc}", file=sys.stderr)
            return 2
        print(json.dumps(result, indent=2) if args.json else format_design(result))
        return 0 if result["verified"] else 2
    if args.cmd == "compare":
        from design import run_comparison
        try:
            result = run_comparison(args.input, args.out)
        except (ValueError, OSError) as exc:
            print(f"comparison error: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"{result['status']}  {result['supported']}/{result['candidates']} figures analyzed")
            print(f"Comparison: {Path(result['output']) / 'index.html'}")
        return 2 if result["status"] == "UNSUPPORTED" else 0
    if args.cmd == "audit":
        from audit import format_summary, run_audit, AuditSpecError
        try:
            result = run_audit(args.input, out_dir=args.out)
        except (AuditSpecError, RuntimeError, OSError, json.JSONDecodeError) as exc:
            print(f"audit error: {exc}", file=sys.stderr)
            return 2
        if args.as_json:
            print(json.dumps(result, indent=2, sort_keys=True))
        else:
            print(format_summary(result))
        return 0 if result["verified"] else 1
    if args.cmd == "build":
        from audit import AuditSpecError
        from build_widget import build_workbench
        try:
            res = build_workbench(args.input, out_html=args.out, title=args.title, repair=args.repair)
        except (AuditSpecError, RuntimeError, OSError, json.JSONDecodeError) as exc:
            print(f"build error: {exc}", file=sys.stderr)
            return 2
        if args.as_json:
            print(json.dumps(res, indent=2))
        else:
            status = "CHECKED" if res["verified"] else "UNCHECKED"
            print(f"[{status}] Built {res['mode']} ({res['route']}) -> {res['out_html']} ({res['bytes']:,} bytes)")
        return 0 if res["verified"] else 1
    if args.cmd == "pipeline":
        from pipeline import run_pipeline
        report = run_pipeline(args.input, engine_name=args.engine, out_dir=args.out, verify=not args.no_verify)
        print(json.dumps(report, indent=2))
        return 0 if (args.no_verify or report["verified"]) else 1
    if args.cmd == "run":
        extra = args.args[1:] if args.args and args.args[0] == "--" else args.args
        return cmd_run(args.engine, extra, use_checker=False)
    if args.cmd == "check":
        extra = args.args[1:] if args.args and args.args[0] == "--" else args.args
        return cmd_run(args.engine, extra, use_checker=True)
    if args.cmd == "test":
        return cmd_test(args.target)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
