# Derive and compare views of a finite subject

Supply finite sorts, relation tuples, operation rows and the tasks a reader should answer. The engine looks for structure that can be expressed by ten carrier families. It also produces three raw or diagnostic baselines. Each candidate comes with a diagram, a ledger of the laws its construction enforces and a comparison on each task.

From the repository root, generate diagrams for a five-element loop and check the resulting bundle.

```sh
engine=tools/substrate_synthesizer
python3 "$engine"/synth.py "$engine"/inputs/loop5.json /tmp/substrate-scenes
python3 -I "$engine"/checker.py "$engine"/inputs/loop5.json /tmp/substrate-scenes/bundle.json "$engine"/observations.json
```

The output directory holds the mathematical bundle and semantic scene JSON and SVG for each view. The checker verifies the bundle against the input and observation policy. Use the SVG to inspect a candidate and its exact semantic geometry to evaluate a claim.

[Input grammar](SCHEMA.md) · [Certificate and scene semantics](CONTRACT.md) · [Construction vocabulary](VOCABULARY.md) · [Mathematical guarantees](PROOFS.md)

## Supply a fresh theory

Encode finite sets, relation tuples, operation rows and typed task expressions in
exactly the schema of `SCHEMA.md`. An unknown operation row is undefined; names
are opaque. Do not add a theory name, a kind field, coordinates, a decomposition
or a preferred renderer. Run the same two commands above with the new JSON path.
The supplied schema example is complete and can be run without filling any code.

Inputs in the schema use the existing library. A new mathematical construction
requires adding a rule to the authored vocabulary. The engine rejects canonicalization above its declared cap
(8 elements per sort, 250,000 relabellings). Partial and heterogeneous operations
remain valid inputs, but the current primary algebra carriers target total
homogeneous reducts. Missing views and omitted symbols are reported explicitly.

## Reading law certificates

A local ledger first states input-independent carrier laws and their proof-rule
names. It partitions every registered native property into absorbed/external,
records concrete excluded classes and supplies complete valid countercodes for
illustrated externally enforced properties. Proofs never infer universality
from one successful input. The input-obligation list additionally accounts for
every discovered claim of the supplied structure as absorbed, externally checked
or omitted by that view. This prevents a product or congruence from disappearing
from the comparison merely because another carrier was selected.

A qualifying view has at least one discovered structural law enforced by its
syntax. Raw tables, raw matrices and post-hoc sign rails do not qualify. The
permutation carriers enforce row cancellation; bijective columns, a unit and
associativity are separately checked and never smuggled into wellformedness.

## Reading quality comparisons

Each task has three explicit fronts in each comparison mode:

- `structural_frontier`: views that both answer the task and qualify structurally.
- `feasible_frontier`: all views that answer the task, including raw baselines.
- `frontier`: the complete diagnostic set, including unsupported lower bounds.

Sequential comparison uses loss, support, total and worst-case probes. Joint
comparison adds exact spatial exposure and incidental-defect axes. Costs are
minimized and benefits maximized separately; no scalar score combines them.
A nondominated alternative is not asserted to be perceptually superior.

Crossing minima are scoped: convex graph vertex orders and permutations within
existing Hasse height-level slots. Other templates carry a zero general lower
bound, not a claim of an exact minimum. Reflection/translation count decorated
site alignments, not semantic automorphisms. The probe model assumes named
address lookup and free arithmetic on observed values; it is not a measured
human-time model.
