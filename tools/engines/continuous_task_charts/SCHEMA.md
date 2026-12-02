# Continuous chart and reader-profile schema

## 1. Programs and numeric conventions

The complete package, including tests, requires Python 3.10 or newer and only
the standard library.

```bash
python3 engine.py probes/03_modality_flip.json -o result.json
python3 checker.py probes/03_modality_flip.json result.json
python3 -m unittest -v
```

The checker prints `VERIFIED` and exits with code 0 only after checking the
certificate. An invalid assertion prints `INVALID: ...` and exits with code 1.
The Python interfaces are `engine.solve(input_dict)` and
`checker.check(input_dict, certificate_dict)`. The latter returns `True` or
raises `checker.InvalidCertificate`, a subclass of `ValueError`.

All mathematical calculations use integers and `fractions.Fraction`. JSON
floating point numbers are rejected throughout both inputs and certificates.
Use integer JSON values or rational strings such as `"-3/16"`. Exact string
forms accepted by `Fraction`, including finite decimal strings, also denote
rational numbers without a floating point conversion. Boolean values are not
accepted as rational coefficients. Outputs write rational quantities as
canonical integer or fraction strings; exponents, dimensions, degrees, and
matrix ranks remain JSON integers.

## 2. Polynomials and rational coordinates

For an ordered source coordinate list of length `n`, a polynomial is a list of
`[coefficient, powers]` terms. Each `powers` list has exactly `n` nonnegative
integer entries. The term denotes the coefficient times the product of the
source coordinates raised to those powers. Repeated exponent vectors are
added exactly; zero coefficients disappear.

```json
[["1", [2, 0]], ["1", [0, 2]], ["-1/2", [0, 0]]]
```

This denotes `x² + y² - 1/2`. Zero is `[]`. The constant one in two variables
is `[["1", [0, 0]]]`.

A rational coordinate is either a bare polynomial, meaning denominator one,
or a record with exactly the fields `num` and `den`:

```json
{"num": [["1", [1, 0]]],
 "den": [["1", [0, 0]], ["1", [0, 1]]]}
```

This denotes `x/(1+y)`, with the explicit requirement `1+y != 0`. A
nonconstant denominator remains part of the domain obligation even if the
numerator is zero or numerator and denominator have a common factor. Cancelling
an expression does not extend its declared domain. Constant nonzero denominators
are normalized into the numerator coefficients. An identically zero denominator
is invalid input.

## 3. Input record

| Field | Format and meaning |
|---|---|
| `version` | Integer `1`. |
| `id` | Optional descriptive identifier; no mathematical effect. |
| `variables` | Nonempty ordered list of distinct strings. Names are labels; exponent positions carry meaning. |
| `domain` | Rational rectangle union and optional polynomial constraints, defined below. |
| `tasks` | Nonempty list of task records with distinct nonempty IDs. |
| `charts` | Optional list of explicitly declared chart maps. |
| `families` | Optional list of symbolic chart generators. The combined generated chart list must be nonempty. |
| `profiles` | Nonempty list of reader profiles with distinct nonempty IDs. |
| `search` | Optional algorithm budgets. |
| `atlas` | Boolean, default `false`; whether to construct admissible linked pairs. |

### Domain

```json
{"boxes": [[["-1", "1"], ["-1", "1"]]], "constraints": []}
```

Each rectangle has one closed interval per source coordinate, with finite
rational endpoints `lo <= hi`. `boxes` is a nonempty finite list. The domain
is the union of these rectangles, intersected with every constraint. A
constraint has a polynomial `poly` and a `relation` from `eq`, `ge`, `gt`,
`le`, `lt`, comparing that polynomial with zero. For example:

```json
{"poly": [["1", [0, 0]], ["-1", [2, 0]], ["-1", [0, 2]]],
 "relation": "ge"}
```

restricts the rectangle union to the closed unit disk.

The engine does not solve general feasibility or quantifier elimination for
these constraints. It checks every proposed witness against them exactly.
Global polynomial identities remain valid on the constrained domain. Interval
enclosures use the entire rectangles, so ignoring constraints can make a bound
conservative. No conclusion is inferred from failed interval certification.

### Tasks

```json
{"id": "sum", "observables": [[["1", [1, 0]], ["1", [0, 1]]]],
 "tolerance": "1/4"}
```

`observables` is a nonempty list of source polynomials. One task record can
request several values, which form one workload for atlas routing. Tolerance
is a nonnegative absolute error bound for each requested value. The engine
proves exact ideal factorization separately from the finite-resolution error
guarantee. Equality of observable tuples defines an induced equivalence
relation. Threshold and pairwise comparison consequences follow with the
explicit gaps proved in `PROOFS.md`, Section 4; arbitrary Boolean formulas and
arbitrary equivalence quotients are not executable task syntax.

### Explicit charts

```json
{"id": "sum_coordinates",
 "map": [[["1", [1, 0]], ["1", [0, 1]]], [["1", [0, 1]]]]}
```

`map` is a nonempty list of rational coordinates. Its length is active display
dimension. A task statistic need not be injective. Atlas admission additionally
requires certified two-sided polynomial inverses.

All explicit and generated chart IDs must be distinct. Equal maps with
different IDs are retained as separate declared candidates; their metrics tie.

### Chart generators

There are three algebraic generator classes. Their names denote transformation
rules, never subject names.

1. `coordinate_subsets` takes `dimensions`, a list of positive target dimensions.
   It generates every increasing index subset of each requested size from the
   source coordinates.
2. `feature_subsets` takes `features`, a list of polynomial or rational
   coordinates, and `dimensions`. It generates every increasing feature subset
   of each requested size.
3. `quadratic_shear` takes distinct source indices `i`, `j` and a rational
   `parameters` list. For each parameter `a`, it produces the full source
   coordinate tuple with coordinate `j` replaced by `x_j - a*x_i²`.

Every generator can have an `id`; the default is `family` followed by its
zero-based list index. These resolved family IDs must be nonempty and distinct.
Subset IDs append `:` and comma-separated feature
indices. Shear IDs append `:` and the canonical rational parameter.

```json
{"id": "shears", "kind": "quadratic_shear", "i": 0, "j": 1,
 "parameters": ["0", "1/2", "1"], "interval": ["0", "1"]}
```

The optional strictly increasing `interval` declares an additional continuous
parameter family. All concrete parameters must lie in it. **An interval does
not turn its finite parameter list into an exhaustive search.** Its purpose is
the separately verified universal shear theorem certificate. Ordinary frontier
records refer to concrete generated candidates.

### Reader profiles

```json
{"id": "sheared_reader", "sensor": [["1", "1"], ["0", "1"]],
 "h": "1/8", "switch_cost": "1/2"}
```

`sensor` defaults to `"identity"`. Alternatively it is a nonempty rectangular
rational matrix with one column per display coordinate. It maps display
coordinates to reader-observed coordinates **before** quantization. A matrix
with incompatible width produces `INCONCLUSIVE` for that chart/profile pair.
Matrices can have fewer rows than columns; information loss is then tested by
the same factorization and collision rules.

`h >= 0` is the coordinate grid step in observed coordinates. The allowed
coordinate error is at most `h/2`; `h=0` means exact coordinates. Active
dimension counts displayed coordinates, rather than sensor rows.
`switch_cost >= 0` defaults to zero and is charged in the same work units as
polynomial readout. It is neither an independent Pareto coordinate nor a
storage charge. This cost model is essential to the atlas theorem.

### Search budgets

```json
{"decoder_degree": 2, "source_degree": 4, "grid_steps": 8}
```

These are the defaults. Degree limits are nonnegative integers; `grid_steps`
is a positive integer. The engine searches decoder monomials in increasing
total degree up to `decoder_degree`. It admits source tasks and rational chart
numerators/denominators only up to `source_degree` in its main synthesis path.
Every rectangle axis is subdivided into `grid_steps` equal intervals for
rational collision searches. The full Cartesian product, filtered by the
constraints, supplies candidate witnesses. This sampling never proves a
universal positive assertion.

The independent universal Jacobian witness search also tries rational interior
points with denominator eight. The resulting rank is a verified lower bound;
the search does not assert that it found the maximum possible rank.

## 4. Polynomial decoder and bound policy

For observed rational coordinates `Psi`, the engine seeks
`t = sum(c_alpha * Psi**alpha)`. It clears denominators and equates source
polynomial coefficients. Rational Gaussian elimination chooses the first
least-degree solution in the following fixed policy: monomials are ordered by
total degree and exponent tuple, pivot columns are chosen from left to right,
and free coefficients are zero.

This is complete for bounded-degree **global polynomial decoder identities**.
On a source with interior these identities are equivalent to equality on the
source. It is not a general semialgebraic factorization algorithm. It does not
optimize work or conditioning over different solutions of an underdetermined
decoder system. Theorems 5–7 use charts with unique polynomial decoders, so the
distinction does not weaken those comparisons.

For each sensor coordinate, natural exact interval evaluation on every source
rectangle gives an enclosure. Take the coordinate hull across rectangles and
expand its endpoints by `h/2`. This is `bounds`. Integer powers use parity-aware
interval bounds, so squaring an interval across zero gives lower endpoint zero.
Denominator intervals must exclude zero.

For decoder `p_i`, let `b_ij` be the largest absolute endpoint of its derivative
interval in observed coordinate `j`. The certificate uses:

```text
L_i     = sum_j b_ij
error_i = (h/2) * L_i
margin  = tolerance - max_i error_i
```

These are exact rational bounds from a specified rule. They are not, for a
general polynomial, asserted to be the smallest possible bounds.

Decoder degree is total polynomial degree after collecting equal monomials.
Work is the sum of total degrees of all nonzero nonconstant monomials. Bundle
degree is the maximum decoder degree; bundle work is their sum. Constants cost
zero. This is a declared primitive cost, not a minimized arithmetic-circuit
cost or an empirical reader-time estimate.

## 5. Output record and statuses

Output fields are `version`, `id`, `scope`, `charts`, `chart_analysis`, `rows`,
`frontiers`, `dominance`, `flips`, `task_divergences`, and `universal`.

`charts` gives the complete concrete generated chart list as `{id,map}`
records with explicit normalized rational coordinates. `chart_analysis` has
one record per chart and task **before** the sensor map, with `chart`, `task`,
`status`, and either `decoders`, `collision`, or `reason`.

Each `rows` record identifies `task`, `profile`, `candidate`, `kind`, and
`status`. A single-chart row has `kind: "single"`, `chart`, and uses the chart ID
as candidate ID. Statuses have these meanings:

| Status | Mathematical content |
|---|---|
| `CERTIFIED` | Explicit exact polynomial decoder identities and chart denominator safety have been checked. |
| `FIBRE_COLLISION` | Two domain points have equal observed coordinates and unequal requested values. No exact decoder exists for this observation. |
| `INCONCLUSIVE` | The admitted proof procedures did not decide sufficiency. No impossibility claim follows. |

Reasons for `INCONCLUSIVE` are `source_degree_budget`,
`denominator_nonvanishing_unproved`, `no_decoder_or_collision_within_budget`,
and `sensor_dimension_mismatch`.

A collision is `{left, right, observable}`: the points are rational lists in
source coordinate order, and `observable` is a zero-based index. The checker
rechecks source membership, denominator values, coordinate equality, and task
inequality.

A certified single row also gives:

| Field | Meaning |
|---|---|
| `decoders` | One polynomial in sensor coordinates per task observable. |
| `bounds` | Noise-enlarged sensor-coordinate intervals. |
| `lipschitz` | Per-observable rational derivative bounds `L_i`. |
| `errors` | Per-observable certified errors. |
| `margin` | Tolerance minus the maximum error. |
| `degree`, `work`, `dimension` | Declared workload costs and active display dimension. |
| `minimal_degree` | True only when the source has a full-dimensional rectangle and no additional constraints; the checker excludes all smaller decoder degrees. False makes no minimality claim. |
| `resolution` | `CERTIFIED`, `IMPOSSIBLE`, or `INCONCLUSIVE`, as below. |
| `quality` | The seven minimized values defined below. |

`resolution: CERTIFIED` means margin is nonnegative. For a negative margin,
the engine seeks a same-quantization-cell pair with a requested value difference
strictly greater than twice tolerance. If found, `resolution: IMPOSSIBLE` and
`quantization_collision` record this proof. Otherwise resolution is
`INCONCLUSIVE`. A negative bound alone is never an impossibility certificate.
For `h>0`, the exact grid index is `floor(z/h + 1/2)`, coordinate by coordinate.

The quality vector, all minimized, is:

```text
[0, 0, max_degree, total_work, active_dimension, max_L_i, -margin]
```

The first two zeros denote certified exact task soundness and warranted task
readouts. No undeclared cue about source topology, adjacency, symmetry, or
geometry is inferred from those zeros. Rows lacking proofs have no certified
quality vector and do not compete as valid media.

## 6. Linked atlas records

With `atlas: true`, the engine tries every pair of concrete charts of source
dimension. Admission requires bounded-degree polynomial inverses whose two
compositions with the chart are identities. Thus the implemented atlases use
two global charts with full overlap on the source. General local-domain covers
and covers requiring rational or nonpolynomial inverse synthesis are outside
the implemented atlas class; `PROOFS.md` states the mathematical scope.

For each task/profile pair, both member charts must have certified decoders for
the full observable tuple. The engine enumerates every assignment of observables
to the two charts that uses both charts. Reads are grouped by chart, so the
declared workload pays one switch. No claim is made about the cost of an
arbitrary alternating query sequence.

An atlas row has `kind: "atlas"`, a distinct candidate ID, `charts` and
`members` lists of length two, one `routes` entry per observable, `inverses`,
and `transitions`. Inverses are ordered to match the charts. `forward` maps
first-chart coordinates to second-chart coordinates; `backward` reverses it.
Every supplied denominator retains its nonvanishing obligation on the source
or overlap. Identities after cross multiplication alone are insufficient.

An atlas ID starts with `atlas:` and a compact JSON description of its ordered
chart IDs and route tuple. The engine appends `~` as many times as needed to
avoid every declared chart ID and every other allocated atlas ID. These are
opaque labels: a legal user chart name cannot change the validity of a map or
create duplicate candidate records.

The remaining fields have the single-row meanings, except `bounds` is the
ordered pair of member sensor enclosures. Decoders, `lipschitz`, and `errors`
are selected by each observable's route. Work adds one `switch_cost`, and
dimension is the maximum active chart dimension. A negative atlas margin
reports unresolved resolution, without inventing a combined-observation
impossibility proof.

The admitted linked-pair set is a class of successfully synthesized links.
The program does not claim completeness over pairs whose inverse synthesis
failed or over arbitrary semialgebraic atlases.

## 7. Pareto and universal certificates

`frontiers` has `{task, profile, candidates, complete}` records. Eligible rows
have exact status and resolution both `CERTIFIED`. Pairwise strict
componentwise dominance gives the frontier without scalarization. `complete`
means every **generated candidate row** was either scored, refuted by a fibre
collision, or excluded by a resolution-impossibility witness. Any unresolved
generated row makes it false. It does not assert optimization over arbitrary
coordinate maps, decoder policies, or unsynthesized atlas links.

`dominance` gives every strict edge as `{task,profile,better,worse}`.
`flips` gives a pair of reversed edges under two profiles as
`{task,first_profile,second_profile,first_winner,second_winner}`.
`task_divergences` gives disjoint task-frontier intersections as
`{profile,tasks,frontiers,common:[]}`; it is emitted only when all frontiers
participating in that claim are complete. A comparison between two certified
rows can be valid even when some unrelated candidate remains unresolved.

`universal` records have one of three types:

* `affine_decoder_rank`: exact coefficient rank `r` of the span of the constant
  function and all listed task observables. It certifies `r-1` as a lower bound
  on coordinates needed to make all those observables affine.
* `task_jacobian_rank`: a rational interior `point`, exact task-Jacobian `rank`,
  and equal `minimum_continuous_coordinates`. The last field is a lower bound
  for semialgebraic sufficient maps, not a claim that the program optimized the
  rank or covers arbitrary nonsemialgebraic encodings.
* `shear_atlas_bound`: a continuous parameter-interval certificate with the
  family, task, profile, endpoints, source `radius`, lower bounds on every
  singleton's degree/work/sensitivity, an upper bound on its margin, the
  routed `atlas_candidate`, and switching cost.

The shear rule checks the algebraic shape, not a subject label: two-dimensional
source rectangle with axis `i` equal to `[-R,R]`, no constraints, task
`(x_j-b0*x_i², x_j-b1*x_i²)`, `b0<b1`, identity sensor, endpoint charts and a
certified routed atlas, and switching cost at most two. It proves:

```text
single_degree >= 2
single_work   >= 4
single_L      >= 1 + (b1-b0)*(R+h/2)
single_margin <= tolerance - (h/2)*(1+(b1-b0)*(R+h/2))
```

These bounds hold for every real parameter in the interval. They are verified
separately from finite candidate enumeration. The proof is Theorem 7 and its
parameter rescaling in `PROOFS.md`.
