"""Find a diagram design method by the decision to make and the input available."""

from __future__ import annotations

import json
from pathlib import Path
import re
import sys

# Describe the starting information in the vocabulary a designer can recognize.
# The current result and its evidence come from the mathematical engine index.
TASKS = {
    "readings": ("Decide what objects, distinctions or questions to expose", {
        "purpose_encounters": "Finite operation tables with a call-tree access convention, call limit and memory budget",
        "observable_formulas": "First-order question, prior and native access on finite powersets or prime-field vector spaces",
        "staged_records": "Destructive replica or binary stream and mixed stages, permitted actions and record capacity",
        "operation_summaries": "Finite native operation tables with a summary and exact realization objective",
        "destructive_inspections": "One changing binary specimen, linear inspections and a terminal destructive opening",
        "refinement_readings": "Fixed affine specimen, priced nested interval probes and a sign or witness task",
        "subject_activities": "A finite graph, indexed vectors or a truth table, with an interval-selection budget",
        "selection_identities": "Finite typed operations and native observations on selectable records",
        "design_clarifications": "Partial commands, a language of possible uses and a capacity for the display",
        "portfolio_requirements": "Finite states, relations, observations, actions and a proposed purpose",
        "action_views": "Finite command tables on named states",
        "discovered_readings": "Finite algebra given by operation tables",
        "auxiliary_objects": "Binary relation or partial command table",
        "operation_probes": "Finite-dimensional commutative unital rational algebra from a table, polynomial quotient, commuting operators or supported response family",
        "replacement_diagrams": "Full table of a finite calculation with named inputs",
        "visible_symmetries": "Finite sorted sets and relations",
        "pinned_readings": "Affine laws, affine or supported quadratic readings, a specimen and selected locks",
    }),
    "represent": ("Choose coordinates, marks or a display medium", {
        "public_notations": "Native operations and readings, physical authoring actions and raw scans of an inscription",
        "path_permissions": "Finite Boolean programs or supported typed equational presentations with declared path uses",
        "lattice_mark_design": "Opaque native meet and join tables, an independent update and available physical contacts",
        "native_path_spaces": "Finite prerequisite order, reversible single moves and optional forbidden state histories",
        "cooperating_marks": "Affine operations over binary registers and permitted communication channels",
        "reader_operations": "Finite carriers with native operation tables or a factored divisor domain",
        "instance_languages": "Shortest-path distance matrix of a partial cube, or finite lattice operations",
        "substrate_synthesizer": "Finite sorts, relation tuples, operation rows and tasks",
        "compositional_synthesizer": "Finite sorts, partial or total operations, relations and typed tasks",
        "carrier_discovery": "Finite model with operations, relations and equations",
        "multipoint_carrier_discovery": "Finite operation and relation tables with equations",
        "algebraic_carrier_discovery": "Finite operation tables, relations and equations",
        "compositional_carriers": "Finite sorts, typed operations and relations, admissible carriers and couplings",
        "continuous_carrier_discovery": "Rational polynomial model, operations, laws and chart policy",
        "continuous_task_charts": "Bounded real domain, polynomial tasks and admissible charts",
        "task_carrier_synthesis": "Finite algebra, task answers, candidate carriers and reader policy",
        "task_display_discovery": "Query and update semantics, resource bound and reader contract",
        "affine_activity_views": "Binary affine equations, structural maps and a legal object",
        "lattice_languages": "Finite bounded lattices and optional homomorphisms",
        "spatial_primitives": "Finite operation table, lattice or incidence data and target primitive",
    }),
    "connect": ("Relate objects, translate readings or compose local views", {
        "witness_adapters": "Finite meet and join tables with rational scores or finite labelled deterministic transitions",
        "repair_interpretations": "Finite motion permutations or finite save-and-return observations, with downstream uses and storage budgets",
        "joint_choices": "Oriented polygonal cells, a free cyclic relabelling and circle-valued answers",
        "view_dictionaries": "Prerequisite relations and lattice operations, or vertex incidence and edge overlap",
        "compatible_choices": "Finite affine witness constraints or compatible plane fields on a triangulated surface",
        "natural_correspondences": "Finite-support constructors, named labels, identification laws and a selected item",
        "shared_command_views": "Two finite state models acted on by shared commands",
        "linked_witness_views": "Finite source states, projection, observations, partial edits and trace",
        "coherent_views": "A tree of overlapping finite graph contexts with mark costs",
        "independent_layers": "Boolean compatibility relation and two independently held subsets",
        "coupled_dualities": "Paired finite structures with relations, operations, actions or pairings",
        "parametric_zoom": "Finite groups, rings, posets or labelled transition systems, or supported indexed schematics",
        "bidirectional_lenses": "Legal pane states, observations, edits and repair distance",
        "substrate_gluing": "Local coordinate descriptions, seam identifications and readings to preserve",
        "doctrine_coupling": "Finite stages, typed ports and required equations",
        "cross_stage_composition": "Finite catalogue of carriers, proofs, gestures and compatibility constraints",
        "functorial_diagrams": "Finite abelian groups, finite posets or rational polytopes with typed arrows",
    }),
    "manipulate": ("Choose edits, move a specimen or repair a gesture", {
        "selection_tracking": "Finite permutation-labelled control graph, initial selection, observable events and sensor costs",
        "source_interventions": "Ordered acyclic Boolean or three-element-field calculation, named gates, interventions and endpoint queries",
        "affine_handles": "Rational linear preservation constraints and requested changes",
        "budgeted_motion": "Legal settings, two continuous readings and selectable settings",
        "conservation_workspace": "Bounded integer variables and conservation equations",
        "dragology": "Legal states and moves, candidate encodings and pointer queries",
        "formula_edits": "Degree and coefficients of a square-free monic polynomial",
        "hybrid_dragging": "Bounded parameters, polynomial walls, sign guards and hysteresis width",
        "interactive_repair": "Finite, piecewise-linear or affine candidate with repair choices",
        "live_views": "Supported finite algebra, order, mechanical or probability specification",
        "mixed_constraint_views": "Tree of Boolean truth tables and optional partial commitments",
        "nonlinear_repair": "Semialgebraic legal states, ambient edits, permitted repairs and chart policy",
        "prefix_gestures": "Finite distributive lattice and a cover-edit policy",
        "proof_dragging": "Calculus, constructors, guarded rules, legal handles and a goal predicate",
    }),
    "reason": ("Build or inspect a proof, calculus or counterexample", {
        "proof_interfaces": "Native path premises, rational equations or Lipschitz constructors and a required kind of evidence",
        "model_inferences": "Finite algebras generating a variety, named terms, observations and permitted probes",
        "continuation_assertions": "Forest insertions or word removals and a reading that can fail to survive the next action",
        "auxiliary_assertions": "Cyclic translations, affine static constructions, or total affine updates with a polynomial feature degree",
        "open_deductions": "Typed lexical templates or guarded calculations with limited resources",
        "representative_arguments": "Graph patterns or exact evaluation identities and a fresh instance",
        "auxiliary_proofs": "Real-algebraic, counting, tiling or linear-incidence claim with hypotheses",
        "construction_proofs": "Multiset production rules and optional initial and target inventories",
        "continuous_proofs": "Equations, inequalities, parameters, domain and proof tasks",
        "diagram_calculus": "Finite commutative semiring tables for composing matrices",
        "dynamic_proof_repair": "Parameterized claim, legal domain, witness obligations and construction",
        "free_visual_proofs": "Candidate geometric construction, premises, observed claim and policy",
        "guarded_3d_proofs": "Semialgebraic premises, claim and guarded construction policy",
        "lemmatized_proofs_repair": "Claim with primitive objects, or a supported geometric constraint system",
        "multistep_visual_proofs": "Planar geometric primitives, premises, goal and search bounds",
        "proof_nets": "Multiplicative linear-logic proof structures, typed sharing graphs or word rewrites",
        "proof_orders": "Typed paths, labelled steps and equations on paths",
        "proof_transfer": "Finite sorted relational laws, including bounded sums and Boolean formulas, and two legal models (e.g. permutations)",
        "quadratic_spatial_warrants": "Rational polynomial of degree at most two",
        "refinement_diagrams": "Finite Boolean predicates, rational quadratic form or finite surjection with a partial map",
        "root_coordinate_proofs": "Bounded real polynomial model and claim, witness or fibre-count task",
        "sonc_proofs": "Rational polynomial on real tuples or the nonnegative orthant",
        "spatial_readings": "Pairs of records with rational difference constraints on their adjustments",
        "visual_counterexamples": "Claim, domain and search bounds in a supported refutation family",
    }),
    "quality": ("Judge a proposed drawing and what a reader can distinguish", {
        "calibration_transport": "Registered pixels, physical taps and calibration evidence, or a native two-stage swap history",
        "inspection_calibration": "Task, physical layouts and readings of a registered threshold instrument",
        "redraw_inspections": "Native emissions, permitted redraws and grounded material measurements",
        "visual_relationships": "Calibrated raw depictions and native readings in a finite affine model",
        "candidate_auditor": "Candidate with finite states, gestures, readings and visible cues",
        "chart_conditioning": "Rational planar points and lines, predicates, preserved laws and chart choices",
        "crossing_topology": "Graph and policy for wire crossings, or supported braid or incidence description",
        "measurement_evidence": "Rational measurements, order or threshold queries and positional uncertainty",
        "multimodal_access": "Finite states, tasks, witnesses, actions, modalities and candidate layouts",
        "raster_evidence": "Legal objects, task answers, calibrated reader and colored raster observations",
        "spatial_quality": "Scenes, task answers, permitted inspection sites and geometric predicates",
        "stochastic_robustness": "Finite stochastic or nondeterministic actions, observations and perturbation policy",
        "symbolic_auditor": "Polynomial parameters, domains, visible features and tasks, or geometric premises and claim",
    }),
    "laws": ("Determine which laws a representation enforces across instances", {
        "interior_unification": "Proposed presentation with supported normalizers, polarities or transports",
        "law_absorption": "Finite laws and carriers or a supported symbolic substrate",
        "law_enforcement": "Presentation of equations or constraints and supported rewrite or repair operations",
        "parametric_families": "Symbolic family indexed by positive integers and proposed construction",
        "universal_realizability": "Finite algebra or relations, named laws, interpretations and maps",
    }),
    "specialist": ("Use geometry already available for a particular mathematical input", {
        "algebraic_fields": "Ordered real number field, isolating interval and geometric data",
        "algorithm_geometry": "Algorithm states, legal steps, display maps, invariants and termination measure",
        "concurrent_processes": "Finite event order or Petri net",
        "conic_rigidity": "Squared distances, rational semidefinite pencil or bar-and-joint framework",
        "curved_symplectic": "Oriented mesh, transport loops or specified symplectic flow",
        "game_bifurcations": "Finite two-player game with rational payoffs",
        "higher_categories": "Typed generators, lanes and events or a supported coherence problem",
        "homological_diagrams": "Finite simplicial complex, filtrations and chain data",
        "nonlinear_dynamics": "Equations, parameter assumptions, domain and queries in a supported family",
        "probabilistic_diagrams": "Rational joint table, marginals and costs or finite probability law",
        "semialgebraic_tropical": "Rational polynomial systems or lattice supports with heights",
        "spectral_operators": "Rational matrices of dimension two or three and selected readings",
        "symmetry_representations": "Finite-type Cartan matrix and dominant highest weights, or supported group actions with invariant data",
    }),
}

# A method has one home above and can answer further design decisions.
ALSO = {
    "readings": ("shared_command_views", "mixed_constraint_views", "parametric_zoom", "spatial_readings"),
    "represent": ("operation_probes", "auxiliary_objects", "quadratic_spatial_warrants", "visible_symmetries"),
    "connect": ("action_views", "proof_transfer", "compositional_carriers", "proof_orders"),
    "manipulate": ("pinned_readings", "linked_witness_views", "bidirectional_lenses", "dynamic_proof_repair"),
    "reason": ("natural_correspondences", "higher_categories", "law_enforcement", "conic_rigidity", "proof_dragging"),
    "quality": ("task_display_discovery", "affine_activity_views", "continuous_task_charts", "visual_counterexamples"),
    "laws": ("diagram_calculus", "spatial_primitives", "free_visual_proofs", "construction_proofs"),
}

RESOURCES = {
    "Reopening a subject and its design claims": "tools/subject-workspace.md",
    "Working with the method library": "tools/library.md",
    "Standalone tools by task": "tools/standalone-tools.md",
    "Subject workflow and stopping conditions": "docs/domain-problems/develop-a-subject.md",
}
LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def method_records(registry, tools_dir):
    """Join each method's decision, public guide, mathematical evidence and actual launcher."""
    index = tools_dir / "engines/README.md"
    root = tools_dir.parent
    decisions = {}
    for line in index.read_text().splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 3:
            continue
        guide = LINK.findall(cells[1])
        if guide:
            guide_path = (index.parent / guide[0]).resolve()
            reviews = [(index.parent / link).resolve() for link in LINK.findall(cells[2])]
            decisions[guide_path.parent.name] = (cells[0], guide_path, reviews)
    given = {name: source for _, group in TASKS.values() for name, source in group.items()}
    records = {}
    for spec in registry:
        name = spec.name
        decision, guide_path, reviews = decisions[name]
        directory = Path("tools") / spec.rel_dir
        groups = [slug for slug, (_, members) in TASKS.items()
                  if name in members or name in ALSO.get(slug, ())]
        records[name] = {
            "method": name, "tasks": groups, "given": given[name], "decision": decision,
            "guide": str(guide_path.relative_to(root)),
            "evidence": [str(path.relative_to(root)) for path in reviews],
            "native_working_directory": str(directory),
            "entrypoint": [spec.entrypoint, *spec.entry_args],
            "checker": [spec.checker, *spec.checker_args] if spec.checker else None,
            "optional_packages": list(spec.optional_deps),
        }
    return records


# Entries outside the engine registry use their own public commands. A worked
# program can exercise several methods without defining a general conversion.
DIRECT = {
    "mark_cut": ("reusable workflow", "represent connect readings",
                 "Finite native meet and join tables, an independent operation and a rational score",
                 "Test whether operation marks also encode a minimum cut and decode its native selection",
                 "python3 tools/engines/witness_adapters/mark_cut.py",
                 "tools/engines/witness_adapters/README.md#can-the-operation-marks-serve-as-graph-cut-vertices"),
    "summary_inferences": ("reusable workflow", "represent laws readings",
                           "A finite algebra, a derived summary and a proposed native comparison",
                           "Test a law from summary marks on the original operations and the intended model classes",
                           "python3 tools/engines/operation_summaries/summary_inferences.py",
                           "tools/engines/operation_summaries/README.md#does-an-equation-on-the-marks-hold-on-native-objects"),
    "lattice_routes": ("reusable workflow", "represent connect readings",
                       "Finite lattice tables and desired waypoints in its reversible cover moves",
                       "Translate cover moves into prerequisite events or exhibit a missing intermediate position",
                       "python3 tools/engines/native_path_spaces/lattice_routes.py",
                       "tools/engines/native_path_spaces/README.md#derive-a-route-directly-from-lattice-tables"),
    "displayed_graph": ("reusable workflow", "readings connect quality",
                        "Selected edge overlap data and a disk-and-port drawing of the same connected graph",
                        "Resolve a joint reading by measuring the drawing and comparing candidate dictionaries",
                        "python3 tools/engines/view_dictionaries/displayed_graph.py",
                        "tools/engines/view_dictionaries/README.md#resolve-a-dictionary-using-a-drawing"),
    # role, decisions, designer supplies, result, public command, guide
    "subject": ("subject workspace", "readings represent connect manipulate quality", "Native subject or checked design brief, optional tracked requirements and revised source",
                "Open several views and see which design claims and witnesses survive a change",
                "python3 tools/dm.py subject", "tools/subject-workspace.md"),
    "grapheme_boundaries": ("reusable workflow", "readings reason", "ASCII letters and Unicode Regional Indicators",
                            "Select a source cluster and explain its boundaries using a derived state diagram",
                            "python3 tools/grapheme_trial/trial.py", "tools/grapheme_trial/README.md"),
    "text_contrast": ("reusable workflow", "readings reason", "Background and selected foreground relative luminances",
                      "Draw and check the passing foreground bands as the background changes",
                      "python3 tools/dm.py subject", "docs/domain-problems/text-contrast.md"),
    "unary_wires": ("direct method", "represent laws", "Unary and scalar relation tables on finite alphabets",
                    "Find the smallest faithful wire alphabet or verify a proposed wire palette",
                    "python3 tools/unary_wires.py", "tools/README.md#minimize-a-wire-alphabet"),
    "singleton_wires": ("direct method", "represent laws", "Box arities and singleton wire models",
                        "Find a common faithful wire alphabet or produce separating wiring diagrams",
                        "python3 tools/singleton_wires.py", "tools/README.md#compare-singleton-wire-models"),
    "finite_measurements": ("direct method", "readings represent", "Finite algebra tables, optional measurement system and relational vocabulary",
                            "Construct an incidence diagram of measurements and check a proposed labelling",
                            "python3 tools/finite_measurements.py", "tools/README.md#derive-and-check-state-measurements"),
    "boolean_pin_conflicts": ("direct method", "manipulate reason", "Planar Boolean relation library with ordered ports",
                              "Bound the number of pins needed to explain a conflict or construct growing conflicts",
                              "python3 tools/boolean_pin_conflicts.py", "tools/README.md#bound-the-size-of-a-conflict-explanation"),
    "structure_discovery": ("direct method", "represent readings manipulate", "Finite edit graph, product coordinates, operation tables, incidence or transitions",
                            "Find coordinates, independent parts, concepts, regions or symmetries within the chosen input language",
                            "python3 tools/structure_discovery.py", "tools/README.md#discover-structure-in-finite-models"),
    "design": ("launcher", "represent readings reason manipulate", "Subject and intended task in a supported combination",
               "Build a checked diagram or reading and inspect its evidence", "python3 tools/dm.py design", "docs/domain-problems/brief.md"),
    "audit": ("launcher", "quality laws reason", "Proposed representation or a supported mathematical specification",
              "Run a recognized mathematical producer and checker and read the verdict", "python3 tools/dm.py audit", "tools/README.md#check-a-mathematical-certificate"),
    "build": ("launcher", "represent manipulate", "Workable interactive candidate, proof or carrier specification",
              "Construct an offline interactive workbench", "python3 tools/dm.py build", "tools/README.md#work-from-a-proposed-representation"),
    "compare": ("launcher", "quality", "Task, display resolution, supported SVG candidates and mark bindings",
                "Compare diagram quality, recoverable answers and incidental geometry across rendered figures",
                "python3 tools/dm.py compare", "tools/rendered_quality/README.md"),
    "pipeline": ("reusable workflow", "represent quality", "Finite multi-sorted operation and relation tables",
                 "Audit generated scenes for drag margins and compare law and geometry tradeoffs",
                 "python3 tools/dm.py pipeline", "tools/library.md#reuse-a-result-at-another-stage"),
    "carrier_readings": ("reusable workflow", "represent readings connect", "Supported polynomial subject, window and task quantities",
                         "Transport readings into discovered charts and decode a separation in native coordinates",
                         "python3 tools/carrier_readings.py", "docs/domain-problems/carrier-readings.md"),
    "finite_task_view": ("bundle checker", "quality readings", "Finite transition brief and generated diagram bundle",
                         "Recheck state classes, separating sequences and display for the brief",
                         "python3 tools/finite_task_view.py check", "tools/standalone-tools.md#build-check-or-compare-a-design"),
    "proof_viewer": ("bundle viewer and checker", "reason", "Supported moving-line and segment proof brief",
                     "Build the proof bundle or replay its displayed evidence", "python3 tools/proof_viewer.py", "tools/roadmap.md"),
    "ruler_bookmarks": ("reusable workflow", "readings represent connect", "Finite lattice, a derived ruler and two selected elements",
                        "Check which ruler readings remain adequate for future native operations",
                        "python3 tools/engines/selection_identities/ruler_bookmarks.py",
                        "tools/engines/selection_identities/README.md#can-one-ruler-stand-for-the-selected-element"),
    "action_raster_readings": ("reusable workflow", "readings connect quality", "Finite command tables, optional selected state and supplied renderer policies",
                              "Read a generated action from a raster for one state or the whole effect",
                              "python3 docs/domain-problems/action_raster_readings.py", "docs/domain-problems/action-raster-readings.md"),
    "witness_layouts": ("reusable workflow", "represent quality", "Symmetric irreflexive relation and display resolution",
                        "Compare incidental wire crossings and readable pairs in layouts of generated witnesses",
                        "python3 docs/domain-problems/witness_layouts.py", "docs/domain-problems/witness-layouts.md"),
    "polynomial_edit_readings": ("worked program", "manipulate readings", "Worked quadratic and root-membership question",
                                 "Trace a selected polynomial root through generated edits",
                                 "python3 docs/domain-problems/polynomial_edit_readings.py", "docs/domain-problems/polynomial-edit-readings.md"),
    "replacement_coverage": ("worked program", "readings manipulate", "Worked finite calculation and two proposed edit policies",
                             "Check what can be edited from the recovered parts under each policy",
                             "python3 docs/domain-problems/replacement_coverage.py", "docs/domain-problems/develop-a-subject.md#check-the-same-drawing-under-two-proposed-uses"),
    "exchange_readings": ("worked program", "connect reason", "Worked Latin and Sudoku laws on the same two grids",
                          "Test how an exchange argument changes with the laws",
                          "python3 docs/domain-problems/exchange_readings.py", "docs/domain-problems/exchange-readings.md"),
    "response_witness": ("worked program", "connect readings manipulate", "Worked distinguishing response and selected pinned measurements",
                         "Carry a separating function into a model and determine what can still change",
                         "python3 docs/domain-problems/response_witness.py", "docs/domain-problems/response-witness.md"),
    "mixing_workbench": ("browser workbench", "specialist reason manipulate", "Target in a supplied planar mixing model",
                         "Inspect feasible mixture weights or a separating inequality",
                         "docs/domain-problems/mixing/index.html", "docs/domain-problems/mixing/README.md"),
}

# Each key is a documented program, and only named participants consume or
# produce data in that specific program. A listed pair is not an arbitrary API.
WORKFLOW_MEMBERS = {
    "mark_cut": ("lattice_mark_design", "witness_adapters"),
    "summary_inferences": ("operation_summaries", "model_inferences"),
    "lattice_routes": ("view_dictionaries", "native_path_spaces"),
    "displayed_graph": ("redraw_inspections", "view_dictionaries"),
    "ruler_bookmarks": ("instance_languages", "selection_identities"),
    "subject": ("action_views", "witness_layouts", "carrier_readings", "text_contrast",
                "grapheme_boundaries", "source_interventions"),
    "pipeline": ("substrate_synthesizer", "compositional_synthesizer"),
    "carrier_readings": ("continuous_carrier_discovery", "continuous_task_charts"),
    "action_raster_readings": ("action_views", "raster_evidence"),
    "witness_layouts": ("auxiliary_objects", "compare"),
    "polynomial_edit_readings": ("formula_edits", "quadratic_spatial_warrants"),
    "replacement_coverage": ("replacement_diagrams", "portfolio_requirements"),
    "response_witness": ("operation_probes", "pinned_readings"),
    "exchange_readings": ("proof_transfer",),
    "text_contrast": ("root_coordinate_proofs",),
}

VOCABULARY = {
    "natural_correspondences": "naturality bijection matching selected partner label merger identification",
    "selection_tracking": "hidden motion timely sensing track a root partial observation memory",
    "source_interventions": "reachability cancellation deletion edits restore gate path evidence",
    "diagram_calculus": "graphical language graphical calculus graphical reasoning proof theory equational theory",
    "lattice_languages": "graphical language visual grammar",
    "proof_orders": "proof theory graphical calculus proof dependencies",
    "proof_nets": "proof theory proof without syntax",
    "free_visual_proofs": "graphical reasoning visual geometric proof",
    "spatial_quality": "diagram quality visual noise distracting spurious structure",
    "raster_evidence": "diagram quality legibility visual evidence",
    "crossing_topology": "diagram quality spurious wire crossings visual noise",
    "chart_conditioning": "diagram quality geometric robustness",
    "mixed_constraint_views": "infeasible commitments pin conflict",
}


def full_catalog(registry, tools_dir):
    records = method_records(registry, tools_dir)
    for entry in records.values():
        entry["role"] = "registered engine"
    for name, (role, tasks, given, decision, command, guide) in DIRECT.items():
        records[name] = {"method": name, "role": role, "tasks": tasks.split(), "given": given,
                         "decision": decision, "entrypoint": command.split(), "guide": guide,
                         "native_working_directory": ".", "direct_tools_guide": "tools/standalone-tools.md"}
    for program, members in WORKFLOW_MEMBERS.items():
        workflow = records[program]
        for name in (*members, program):
            records[name].setdefault("worked_workflows", []).append({
                "program": program, "role": workflow["role"], "purpose": workflow["decision"],
                "guide": workflow["guide"], "participants": list(members),
            })
    return records


def add_parser(sub):
    parser = sub.add_parser("cad", help="Find a method by design decision or mathematical input.")
    parser.add_argument("item", nargs="?", help="Task or method name (omit for the directory).")
    parser.add_argument("--search", nargs="+", metavar="WORD", help="Find methods matching every search word.")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable results.")


def run(args, registry, tools_dir):
    records = full_catalog(registry, tools_dir)
    if args.item and args.item not in TASKS and args.item not in records:
        print(f"Unknown design task or method {args.item!r}. Try 'cad' or 'cad --search WORD'.", file=sys.stderr)
        return 2
    if args.item in records and args.search:
        print("Choose a task to filter, or inspect the method by name.", file=sys.stderr)
        return 2
    if args.item in records:
        entry = records[args.item]
        if args.json:
            print(json.dumps(entry, indent=2))
            return 0
        print(f"{entry['method']} — {entry['decision']}\nGiven: {entry['given']}")
        print(f"Design tasks: {', '.join(entry['tasks'])}")
        print(f"Inputs, example, output and limits: {entry['guide']}")
        print(f"Access: {entry['role']}")
        if entry["role"] == "registered engine":
            print(f"Mathematical evidence: {', '.join(entry['evidence'])}")
            print(f"Native working directory: {entry['native_working_directory']}")
            print(f"dm.py run {args.item} dispatches to {' '.join(entry['entrypoint'])}")
            if entry["checker"]:
                print(f"dm.py check {args.item} dispatches to {' '.join(entry['checker'])}")
            print(f"Registered Python dependencies: {', '.join(entry['optional_packages']) or 'standard library'}")
        else:
            print(f"Direct entry from repository root: {' '.join(entry['entrypoint'])}")
            print(f"Commands and examples: {entry['direct_tools_guide']}")
        for work in entry.get("worked_workflows", ()):
            print(f"[{work['role']}] {work['purpose']} — {work['guide']}")
        return 0
    if args.item is None and not args.search:
        tasks = {slug: {"decision": title, "methods": sum(slug in r["tasks"] for r in records.values())}
                 for slug, (title, _) in TASKS.items()}
        if args.json:
            print(json.dumps({"tasks": tasks, "registered_methods": len(registry), "direct_entries": len(DIRECT), "resources": RESOURCES}, indent=2))
            return 0
        print("What design decision do you need to make?\n")
        for slug, task in tasks.items():
            print(f"  {slug:12} {task['decision']} ({task['methods']})")
        print(f"\n{len(registry)} registered methods and {len(DIRECT)} direct tools, launchers and workflows. An entry can serve several decisions.")
        print("  python3 tools/dm.py cad readings")
        print("  python3 tools/dm.py cad --search finite command")
        print("  python3 tools/dm.py cad action_views")
        for label, path in RESOURCES.items():
            print(f"{label}: {path}")
        return 0
    words = re.findall(r"\w+", " ".join(args.search or []).casefold().replace("_", " "))
    results = []
    for name, entry in sorted(records.items()):
        if args.item and args.item not in entry["tasks"]:
            continue
        text = " ".join([name.replace("_", " "), entry["given"], entry["decision"], entry["role"], VOCABULARY.get(name, "")]).casefold()
        if all(word in text for word in words):
            results.append(entry)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        if args.item:
            print(TASKS[args.item][0])
        for entry in results:
            print(f"\n{entry['method']} [{entry['role']}] — {entry['decision']}\n  Given: {entry['given']}")
        if not results:
            print("No catalog entry matches these terms. Try fewer words or browse the task directory.")
        print("\nUse 'python3 tools/dm.py cad METHOD' for the example, evidence and interface.")
        print(f"Standalone tools by task: {RESOURCES['Standalone tools by task']}")
    return 0
