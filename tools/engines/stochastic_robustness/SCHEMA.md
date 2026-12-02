# Stochastic and robust audits

Version **1**. The package needs Python 3.10 or newer and only its standard library. Keep `engine.py` and `geometry.py` in the same directory. `checker.py` has no dependency on either producer. The JSON files in `probes/` are complete executable inputs.

```bash
python test_suite.py
python engine.py probes/01_lumpability_repair.json -o result.json
python checker.py probes/01_lumpability_repair.json result.json
```

The engine returns exit status 0 on success and 2 for a rejected input or arithmetic error. The checker prints an `accepted` Boolean and an `errors` array, and returns 0 on acceptance, 1 on rejection, or 2 for incorrect CLI usage. Its Python API is `verify(specification, report)`, returning an empty list exactly when the report passes its mathematical checks. The producer API is `audit(specification)`.

## 1. Numbers, labels, and root record

A rational input is a JSON integer other than a Boolean, an integer string, or a string `a/b` with signed integer numerator and nonzero signed integer denominator. Examples: `0`, `"-2"`, `"1/3"`, and `"1/-2"`. Decimal/scientific strings and JSON floating-point numbers are rejected. Output rational numbers are canonical `Fraction` strings such as `"0"` and `"2/3"`. Counts, indices, and dimensions remain JSON integers. Probability matrices must have nonnegative entries and each row must sum to **exactly** one. There is no numerical tolerance.

Every state, action, observation label, view name, task name, and law name is data. No mathematical procedure branches on a domain or probe name. State and matrix order is significant; names may be renamed bijectively. Partitions denote equivalence classes, so their block order has no mathematical meaning. Unknown fields and duplicate JSON keys are rejected. Empty lists are permitted only where specified.

The root record has required integer `version: 1`, at least one of the following mathematical sections, and optional string `name` and `description` metadata:

| Key | Type | Meaning |
|---|---|---|
| `system` | Record | Finite Markov or relational dynamics, views, tasks, and repair requests. |
| `geometry` | Record | Exact truth-labelled finite box unions and a visual cue. |
| `law_catalogs` | Array of records | Finite families of probability distributions, summaries, and laws. An empty array is allowed. |

Sections may be supplied jointly. Their conjunction is audited; no hidden identification between system state names and geometric records is inferred. In particular, a geometric truth label is part of the supplied semantic specification, not a proposition recovered from an arbitrary program.

The report root has `version: 1` and exactly the mathematical sections present in the input. Metadata is not echoed.

## 2. Finite dynamics

### 2.1 System input

Required fields:

| Field | Type | Meaning |
|---|---|---|
| `kind` | `"markov"` or `"relation"` | One interpretation for all transitions. |
| `states` | Nonempty array of distinct strings | The state order, of length `n`. |
| `observations` | Array of `n` strings | Deterministic base observation at each state. |
| `transitions` | Record from action names to rows | May be empty when no action is requested. |
| `base_actions` | Array of distinct known action names | Base history protocol. May be empty. |

In Markov mode each transition is an `n` by `n` rational row-stochastic matrix. In relation mode each transition has `n` rows, and each row lists distinct destination state names. A relation row may be empty: that action has no continuation from that state. A zero stochastic row is invalid.

Optional fields:

| Field | Default | Meaning |
|---|---|---|
| `coupled_actions` | `[]` | Additional distinct action names. The E3 alphabet is the union with `base_actions`. |
| `coupled_observations` | Absent | Array of `n` strings. If supplied, E3 observes the ordered pair of the base and coupled labels. |
| `views` | `{}` | Each value is an array of `n` strings defining a deterministic quotient view. |
| `tasks` | Absent | Each value is an array of `n` strings giving a task value. A Boolean task can use labels `"true"` and `"false"`. |
| `repair_requests` | `[]` | Markov kernel repair requests described below. Must be empty in relation mode. |
| `channel_requests` | `[]` | Markov observation-channel descent requests. Must be empty in relation mode. |

Every transition is audited against every deterministic view, whether or not it is in the epistemic action alphabet. The simultaneous refinement for a view uses every declared transition. `observations` is not silently added to a view: supply the common-refinement labels yourself when both must be preserved.

### 2.2 The epistemic protocols

Both support and distributional reports use the following E0 and E1 definitions:

- **E0:** the initial observation.
- **E1:** the initial observation and the unordered set of observations reachable by zero or more base actions.

E1 deliberately records neither chronology nor probabilities. There is no implicit exploration or stopping distribution.

**E2** compares all finite action/observation histories over the base actions and base observation. **E3** uses the enlarged action alphabet and enlarged observation. Support mode asks whether a history has at least one state path. Distributional mode records the exact sum of the probabilities of all such paths. Distributional reports are absent in relation mode. Deterministic actions are recovered as Dirac rows or singleton relations.

A word has `k` action strings and `k+1` observation strings, including time zero. When coupled observations are supplied, each E3 observation string is the compact JSON encoding of `[base_label,coupled_label]`, with no spaces and Unicode characters retained. For example, the pair `("left","open")` is recorded as the string `"[\"left\",\"open\"]"`.

The history schema uses deterministic observation labels. Stochastic views are supported separately by the channel descent requests in Section 3.4; stochastic-emission history inputs require the explicit state-expansion reduction proved in PROOFS.md and are not silently interpreted as deterministic labels.

Exact probability observation is an oracle-level protocol. It does not claim finite-sample statistical certainty from physical repeated trials.

### 2.3 Deterministic-view report

`system.views[view]` has:

| Key | Meaning |
|---|---|
| `base_partition` | Fibres of the supplied view as state-name lists. |
| `transitions` | One audit per declared transition. |
| `simultaneous_refinement` | Unique coarsest partition refining the base view that is stable for every transition. |
| `simultaneous_steps` | Initial partition and every strict simultaneous refinement round. The final partition is not repeated. |

Each transition audit has:

| Key | Meaning |
|---|---|
| `commutes` | Whether the transition descends through the original view. |
| `counterexample` | Null if it descends; otherwise a source pair in one original fibre, a target fibre, and unequal block masses or reachability Booleans. |
| `refinement` | Unique coarsest stable refinement for this transition alone. |
| `refinement_steps` | Initial partition and each strict refinement round. |
| `quotient` | Descended transition on the **refined** partition, in its listed block order. |

A counterexample has `states` (two source names), `target_block` (all state names in one original fibre), `left`, and `right`. The last two are rational strings in Markov mode and Booleans in relation mode. A Markov quotient is a rational row-stochastic matrix. A relational quotient is an array of arrays of integer destination-block indices.

When `commutes` is true, the refinement is the base partition and this quotient is also the original-view quotient. A refinement certifies branching commutation, not trace equivalence; those are reported separately.

### 2.4 Epistemic and task reports

`system.epistemic` has `possibilistic` and `distributional`; the latter is null for relational input. Each nonnull value has exactly `E0`, `E1`, `E2`, `E3`.

Every level has a `partition`. E1 additionally has `features`, one record for each state with `state`, `initial`, and the distinct `reachable` labels. E2 and E3 have `separators`: exactly one per unordered state pair in different blocks, oriented in original state-index order. A separator has `states`, `actions`, `observations`, `left`, and `right`. These are actual word probabilities or actual support Booleans, and `left != right`.

Distributional E2/E3 additionally provide a `basis` of trace columns. Each record has `actions`, `observations`, and `values`, the probability of that word from every input state. The columns are linearly independent, span every initial-observation indicator, and their span is invariant under every prepending operator `D_observation K_action`. These checks certify completeness for all finite words. The checker also independently computes pairwise equivalence using a row-space algorithm.

If `tasks` was supplied, `system.task_decidability[protocol][level][task]` is true exactly when the task is constant on every reported equivalence class. This is identifiability from the full declared protocol, not a bound on samples, gestures, or reset-free adaptive identification.

## 3. Exact linear kernel repair

### 3.1 Request

A `repair_requests` entry requires known `transition` and `view` names. Optional fields are:

| Field | Meaning |
|---|---|
| `laws` | Array of linear constraints. Each has `coefficients` of length `n*n`, `sense` equal to `"eq"`, `"le"`, or `"ge"`, and rational `rhs`. Optional `name` is metadata. Flatten the kernel in source-row, destination-column order. |
| `stationary` | Nonnegative rational vector of length `n`, summing to one. The replacement must preserve this fixed distribution. |
| `preserve_support` | Boolean, default false. True forbids introducing any transition absent from the original support; it does not force originally positive entries to remain positive. |
| `retract_to` | Array of distinct known state names. Every destination must be in this set, and each listed source state must be fixed by its Dirac row. An empty set gives an infeasible request. |

The replacement must be row stochastic and exactly lumpable through the requested original view. The objective is the total entrywise L1 change from the original kernel. This is twice total variation for a single row; the objective here sums that entrywise L1 cost over all rows.

These constraints cover fixed marginals, fixed-distribution stationarity, conservation equations, support restrictions, and legal-state retractions. General nonlinear laws, variable-marginal independence, and jointly variable Bayes products are not accepted as linear constraints.

### 3.2 Report and Pareto scope

Each report preserves request order and has `transition`, `view`, `status`, `lp`, `certificate`, `kernel`, `l1`, `candidates`, and `pareto_ids`.

`status` is `"optimal"` or `"infeasible"`. On feasibility, `kernel` is the repaired matrix and `l1` its certified minimum. Otherwise both are null. `lp` is the explicit exact program, and `certificate` is the independently checked primal/dual or Farkas certificate described below.

The candidates are:

- `enrich`: retain the original kernel and use its least stable refinement for this transition;
- `kernel`: retain the original view and use the optimal repaired kernel, when feasible.

Each has `id`, integer `extra_blocks`, rational `l1`, and Boolean `law_feasible`. Enrichment is not feasible if the unchanged kernel violates the extra requested laws, stationarity, or retraction constraints. The frontier minimizes `(extra_blocks, l1)` among feasible candidates. Equal cost pairs are both retained. It is a frontier of these two specified alternatives, not all combinations of partial view refinement and partial kernel changes.

### 3.3 Canonical LP and certificates

The LP record has arrays `A`, `b`, `E`, `f`, `c` and means

\[
\min c^T x\quad\text{subject to }Ax\le b,\ Ex=f,\ x\ge0.
\]

For kernel repair there are `2*n*n` variables: row-major replacement entries first, then row-major absolute-deviation upper bounds. Both groups are bounded above by one.

Inequality order:

1. Upper bounds `x_i <= 1` in variable order.
2. For each kernel entry in row-major order, `K_ij-u_ij <= original_ij`, then `-K_ij-u_ij <= -original_ij`.
3. Supplied `le`/`ge` laws in supplied order, negating a `ge` law.

Equality order:

1. Row sums in source-state order.
2. View blocks in first-state order; within each, every nonfirst source; then every target block: equality of its mass with the first source's mass.
3. Supplied equality laws in supplied order.
4. Stationarity equations in destination-column order, if supplied.
5. Support-zero equations in row-major order, if requested.
6. Retraction support equations for forbidden destination entries in row-major order; then Dirac fixing equations in the **supplied `retract_to` list order**, followed by destination-column order.

The objective is zero on kernel entries and one on deviation bounds. Redundant equalities are permitted.

An optimal certificate has `status: "optimal"`, primal vector `x`, rational `value`, nonnegative inequality multipliers `lambda`, and unrestricted equality multipliers `eta`. The checker verifies primal feasibility and

\[
c+A^T\lambda+E^T\eta\ge0,
\qquad \mathrm{value}=c^Tx=-b^T\lambda-f^T\eta.
\]

An infeasibility certificate has `status: "infeasible"`, `lambda`, and `eta`; the checker verifies

\[
\lambda\ge0,\quad A^T\lambda+E^T\eta\ge0,
\quad b^T\lambda+f^T\eta<0.
\]

The checker reconstructs all constraints from the input before checking these identities. A report cannot change a constraint by merely printing a different matrix. All report-generating programs are bounded. The internal `solve_lp` utility can also return a feasible point and improving recession ray for an unbounded general LP; that utility outcome is tested separately and is outside the report schema.

### 3.4 Stochastic view channels

A `channel_requests` entry requires `transition` and `channel`, an `n` by `k` row-stochastic matrix with `k > 0`. The unknown is a `k` by `k` stochastic quotient `r`, and the exact equation is `R V = V r`.

The report has `transition`, the input `channel`, `status`, `lp`, `certificate`, and `quotient` (null if infeasible). Its LP uses row-major `r` entries, upper bounds one, row-sum equalities, then commutation equations in source-state and channel-column order. The objective is zero. No deterministic fibre or unique least-enrichment theorem is asserted for general stochastic channels.

## 4. Finite distribution and law catalogs

Each catalog requires string `name`, a nonempty array `distributions` of equally sized nonempty rational probability vectors, an array `summary` of rational row functionals of that same dimension, and an array `laws`. An empty summary makes every distribution have the same summary. A law has unique string `name`, `coefficients`, `sense`, and `rhs` as above.

Optional `local_repairs` and `external_repairs` map law names to row-stochastic matrices on catalog indices. Each proposed repair must reach only catalog entries satisfying that law and must fix every legal entry by a Dirac row. Invalid proposals are rejected. The matrices may use full catalog indices even when the law is not decidable from the summary.

The output has:

| Field | Meaning |
|---|---|
| `name` | Input catalog name. |
| `summaries` | Exact vectors of summary values for every distribution. |
| `summary_partition` | Equality classes of summaries, using integer catalog indices. |
| `laws` | One law audit in supplied order. |
| `tier_scope` | Exactly `"finite_catalog_declared_protocols"`. |
| `locality_verified` | Exactly false. |

Each law audit has `name`, exact functional `values`, Boolean `truth`, `ambient`, `descends`, `witness`, and `tier`. Ambient means all **listed** distributions satisfy the law. Descent means truth is constant on summary fibres. A failure witness has two `indices`, their common `summary`, and their opposite `truth` values.

Tier is A when ambient; otherwise L when a valid caller-declared local repair is supplied; otherwise E when a valid external repair is supplied; otherwise U. These classifications are relative to the finite catalog and supplied protocols. **The catalog does not verify syntactic locality or absence of lookup tables.** In particular, a matrix named `local_repairs` does not itself prove a table-free geometric construction. The general A/L/E/U theory and the independently proved native simplex, area-partition, and coupling constructions are in `PROOFS.md`. The finite audit does not infer their universal validity from sampled catalog entries.

## 5. Geometry

### 5.1 Truth images and exact boxes

A geometric record has optional fields `metric`, `epsilon`, `positive`, `negative`, `cue`, `viewport`, and `scales`; defaults are `"linf"`, `"0"`, three empty lists, no viewport, and `["1"]`.

| Field | Meaning |
|---|---|
| `metric` | `"linf"` or `"l2_squared"`. The latter is a squared-displacement convention, not a metric. |
| `epsilon` | Nonnegative rational. Radius for `linf`; **squared radius** for `l2_squared`. Positive values meet the assignment; zero is also accepted as a control. |
| `positive` | Finite list of boxes denoting true display points. |
| `negative` | Finite list of boxes denoting false display points. |
| `cue` | Finite list of boxes denoting the visually positive region. |
| `viewport` | Optional box or null. |
| `scales` | Array of positive rationals for candidate uniform affine rescalings. May be empty. |

A box has required equal-length nonempty rational vectors `lo` and `hi`. Optional Boolean vectors `lo_closed` and `hi_closed` default to all true. All boxes must have the same positive dimension. Each coordinate interval must be nonempty. A zero-width coordinate is permitted only when both endpoints are closed. An empty list denotes an empty union; an empty listed box is rejected. If no box is supplied anywhere, the reported dimension is zero.

All display truth images are supplied explicitly. Noninjective display maps are represented by permitting intersections of `positive` and `negative`; these are reported as semantic ambiguity. Quantifiers can range over rational or real coordinates: for this input class every asserted existence has a rational witness, and the yes/no answers agree.

### 5.2 Warrant and witnesses

`geometry.cue_warrant` has:

| Field | Meaning |
|---|---|
| `sound_zero` | No actual cue/negative intersection. |
| `epsilon_safe` | No actual cue/negative pair with displacement at most epsilon. |
| `threshold` | Infimum displacement, endpoint attainment, and endpoint safety. |
| `fragile` | Sound at zero and unsafe at every positive tolerance. |
| `violation` | Null if safe; otherwise an actual rational cue/negative pair within the tolerance. |
| `fragility_certificate` | Null unless fragile; otherwise a rational endpoint-approach sequence certificate. |

A threshold is `{value, attained, endpoint_safe}`. `value` is a rational string or `"infinity"`; `endpoint_safe` is the negation of attainment. For infinity it denotes safety at every finite tolerance, not an infinite-radius observation model. A finite threshold can be an unsafe supremum. If the cue is unsound at zero, the safe-radius set is empty; its zero separation is not a safe maximum.

A violation has `cue_index`, `negative_index`, `cue_point`, `negative_point`, and exact `distance`. A fragility certificate names those two box indices and gives a common closure `limit`, member `cue_anchor` and `negative_anchor`, their `anchor_distance`, integer `power` (1 or 2), `sequence` equal to `"limit+(anchor-limit)/(n+1)"`, and `n_min: 1`. Its displacement is exactly `anchor_distance/(n+1)^power`, proving failure at arbitrarily small positive tolerances.

`semantic_ambiguity` is null or a positive box index, a negative box index, and an actual point belonging to both.

### 5.3 Total binary discrimination

`binary_decoder` has `possible`, `separation`, `radius_factor`, `obstruction`, and `any_layout_viewport_obstruction`. The separation is between the true and false images. The factor is 2 for the infinity norm and 4 for squared Euclidean displacement. A total truthful binary reader exists exactly when no cross-label pair has displacement at most `factor * epsilon`.

A current-layout obstruction records `positive_index`, `negative_index`, source points, their rational midpoint `observation`, `source_distance`, and the two actual noise displacements. Both displacements to the observation must be at most epsilon.

The any-layout obstruction is present only if both meanings are nonempty, a viewport exists, and its diameter bound is at most the scaled tolerance. Its fields are `diameter_bound`, `radius_factor`, `resolution_bound` (the factor times epsilon), and `scope`. This proves impossibility for every placement of both meanings within the viewport. Absence of that sufficient global obstruction is not a claim that every layout is feasible. A one-sided cue can remain safe even when complete binary classification is impossible.

### 5.4 Repair candidates and exact Pareto scope

`repairs` includes `candidates`, `pareto_ids`, `candidate_scales`, `scale_bound`, `objective_directions`, `family_scope`, `coverage_definition`, `complexity_definition`, `erosion_supported`, and `erosion_note`.

The transformation family is `x -> scale*x + translation`, with positive uniform rational scale. Besides the identity, the producer considers each supplied scale with the source envelope centered in the viewport when one exists. It adds the exact maximum feasible scale when attained. When only a finite positive scale supremum exists, it adds half that supremum as an explicit feasible candidate. A scale-zero supremum means no positive scale fits. No viewport or a point-only source gives no finite scale bound. The full input display, including the original cue, must fit before erosion.

For each transformation, the producer considers the original cue, exact negative-aware erosion in infinity-norm mode, the uncertainty channel, and the total binary reader. In squared-Euclidean mode no finite-box erosion is claimed, because round neighborhoods are not generally finite unions of axis boxes.

Every candidate has:

| Field | Meaning |
|---|---|
| `id`, `kind` | Identifier and one of `cue`, `erosion`, `uncertainty_band`, `binary_total`. |
| `transform` | Exact `scale` and translation vector. |
| `viewport_feasible`, `safe`, `feasible` | Exact admissibility; feasible means both preceding flags. |
| `region` | Explicit finite box union for cues, otherwise null. |
| `margin` | Exact cue/negative threshold for a cue, otherwise null. |
| `rule` | Declared semantic evaluation rule. |
| `certified_records` | Lists of original positive/negative record indices certified at every nominal point. |
| `complexity_breakdown` | Counts of region tests, visual labels, and affine parameters. |
| `objectives` | `information_coverage` and `complexity`. |

Negative-aware erosion is exactly the original cue minus the closed-ball neighborhood of the false image. Endpoint inclusion is preserved. It is the largest safe subset of that cue for the supplied false image.

At an observation `y`, the uncertainty rule reports every compatible meaning: true if a true display point is within tolerance; false if a false point is within tolerance. The three reachable values are `{true}`, `{false}`, and `{true,false}`, styled as **certain true**, **certain false**, and **uncertain**. An empty compatible set means an unreachable observation and is outside this three-style domain. The rule is supplied symbolically with exact box-distance semantics; no human perception claim is inferred.

Coverage counts entire input records, not area, volume, or the number of rational points. Duplicate records count separately, so changing the record decomposition can change this score. Coverage concerns nominal points; uncertain outputs under a perturbation remain truthful and are not promised to be singleton outputs. Complexity adds region-test count, visual-label count, and `d+1` parameters for a nonidentity affine transform. The frontier maximizes coverage and minimizes complexity **only among the listed feasible candidates**.

`scale_bound` gives the exact rational supremum or infinity, `attained`, the source `envelope`, `limiting_axes`, `family_empty`, `translation_at_bound`, and a reason. It certifies the uniform-scale bound for every scale in that transformation family; it does not certify arbitrary rotations, shears, or nonlinear rearrangements.

## 6. Complete scope and exclusions

The finite dynamics procedures decide all instances of this schema; support languages are explored to a finite fixed point, never truncated at a guessed word length. Probability trace equality is decided by exact finite-dimensional span closure. Linear optimization is exact, including infeasibility. Geometry handles continuous finite unions of rational boxes with open faces; it is not a finite-point sampling heuristic.

Excluded representations include arbitrary program predicates, continuous-state reachability or general symbolic stochastic processes, statistical sampling estimates, mixed nondeterministic/probabilistic scheduler semantics, nonlinear optimization, arbitrary affine layout synthesis, and full geometric grammar discovery. The request's unrestricted rational-threshold and universal three-versus-two-symbol claims are refuted and replaced by exact theorems in `PROOFS.md`; they are not silently assumed by the code.
