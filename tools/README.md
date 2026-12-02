# Run a diagram analysis

Use Python 3.10 or later and run these commands from the repository root. The core toolkit (`dm.py`, `audit.py`, `build_widget.py`, `pipeline.py`, `substrate_synthesizer/`, `refinement_diagrams/`, `53` pure-stdlib engines in `tools/engines/`, and all top-level finite solvers) uses the **Python standard library only** (Node.js is optional for JS/DOM viewer checks, and `sympy` is optional for the `4` continuous/symbolic engines).

For a direct handoff between engines, the [polynomial carrier and reading example](../docs/domain-problems/carrier-readings.md) translates source tasks and a viewing window through a discovered parameterization before running the next checker.

## Unified CLI, auditor, interactive workbench compiler & pipeline (`dm.py`)

Use [`dm.py`](dm.py) as the single entry point across all `59` registered engines, [`audit.py`](audit.py) to audit fixed interactive diagram candidates, synthesize automated finite/PL/nonlinear defect repairs, run guarded/3D or planar multi-step visual-proof synthesis, or run compositional/task-conditioned/algebraic carrier discovery with exact arithmetic, [`build_widget.py`](build_widget.py) (`dm.py build`) to compile audited/repaired specs into self-contained offline interactive HTML/SVG workbenches, and [`pipeline.py`](pipeline.py) to compose finite-carrier synthesis, Voronoi draggability, and finite-resolution chart conditioning in one end-to-end command:

```sh
python3 tools/dm.py list
python3 tools/dm.py doctor
python3 tools/dm.py audit tools/examples/mixing_hull_audit.json
python3 tools/dm.py audit tools/examples/mixing_hull_continuous_audit.json
python3 tools/dm.py audit tools/examples/metric_positivity_proof.json
python3 tools/dm.py audit tools/engines/interactive_repair/probes/finite_02_fiber.json
python3 tools/dm.py audit tools/engines/nonlinear_repair/probes/01_disk.json
python3 tools/dm.py audit tools/engines/multistep_visual_proofs/evidence/probes/01-projection-depth2.json
python3 tools/dm.py audit tools/engines/guarded_3d_proofs/evidence/reciprocal_guarded.request.json
python3 tools/dm.py audit tools/engines/algebraic_carrier_discovery/probes/s4.spec.json
python3 tools/dm.py audit tools/engines/compositional_carriers/probes/symmetry_on_boolean.json
python3 tools/dm.py audit tools/engines/task_carrier_synthesis/probes/02-three-media.json
python3 tools/dm.py build tools/examples/mixing_hull_audit.json -o /tmp/dm-mixing-workbench.html
python3 tools/dm.py build tools/examples/mixing_hull_audit.json --repair -o /tmp/dm-mixing-repaired.html
python3 tools/dm.py build tools/engines/multistep_visual_proofs/evidence/probes/01-projection-depth2.json -o /tmp/dm-proof-workbench.html
python3 tools/dm.py build tools/engines/guarded_3d_proofs/evidence/paraboloid_graph.request.json -o /tmp/dm-paraboloid-workbench.html
python3 tools/dm.py build tools/engines/algebraic_carrier_discovery/probes/fano.spec.json -o /tmp/dm-fano-workbench.html
python3 tools/dm.py build tools/engines/compositional_carriers/probes/greedy_cycle.json -o /tmp/dm-compositional-workbench.html
python3 tools/dm.py build tools/engines/task_carrier_synthesis/probes/04-linked.json -o /tmp/dm-task-workbench.html
python3 tools/dm.py build tools/engines/nonlinear_repair/probes/02_folded_view.json -o /tmp/dm-nonlinear-workbench.html
python3 tools/dm.py pipeline tools/substrate_synthesizer/inputs/transfer_05.json --engine compositional
python3 tools/dm.py pipeline tools/substrate_synthesizer/inputs/loop5.json --engine uniform
python3 tools/dm.py test all
```

- `dm.py audit <spec.json>` auto-detects ergonomic finite candidates (`dm.candidate/1`, `dm.bundle/1`), ergonomic continuous/semialgebraic candidates and visual proofs (`dm.continuous/1`, `dm.proof/1`), finite/PL/affine and nonlinear continuous interactive repair specs (`interactive_repair`, `nonlinear_repair`), guarded/3D and 16-constructor planar visual-proof requests (`guarded_3d_proofs`, `multistep_visual_proofs`), compositional, task-conditioned, algebraic, multi-point, and two-point carrier discovery specs (`compositional_carriers`, `task_carrier_synthesis`, `algebraic_carrier_discovery`, `multipoint_carrier_discovery`, `carrier_discovery`), raw finite/continuous fixed-candidate specs (`candidate_auditor`, `symbolic_auditor`), universal visual-proof candidates (`free_visual_proofs`), or multi-sorted finite structures (`pipeline.py`). Pass `--json` for full JSON output or `--out DIR` to save lowered specs and reports.
- `dm.py build <spec.json> [-o OUT.html] [--repair]` runs the exact auditor/synthesizer and compiles the verified result across all `9` core routes into a self-contained offline interactive HTML/SVG workbench: clickable state/gesture & retraction canvases with synchronized linked-view commutation panes and before/after Pareto repair comparison (finite auditing & automated repair, plus `--repair` lowering directly from finite `dm.candidate/1` / `dm.bundle/1` specs), live 2D pointer dragging with continuous retraction vectors and certified CAD counterexample jumps (continuous semialgebraic), live curved-manifold dragging with certified jump loci $\Sigma$, shaded rational Federer-reach safe collars, curved degree-2 cues, and folded-view enrichment comparison (nonlinear continuous repair), draggable planar premise points with a 16-constructor DAG step scrubber (multi-step visual proofs), guarded multi-DAG branch switchers with live parameter sliders, rotatable 3D-to-2D orthographic SVG projection, and branch-local vs. global minimal axiom supports (guarded & 3D proofs), family-native carrier explorers (algebraic carrier discovery), side-by-side multi-sort coupled carrier stages with cross-sort coupling arrows and factor-vs.-joint Pareto switchers (compositional carriers), and task/modality profile switchers showing syntactic congruence classes, Bellman read costs $C_P / C_{\mathrm{seq}}$, modality flips, and side-by-side linked two-view correspondences (task-conditioned carrier synthesis).
- `dm.py pipeline` runs compositional (`--engine compositional`) or uniform (`--engine uniform`) synthesis, checks the emitted bundle mathematically, extracts every scene's exact rational target coordinates, computes exact Voronoi drag margins $\delta/2$ and collision checks, computes exact squared scale-normalized and affinely preconditioned margins (`normalized_margin_sq`, `preconditioned_margin_sq`), and returns the exact non-scalarized joint Pareto frontier using law-set inclusion and exact rational margin comparisons.
- `dm.py run <engine> [args...]` and `dm.py check <engine> [args...]` dispatch directly to any integrated engine or its checker in [`tools/engines/`](engines/README.md).

### Check a mathematical certificate

Run `dm.py audit` on an exact JSON input from the table. The command runs the producer and then runs the checker on the input and its certificate. Certificate acceptance concerns the reported claim and its declared grammar, candidates, and budgets. A checked counterexample, obstruction, or inconclusive result retains that meaning. These routes produce mathematical reports. The interactive HTML compiler supports the nine routes described above.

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

| What do you have? | What do you want to find? | Program |
| --- | --- | --- |
| Any tag-free single- or multi-sorted finite structure (with optional reader tasks & modalities) | **Compositional multi-family coupled discovery** (`compositional_carriers`), **task-conditioned carrier synthesis & medium selection** (`task_carrier_synthesis`), polynomial-time algebraic discovery up to $|A|=64$ (`algebraic_carrier_discovery`), 31-profile multi-point discovery (`multipoint_carrier_discovery`), two-point discovery (`carrier_discovery`), or synthesis -> drag & conditioning (`dm.py pipeline`) | [`dm.py audit`](audit.py) · [`dm.py pipeline`](pipeline.py) · [Integrated engines](engines/README.md) |
| A fixed or defective interactive diagram (finite, rational PL, or curved nonlinear semialgebraic), coupled doctrines, or abstract realizability spec | Unified finite (`candidate_auditor`) or continuous (`symbolic_auditor`) audit; **nonlinear continuous interactive repair & topological obstructions** (`nonlinear_repair`) and finite/PL/affine automated repair (`interactive_repair`); offline interactive HTML/SVG workbench compilation (`dm.py build`); interior realizability kernel (`interior_unification`); $\mathsf{A}/\mathsf{L}/\mathsf{E}/\mathsf{U}$ absorption & active repair | [`dm.py audit`](audit.py) · [`dm.py build`](build_widget.py) · [`dm.py run`](engines/README.md#1-general-realizability-law-absorption--composition-core) |
| A finite Boolean table, rational symmetric matrix, or finite surjection with partial edits | Generate a residual-refinement diagram, exact auxiliary construction, SVG/HTML views, and an observation certificate | [Refinement diagrams](#generate-certified-refinement-diagrams) |
| Interactive diagrams, `D2` draggable specs, deductive calculi, or multi-view lenses | Certify parallel spatial cue warrant, multi-modality kernel adequacy, crossing burden, `D2` Voronoi/reach, hybrid wall-crossing & hysteresis, proof-by-dragging, bidirectional lenses, or chart preconditioning | [`dm.py run`](engines/README.md#3-interaction-multi-view-lenses--perceptual-quality) |
| Candidate visual proofs or premise-only claims over infinite families, multivariate polynomials, distance/LMI constraints, semialgebraic curves, or proof nets | **Guarded multi-DAG & $2\mathrm{D}\to 3\mathrm{D}$ dimension-lifting visual-proof synthesis** (`guarded_3d_proofs`), 16-constructor planar DAG synthesis (`multistep_visual_proofs`), policy-relative free-theorem auditing (`free_visual_proofs`), curved/irrational-root stratum closure (`symbolic_auditor`), exact rational SONC/SOS proofs, visual counterexamples, Schoenberg/Liu–Pataki/Connelly rigidity, ordered $\mathbb{Q}(\alpha)$ $LDL^T$, 2D Hermite/Sturm CAD & tropical curves, or MLL proof nets | [`dm.py audit`](audit.py) · [`dm.py run`](engines/README.md#4-exact-visual-proofs-counterexamples--realalgebraic-geometry) |
| Cross-domain probe systems (algorithms, functors, probability, operators, homology, curvature, symmetry, concurrency, dynamics, games) | Run verified reference constructions and checkers across contrasting mathematical worlds | [`dm.py run`](engines/README.md#5-cross-domain-reference--probe-engines) |
| A finite edit graph, legal configuration table, operation table, incidence table, transition graph, or relational structure | Derive partial-cube edit cuts, independent coordinate factors, coarsest operation-compatible congruences, formal concept lattices, minimal elementary Petri nets, or automorphism orbits | [Finite structure discovery](#discover-structure-in-finite-models) |
| Operation tables for a model and a system | Which measurements distinguish states and which proposed readings can coexist? | [Finite measurements](#derive-and-check-state-measurements) |
| Finite Boolean relations with a clockwise port order | How many pinned terminals can a user need to explain an impossible setting? | [Pin conflicts](#bound-the-size-of-a-conflict-explanation) |
| Relations on wires with unary boxes or scalars | What is the smallest wire alphabet that preserves the family's diagram equalities? | [Unary wire models](#minimize-a-wire-alphabet) |
| One-value wire models with boxes of arbitrary arity | Can one model express exactly the common equations? | [Singleton wire models](#compare-singleton-wire-models) |

## Synthesize competing substrates from one uniform schema

A tag-free uniform synthesizer (`tools/substrate_synthesizer/`) accepts raw finite multi-sorted tables (`sorts`, `relations`, `operations`, `tasks`, up to 8 elements per sort), canonicalizes identifiers over all permutations, exhaustively discovers congruences/direct products, Latin cancellation/translation matchings, formal concepts/topologies, and Djoković partial-cube cuts (or exact obstructions), lowers them into 10 law-absorbing carrier grammars (+ 3 explicitly disqualified baselines including post-hoc `sign_rail`), emits universal native law-absorption ledgers with countercodes and 11 exact parallel spatial metrics across three unweighted Pareto fronts (`structural_frontier`, `feasible_frontier`, `frontier`), and checks every `bundle.json` with `checker.py`.

```sh
python3 tools/substrate_synthesizer/synth.py tools/substrate_synthesizer/inputs/loop5.json /tmp/synth-loop5
python3 tools/substrate_synthesizer/checker.py tools/substrate_synthesizer/inputs/loop5.json /tmp/synth-loop5/bundle.json tools/substrate_synthesizer/observations.json
python3 -m unittest discover -s tools/substrate_synthesizer -v
```

See [substrate_synthesizer/README.md](substrate_synthesizer/README.md) for the uniform schema (`SCHEMA.md`), universal law-absorption proofs (`PROOFS.md`), contract (`CONTRACT.md`), and 14-input examples (`reproduce.py`). Its 32-primitive compositional extension lives in [`tools/engines/compositional_synthesizer/`](engines/README.md#2-carrier-discovery--synthesis) (building directly on `tools/substrate_synthesizer/` without duplicating code).

## Generate certified refinement diagrams

A shared residual-refinement engine (`REFINE`, `ZERO_FACE`, `QUOTIENT`, `EMBED`) generates diagrams, traces, elementary coordinate-vs-zero observations, standalone SVGs and interactive HTML across three exact input schemas: finite Boolean implications (`kind: "finite"`), universal nonnegativity of rational symmetric quadratic forms (`kind: "quadratic"`), and linked source/quotient edit views (`kind: "system"`). A checker verifies every certificate with answer labels, equations and explanations removed.

```sh
python3 tools/refinement_diagrams/generator.py tools/refinement_diagrams/examples/quadratic_singular.json --out /tmp/refinement-demo
python3 tools/refinement_diagrams/checker.py /tmp/refinement-demo/input.json /tmp/refinement-demo/construction.json /tmp/refinement-demo/observations.json
python3 -m unittest discover -s tools/refinement_diagrams -v
```

See the [refinement diagrams guide](refinement_diagrams/README.md) for all three JSON schemas and rule-ablation flags (`--disable REFINE`).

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
