# Q104 input, construction, and certificate schema

This document specifies the implementation in `geometry.py`, `model.py`,
`engine.py`, and `exact.py`. The request version is `Q104/1`; emitted mathematical
certificates use `Q104-certificate/1`. `probes.py` generates complete claim-only
examples using this schema.

## 1. Scope and execution

The implemented geometric substrate is the affine plane with Points, Lines,
Circles, and Conics, and a declared symmetric two-by-two metric. The number of
real scalar parameters is any finite nonnegative integer. The parameter domain,
ambient axioms, and target are rational semialgebraic formulas after the stated
definedness conditions are introduced. Constructor outputs can depend on an
ordered tower of real quadratic roots. The CAD kernel accepts any finite
number of variables, rather than restricting the parameter space to the
geometric plane.

The admitted theory is this explicit finite-dimensional real-algebraic model
class. There is no input language for arbitrary computable theories, arbitrary
functions, transcendental predicates, arbitrary-dimensional geometric sorts,
or unspecified synthetic geometric models. General substrate-parametric
statements in `PROOFS.md` do not automatically add executable primitives.

Keep `engine.py`, `checker.py`, `model.py`, `geometry.py`, and `exact.py` in the
same directory. All dependencies are the Python standard library or these
adjacent source files. The tested runtime is Python 3.12.16. Normal script
invocation is:

```sh
python probes.py probes
python engine.py probes/01-projection-depth2.json -o projection-certificate.json
python checker.py projection-certificate.json
python -m unittest discover -s . -p 'test*.py' -v
```

The engine requires a request filename; omitting `-o` writes its certificate to
standard output. It does not interpret a request filename of `-` as standard
input. A separate audit invocation reads a candidate DAG:

```sh
python engine.py probes/01-projection-depth2.json --audit candidate.json -o audit-certificate.json
```

`candidate.json` uses the DAG schema in Section 9. It is a separate audit input,
never an auxiliary-construction field in an ordinary synthesis request.

Two optional resource controls apply to the engine:

| Option | Meaning |
|---|---|
| `--budget 50000` | At most 50,000 declared search work units. Units count initial work, candidate generation, and candidate checks, including additional searches needed for policy-support classification. They do not count individual rational operations or cap the cost of one CAD query. |
| `--seconds 60` | A 60-second POSIX alarm for the invocation. Zero disables the alarm. Unsupported platforms reject a nonzero alarm setting. |

Either limit can produce `INCONCLUSIVE`; neither produces a completeness
claim. The arithmetic has no numerical tolerance or degree cutoff. Large
finite requests can require substantial resources. Resource limits do not
alter the constructor policy or the mathematical truth value being decided.
Reported `MemoryError` and `RecursionError` exceptions also yield
`INCONCLUSIVE`; an external process termination cannot emit a certificate.

If a DAG has been found but the complete policy-support classification reaches
a resource limit, the producer returns `INCONCLUSIVE`; an unfinished support
table is not emitted as complete. The same counted-work control applies to
additional policy-support searches after a successful candidate audit.

Engine exit code `0` means a conclusive result record was emitted, including a
conclusive negative result. Exit code `3` means `INCONCLUSIVE`. Caught schema
or interpretation errors, including invalid JSON syntax, print an
`INVALID_INPUT` record to standard error and return `2`. File-reading failures
occur before a mathematical certificate is available. Always inspect the JSON `status`; process exit code
`0` does not mean `PROVED`.

Both entry scripts explicitly add their own directory before importing the
adjacent trusted modules. These isolated-interpreter commands are therefore
also supported:

```sh
python -I engine.py probes/01-projection-depth2.json -o projection-certificate.json
python -I checker.py projection-certificate.json
```

The checker takes an optional certificate filename, reads standard input when
the filename is omitted, and writes a JSON result to standard output. Its
optional `--budget` limits its independent finite enumeration, including
negative policy-support rows. Checker exit code `0` means the submitted status
and mathematical evidence were verified; `1` means `REJECTED_CERTIFICATE`;
`2` means checker-side `INCONCLUSIVE` caused by exhaustion or a reported
resource failure. Section 13 distinguishes verifying an unresolved producer
status from certifying a theorem.

## 2. JSON and exact numbers

The JSON reader rejects duplicate record keys, decimal or exponent-form JSON
numbers parsed as floating point, and nonfinite numeric tokens. Use JSON
integers or rational strings for scalar constants. Boolean values are
predicates, not numeric constants.

Accepted rational strings match `-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`. Examples are
`"0"`, `"-3"`, and `"7/12"`. A denominator is positive. A leading plus sign,
decimal point, exponent, or leading zero in a nonzero integer is not accepted.
The request parser normalizes exact fractions, so `"2/4"` is accepted as an
input scalar and denotes `1/2`. Emitted rational polynomial coefficients,
constructor options, and algebraic descriptors use canonical reduced strings;
the low-level algebraic descriptor reader requires those canonical strings.

Parameter, premise, binder, and axiom names are ASCII identifiers matching
`[A-Za-z_][A-Za-z_0-9]*`. Parameter names are distinct. Premise names differ
from parameter names. A binder name differs from all parameter names, premise
names, and earlier binder names. Axiom names belong to their own namespace.
Names beginning with `@` are reserved by the implementation for algebraic roots
and quantified coordinates and cannot be declared as user identifiers.

All schema records reject undeclared fields at the validation points described
below. No record field is interpreted as Python, an import, a callback,
executable text, a theorem name, or a lookup instruction. `label` is optional
metadata and has no mathematical or search meaning.

## 3. Claim-only request

The top-level fields are:

| Field | Required | Type and meaning |
|---|---|---|
| `version` | Yes | Exactly `"Q104/1"`. |
| `parameters` | Yes | Ordered list of distinct scalar parameter names; `[]` is allowed. |
| `domain` | Yes | Boolean AST defining the allowed parameter assignments. |
| `premises` | Yes | Record mapping declared names to the typed records in Section 4. An empty record is allowed. |
| `policy` | Yes | Finite constructor policy from Section 6. |
| `claim` | Yes | Record with exactly `binders` and `predicate`. |
| `metric` | No | Three scalar expressions `[g00,g01,g11]`; default `[1,0,1]`. |
| `axioms` | No | Record mapping names to Boolean ASTs; default `{}`. |
| `active_axioms` | No | Duplicate-free list of declared axiom names; default all names in `axioms`. |
| `label` | No | Annotation ignored by the mathematical interpreter and search. |

`claim.binders` is an ordered list of records with exactly `name` and `sort`.
Every sort is one of `Point`, `Line`, `Circle`, or `Conic`. `claim.predicate`
is a Boolean AST that can refer to premises and these existentially bound
geometric values. A binder declares a required output sort and name, not a
constructor or its arguments. Empty binders request a scalar universal claim.

The metric denotes

```text
G = [[g00, g01], [g01, g11]].
```

Its entries can depend rationally on parameters. Positivity, invertibility, and
nonisotropy are not implicit. To assert positive definiteness in dimension two,
for example, declare the exact conditions `g00 > 0` and
`g00*g11 - g01*g01 > 0` using the scalar and Boolean ASTs. The implementation
also accepts indefinite and singular metrics and checks each primitive's
actual guard.

Metric entries are parsed before premise records and therefore use parameter
expressions. Premise records are parsed in record order; a native observation
in a premise scalar can refer only to an already declared premise. Domain and
axiom predicates can refer to the complete premise signature but not output
binders. The claim predicate can refer to both. Forward or undeclared
geometric references are rejected.

### 3.1 Exact logical meaning

For an axiom-name subset `S`, write `B_S(x)` for the strict domain predicate
conjoined with the strict predicates of the axioms in `S`. Write `P(x)` for
all premise wellformedness and expression-definedness obligations. Write
`W(y)` for the wellformedness conditions of the bound output sorts and `C(x,y)`
for the strict claim predicate. The **wellformed semantic base** is
`M_S(x)=B_S(x) and P(x)`. The semantic claim is

```text
for every real parameter tuple x:
    M_S(x) implies [there exists y such that W(y) and C(x,y)].
```

This is logical notation, not a callback accepted in an input record. With no
binders, the existential quantifier is absent. A semantic countermodel must
satisfy the premise guards as well as the domain and selected axioms. An
undefined premise assignment is not a countermodel to the target predicate.

The requested synthesis task has an additional prerequisite: every premise
must be defined and wellformed throughout the **raw active base** `B_active`.
Before construction search or candidate mathematical verification, the engine
checks `B_active implies P`. If it fails, the result is
`REJECTED_NON_TOTAL_PREMISES`, with an exact failed premise guard and parameter
assignment. The engine does not silently replace the user's domain by its
wellformed part and continue. A proof DAG then supplies the output tuple as
premise-only constructor functions, proves those functions total on `B_S`,
and proves the native predicate for those outputs. Claim truth alone does not
supply a legal DAG.

Support analysis deliberately asks both questions for each axiom subset:
semantic truth is evaluated on `M_S`, while fixed-DAG and bounded-policy
construction totality are evaluated on all of `B_S`, including the obligation
to make the premise family total there. This distinction identifies axioms
needed for the premise signature separately from axioms needed for the target
on already wellformed instances.

All named axioms form the **reference** model restriction. `active_axioms`
selects the restriction under which a construction is requested. Section 10
specifies the distinction between a claim false even under all reference
axioms and a claim that fails only after some axioms are removed.

## 4. Typed geometric records

Every scalar entry below uses Section 5's scalar AST.

| Sort | Exact fields besides `sort` | Denotation and wellformedness |
|---|---|---|
| `Point` | `coordinates`: two scalars | Ordered affine coordinates `(x,y)`. |
| `Line` | `coefficients`: three scalars | The equation `a*x+b*y+c=0`; requires `a*a+b*b != 0`. |
| `Circle` | `center`: two scalars; `radius_squared`: scalar | The metric level set `(X-C)^T G (X-C)=r`. No positivity or nonemptiness is implicit in the record. |
| `Conic` | `coefficients`: six scalars | `[A,B,C,D,E,F]` denotes `A*x*x+B*x*y+C*y*y+D*x+E*y+F=0`; the six coefficients must not all vanish. |

For example, these are complete geometric records:

```json
{"sort":"Point","coordinates":["1/2",{"param":"t"}]}
```

```json
{"sort":"Line","coefficients":[1,2,-3]}
```

```json
{"sort":"Circle","center":[0,0],"radius_squared":2}
```

```json
{"sort":"Conic","coefficients":[1,0,1,0,0,-2]}
```

The metric-level-set meaning of `Circle` is deliberate. With an indefinite or
singular metric it need not be a Euclidean circle; with an incompatible level
it can be empty. `circle(center, through)` always chooses the level equal to
the supplied point's quadrance from the center. A degenerate conic is allowed
if its polynomial is nonzero.

Line and conic coefficient triples or sextuples are stored records. The
interpreter does not identify every nonzero scalar multiple as the same stored
value. Their zero-set incidences are invariant under a nonzero rescaling, but
`line_value`, `conic_value`, and branch labels can depend on that rescaling.
Point equality means equality of both coordinates. There is no generic
geometric equality operator: express the required coordinate equalities or
native incidences in the claim predicate.

## 5. Scalar expressions and Boolean predicates

### 5.1 Scalar AST

In this table, `s`, `t`, and `u` denote scalar AST arguments; uppercase letters
denote declared geometric references. The notation describes syntax rather
than introducing expression variables into the input language.

| Form | Meaning and arity |
|---|---|
| JSON integer or rational string | Exact rational constant. |
| `{"param":"t"}` | Declared scalar parameter. A bare `"t"` is not a parameter reference. |
| `["+",s,t]` | Addition; one or more scalar arguments are allowed. |
| `["*",s,t]` | Multiplication; one or more scalar arguments are allowed. |
| `["-",s,t]` | Binary subtraction. |
| `["/",s,t]` | Binary division, with a recorded `t != 0` obligation before cancellation. |
| `["neg",s]` | Additive inverse. |
| `["square",s]` | Square. |
| `["pow",s,3]` | Nonnegative integral power; the last argument must be a JSON integer, not a Boolean or a rational string. |
| `["coord","P",0]` | Point coordinate 0; coordinate 1 is the other accepted index. |
| `["quadrance","P","Q"]` | `(P-Q)^T G (P-Q)`. It is signed when the metric is indefinite. |
| `["orient","A","B","C"]` | `det(B-A,C-A)`. |
| `["dot","A","B","C","D"]` | `(B-A)^T G (D-C)`. |
| `["line_value","L","P"]` | Evaluate the line's affine polynomial at the point. |
| `["conic_value","K","P"]` | Evaluate the six-coefficient conic polynomial at the point. |
| `["circle_value","K","P"]` | Quadrance from the circle center to the point, minus its stored level. |

The native-observation names are fixed. There is no scalar `sqrt`, arbitrary
function application, answer-field reference, observation callback, or
table-indexing operation. Algebraic roots are introduced by the declared
quadratic constructors, not by a target-dependent scalar operation.

### 5.2 Boolean AST

Boolean literals are JSON `true` and `false`. An atomic predicate has exactly
`op`, `lhs`, and `rhs`, where `op` is one of `=`, `!=`, `<`, `<=`, `>`, `>=`.
For example:

```json
{"op":"!=","lhs":{"param":"t"},"rhs":0}
```

Logical predicates have exactly `op` and `args`. The accepted operations are:

| Operation | Argument count |
|---|---|
| `and` | Any finite count; zero arguments denotes true. |
| `or` | Any finite count; zero arguments denotes false. |
| `not` | Exactly one. |
| `implies` | Exactly two, in antecedent/consequent order. |
| `iff` | Exactly two. |

There are no user-written quantifier nodes in this AST. Parameters are
universally quantified by the request semantics, and typed output binders
are existentially quantified by semantic claim checking.

### 5.3 Strict definedness

Every scalar subexpression in a predicate must be defined, including scalar
subexpressions in a Boolean branch whose ordinary truth value would make it
unnecessary. The interpreter conjoins all denominator guards with the whole
predicate. Consequently, both `not (1/t = 0)` and `true or (1/t = 0)` are false
at `t=0` under this strict semantics. Cancellation of `t/t` to one does not
remove the original `t != 0` requirement.

For a rational expression `p/q` with `q != 0`, equality and disequality test
`p`. Ordered comparisons test `p*q`, whose sign is the sign of `p/q` because
`q*q > 0`. This handles denominators of either sign without an assumed
positivity condition. The original nonzero-denominator obligation remains in
the predicate or construction history.

## 6. Finite constructor policy and depth

`policy` has required fields `constructors` and `max_depth`. Its optional
fields are `affine_weights`, `barycentric_weights`, and `branches`.

- `constructors` is a finite duplicate-free list of names from Section 7.
- `max_depth` is a nonnegative JSON integer.
- `affine_weights` is a finite list of exact rationals. It must be nonempty if
  `affine` is allowed. Values are normalized and duplicates are rejected.
- `barycentric_weights` is a finite list of coefficient lists. Each list has
  at least two rational coefficients summing exactly to one. It must be
  nonempty if `barycenter` is allowed; duplicate normalized lists are rejected.
- `branches` is a duplicate-free sublist of `["+","-"]`, with both branches
  as the default. An empty list contributes no quadratic-branch constructor
  variants. Linear intersection primitives do not use this palette.

Negative affine coefficients are allowed. The policy specifies affine
combinations, not a positivity constraint on the coefficient palette. For
example, this is a complete policy:

```json
{
  "constructors": ["midpoint","affine","barycenter","join","meet"],
  "max_depth": 3,
  "affine_weights": ["1/3","2"],
  "barycentric_weights": [["1/3","1/3","1/3"],["2","-1"]],
  "branches": ["+","-"]
}
```

Every premise has depth zero. Every primitive application has depth one plus
the greatest depth of its arguments. A DAG's reported depth is the greatest
depth of its returned outputs. Record count, number of reused references,
scalar AST size, and polynomial degree are different quantities. A primitive
`project` applied to a premise line has depth one; joining premise points and
then projecting onto the resulting line has depth two. If only `join`,
`perpendicular`, and `meet` are available, that projection can require depth
three.

At every finite depth, all well-typed ordered constructor argument tuples
and all declared options form a finite set. The producer retains semantic
equivalence keys only when coordinate expressions, root definitions, and all
original partial-domain guards agree; a representative of no greater depth
is retained. It does not add target-derived coefficients to the palette.
Search can use the claim to select among legal terms, but a constructor's
evaluation uses only its premise inputs, declared metric, and fixed option.

A returned `proof.depth` reports the depth of that DAG. A strict lower-bound
claim requires a complete negative result for the weaker policy or a separate
obstruction proof. A true scalar tautology does not force a geometric witness
of a particular depth. Depth-separation examples therefore use typed output
binders and explicit incidence, metric, or coordinate requirements that fix
the witness task.

## 7. Complete primitive signature and guards

All primitives inherit the definedness obligations of their arguments.
Write a line as `l=(a,b,c)`, its affine value as `l(P)`, and its tangent as
`v=(-b,a)`. For the metric `G=[[g,h],[h,j]]`, set

```text
N = (j*a-h*b, g*b-h*a)
d = a*N[0]+b*N[1] = j*a*a-2*h*a*b+g*b*b = v^T G v.
```

The expressions below are mathematical definitions of fixed primitives, not
user-programmable constructor bodies.

| Primitive | Arguments → result | Fixed option | Definition and extra guards |
|---|---|---|---|
| `midpoint` | Point, Point → Point | None | `(P+Q)/2`. |
| `affine` | Point, Point → Point | One declared `t` | `t*P+(1-t)*Q`; the first point receives weight `t`. |
| `barycenter` | Point repeated `m` times → Point | Declared length-`m` coefficient list | Sum of the weighted points; coefficient sum must be one. |
| `join` | Point, Point → Line | None | For `P=(x,y)`, `Q=(u,v)`, return `(y-v,u-x,x*v-y*u)`; require distinct points, equivalently `(y-v)^2+(u-x)^2 != 0`. |
| `meet` | Line, Line → Point | None | For `(a,b,c)` and `(d,e,f)`, return `((b*f-c*e)/(a*e-b*d),(c*d-a*f)/(a*e-b*d))`; require `a*e-b*d != 0`. |
| `parallel` | Point, Line → Line | None | Return `(a,b,-a*Px-b*Py)`; require `(a,b)` nonzero. |
| `perpendicular` | Point, Line → Line | None | Let `m=G*(-b,a)`; return `(m0,m1,-m0*Px-m1*Py)`; require `m0*m0+m1*m1 != 0`. |
| `project` | Point, Line → Point | None | Return `H=P-l(P)*N/d`; require `d != 0`. Metric invertibility is not a separate requirement. |
| `reflect` | Point, Line → Point | None | Return `2*H-P` with the preceding projection formula and guard. |
| `circle` | Point, Point → Circle | None | First point is the center; stored level is its quadrance to the second point. |
| `line_conic` | Line, Conic → Point | `+` or `-` | Quadratic root construction in Section 7.1. |
| `line_circle` | Line, Circle → Point | `+` or `-` | Convert the circle to its conic polynomial and use Section 7.1. |
| `line_conic_linear` | Line, Conic → Point | None | Linear restriction case in Section 7.1. |
| `line_circle_linear` | Line, Circle → Point | None | Convert the circle and use the linear restriction case. |
| `circle_circle` | Circle, Circle → Point | `+` or `-` | Subtract their conic polynomials to form the radical axis; require its first two coefficients not both zero; intersect that line with the first circle using the quadratic case. |
| `polar` | Point, Conic → Line | None | For conic coefficients `[A,B,C,D,E,F]` and point `(x,y)`, return `(2*A*x+B*y+D,B*x+2*C*y+E,D*x+E*y+2*F)`; require its first two coefficients not both zero. |

`perpendicular` and `project` have different guards. In an indefinite metric,
a nonzero isotropic tangent can have a well-defined perpendicular line parallel
to the original line, while orthogonal projection is undefined. In a rank-one
metric, projection onto a nonisotropic line can still be defined. None of these
cases is silently replaced by Euclidean geometry.

The implementation has no `circle_circle_linear`, general conic–conic
intersection, convex-hull, or piecewise conditional constructor. The finite
policy is exactly the signature above. A domain can explicitly gate a
primitive's undefined strata, or a different legal DAG can satisfy the claim.
An incomplete fixed DAG is rejected; the engine does not silently delete its
bad strata.

### 7.1 Quadratic and linear restrictions

For `l=(a,b,c)`, let `e=a*a+b*b`. Require `e != 0` and parameterize the line by

```text
base = (-c*a/e, -c*b/e)
direction = (-b,a)
X(t) = base + t*direction.
```

Substituting `X(t)` into the conic gives exactly `A*t*t+B*t+C`. The quadratic
primitive requires `A != 0` and `Delta=B*B-4*A*C >= 0`; it constructs the
nonnegative root `r` satisfying `r*r=Delta` and returns

```text
t_plus  = (-B+r)/(2*A)
t_minus = (-B-r)/(2*A).
```

Tangency `Delta=0` is admitted and the two branches then denote the same point.
A negative discriminant fails totality. The linear primitive instead requires
`A=0` and `B != 0`, and returns the point at `t=-C/B`. An identically zero
restriction does not define a unique intersection under either primitive.

The conic polynomial of a circle with center `(u,v)` and stored level `r` is

```text
[g, 2*h, j, -2*(g*u+h*v), -2*(h*u+j*v),
 g*u*u+2*h*u*v+j*v*v-r].
```

Two circles in one request use the same metric, so subtracting these
polynomials cancels their quadratic terms. `circle_circle` uses the resulting
affine polynomial as its radical axis. A zero normal or a linear rather than
quadratic restriction fails that primitive's stated guards.

### 7.2 Coordinate changes and branch labels

Under an invertible affine coordinate change `x'=M*x+b`, transport the metric
as `G'=M^(-T)*G*M^(-1)`. Transport a line by substituting
`x=M^(-1)*(x'-b)` into its affine equation; transport a conic by the same
substitution. A metric circle's center transforms as a point and its stored
quadrance level is unchanged. Native metric constructions then denote the
corresponding transformed points and lines wherever their guards hold.

`orient(A,B,C)` is multiplied by `det(M)`. Its equality to zero is invariant;
an ordered orientation claim must reverse its sign when `det(M)<0` if it is
intended to describe the same oriented condition.

The labels `+` and `-` denote the two signs in the implemented line-parameter
quadratic formula. They are not intrinsic labels such as “upper,” “left,” or
“counterclockwise.” Changing a line's coefficient orientation or changing
coordinates can exchange them. The palette containing both branches preserves
the unordered pair of intersection points under such changes. A one-branch
palette is an additional chart-sensitive policy restriction. For a parametric
coefficient rescaling whose sign varies, the branch permutation can differ
between allowed regions; no single fixed branch is promised to follow an
intrinsically labelled point across those regions. The constructor still uses
one fixed declared selector and never chooses a branch by inspecting the target.

## 8. Exact totality and algebraic branch graphs

An executed denominator condition is recorded before rational simplification.
Each nontrivial obligation records its predicate, `node`, `reason`, and
`roots_before`. Premise obligations use node `"premises"`; constructed values
use their DAG node identifier. Syntactically true obligations need no check;
other obligations, including repeated obligations, retain their execution
positions.

The initial context's obligations are checked first as a premise-signature
audit on the raw active base. Failure yields `REJECTED_NON_TOTAL_PREMISES`
before target-truth or mathematical construction-failure classification.
Separate candidate audit checks DAG syntax and policy legality before this
mathematical stage. The same
initial guards remain part of fixed-DAG replay and fixed/policy support
analysis under other axiom subsets. Semantic claim/support analysis instead
uses them to define `M_S`, the set of valid premise instances.

A nonrational square root introduces the next internal name `@root0`,
`@root1`, and so on. Its defining graph equation is `r*r=D` together with
`r>=0`. A nonnegative rational square with a rational root can be evaluated
directly without introducing another variable. The defining polynomial of a
later root can involve earlier roots.

If obligation `i` has `roots_before=k`, its totality query is exactly

```text
B_S(parameters) and Graph_0 and ... and Graph_(k-1) implies Guard_i.
```

The query is universally checked on every CAD cell. A discriminant guard is
recorded before its new root is introduced. Proving the obligations in order
therefore establishes that each required nonnegative-root graph has a solution
for every allowed preceding assignment. A later empty graph cannot make an
earlier undefined construction valid by vacuity.

After every obligation is valid, the observation query is

```text
B_S(parameters) and all constructed root graphs implies the strict target predicate.
```

The formulas are polynomialized exactly, with the sign treatment in Section
5.3. The CAD includes all sections and sectors, including nullified-polynomial
fibers and discriminant-zero sections. This is a totality proof for the
declared fixed DAG, not verification only at generic parameter values.

If an obligation fails, `total` and `valid` are false and the final observation
is not accepted. The normal checker can stop checking later obligations after
the first failure. `prefix_validity` nevertheless has one cumulative Boolean
entry per nontrivial obligation; later entries remain false. This sequence is
indexed by guard position, not by constructor depth or by the number of DAG
nodes.

## 9. Constructor DAG records

A DAG record has exactly `nodes` and `outputs`:

```json
{
  "nodes": [
    {"id":"n0","premise":"P"},
    {"id":"n1","premise":"A"},
    {"id":"n2","premise":"B"},
    {"id":"n3","op":"join","args":["n1","n2"]},
    {"id":"n4","op":"project","args":["n0","n3"]}
  ],
  "outputs": {"H":"n4"}
}
```

This is the DAG emitted for Section 14's projection request.

A premise node has exactly `id` and `premise`. A constructor node has `id`,
`op`, and `args`, with an optional `option`. IDs are distinct strings. Every
argument is an ID of an earlier stored record; forward, missing, and cyclic
references are rejected. Every operation and its exact argument sorts must
match a declared policy variant. All stored records must be reachable from a
returned output. `outputs` has exactly the binder names, and each referenced
record has the required sort.

For `affine`, `option` is the normalized rational string from the finite
palette, such as `"1/3"`. For `barycenter`, it is the normalized coefficient
list, such as `["2","-1"]`. For a quadratic primitive it is `"+"` or `"-"`.
For other primitives the producer omits `option`; `null` denotes the same
absence when reading a candidate. An undeclared option is illegal even if it
would be arithmetically meaningful.

Multiple argument references can name the same stored record. Serialization
merges identical recursive terms and preserves this reference relation. No
record stores an answer-derived coordinate payload, a custom evaluation body,
or a condition selecting a branch. All geometric coordinates and all guards
are reconstructed by evaluating the fixed primitive definitions.

## 10. Result statuses and mathematical meanings

Every ordinary result certificate has `version`, `input`, `status`, and
`queries`. `input` is the parsed original request. Other fields depend on the
status.

| Status | Meaning and principal fields |
|---|---|
| `PROVED` | A legal premise-only DAG is total on the active base and satisfies the native target. Fields: `proof`, `claim_supports`, `policy_supports`, `search`. |
| `REJECTED_NON_TOTAL_PREMISES` | The declared premise parametrization is undefined or ill-formed at an assignment in the raw active base. `premise_check` supplies the exact failed guard and assignment; `search` is `{"complete":false,"mode":"premise-signature-audit"}`. The target is not classified as false. |
| `FALSE_CLAIM` | The semantic claim fails on wellformed premises even with every named reference axiom active. Field `truth` supplies the semantic decision and exact counterexample; `search` records the preceding bounded search. `active_consistent` and `reference_consistent` report base consistency. |
| `INSUFFICIENT_AMBIENT_AXIOMS` | The reference semantic claim is true but the active semantic claim is false. `reference_truth` is the reference decision; `truth` is the active decision with counterexample. Both consistency fields are present. |
| `NO_CONSTRUCTION_IN_POLICY` | The active and reference semantic claims are true, but the complete finite declared grammar has no certifying DAG. Fields: `truth`, `reference_truth`, both consistency fields, and `search` with `complete=true`. |
| `INCONCLUSIVE` | A declared work or wall-clock limit, or a reported memory/recursion limit, interrupted the computation. Fields: `reason`, `search` with `complete=false` when enumeration was interrupted, and, for the counted-work route, `budget` with `limit` and `used`. This has no mathematical negative-completeness meaning. |
| `REJECTED_POST_HOC_TAINT` | Separate audit mode rejected a formal undeclared source, operation, node-data field, or coefficient/branch option. Fields: `candidate` and `reason`. |
| `REJECTED_INVALID_CONSTRUCTION` | Separate audit mode rejected a construction's depth, types, arity, topology, output references, unused records, or use of a known primitive disabled by the policy. Fields: `candidate` and `reason`. |
| `REJECTED_NON_TOTAL_CONSTRUCTION` | Separate audit mode found a legal candidate with a failed totality obligation. Fields: `candidate`, `audit`. |
| `REJECTED_NATIVE_OBSERVATION` | Separate audit mode found a legal total candidate whose native observation fails. Fields: `candidate`, `audit`. |

`REJECTED_POST_HOC_TAINT` is a formal rejection of an undeclared construction
source or operation. Examples include an unregistered `oracle` operation, a
reference to an undeclared premise or external datum, extra runtime data in a
node, and a scalar coefficient or branch outside the fixed option policy.
It does not infer historical intent or establish that the candidate actually
consulted an oracle. Ordinary construction errors have the separate
`REJECTED_INVALID_CONSTRUCTION` status. A reference to a declared later record
is a topology error; a reference to data not declared by any record is an
undeclared-source rejection.

After the active premise-signature audit succeeds, the engine searches for a
valid active construction. On exhaustive failure it checks reference truth,
followed by active truth if necessary. A
resource interruption can therefore return `INCONCLUSIVE` before semantic
truth has been decided. A successful search can have `search.complete=false`:
a found proof does not require exhausting every other term.

An ordinary search report has `complete`, `generated`, `retained`,
`equivalent_terms`, and `checks`. `generated` counts considered terms;
`retained` counts terms kept after the safe equivalence-key comparison;
`equivalent_terms` counts omitted equal-key terms; `checks` counts candidate
verification attempts. These are execution statistics, not theorem
identifiers. Candidate audit uses `{"complete":false,"mode":"candidate-audit"}`
after legal premises and a successful candidate check. Premise rejection uses
the separate `premise-signature-audit` mode. An interrupted report can have
only `complete:false`. Additional
policy-support searches have their own row reports; the main `search` record
does not aggregate every subset search.

The reference axioms need not be jointly satisfiable. Universal truth over an
empty base is treated as vacuous truth. Every proof has a required Boolean
`proof.vacuous`, true exactly when its active base is empty. Such proofs are
accepted and labelled explicitly. The support tables expose consistency
separately; `minimal_consistent` is the nonvacuous support classification.

For the three ordinary negative statuses, `active_consistent` tests the active
base and `reference_consistent` tests the base with all named axioms. A genuine
`FALSE_CLAIM` has a nonempty reference base. An
`INSUFFICIENT_AMBIENT_AXIOMS` result can have `reference_consistent=false`;
then reference truth is vacuous, rather than a restoration on any reference
model. `NO_CONSTRUCTION_IN_POLICY` can have an empty active base if the
grammar supplies no syntactic term of a required output sort: vacuous semantic
truth does not manufacture a constructor term.

These ordinary statuses are reached only after premise totality has been
proved on the active base. The raw and wellformed bases therefore agree for
both the active and the stronger reference restriction. Their countermodels
satisfy all typed-premise guards. For example, a premise coordinate `t/t` on
all real `t` yields `REJECTED_NON_TOTAL_PREMISES` at zero even when the target
is `true`; it does not yield `FALSE_CLAIM` for that target.

An existential-output counterexample is a parameter assignment for which no
wellformed output tuple satisfies the target. It is not merely an arbitrary
bad choice of output coordinates. The recorded quantifier or unique-linear
decision establishes the required absence of a satisfying output.

## 11. Proof, verification, and support records

### 11.1 Successful proof

`proof` has the following fields:

| Field | Meaning |
|---|---|
| `dag` | Legal DAG in Section 9's format. |
| `depth` | Maximum output depth, recomputed from the DAG. |
| `vacuous` | Required Boolean; true exactly when the active domain-plus-axioms base is empty. |
| `verification` | Exact totality and observation report described below. |
| `supports` | Every-subset support classification for this fixed emitted DAG. |

A verification report has `valid`, `total`, `step_checks`, `prefix_validity`,
`observation`, and `counterexample`. Reports from `verify_outputs` also carry
the reconstructed `depth` and `dag`.

The `premise_check` of `REJECTED_NON_TOTAL_PREMISES` has the first six fields,
without a constructed output DAG or depth. It checks the initial context
against the raw active base with observation predicate `true`. At least one
premise obligation fails, so `valid` and `total` are false and `observation`
is `null`; `counterexample` locates that failed guard exactly. Its evidence
queries are recorded in the ordinary top-level `queries` list.

Each `step_checks` row has `node`, `reason`, `roots_before`, and `check`.
`check` is an oracle summary. `observation` is an oracle summary after totality
has been proved, or `null` when totality fails. `counterexample` is the first
failed guard's exact assignment, or the failed observation's assignment when
the DAG is total. The report does not include a separate root-expression
payload to be trusted: replay of the DAG reconstructs those expressions.

The implemented guard reasons are `expression-denominator`,
`premise-line-nonzero`, `premise-conic-nonzero`, `output-line-nonzero`,
`output-conic-nonzero`, `join-distinct-points`, `meet-nonparallel`,
`parallel-line-nonzero`, `perpendicular-line-nonzero`,
`projection-nonisotropic-line`, `line-nonzero`, `quadratic-coefficient-zero`,
`quadratic-coefficient-nonzero`, `linear-coefficient-nonzero`,
`quadratic-discriminant-nonnegative`, `quadratic-denominator`,
`circle-radical-axis-nonzero`, and `polar-finite-line`. These labels identify
reconstructed mathematical obligations; they do not introduce user-defined
checking operations.

An oracle summary has:

| Field | Meaning |
|---|---|
| `valid` | The queried formula is true for every free-coordinate assignment. |
| `satisfiable` | The queried formula is true for at least one free-coordinate assignment. |
| `counterexample` | Exact free-coordinate assignment witnessing failure, or `null`. |
| `witness` | Exact free-coordinate satisfying assignment, or `null`. |
| `query` | Index into the certificate's `queries` when evidence recording is enabled. |

These truth values concern the actual query. For an implication query,
`satisfiable` can be true outside the antecedent's base and is not the
consistency flag of that base.

### 11.2 Semantic truth reports

In this subsection, the semantic base is the wellformed `M_S`. Neither a
linear-witness reduction nor general quantifier elimination treats an invalid
premise assignment as a target counterexample.

Every ordinary semantic truth report includes `valid`, `method`, `check`, and
`counterexample`, with these method-dependent additions:

| `method` | Interpretation and additional fields |
|---|---|
| `quantifier-free` | No existential output coordinates were required. |
| `linear-unique` | Required conjunctive linear equations determine a unique output tuple on the base. `semantic_witness` gives rational expressions and `definedness` records the pivot-guard check. |
| `rational-witness` | A rational output tuple satisfies the target, without a uniqueness assertion. It also records `semantic_witness` and `definedness`. |
| `linear-unique-counterexample` | The unique linear solution fails the target at an allowed regular parameter assignment. `regularity` gives the pivot conditions; `semantic_witness` gives that solution's expressions. This method is a negative decision. |
| `quantifier-elimination` | Exact elimination of the existential output-coordinate suffix. |
| `native-witness` | A support-table shortcut proves semantic truth using a valid constructed witness. It has `verification` and `counterexample:null`, rather than a separate `check` field. |

`semantic_witness` is evidence for semantic truth reduction. It is not a
constructor DAG, does not add a coefficient to the policy, and is not supplied
to the term enumerator. The checker validates the supplied rational
expressions' denominator conditions before cancellation on the region where
that witness is used. A rational-function expression is a record with
`numerator` and `denominator`. Each is a named sparse polynomial whose terms
are `[coefficient, [[variable, exponent], ...]]`; an empty monomial list denotes
the constant term. For example, this complete expression denotes `(t+1)/2`:

```json
{
  "numerator": [["1/2",[]],["1/2",[["t",1]]]],
  "denominator": [["1",[]]]
}
```

`regularity` uses Boolean literals or Boolean records. Its atoms have `op` and
`polynomial`, with this same named sparse-polynomial syntax. This diagnostic
syntax differs from both request atoms (`lhs`/`rhs`) and indexed CAD atoms
(`poly`).

### 11.3 Support tables

For `m` declared axiom names, the implementation checks all `2^m` subsets.
The classification is relative to these formulas and the declared real
parameter model class, not an independence theorem for arbitrary synthetic
geometries.

`proof.supports.scope` is
`"fixed-emitted-DAG-totality-and-native-observation"`. Its `table` rows have
`axioms`, `consistent`, `valid`, `total`, `prefix_validity`, `counterexample`,
and `checks`; `checks` has `steps` and `observation`. The result also has:

- `minimal`: all inclusion-minimal subsets with a valid fixed-DAG proof,
  allowing vacuous bases.
- `minimal_consistent`: all inclusion-minimal valid subsets with a nonempty
  raw base `B_S`.
- `construction_prefix_minimal`: an entry per cumulative guard position,
  listing the inclusion-minimal axiom subsets validating that prefix. These
  entries include premise guards and multiple guards of one primitive; they
  are not one entry per DAG node. This field permits vacuous bases.
- `construction_prefix_minimal_consistent`: the corresponding prefix
  classification restricted to nonempty raw bases.

`claim_supports.scope` is
`"semantic-claim-in-declared-real-algebraic-model-class"`. Its rows have
`axioms`, `consistent`, `valid`, and `decision`; it has `minimal` and
`minimal_consistent` with the corresponding semantic-claim meaning. Its
`consistent` flag and nonvacuous filter use the wellformed semantic base
`M_S=B_S and P`, not just `B_S`. Different
output witnesses may establish truth under different subsets. This is not a
search for one common DAG that works under every minimal subset, nor a list
of all legal proof DAGs. Bounded-policy existence is classified separately.

Consistency is scope-specific. `proof.supports` and `policy_supports` test
whether the raw `B_S` has a real parameter assignment; they require premise
totality on that entire base before accepting a proof. `claim_supports` tests
whether `M_S` has a real parameter assignment and asks the target only on such
wellformed instances. An implication over the relevant empty base is vacuous
and is excluded by that table's `minimal_consistent` filter.

For instance, with a premise coordinate `t/t` on an unrestricted raw domain,
the target `true` is semantically true on every wellformed instance `t!=0`.
Nevertheless a construction task on the raw domain requires an additional
condition excluding zero and is rejected without it. A raw domain can also
be nonempty while every declared line has zero normal there; then the raw
consistency flag is true and the semantic wellformed-base flag is false.

### 11.4 Supports for any construction in the bounded policy

Every `PROVED` certificate also has `policy_supports`, with scope
`"bounded-policy-construction-existence"`, `complete:true`, `table`, `minimal`,
and `minimal_consistent`. It decides, for every axiom subset, whether at least
one DAG from the declared finite grammar is total and proves the claim on
that subset's entire raw base `B_S`; premise totality is part of this
requirement. Its `consistent` flag uses the raw base. The single DAG can depend on the chosen axiom
subset; it cannot choose a different branch or term at each parameter value.

Each row has `axioms`, `consistent`, `valid`, and `basis`, with additional
fields determined by the basis:

| `basis` | `valid` | Evidence |
|---|---|---|
| `emitted-dag` | `true` | The main `proof.dag` proves this row. |
| `alternative-dag` | `true` | `dag` gives another legal construction; `search` gives the search report finding it. |
| `false-claim` | `false` | `counterexample` is an exact countermodel of the checked semantic-claim row, so no construction can prove the target on that base. |
| `exhaustive-search` | `false` | `search.complete=true` records complete exhaustion of the finite policy under this subset. |

The checker replays positive-row DAGs and independently exhausts the policy
for an `exhaustive-search` row. Semantic impossibility rows use the already
checked semantic countermodel. The producer's counted budget applies to
additional subset searches; exhaustion makes the whole requested result
`INCONCLUSIVE` rather than returning an incomplete antichain as complete.

The three distinct questions are:

| Record | Quantifier structure |
|---|---|
| `proof.supports` | The particular emitted DAG, including its premise signature, is total and valid for every assignment in raw `B_S`. |
| `policy_supports` | There exists a DAG in the finite declared policy whose premise signature and construction are total and valid for every assignment in raw `B_S`. |
| `claim_supports` | For every wellformed premise assignment in `M_S`, there exists a wellformed output tuple satisfying the target, regardless of constructibility. |

These antichains need not agree. Two different premise witnesses can require
different minimal axiom subsets even when the main emitted witness uses only
one of them. A semantically true claim can have empty semantic support but
require axioms to make any allowed constructor valid.

## 12. Exact samples and CAD evidence

### 12.1 Assignments and algebraic scalar descriptors

A witness or counterexample assignment has exactly parallel `variables` and
`values` lists. For example:

```json
{"variables":["t"],"values":["0"]}
```

For a closed formula the assignment can be
`{"variables":[],"values":[]}`. This is a real empty-coordinate assignment,
not absence of a witness. Absence is JSON `null`.

Every scalar value is a canonical rational string or an ordered real-algebraic
record. This complete record denotes the positive square root of two:

```json
{
  "type": "real_algebraic",
  "defining_polynomial": ["-2","0","1"],
  "isolating_interval": ["1","2"],
  "expression": ["0","1"],
  "squarefree": true
}
```

Polynomial and expression coefficients use ascending powers. Each coefficient
can itself be an exact scalar descriptor for an earlier algebraic extension.
The defining polynomial must have positive degree, nonzero leading
coefficient, and no repeated factor. The rational open interval must isolate
exactly one real root and neither endpoint may be a root. The scalar value is
the `expression` polynomial evaluated at that selected root.

The defining polynomial need not be irreducible. Equality, ordering, and
division are interpreted at the selected real embedding; a reducible
polynomial is not falsely treated as defining an irreducible field quotient.
The reader checks squarefreeness, interval orientation, endpoint exclusion,
and root count exactly. It decodes an entire coordinate list in a compatible
ordered algebraic tower. Two descriptors can denote the same number without
being identical JSON records, and an algebraic descriptor does not by itself
assert that its value is irrational.

### 12.2 Variable ordering

The exact order is recorded in each query's outer `variables` list:

- Ordinary quantifier-free queries use the lexicographic order of variable
  names remaining in the normalized formula. This can differ from declaration
  order and can include `@root` variables. Variables eliminated by exact
  simplification are absent.
- General semantic claim elimination uses all declared parameters in
  declaration order, followed by output coordinates in binder order. Binder
  `i` has coordinates `@outputi_0`, `@outputi_1`, and so on: two for Point,
  three for Line or Circle, six for Conic. Those output coordinates form the
  existential suffix.
- A counterexample reports the free prefix of its particular query. A
  quantifier-free reduction can therefore omit declared parameters unused in
  that reduction. Such omitted parameters can receive arbitrary real values
  when completing the assignment. Constructor-root coordinates that remain
  in a guard query are reported explicitly.

The formula compiler rejects duplicate order names, non-string names, and
orders omitting a variable used in the formula. Internal `@` names are valid
in generated query orders.

### 12.3 Query record and polynomial syntax

Every `queries` entry has `variables`, `polynomials`, `formula`, `quantifiers`,
and `cad`. Query indices are zero-based positions in that list. Repeated
queries can refer to one recorded entry.

For `n` ordered variables, a sparse polynomial is a list of terms
`[canonical_rational_string,e0,...,e(n-1)]`, with nonnegative integer
exponents. For instance, in order `["x","y"]`, the complete polynomial

```json
[["3/2",2,0],["-1",0,1]]
```

denotes `3*x*x/2-y`. The empty list denotes zero. Repeated monomials are summed
exactly by the low-level reader.

A CAD atom is `{"op":"=","poly":0}` or the analogous atom for one of the
other five relations; it compares that indexed polynomial with zero.
Constants are `{"op":"true"}` and `{"op":"false"}`. Boolean nodes have
`op` and `args`, with the same logical operations and arities as Section 5.2.

The query's `quantifiers` is an outer-to-inner suffix list of `"exists"` or
`"forall"`. Empty means no suffix quantification. The producer's general
claim check uses existential output suffixes; the kernel also supports mixed
suffixes. The `cad.variables` names are positional `v0`, `v1`, and so on;
position maps them to the query's outer variable names.

### 12.4 Complete CAD record

The `cad` record has these fields:

| Field | Meaning |
|---|---|
| `kind` | `"cad"`. |
| `variables` | Positional ordered names. |
| `projection_operator` | `"all_coefficients_reducta_principal_subresultants"`. |
| `levels` | Projected polynomial lists at every lifting level, with `level`, `variables`, and `polynomials`. |
| `cells` | The complete lifting tree, including all root sections and open sectors. |
| `elimination` | Original-polynomial leading coefficients, discriminants, derivative resultants, and pairwise resultants; absent for the special zero-variable record. |
| `quantifiers` | Internal suffix records with positional `var` and `kind`. |
| `free_dimension` | Number of unquantified coordinates. |
| `truth_cells`, `false_cells` | IDs of true and false cells at the free level. |
| `final_cells` | IDs at that free level for quantified decisions, or at level `n` for ordinary decisions. |
| `universal`, `existential` | Whether all or some free-level cells are true. |
| `satisfying_sample`, `counterexample_sample` | Exact free-coordinate tuples, or `null`. |
| `truth` | Added by the quantified wrapper: a Boolean for a closed formula, otherwise `null`. It need not be present in an ordinary `decide` record. |

Every cell has `id`, `parent`, `level`, `dimension`, `kind`, `sample`, `signs`,
and `children`. The level-zero base cell has no parent. Higher cells have
`stack_index`; a root section also has `root_index`. Formula truth appears on
terminal cells and on the quantified levels needed for suffix evaluation.
A decisive existential or universal step can record `witness_child`.

`sample` is the exact tuple through that cell's level. `signs` gives signs
`-1`, `0`, or `1` of that level's polynomial list; only at the full terminal
level is this the original query polynomial ordering. `dimension` counts
sector choices along the path. It is a CAD-cell dimension, not a promise of a
Whitney stratification or a complete cell-adjacency structure.

Each lifted parent has `stack_certificate` with the next `level`,
`specialized_polynomials`, `nullified_indices`, `union_squarefree`,
`sturm_chain`, `isolators`, and `infinity_signs`. Univariate coefficient lists
use ascending powers. The isolators are rational open intervals. A nullified
polynomial is zero throughout the relevant cylinder by the full projection
conditions; its omission from that stack's nonzero root union is recorded.
No lower-dimensional cells are removed because they have measure zero.

For zero variables, the CAD has one base cell with sample `[]`; each input
polynomial is a constant. This case decides a closed Boolean combination of
exact constants without inventing an auxiliary parameter.

## 13. Independent mathematical verification boundary

`checker.py` does not import the producer or accept its search verdict as a
proof. It reconstructs candidate DAG types, options, depth, guards, and native
observations; recomputes exact mathematical obligations and support tables;
checks supplied exact counterexamples and CAD evidence; and separately
enumerates the finite policy before accepting `NO_CONSTRUCTION_IN_POLICY`
or a negative policy-support row based on exhaustive search.
An `INCONCLUSIVE` record does not become a nonconstructibility theorem.

The checker shares `model.py`, `geometry.py`, and `exact.py` as its explicitly
trusted mathematical signature and arithmetic/CAD kernel. Its producer-free
entry point and its separate enumeration/acceptance logic are independent of
`engine.py`; the arithmetic and geometric formulas are not independently
authored second implementations. The proof boundary is exact mathematical
recomputation and the documented CAD theorem, not a claim that unrelated
implementations have agreed.

Input syntax has no auxiliary DAG outside separate audit mode and no hidden
numeric payload or CLI callback for constructor evaluation. Explicit typed
premises, the metric, and finite policy options are the only construction
sources. The target selects which legal generated DAG proves the claim; it
does not create new primitives or alter an executed branch selector.

The Python function `checker.verify(certificate, budget=None)` returns a
record with `status:"VERIFIED"`, the original `certified_status`, a
`verification` description, `exact_queries_checked`, and
`exact_samples_checked`. A verified proof additionally reports `depth`,
`vacuous`, `minimal_consistent_supports` for the emitted DAG, and
`minimal_consistent_policy_supports` for the whole bounded grammar. The three
ordinary negative statuses also return checked `active_consistent` and
`reference_consistent`. `NO_CONSTRUCTION_IN_POLICY` adds an
`independent_search` report with `complete`, `generated_terms`,
`retained_total_terms`, and `output_tuples_checked`.

A verified `REJECTED_NON_TOTAL_PREMISES` result adds `premises_total:false`.
The checker reconstructs the initial context and checks its supplied
`premise_check` against the raw active base. Before accepting an ordinary
false-claim, insufficient-axiom, no-construction, or native-construction
rejection status, it instead requires the active premise signature to be
total. This prevents an undefined input family from being accepted as a
counterexample to a target that is true on valid premises.

When the submitted producer status is `INCONCLUSIVE`, the checker can verify
its supplied exact facts and return `certified_status:"INCONCLUSIVE"` with
`mathematical_conclusion:null`; this does not certify truth or impossibility.
That accepted unresolved record exits with code zero. If the checker itself
runs out of its independent search budget or reports a memory/recursion
resource failure, its CLI instead returns `status:"INCONCLUSIVE"` and exit
code two. Invalid mathematical evidence gives `REJECTED_CERTIFICATE` and
exit code one. The Python API raises `ValueError` for mathematical rejection
and `Exhausted` for its counted enumeration budget.

## 14. Complete projection example

This is the actual request generated as
`probes/01-projection-depth2.json` by `probes.py`. It gives three premise
points and asks for the altitude foot together with its native metric
relations. It supplies no auxiliary construction.

```json
{
  "version": "Q104/1",
  "parameters": ["t"],
  "domain": true,
  "premises": {
    "A": {"sort":"Point","coordinates":[0,0]},
    "B": {"sort":"Point","coordinates":[1,{"param":"t"}]},
    "P": {"sort":"Point","coordinates":[0,1]}
  },
  "policy": {"constructors":["join","project"],"max_depth":2},
  "claim": {
    "binders": [{"name":"H","sort":"Point"}],
    "predicate": {
      "op": "and",
      "args": [
        {"op":"=","lhs":["orient","A","B","H"],"rhs":0},
        {"op":"=","lhs":["dot","H","P","A","B"],"rhs":0},
        {"op":">=","lhs":["quadrance","P","H"],"rhs":0},
        {"op":"=","lhs":["quadrance","P","A"],
         "rhs":["+",["quadrance","P","H"],["quadrance","H","A"]]}
      ]
    }
  }
}
```

The emitted DAG is the one in Section 9, with depth two. Its join normal is
`(-t,1)`, its projection denominator is `1+t*t`, and its foot is
`(t/(1+t*t),t*t/(1+t*t))`. The denominator is positive for every real `t`,
including zero. Changing only `max_depth` to one removes the necessary line
intermediate from the available output grammar and gives the bounded-policy
negative control generated as `02-projection-depth1-obstruction`.

The 17 generated requests exercise the projection above, a three-step projection, Pappus
incidence and its depth-one control, quadratic equilateral witnesses and their
linear-policy control, a parallel-line degeneracy and its gated version,
ambient-metric sensitivity, an irreducible cubic witness obstruction, a false
strict-square claim, a tangent discriminant stratum, a projective reciprocal
witness and its affine-policy obstruction, and a projection obstruction in
the incidence-only family. Their expected
statuses are explicit in `probes.EXPECTED`; the tests obtain each result from
the same constructor interpreter and search rather than dispatching on those
probe names.
