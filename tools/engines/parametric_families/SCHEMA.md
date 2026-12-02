# Indexed-family specifications and certificates

## 1. Contract and entry points

`engine.solve(spec)` produces a finite mathematical certificate. `checker.verify(spec, cert)` returns `True` if every reported conclusion and proof is accepted, and raises `ValueError` otherwise. The checker imports no synthesis code. Both command-line programs accept UTF-8 JSON files:

```bash
python3 engine.py input.json -o certificate.json
python3 checker.py input.json certificate.json
```

The engine exits with code 2 for malformed specifications. The checker prints `verified` and exits with code 0 for an accepted certificate, or reports rejection and exits with code 1. A verified **refutation** remains a refutation; certificate acceptance does not turn a false mathematical claim into a true one.

Input has this shape:

```json
{
  "version": 1,
  "start": 1,
  "claims": [
    {"id": "identity", "kind": "relation", "lhs": "(n+1)**2", "op": "eq", "rhs": "n**2+2*n+1"}
  ],
  "comparisons": []
}
```

`start` defaults to 1 and is a positive integer. `comparisons` defaults to an empty list. Claim IDs are distinct nonempty strings. Comparison IDs are distinct nonempty strings in their separate list. IDs and optional descriptions have no mathematical effect. Construction tags select rules, never named subject domains.

Parameters documented as integers must be JSON integers, not Boolean values, decimal literals or numeric strings. Algebraic expressions are strings. Input floating-point numbers are rejected. Output Boolean and null values are verdicts, not arithmetic values. Coefficients and evaluated rational numbers are exact strings such as `"-3/7"`.

Malformed typed syntax raises `ValueError`. A well-formed constructor outside its admission conditions reports `status: unsupported`. This is different from a proved obstruction or refutation. Unknown string-valued construction tags are unsupported. A polynomial encoder or native operation with a variable divisor is malformed in its declared polynomial grammar; it is not an unsupported certificate.

## 2. Expressions, scalars and domains

Rational expressions use integer literals, the variable `n`, unary signs, `+`, `-`, `*`, `/`, parentheses, and `**` with a nonnegative integer literal exponent. Division is exact. No arbitrary function calls, attributes, indexing, decimal literals or evaluation of Python code are permitted. Polynomial map expressions admit the specified coordinate variables as well, and division only by expressions that are nonzero constants.

The written expression's domain is retained. For example, `(n**2-4)/(n-2)` is undefined at 2, even though its value elsewhere is `n+2`. So are `1/(1/(n-2))` and `(1/(n-2))**0`. Cancellation does not fill a pole. Each division records the domains of its arguments and the nonvanishing numerator of its divisor.

Profile scalars have four forms:

| JSON form | Meaning |
|---|---|
| `"n*(n+1)/2"` | Rational expression in the index |
| `{"ceil_log": [2, "n+1"]}` | Least integer `h >= 0` for which `2**h >= n+1` |
| `{"exp": 2}` | `2**n` |
| `{"ceil_div": ["n", 3]}` | Ceiling of the inner scalar divided by 3 |

Logarithm and exponential bases are integer constants at least 2. A ceiling divisor is a positive integer. `ceil_log` is a clipped ceiling logarithm: its value is zero on positive arguments at most one. It is not evaluated using a floating logarithm.

An input word length is either an integer-valued polynomial at least 1, a ceiling logarithm of an integer-valued polynomial at least 2, or `{"exp": b}`. Ceiling division is an output constructor for read depth. Other mixtures of these scalar operators are not an input decision language.

An integer-valued polynomial admission checks that every forward difference `Delta**j p(start)` is integral. A separate exact sign proof establishes the required lower bound for every integer index. This admits `n*(n+1)/2` and rejects `n/2`. Polynomial admission does not simplify variable-divisor expressions into this class: `n**2/n` belongs to the rational relation language, but not the polynomial count grammar.

## 3. Certificate envelope and common proof data

The certificate has exactly `version`, `start`, `claims`, and `comparisons`. Claim records follow input order and have exactly `id`, `kind`, `result`, and `proof`. Comparison records have `id`, `result`, and `proof`.

An unsupported result has `{"status":"unsupported","reason":"..."}` and an empty proof. The reason is explanatory text. The checker independently establishes that the constructor or comparison is outside its supported class; it does not accept an arbitrary downgrade of an admitted claim.

A **relation result** has these fields:

| Field | Meaning |
|---|---|
| `status` | `proved` if true everywhere; otherwise `refuted` or `undefined` according to the first failing index |
| `least_failure` | First index whose value is not true, or null |
| `intervals` | Maximal consecutive ranges `{lo, hi, value}`, with inclusive endpoints, null infinite endpoint, and true/false/null value |
| `eventual_from` | Start of the final maximal interval |
| `eventual_value` | Its true/false/null value |

A **relation proof** is `{cutoff, signs, tail_sign}`. The signs list gives -1, 0, 1 or null for each index from `start` through `cutoff-1`, where the difference is left minus right. `tail_sign` is the sign at every index from the cutoff onward. The producer uses Cauchy root bounds. Independently, the checker expands each relevant polynomial at `n=cutoff+t`: a nonzero constant coefficient and coefficients of its sign establish nonvanishing and the same sign for all `t>=0`. It checks numerator, denominator and all domain guards. It then reconstructs the entire truth partition and least index. The cutoff is not asserted to be the least onset.

A **relation pack** is `{result: relation_result, proof: relation_proof}`.

A **polynomial admission** is `{kind:"polynomial", forward_differences:[rational_strings], minimum:integer, range:relation_pack}`. The range proves the parameter is at least `minimum`. Constructive proofs group admissions by parameter name under `admission`, for example `{"count": ...}`. Logarithmic length admission is `{kind:"ceil_log",base:b,argument:polynomial_admission}`; exponential length admission is `{kind:"exp",base:b}`.

A **profile** maps `d`, `cost`, `B`, `C_P`, `margin`, and `viewport_min` to scalars. The units are specified by each construction below. `growth` maps the same fields to one of:

- `{kind:"power",degree:k}`: a positive quantity of order `Theta(n**k)`;
- `{kind:"power",degree:k,sign:-1}`: eventually negative, with absolute value of that order;
- `{kind:"log"}` or `{kind:"exp",base:b}`;
- `{kind:"zero"}`: identically zero.

Negative residual margins are reported as failures of the interactive budget, never as positive conditioning. The residue construction separately identifies growth of nominal formulas without a feasible infinite tail.

## 4. Claim types

### `relation`

Required fields are `lhs`, `op`, and `rhs`. The operator is one of `eq`, `ne`, `lt`, `le`, `gt`, or `ge`. The result and proof are exactly the relation result and relation proof above. This is a complete decision procedure for the admitted univariate rational syntax, including its written domains.

### `recurrence`

Fields are rational strings `closed`, `initial`, `multiplier`, and `increment`. They assert that the supplied closed form solves

`a(start) = initial(start)` and `a(n+1) = multiplier(n)*a(n) + increment(n)`.

The result has `status`, `least_failure`, `base_value`, `base_expected`, and `step`. Base values are evaluated rational strings or null. `step` is the relation result for the displayed recurrence identity after substitution. The proof is `{step: relation_proof}`. A bad base first fails at `start`; after a correct base the first failed step at `j` gives first failure at `j+1`. Undefined inputs are reported as undefined obligations. The procedure verifies a given formula; it does not discover closed forms for arbitrary recurrences.

### `left_inverse`

`forward` and `inverse` are lists of polynomial strings. If their lengths are `d` and `k`, forward coordinates use `n,x0,...,x[k-1]`; inverse coordinates use `n,y0,...,y[d-1]`. An empty list is permitted for a zero-dimensional tuple.

The result has `status`, `faithful`, `least_failure`, and `witness`. If every residual `inverse(forward(x))[i]-x[i]` is zero, faithfulness is true and the witness is null. Otherwise faithfulness is **null**, not false: only the proposed inverse is refuted. The witness is `{n,x:[integers],coordinate:integer,residual:rational_string}` at the least index with a nonzero residual polynomial.

The proof has `residuals`, one normalized term list per source coordinate. A term is `{coefficient:rational_string,powers:{variable:positive_exponent}}`; the empty power map denotes a constant and an empty term list denotes zero. The checker recomputes substitutions and coefficients, verifies the witness, and checks all preceding specializations. A degree bound proves that this finite search terminates.

### `local_algebra`

Fields are `alphabet:q`, `operations`, and `laws`. `q>=2`. Each operation name maps to `{arity:positive_integer,expr:polynomial_string}` in variables `x0,...`. Its formula has no index `n`. There is no coordinate index or source-state lookup.

Each law is `{id,variables:[distinct_names],lhs,rhs}`. Law terms use only these variables, alphabet integer constants, and applications of declared operations. For example `join(a,meet(a,b))` is a native term; `meet(a+2,b)` is not. Arithmetic belongs in operation definitions. Closure ensures every intermediate native argument is legal.

The result has `status`, `closed`, `laws`, and `induction`. Each law result is `{id,holds,witness}`; a failing witness gives `arguments`, `lhs`, and `rhs`. The induction record is `{base_dimension:0,step:"append_coordinate",all_dimensions:boolean}`. Its Boolean is true exactly when closure and all declared laws hold.

The proof supplies `operation_values`, mapping names to all rational evaluations in lexicographic alphabet-tuple order, and `law_values`, mapping law IDs to all left-minus-right values in variable-tuple order. The checker recomputes them all. These finite local facts discharge the append-coordinate induction rule at every word length. If closure fails, the law values are diagnostic evaluations of the candidate polynomials, not native-law certificates.

### `word`

Fields are `alphabet:q`, `length:scalar`, `parallel:b`; optionally `algebra` refers to a preceding local-algebra claim with the same alphabet. Semantic and native states are exactly all length-`m(n)` words on `0,...,q-1`. The encoder is the identity. The task recovers the entire word using at most `b` coordinate observations per round. Each coordinate has `q` possible answers.

The profile is `(m,m,0,ceil(m/b),1/2,q-1)`. Cost counts materialized native coordinates. The viewport side uses native unit letter spacing. Both dimension and rounds have matching capacity lower bounds. The result has `status:"proved"`, `faithful:true`, `profile`, `growth`, `lower_bounds:{dimension,rounds}`, `absorbed_laws`, `rejected_laws`, and `law_status`.

`law_status` is `not_requested`, `proved`, or `partial`. Under closure, a false local law produces `{id,least_failure:start,constant_letters:assignment}` in `rejected_laws`: repeat each indicated letter across its length-`m(start)` variable word. This gives the least parameter counterexample without materializing an exponential witness. Failure of one law does not erase a separate valid law. A nonclosed referenced algebra makes this word contract unsupported.

Proof fields are `rule:"alphabet_capacity"`, `admission:{length:...}`, `induction:"append_coordinate"`, and `algebra` equal to the referenced ID or null.

### `residue_code`

Fields are `count`, a positive integer-valued polynomial, and `slots`, a positive integer. States are `0<=i<count(n)`; the specified encoder is `i mod slots` on the integer strip `0,...,slots-1`. Faithfulness and the equality cue hold exactly when `count<=slots`.

The result has `status`, `faithful` as a complete relation result, `least_failure`, `witness`, `profile`, `growth`, `profile_scope:"faithful_indices"`, and `growth_scope`. On failure the collision witness is `{n,i:0,j:slots,image:0}`. The profile is `(1,count,0,1,1/2,slots-1)` on faithful indices. Its half-unit radius is a guarantee, not an exact optimum for a singleton. The declared strip counts every slot.

`growth_scope` is `eventually_faithful_scheme` if faithfulness has a true tail; otherwise it is `nominal_formulas_only`. In the second case no asymptotically feasible carrier is certified. Proof fields are `rule:"pigeonhole_residue"`, `admission:{count:...}`, and `capacity:relation_proof`.

### `grid`

Fields are `side`, an integer-valued polynomial at least 2; `axes:D>=1`; `width`, a rational expression positive at every index; `error`, a nonnegative rational expression; and `parallel:b>=1`. Native sites are

`width/(side-1) * (i0,...,i[D-1])`, where each integer `ij` ranges from 0 through `side-1`.

The task recovers a site by exact coordinate observations, each with `side(n)` possible answers. The metric is the maximum norm. The declared perturbation radius is closed.

The result has `status:"proved"`, `faithful:true`, `profile`, `growth`, `count`, `delta`, `task_radius`, `grid_margin`, `clearance`, `viewport_bound_kind:"strict_infimum"`, `lower_bounds`, and `packing_witness`. Here count is `side**D`, delta is `width/(side-1)`, task radius is `delta/2`, and grid margin is `delta/2-error`. `clearance` decides grid margin `>0` at every index.

The profile is `(D,D*side**D,0,ceil(D/b),grid_margin,2*error*(side-1))`. The last value is an **infimum** for strict clearance. It is not attained at equality. `lower_bounds` gives the optimal attainable separation in the specified cube and the viewport infimum.

At the first failed clearance, `packing_witness` gives `n`, `first`, `second`, `midpoint`, and `error`, all coordinates exact rational strings. The first two sites are adjacent along one axis; their midpoint is in both permitted closed error balls. Otherwise it is null.

Proof fields are `rule:"linfinity_grid_packing"`, `admission:{side:...}`, `checks:{width:relation_pack,error:relation_pack}`, and `clearance:relation_proof`. Translation to a viewport `[L,U]**D` replaces width by `U-L` and changes no distances.

### `simplex`

Fields are `vertices`, an integer-valued polynomial at least 2, and `ambient`, a nonnegative integer. The task preserves all barycentric mixtures of `vertices` affinely independent semantic vertices. The minimum affine dimension is `vertices-1`.

Result fields are `status`, `minimum_dimension`, `feasible` as the exact relation result for dimension `<=ambient`, `least_failure`, and `obstruction`. The last is null or `{n,required,available}`. The constructive witness is the origin and distinct standard basis vectors whenever the dimension fits. Linear dependence proves the obstruction for every proposed affine encoder beyond that bound.

Proof fields are `rule:"affine_rank"`, `admission:{vertices:...}`, and `dimension:relation_proof`. This decides the specified affine task, not arbitrary nonlinear embeddings.

### `reversal_wiring`

`wires` is a positive integer-valued polynomial `k(n)`. The contract prescribes continuous horizontally monotone wires with reversed endpoint order. Burden counts pair-crossings, including each pair at a multiple meeting.

Result fields are `status:"proved"`, `crossings:k*(k-1)/2`, `zero_crossings` as a relation result, `growth`, and `lower_bound`. Pairwise order reversal proves the lower bound; successive adjacent swaps give a rational piecewise-linear construction attaining it. Proof fields are `rule:"pairwise_order_reversal"`, `admission:{wires:...}`, and `zero_crossings:relation_proof`. This is not an unrestricted graph-crossing-number solver.

### `zoom`

Fields are a positive integer-valued polynomial `count`, `branching:F>=2`, and `leaf_capacity:P>=1`. Each navigation step has at most `F` distinguishable outcomes; a terminal page exposes at most `P` states. Depth is exactly `ceil_log_F(count/P)` with the clipped convention above.

Result fields are `status:"proved"`, `depth`, `growth`, `capacity_rule:"P*F**h"`, and `lower_bound:depth`. Proof fields are `rule:"branching_capacity_induction"`, `admission:{count:...}`, `base_capacity:P`, and `branching:F`. Controls and terminal sites must already be distinguishable under the page's resolution contract. This is a navigation theorem; it does not preserve simultaneous visibility.

### `product_code`

Fields are positive integer-valued polynomials `left`, `right`, and `mode`, either `flat` or `split`. Their product is at least 2 everywhere. Semantic states are ordered index pairs. Each query names an admissible pair and asks whether it equals the state.

The flat native format is a one-hot vector of length `left*right`. The split format is a pair of one-hot vectors of lengths `left,right`; it reads the addressed two bits simultaneously and uses conjunction. Both use a reader allowing two parallel observations. A zero-round reader cannot answer all queries.

Result fields are `status:"proved"`, `faithful:true`, `profile`, `growth`, `task:{kind:"pair_equality",left,right,parallel:2}`, and `lower_bounds:{format_dimension,rounds:"1"}`. The profile is `(d,d,0,1,1/2,1)`, with `d=left*right` or `left+right`. Dimension and cost count declared binary coordinate slots, including forced slots. The dimension lower bound is for that format, not for all binary encodings.

Proof fields are `rule:"one_hot_pair_query"`, `admission:{left:...,right:...}`, `nontrivial:relation_pack`, and `mode`.

## 5. Exact Pareto comparisons

A comparison is `{id,schemes:[distinct_claim_ids],metrics:{profile_field:"min"|"max"}}`. It needs at least two schemes and at least one metric. The implementation accepts proved product-code contracts with algebraically equal left and right sizes, the same query, and the same parallel reader. Different semantic tasks are invalid comparison inputs. Other constructors and absent or nonrational metrics are unsupported in this comparison implementation.

Strict Pareto dominance means weak improvement in every selected objective and strict improvement in at least one. No scalar weights are introduced. The result has:

- `intervals`: maximal ranges `{lo,hi,frontier:[ids]}`, retaining all ties;
- `eventual_from`: the least index after which the final frontier persists;
- `eventual_frontier`: those supplied candidate IDs;
- `crossover`: `{index,before,after}` exactly when there are two maximal ranges with different singleton frontiers, otherwise null.

The proof is `{cutoff:H}`. The checker reconstructs every selected pairwise rational difference, proves its tail sign, evaluates every preceding integer index and reconstructs the frontier. Multiple switches and ties are permitted. No completeness over unprovided media is asserted.

## 6. Completeness and executable examples

Rational relations, integer-valued polynomial admission, the supplied recurrence identity, and proposed polynomial left-inverse obligations are decided completely in their stated syntax. Local closure and fixed-arity native equations are decided completely by finite enumeration followed by product induction. Structural constructors give necessary and sufficient bounds within their stated contracts. Special log/exp forms are supported by these rules; arbitrary combinations of transcendental functions, arbitrary recursions, general rational realization, and arbitrary medium discovery are not.

The seven files under `probes/` are complete specifications, and the corresponding files under `certificates/` show every certificate form used. Run `python3 run_probes.py` to regenerate and independently check them. `PROOFS.md` proves each rule and the undecidability of the unrestricted request.
