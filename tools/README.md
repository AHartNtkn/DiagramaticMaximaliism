# Use the diagram toolkit

Run these commands from the repository root with Python 3.10 or newer. The finite-state, refinement and continuous reading examples use the standard library. Some specialist engines use SymPy. Run `python3 tools/dm.py doctor` to check optional dependencies.

[Use the CAD library from a subject through a design decision](library.md) · [Worked workflows for derived views, rendered comparisons and proof inspection](roadmap.md)

Run `python3 tools/dm.py cad` to browse by design decision, `python3 tools/dm.py cad --search finite command` to find methods by input, or `python3 tools/dm.py cad action_views` for a method’s guide, native commands and scope. [Direct tools and worked programs](standalone-tools.md)

To work on a subject over several revisions, use `dm.py subject open SOURCE DIRECTORY`. Reopen the checked claims with `subject show DIRECTORY`, or assess a changed input with `subject refresh DIRECTORY --source NEW_SOURCE`. [Subject inputs, examples and result meanings](subject-workspace.md)

## Start with the information you have

To distinguish operations that ordinary points cannot see, [discover a faithful probe and trace a composition](engines/operation_probes/README.md). To find what selected readings of one specimen imply throughout a model class, [inspect the locked readings](engines/pinned_readings/README.md) and try releasing a pin.

Given two legal objects, [derive which parts can be exchanged together](engines/proof_transfer/README.md). A lesson learned on a bijection can be interpreted on an exact cover. In a conservation problem, two individually legal exchanges can overlap in an illegal one. The diagram identifies the balance that still has to hold.

For a subject with several diagrams, [derive a missing question](engines/portfolio_requirements/README.md) or [test the same drawing under two possible edit policies](../docs/domain-problems/develop-a-subject.md#check-the-same-drawing-under-two-proposed-uses). For a finite calculation, [draw the parts of a replacement](engines/replacement_diagrams/README.md). For a sorted relation, [see which symmetries a placement licenses](engines/visible_symmetries/README.md). With two limits on a changing configuration, [draw the feasible moves and their obstructions](engines/budgeted_motion/README.md).

From a list of multiset rules, [build a graphical proof convention](engines/construction_proofs/README.md) before choosing the starting inventory or target. For two models with shared commands and separate state names, [discover the possible alignments](engines/shared_command_views/README.md) and test what a selection implies for later pairings.

For a tree of Boolean tables, [discover a cut diagram and inspect a refusal](engines/mixed_constraint_views/README.md). For independently arriving subsets, [prepare separate drawings and locate a compatible pair](engines/independent_layers/README.md).

A [finite order table](engines/lattice_languages/README.md) can give a mark language and a way to translate through a bounded lattice homomorphism. [Rational readings and thresholds](engines/measurement_evidence/README.md) can give a positional code with a guarantee under a specified error. For a [binary affine model](engines/affine_activity_views/README.md), compare the activities supported by different bases. For [integer conservation equations](engines/conservation_workspace/README.md), generate a workspace in which the user can restrict a quantity and see which commitments remain feasible.

For a finite action, [derive the objects worth distinguishing](engines/action_views/README.md) and [check what survives display](engines/raster_evidence/README.md). A [worked handoff](../docs/domain-problems/action-raster-readings.md) feeds actual derived effects into three rendering experiments and compares reading a selected token with identifying the full action.

With finite objects and operation tables alone, [explore readings](engines/discovered_readings/README.md) before selecting a task. With a matrix assembly semantics, [derive local graphical rules](engines/diagram_calculus/README.md). To explain whether two records satisfy a linear assembly requirement, [derive a spatial comparison](engines/spatial_readings/README.md). To retain witnesses between local subjects, [check the overlap](engines/coherent_views/README.md).

With polynomial coefficients alone, [generate competing edits](engines/formula_edits/README.md). Given a rational quadratic law, [derive spatial evidence](engines/quadratic_spatial_warrants/README.md) from its coefficients. Given typed steps and equations on paths, [derive a proof diagram](engines/proof_orders/README.md) and compose it with another.

If the permissible changes are already known, [linear preservation constraints](engines/affine_handles/README.md) and [cover edits on ordered states](engines/prefix_gestures/README.md) can each determine which parts of a drawing a user can move.

## Start from a subject and a task

For instance, start with finite histories, their counts and a partial undo operation. Ask what can happen after undo when only counts are visible.

```sh
python3 tools/dm.py design tools/examples/briefs/history-undo.json --out /tmp/dm-history
```

Read `report.json` in the output directory. For this subject the generated diagram distinguishes source histories inside each count fibre. Both AB and BA project to (1,1), but their projected undo outcomes differ. The finite implication and quadratic tasks also emit diagrams. The continuous reading comparison also links chart coordinates and collision witnesses to the original model in an offline viewer. Use a fresh output directory for each brief. [Executable briefs, artifacts and result meanings](../docs/domain-problems/brief.md)

## Derive a view or inspect a proof

```sh
python3 tools/dm.py design tools/examples/briefs/transition-view.json --out /tmp/dm-states
python3 tools/dm.py design tools/examples/briefs/moving-intersection.json --out /tmp/dm-proof
python3 tools/dm.py design tools/examples/briefs/calibration.json --out /tmp/dm-readings
```

Each command writes `diagram.html` and the checked mathematical evidence in its output directory. Give each run a fresh directory.

For a model given by polynomial equations or inequalities, generate a proof diagram and an edit program directly from the subject and claim.

```sh
python3 tools/dm.py design tools/engines/root_coordinate_proofs/examples/parabola.json --out /tmp/dm-root-proof
```

Open `root-diagram/diagram.svg` to inspect the generated root lines. On the shifted parabola the figure shows that $(x-1)^2$ has a double root at $x=1$ and stays positive on either side. The curve equation then gives $y\ge 2$ everywhere in the window. The bundle retains the exact atlas, the edit program and the source task for replay. [Root-coordinate engine and edit commands](engines/root_coordinate_proofs/README.md)

## Discover which objects to draw

```sh
python3 tools/dm.py design tools/examples/briefs/auxiliary-witnesses.json --out /tmp/dm-auxiliaries
```

Inspect the alternative descriptions in `diagram.html`. A table can decide adjacency in one lookup. When the reader needs to point to a shared part, the incidences of a derived mark supply evidence. Different minimum families can explain every edge of the same graph. [Input language, resource coordinates and symmetry](engines/auxiliary_objects/README.md)

## Compare two presentations of the same task

For two finite query and update tables, give a state translation and a binary source word for each state. The comparison checks every named query and update, then builds and checks a display independently on each side.

```sh
python3 tools/engines/task_display_discovery/compare_presentations.py tools/engines/task_display_discovery/examples/presentations.json --out /tmp/dm-presentations
```

Read `comparison.json`. For a two-bit word, reading the second prefix parity directly takes two probes in the raw encoding and one in the cumulative encoding. Flipping the first input bit changes one original cell or two, respectively. Each certificate concerns the common post-loading budget. [Design examples and cost assumptions](engines/task_display_discovery/README.md)

## Compare rendered SVGs

```sh
python3 tools/dm.py compare tools/rendered_quality/examples/relation.json --out /tmp/dm-relation
python3 tools/dm.py compare tools/rendered_quality/examples/area-tiling.json --out /tmp/dm-area
```

Open the comparison’s `index.html` and select a judgment to locate its evidence in each drawing. The input declares the mathematical task and reading resolution. The evaluator measures the final supported SVG geometry. [Inputs, examples and scope](roadmap.md)

## Work from a proposed representation

| Given | Command | What to inspect |
| --- | --- | --- |
| Candidate states, gestures, readings or a proof in a recognized format | `dm.py audit FILE` | A mathematical report. Read the verdict and the hypotheses on which it depends. |
| A candidate supported by the workbench compiler | `dm.py build FILE -o viewer.html` | An offline HTML/SVG interface. Supported views include finite and continuous audits, carrier exploration and proof constructions. |
| Multi-sorted finite tables | `dm.py pipeline FILE --engine compositional` or `--engine uniform` | Discovered carriers, exact drag margins and non-dominated alternatives under the specified comparison. |
| A specialist engine’s native input or certificate | `dm.py run ENGINE ...` or `dm.py check ENGINE ...` | The engine’s native output. Use its own documented arguments and working directory conventions. |

```sh
python3 tools/dm.py audit tools/examples/calibration_readings.json --out /tmp/dm-calibration
python3 tools/dm.py build tools/examples/mixing_hull_audit.json -o /tmp/dm-mixing.html
python3 tools/dm.py pipeline tools/substrate_synthesizer/inputs/loop5.json --engine uniform
python3 tools/dm.py list
```

[Mathematical methods by design task](../docs/methods.md) · [Engine inputs and runnable examples](engines/README.md) · [Source-to-chart calculation](../docs/domain-problems/carrier-readings.md)

## Check a mathematical certificate

Run `dm.py audit` on an exact JSON input from the table. The command runs the producer and then runs the checker on the input and its certificate. Certificate acceptance concerns the reported claim and its declared grammar, candidates, and budgets. A checked counterexample, obstruction, or inconclusive result retains that meaning. These routes produce mathematical reports. The workbench compiler has its own set of supported formats.

```sh
python3 tools/dm.py audit tools/engines/cross_stage_composition/probes/01_clean.json --out /tmp/dm-cross-stage
```

| Mathematical task | Example input |
| --- | --- |
| Polynomial and rational carriers under a declared bounded grammar, with scoped obstructions. | [Run this input](engines/continuous_carrier_discovery/probes/01_circle.json) |
| Compare supplied continuous charts and linked readings for declared tasks and observers. | [Run this input](engines/continuous_task_charts/probes/01_compression_refinement.json) |
| Joint finite synthesis of carrier, proof and interaction choices under preservation requirements. | [Run this input](engines/cross_stage_composition/probes/01_clean.json) |
| Exact all-size claims, failure indices and cost crossovers for a declared family language. | [Run this input](engines/parametric_families/probes/01_deception.json) |
| Finite stochastic and nondeterministic observations, exact lumpability and rational robustness checks. | [Run this input](engines/stochastic_robustness/probes/01_lumpability_repair.json) |
| One-parameter proof deformation, refutation and bounded hypothesis, branch and constructor repair. | [Run this input](engines/dynamic_proof_repair/probes/01a_construction_singularity.json) |
| Lemma-based spatial proof search and supported higher-degree curve, topology and chart certificates. | [Run this input](engines/lemmatized_proofs_repair/evidence/01_claim_only_spatial_incidence.request.json) |

Pass `--json` to inspect the full report. With `--out DIR`, a successful checker writes the certificate as `DIR/ENGINE_result.json`. To replay it separately, `dm.py check ENGINE` takes the native checker arguments. Use absolute paths for files outside the engine directory.

## Use a native construction directly

Use the [engine directory](engines/README.md) for input formats, commands, and proof scopes. For example, the [finite substrate synthesizer](substrate_synthesizer/README.md) generates competing carriers from finite multi-sorted tables, while [refinement diagrams](refinement_diagrams/README.md) exposes the primitive construction and observation certificates used by three design briefs. The remaining commands below operate directly on finite models.

## Discover structure in finite models

Run six proved finite structural-discovery constructions directly on JSON tables (pass `-` to read from stdin):

```sh
python3 tools/structure_discovery.py edit-cuts tools/examples/square_edits.json
python3 tools/structure_discovery.py concepts tools/examples/sierpinski_topology.json
python3 tools/structure_discovery.py congruence tools/examples/z4_ring.json
python3 tools/structure_discovery.py petri-regions tools/examples/diamond_transitions.json
```

- `edit-cuts` computes Djoković distance cuts for a simple undirected edit graph, returning minimal binary edit coordinates on partial cubes or an exact tie/distance-mismatch witness (`docs/domain-problems/discovering-structure.md`).
- `independent-cuts` computes the Boolean algebra of legal coordinate cuts on a table of legal joint configurations, returning the unique finest independent partition and optional move locality (`docs/domain-problems/instance-views.md`).
- `congruence` computes the coarsest operation-compatible refinement of a visible partition on a finite algebra, recording concrete witnessing operation contexts for each split (`docs/domain-problems/instance-views.md`).
- `concepts` derives the formal concept lattice `(extent, intent)`, Hasse cover edges, and object/attribute concept maps from an incidence table—for instance, recovering the Alexandrov specialization order from a finite topology's open-set table (`tools/examples/sierpinski_topology.json`).
- `petri-regions` enumerates pure elementary-net 0/1 regions on a labelled transition graph, tests state separation and disabled-event exclusion, and synthesizes a minimum-place net or returns the exact obstruction.
- `symmetries` computes the automorphism group, element/pair orbits, and intrinsicness checks of a finite relational or algebraic structure (`tools/examples/z6_ring.json`).

[Program and input formats](structure_discovery.py)

## Derive and check state measurements

Take a bit with addition modulo two as the measuring device and a pair of independently varying bits as the system. A measurement is a function from the four system states to the two device values that preserves addition.

```sh
python3 tools/finite_measurements.py hom tools/examples/bit.json tools/examples/bit_pair.json
python3 tools/finite_measurements.py diagram tools/examples/bit.json tools/examples/bit_pair.json tools/examples/bit_sum.json
python3 tools/finite_measurements.py check tools/examples/bit.json tools/examples/bit_pair.json tools/examples/bit_sum.json tools/examples/odd_labels.json
```

The first command returns four measurements in order: zero, the first bit, the second bit, and their sum. The second returns a labelled incidence diagram as JSON. Each triple lists three measurement indices whose readings always satisfy the supplied sum relation. The third tests readings `[0,1,1,1]`. It reports `attainable: false` and identifies the violated sum at marks 1, 2, and 3. For a vocabulary that misses a constraint, a label can respect every listed relation and still be unattainable. The checker reports both outcomes.

To use another model, give its carrier size and one output table per named operation. Elements are numbered from zero. Table entries follow lexicographic argument order. The system uses the same operation names and arities. The `relations` command generates compatible relations through a supplied arity bound, `search` tests that bound on subalgebras of finite powers (an exhausted bounded search returns `inconclusive`), and `plane` constructs finite projective-plane witness systems (`--q`, `--k`, `--with-homs`) that defeat arbitrary fixed arity bounds on the three-element zero-product control. [Program and input formats](finite_measurements.py)

```sh
python3 tools/finite_measurements.py search tools/examples/bit.json 2 --max-power 2
python3 tools/finite_measurements.py plane --q 2 --with-homs
```

## Bound the size of a conflict explanation

A user pins terminal values on an initially satisfiable planar diagram. A conflict explanation is a subset of the pins that already makes completion impossible. The classifier computes the least uniform size bound across all diagrams built from a supplied Boolean library, or gives a construction with arbitrarily large minimal conflicts.

```sh
python3 tools/boolean_pin_conflicts.py --example equality
python3 tools/boolean_pin_conflicts.py --example OR_negative --pump 3
```

Equality has sharp bound two. An OR output pinned to one above leaves pinned to zero can require every pin in the explanation. The second command constructs a concrete conflict, checks infeasibility, and checks that deleting each individual pin restores a solution. Supply a JSON file (or `-` / stdin) in place of `--example` to classify your own library. List allowed rows of each relation in its clockwise port order. [Program and input format](boolean_pin_conflicts.py)

## Minimize a wire alphabet

Specify a family of models interpreting the same unary boxes as binary relations, and scalar boxes as truth values. Unary tables may be supplied either as lists of `[input, output]` pairs or as nonnegative integer bitmasks (bit `input * size + output`). Two wirings are equivalent in the family if they have equal interpretations in every model. A proposed palette must preserve this equivalence at all boundaries.

```sh
python3 tools/unary_wires.py verify tools/examples/flip.json
python3 tools/unary_wires.py minimize tools/examples/flip.json
```

The example model swaps two wire values. Its one-value candidate equates the swap with an identity wire. Verification returns this pair of diagrams as a witness. Minimization returns a two-value palette and its relation table. The `--max-size` option caps exhaustive enumeration when working on larger inputs. A failed search below the proven upper bound leaves the optimum unresolved. [Input](examples/flip.json) · [Program and API](unary_wires.py)

## Compare singleton wire models

Each source model supplies a Boolean value for every box, indicating whether its one possible boundary tuple is allowed. Give each box's input and output arities. The solver checks whether one interpretation captures all common equalities. A negative result supplies distinguishing diagrams encoded as repeated generator applications. Pass a JSON file, `-`, or pipe on stdin.

```sh
printf '%s\n' '{"signature":{"red":[1,1],"blue":[1,1]},"models":[{"red":true,"blue":false},{"red":false,"blue":true}]}' | python3 tools/singleton_wires.py -
```

The result is `exists: false`. The identity wire, the red box, and the blue box give three distinct pairs of truth values across the two models, while any one-value interpretation has only two unary relation tables. [Program and input format](singleton_wires.py)

## Self-tests and repository verification

Every top-level solver supports `--self-test` (`finite_measurements.py` also keeps the `selftest` subcommand alias). To verify all tool self-tests, documented CLI examples, `tools/refinement_diagrams/`, `docs/domain-problems/mixing/index.html`, live Markdown links/anchors, research-frontier invariants and guide SVG reproducibility in one command, run:

```sh
python3 scripts/verify_repo.py
```

Pass `--fast` to skip the slower exhaustive `unary_wires.py --self-test` suite during quick local checks.
