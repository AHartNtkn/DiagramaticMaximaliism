# Q103 — Exact input and output schemas

The public command is `python engine.py INPUT.json [OUTPUT.json]`; verify a result with `python checker.py INPUT.json REPORT.json`. Use `python test_suite.py` to run every test and `python run_probes.py` to generate and check every supplied example.

There are three explicit contracts: `q103.finite/1` for joint finite synthesis, `q103.pl/1` for full-continuum verification and finite-template synthesis, and `q103.affine/1` for all rational affine coefficients on finite features. Unknown schemas and fields are rejected. No numerical approximation is used. The finite and affine dialects enumerate different parameter spaces and cannot borrow each other's negative certificates without the stated reduction.

The complete specifications follow. The source documents are kept alongside this consolidated file for convenient focused reading.

# Exact finite interactive synthesis

Run `python engine.py INPUT.json REPORT.json` and `python checker.py INPUT.json REPORT.json`. A successful check prints `verified` and exits with status 0. The checker reconstructs every trial in the declared design class, including trials that cannot appear on the frontier. It checks candidate equality, every reported failure, all quality coordinates, all obstruction records and frontier completeness. The two implementations share the input grammar. The checker derives finite-word distinguishability by synchronized search from each pair of states. The producer instead refines partitions. [Grammar](finite_input.py) · [Solver](finite_engine.py) · [Checker](finite_check.py) · [Theorems](PROOFS.md)

## Input

The schema string is `q103.finite/1`. Each field listed below is a JSON record field. Unknown fields, duplicate JSON keys and JSON floating-point numbers are rejected. IDs and labels are nonempty strings. Each array of IDs has distinct entries except the variable and tuple lists of a repair constraint. Names are unique within each declaration list. Rational inputs are strings matching `-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`. The engine reduces them before returning numerical values. Integers used as counts or coordinate indices are JSON integers. Booleans are JSON booleans. [Grammar](finite_input.py)

| Field | Domain and default |
|---|---|
| `schema`, `id` | Required schema string and specification ID. |
| `states`, `legal` | Required ordered, nonempty lists of distinct state IDs. Write them as $M,C$, with $C\subseteq M$. Each list supplies its own order. |
| `task` | Required total map from $C$ to task labels. |
| `observation` | Total map from $C$ to observation labels. Required for a supplied baseline. In blank synthesis, omission selects $O=T$, the coarsest task-complete observation partition. |
| `grid`, `viewport` | Required positive rational step $h$ and two rational bounds `[L,U]` with $L<U$. The viewport is the product $[L,U]^d$ in each displayed dimension. |
| `points` | Optional map from every ambient state to a nonempty rational vector of common dimension. Distinct legal states must have distinct point vectors. Omission or `null` disables the Voronoi coordinate. |
| `geometry` | Optional map from every legal state to a nonempty rational vector of common dimension. A baseline or an affine chart family requires this map. Omission and `null` are equivalent. Its dimension may differ from the dimension of `points`. |
| `laws` | Ordered list of law declarations. Default `[]`. |
| `local_repair` | Optional partial map from $M$ to $M$, with `null` outputs permitted. A valid declared retraction can establish law tier L. Default `null`. |
| `repair_constraints`, `views`, `cues`, `gestures`, `coupled` | Ordered lists of the corresponding declarations below. Each defaults to `[]`. |
| `preserve_repair` | Distinct ambient states whose baseline repair targets earn fidelity credit. A nonempty list requires a baseline. Default `[]`. |
| `baseline` | `null` (default) or a supplied candidate's repair tables as described below. |
| `design` | Search choices as described below. All its fields are optional. |

### Declarations

| List | Fields and semantics |
|---|---|
| `laws` | `id`, `truth` (subset of $M$), optional `required` (default false). The law is the predicate $s\in\text{truth}$. A required law must hold on every legal state. |
| `repair_constraints` | `id`, `sources` (list of ambient states), `allowed` (list of equally wide rows of legal targets), optional `required` (default true). The tuple of repair images of `sources` must occur in `allowed`. Repeated variables, zero-arity relations and an empty relation are permitted. |
| `views` | `id`, `projection` (total map $M\to V$), optional `required` (default true), optional `enrich` (default false). Each view uses its own labels. |
| `cues` | `id`, `meaning` (subset of $C$), optional `test` (baseline positive states, default `[]`), optional `mode` (`replace` by default, also `strengthen` or `exact`), optional `required_true` (subset of $C$, default `[]`), optional `task_pure` (default false). |
| `gestures`, `coupled` | `id` and a total `transition` on $C$, returning an ambient state or `null`. The two alphabets have separate command names. A coupled command here specifies a deterministic state update. |

A baseline is a record with required `repair`, a partial map from $M$ to $M$ admitting `null`, and optional `view_repairs`, a map from declared view IDs to repair tables (default `{}`). A supplied view table has keys from the attained original view labels, may omit keys and may return any nonempty label or `null`. This allows the audit to expose bad targets and missing definitions. If an entire view table is omitted, its default fixes all legal view labels and sends every other attained label to the projection of the first legal state. A baseline uses the root observation, cue tests, geometry and both command alphabets. It can lie outside the synthesis choices. Its original labels remain available in its audit. [Baseline construction and audit](finite_engine.py)

### Search choices

| `design` field | Exact choices |
|---|---|
| `repairs` | `all` (default), `fixed`, or an array of total retractions $M\to C$. `all` enumerates all $\lvert C\rvert^{\lvert M\rvert-\lvert C\rvert}$ retractions. `fixed` takes the baseline repair, including its defects. An empty array permits zero repairs. |
| `observations` | `fixed` (default) or `refine`. The latter enumerates every partition refining the supplied observation partition. |
| `gestures` | `fixed`, `repair`, or `complete` (default). The choice applies to both alphabets. |
| `geometry` | `affine` or `task_grid`. The default is `affine` if root geometry is supplied, otherwise `task_grid`. |
| `charts` | In affine mode, a list of chart records or the string `grid_extrema`. The default is the identity chart. An empty list permits zero charts. Supplying this field in task-grid mode is an error. |
| `max_dimension` | Positive integer, default 1. Task-grid mode enumerates dimensions from 1 through this bound. In affine mode output dimension is set by the chart. |
| `require_grid`, `require_observation_task`, `require_cue_task` | Booleans, defaults true, false and false respectively. They make the corresponding grid separation, observation separation or positive-cue task certification a hard requirement. |

For a valid selected retraction $R$ and an original projection $p$, the available view always includes the original partition. Enabling enrichment additionally offers the partition by $(p(s),p(R(s)))$ when distinct. Partition labels in synthesized data are `"0"`, `"1"`, and so on, numbered by first membership in the relevant domain order. A commuting view map, when it exists, is uniquely determined on attained labels by $r(p(s))=p(R(s))$. If it does not exist, the canonical fallback above yields an auditable trial. An invalid fixed repair offers only the original view and uses the fallback. Optional views can therefore remain defective. [Descent and least enrichment](PROOFS.md)

Each generated cue test is an arbitrary union of current observation classes, restricted to the meaning and, in strengthen mode, to the baseline test. Exact mode also requires equality with the meaning. Every required positive state must belong to the test. Task purity requires a nonempty test on which the task is constant. A declaration with no such test generates zero combinations. [Cue existence and discrimination](PROOFS.md)

A command applied at $c$ returns `ok` and moves to a legal target, returns `refuse` and stays at $c$ for `null`, or returns `error` and stays at $c$ for an illegal target. All statuses are visible. Fixed commands retain their original transitions. Repair mode first sends every non-null target through the selected repair, using `null` for a missing image. Complete mode also appends the ordinary command `@target:` followed by each legal state ID, in legal-state order. That command sends every legal state to the named target. A supplied ordinary command with any such reserved ID is rejected in complete mode. [Command evaluation](finite_engine.py)

### Display choices

The quantizer index is $k(x)=\lfloor x/h+1/2\rfloor$, so a midpoint belongs to the higher index even for negative values. The indices attained in the closed viewport run from $k(L)$ to $k(U)$, inclusive. For each index the site is its center $jh$ if the center lies in the viewport. Otherwise it is the midpoint of the closure of the intersection of the viewport with that index cell. A singleton at the upper viewport endpoint is retained. This chooses a point in each actual cell intersection. [Grid definitions and proofs](PROOFS.md)

* In **task-grid** mode, for each allowed dimension $d$, every injection from the distinct task labels to the $d$-tuples of sites gives a placement. All states with the same task receive that task's site.
* In **affine list** mode, each chart has required `matrix` and `offset` fields. For source dimension $p$, the positive number of rows $d$ sets output dimension. Each matrix row has $p$ rational entries and the offset has $d$ rational entries. Displayed values are $Ag(c)+b$. Singular matrices and rectangular matrices are permitted.
* In **grid_extrema** mode, the identity is always offered. Additional charts have positive diagonal linear part. In each nonconstant coordinate choose every increasing pair of distinct viewport sites as images of the source minimum and maximum. These endpoints uniquely determine scale and translation. In each constant coordinate choose any site as the image of the constant, using unit scale. Take the product across coordinates. A chart's displayed geometry on $C$ determines its contribution to candidate identity. This family can derive a rescaling with no user-supplied chart coefficients.

The finite search maximizes the quality coordinates below over the declared choices. General rational affine threshold feasibility on finite point sets has a separate `q103.affine/1` interface. The mathematical characterization of achievable pairs of margins over unrestricted rational affine charts is in [PROOFS.md](PROOFS.md).

## Report

| Field | Value |
|---|---|
| `schema`, `id`, `scope` | `q103.finite.result/1`, the input ID, and `exhaustive declared finite design contract`. |
| `baseline` | `null` or a record with `candidate` and `audit`. |
| `counts` | `generated` counts distinct generated candidates before hard checks, `admissible` counts those passing hard checks, `frontier` counts returned rows. |
| `frontier` | List of records with fields `candidate`, `audit` and `comparison`. Every admissible candidate for which no other admissible candidate strictly improves the product order appears. Distinct candidates with identical quality all qualify if maximal. |
| `obstructions` | List of all applicable records in the obstruction table below. |
| `status` | Computed in this order. Zero admissible gives `infeasible`. No baseline gives `synthesized`. Any admissible strict dominator gives `strict_repair`. A hard-valid baseline then gives `already_pareto`. The remaining case gives `tradeoff_only`. |

A candidate has fields `repair`, `observation`, `views`, `cue_tests`, `geometry`, `gestures` and `coupled`. Each view is a record with `id`, `projection` and its label-to-label `repair`. The cue map sends every cue ID to its positive legal states in legal-list order. Geometry sends every legal state to its displayed rational vector. The command declarations use the same syntax as input. Candidate identity is equality of these records including command and declaration list order.

An audit record has `failures`, `hard_failures` and `quality`. A nonempty `failures` list can accompany an admissible candidate. Pairs within state-pair witnesses keep the original domain's list order. Set-valued coordinates, failure lists and obstruction lists sort by canonical JSON. Frontier rows sort by their candidate's canonical JSON. Canonical JSON here is Python `json.dumps(value,sort_keys=True,separators=(',',':'))`. [Ordering implementation](finite_engine.py)

### Failure records

Every record has its listed `kind` and exactly the additional fields shown. Failed map lookups produce `null` where a target is needed. Indexing of display coordinates starts at zero.

| `kind` | Additional fields | Hard when |
|---|---|---|
| `repair_range`, `repair_fixed` | `state, target` | Always. Check membership of each repair image in $C$, and fixation of every $c\in C$, separately. |
| `law` | `id, state` | The law is required and false there. |
| `constraint` | `id, targets` | Its `required` flag is true. The vector is the joint tuple of actual images. |
| `view_range`, `view_fixed` | `id, value, target` | The view is required. The range must be legal-view values, and every legal-view value must be fixed. |
| `view_commutation` | `id, state, left, right` | The view is required. The two observed values are $p(R(s))$ and $r(p(s))$, respectively. An undefined side fails the equation even when both are undefined. |
| `cue_warrant`, `cue_required` | `id, state` | Always. A positive is outside the meaning or a required positive is missing. |
| `cue_observable` | `id, pair` | Always. Equal observations give unequal cue truths. |
| `cue_mode`, `cue_task_pure` | `id` | Always. The declared mode or purity condition fails. |
| `gesture_illegal` | `alphabet, id, state, target` | Always. Alphabet is `ordinary` or `coupled`. |
| `viewport` | `state, coordinate, value` | Always. The displayed rational lies outside the interval. |
| `grid_collision` | `pair, value` | `require_grid`. The value is the common integer index vector of two different tasks. |
| `observation_collision` | `pair` | `require_observation_task`. The pair has different tasks and equal observation. |
| `cue_task` | `state` | `require_cue_task`. Positives at the state fail to determine its task. |

### Quality and comparison

The legal state IDs remain fixed across comparisons. In the table, sets serialize as arrays with no repeated members. For $E_i$, an ordered pair in a list denotes a distinction between the listed states, including a distinction between states of equal task if their access records differ. `ok`, `refuse` and `error` are visible on each command trace. A trace begins with the initial observation and records command status and resulting observation at each step. [Verification algorithms](finite_check.py)

| Fields | Definition | Preferred order |
|---|---|---|
| `contract_satisfied`, `valid_retraction` | All hard checks pass, or respectively the selected $R:M\to C$ is total and fixes $C$. | true preferred |
| `cue_sound` | All cues meet warrant, observability, mode, required-positive and purity requirements. | true preferred |
| `viewport_ok`, `grid_adequate`, `observation_adequate` | Every displayed coordinate is in bounds, every unequal-task pair has different grid indices, or every unequal-task pair has different observations, respectively. | true preferred |
| `laws_A`, `laws_AL`, `laws_ALE` | IDs with tiers in $\{A\},\{A,L\},\{A,L,E\}$. In order, assign A when truth covers $M$, L when truth covers $C$ and `local_repair` is a retraction, E when truth covers $C$ and the selected $R$ is a retraction, U otherwise. | superset |
| `constraints`, `commuting_views` | IDs of satisfied relations and IDs of view repairs satisfying range, fixation and commutation. | superset |
| `E0`, `E1` | E0 separates unequal initial observations. E1 separates unequal pairs of (initial observation, set of observations reachable by zero or more ordinary commands). | superset |
| `E2`, `E3` | Some finite word yields unequal visible traces from the states. E2 uses ordinary commands. E3 uses arbitrary words mixing both alphabets. | superset |
| `capabilities` | Triples `[alphabet,commandID,state]` where the command returns `ok`. | superset |
| `cue_evidence`, `unwarranted` | Pairs `[cueID,state]` with positive cue truth and, respectively, true or false meaning. | evidence superset, unwarranted subset |
| `cue_certified` | States $s$ for which every legal state passing every cue positive at $s$ has task $T(s)$. With no positives the satisfying set is $C$. This is certification by the cue catalogue. Observability is audited independently. | superset |
| `repair_fidelity` | States in `preserve_repair` for which the baseline target is legal and the selected repair retains it. | superset |
| `view_size`, `observation_size`, `dimension` | Sum of attained view cardinalities, attained observation cardinality, displayed coordinate count. | smaller |
| `grid_margin` | Minimum of $h/2-\lvert x-hk(x)\rvert$ over all displayed coordinates of legal states. | larger |
| `task_radius` | Half the minimum $L^\infty$ separation of displayed unequal-task pairs. An empty minimum is `"inf"`. | larger |
| `voronoi_margin` | Present only when `points` is supplied. For valid $R$, the minimum over $s\in M$ and $z\in C\setminus\{R(s)\}$ of $(\Vert p_s-p_z\Vert _2^2-\Vert p_s-p_{R(s)}\Vert _2^2)/(2\Vert p_z-p_{R(s)}\Vert _1)$, where $p_s$ denotes `points[s]`. An empty minimum is `"inf"`. Invalid $R$ yields `null`. | larger, with `null` comparable only to `null` |

Law tiers here measure the specified finite truth sets and the declared retractions. A syntactic presentation that removes a relation or rule requires a separate representation and proof. The access sets measure state distinctions on this finite deterministic machine under the stated interfaces. A particular machine can have equal adjacent access sets. [Law and access scope](PROOFS.md)

Without a baseline, `comparison` is `null`. Otherwise it has `coordinates`, a map from every quality key to `better`, `worse`, `equal` or `incomparable`, and `relation`, the product-order verdict. The third field, `changes`, maps each objective to a record with `before`, `after` and `improvement`. A set improvement has `gained` and `lost` arrays in the preferred order, so eliminating an unwarranted pair counts as a gain. A scalar improvement is the signed exact rational difference, oriented so a reduction in a resource is positive. Boolean values contribute 0 or 1. Equal infinite or null values give `"0"`. A change involving a single infinity gives `"inf"` or `"-inf"`. A change involving a single null gives `null`. The direction is after relative to before. All coordinates equal gives `equivalent`. All weakly better with one strictly better gives `dominates`, with the dual giving `dominated`. All other cases give `incomparable`. The Pareto frontier uses this same product order restricted to admissible candidates. [Pareto calculation](finite_engine.py)

### Obstruction records and their quantifiers

| `kind` | Other fields | Certified statement |
|---|---|---|
| `fixed_repair_fiber` | `view, pair, projected, repaired` | For a valid baseline $R$, these ambient states have the common original projection `projected` and distinct post-repair projections listed in `repaired`. No view repair can commute with this fixed $R,p$. Every such pair is emitted. |
| `observation_kernel` | `cue, pair` | The exact-mode cue's meaning differs on two legal states having equal root observation. No predicate of that observation can equal the meaning. Every such pair is emitted. |
| `affine_kernel` | `pair` | Two unequal tasks have identical source geometry. Every affine chart preserves this coincidence. Emitted in affine mode for every such pair. |
| `packing` | `dimension, task_classes, cells` | More tasks than attained cell index vectors in this dimension. For each permitted dimension $d$, the cell count is $(k(U)-k(L)+1)^d$. |
| `legal_law_counterexample` | `law, state` | The required law is false at this legal state. Every retraction fixes that state, so no retraction can establish the required postcondition. |
| `coupled_view_conflict` | `state, requirements` | For each required view with enrichment disabled whose value at this state is attained legally, the list records `view`, `value` and all legal `targets` with this value. Each legal-view value must be fixed. An empty intersection of these nonempty lists rules out every global retraction commuting with all listed views. |
| `finite_exhaustion` | `generated, admissible` | Exhaustive search of the declared finite choices found zero hard-valid candidates. |
| `no_cost_free` | `generated, admissible, dominators` | The baseline exists, and zero admissible candidates strictly dominate it. This includes the case of zero admissible candidates. |

The geometric and fiber witness types certify the stated local or geometric claims even when another permitted design succeeds. For example, observation refinement can resolve an `observation_kernel` witness. The last two quantify over the complete declared design class. Search and checking can require exponential time and output. The optional view with a failed factorization offers its single declared fallback table. The solver does not quantify over arbitrary noncommuting view tables or arbitrary extra coordinates. [Complete enumeration and scope](PROOFS.md)


---

# Exact bounded rational piecewise-affine dialect

The file `probes/continuous_interval.json` is a complete repair input. The file `probes/continuous_triangle.json` adds a nonrectangular legal set, a two-variable linked projection, a global repair law and a cue choice. From the package directory, run `python -m unittest -v test_pl` for the geometric tests. The public Python calls are `pl_engine.solve(spec)` and `pl_checker.check(spec, report)`. The latter returns `True` on acceptance and raises `ValueError` for a mathematical mismatch.

## Syntax

A scalar is a JSON integer or a string spelling an integer or signed rational with a positive integer denominator. For example, `"-3/2"` denotes the rational number −3/2. Numeric JSON decimals, exponents, Booleans and nonfinite values are unavailable as scalars. Arithmetic uses `fractions.Fraction`. Variables range over the reals. A rational witness suffices for every nonempty rational linear system in this dialect, including systems with strict inequalities, by the elimination argument below.

An affine row `[a1,...,an,b]` evaluates to $a\cdot x+b$. A matrix is a nonempty array of affine rows, evaluated in row order. The atoms `{"le":row}` and `{"lt":row}` mean $a\cdot x+b\le0$ and $a\cdot x+b<0$. A region is a conjunction of atoms. The empty array denotes true. Equality uses two opposite weak inequalities. A box is a nonempty array of pairs `[lower,upper]` with finite rational bounds, allowing equality. A polytope is `{"box":box,"where":region}`. The optional `where` accepts weak inequalities only. The resulting compact convex polytope can have lower affine dimension.

A piecewise-affine endomorphism on $n$ coordinates uses exactly one of these constructors.

| Constructor | Evaluation |
|---|---|
| `{"map":matrix}` | Evaluate the $n$-row affine matrix everywhere. |
| `{"clamp":box}` | Clamp coordinate $j$ to its pair of bounds. Expansion selects the low, middle or high interval on each axis, with matching values at endpoints. |
| `{"pieces":[{"when":region,"map":matrix}, ...]}` | Evaluate the affine matrix on each corresponding closed guard. Guards must cover the declared domain and agree on every overlap there. |

The coverage and agreement tests run before auditing. A gap, discontinuity caused by mismatched formulas on an overlap, empty task class, or invalid partition yields an input error. A well-defined map whose image escapes the target or whose restriction moves legal points yields a trial with explicit counterexamples. These are distinct outcomes.

The top-level schema identifier is `q103.pl/1`. Unknown fields are rejected. Named declarations use distinct nonempty string IDs within their respective lists. IDs do not affect geometric decisions.

| Field | Interpretation |
|---|---|
| `ambient`, `legal` | Required nonempty polytopes $M,C$ in the same $n\ge1$ coordinates, with $C\subseteq M$. Each polytope specifies its own box. |
| `tasks` | Required nonempty list of `{"id":name,"when":region}`. Their restrictions to $C$ must partition $C$ into nonempty classes, including every boundary point exactly once. A class is a conjunction of weak/strict inequalities. |
| `grid`, `viewport` | Required positive rational scalar $h$ and output box. The nearest-grid index is $\lfloor y/h+1/2\rfloor$. Actual snapped coordinates are $h$ times the indices. |
| `geometry` | Optional affine matrix $g$ on $M$. Default is the identity. All display tests restrict $g$ to $C$. |
| `repairs` | Optional nonempty menu of piecewise-affine endomorphisms $R$ on $M$. The default for a legal box without extra restrictions is its coordinate clamp. A general legal polytope requires an explicit menu. |
| `views` | Optional array of `{"id":name,"map":projection,"repairs":[r,...]}`. A projection is any affine matrix $\pi$. Each $r$ is defined on $\pi(M)$ and has the same output dimension as $\pi$. The optional repair menu defaults as described below. |
| `charts` | Optional nonempty menu of `{"map":matrix,"viewport":box}`. Its matrix acts on $g(x)$. The optional per-choice box must equal the global viewport at the same dimension. Changing dimension requires a uniform global interval, repeated unchanged for every new output coordinate. This holds per-coordinate viewport resources fixed, with dimension an explicit cost. Each box must match its chart's output dimension. |
| `cues` | Optional array of `{"id":name,"meaning":region,"choices":[region,...]}`. Each choice is a predicate from the permitted vocabulary, evaluated on $C$. This interface takes permitted predicates directly. |
| `gestures` | Optional nonempty menu. An entry `{"all_segments":true}` allows a command targeting any $z\in C$ from any $x\in C$, along $(1-t)x+tz$, $0\le t\le1$. An entry `{"targets":[F,...]}` offers one command for each listed piecewise-affine endomorphism on $C$, with endpoint $F(x)$ and the same straight-line path. The default is the all-segments family. |
| `laws` | Optional array of `{"id":name,"when":region,"then":region}`. For all $x\in M$ satisfying the optional antecedent, the consequent must hold on $(x,R(x))$, with the source coordinates first. |
| `baseline` | Optional index vector, or null for blank synthesis. Index order is global repair, one repair per view, chart, one predicate per cue, gesture family. Each index is zero-based in its declared or generated menu. |

Each menu is ordered. Search uses its full Cartesian product. Thus a choice vector and the original specification determine every candidate map and command. Repeated extensional candidates from distinct menu entries retain distinct indices. The continuous contract fixes the alphabet of views, gesture families, cue predicates and laws. This dialect has no separate raw observation map or aligned alphabet of labeled command histories. The observational experiments $E_0$–$E_3$ and law tiers are defined by the finite dialect. The continuous axes are listed below.

### Generated choices

For a legal box $C=\prod_j[l_j,u_j]$, the default repair is
$R_j(x)=\max(l_j,\min(x_j,u_j))$. It fixes $C$ and has image in $C$. If each row of $\pi$ depends on at most one source coordinate, the default view repair clamps that output to the range of its row on the legal box. An affine scalar $y=ax+b$ satisfies $a\operatorname{clamp}_{[l,u]}(x)+b=\operatorname{clamp}_{[\min(al+b,au+b),\max(al+b,au+b)]}(y)$, including $a=0$ and $a<0$. Therefore the generated $r$ satisfies $r\pi=\pi R$. Since $R$ fixes $C$, this proves both the range and identity laws for $r$ even when several rows read the same source coordinate. Other view matrices or nonbox legal sets require explicit view-repair choices.

Absent an explicit chart menu, include the identity postchart on $g$ then, if its composite differs, the coordinatewise rescaling mapping each interval of $g$ on the declared legal bounding box to the corresponding viewport interval. For a constant row, rescaling chooses the lower viewport endpoint. This branch requires the base chart and viewport dimensions to agree. The linear image extrema of a box follow by choosing one endpoint per coefficient sign. The normalization always fits the viewport. An extra legal halfspace can shrink the actual coordinate range. Neither normalization nor a given task partition implies grid adequacy. The solver checks that obligation jointly with all others.

For an interval blank synthesis example, remove `baseline`, `repairs`, `charts` and the view's `repairs` from `continuous_interval.json`. The generated global and view clamps and the viewport-normalized chart yield a lawful design. Thus this example starts with state sets, task partition, linked projection, base geometry, grid and viewport only.

## Certificate

A `q103.pl-report/1` report has four payload fields.

| Field | Meaning |
|---|---|
| `trials` | One row per public choice vector, in Cartesian-product order. |
| `frontier` | Indices of every nondominated lawful trial. |
| `diagnostic_frontier` | Indices of every nondominated trial when even failed candidates are eligible. |
| `obstruction` | Null, or a finite exhaustion witness with `kind` and `checked`. |

Each row has `choice`, `quality`, `failures`, `lawful`, `relation`, `direction`, and `delta`. Every failed universal obligation supplies a rational state vector. Grid failure supplies two concatenated legal states with different task values and equal full vectors of grid indices. For a view failure the state is an ambient preimage, so the view input can be recovered as $\pi(x)$. A witness need not be unique. The checker validates the supplied point directly and independently determines which witness keys must exist.

| Quality coordinate | Exact definition, with larger preferred except dimension |
|---|---|
| `repair.range`, `repair.fix` | Binary truth of $R(M)\subseteq C$ and $R|_C=\mathrm{id}$. |
| `view.j.range`, `view.j.fix`, `view.j.commute` | Binary truth of $r(\pi(M))\subseteq\pi(C)$, $r|_{\pi(C)}=\mathrm{id}$, and $\pi R=r\pi$ on $M$. |
| `law.j`, `cue.j.warrant` | Truth of repair law $j$ on its antecedent, or of $p_j\Rightarrow H_j$ on $C$. |
| `cue.separates.i.j` | With at least one cue, 1 exactly when the sets of attained **joint** cue truth vectors for task classes $i,j$ are disjoint. Each task pair is a distinct coordinate. |
| `gesture.legal`, `viewport`, `grid_adequate` | All offered paths are legal at every time, all chart images of legal states fit their box, and every occupied half-open grid cell meets at most one task class. |
| `gesture.covers.i` | One for each offered gesture family $i$. Equals 1 exactly when its legal one-step endpoint relation on $C\times C$ is included in that of the selected family. |
| `grid_margin` | Minimum distance of a legal displayed coordinate to any snapping boundary $(k+1/2)h$. |
| `task_radius` | Half the infimum of $\|y-y'\|_\infty$ over task-distinct legal states. The empty infimum is `"inf"`. |
| `dimension` | Number of displayed chart coordinates, minimized. |

A trial is lawful when the range, fixing, commutation, law, warrant, gesture, viewport and quantizer tests all pass. Cue discrimination and both metric margins are optimization coordinates. Product comparison maximizes each benefit and minimizes dimension. No weights are used. Distinct candidates with identical profiles remain eligible. With a baseline, `relation` is `equal`, `dominates`, `dominated` or `incomparable`. The `direction` map gives the oriented coordinate sign, −1, 0 or 1. The `delta` map gives the oriented numeric change (after minus before for benefits, before minus after for costs) as an exact rational string, with equal infinities mapped to zero. Without a baseline, the relation is `synthesized` and both change maps are null.

An empty lawful set produces `no_lawful_template`. With a baseline and at least one lawful trial but no strictly dominating lawful trial, the result is `no_strictly_dominating_lawful_template`. The exhaustive trial rows and their counterexamples or coordinate inequalities certify these outcomes. They quantify over precisely the generated menus. In particular, a lawful baseline can yield the latter outcome by tying every feasible candidate. Incomparability requires the reported signs to point in both directions.

## Decision and verification proofs

**Strict linear feasibility and witnesses.** Eliminate a variable by retaining constraints independent of it and comparing each lower bound with each upper bound. A resulting comparison is strict if either contributing bound is strict. For fixed other coordinates those comparisons are necessary. They suffice because finite nonempty sets of lower and upper bounds have extrema. Pick a midpoint if the extremes differ, the common endpoint if they coincide and both permit equality, a point one unit beyond an extreme for a one-sided interval, and zero for an unrestricted coordinate. Applying the construction in reverse after elimination recovers a rational feasible point whenever one exists. Multiplying an inequality by a positive rational and removing duplicates preserves feasibility. This proves the producer's test including equalities, strict conditions and lower-dimensional sets.

For an affine scalar $s=f(x)$ append the two weak graph inequalities in $(s,x)$ and eliminate $x$. The resulting one-dimensional inequalities describe the exact image, with possibly open interval endpoints. Their extreme finite bounds give the exact infimum and supremum. Applying the same graph projection to a matrix $\pi$ gives a halfspace description of $\pi(C)$, including equalities on a lower-dimensional image.

**Maps and compositions.** The complement of a finite union of conjunctions is the intersection of their complements. Searching one violated atom per guard therefore decides coverage, including boundaries. On each common cell of two maps, affine outputs disagree exactly when at least one signed coordinate difference is strictly positive. Pairwise agreement and a finite closed cover imply continuity on the domain by the finite closed pasting lemma: preimages of closed sets are finite unions of relatively closed sets. Pulling view guards back along $\pi$ gives exact source cells for $r\pi$. Intersecting them with the global repair cells tests $r\pi=\pi R$ everywhere. Range, fixing, laws and cue warrant are universal implications, decided by searching the conjunction of the antecedent with one violated consequent atom. The gesture family with arbitrary targets denotes $C\times C$. A finite command family denotes the union over its pieces of the graphs $x\in C$, $x$ satisfies the guard, $y=F(x)$, $y\in C$. Both implementations check containment of each offered relation in every selected relation with exact polyhedral union coverage on $(x,y)$. These bits encode inclusion exactly among offered families. Indeed a family includes itself, and every other relation including it includes all of its subrelations. Distinct syntax denoting the same legal transitions therefore has identical capability coordinates. For gestures, convexity proves that legal start and endpoint imply legality along the entire segment. A failed endpoint is itself a path violation at $t=1$.

**Quantization and conditioning.** Each affine coordinate maps nonempty compact convex $C$ to a closed interval $[l,u]$. Every displayed index is between the snapped endpoint indices, inclusive. Enumerate that finite address range on every display axis, intersect each cell's exact weak lower and strict upper inequalities with each task region, and test feasibility. A collision exists exactly when two task regions attain that address. Coordinates of a single state must satisfy all the cell inequalities simultaneously. Enumerating display indices does not replace the source continuum by samples. For grid margin, crossing or touching a boundary yields zero; otherwise the nearest two boundaries bracket the entire interval and the distance is the smaller endpoint clearance. Minimize across coordinates.

For a pair of task regions, introduce variables $x,x',d$ with $d\ge\pm(y_j(x)-y_j(x'))$ for every row $j$. The infimum of $d$ is their exact displayed $L^\infty$ separation. Taking the least pair infimum and halving gives task radius. The infimum formulation handles open task regions even when no witness realizes equality. In the checker an independent connectedness proof determines this scalar. If all task pairs had positive separation, the image of each task would have positive distance from the union of the other finitely many images. For a nonconstant task these sets would give a disconnection of the continuous image of connected $C$. Therefore the infimum is zero as soon as two or more task classes exist. For a constant task it is infinite.

**Independent verifier.** For a bounded conjunction, relax strict inequalities and enumerate all intersections of $n$ linearly independent tight hyperplanes satisfying every relaxed inequality. These are exactly the vertices. At any vertex the active normals span the ambient dual space, since otherwise both short displacements along a common null direction would stay feasible. Conversely such an intersection is extreme. A bounded nonempty polyhedron is the convex hull of these vertices: at any nonvertex extend a null direction of its active normals in both directions to the endpoints of the bounded feasible segment. The active-normal rank increases at both endpoints. Induction on the remaining rank expresses the point as a convex combination of vertices. This also covers ambient-dimension-deficient legal sets. For each strict inequality, some closure vertex must satisfy it strictly if any feasible point does, by convex combination. Conversely, if every strict inequality has such a vertex, the average of all closure vertices satisfies every strict inequality simultaneously. Interpolating an arbitrary closure point toward that average shows that the relaxed polytope is the feasible region's closure. Thus vertex enumeration plus this slack test decides strict feasibility even when **every vertex** fails the original strict conjunction.

The checker tests closed-cell affine identities at all vertices of the common cell by linearity. To check a view range, it evaluates the repaired view at the source cell vertices and solves the linear preimage problem $z\in C,\ \pi(z)=r(\pi(x))$ at each. Convexity of $\pi(C)$ then gives necessity and sufficiency on the whole cell. It uses its own grid-cell and cue-pattern occupancy tests, checks every witness against the defining predicates, rebuilds all trial scores and both frontiers, and recounts the Cartesian product. The producer and checker import the same grammar, default menu expansion and affine substitution from `pl_input.py`; they use different geometric decision algorithms and separate scoring and Pareto code.

**Synthesis scope.** Exact geometric verification covers arbitrary bounded rational polytopes, finite closed piecewise-affine map descriptions, affine linked projections and charts, finite convex task classes with strict or weak faces, and the listed segment gestures. Joint synthesis is exhaustive for the given finite menus, including generated blank-box choices. The geometry algorithms can grow exponentially or worse with dimension, number of predicates and accessible grid addresses. Running out of resources is a computational failure and supplies no obstruction. Arbitrary unknown subdivisions, unbounded domains, arbitrary nonlinear maps, and a continuum of chart parameters lie outside this executable syntax. The parameter-space theorems and the finite dialect have their respective contracts in `PROOFS.md` and `SCHEMA.md`.


---

# Unrestricted affine chart synthesis for finite features

`q103.affine/1` searches **all rational affine matrices and translations** of the specified output dimension, including singular charts. This standalone dialect takes feature vectors $g(x)$ and task labels on a nonempty finite legal state list. Other interactive choices, including state repair and linked-view maps, belong to the finite or piecewise-affine joint dialect. The affine dialect is useful when the admissible chart coefficients have no finite menu.

Use `probes/affine_frontier.json` for a full objective set and `probes/affine_alternation.json` for an infeasibility control. The Python interfaces are `affine_search.solve(spec)` and `affine_check.check(spec, report)`. Run `python -m unittest -v test_affine` from the package directory.

| Input | Definition |
|---|---|
| `schema` | `q103.affine/1`. |
| `points` | A nonempty list of `{"at":[...],"task":"label"}`. Feature vectors use a common positive dimension. Task labels are nonempty strings. Input order indexes points from zero. |
| `grid` | A positive step $h$, shared across output coordinates. |
| `viewport` | A nonempty list of closed finite rational intervals, one per output coordinate. |
| `min_grid_margin`, `min_task_radius` | Optional nonnegative rational lower bounds, each defaulting to zero. Grid adequacy is mandatory even when both bounds are zero. |
| `objectives` | Optional literal `"frontier"` requests an exact quantifier-free feasible-region and Pareto-set description in addition to the threshold verdict. |

The scalar syntax is the one in `PL_SCHEMA.md`. A chart row $[a_1,\ldots,a_s,b]$ maps $p$ to $a\cdot p+b$. The viewport bounds this value before snapping. Grid index $k$ uses $[(k-1/2)h,(k+1/2)h)$. Different tasks must have different complete vectors of snapped indices. The grid margin is the least distance to a cell face over all displayed points and coordinates. The task radius is half the least $L^\infty$ distance between task-distinct displayed points, or positive infinity for a constant task.

## Threshold certificate

The schema `q103.affine-report/1` has status `feasible` or `infeasible`. A feasible report supplies `chart` (affine rows), `displayed` points, their integer `indices`, `quality` (exact `grid_margin` and `task_radius`), and `obstruction:null`. This witness meets all requested lower bounds. Objective mode may choose a threshold witness whose measured scores are dominated. To reconstruct a chart at a rational Pareto point, request those two margins as thresholds. If the point is maximal, its witness must attain the requested pair exactly.

An infeasible report has `obstruction` with one of the following witnesses.

| Kind | Verification |
|---|---|
| `feature_fiber` | `pair` indexes identical input features carrying unequal tasks. Every affine chart agrees on their displays. |
| `packing` | `cells_per_axis` and `task_count` show that the total number of cells intersecting the contracted viewport-allowed regions is less than the task count. Each retained cell admits a displayed coordinate at the requested grid clearance. |
| `affine_exhaustion` | `cells_per_axis`, `point_count` and `task_pair_count` specify the finite address and distance disjunctions. Their full conjunction with unrestricted affine coefficients is unsatisfiable. The checker independently decides this assertion. |

For clearance $s=0$, the count on $[L,U]$ is $\lfloor U/h+1/2\rfloor-\lfloor L/h+1/2\rfloor+1$. For $0<s\le h/2$, the admissible center index $k$ satisfies $(L+s)/h-1/2\le k\le (U-s)/h+1/2$. For $s>h/2$ there are none. This proof uses the occupied intersection of the viewport and the **contracted cell**, rather than requiring its snapped center itself to lie in the viewport.

## Exact objective sets and unattained suprema

The optional `objectives` result has `variables`, `feasible`, `dominated`, `pareto`, and `suprema`. The variables in order are `["grid_margin","task_radius"]`, or just `["grid_margin"]` for a constant task, whose radius is identically infinite. A region is a conjunction of `{"le":[a...,b]}` or `{"lt":[a...,b]}`, meaning $a\cdot v+b\le0$ or $a\cdot v+b<0$. Each of `feasible` and `dominated` is an array denoting the union of its regions. An empty union denotes the empty set. No disjointness, canonical facet representation or minimal number of regions is required.

The feasible set $F$ consists of **achievable lower bounds** at or above the input minima. $D$ consists of the bounds at or above those minima that are strictly dominated by some point in $F$. The field `pareto="feasible_minus_dominated"` means $F\setminus D$ exactly. These two explicit unions give a quantifier-free Boolean description of **the entire frontier**, including edges with infinitely many rational points and open or missing endpoints. A maximal achievable bound equals the actual objective vector of any chart realizing the bound, because otherwise its actual vector strictly improves it. These formulas work over real coefficients and real objective coordinates; restricting the objective coordinates to rational points describes the rational-coefficient problem, because the chart constraints at fixed rational thresholds admit rational reconstruction. No finite sampling of coefficients or objective values enters the computation.

For each coordinate, `suprema` returns `{"value":rational,"attained":boolean}`, or null if $F$ is empty. A constant task gives value `"inf"` and `attained:true` whenever $F$ is nonempty. Different axis suprema can be attained by different charts. The half-open snapping rule can remove the endpoint of a feasible interval; an unattained supremum cannot be substituted into a witness.

**Infinite frontier example.** With two features $0,1$ and distinct tasks, any two output positions can be selected by a scalar affine chart. On the viewport $[-1/4,5/4]$ at $h=1$, let $m$ be the grid margin. The greatest possible separation is at most $3/2$ by viewport width and at most $2-2m$ by the two outer cell faces. For $1/4\le m\le1/2$ choose outputs $m-1/2$ and $3/2-m$ to attain both the requested clearance and $\rho=1-m$. Bounds with $m<1/4$ and $\rho\le3/4$ are dominated by $(1/4,3/4)$. Thus the full Pareto set is the line segment $\{(m,1-m):1/4\le m\le1/2\}$. The example's independent executable checker verifies set equality over the continuum.

**Unattained supremum with unrestricted coefficients.** In `probes/affine_open_endpoint.json`, the four scalar features are $2/5,1/2,3/2,8/5$ with labels $a,b,b,c$. Use $h=1$ and viewport $[2/5,8/5]$. A scalar map $x\mapsto ax+b$ has $|a|\le1$ by viewport width, and the nearest unequal-task input pair has distance $1/10$, giving radius $|a|/20$. At $a=1$ the viewport forces the identity: $3/2$ and $8/5$ collide. At $a=-1$ it forces $x\mapsto2-x$: $2/5$ and $1/2$ collide. For $5/6<a<1$ the chart $x\mapsto1+a(x-1)$ puts the first point below $1/2$, both middle points strictly between $1/2$ and $3/2$, and the last point above $3/2$. The radius approaches $1/20$ and never attains it. The checked objective set also gives an attained grid-margin maximum of $1/22$.

## Decision proofs

The producer enumerates permitted grid addresses for each point. Distinct tasks may never occupy the same address. At a selected address impose the viewport bounds, the literal half-open cell, and distance at least $s$ from both cell faces. A separation lower bound $\rho\ge t$ is a conjunction over task-distinct pairs of disjunctions of $2d$ weak linear inequalities, one signed display-coordinate difference of magnitude at least $2t$. For fixed features each display coordinate is linear in the unknown chart coefficients. A valid chart chooses feasible branches; a solution to any branch gives a valid chart. Exact Fourier–Motzkin elimination and back-substitution decide each branch and produce a rational chart even when its coefficients are unbounded a priori. This proves threshold completeness in the stated class. The alternating-task example uses four increasing scalar features, two cells, and labels $a,b,a,b$. Each task would have to occupy one of the two cells. The preimage of a cell under a scalar affine map is an interval so neither alternating task can occupy its own cell. This is an affine obstruction despite sufficient cell count.

In objective mode retain the one or two objective variables and eliminate the chart parameters from every feasible address and signed-distance branch. Projection of rational weak/strict linear systems preserves this syntax. Their union is $F$. For each region of $F$ in variables $v$ and each coordinate $j$, project $v$ from the constraints $v_i\ge u_i$ for every $i$ and $v_j>u_j$, with $u$ at or above the requested minima. The union of these projections is $D$. To compute a supremum, project each region to the corresponding coordinate and take the largest upper boundary of the resulting intervals. Testing membership there separates attainment from an open endpoint. These constructions justify all output fields without a bounded parameter search.

The independent threshold checker evaluates a positive chart directly. To check a negative exhaustion or a symbolic frontier, it row-reduces the transpose of the augmented feature matrix with columns $(g(x),1)$. Choose pivot columns as a basis. Every displayed point is the same linear combination of its basis-point displays as its augmented feature is of the basis columns. Conversely, arbitrary images for basis columns extend rationally to a linear map on the full augmented feature space, yielding an affine chart. All such basis displays lie within the viewport, so the free variables of this equivalent formulation are bounded. For an unequal-task pair, different addresses mean that in at least one coordinate there is a wall $w$ with $y_i<w\le y_j$ in one orientation. A lower clearance forbids the open bands $(w-s,w+s)$ around walls. The checker uses these predicates, separate from enumerating point addresses. Its threshold exhaustion uses strict-feasibility vertex enumeration. Its symbolic verifier separately eliminates the anchor variables, checks equality of the expected and supplied unions by testing both set differences for emptiness, independently projects the dominance relation, and checks supremum values and endpoint inclusion. The branch count, coefficient size and polyhedral descriptions may be large; a failed computation supplies no negative answer.

General unknown piecewise-affine subdivisions, arbitrary maps, chart invertibility, and unbounded legal state domains use different quantification. The finite-feature theorem here depends on each input feature being a fixed rational vector. See `PROOFS.md` §§3–5 and `PL_SCHEMA.md` for the neighboring contracts.
