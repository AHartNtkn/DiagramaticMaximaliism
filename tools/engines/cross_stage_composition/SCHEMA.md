# Finite cross-stage specifications and certificates

## 1. Scope and interface

This format describes a **finite synthesis language**, not an oracle over all geometric media. A specification declares subject data and admissible medium, embedding, display, retraction, view and cue choices. None is labelled a winner. `engine.synthesize(spec)` enumerates every product choice. `checker.check(spec, report)` independently verifies the report and raises `ValueError` on an invalid mathematical claim. Both files are standalone Python standard-library programs.

Command lines:

```
python engine.py probes/01_clean.json --output /tmp/clean-certificate.json
python checker.py probes/01_clean.json /tmp/clean-certificate.json
python test_suite.py
```

All numeric input is an integer or a string matching `-?[0-9]+(/[0-9]+)?`, with nonzero denominator. Booleans are separate from numbers. JSON floating point numbers, decimal strings in numeric positions, NaN and infinity are rejected. Rational output is a reduced fraction string (an integer string when the denominator is one). An unattainable cost or proof size is JSON `null`, interpreted as positive infinity when minimized.

## 2. Expression language

An expression is one of:

* `["v", i]`: coordinate `i` of the current vector;
* `["arg", j, i]`: coordinate `i` of operation argument `j`;
* `["const", q]`: rational or Boolean literal;
* `["add", a, b]`, `["sub", a, b]`, `["mul", a, b]`, `["div", a, b]`, `["min", a, b]`, `["max", a, b]`;
* `["neg", a]`, `["eq", a, b]`, `["lt", a, b]`, `["le", a, b]`;
* `["and", a, b]`, `["or", a, b]`, `["not", a]`, `["if", p, a, b]`.

Scalar answers belong to the disjoint union of Booleans and rationals: `True` and rational `1` are distinct. Arithmetic and ordered comparisons require rational operands. Equality may compare any scalar answers, with distinct scalar types unequal. Boolean operators require Boolean operands and evaluate both operands; `if` requires a Boolean predicate and evaluates only its selected branch. Its branches may return different scalar types in queries or views. Coordinate-valued vectors require rational expressions. Division by zero is undefined. Coordinate indexing outside the declared vector is undefined. No expression can query a source identifier, atom answer table, target answer table or another program. A decoder evaluates to a source-state value vector.

`grammar` has `native_ops`, `construction_ops` and `max_nodes` (positive integer). Membership is checked recursively, including terminal opcodes. `native_ops` is the declared bounded local/native grammar; `construction_ops` is the premise-input construction grammar. Native operation and retraction admission is a syntactic property. Calling a grammar native does not prove a substrate-independent anti-encoding theorem. The source's finite tables are reference semantics and cannot be called by native expressions.

## 3. Input

Root keys are `version` (1), `name` (informational only), `grammar`, `subject`, `laws`, `proof`, `reader`, `interaction`, `requirements`, `media`, and optional `transforms`.

### Subject

`subject.states` is a nonempty ordered list of `{id, values}` records with distinct identifiers and distinct nonempty rational value vectors of equal length. `subject.task` is a list of JSON labels, one per source state. `subject.atoms` maps atom identifiers to equally long Boolean lists. `subject.operations` is a list of `{id, arity, table}`; the table lists result state indices in lexicographic Cartesian order of argument state indices. Arity is a nonnegative integer. Tables must be total.

`laws` is a list of either:

* `{id, kind: "predicate", atom}`;
* `{id, kind: "equation", variables: k, left: term, right: term}`.

Equation terms are `["x", i]` or `["op", operation_id, term1, ...]`. Every declared subject law must actually hold in the source. An invalid subject is rejected; it is not an optimization obstruction.

### Proof policy

`proof.premises` and `proof.targets` are atom lists. `proof.axioms` is a list of `{id, body: [atoms], head: atom}`. Each implication is enabled for a medium iff it holds at every raw point and every atom evaluation is defined there. A counterexample records the first raw point making the body true and head false (or an undefined evaluation). Premises are the only unlabelled proof leaves. Every use of an enabled ambient implication contributes its axiom identifier. Empty-body implications are permitted. All inclusion-minimal derivation supports are required, with a DAG for each. Supports describe this finite Horn proof policy, not unrestricted semantic entailment or arbitrary geometric proofs. At least one legal point must satisfy all premises; this nonvacuity condition is checked separately.

### Readers

`reader.switch_cost` is a nonnegative rational default charge between distinct query views, with zero on the diagonal. Optional `reader.switches` is a list of `{from, to, cost}` overrides. The context `"@start"` is reserved and initial. All-pairs shortest switching costs are used before queries, so invisible context changes are allowed. A query has `{id, exprs: [expressions], cost, view, source}`. Cost is nonnegative; zero is allowed. `source` is `"raw"` or `"display"`. A query returns the tuple of its evaluated expressions in one charged action. Queries assigned to a named view must be measurable through that view on legal points; `"@global"` is always available and denotes the full raw point.

The adaptive task is to identify `subject.task[decode(q)]` on **all legal points**, not just canonical embeddings. The exact Bellman value is

`D(U,v) = min_query(cost(query) + switch_distance(v,query.view) + max_answer D(answer_fibre,query.view))`,

with zero for task-constant `U` and infinity if no informative query can solve it. Enumerate every nonempty legal-point subset and every context. Query results are static and deterministic. Repeated uninformative queries cannot improve this value after shortest switching costs have been closed. A witness tree proves the upper bound; the complete Bellman table and all query alternatives establish the lower bound. Optional `reader.coupling_cost` is a nonnegative rational, default zero, added once to the root value to obtain `C_P`, including for a constant task. Bellman entries themselves exclude this initial fee.

Optional `reader.modalities` is a list of `{id, task, queries}`. `task` has one label per source state; `queries` is a list of query identifiers. The test is exact kernel inclusion for the combined answers of those queries, both on original source instances through their canonical images and on all legal points through decoding. The first test prevents a task quotient from silently erasing a secondary task. A missing or locally unavailable query fails the modality.

### Interaction contract

`interaction.initial` lists source indices; defaults to all source indices. For each medium, first take the union of their declared quotient classes. Every legal point decoding to a source index in that union is initial. Thus choosing a different representative decoder cannot erase an intended initial instance. Initial premise truth is required for compiling the requested proof.

`interaction.invariants` lists atoms that must remain true from every initial state. Proof premises and targets are automatically included in the proof-execution invariant check. This is deliberately different from static validity of an implication.

`interaction.gestures` and `interaction.coupled_gestures` are lists of `{id, steps: [vector_expressions], visible: [step_indices]}`. Each step evaluates in the preceding raw point. At transaction end apply the selected retraction. The repaired endpoint is always visible. Steps whose indices appear in `visible` are also visible, before repair. An empty `steps` list is identity. A transaction must stay in the raw grid and end legally. A failed transaction reports status `error`, retains any already emitted visible prefixes, and rolls back to its legal starting state; that rollback state is appended to both the path and visible output. Every visible point must be legal, and all protected invariant atoms must hold at every visible point reachable from an initial state. Ordinary and coupled transactions use the same selected global retraction. Multiple view retractions cannot choose different legal targets.

`interaction.authorized` is `"state"` (default), `"task"`, or a list of source atom identifiers. This defines the authorized semantic signature `K` of a legal point through decoding. No accidental observable information means equal `K` implies identical observations for every ordinary/coupled command trace, checked by finite deterministic trace equivalence. A shortest distinguishing command word is a counterexample. This condition does not require injectivity of observation.

`interaction.viewport` has `bins` (positive integer, the same per axis), `observe` (Boolean), and `require_task_separation` (Boolean). The viewport is `[0,1]^d`. For `0 <= y < 1`, its cell is `floor(bins*y)`; `y=1` belongs to the last cell. Out-of-range coordinates are invalid, not silently clamped. A display point has margin equal to its minimum signed distance to the outer boundary and its distance to every internal bin boundary. Candidate margin is the minimum over legal points and coordinates. Thus out-of-range margin is negative; a point on any boundary has margin zero. Viewport separation compares all legal pairs with different main task labels.

### Requirements

`requirements.law_tiers` maps law IDs to a minimum accepted tier in `A > L > E > U`. `requirements.table_free` is Boolean. `requirements.proof` is Boolean (normally true). Optional `max_support`, `max_read_cost`, `min_margin`, `min_epistemic` (four integers) supply bounds. `requirements.interaction` is Boolean (normally true). Individual modality conditions are hard requirements. Requirement identifiers in certificates are deterministic: `realization`, `law:<id>`, `table_free`, `proof:<target>`, `read_cost`, `modality:<id>`, `interaction`, `margin`, `epistemic:<level>`, when applicable.

`read_cost` is always emitted: the primary task must have finite `C_P`; `max_read_cost`, when supplied, adds an upper bound. An interface with an unreadable primary task cannot be reported as jointly feasible merely because no numeric budget was supplied.

### Media and construction choices

Each member of `media` has:

* `id`, `axes`: a nonempty list of nonempty rational coordinate lists, each with distinct entries. Each axis is sorted numerically before the lexicographic Cartesian grid is indexed;
* `raw`: Boolean expression filtering the lexicographic Cartesian grid;
* `legal`: Boolean expression filtering raw points;
* `decode`: a vector expression; on every legal point it must equal a declared source value vector;
* `quotient`: a list of class labels for source states, defaulting to distinct source indices;
* `embedding_choices`: one nonempty list of construction expressions per ambient coordinate; the engine enumerates their Cartesian product;
* `operations`: map from source operation ID to native vector expression in `arg` variables;
* `atoms`: map from every source atom ID to an expression on raw coordinates;
* `queries`: base reader queries;
* `charts`: a nonempty list of `{id, matrix, offset}` rational affine **display** maps, with square matrices of the ambient dimension; singular maps are allowed and audited;
* `retractions`: a nonempty list of `{id, exprs}` or `{id, table}`. A table lists one raw-point index per raw point and is an external evaluator. Expressions may be defined in the expression language without native admission; that makes them external. A retraction is valid iff every raw point maps to a legal point and every legal point is fixed;
* `views`: a list of `{id, base: [expressions], visible, enrichments: [{id, extra: [expressions], queries: [queries]}]}`. At least one enrichment alternative is required, and an empty extra list is allowed. The chosen view is the concatenation of `base` and `extra`. It must admit one deterministic local retraction: `pi R` must be constant on every `pi` fibre of the raw set. The induced map is synthesized and checked; it fixes the legal view image automatically. The enriched coordinates affect reading only through explicitly supplied queries;
* `cues`: a list of `{id, atom, variants: [{id, expr}]}`. The chosen visible cue must imply its semantic atom at every legal point. Nuisance invariance of complete observations is checked separately.

The selected affine chart changes only display coordinates. It does not silently transport the ambient operations, raw domain or atom meanings. A true ambient coordinate change or quotient is a separate medium with an explicit semantic map below.

Realization requires a nonempty raw and legal set; all legal decoders defined; all source images legal; source images equal iff their quotient classes agree; decoder of an image lies in the same class; tasks and source atoms constant on each quotient class; every subject operation respects the quotient; every native operation is total and closed on the raw set and realizes the source operation on source images. All atom interpretations on legal points agree with the decoded source atom truth. Every chosen construction expression is admitted by the construction grammar. Native operations, raw/legal predicates, decoders and atom interpretations must be admitted by their documented grammars; failure is recorded, not relabelled a geometry theorem.

Law tier is computed, never supplied: `A` means the raw predicate/equation holds under the admitted native interface. `L` means `A` fails but a valid native retraction enforces the law on legal points, with equation operations normalized as `R(op(...))`. `E` means only a valid external retraction provides that enforcement. `U` means no such enforcement. Predicate laws quantify over points; equations quantify over all argument tuples. `table_free` means both construction/native interface admission and the selected retraction's native admission; input reference tables do not count as native implementations.

Raw operations `op` and normalized legal operations `R(op(...))` are different interpretations. Their law checks are reported separately. In particular, `A` is independent of the selected retraction. A further interactive obligation `normalized_laws` checks every declared law under the normalized legal operations. Raw coordinatewise maximum can be associative while an arbitrary retraction of its result destroys associativity; this does not erase the raw ambient theorem. The distinction is part of the preservation ledger.

### Cross-medium maps

`transforms` is a list of `{id, from, to, exprs}` mapping raw coordinates of a named source medium into a target medium. These permit explicit quotient compressions, embedding lifts and changes of ambient interpretation. The ledger checks totality, legality, embedding, task, operation and atom transport equations. A failed proposed map is retained with its counterexample. For the same medium, choices differing in exactly one of embedding, chart, retraction, a view enrichment or a cue variant create a proposed identity-map transform automatically. All directed alternatives are checked. Cross-medium maps are checked for every pair of generated choices for their source and target media.

## 4. Semantic output

The engine returns JSON with `version`, `name`, `candidates`, `greedy`, `joint`, and `ledger`.

Candidate identifiers are consecutive integers in input-order Cartesian enumeration. A candidate records its exact choice indices, realized raw/legal points and canonical source images, carrier validity and witnesses, law tiers, table-freeness, proof support antichains and DAGs, exact reader cost/Bellman certificate/tree, interaction defect witnesses, four epistemic partitions, grid margin, and every hard requirement's truth value. No candidate may be silently discarded because it loses an objective.

The four epistemic partitions are computed on canonical source images. `E0` compares current visible views/cues/optional viewport. `E1` compares `(E0, set of all reachable visible observations)` under successful ordinary transactions, forgetting labels and order. `E2` is equality of all labelled ordinary observation traces, including visible intermediate steps and failure statuses. `E3` also permits coupled transactions. Finite partition refinement decides `E2`/`E3`. Counts accompany partitions; refinement, not merely count, is used in Pareto comparison.

`interactive_defects` counts failed obligation categories, not the number of violating pairs. The report retains a concrete point, pair, transaction trace or distinguishing command word for each failed category. Static proof supports and interactive proof-invariant preservation are separate fields.

Greedy staging is a specified lexicographic baseline, with **all ties retained**: Stage 1 minimizes `(dimension, -number_of_A_laws, base-query C_P)` before enrichment; Stage 2 minimizes `(-number_of_proved_targets, sum_of_minimum_support_sizes, sum_of_minimum_proof_depths)` within the retained choices; Stage 3 minimizes `(defect_count, -E3_class_count, -grid_margin)`. Infinite values compare above finite values. The report identifies every retained choice at every stage and whether a final choice satisfies every hard requirement.

Joint synthesis computes every strict pairwise dominance relation, the full frontier among valid realizations, and the feasible frontier. Directions: smaller dimension; larger **set** of A-laws; larger set of proved targets; smaller per-target minimum support cardinality and proof depth; smaller exact C_P; fewer defect categories; finer E0/E1/E2/E3 source partitions; larger grid margin. At least one strict improvement is required. These are componentwise comparisons, with no weighted sum.

When no joint choice is feasible, enumerate every inclusion-minimal unsatisfiable set of hard requirements over the complete finite choice set. Each core includes a covering failure for every choice and, for each deleted requirement, a choice satisfying the remaining core. Empty valid-realization universes receive an explicit empty-universe certificate; they are not called a three-stage conflict. Local feasibility is reported separately for the carrier, proof and interaction requirement groups.

Every ledger entry states source and target choices; the proposed raw-state map; each commuting condition with a counterexample on failure; equality/loss/gain of each law tier, proof support family, exact cost, table-freeness and interactive obligation. Equality of cost is calculated from Bellman optima and is never inferred from equality of observation kernels. For supports, both newly available and lost inclusion-minimal supports are recorded. This is an exact audit of the declared pair; a failed map is not certified as a semantic morphism.

Concrete report field names are as follows. Each candidate has `id`, `medium`, `choice`, `dimension`, `raw`, `legal`, `images`, `decode`, `carrier.valid`, `carrier.checks`, `law_tiers`, `law_checks`, `table_free`, `proof`, `reader`, `base_reader`, `modalities`, `interaction`, `requirements`, and `feasible`. `proof.targets[target]` has `supports`, `min_size`, `min_depth`, `derivations`, and `depth_derivation`; a minimum-depth derivation may use a nonminimal support and is checked separately. Every listed DAG node must contribute to its output. The proof record also reports enabled axioms and nonvacuity. `reader` has `cost`, `table`, and `tree`. `interaction` has `checks`, `defects`, `defect_count`, `partitions`, `class_counts`, and `grid_margin`. `law_checks[law].legal` records normalized legal law truth, separately from `.raw`.

`greedy.stage1`, `.stage2`, and `.stage3` list all retained candidate IDs. `greedy.feasible` lists the feasible final IDs. `joint` has `dominance` (pairs `[better,worse]`), `frontier`, `feasible`, `feasible_frontier`, `local_feasibility` (satisfying valid IDs per stage), `cores`, and `separation`. Each core has `requirements`, `cover` (records `{candidate,fails}`), and `deletions` (records `{removed,candidate}`). Each ledger entry has `from`, `to`, `kind`, `transform`, `map`, `checks`, `morphism`, `law_tiers`, `proof_supports`, `read_cost`, `table_free`, and `interactive`. `morphism` asserts exactly eight carrier/transition conditions: raw totality, legality, embedding, task, operation, atom, retraction, and gesture commutation. It does not assert observation isomorphism or weighted-query equivalence. Losses of minimal supports distinguish a changed minimal family from loss of derivability under the old support: a newly smaller sufficient subset can remove an old minimal member.

Run the standalone programs on the specifications in `probes/` to generate and check complete reports. Both evaluators are independent; the checker imports neither engine nor probe-generation code. It checks the complete finite alternative set, the semantic values, proof witnesses, Bellman lower bounds, transformation witnesses, every dominance verdict and every core, not just a selected optimum.

## 5. Bounds and honesty

The format is finite. Exponential enumeration of read-state subsets, proof supports and conflict cores is intentional. A configured resource limit must raise an explicit resource-limit exception; it must not return an infeasibility certificate. Continuous affine optimization, arbitrary programs, unbounded proof languages, arbitrary-dimensional carrier discovery and empirical human perception are outside executable completeness. `PROOFS.md` gives the general semantic criteria and the complexity/undecidability boundaries.
