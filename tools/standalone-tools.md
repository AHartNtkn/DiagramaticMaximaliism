# Direct tools and worked design programs

Choose an entry by the material you have and the decision you need to make. Run the commands below from the repository root. Use a fresh output directory for each design or comparison. The [CAD library](library.md) indexes the registered engines by design task.

Use the [subject workspace](subject-workspace.md) to return to the same subject over several changes. Two external specifications have runnable workflows for [ordinary-text contrast](../docs/domain-problems/text-contrast.md) and [Unicode grapheme boundaries on a restricted alphabet](grapheme_trial/README.md).

## Construct a view for another person to use

- [Derive a complete reading or a lawful control](../docs/toolkit/inventing-readings-and-actions.md). Construct a distinguishing test or parameterize a set of admissible outcomes. The input class, operator access and physical realization matter.
- [Build a model for questions posed after delivery](../docs/toolkit/models-and-linked-views.md). Select compatible charts, identify where a walk ends, or certify what a later numerical query permits. Each family has a specified realization.
- [Recover a native edit from a desired output](../docs/toolkit/models-and-linked-views.md#follow-a-proposed-edit-into-a-response-view-and-back). For a finite typed calculation, derive which permitted groups of equal-valued inputs can reach the target and let the reader choose the records to change.
- [Draw the proof or its inferential warrant](../docs/toolkit/proof-identity-and-inference.md). Derive which rule uses share a mark or which distinction a composite resets. Native proof policy and supported map structure enter separately.
- [Author and join prerequisite diagrams](../docs/toolkit/inventing-compositional-notation.md). Derive the parts, test boundary compatibility and read the joined construction.
- [Explore a subject before choosing a question](../docs/toolkit/insights-from-figures.md#start-with-a-sheet-of-observations-before-choosing-a-question). Build an offline sheet from native operation tables. The reader can juxtapose observed records, record a prediction and reveal a new cell.
- [Discover a consequential relation or selection](../docs/toolkit/finding-significant-relations.md). Use native experiments to test a proposed insight. In a supplied selection device, derive marks and measure competing readings.
- [Transfer a principle to another mathematical use](../docs/toolkit/learning-visual-principles.md). Build and check a target interpretation or a figure for reconstructing a reasoning strategy. Human acquisition is a separate claim.

### Try a new input

| Native input | Runnable construction |
| --- | --- |
| Finite action and observation tables, or a family of polynomial observables | Generate a [predictive reading board](predictive_figures/draw.py) or [derivative diagram](derivative_readings/draw.py). [Inputs, commands and what the reader can recover](../docs/toolkit/inventing-readings-and-actions.md#discover-concepts-from-the-experiments-that-distinguish-them) |
| A complete affine relation table in the given field coordinates | [Discover part types, assemble a public part, then use it inside another](../docs/toolkit/inventing-compositional-notation.md#when-a-part-expresses-a-joint-constraint). [Builder](affine_parts/build.py) |
| A person and a finite setup with uncertain stock | [Generate a worksheet](sketch_review/worksheet.py) for grounded local decisions and a new offer diagram. [Completed example and custom inputs](../docs/toolkit/designing-with-sketches.md) |
| Positive ratio measurements or a permutation with a scope of admissible laws | [Generate a ratio drawing](ratio_patterns/draw.py) and follow an inconsistent cycle. For the law question, [compile the allowed lengths and inspect the witness-free alternatives](../docs/toolkit/seeing-structure-and-necessity.md). |
| Point coordinates, quadratic displacement cost and selected segments | [Generate linked geometric views](selective_geometry/draw.py), select the same segments in both and read their cost and ordinary lengths. [Input and worked comparison](../docs/toolkit/selective-geometry.md) |
| Two accounts of an action sequence, or a native meet table and an unfamiliar dictionary | [Build an experiment comparing the accounts](../docs/toolkit/comparisons-and-conventions.md), or [generate a lesson](comparison_figures/operation_lesson.py) distinguishing the possible dictionaries. |

## Draw from native data

For feasibility or change, use [a permission grid](../docs/toolkit/insights-from-figures.md), [a comparison of possible allocations](../docs/toolkit/surrounding-alternatives.md), or [a figure isolating the evidence for this instance](../docs/toolkit/instance-explanations.md). To make an operation legible, [draw routes derived from a multiplication table](../docs/toolkit/medium-from-obstructions.md). To make reasoning visible, [build a strand figure from equations](../docs/domain-problems/visual-proofs.md#construct-a-moving-proof-from-pairwise-laws) or [interpret a donor figure on a new rule system](../docs/toolkit/inventing-by-analogy.md). Each guide states which visual conventions the constructor uses.

## Build, check or compare a design

From finite binary operations, [derive a graphic convention for an aligned strip](../docs/toolkit/subject-to-conventions.md). From an order with rational quantities, [generate an exact region diagram](../docs/toolkit/constructing-proof-and-reference-figures.md#draw-containment-and-quantity-on-the-same-figure). The same guide provides an editable proof figure for composing paths or linear inequalities.

| Start with | Public entry | What you can do next |
| --- | --- | --- |
| A native lattice with a proposed way to score selections | [Use operation marks in a graph cut](engines/witness_adapters/README.md#can-the-operation-marks-serve-as-graph-cut-vertices) | Compare the actual marks and cut coordinates, decode the returned native selection, or identify the operation or score that prevents their reuse. |
| A summary derived from native operations and an equation suggested by its marks | [Compare the summary-generated and native model classes](engines/operation_summaries/README.md#does-an-equation-on-the-marks-hold-on-native-objects) | Obtain a native assignment separating the classes, or a uniform comparison under the stated generators. |
| A native lattice and a requested route of cover moves | [Derive events from the operation tables](engines/native_path_spaces/README.md#derive-a-route-directly-from-lattice-tables) | Recover each waypoint as a named lattice element or exhibit a position the proposed event diagram cannot support. |
| A connected edge selection and a drawing of the same graph | `python3 tools/engines/view_dictionaries/displayed_graph.py tools/engines/view_dictionaries/examples/concurrence.json tools/engines/view_dictionaries/examples/triangle.svg` | Inspect which edge dictionaries agree with the number of independent cycles. Replace the triangle drawing with the star to recover its common center. [Use a measurement across views](engines/view_dictionaries/README.md#resolve-a-dictionary-using-a-drawing) |
| A subject and a supported task | `python3 tools/dm.py design tools/examples/briefs/history-undo.json --out /tmp/dm-history` | Open the figure and inspect its evidence and scope in the report. Each supported pair of subject and task has its own input contract. [Design briefs](../docs/domain-problems/brief.md) |
| A proposed diagram with states, observables, gestures or a proof | `python3 tools/dm.py audit tools/examples/mixing_hull_audit.json` | Read the verdict and its mathematical assumptions. For supported workbench inputs, `python3 tools/dm.py build tools/examples/mixing_hull_audit.json -o /tmp/dm-mixing.html` produces a local interactive figure from the same input. [Audit and workbench formats](README.md#work-from-a-proposed-representation) |
| Finite multi-sorted tables | `python3 tools/dm.py pipeline tools/substrate_synthesizer/inputs/loop5.json --engine uniform` | Inspect the candidate carriers and the geometric audit on the scenes admitted by the pipeline. The [substrate synthesizer](substrate_synthesizer/README.md) also exposes native synthesis, certificate checking and gallery generation. |
| A finite predicate model, quadratic form or finite projection with edits | `python3 tools/refinement_diagrams/generator.py tools/refinement_diagrams/examples/quadratic_singular.json --out /tmp/dm-refinement` | Open the generated diagram and replay the construction with the standalone checker. The synthesizer above and this generator both have engine registry entries. [Refinement bundle and checker](refinement_diagrams/README.md) |
| A task, two supported rendered figures and the meaning of their marks | `python3 tools/dm.py compare tools/rendered_quality/examples/imported-relation.json --out /tmp/dm-quality` | Open `index.html` to locate the visual evidence or an incidental crossing. Use the generated `replay.json` to repeat the comparison. An imported SVG needs the task and mark correspondence used for its interpretation. [Rendered comparison format](rendered_quality/README.md) |

Three specialized command-line companions support particular design bundles. For a finite transition brief, `python3 tools/finite_task_view.py check BRIEF DIRECTORY` rechecks the classes, separating sequences and displayed bundle. For a moving line and segment, `python3 tools/proof_viewer.py BRIEF --check DIRECTORY` replays the proof bundle, and `--out DIRECTORY` creates one. For an admitted polynomial model, `python3 tools/carrier_readings.py tools/examples/calibration_readings.json /tmp/dm-carrier` compares charts and writes the exact request/result pairs. Use the design brief for its interactive rendering. [State and proof walkthroughs](roadmap.md) · [Carrier-to-reading adapter](carrier_readings.py) · [Example input](examples/calibration_readings.json)

## Analyze the mathematics before choosing a drawing

These five commands accept native mathematical inputs. Their JSON results provide design evidence. To pass a result to another method, identify how its labels, operations and guarantees correspond to the receiving input. Each row links to the input format and complete usage.

| Decision | Example or command | Read the result as |
| --- | --- | --- |
| Which coordinates, concepts, symmetries or parts follow from finite tables? | `python3 tools/structure_discovery.py edit-cuts tools/examples/square_edits.json` | The edit graph yields binary coordinates or an obstruction. Other subcommands compute independent cuts, congruence refinements, incidence concepts, Petri regions and symmetries. [Structure discovery](README.md#discover-structure-in-finite-models) |
| Which measurements exist, and are proposed values jointly attainable? | `python3 tools/finite_measurements.py diagram tools/examples/bit.json tools/examples/bit_pair.json tools/examples/bit_sum.json` | A JSON incidence diagram records the derived measurements and their relations. Use `hom` to enumerate measurements and `check` to test a labelling against the source. [Measurement commands](README.md#derive-and-check-state-measurements) |
| How many pins can be needed to explain a conflict? | `python3 tools/boolean_pin_conflicts.py --example OR_negative --pump 3` | A uniform bound or an unbounded family for the specified Boolean relation library. The example verifies a concrete minimal conflict. [Conflict classifier](README.md#bound-the-size-of-a-conflict-explanation) |
| How small can a unary wire palette be? | `python3 tools/unary_wires.py minimize tools/examples/flip.json` | A palette interpreting the model family. Use `verify` to test a candidate and obtain a separating pair if it loses a distinction. [Unary models](README.md#minimize-a-wire-alphabet) |
| Can one singleton wire model capture this family's common equalities? | `python3 tools/singleton_wires.py MODEL.json` | An interpretation or separating wiring diagrams, under the stated box arities and Boolean assignments. [Worked input](README.md#compare-singleton-wire-models) |

## Follow evidence between constructions

The first five scripts take a fresh output directory, as in `python3 docs/domain-problems/exchange_readings.py /tmp/dm-exchange`. The witness layout program takes a source. Run `python3 docs/domain-problems/witness_layouts.py build tools/examples/briefs/auxiliary-witnesses.json /tmp/dm-witness-layouts`. Replay its comparison with `python3 docs/domain-problems/witness_layouts.py check /tmp/dm-witness-layouts`. The programs exercise specified translations on their worked sources. The linked guides identify the mathematical commitments needed to adapt those translations.

| Starting decision | Replay | Evidence a designer can use |
| --- | --- | --- |
| What do different renderings reveal about a generated action? | [action_raster_readings.py](../docs/domain-problems/action_raster_readings.py) `DIRECTORY [--source MODEL] [--selected STATE]` | Read one token or the whole effect and compare the cost in the proposed raster encodings. [Action readings](../docs/domain-problems/action-raster-readings.md) |
| What happens to a selected polynomial root under a derived edit? | [polynomial_edit_readings.py](../docs/domain-problems/polynomial_edit_readings.py) | Trace a selected root through competing changes and inspect which readings persist. [Polynomial changes](../docs/domain-problems/polynomial-edit-readings.md) |
| When do the visible parts of a calculation suffice for editing it? | [replacement_coverage.py](../docs/domain-problems/replacement_coverage.py) | Test the recovered marks against whole-part and individual-input replacements. [Calculation and coverage](../docs/domain-problems/develop-a-subject.md#check-the-same-drawing-under-two-proposed-uses) |
| Does an exchange argument transfer to a different set of laws? | [exchange_readings.py](../docs/domain-problems/exchange_readings.py) | Compare the legal grids and the same two requested entries under Latin and Sudoku laws. [Grid exchange](../docs/domain-problems/exchange-readings.md) |
| Can the witness separating two operations change under selected pins? | [response_witness.py](../docs/domain-problems/response_witness.py) | Carry a distinguishing response into a pinned-reading model and check what forces the reading. [Response witness](../docs/domain-problems/response-witness.md) |
| Which layout makes a derived witness readable? | [witness_layouts.py](../docs/domain-problems/witness_layouts.py) `build BRIEF DIRECTORY` or `check DIRECTORY` | Compare two straight-wire layouts and a dot matrix on the same source relation, including which pairs remain readable at the requested resolution. [Witness layouts](../docs/domain-problems/witness-layouts.md) |

The [mixing workbench](../docs/domain-problems/mixing/index.html) is also directly usable in a browser. Choose a target and inspect mixture weights or a separating inequality for the supplied planar model. Its guide identifies which choices extend to other subjects and which belong to this workbench. [Mixing guide](../docs/domain-problems/mixing/README.md)

The design launcher uses the reading viewer, SVG/HTML templates and browser scripts to assemble the relevant output. Open those artifacts through their producing workflow. Test suites, submission replay, example encoders and publication scripts serve verification and maintenance. [Repository verification](../scripts/verify_repo.py)
