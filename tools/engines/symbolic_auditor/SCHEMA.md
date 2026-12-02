# Q102 exact symbolic candidate and automatic free-proof schemas

## 1. Executable contract

`engine.py` and `checker.py` are independently runnable Python standard-library files. Each embeds the exact arithmetic, complete coefficient/reductum/subresultant CAD kernel, symbolic audit rules, and finite construction-policy enumeration. Neither imports a sibling file. The checker recomputes all results and rejects any disagreement with a supplied certificate. The two files use the same algorithms; isolation and independent recomputation are provided, not two independently authored decision procedures.

Public candidate and claim declarations admit any positive finite number of real coordinates or joint parameter-plus-layout variables. Quantified obligations introduce additional variables; a relative-boundary query for a d-dimensional state has 2d+1 variables. Arbitrary finite polynomial degrees are admitted. There is no floating-point tolerance or degree-based undecidability claim. Very large finite inputs can exhaust time, memory, or Python recursion; that is not a proof or refutation.

Commands, from any working directory:

```sh
python3 -I /absolute/package/engine.py input.json -o certificate.json
python3 -I /absolute/package/checker.py certificate.json
python3 -I -O /absolute/package/checker.py certificate.json
python3 -I /absolute/package/checker.py < certificate.json
python3 -B -I /absolute/package/test_suite.py
python3 -B -I /absolute/package/forgery_suite.py
```

Engine input defaults to standard input; omitting `-o` writes the complete certificate to standard output. Checker input also defaults to standard input. Verification never writes a file. The test commands use pipes and in-memory data, disable bytecode writing, and never rewrite fixtures, certificates, receipts, or the freeze manifest.

## 2. Strict JSON and exact scalar syntax

Duplicate record keys, JSON floating-point/exponent literals, NaN, Infinity, unknown record fields, and unsupported schemas are rejected. A mathematical scalar is a canonical reduced rational string, such as `"0"`, `"-3"`, or `"7/5"`. `"2/4"`, `"-0"`, decimal strings, leading zeros, and integer literals in scalar positions are invalid. JSON integers are reserved for exponents, dimensions, indices, and finite search bounds. Booleans are distinct from integers.

A sparse polynomial in an ordered list of `n` variables is a list of terms `[q,e0,...,e(n-1)]`. Here `q` is a nonzero rational string and every exponent is a nonnegative JSON integer. Exponent tuples must be distinct and strictly lexicographically sorted. The zero polynomial is `[]`. In variable order `[x,y]`:

```json
[["1",0,1],["-1",2,0]]
```

denotes `y-x²`. Exact parsing rejects incorrect term arity. Internally polynomial equality means coefficient equality after exact addition/multiplication; source variable names are metadata for the ordered indices.

A formula is `true`, `false`, or one of:

```text
{ "op": relation, "poly": sparsePolynomial }
{ "op": "and" | "or", "args": [formula, ...] }
{ "op": "not", "args": [formula] }
{ "op": "implies" | "iff", "args": [formula, formula] }
```

The relations are `=`, `!=`, `<`, `<=`, `>`, `>=`, all against zero. Empty conjunction is true; empty disjunction is false. Rational maps do not appear in source formulas: the map-composition layer converts rational comparisons to polynomial comparisons, retaining nonzero denominator obligations.

## 3. Input and certificate envelopes

The engine accepts a bare `symbolic_candidate/1`, `free_proof_synthesis/1`, or `rational_cone/1` record. A batch has exactly these fields:

```text
schema       = "q102.bundle/1"
candidates   = [symbolicCandidate, ...]
claims       = [freeProofRequest, ...]
comparisons  = [[leftCandidateID,rightCandidateID], ...]
algebra      = [rationalConeCertificate, ...]
```

IDs must be nonempty strings and unique within each list. Names have no mathematical dispatch role. Named declarations are processed in lexicographic ID order. Comparison references must resolve to candidates in the same batch. Array order remains significant where it supplies variable, coefficient, coordinate, or command order.

The certificate has exactly:

```text
schema       = "q102.certificate/1"
input        = complete parsed original specification
input_sha256 = SHA-256 of canonical input JSON
result       = { audits, proofs, comparisons, algebra }
evidence     = ordered exact query records
```

Canonical JSON uses sorted keys, separators `,` and `:`, UTF-8, `ensure_ascii=False`, and no trailing newline. The checker first checks the input digest, then reruns the entire engine calculation on `input`, and requires exact canonical equality of the entire envelope, including every evidence record. Extra fields and deleted fields are rejected.

`ACCEPTED_CERTIFICATE` means the declared result has been checked. It does not turn `COUNTEREXAMPLE`, `INVALID_PATH`, or an inconclusive search into a theorem. Unsupported schemas produce `INCONCLUSIVE`; malformed inputs produce `INVALID_INPUT` or `INVALID_CERTIFICATE`. Caught `MemoryError`/`RecursionError` produce `INCONCLUSIVE`. An external timeout or process termination must also be treated as inconclusive; it is never a mathematical verdict.

## 4. `symbolic_candidate/1`

Required fields:

| Field | Type and meaning |
| --- | --- |
| `schema` | `"symbolic_candidate/1"` |
| `id` | Nonempty metadata identifier |
| `contract` | Declared comparison contract identifier |
| `variables` | Positive finite list of distinct nonempty names; fixes polynomial variable order |
| `ambient` | Formula defining `M` |
| `legal` | Formula; actual legal locus is `ambient AND legal` |
| `semantics` | List of polynomials defining the task/semantic values held constant in refutation drags |
| `repair` | Piecewise rational map with `n` outputs, or `null` |
| `gestures` | Distinct values selected from `"segment"`, `"repair_segment"` |
| `search_height` | JSON integer from 1 through 8 |
| `cues` | List of `{id,predicate,meaning}` records |
| `views` | List of view records from §6 |
| `margins` | List of margin records from §7 |

Optional fields are `repair_frobenius_bound_squared` (nonnegative rational string), `history_paths` (list from §8), `gesture_families`, `slack_infima`, `observation_audits`, `quantizers`, and `task_separations`. The latter declarations are specified in the gesture and metric extension sections below. All mathematical input here is symbolic. No state table, lookup callback, finite source-state index, floating-point evaluator, or executable expression is accepted.

`table_free=true` certifies this grammar. It does not infer the historical origin of polynomial coefficients or prohibit an author from interpolating a finite table before supplying a polynomial. Unrestricted extensional provenance detection is impossible; see PROOFS.md.

### 4.1 Piecewise rational maps

A map from `R^n` to `R^k` is a nonempty list:

```text
[
  { "when": closedFormula,
    "value": [rationalExpression, ... exactly k entries] },
  ...
]
```

A rational expression is a sparse polynomial (denominator one), or exactly `{numerator: polynomial, denominator: polynomial}`. An identically zero denominator is invalid. A closed guard is built from `true`, `false`, `=`, `<=`, `>=`, `and`, and `or`; strict/negated guards are not admitted for this continuity certificate.

The verifier proves that guards cover the relevant domain, that every original denominator is nonzero wherever its branch is selected, and that values agree on every overlap. Thus any branch-selection order has the same value. Original denominator guards are retained through cancellation; `x/x` is not defined at `x=0` merely because its simplified value is one. Finite closed pasting proves continuity. The repair audit additionally proves `R(M) subset C` and `R(c)=c` for every `c in C`. Empty legal loci are reported separately.

### 4.2 Cues and drags

For each `{id,predicate,meaning}`, the engine separately proves or refutes:

- Universal cue truth: `C => predicate`.
- Warrant: `C AND predicate => meaning`.

A drag changing the cue while preserving `semantics` refutes semantic invariance. It does not by itself refute the warrant implication. A false universal cue does not imply a reachable refutation from every start.

The endpoint search enumerates rational coordinates of height `max(abs(numerator),denominator) <= search_height`. Coordinate values are ordered by height, denominator, numerator magnitude, then positive before negative; tuples use the resulting Cartesian-product order. This is **not** minimum aggregate tuple height or minimum numerical state.

For every legal cue-true start and cue-false end with equal semantic polynomial values, in search order, the engine tries the declared gesture kinds:

- `segment`: `(1-t)a+t b`.
- `repair_segment`: `R((1-t)a+t b)`.

An accepted path proves, for every `t in [0,1]`, source membership in `M`, continuity/definedness, output membership in `C`, and constancy of every semantic polynomial. It also checks the exact endpoint values. A repair branch whose guard never meets the path interval is removed before quotient specialization, preventing inactive poles from invalidating legal paths.

The output is `REFUTED_BY_LEGAL_DRAG`, `UNIVERSAL_CUE`, or `NO_WITNESS_IN_BOUNDED_GESTURE_SEARCH`. The last status is complete for the finite endpoint/kind search that was executed; it is not a nonreachability theorem for other trajectories or unbounded histories. Non-rational algebraic counterexample cells remain available even when no rational drag is found.

### 4.3 Exact walls and lower-dimensional events

Two distinct fields are reported.

`walls` gives sound same-fiber CAD adjacency witnesses in each coordinate order. Its scope is explicitly a subset. Path reports give complete cue events on their exact time interval, including isolated false times and endpoints.

`relative_boundary` gives the **complete relative topological cue boundary**

`C(x) AND forall epsilon>0 exists y in C: cue(y) != cue(x) AND max_i abs(y_i-x_i)<epsilon`.

The engine uses exact specializations when their hypotheses are verified: constant cues, one-dimensional adjacency, product domains with a one-coordinate cue, a graph homeomorphism inferred from a valid retraction, a regular zero level on all of the ambient Euclidean space, or zero sets on product domains with dense interior. Otherwise it constructs the full real-field query with `2n+1` variables and eliminates the suffix `epsilon,y0,...` with quantifiers `forall,exists,...`. It constructs a fresh decomposition for this formula; it does not infer topological closure by evaluating samples in an unrelated CAD.

Every boundary cell, including lower-dimensional singular and endpoint cells, is retained. Its dimension is a CAD-cell dimension; this is not a promise of a Whitney or frontier-compatible stratification. Codimension-one cells are identified relative to the applicable pure-dimensional domain; intersections and lower-dimensional cells remain in the certificate.

This topological boundary is an upper envelope for walls accessible under a restricted gesture protocol. Exact events along a certified path are accessible events. When `gesture_families` are supplied, the separate commanded-event calculation gives their complete one-gesture event locus. Its equality with the relative topological boundary is not assumed. Unrestricted generated reachability is not decided.

## 6. Linked views and commutation

A coordinate view record has exactly:

```text
{ id, coordinates: [distinct coordinate indices], domain: formula,
  repair: piecewiseRationalMap }
```

The view variable order is the order in `coordinates`. The engine proves `pi(M) subset domain`, verifies the view repair as a continuous map on that domain, and then decides the exact equation `pi(R(x)) = R_view(pi(x))` on all of `M`, after combining every applicable branch guard. If the global repair or view is invalid, commutation is unavailable.

A general view instead has exactly `{id,dimension,projection,domain,repair}`. Its positive integer `dimension=k` fixes the view arity. `projection` is a finite closed-piece rational map from the candidate's `n` coordinates to `k` coordinates, validated as continuous on `M` with every original denominator retained. The other fields use `k` variables. The equation is decided branchwise after exact composition, including distinct projection branches before and after repair. Branches with provably empty composed guards are removed before quotient evaluation; an inactive pole is not promoted to a failure, and an active pole is not canceled away.

On failure it returns the first counterexample in the declared bounded rational enumeration when one exists, with exact left/right values. Otherwise it returns an exact real-algebraic CAD cell and sample. No rational counterexample is promised for an ambient set without rational points.

The equation is a compatibility check with the supplied view map. `projected_legal_retraction` separately verifies that its restriction to `pi(M)` is a retraction onto `pi(C)`. Successful commutation with the certified global retraction proves this directly. Otherwise the verifier checks `R_view(pi(c))=pi(c)` on `C` and the quantified range obligation `forall x in M, exists c in C: pi(c)=R_view(pi(x))`. A noncommuting continuous map can therefore be identified as either a valid projected repair or a map that also fails these repair laws. This does not assert that the declared view `domain` equals `pi(M)`. The product-decomposition theorem in PROOFS.md requires both coordinate-view commutations and a Cartesian ambient domain; one projection alone does not force a product.

## 7. Conditioning, margins, and quantization

A margin record has exactly:

```text
{ id, poly, lower_bound, gradient_bound_squared, perturbation }
```

The last three fields are nonnegative rational strings. The engine checks `h>=0`, `h>0`, `h=0` feasibility, `h>=m` on `C`, and `sum_i (partial_i h)^2 <= B` on `M`. It certifies an attained zero infimum only from nonnegativity plus an exact legal zero. A positive function on an open domain does not automatically have a positive uniform margin; failure to certify the supplied bound leaves that question open in the report.

`quantization_safe=true` requires `m>0`, both bound proofs, and `B*epsilon² < m²`. It guarantees positive slack under Euclidean perturbations of norm at most epsilon whose straight segment stays in `M`. The metric is explicitly the declared polynomial slack. It is not silently called exact Euclidean distance to an arbitrary forbidden set. For `B>0`, `m²/B` is a certified squared safety-radius lower bound under that segment condition.

The optional `repair_frobenius_bound_squared=B` checks the rational Jacobian of every repair branch and proves `||DR||_F²<=B` on that branch. Continuity and finite semialgebraic subdivision then give a Lipschitz bound `sqrt(B)` along ambient straight segments. `FROBENIUS_BOUND_REFUTED` refutes this sufficient derivative bound; it does not refute a smaller operator-norm Lipschitz bound. For example, the planar identity has operator norm one and Frobenius norm squared two.

## 8. Continuous path-history witnesses

An optional history record has exactly `{id,path,base,observation}`. `path` is a piecewise rational map of one time variable to `n` candidate coordinates; `base` and `observation` are lists of candidate polynomials. Its domain is `[0,1]`.

The verifier checks the entire path's continuity and legality, evaluates both endpoints exactly, and records whether the base returns, whether the state changes, whether the observation changes, and whether the declared semantic polynomial values were preserved. A closed base with changed observation receives `OBSERVABLE_BASE_RETURN`.

This verifies a continuous history witness. It does not infer that `base` is a covering map, decide unbounded trace equivalence, or by itself establish a strict epistemic-class separation. The circle-squaring probe has an independent covering-space proof in PROOFS.md.

## 9. Pareto comparison

Both candidates must declare the same `contract` and have nonempty legal loci. Their cue/view identifiers and margin units must have the agreed cross-candidate meanings. The string equality checks this declaration; it does not prove semantic equivalence of two arbitrary interfaces.

The actual vector is:

| Coordinate | Preferred direction |
| --- | --- |
| `table_free` | True |
| `ambient_dimension` | Lower |
| `repair_valid` | True |
| `commuting_views` | Superset of certified IDs |
| `universal_cues` | Superset of certified IDs |
| `uniform_margin_bounds` | Each verified rational lower bound higher |
| `gradient_bounds_squared` | Each verified rational upper bound lower |

No weights or scalarization occur. A missing/failed numerical bound produces an unknown comparison and `unavailable`, not a fabricated tradeoff. Exact opposing advantages or incomparable certified sets produce `incomparable`. The other verdicts are `left_dominates`, `right_dominates`, and `equivalent`. Refuted-cue counts are descriptive and excluded: a larger search budget must not create a false quality penalty.

These are Pareto comparisons of verified guarantees. They are not optimal physical clearance measurements, empirical readability claims, or a reconstructed 21-coordinate finite-table profile. Unbounded epistemic equivalence does not acquire decidability by being renamed a quality coordinate.

## 10. `rational_cone/1`

Required fields are `schema`, `id`, `dimension`, `kind`, `target`, `equalities`, `nonnegative`, `nonzero`, `certificate`. All polynomial lists use that dimension, which need not be limited to two. `kind` is `nonnegative` or `infeasible`.

The certificate is exactly `{ideal,preorder,monoid_powers}`. An ideal term is `{index,multiplier}` referencing an equality generator. A preorder term is `{factors,squares}`: `factors` is a list of distinct nonnegative-generator indices; each square is `{weight,poly}` with nonnegative rational weight.

For `nonnegative`, `monoid_powers` is null and the checked coefficient identity is

`target = sum_i multiplier_i * equality_i + sum_S SOS_S * product_(j in S) nonnegative_j`.

For `infeasible`, `target=[]`, and `monoid_powers` lists one nonnegative integer per nonzero generator. Form `m=product_j nonzero_j^power_j` and check

`0 = ideal + preorder + m²`.

Since every retained nonzero generator is nonzero, `m²>0`; the identity contradicts equality-zero and generator-nonnegativity. The empty product is one. This is an exact rational Positivstellensatz verification rule. No completeness of rational-only SOS search is assumed. Native square observations synthesize this rule automatically; arbitrary cone jobs verify supplied exact identities.

## 11. Evidence records and output detail

Ordinary query records have `{dimension,formulas,cad}`. The decomposition fixes signs of every atom on every terminal cell. `cad` stores the projection polynomial lists at every level; parent/child links; cell dimensions and section/sector kinds; rational or ordered-real-algebraic samples; exact specialized polynomials; squarefree union polynomials; Sturm chains; rational isolating intervals; infinity signs; nullified indices; and terminal signs. Terminal `values` are the truth values of the query formulas. General quantified records add `kind="quantified"` and the ordered `quantifiers` suffix; their `cad` records truth on every free-variable cell. The relative-boundary route also admits the specialized tag `kind="relative_boundary_qe"`. The complete lifting tree remains available in either form.

Rational samples are rational strings. Real-algebraic samples are nested `real_algebraic` records with a defining polynomial, rational isolating interval, and polynomial coefficients denoting the selected field element. The defining polynomial can be reducible; identity means evaluation at the isolated selected root, not formal equality in a falsely declared irreducible quotient. An algebraic descriptor does not itself prove irrationality: a rational root may have been serialized this way.

Candidate results give nonemptiness evidence, every repair obligation, cue/warrant results, a drag or explicit bounded-search outcome, exact relative boundaries, view equations and witnesses, margins, optional derivative/history evidence, and the comparison vector. Free-proof results are specified below. Complete checked examples are the `probes/*.json` and corresponding `certificates/*.json`; these are data, not code-selected cases.

## 12. Automatic free-proof request schema

The following specification completes the `free_proof_synthesis/1` contract.

# Automatic free-proof synthesis protocol

## Entry point and scope

`synthesize_claim(spec, evidence)` is embedded after the exact algebra kernel and
`common.py`. `evidence` is an `Evidence` instance. The function returns a JSON
report and appends the exact CAD query to `evidence.queries`.

The input supplies only a claim and a finite substrate policy. It supplies no
constructed diagram, observation program, proof certificate, sample table, or
stratum partition. The synthesizer generates those data.

There must be at least one parameter. The total number of parameters and layout
variables must be a positive finite number. Every polynomial has exact rational coefficients;
there is no semantic bound on its finite degree. Constructor alphabets and the
observation wrapper depth are finite bounds supplied by the policy.

## Required input fields

All listed fields are required. Unknown fields are rejected.

| Field | Type and meaning |
|---|---|
| `schema` | Exactly `"free_proof_synthesis/1"` |
| `id` | Nonempty string; metadata only |
| `parameters` | Nonempty list of distinct nonempty variable names |
| `layout` | List of additional distinct nonempty variable names |
| `claim` | Exactly `domain` and `target` |
| `policy` | Exactly the six fields specified below |

The variable order is `parameters + layout`. No variable name or claim identifier
selects an algorithm.

`claim.domain` is a Boolean polynomial formula depending only on parameter
variables. `claim.target` has exactly `op` and `poly`; `op` is one of
`=`, `!=`, `<`, `<=`, `>`, or `>=`, and compares the polynomial to zero. The
target may depend on parameters and layouts.

### Rational polynomials and formulas

A rational is a canonical string such as `"0"`, `"-2"`, or `"3/7"`. Decimal
strings, numeric JSON coefficients, unreduced fractions, `"-0"`, and denominator
zero are invalid.

A polynomial is a list of terms
`[coefficient, exponent_1, ..., exponent_n]`. Coefficients must be nonzero;
exponents are nonnegative JSON integers, excluding Booleans. Terms must be
strictly lexicographically sorted by their exponent tuples, without duplicates.
The empty list denotes zero.

A formula is a JSON Boolean, an atom `{"op": relation, "poly": polynomial}`,
or `{"op": connective, "args": [...]}`. Connectives are `and`, `or`, `not`,
`implies`, and `iff`; the last three have arities one, two, and two. Empty
conjunction and disjunction mean true and false.

## Substrate policy

`policy` has exactly:

| Field | Required structure |
|---|---|
| `coordinate_grammar` | `constants`, `coefficients`, `max_terms` |
| `observations` | List of distinct native primitive names |
| `wrappers` | `operations`, `max_depth` |
| `gram` | Symmetric two-by-two matrix of sparse polynomials |
| `axioms` | List of records with exactly `id`, `formula` |
| `active_axioms` | List of distinct identifiers from `axioms` |

### Coordinate and point grammar

`coordinate_grammar.constants` and `.coefficients` are nonempty lists of distinct
canonical rationals. Both must explicitly include `"0"` and `"1"`. No implicit
numeric constant is added to these alphabets.

For `p` parameters, the generated coordinate polynomials are precisely

\[
c+\sum_{i=0}^{p-1} a_i\theta_i,
\qquad c\in\mathrm{constants},\quad a_i\in\mathrm{coefficients},
\quad |\{i:a_i\ne0\}|\le\mathrm{max\_terms}.
\]

`max_terms` is an integer between zero and `p`. The affine constructor has no
recursive coordinate production rule. Every ordered pair of generated coordinate
polynomials defines a point in the native coordinate plane. The native origin
is the point `(0,0)`. Points cannot read layout variables, target values, truth
values, or sign-oracle outputs.

The implementation enumerates every attainable expanded observation polynomial
and retains one permitted constructor program for each polynomial. It does not
enumerate every syntactically redundant program. This is sufficient because all
permitted observation wrappers preserve polynomial equality.

### Native observations

`observations` can select any subset of these names:

| Primitive | Polynomial denotation |
|---|---|
| `coord` | Either coordinate of a generated point |
| `orient` | `P_x Q_y - P_y Q_x`, the determinant of two generated vectors from the native origin |
| `quadrance` | `P^T G(layout) P` for a generated point-vector `P` |

`orient` is explicitly a two-vector determinant about the origin. It is not the
unrestricted three-point orientation predicate. Nevertheless, generated affine
coordinates permit curved observations such as `y-x^2`:
`det((1,x),(x,y)) = y-x^2`.

`gram` has two rows and two columns. Its entries are sparse polynomials in the
full variable arity, but their nonzero exponents may refer only to layout
variables. The off-diagonal entries must be exactly equal. With no layout
variables its entries are rational constants.

The underlying primitive is a symmetric quadratic measurement. Positivity of
`G` is not silently assumed. A policy that requires positivity expresses the
needed layout conditions in its ambient axioms. Removing those axioms leaves
the same polynomial constructors and measurements, permitting exact
countermodels with an indefinite quadratic measurement.

### Bounded observation wrappers

`wrappers.operations` is a list of distinct names from `square` and `neg`.
`wrappers.max_depth` is a nonnegative integer. Every sequence of at most that
many permitted unary wrappers can be applied to every native observation.

`square(v)` means `v*v`, and `neg(v)` means `-v`. A zero depth admits only native
observations. The input bound is finite; there is no unbounded grammar-search
claim and no numeric tolerance.

The strings `answer`, `oracle`, `target`, `claim_value`, `evaluate_target`,
`plot_answer`, and `post_hoc_plot` in either observation or wrapper declarations
produce `REJECTED_POST_HOC_PLOT`. They are explicit forbidden syntax. An unknown
operation name is malformed input, not evidence that the operation leaks the
answer. Failure to derive a target from the permitted finite grammar is instead
`REJECTED_NO_CONSTRUCTION` when the active claim is semantically true.

### Ambient axioms and active theory

Each axiom has a distinct nonempty `id` and a Boolean polynomial `formula`.
Axiom formulas depend only on layout variables. Axioms are sorted by identifier
for the output. Different identifiers can name logically equivalent formulas;
they remain distinct axiom choices for support analysis.

The parameter-only domain and layout-only ambient axioms keep the domain
separate from the substrate. For a subset `S` of axiom identifiers, admissible
assignments are exactly

\[
\Theta\times L_S,
\quad
\Theta=\{\theta:D(\theta)\},
\quad
L_S=\{\ell:\bigwedge_{a\in S}a(\ell)\}.
\]

Consequently, when both factors are nonempty, every parameter instance has an
admissible layout. The domain cannot encode a missing layout axiom.

`active_axioms` specifies the theory used for the requested verdict. The full
catalogue must also be consistent with the nonempty domain. An inconsistent
full catalogue is rejected, even when the chosen active subset is consistent.

## Search and proof route

`sy_catalogue` receives the parsed policy, parameter count, and total dimension.
It does not receive the target polynomial or target comparison. It enumerates
the coordinate alphabet, native observation values, and wrapper closure first.
Only afterwards does `synthesize_claim` look up the target's exact expanded
polynomial.

For orientation, the implementation first deduplicates products of coordinate
polynomials. Every determinant is a difference `ad-bc`; a retained affine pair
for each product provides a permitted pair of point-vectors for every such
difference. Deduplication therefore preserves all attainable polynomial values.
Wrapper search proceeds in increasing depth. Replacing a program by an equal
polynomial discovered at a smaller depth preserves all later square/neg values
and their depth bounds.

An exact polynomial match provides the premise-driven construction route. The
engine then expands the emitted observation program again and checks equality
with the target. Algebraic truth alone does not suffice for
`CERTIFIED_FREE_THEOREM`: the native construction match is also required.

For a square observation, possibly under outer negations, the report emits an
exact SOS identity and a complete `rational_cone/1` certificate. The generic
`check_cone_certificate` verifies it. A square identity proves nonnegativity; it
does not prove strict positivity. The independent complete CAD truth check
decides the requested comparison, including every zero stratum.

## Complete cell and support evidence

The engine constructs one sign-invariant CAD for the domain formula, target
formula, and every catalogue axiom formula. `evidence.queries[query]` stores that
query and the complete CAD tree, including projection polynomials, all root
sections, sectors, exact samples, and Sturm certificates.

The formula-value order for terminal cells is:

1. parameter domain;
2. target comparison;
3. each axiom in sorted identifier order.

`coverage.all_cell_ids` lists every terminal cell of ambient parameter/layout
space, including all dimensions. `domain_cell_ids` and `active_cell_ids` select
the domain and the domain intersected with active axioms. These lists refer to
IDs in the query's complete `cad.cells` array.

`coverage.strata` records each terminal cell's exact sample, dimension, original
CAD sign vector, domain truth, target truth, and axiom truths.
`active_assumptions_hold` means only the active axiom conjunction;
`active_admissible` additionally requires the parameter domain. A sign vector's
ordering is the terminal polynomial ordering in the referenced CAD query, not
the ordering of the formula list.

For every one of the `2^m` axiom subsets, the support table records:

| `status` | Exact meaning |
|---|---|
| `PROVES` | At least one admissible cell exists and every admissible cell satisfies the target |
| `COUNTERMODEL` | An admissible cell falsifies the target; an exact sample and all retained axiom truths are returned |
| `VACUOUS` | No admissible cell exists; this subset is not counted as a proof support |

Each row gives its complete admissible-cell and falsifying-cell ID lists. Its
`model` witnesses consistency when possible. Every failing nonvacuous subset has
a `countermodel`. The countermodel uses the same native constructors,
observation interpretation, and polynomial data as the original policy; it
satisfies every retained axiom.

`minimal_supports` lists every inclusion-minimal `PROVES` subset. A minimum
cardinality support is not substituted for the full family. The implementation
checks the complete subset lattice. These are semantic supports for the target
under the fixed policy; a free-theorem verdict additionally requires a native
construction.

## Verdicts

| Status | Conditions |
|---|---|
| `CERTIFIED_FREE_THEOREM` | Nonempty domain, consistent full catalogue, exact native construction match, and active subset proves the target |
| `COUNTEREXAMPLE` | An active admissible cell falsifies the target, without the following insufficient-substrate classification |
| `REJECTED_INSUFFICIENT_SUBSTRATE` | A native construction matches, the consistent full catalogue proves the target, and the active subset has an exact countermodel |
| `REJECTED_NO_CONSTRUCTION` | The active claim is true, but exhaustive finite-grammar search finds no exact observation match |
| `REJECTED_POST_HOC_PLOT` | The policy explicitly requests a forbidden answer/oracle operation |
| `REJECTED_INCONSISTENT_SUBSTRATE` | The domain is nonempty but the full ambient catalogue has no admissible layout |
| `VACUOUS` | The parameter domain is empty |

Forbidden operations are rejected before semantic certification. Empty domain
and inconsistent full catalogue take precedence over ordinary proof/refutation
statuses. A false target can be refuted without a matching native construction;
the algorithm does not withhold an exact mathematical counterexample merely
because construction search failed.

`boundary_only` has a precise limited meaning: at least one active counterexample
exists, and every falsifying CAD cell has dimension strictly below the maximum
dimension of the active domain. It does not claim that those cells belong to the
topological boundary of the parameter domain. Internal zero walls satisfy this
definition. No omitted supplied stratum is alleged, because the input contains
no supplied partition. Thus an irrational-root strict-inequality failure is a
`COUNTEREXAMPLE`, not a fabricated `REJECTED_INCOMPLETE_STRATA` diagnosis.

## Complete input examples

This input synthesizes an orientation-square proof of `(t^2-2)^2 >= 0`.
Replacing `>=` by `>` returns both exact irrational counterexample cells.

```json
{
  "schema": "free_proof_synthesis/1",
  "id": "square-example",
  "parameters": ["t"],
  "layout": [],
  "claim": {
    "domain": true,
    "target": {"op": ">=", "poly": [["4",0],["-4",2],["1",4]]}
  },
  "policy": {
    "coordinate_grammar": {
      "constants": ["0","1","2"],
      "coefficients": ["0","1"],
      "max_terms": 1
    },
    "observations": ["orient"],
    "wrappers": {"operations": ["square","neg"], "max_depth": 1},
    "gram": [
      [[["1",0]], []],
      [[], [["1",0]]]
    ],
    "axioms": [],
    "active_axioms": []
  }
}
```

The following input adds a layout-dependent quadratic measurement:

```json
{
  "schema": "free_proof_synthesis/1",
  "id": "weighted-square-example",
  "parameters": ["x"],
  "layout": ["lambda"],
  "claim": {
    "domain": true,
    "target": {"op": ">=", "poly": [["1",2,1]]}
  },
  "policy": {
    "coordinate_grammar": {
      "constants": ["0","1"],
      "coefficients": ["0","1"],
      "max_terms": 1
    },
    "observations": ["quadrance"],
    "wrappers": {"operations": [], "max_depth": 0},
    "gram": [
      [[["1",0,1]], []],
      [[], [["1",0,1]]]
    ],
    "axioms": [
      {"id": "nonnegative_measurement", "formula": {"op": ">=", "poly": [["1",0,1]]}}
    ],
    "active_axioms": ["nonnegative_measurement"]
  }
}
```

The second input is certified with the unique minimal support
`["nonnegative_measurement"]`. Setting `active_axioms` to `[]` produces
`REJECTED_INSUFFICIENT_SUBSTRATE` with an exact assignment satisfying the retained
empty axiom set and falsifying `lambda*x^2 >= 0`.

For `(y-x^2)^2 >= 0`, use parameters `x,y`, no layouts, constants and coefficients
`["0","1"]`, `max_terms: 2`, observation `orient`, wrapper `square` of depth one,
the constant identity Gram matrix in two-variable arity, and target polynomial
`[["1",0,2],["-2",2,1],["1",4,0]]`.

## Completeness and limitations

The search is complete for exact polynomial denotations generated by the stated
finite coordinate alphabet, native observations, and wrapper depth. The CAD
decision and support lattice are complete for the admitted finite-dimensional
rational semialgebraic declarations. Neither statement asserts that every true
mathematical claim has a construction in this grammar or in an arbitrary
substrate.

There is no fixed positive-dimension or polynomial-degree cutoff. Unsupported
syntax raises `Unsupported` where specified, or is rejected by the strict input
parser; a syntactic rejection is not a mathematical refutation. Large finite alphabets, wrapper depths, axiom catalogues, or input
degrees can exhaust computation resources. A timeout is INCONCLUSIVE; it is not
grammar exhaustion and must not produce an exhaustive-search claim.

The automatic identity route synthesizes square SOS identities. The separate
generic rational cone verifier can check broader supplied ideal/preorder/monoid
certificates; this module does not claim complete automatic Positivstellensatz
proof search. Algebraic samples are exact; they are not promised to be minimal
rational counterexamples.

Focused replay commands:

```bash
python3 -I tests/synthesis_tests.py
python3 -I -O tests/synthesis_tests.py
```

This module has 15 tests, included in the integrated suite, covering curved/root/weighted
examples, a forbidden oracle, grammar exhaustion, inconsistency, vacuity,
nonuniform-cardinality minimal supports, target-independent search, and the
parameter/layout dependency restrictions.


# Metric and observation extension schemas


These declarations extend `symbolic_candidate/1`. The legal formula `C` and
task-polynomial tuple `T` are those of the candidate. Each optional field is a
list of records with distinct nonempty `id` strings:

| Candidate field | Entry schema | Auditor |
|---|---|---|
| `slack_infima` | `{id,poly,exact_infimum?}` | `audit_slack_infimum` |
| `observation_audits` | `{id,observations}` | `audit_observation_adequacy` |
| `quantizers` | `{id,pieces}` | `audit_quantizer` |
| `task_separations` | `{id,squared_distance,lower_bound_squared,exact_infimum?}` | `audit_task_separation` |

All polynomials use the main sparse canonical rational format. No extra fields
are accepted in these records. No floating-point number, executable callback,
or state table is accepted. `exact_infimum`, when present, is Boolean and
defaults to `false`. The exact zero-versus-positive classification is performed
regardless of that option; the option additionally requests the value of a
nonzero infimum and its attainment status.

## 1. Polynomial slack infima

A complete entry for the polynomial `h(x)=x` is:

```json
{"id":"edge","poly":[["1",1]],"exact_infimum":true}
```

`poly` has the candidate's `n` variables. The auditor checks nonemptiness,
nonnegativity, strict pointwise positivity, and zero attainment on the entire
legal locus. On a nonempty nonnegative domain it decides whether the infimum
is zero, including a zero that is never attained, or is strictly positive.

| `status` | Meaning |
|---|---|
| `EMPTY_DOMAIN` | No legal state; no finite infimum or positive-separation claim is made |
| `NOT_NONNEGATIVE` | A legal state has negative polynomial value |
| `ZERO_INFIMUM_ATTAINED` | The polynomial is nonnegative and a legal state has value zero |
| `ZERO_INFIMUM_UNATTAINED` | Every legal value is positive, but values approach zero |
| `POSITIVE_INFIMUM` | Some strictly positive uniform lower bound exists |

`domain_nonempty`, `nonnegative`, `pointwise_positive`, and `zero_attainment`
refer to complete CAD evidence. `zero_infimum_certified` is a Boolean.
`uniform_positive_bound.exists` is `null` on an empty domain, `false` when no
positive uniform bound exists, and `true` otherwise. A positive result supplies
an exact bound witness or an already verified positive lower-bound proof.

The general zero-infimum query is

`forall epsilon exists x: epsilon<=0 OR (C(x) AND h(x)<epsilon)`.

Its exact negation proves the positive-bound alternative. An attained zero
provides a direct proof. A proposed minimum obtained from a rational CAD
witness is accepted only after an additional universal lower-bound proof.

With `exact_infimum=true`, `infimum` is one of:

- `{kind:"finite",value,...}`, where `value` is a rational string or an ordered
  real-algebraic descriptor and `attainment` has an exact existential verdict;
- `{kind:"unbounded_below",value:null,...}` for a nonempty domain with no lower
  bound;
- `{kind:"empty_domain",value:null,...}` for an empty domain.

A finite value can be certified by a matching lower bound and attaining state,
by the proved zero-infimum condition, or by a fresh quantified decomposition of
the set of lower bounds. In the latter case, attainment is checked on every
terminal cell above the isolated infimum section in that same decomposition.

## 2. Observation adequacy and factorization

A complete entry comparing the observations `(x,x^2)` with the candidate's task
tuple is:

```json
{"id":"position-and-square","observations":[[["1",1]],[["1",2]]]}
```

`observations` is a list of polynomials in the `n` candidate variables. The
empty list denotes a constant observation tuple. The result checks both
directions, over all legal state pairs:

| Result | Exact condition |
|---|---|
| `task_factors_through_observation` | `O(x)=O(y) -> T(x)=T(y)` |
| `observation_factors_through_task` | `T(x)=T(y) -> O(x)=O(y)` |
| `same_equivalence_relation` | Both implications hold |

A failed implication includes an exact pair, its CAD cell, and the equality
truth values. Coordinates are ordered as the left state followed by the right
state. Rational and algebraic pairs are both valid countermodels.

These implications characterize functions on the attained images. Their
graphs are semialgebraic. A polynomial inverse, continuous inverse, or a
particular constructor expression for the factor is not asserted. For an
empty legal domain, the result is `EMPTY_DOMAIN`; the implication flags record
their logically vacuous truth.

## 3. Finite threshold quantizers

A complete sign quantizer on one candidate coordinate is:

```json
{
  "id":"sign",
  "pieces":[
    {"when":{"op":"<","poly":[["1",1]]},"label":"0"},
    {"when":{"op":">=","poly":[["1",1]]},"label":"1"}
  ]
}
```

`pieces` is a nonempty finite list. Each piece has exactly `when` and `label`.
Labels are canonical rational strings, used as exact finite output values.
Guards are arbitrary quantifier-free polynomial formulas in the candidate
coordinates. Strict inequalities and half-open threshold conventions are
allowed. The continuity requirement for repairs does not apply to quantizers.

Pieces with the same label are grouped by disjunction. The auditor proves:

1. Every legal state satisfies at least one grouped guard.
2. No legal state satisfies guards with different labels.
3. For a valid quantizer, every legal pair with equal labels has equal task
   values.

Failures of the first two conditions give `INVALID_QUANTIZER` and an exact
coverage or determinism counterexample. A valid quantizer with a task collision
gives `TASK_COLLISION`, with exact left/right states and their equal labels.
Otherwise the status is `TASK_ADEQUATE_QUANTIZER`, except that an empty legal
domain is explicitly `EMPTY_DOMAIN`.

This declaration defines a quantized modality on candidate coordinates. It
does not automatically claim that its output is a function of a separately
declared restricted raw observation `O`. Such a claim would additionally
require `O(x)=O(y) -> Q(x)=Q(y)` or a declaration in observation coordinates.
Label equality has no implicit numerical error tolerance.

## 4. Task separation

A complete squared Euclidean separation entry for a one-dimensional candidate
is:

```json
{
  "id":"task-clearance",
  "squared_distance":[["1",0,2],["-2",1,1],["1",2,0]],
  "lower_bound_squared":"0",
  "exact_infimum":true
}
```

The distance polynomial has `2n` variables: the left state first, then the
right state. The declared lower bound is a nonnegative rational string. The
audited domain is exactly

`D = {(x,y): C(x) AND C(y) AND T(x)!=T(y)}`.

The auditor verifies the supplied lower bound on `D`, checks nonnegativity on
all legal state pairs, and applies the infimum audit to `D`. If no task-distinct
pair exists, the status is `NO_TASK_DISTINCT_PAIRS`; no finite separation value
is assigned and positive-uniform existence is reported as inapplicable.

An exact identity with `sum_i (x_i-y_i)^2` receives
`distance_kind="squared_euclidean"` and a checked rational SOS certificate.
Another polynomial is a `declared_polynomial_quantity`; its nonnegativity and
separation bounds are checked, but arbitrary metric axioms are not asserted.
A negative legal pair gives `INVALID_SQUARED_DISTANCE`. The nested
`infimum_analysis` still states the exact properties of the task-distinct
domain.

A verified positive supplied lower bound directly refutes zero infimum. An
attained zero directly certifies it. In one dimension, a legal interval and a
nonconstant task polynomial certify arbitrarily close task-distinct states for
squared Euclidean distance. Remaining cases use the full real-field epsilon
query. These are proved reductions; the result never treats failed witness
search as a nonexistence proof.

## 5. Evidence and implementation contract

The extension is embedded after the exact kernel and common symbolic layer.
Its public functions receive the parsed legal formula, parsed task polynomial
list where applicable, dimension, and shared `Evidence` instance. They add
ordinary CAD or quantified CAD records to that instance.

`Evidence.quantified(f,n,quantifiers)` binds the stated variable suffix in
outer-to-inner order. Pair audits use up to `2n` variables. The general
infimum and exact lower-bound queries use one additional variable, hence up
to five for planar task separation. Every terminal stratum is retained.
Resource exhaustion is `INCONCLUSIVE`; finite polynomial input is not made
undecidable by allowing an unbounded degree.

The standalone checker recomputes these audits, their witnesses, and all
evidence. The extension has no sibling import, floating-point literal, or
`assert` statement.


# Declared gesture-family schemas


## Input

`symbolic_candidate/1` accepts optional `gesture_families`, a list of records with
distinct nonempty `id` strings. Each record has exactly these required fields:

| Field | Meaning |
|---|---|
| `id` | Identifier used only for metadata and references |
| `parameters` | List of distinct nonempty control names; may be empty |
| `domain` | Exact Boolean polynomial formula in the control variables |
| `path` | Nonempty closed-piece rational map from controls and time to the ambient state |

Optional fields `base` and `observation` must appear together. Each is a nonempty
list of exact ambient-state polynomials. They request automatic endpoint
base-return and observation-change analysis.

For `k` controls and an `n`-coordinate state, every polynomial in `domain` has
arity `k`; every guard, numerator, and denominator in `path` has arity `k+1`.
The order is the listed controls followed by time. The time domain is always
`0 <= t <= 1`. Each branch has exactly `when` and `value`, with `value` an array
of `n` polynomial or rational-coordinate expressions. A rational coordinate has
exactly `numerator` and `denominator`.

Rationals, sparse polynomial sorting, Boolean formulas, and closed branch guards
follow the candidate schema. Guard atoms use only `=`, `<=`, or `>=`, combined
with `and` and `or`. Denominator nonvanishing is checked separately; cancellation
does not remove an original denominator obligation. A zero-control domain can
be a Boolean or a formula in zero-variable constant polynomials. A term with
nonzero variable arity is invalid there.

There is no ambient-dimension or control-count truncation in this extension.
All dimensions, expressions, and declaration lists must be finite. Large
projection problems can exhaust time or memory; completion is not replaced by
sampling or a dimension-dependent approximation.

The family denotes `gamma(u,t)`. Its initial state is `gamma(u,0)`. It is not an
undeclared state-action map with an additional initial-state argument. A source
state can be included among the controls when the declared path requires it.

## Complete family example

The following family is for a candidate with two state coordinates. It commands
vertical paths with control `u` in the unit interval. The base projection is the
first coordinate and the observation is the second coordinate.

```json
{
  "id": "vertical_command",
  "parameters": ["u"],
  "domain": {
    "op": "and",
    "args": [
      {"op": ">=", "poly": [["1",1]]},
      {"op": ">=", "poly": [["1",0],["-1",1]]}
    ]
  },
  "path": [
    {"when": true, "value": [[["1",1,0]], [["1",0,1]]]}
  ],
  "base": [[["1",1,0]]],
  "observation": [[["1",0,1]]]
}
```

A fixed parabolic path uses no controls:

```json
{
  "id": "parabolic_command",
  "parameters": [],
  "domain": true,
  "path": [
    {"when": true, "value": [[["1",1]], [["1",2]]]}
  ]
}
```

`probes/09-declared-gesture-families.json` is a complete candidate bundle. It exercises the parabolic
path, a stationary family at a state-cue boundary, an actual parameterized wall
crossing, and a nonconstant projected-base return.

## Public function

```python
audit_gesture_families(items, ambient, legal, semantics, cues, n, height, evidence)
```

`ambient` and `legal` are normalized formulas. `semantics` is a list of parsed
ambient polynomial dictionaries. `cues` is the original candidate cue-record
list; each predicate is parsed in ambient arity. `height` is the declared finite
rational-control search bound. The function returns one report per family,
sorted by family identifier.

The extension uses `Evidence.cad` in arbitrary positive finite dimension and
`Evidence.quantified` with an ordered quantified suffix. Both retain full exact
CAD evidence. There is no CLI, import, floating-point arithmetic, or `assert`
statement in `gesture_extensions.py`.

## Validity and preservation

Every nonempty declared control domain is checked universally over
`domain(u) and 0 <= t <= 1` for:

1. Branch coverage, every original denominator's nonvanishing, and equality of
   branch values on overlaps.
2. Membership in the declared ambient set and legal set.
3. Constancy of every task polynomial relative to its initial value at `t=0`.

The first two items define **geometric validity**. Closed finite branches and
overlap equality prove continuity, including continuity jointly in controls
and time on the declared domain. Task preservation is a separate property.

The report status is one of:

| Status | Meaning |
|---|---|
| `VALID_GESTURE_FAMILY` | Nonempty control domain and all-time geometric validity |
| `INVALID_GESTURE_FAMILY` | A universal coverage, pole, overlap, ambient, or legal obligation fails |
| `EMPTY_CONTROL_DOMAIN` | No real control tuple satisfies the domain |

`validation` records `continuous_map`, `ambient`, `legality`, and
`task_preservation` evidence. A geometrically invalid family is rejected as a
declared family; the auditor does not silently replace its control domain by a
valid subset. Task-changing geometrically valid families remain available for
commanded-event analysis.

## Exact cue refutation

For every candidate cue, `refutations` decides whether there is a control tuple
whose complete commanded path:

- starts with the cue true at `t=0`;
- ends with the cue false at `t=1`;
- preserves every task polynomial for every allowed time.

If task preservation holds for the whole family, the remaining query is an
ordinary control-space CAD. Otherwise the control-space query retains an exact
universal time quantifier. It therefore searches the task-preserving controls
even when other members of the family change task values.

Each result records `exists`, the exact control-cell evidence,
`control_witness`, and `rational_instance`. The control witness may have
algebraic coordinates. If bounded rational search succeeds, `rational_instance`
gives rational controls, the instantiated rational path, exact endpoint states,
and its all-time task-preservation proof. A failed bounded rational search does
not negate a positive exact existential query.

The query concerns the entire command interval. It does not silently add
arbitrary prefixes or reparameterized subpaths to the declared family. Such
paths can be declared by additional control variables or additional families.

## Commanded event loci

`commanded_events` gives one report per cue with:

- `parameter_time_locus`: every control/time pair at which the cue has an
  opposite value at arbitrarily close allowed times **with the same control**;
- `state_locus`: the exact image of that locus under the declared path.

Task preservation is not required for an event. A task-changing legal command
can cross a qualitative wall.

The event definition is relative to `[0,1]`, so endpoints are included whenever
their one available side has the opposite cue truth. An isolated equality or
tangential-contact time is included if its cue truth differs from nearby times.
A stationary path has no commanded events, even when its state belongs to the
state-space boundary of a cue.

The generic implementation determines one-sided signs from the first nonzero
time derivative of each polynomial atom. A vanishing full time-derivative list
means the specialized polynomial is identically zero. Boolean composition and
strict endpoint availability tests give an exact finite event formula. Its
complete CAD uses `k+1` control/time variables. A direct neighborhood-quantifier
implementation is retained as a reference and is tested at small arity.

### Exact image methods

| `state_locus.method` | Exact construction |
|---|---|
| `empty_event_image` | The parameter/time event locus is empty |
| `fixed_path_finite_image` | The path is control independent; evaluate each exact event time |
| `injective_affine_image` | Map the event strata through a path with a verified rational affine left inverse |
| `commanded_state_locus_QE` | Eliminate the existential control/time variables from the event formula and exact rational graph |

The affine method reports its selected rows, inverse matrix, affine inverse
coordinates, and verified composition identity. It therefore preserves the
dimension and disjointness of its source strata. The generic image query uses
`n+k+1` variables and has only the control/time existential suffix.

A fixed-path result is a finite singleton cover. Different event times can map
to the same state. Identical serialized states are deduplicated, but no claim of
complete algebraic point deduplication is made. The union is exact and its
dimension is zero when nonempty. Generic QE results are disjoint CAD cells.

Every state result reports `complete`, `dimension`, `legal_dimension`, all
`strata`, and `codimension_one_strata`. Empty loci have dimension `-1`.
Each stratum retains its exact state sample and dimension. Algebraic descriptors
can denote rational values; descriptor type does not establish irrationality.

`relative_codimension` means the global semialgebraic dimension of the legal set
minus the stratum dimension. It is not an intrinsic local-codimension claim for
a legal set of mixed local dimensions. Higher-codimension event strata remain
in the output.

## Automatic base-return and memory witnesses

When `base` and `observation` are declared, `memory` decides whether some complete
command has equal projected-base endpoints and different observation endpoints.
No supplied history certificate or selected control instance is required.

A positive result has status `OBSERVABLE_BASE_RETURN`, an exact control witness,
and an instantiated rational witness when the bounded search finds one. The
instance lists base and observation values at both endpoints.

Task preservation is recorded separately:

- `task_preserving_return` decides whether a base-return witness exists whose
  entire path preserves the task;
- a rational instance includes its actual task-preservation proof, which can be
  false for an unrestricted base-return witness.

An observable base return obstructs the observation being a single-valued
function of the declared base at those endpoints. It does not by itself assert
a covering-space action, holonomy group, or a particular epistemic-level
separation. Arbitrarily many command repetitions are outside this finite-family
audit.

## Verification

```bash
timeout 30s python3 -I tests/gesture_extension_tests.py
timeout 30s python3 -I -O tests/gesture_extension_tests.py
```

Both isolated modes passed 17 tests. The complete probe bundle executed in
approximately one quarter of a second in the development environment and
generated 29 exact evidence queries. Timings are recorded execution observations,
not complexity bounds. The previously attempted four-variable direct
neighborhood test was interrupted for excessive runtime; it was replaced by the
proved finite-jet reduction and is not reported as a passing run.


For a finite family catalogue, the commanded state event locus is the union of the reported per-family loci. Different families may contribute overlapping sets; a disjoint union is not asserted. At the candidate cue level, `family_refutations` refers to the successful exact family reports, `family_refutation_search_complete` records validity of the full declared catalogue, and `REFUTED_BY_DECLARED_GESTURE_FAMILY` identifies a successful family refutation when no built-in drag was returned.
