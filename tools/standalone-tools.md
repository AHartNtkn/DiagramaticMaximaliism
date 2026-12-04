# Direct tools and worked design programs

Choose an entry by the material you have and the decision you need to make. Run the commands below from the repository root. Use a fresh output directory for each design or comparison. The [CAD library](library.md) indexes the registered engines by design task.

Use the [subject workspace](subject-workspace.md) to return to the same subject over several changes. Two external specifications have runnable workflows for [ordinary-text contrast](../docs/domain-problems/text-contrast.md) and [Unicode grapheme boundaries on a restricted alphabet](grapheme_trial/README.md).

## Build, check or compare a design

| Start with | Public entry | What you can do next |
| --- | --- | --- |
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
