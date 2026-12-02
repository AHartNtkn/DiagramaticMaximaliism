# Continuous carrier specification and certificate schema

This is the public interface for `engine.py` and `checker.py`. Mathematical
justifications are in `PROOFS.md`. The engine's production grammar is
`q110.finite-productions.v1`; it is an explicit finite synthesis grammar, not a
decision procedure for unrestricted rational parameterization, invariant-ring
generation, or spectrahedral lift existence.

## 1. Commands and Python interfaces

Run from the directory containing the engine and checker:

```bash
python3 engine.py probes/01_circle.json --output /tmp/circle-carriers.json
python3 checker.py probes/01_circle.json /tmp/circle-carriers.json
python3 -m unittest -v test_suite
```

Omitting `--output` makes the engine print the result JSON. It exits with status
zero after a completed discovery run, including an `INCONCLUSIVE` result. An
invalid input exits with status 2. The checker prints its verification report
and exits zero precisely when `valid` is true; otherwise it exits 1.

The callable interfaces are:

```python
engine.discover(specification: dict) -> dict
checker.check_result(specification: dict, result: dict) -> dict
```

The checker report has these fields:

| Field | Meaning |
|---|---|
| `valid` | All submitted carriers, obstructions, audits, metrics, and frontier checks succeeded. |
| `errors` | A list of explanatory strings; empty on success. |
| `checked_carriers` | Number of carrier certificates that passed. |
| `checked_obstructions` | Number of obstruction certificates that passed. |

`checker.py` imports only Python standard-library modules. It does not import
`engine.py` or `exact.py`, rerun the discovery engine, or use discovery results
as expected mathematical answers. Its matrix, polynomial, ideal-reduction,
and determinant implementations are independent.

## 2. Exact scalar and polynomial data

All rational coefficients are JSON integers or strings of the form `p/q` or
`p`, with integer numerator and nonzero integer denominator. Output uses
normalized strings, such as `"0"`, `"3"`, and `"-2/7"`. Floating-point numbers,
including `1.0`, are forbidden throughout the input and result. Booleans are
not rational coefficients or integer dimensions.

A polynomial in an ordered list of `n` variables is a list of terms:

```json
[
  ["1", [2, 0]],
  ["1", [0, 2]],
  ["-1", [0, 0]]
]
```

This example denotes `x0^2 + x1^2 - 1`. Every exponent vector has length `n`,
with nonnegative integer entries. Repeated exponent vectors are added exactly;
zero coefficients are removed. Term order has no semantic significance. The
zero polynomial is `[]`. In zero variables, a nonzero constant has the form
`[["3/2", []]]`.

A rational formula is a record:

```json
{
  "num": [["1", [0]], ["-1", [2]]],
  "den": [["1", [0]], ["1", [2]]]
}
```

The example denotes `(1-t^2)/(1+t^2)`. Both polynomials have the same arity.
An identically zero denominator is invalid. A polynomial map is written with
constant denominator 1. Checking rational-function equality alone does not
establish its domain: the checker also checks each admitted denominator
contract. In the atlas production, submitted denominators must be nonzero
rational multiples of the stated canonical factors.

Vectors are lists of rational scalars. Matrices are lists of rows. Matrix
dimensions follow the relevant certificate definition. The matrix with zero
rows is `[]`; an `n` by zero matrix has `n` empty rows.

## 3. Input specification

The only required top-level fields are `schema` and `variables`. Omitted
collections default to empty lists; omitted policy entries take the defaults
listed below. A complete small input is:

```json
{
  "schema": "q110.spec.v1",
  "variables": ["r", "s"],
  "equations": [
    {
      "id": "p0",
      "poly": [["1", [2, 0]], ["1", [0, 2]], ["-1", [0, 0]]]
    }
  ],
  "inequalities": [],
  "operations": [],
  "symmetries": [],
  "laws": [
    {"id": "law0", "kind": "constraint", "constraint": "p0"}
  ],
  "policy": {
    "semantics": "states",
    "families": ["affine", "rational", "invariant", "polytope", "spectrahedral", "quadratic"],
    "rational_point_bound": 6
  }
}
```

The variable names are labels only. The engine dispatches on polynomial and
matrix identities and the declared operation/symmetry syntax, never on those
names or a named geometric domain.

### 3.1 Variables and legal locus

`variables` is a nonempty list of distinct nonempty strings. Its order fixes
the exponent-vector convention.

`equations` and `inequalities` are lists of `{id, poly}` records. Their
semantics are respectively `poly = 0` and `poly >= 0`. Their ids must be
nonempty strings and distinct across both lists. The input denotes the
conjunction of **all** listed constraints. No production may discard an
additional equation or inequality to fit a decided class.

This schema does not provide strict inequalities, disjunctions, arbitrary
Boolean formulas, or algebraic-number coefficients. Such semialgebraic
extensions are discussed mathematically in `PROOFS.md`; this executable
release uses the exact rational, conjunctive input described here.

### 3.2 Declared operations

Every operation has a distinct nonempty `id` and a string `kind`.

| `kind` | Required additional fields | Meaning |
|---|---|---|
| `vector_field` | `components`: `n` polynomials in the input variables | The polynomial ODE `dx/dt = F(x)`. |
| `polynomial_map` | `components`: `n` polynomials in the input variables | A total polynomial map on ambient input coordinates. Closure of the legal locus is audited separately. |
| `mixture` | None | Finite convex combinations, with nonnegative weights summing to 1. |

Other operation kinds are retained as unsupported declarations. They receive
`UNSUPPORTED` in `operation_support`; their presence prevents
`fully_verified: true`. Rational operations with nonconstant denominators and
explicit time-parameterized flows are not decided by this version's operation
grammar. A vector-field certificate proves statements on each interval of
existence; it does not certify existence for all real times.

### 3.3 Declared symmetries

Every symmetry has a distinct nonempty `id` and a string `kind`.

| `kind` | Required additional fields | Meaning |
|---|---|---|
| `linear_flow` | `generator`: an `n` by `n` rational matrix `J` | The action `x -> exp(t J)x`, for `t` real. |
| `positive_scaling` | None | The action `x -> s x`, for `s > 0`. |

An arbitrary symmetry declaration is not presumed to preserve the legal
locus. `symmetry_support` reports the exact invariant-locus audit. Unknown
symmetry kinds are `UNSUPPORTED`. The positive-scaling syntax specifies an
action; it does not identify a geometric input domain.

### 3.4 Declared laws

Every law has a distinct nonempty `id` and a string `kind`.

| `kind` | Required additional fields | Statement audited |
|---|---|---|
| `constraint` | `constraint`: an equation or inequality id | Every native state decodes to a state satisfying that mandatory constraint. |
| `conservation` | `operation`: a vector-field operation id; `poly`: an observable `H` | `H` is constant along the certified legal vector field. On an orbit quotient, `H` must also be constant on each orbit. |
| `mixture` | `operation`: a mixture-operation id | The legal states are closed under the declared finite convex mixtures, with the stated native implementation. |
| `orbit_invariance` | `symmetry`: a symmetry id | The native coordinates factor the declared action and separate its orbits. |

Constraint, operation, and symmetry references must resolve to their declared
input records. Unknown law kinds receive tier `U`; they are never silently
promoted to `A`. Mandatory legal-locus constraints are checked even when no
separate constraint law names them.

### 3.5 Carrier policy

| Field | Default | Meaning |
|---|---|---|
| `semantics` | `"states"` | Either `"states"`, for exact legal states, or `"orbits"`, for the declared symmetry quotient. These alternatives are never compared in one Pareto frontier. |
| `families` | All six families | A list without duplicates chosen from `affine`, `rational`, `invariant`, `polytope`, `spectrahedral`, `quadratic`. |
| `rational_point_bound` | `6` | Nonnegative integer `B` bounding the explicit rational-point search. |

The searched coordinate values are

`{0} union {p/q : |p| <= B, 1 <= q <= B}`.

The conic production searches their Cartesian square in the input basis. The
anchored-action production searches vectors with at most two nonzero input
coordinates from this set. These searches generate witnesses; failure does
not establish absence of a rational point. They are invariant under variable
permutation but not under arbitrary rational changes of basis at fixed `B`.
The basis-change tests are positive controls within the searched
range, not a false assertion that a height bound is basis independent.

No input field supplies a carrier, a basepoint, a native chart, or a native
domain. Production names in the output name fixed grammar constructors.

## 4. Result structure and status semantics

The result's top-level fields are:

| Field | Meaning |
|---|---|
| `schema` | `"q110.result.v1"`. |
| `grammar` | `"q110.finite-productions.v1"`. |
| `semantics` | The input's `states` or `orbits` policy. |
| `status` | `CERTIFIED`, `OBSTRUCTED`, or `INCONCLUSIVE`, defined below. |
| `carriers` | All returned certificate-bearing candidates. |
| `obstructions` | All returned exact obstruction certificates. |
| `family_reports` | One status and scope statement for every enabled family. |
| `pareto_frontier` | The ids of exactly the non-dominated returned candidates. |
| `frontier_scope` | An explicit statement that this frontier concerns returned grammar candidates, not unrestricted maps. |

`status` is `CERTIFIED` when at least one exact state/quotient carrier is
returned. Otherwise it is `OBSTRUCTED` when at least one scoped obstruction
is returned; otherwise it is `INCONCLUSIVE`. In particular, `OBSTRUCTED`
does **not** mean that every possible geometric carrier is impossible, and
`CERTIFIED` does **not** by itself mean that every operation and law has
been verified. The candidate's `fully_verified` field answers the latter
question for the declared syntax.

Each family report is `{status, scope}`. Its status is `WITNESS` if that family
has a returned carrier; otherwise `OBSTRUCTED` if it has a returned obstruction;
otherwise `INCONCLUSIVE`. Scope strings are explanatory text. Machine-checkable
claims are fixed by each certificate's kind and data, not by arbitrary prose.

An `INCONCLUSIVE` family report covers failed bounded searches, unsupported
algebraic classes, and cases outside a production's hypotheses. It is not a
negative mathematical certificate.

### 4.1 Common candidate fields

Every candidate has:

| Field | Meaning |
|---|---|
| `id` | Unique result-local identifier; normally the production name. Foliations use `quadratic_foliation:<law-id>`. |
| `kind` | One of the productions in Section 6. |
| `family` | The enabled policy family for that production. |
| `semantics` | The input's semantic policy. |
| `native` | The exact native domain, defined by a fixed constructor below. |
| `maps` | Rational formulas for decoding and encoding, or for both atlas charts. |
| `witness` | Exact algebraic/matrix data establishing the production's hypotheses. |
| `metrics` | The six exact quantities in Section 4.2. |
| `laws` | A record from every input law id to `{tier, reason, certificate}`. |
| `absorbed_laws_A` | The sorted list of law ids independently proved tier `A`. |
| `operation_support` | A record from every operation id to `CERTIFIED`, `INCONCLUSIVE`, or `UNSUPPORTED`. |
| `symmetry_support` | The analogous record for every declared symmetry. |
| `fully_verified` | True exactly when all declared operations and symmetries are certified and every declared law is tier `A`. |

For a state carrier, `maps.decode` maps native coordinates to input coordinates
and `maps.encode` is its inverse on legal states. For an orbit carrier,
`encode` is the separating invariant map and `decode` is a legal section;
their composite in input coordinates is the canonical representative of an
orbit, not generally the identical input vector.

For an atlas, `maps.charts` has two `{decode, encode}` records. A native state
is the equivalence class of chart coordinates under equal decoded state.
The checker verifies the chart domains, inverse domains, and full coverage;
overlapping charts are not counted as distinct semantic states.

### 4.2 Exact metrics

All metrics are nonnegative JSON integers.

| Metric | Exact convention |
|---|---|
| `intrinsic_dimension` | Real semialgebraic dimension of the exact semantic state space or orbit quotient. |
| `ambient_dimension` | Number of stored native coordinates, maximized over native patches. For an atlas this is a **per-patch** count, not a global Euclidean embedding dimension. |
| `algebraic_degree` | Algebraic degree of the Zariski closure of a native patch, maximized over patches. It is not decoder degree, boundary degree, or a sum over patches. |
| `decoder_degree` | Maximum total degree among the explicitly displayed reduced polynomial/rational decoder numerators and denominators. Constants have degree zero. |
| `chart_count` | Number of native presentation patches. A single constrained native shell counts as one patch; this is not a claim that the shell is a Euclidean coordinate chart. |
| `singularity_count` | Number of singular points of the native algebraic patch closures. All emitted closures are smooth, so this version certifies zero. Chart exceptions and poles are not singular points. |

A full-dimensional ball has native Zariski closure `R^n`, hence degree 1,
although its boundary is quadratic. A quadratic shell has degree 2. A native
free parameter space has degree 1 even when its decoder has degree 2 or more.
Thus the whole-circle shell and its two-chart rational atlas have different
degree/chart trade-offs without pretending that exact carriers change the
same semantic space's intrinsic dimension.

### 4.3 Pareto order

Candidate `a` dominates `b` precisely when:

1. `a` is no greater than `b` in `intrinsic_dimension`, `algebraic_degree`,
   `chart_count`, and `singularity_count`;
2. `absorbed_laws_A(a)` is a superset of `absorbed_laws_A(b)`;
3. at least one numerical comparison or law-set inclusion is strict.

The law coordinate is compared by **set inclusion**, not merely by cardinality.
No weighted sum is used. Equal-score distinct candidates both survive. Ambient
dimension and decoder degree are reported but are not silently added to the
five-coordinate order requested in the assignment. The checker recomputes
all candidate metrics, law sets, and pairwise dominance tests.

## 5. Laws, operation closure, and symmetry closure

Tier `A` means the fixed native-domain contract and exact certificate imply
the law on the entire admitted native domain. Tier `L` retains the pinned
framework's meaning of local enforcement by a declared rewrite protocol;
this grammar supplies no such protocol and emits no `L` certificate. Tier
`E` means automatic enforcement was not certified and external enforcement
would be required. It is not a proof that the declared statement is true or
false. Tier `U` means that the grammar supplies no supported law/operation
interpretation for that declaration.

For the equations `p_i = 0`, exact zero remainder under polynomial division
proves membership in their generated ideal. If all equations are affine,
both engine and checker first compute an RREF basis of the augmented affine
coefficient matrix. The resulting affine equations form a lexicographic
Gröbner basis, so zero-membership verdicts do not depend on variable or equation
order. Raw division by an arbitrary list of affine equations would not have
this property. All emitted nonlinear cases have one source equation.

The operation audit uses the following sufficient tests:

- A vector field `F` is certified when every `D p_i · F` and every
  `D q_j · F` has zero remainder modulo the legal equations, where `q_j >= 0`
  are the input inequalities. This proves equation preservation and constancy
  of the boundary polynomials along legal trajectories. It is a sufficient
  condition, not a complete inward-pointing test for inequality preservation.
- A polynomial map `F` is certified when every `p_i(F(x))` and every
  `q_j(F(x)) - q_j(x)` has zero remainder modulo the legal equations. Equality
  preservation of each inequality polynomial is again sufficient, not
  necessary.
- Mixture is certified for `affine_space`, `polytope_hull`,
  `quadratic_body`, `ellipsoid_lmi`, and affine `polynomial_graph` decoders.
  No unsupported mixture operation is inferred for a curved shell or orbit
  quotient.
- On the anchored rotation quotient, a polynomial map or vector field must
  also satisfy `D F(x) Jx - J F(x) = 0` modulo the legal equation. Because
  the group action preserves that locus, this proves equivariance there
  and hence descent. A rejected sufficient test produces `INCONCLUSIVE`;
  it does not prove that no other descent certificate exists.

For a `linear_flow` symmetry, the checker applies the vector-field closure
test to `Jx`. For `positive_scaling`, it applies it to the Euler field `x`.
These fields have global group actions. Their certified ideal identities
establish preservation for all group times. Unknown symmetry kinds are
unsupported.

A conservation law receives `A` only if its vector field is certified legal,
its observable has zero Lie-derivative remainder, and—under orbit semantics—
the observable has zero derivative along the symmetry modulo the legal
equation. Its certificate is
`{method: "lie_derivative", residual: polynomial}`. The residual for `A` is
the zero polynomial, and the checker recomputes it. A zero Lie derivative
on a locus is insufficient if the vector field can leave that locus.

The maps and source operation determine the native algebraic operation by
`encode(F(decode(z)))`, or `D encode · F` for a vector field. These are finite
rational/polynomial compositions of admitted formulas, with the proved
domains and atlas transitions. This is not permission to supply an arbitrary
native callback or to assume an arbitrary timed flow has a closed formula.

## 6. Production-specific certificates

In the following descriptions, vector and matrix entries are rational
scalars, and all polynomial identities are exact identities.

### 6.1 `affine_space` — family `affine`

Hypotheses: state semantics, affine equations, and no inequalities.

Witness fields are `offset` (`n` entries), `basis` (`n` by `k`), and
`left_inverse` (`k` by `n`). Write them as `c`, `B`, and `L`. The checker proves
`LB = I_k`, legal image of `c+Bz`, and equation-matrix rank `n-k`. The last
condition proves complete coverage, not merely inclusion.

Native domain: `{kind: "real", dimension: k}`. Decode is `c+Bz`; encode is
`L(x-c)`. Metrics are `(k,k,1,1,1,0)` in the table's order, with decoder degree
0 when `k=0`.

### 6.2 `polynomial_graph` — family `rational`

Hypotheses: state semantics, exactly one nonconstant equation `p=0`, and no
inequalities. The equation need not be presented as a graph in a named input
coordinate.

Witness fields are `direction` (`n` entries), `frame` (`n` by `n-1`),
`inverse_frame` (`n` by `n`), and `graph` (a polynomial in `n-1` variables).
For `T=[B,v]`, require `inverse_frame=T^-1`, `D_v p=1`, and the last row of
`T^-1` equal to the linear part of `p`. Require `graph(z)=p(Bz)`.

Native domain: `R^(n-1)`. Decode is `Bz-v*graph(z)`; encode is the first `n-1`
coordinates of `T^-1 x`. The directional identity proves exact inverse and
coverage. Native degree is 1; decoder degree is the displayed map's actual
degree, including degree 0 for a one-variable affine equation.

### 6.3 `quadratic_shell` and `quadratic_body` — family `quadratic`

A shell requires exactly one quadratic equation, no inequalities, and `n>=2`.
A body requires exactly one quadratic inequality and no equations. Both use
state semantics.

Witness fields: `sign`, `center`, `frame`, `diagonal`, `radius`. Write these
as `s,c,T,(d_i),R`. Require `T` invertible, every `d_i>0`, and `R>0`.
For a shell, `s` is 1 or -1; for a body, `s=-1`. The exact identity is

`s*p(c+Tz) = sum_i d_i*z_i^2 - R`.

Native domains are `{kind:"diagonal_shell", diagonal, radius}` with equality,
or `{kind:"diagonal_ball", diagonal, radius}` with `sum d_i z_i^2 <= R`.
Decode and encode are affine inverses. Intrinsic dimension is `n-1` for a
shell and `n` for a body; native degree is respectively 2 and 1. Both have one
presentation patch and zero algebraic singularities.

### 6.4 `conic_atlas` — family `rational`

Hypotheses: the shell hypotheses above with `n=2`, and a rational point found
by the stated finite search.

Witness fields: `center`, `v`, `w`, `a`, `radius`, and `quadratic_matrix`.
Write them as `c,v,w,a,R,H`. The checker proves positive definiteness of `H`,
`a>0`, `R>0`, the input equation up to sign is
`(x-c)^T H(x-c)-R=0`, and

`v^T H v=R`, `w^T H w=aR`, `v^T H w=0`.

The native record is
`{kind:"real_atlas", dimensions:[1,1], gluing:"equal_decoded_state"}`.
The two chart records are ordered by `s=1,-1` and have formulas

`decode_s(t) = c + s*((1-a*t^2)*v + 2*t*w)/(1+a*t^2)`

and

`encode_s(x) = s*w^T H(x-c)/(a*(R+s*v^T H(x-c)))`.

The decoder denominator is positive on all real `t`. The encoder fails only
at `c-s*v`, which the other chart reaches at zero. Therefore the two patches
cover every real legal point; no puncture is silently excluded. Metrics are
`(1,1,1,2,2,0)`.

### 6.5 `polytope_hull` — family `polytope`

Hypotheses: state semantics; affine equations and inequalities; a nonempty
bounded feasible set with full dimension in the affine solution space of the
explicit equations. If inequalities impose further affine equalities, this
production reports `INCONCLUSIVE` rather than assigning the wrong dimension.

The witness extends the affine witness with:

- `reduced_inequalities`: records `{constant, linear}` for the exact
  substitution `q_i(c+Bz)=b_i+a_i·z`;
- `vertices`: the distinct reduced-coordinate vertices;
- `bounds`: exactly two records for every reduced coordinate `j`, of form
  `{coordinate:j, sign:s, weights:[w_i]}`, with `s` equal to -1 or 1,
  every `w_i>=0`, and `sum_i w_i*a_i=s*e_j`.

The bounds prove absence of any nonzero recession direction. The checker
independently enumerates all independent active sets of `k` inequalities,
solves each exactly, tests feasibility, and requires the resulting vertex
set to equal the supplied set. It also verifies affine rank `k`. For `k=0`,
the sole native point is the empty coordinate vector and must be feasible.

Native domain: `{kind:"convex_hull", vertices}`. Its states are geometric
points in the hull, not separate barycentric decompositions of one point.
Thus a square uses two state coordinates, not four weight records as
semantically different states. Decode/encode are the affine inverse pair.
Native degree is 1, with one patch and zero singularities.

### 6.6 `ellipsoid_lmi` — family `spectrahedral`

Hypotheses and initial witness are those of `quadratic_body`. The witness also
has `lmi`, a list `[M0,M1,...,Mn]` of `(n+1)` by `(n+1)` coefficient matrices,
for the pencil

`M(z) = M0 + sum_i z_i*Mi`

with block form

`M(z) = [[R, (d_i*z_i)_i], [(d_i*z_i)_i^T, diag(d_i)]]`.

The checker reconstructs every matrix entry. Since `diag(d_i)` is positive
definite, the Schur complement proves `M(z)>=0` exactly when
`sum_i d_i*z_i^2<=R`. No square roots or floating-point eigendecomposition
are used. Native domain: `{kind:"spectrahedron", lmi}`. Metrics are
`(n,n,1,1,1,0)`. This is a certified rational LMI construction, not a theorem
that its matrix size is the minimum possible spectrahedral lift size.

### 6.7 Anchored invariant productions — family `invariant`

Kinds: `anchored_rotation_free` and `anchored_rotation_syzygy`.

Hypotheses: orbit semantics; four input variables; exactly one equation, a
nonzero scalar multiple of `x^T H x-1=0`; no inequalities; one declared
linear-flow generator `J`. All declared operations must have certified
closure and equivariance on this legal locus.

Witness fields: `frame` (`T`), `inverse_frame`, `generator`, `H`, `invariants`,
and `syzygy`. All matrices are four by four. The checker proves

`T^-1 J T = diag(J2,J2)`, where `J2=[[0,-1],[1,0]]`,

and `T^T H T=diag(1,1,0,0)`.

With `z=T^-1 x`, the three displayed invariant polynomials must be

`c=z0*z2+z1*z3`, `d=z0*z3-z1*z2`, `b=z2^2+z3^2`.

The `syzygy` field is the polynomial `b-c^2-d^2` in three invariant variables.
The checker verifies its identity modulo the source equation, the invariant
derivatives, the section, and real orbit separation. Specifically, the unique
rotation taking the unit vector `(z0,z1)` to `(1,0)` takes `(z2,z3)` to `(c,d)`.
Every real pair `(c,d)` is attained by the section `T*(1,0,c,d)`.

The free production uses native `{kind:"real", dimension:2}`, encode `(c,d)`,
and that section as decode. Its metrics are `(2,2,1,1,1,0)`.

The syzygy production uses native
`{kind:"paraboloid", equation:b-c^2-d^2}` and encode `(c,d,b)`. Decode is the
same section and ignores the third coordinate; the native relation uniquely
determines that coordinate. Its metrics are `(2,3,2,1,1,0)`. This gives genuine
ambient compression from four input coordinates to three invariant
coordinates while retaining the exact syzygy. The free production further
eliminates the derived coordinate.

This is a completely checked real quotient for this class; the executable
does not infer general real orbit images merely from complex syzygies.

### 6.8 `quadratic_foliation` — family `quadratic`

Hypotheses: state semantics, no legal-locus constraints, a declared quadratic
conservation observable with nonsingular quadratic matrix, and a polynomial
vector field whose Lie derivative of that observable is identically zero.

Witness fields: `law`, `center`, `frame`, `diagonal`, `constant`. The law id
selects `H`; the other data satisfy

`H(c+Tz)=h0+sum_i d_i*z_i^2`,

where `T` is invertible and each `d_i` is nonzero; either sign is allowed.
Native domain: `{kind:"quadratic_graph", diagonal, constant}`, meaning the
graph `energy=h0+sum_i d_i*z_i^2`. It has `n+1` stored coordinates and
intrinsic dimension `n`. Encode is `(T^-1(x-c),H(x))`; decode is `c+Tz`.
The energy coordinate is constant along the certified transported vector
field. Metrics are `(n,n+1,2,1,1,0)`.

## 7. Obstruction certificates

Every obstruction has `id`, `family`, `kind`, `witness`, and `statement`.
The mathematical scope is fixed by the following kind; it is not widened by
the wording of `statement`.

### 7.1 `squarefree_cubic` — family `rational`

This is a **state-semantic** obstruction for exactly one equation in two
variables and no inequalities. Witness fields are `x_index`, `y_index`, `f`,
`gcd_bezout`, and `resultant`.

The two indices must be 0 and 1 in either order. The list `f=[f0,f1,f2,f3]`
uses ascending powers and has nonzero cubic coefficient. The source equation
must be a nonzero scalar multiple of `y^2-f(x)`. `gcd_bezout=[u,v]` consists
of dense ascending-power univariate coefficient lists satisfying

`u*f + v*f' = 1`.

The checker also computes the exact five-by-five Sylvester determinant and
requires it to equal the nonzero `resultant` field. For `f=x^3-x`, the
resultant is `-4`; the cubic discriminant is `4`, so these signs must not be
confused.

This certifies no nonconstant rational parameterization over `R(t)`, hence
none over `Q(t)`. It does not rule out an implicit native curve, an algebraic
atlas using nonrational functions, or a rational carrier of a different
symmetry quotient.

### 7.2 `curved_not_polyhedral` — family `polytope`

This is a **state-semantic** obstruction. The witness is the checked
positive-radius quadratic-shell/body witness from Section 6.3, in dimension
at least two.

For a shell, nonconvexity rules out equality with a finite-vertex convex hull.
For a body, its infinitely many exposed points rule out a finite-vertex
polytope; affine projections of finite polyhedra are polyhedra and therefore
cannot equal this bounded curved body either. Nonlinear images of polytopes
and spectrahedral constructions are outside this obstruction's scope.

### 7.3 `scaling_nonseparation` — family `invariant`

Hypotheses: orbit semantics; no legal-locus constraints; exactly one
positive-scaling action. Witness fields `first` and `second` are respectively
a nonzero vector and the zero vector. The production emits the first
coordinate unit vector and zero.

Every positive-degree homogeneous part of an invariant polynomial vanishes,
because `p(sx)=p(x)` for all positive `s`. Thus every polynomial invariant is
constant, while the two witness vectors belong to different orbits. This
rules out **all polynomial separating invariant maps** for the declared
action, not all possible quotient constructions in other grammars.

## 8. Exactness and completeness boundaries

Every successful certificate proves its full stated real-domain claim. The
checker proves non-dominance among all submitted certified candidates; it
does not claim that a supplied result enumerates every abstract geometric
carrier. The engine executes every enabled production, and the tests cover
their contrasting positive and negative cases.

The finite grammar completely solves consistent affine systems; its
constant-direction polynomial-graph condition; positive-definite quadratic
normalization; nonempty bounded rational polytopes that are full dimensional
in their explicitly supplied affine solution space; the displayed Schur
construction; and the displayed algebraic certificate checks. The conic and
anchored-action productions are complete for their explicitly bounded
point-search productions, not for rational-point existence over `Q`.

The genus obstruction is complete for the recognized squarefree cubic
equation form; its recognition is not a general birational change-of-basis
algorithm. General invariant-ring synthesis, complete real orbit-image
inequalities, arbitrary polynomial graphs after nonlinear coordinate changes,
general rationality, and minimal spectrahedral lift size remain outside this
executable grammar. Their scope is not mislabeled as impossibility or as a
general undecidability theorem.

All variable-name changes and term permutations preserve the mathematical
verdicts and frontier. Coordinate permutations preserve the specified
recognition classes and the zero-membership law audits. Rational basis-change
controls are included for the decided classes, with the bounded-search
qualification in Section 3.5.
