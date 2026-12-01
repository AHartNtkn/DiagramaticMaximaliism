# Run a diagram analysis

Use Python 3.10 or later and run these commands from the repository root. Every tool uses the Python standard library only (Node.js is optional and used only for JavaScript viewer and prototype tests). All CLI solvers print JSON to stdout and support `--self-test`.

| What do you have? | What do you want to find? | Program |
| --- | --- | --- |
| Any tag-free finite multi-sorted structure (opaque sorts, relations, operations, formal tasks) | Discover congruences, products, loops/translations, formal concepts/topologies, or partial-cube cuts; synthesize 10 law-absorbing carriers (+ 3 disqualified baselines) with universal law-absorption ledgers, countercodes, 11 parallel spatial metrics across 3 Pareto fronts, and isolated `-I` verification | [Uniform multi-substrate synthesizer](#synthesize-competing-substrates-from-one-uniform-schema) |
| A finite Boolean table, a rational symmetric matrix, or a finite surjection with partial edits | Generate a diagram, exact auxiliary construction, SVG/HTML views and an independently checkable observation certificate | [Refinement diagrams](#generate-certified-refinement-diagrams) |
| A finite edit graph, legal configuration table, operation table, incidence table, transition graph, or relational structure | Derive partial-cube edit cuts, independent coordinate factors, coarsest operation-compatible congruences, formal concept lattices, minimal elementary Petri nets, or automorphism orbits | [Finite structure discovery](#discover-structure-in-finite-models) |
| Operation tables for a model and a system | Which measurements distinguish states and which proposed readings can coexist? | [Finite measurements](#derive-and-check-state-measurements) |
| Finite Boolean relations with a clockwise port order | How many pinned terminals can a user need to explain an impossible setting? | [Pin conflicts](#bound-the-size-of-a-conflict-explanation) |
| Relations on wires with unary boxes or scalars | What is the smallest wire alphabet that preserves the family's diagram equalities? | [Unary wire models](#minimize-a-wire-alphabet) |
| One-value wire models with boxes of arbitrary arity | Can one model express exactly the common equations? | [Singleton wire models](#compare-singleton-wire-models) |

## Synthesize competing substrates from one uniform schema

A tag-free uniform synthesizer (`tools/substrate_synthesizer/`, promoted from [Q55 Round 02](../archive/docs/research/addressed/Q55.md)) accepts raw finite multi-sorted tables (`sorts`, `relations`, `operations`, `tasks`, up to 8 elements per sort), canonicalizes identifiers over all permutations, exhaustively discovers congruences/direct products, Latin cancellation/translation matchings, formal concepts/topologies, and Djoković partial-cube cuts (or exact obstructions), lowers them into 10 law-absorbing carrier grammars (+ 3 explicitly disqualified baselines including post-hoc `sign_rail`), emits universal native law-absorption ledgers with countercodes and 11 exact parallel spatial metrics across three unweighted Pareto fronts (`structural_frontier`, `feasible_frontier`, `frontier`), and verifies every `bundle.json` with an isolated `-I checker.py`.

```sh
python3 tools/substrate_synthesizer/freeze.py verify tools/substrate_synthesizer/freeze.json
python3 tools/substrate_synthesizer/synth.py tools/substrate_synthesizer/inputs/loop5.json /tmp/q55-loop5
python3 -I tools/substrate_synthesizer/checker.py tools/substrate_synthesizer/inputs/loop5.json /tmp/q55-loop5/bundle.json tools/substrate_synthesizer/observations.json
python3 -m unittest discover -s tools/substrate_synthesizer -v
```

See [substrate_synthesizer/README.md](substrate_synthesizer/README.md) for the uniform schema (`SCHEMA.md`), universal law-absorption proofs (`PROOFS.md`), contract (`CONTRACT.md`), 14-input reproduction (`reproduce.py`), and blind post-freeze transfers (`transfer_05` split-retraction category negative boundary and `transfer_06` tetrahedral quandle positive transfer). Larger and specialized verified executable packages from closed studies (`Q57-resolution.zip`, `Q58-analyzer.zip`, `Q59-compositional-synthesis.zip`, `Q60-resolution.zip`, `Q61-resolution.zip`, `Q62-resolution.zip`, `Q64-executable.zip`, `Q66-complete.zip`, `Q67-deliverables.zip`, `Q69-certified-dragging.zip`, `Q70-bundle.zip`, `Q71-complete.zip`, `Q73-complete.zip`, `Q74-resolution.zip`, `Q75-certified-robustness.zip`) are preserved byte-for-byte in [archive/docs/research/responses/incorporated/](../archive/docs/research/responses/incorporated/README.md) so `tools/` stays lean and strictly Python-stdlib-only.

## Generate certified refinement diagrams

A shared residual-refinement engine (`REFINE`, `ZERO_FACE`, `QUOTIENT`, `EMBED`) generates diagrams, traces, elementary coordinate-vs-zero observations, standalone SVGs and interactive HTML across three exact input schemas: finite Boolean implications (`kind: "finite"`), universal nonnegativity of rational symmetric quadratic forms (`kind: "quadratic"`), and linked source/quotient edit views (`kind: "system"`). An isolated checker verifies every certificate with answer labels, equations and explanations removed.

```sh
python3 tools/refinement_diagrams/generator.py tools/refinement_diagrams/examples/quadratic_singular.json --out /tmp/refinement-demo
python3 -I tools/refinement_diagrams/checker.py /tmp/refinement-demo/input.json /tmp/refinement-demo/construction.json /tmp/refinement-demo/observations.json
python3 -m unittest discover -s tools/refinement_diagrams -v
```

See the [refinement diagrams guide](refinement_diagrams/README.md) for all three JSON schemas, rule-ablation flags (`--disable REFINE`), and provenance linking the untouched frozen Q54 submission archive.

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
