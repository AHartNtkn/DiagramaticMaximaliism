# Q107 input, proof, and checker formats

This document specifies the implemented interfaces in `engine.py`,
`checker.py`, `model.py`, `geometry.py`, `guarded.py`, `obstructions.py`, and
`incidence_models.py`. The native constructor semantics are Cartesian over the
real numbers, with rational input formulas and exact real-algebraic decisions.
The separate finite incidence interface has no coordinate interpretation.

## 1. Native request: `Q107/1`

A native request is a JSON record with the following fields. Undeclared fields
are rejected.

| Field | Required | Meaning or default |
| --- | --- | --- |
| `version` | Yes | The string `"Q107/1"`. |
| `parameters` | Yes | A finite list of distinct scalar parameter names. Parameters range over all real assignments satisfying the declared domain and active axioms. |
| `domain` | Yes | A Boolean predicate in the syntax below. |
| `premises` | Yes | A map from names to typed geometric seed records. |
| `policy` | Yes | The finite constructor policy and depth/branch bounds. |
| `claim` | Yes | The output binders and conclusion predicate. |
| `base_dimension` | No | Integer `2` or `3`; default `2`. |
| `ambient_constants` | No | A map of named rational geometric constants; default `{}`. |
| `metric` | No | The three scalar entries `[g00,g01,g11]` of the symmetric planar matrix; default `[1,0,1]`. |
| `axioms` | No | A map from names to optional premise predicates; default `{}`. |
| `active_axioms` | No | A duplicate-free list of axiom names selected for the requested proof. Default: every declared axiom. |
| `guard_vocabulary` | No | A map from guard-atom names to premise-only predicates; default `{}`. |
| `label` | No | An annotation ignored by synthesis and mathematical checking. |

Parameter, premise, ambient-constant, binder, axiom, and guard names use the
ASCII identifier grammar `[A-Za-z_][A-Za-z_0-9]*`. Premise and ambient names must
be distinct from one another and from parameter names. Output binder names
must also be distinct from these names and from one another.

The legal domain under an axiom subset `S` is `domain` conjoined with precisely
the predicates named in `S`. The producer first checks that every supplied seed
record and metric expression is defined on the entire active legal domain.
An undefined seed is not silently removed from that domain.

Guard names and axiom names are sorted lexicographically before they determine
bit positions or support-table order. Reordering JSON map members has no
mathematical effect. Premise coordinates may use parameters and arithmetic,
but may not reference another geometric record. This prevents declaration-order
dependencies between seed records.

For `base_dimension: 2`, `premises` may use only planar sorts. Spatial frame
points, lines, and planes must instead be declared in `ambient_constants`.
Every scalar entry of an ambient constant must normalize to a rational
constant, rather than depend on a parameter. For `base_dimension: 3`, planar
and spatial seed sorts are both accepted. Constructor permissions still come
entirely from `policy.constructors`.

### Exact numbers

JSON scalar constants are integers or rational strings such as `"-3/7"`.
The accepted string grammar is
`-?(0|[1-9][0-9]*)(/[1-9][0-9]*)?`. Fractions are normalized exactly; for
example, input `"2/4"` denotes `1/2`. Use canonical fraction strings in DAG
`option` fields, as specified in Section 5.

Floating-point JSON numbers, decimal/exponent notation, `NaN`, infinity, and
duplicate JSON record fields are rejected. Booleans are predicates or guard
bits, not scalar numbers. There is no numeric tolerance.

### Planar and spatial metrics

The planar matrix is

\[
G=\begin{pmatrix}g_{00}&g_{01}\\g_{01}&g_{11}\end{pmatrix}.
\]

The scalar entries may be rational parameter expressions. The implementation
does not assume positive definiteness. To require a Euclidean metric, put
`g00 > 0` and `g00*g11-g01*g01 > 0` in the domain or selected axioms. The
constructor definitions below remain explicit rational formulas with their
declared domains when those inequalities are absent.

Spatial `quadrance3`, `perpendicular3`, and `project3` use the identity matrix
in the declared spatial chart. There is no `metric3` field. `paraboloid` and
`power_plane` use the planar matrix `G` in their lifting formulas. Arbitrary
affine chart changes require the corresponding metric transport for metric
statements; the spatial identity matrix is not transported automatically.

## 2. Geometric seed sorts

All coordinate and coefficient entries below are scalar expressions.

| Sort | Exact record fields | Stored scalar order | Required well-formedness |
| --- | --- | --- | --- |
| `Point` | `sort`, `coordinates` of length 2 | `[x,y]` | Every entry is defined. |
| `Line` | `sort`, `coefficients` of length 3 | `[a,b,c]`, denoting `a*x+b*y+c=0` | `a*a+b*b != 0`. |
| `Circle` | `sort`, `center` of length 2, `radius_squared` | `[cx,cy,r2]` | Every entry is defined. |
| `Conic` | `sort`, `coefficients` of length 6 | `[xx,xy,yy,x,y,constant]` | At least one coefficient is nonzero. |
| `Point3` | `sort`, `coordinates` of length 3 | `[x,y,z]` | Every entry is defined. |
| `Line3` | `sort`, `point` of length 3, `direction` of length 3 | `[px,py,pz,ux,uy,uz]`, denoting `p+s*u` | `u·u != 0`. |
| `Plane` | `sort`, `coefficients` of length 4 | `[a,b,c,d]`, denoting `a*x+b*y+c*z+d=0` | `a*a+b*b+c*c != 0`. |

For a circle, the defining expression at a planar point `x` is
\((x-c)^TG(x-c)-r^2\). A `Circle` record does not itself require `r2 >= 0`.
For a positive definite metric, a negative value denotes an empty real
quadratic locus. Put the nonnegativity requirement in the legal domain when
the intended input class excludes it. A zero radius is permitted.

For a conic, the defining polynomial is

\[
a x^2+bxy+c y^2+dx+ey+f.
\]

The all-zero polynomial is rejected. Reducible conics and conics with no real
points are permitted; an intersection constructor must separately establish
its own domain conditions.

Lines and planes are stored coefficient tuples, not normalized equivalence
classes. Nonzero scalar multiples denote the same geometric line or plane,
but `entry` observes the stored tuple. A `Line3` has a selected base point and
direction; changing either while preserving the denoted line need not preserve
its entries.

## 3. Scalar observations and predicate syntax

### Scalar expressions

The following are the complete scalar forms. In the table, `a`, `b`, and
`a1` denote scalar expressions; `P`, `L`, and other capital names denote
declared geometric names of the specified sort.

| Form | Meaning and restrictions |
| --- | --- |
| An integer or rational string | Exact rational constant. |
| `{"param":"t"}` | The declared real parameter `t`. |
| `["+",a1,a2]` | Sum; any positive number of arguments is allowed. |
| `["*",a1,a2]` | Product; any positive number of arguments is allowed. |
| `["-",a,b]` | Difference; exactly two arguments. |
| `["/",a,b]` | Quotient; exactly two arguments, with the additional obligation `b != 0`. Forbidden in guard-atom syntax. |
| `["neg",a]` | Negation. |
| `["square",a]` | Square. |
| `["pow",a,n]` | Nonnegative integer power; `n` is a literal integer, not a scalar expression or Boolean. |
| `["coord","P",i]` | Entry `i` of a `Point`; `i` is `0` or `1`. |
| `["coord3","P",i]` | Entry `i` of a `Point3`; `i` is `0`, `1`, or `2`. |
| `["entry","A",i]` | Entry `i` of any geometric sort, using the stored order in Section 2. |
| `["quadrance","P","Q"]` | `(P-Q)^T G (P-Q)` for two planar points. |
| `["orient","A","B","C"]` | `det(B-A,C-A)` for three planar points. |
| `["dot","A","B","C","D"]` | `(B-A)^T G (D-C)` for four planar points. |
| `["line_value","L","P"]` | `a*x+b*y+c`, for a planar line and point. |
| `["conic_value","K","P"]` | The conic's defining polynomial at the planar point. |
| `["circle_value","C","P"]` | `(P-center)^T G (P-center)-radius_squared`. |
| `["quadrance3","P","Q"]` | The identity-metric squared distance between two spatial points. |
| `["plane_value","H","P"]` | `n·P+d`, for a plane and spatial point. |
| `["line3_residual","L","P",i]` | Entry `i`, for `i` in `0,1,2`, of `(P-p)×u`, where `L=(p,u)`. |

A spatial point is incident with a `Line3` exactly when all three
`line3_residual` entries vanish. `plane_value == 0` expresses point-plane
incidence. These formulas avoid an arbitrary coordinate pivot.

Only parameter/arithmetic forms may appear in seed coordinates. Domain,
axiom, and guard predicates may additionally observe premise and ambient
records. The conclusion may also observe its named output binders. A predicate
cannot refer directly to a DAG's internal node identifier; expose a desired
result through an output binder.

There is no scalar `sqrt` expression and no scalar output sort. Quadratic
algebraic values arise from the declared intersection constructors. A scalar
witness can be expressed as a coordinate of an output point.

### Predicates

Predicates are JSON `true` or `false`, a comparison record, or a Boolean
operation record:

```json
{"op":"=","lhs":["coord","P",0],"rhs":{"param":"t"}}
```

The comparison operators are `=`, `!=`, `<`, `<=`, `>`, and `>=`; the record
has exactly `op`, `lhs`, and `rhs`.

Boolean records have exactly `op` and `args`. `and` and `or` accept any finite
argument list, including the empty list; their empty values are respectively
true and false. `not` takes one predicate. `implies` and `iff` take two.

Division in a predicate uses strict definedness: every divisor appearing
anywhere in that predicate must be nonzero, and this requirement is conjoined
with its Boolean value. Boolean connectives do not provide lazy evaluation of
partial scalar expressions. Thus an expression such as `t/t` retains `t != 0`
even if rational-function normalization cancels it to `1`.

Native predicates are quantifier-free input formulas. Universal quantification
over legal premise parameters and the constructed output semantics belong to
the checker. The exact arithmetic module also exposes quantified real formulas
for internal decisions; that is not an additional native request syntax.

### Output claim

`claim` has exactly `binders` and `predicate`. Each binder has exactly `name`
and `sort`, with a sort from Section 2. The binder list may be empty for a truth
claim. A successful branch supplies one DAG output of the declared sort for
each binder, and its conclusion must hold at every legal assignment satisfying
that branch's guard.

The claim never supplies numerical values to the constructor search. Numerical
seeds come from the declared premise/frame records and finite constructor
options. Completeness is relative to precisely that declared seed data.

## 4. Constructor policy and depth

`policy` has the following fields and no others:

| Field | Required | Meaning |
| --- | --- | --- |
| `constructors` | Yes | A duplicate-free finite list of constructor names from Section 5. |
| `max_depth` | Yes | A nonnegative integer. Premise/frame references have depth zero; a constructor has depth one plus the maximum depth of its arguments. |
| `max_branches` | No | A positive integer; default `1`. Bounds the number of branches in the cover. |
| `affine_weights` | No | A duplicate-free finite list of rational weights. Required and nonempty if `affine` is permitted. |
| `barycentric_weights` | No | A duplicate-free finite list of rational coefficient lists, each of length at least two and sum one. Required and nonempty if `barycenter` is permitted. |
| `branches` | No | A duplicate-free list drawn from `["+","-"]`; default both. These are quadratic-formula root choices, not guarded-cover branches. |

The engine introduces no rational constructor coefficient outside these finite
palettes. Fixed constants in the definitions of named constructors, such as the
factor `1/2` in `midpoint`, remain part of their specified semantics. There is
no arbitrary expression or callback constructor.

Depth measures native constructor steps. A quadratic intersection is one
constructor step even though its definition uses a discriminant and a square
root. Stored references can be reused by several later nodes. No independent
node-count bound is required for the finite-depth completeness statement:
the signature, option lists, seed list, and arities are finite.

## 5. Complete constructor signature

Every argument's earlier definedness obligations remain required. The
conditions below are additional obligations, checked on the entire applicable
guard stratum, including its boundaries.

### Planar constructors

In this table a line is \(L=(a,b,c)\), a planar point is a column vector,
\(G\) is the declared planar matrix, and
\(J=\operatorname{adj}(G)\).

| Constructor | Argument sorts → result sort | Definition and additional conditions |
| --- | --- | --- |
| `midpoint` | `Point, Point → Point` | `(P+Q)/2`; total. |
| `affine` | `Point, Point → Point` | `w*P+(1-w)*Q`; `option` selects a declared weight `w`. |
| `barycenter` | `Point` repeated `n` times `→ Point` | `sum(w_i*P_i)`; `option` selects a declared coefficient list of length `n`. |
| `join` | `Point, Point → Line` | The line through the two points; requires distinct points. |
| `meet` | `Line, Line → Point` | The unique finite intersection; for normals `(a,b)` and `(d,e)`, requires `a*e-b*d != 0`. |
| `parallel` | `Point, Line → Line` | `(a,b,-a*P_x-b*P_y)`; requires `(a,b) != (0,0)`. |
| `perpendicular` | `Point, Line → Line` | A line through `P` with covector `G*(-b,a)`; requires that covector to be nonzero. |
| `project` | `Point, Line → Point` | Set `n=J*(a,b)` and return `P-n*(a*P_x+b*P_y+c)/((a,b)·n)`; denominator must be nonzero. |
| `reflect` | `Point, Line → Point` | `2*project(P,L)-P`; the same denominator condition. |
| `circle` | `Point, Point → Circle` | Center at the first point, radius squared equal to their planar quadrance; total. |
| `line_conic` | `Line, Conic → Point` | Quadratic intersection specified below; `option` is `"+"` or `"-"` from the root palette. |
| `line_circle` | `Line, Circle → Point` | Convert the circle to its quadratic polynomial, then use `line_conic`. |
| `line_conic_linear` | `Line, Conic → Point` | Linear specialization specified below; has no root-choice option. |
| `line_circle_linear` | `Line, Circle → Point` | The same linear specialization after circle conversion. |
| `circle_circle` | `Circle, Circle → Point` | Intersect the first circle with the line obtained by subtracting the two circle polynomials; requires a nonzero line normal and the quadratic intersection conditions. |
| `polar` | `Point, Conic → Line` | For conic `(a,b,c,d,e,f)` and point `(x,y)`, returns `(2*a*x+b*y+d, b*x+2*c*y+e, d*x+e*y+2*f)`; its first two entries must not both vanish. |

For `join`, the coefficients returned for points `(x,y)` and `(u,v)` are
`(y-v,u-x,x*v-y*u)`. No rescaling to a canonical projective coefficient tuple
is performed.

For a line-conic intersection, the prescribed line parameterization is

\[
p=\frac{-c(a,b)}{a^2+b^2},\qquad v=(-b,a),\qquad x(s)=p+sv.
\]

The line must be nonzero. Substitute `x(s)` into the conic to obtain
\(A s^2+B s+C\). A quadratic constructor requires \(A\ne0\) and
\(\Delta=B^2-4AC\ge0\), and returns

\[
p+\frac{-B\mathbin{\pm}\sqrt\Delta}{2A}v.
\]

The square root is the unique nonnegative real root. A linear constructor
requires \(A=0\) and \(B\ne0\), and returns \(p-(C/B)v\). A line lying
entirely on a degenerate conic does not determine a unique point and fails both
constructor domains. A tangent intersection with `Delta=0` is permitted; the
two quadratic choices then agree.

### Spatial and lifting constructors

Here `p`, `q`, and `r` are spatial points; a spatial line is `(p,u)`; a plane is
`(n,d)` with equation `n·x+d=0`. Spatial dot products in the formulas below use
the identity metric. Cross products have their usual ordered-coordinate
definition.

| Constructor | Argument sorts → result sort | Definition and additional conditions |
| --- | --- | --- |
| `lift` | `Point → Point3` | `(x,y) ↦ (x,y,0)`; total. |
| `paraboloid` | `Point → Point3` | `p ↦ (p_x,p_y,p^T G p)`; total. |
| `power_plane` | `Circle → Plane` | For center `c` and radius squared `r2`, the plane `z-2*c^T*G*(x,y)+c^T*G*c-r2=0`; total. Its `z` coefficient is `1`. |
| `project_base` | `Point3 → Point` | `(x,y,z) ↦ (x,y)`; total. |
| `project_xz` | `Point3 → Point` | `(x,y,z) ↦ (x,z)`; total. |
| `project_line_base` | `Line3 → Line` | Projects the whole line to the base coordinate plane; requires `u_x*u_x+u_y*u_y != 0`, then returns `(-u_y,u_x,u_y*p_x-u_x*p_y)`. |
| `restrict_plane` | `Plane → Line` | For coefficients `(a,b,c,d)`, returns `(a,b,d)`; requires `a*a+b*b != 0`. |
| `join3` | `Point3, Point3 → Line3` | `(p,q-p)`; requires distinct points. |
| `midpoint3` | `Point3, Point3 → Point3` | `(p+q)/2`; total. |
| `join_plane` | `Point3, Point3, Point3 → Plane` | `n=(q-p)×(r-p)`, then `(n,-n·p)`; requires `n·n != 0`. |
| `meet_plane_plane` | `Plane, Plane → Line3` | For `(n,d1)`, `(m,d2)`, put `v=n×m` and `p=((d2*n-d1*m)×v)/(v·v)`; return `(p,v)`. Requires `v·v != 0`. |
| `meet_line_plane` | `Line3, Plane → Point3` | `p-u*(n·p+d)/(n·u)`; requires `n·u != 0`. |
| `meet_line_line3` | `Line3, Line3 → Point3` | For `(p,u)`, `(q,v)`, put `w=u×v`; require `(q-p)·w=0` and `w·w != 0`, then return `p+u*(((q-p)×v)·w)/(w·w)`. |
| `perpendicular3` | `Point3, Plane → Line3` | `(p,n)`; requires `n·n != 0`. |
| `project3` | `Point3, Plane → Point3` | `p-n*(n·p+d)/(n·n)`; requires `n·n != 0`. |

`meet_plane_plane` chooses a particular base point perpendicular to the
intersection direction. The denoted line is the geometric intersection, but
this selected base point is chart-dependent. `entry` observes that selection.
Incidence invariance must compare denoted lines, not require equality of their
stored six-coordinate tuples.

All these operations appear explicitly as named DAG nodes. A lifted proof uses
the ordinary `PROVED` certificate format; there is no separate lifted status,
hidden lift macro, or extra coefficient field.

## 6. DAGs and guarded covers

### DAG records

A DAG has exactly `nodes` and `outputs`. `nodes` is a topologically ordered
list. Each node is one of:

```json
{"id":"n0","premise":"O"}
```

```json
{"id":"n2","op":"meet","args":["n0","n1"]}
```

A premise reference may name either `premises` or `ambient_constants`.
Constructor nodes have `id`, `op`, `args`, and optionally `option`. Node
identifiers are distinct strings. Every argument must name an earlier node;
forward references, cycles, extra channels, and unknown constructors are
rejected. Every constructor must also be permitted by the input policy.

An `affine` node's option is the canonical rational string for a declared
weight, for example `"1/3"`. A `barycenter` option is a list of canonical
rational strings, for example `["1/2","1/2"]`, exactly matching a declared
tuple and the argument count. The three quadratic intersection constructors
use a declared `"+"` or `"-"` option. Other constructors omit `option` or use
JSON `null`.

`outputs` maps every output-binder name to exactly one node identifier of the
declared sort. No other output name is allowed. Every stored node must be
reachable by following argument references backward from some output; unused
stored nodes are rejected. For a claim with no binders, the DAG is
`{"nodes":[],"outputs":{}}`.

### Guard records

A guard has exactly one field, `cells`, whose value is a list of distinct
Boolean lists. If there are `r` declared guard atoms, every Boolean list has
length `r`, in lexicographically sorted guard-name order. For each list, a true
bit selects its atom and a false bit selects its negation; the list denotes
their conjunction. The guard denotes the disjunction of its lists.

For example, if the sorted atoms are `left` and `zero`, the guard

```json
{"cells":[[false,true],[true,true]]}
```

denotes `zero`, regardless of `left`. With no declared atoms,
`{"cells":[[]]}` is true and `{"cells":[]}` is false. The format is the
complete Boolean closure of the declared finite vocabulary, not an additional
arithmetic expression language.

Guard-atom definitions may use only premise parameters and named premise/frame
observations. Their syntax must not use division. They cannot reference output
binders, constructed DAG nodes, the target truth value, or an oracle. Changing
the claim while keeping the premises, vocabulary, and guard record fixed does
not change guard evaluation. The checker enforces this declared dependency
condition; it does not infer how a human originally selected the vocabulary.

### Cover records and canonical form

A cover is a JSON list of records, each with exactly `guard` and `dag`.
The number of records is at most `max_branches`. Accepted positive
certificates satisfy all of the following on the active legal domain:

1. Every supplied premise/frame record is defined.
2. The guards cover every legal assignment.
3. The guards are pairwise disjoint on legal assignments.
4. Every node of each branch DAG is defined whenever its guard holds.
5. The conclusion holds for that branch's outputs everywhere on the stratum.
6. Every stored branch has at least one active legal assignment.

The implementation uses disjoint covers. It does not accept overlapping
branches by comparing their outputs for compatibility. Logically impossible
Boolean atom patterns may occur in guard syntax, but they cannot supply the
only assignments of a stored active branch.

When the active legal domain is empty, the canonical proof is the empty cover
`[]`, regardless of the number of output binders. A nonempty cover is rejected
in that case. On a nonempty domain, an empty cover fails coverage. The engine
does not promise the minimum possible number of branches.

## 7. Complete reciprocal-with-zero example

Save the following as `inverse_request.json`. It is the request generated by
`test_guarded.inverse_request()`.

```json
{
  "version": "Q107/1",
  "base_dimension": 2,
  "parameters": ["t"],
  "domain": true,
  "premises": {
    "O": {"sort": "Point", "coordinates": [0, 0]},
    "L": {"sort": "Line", "coefficients": [0, 1, 0]},
    "M": {"sort": "Line", "coefficients": [{"param": "t"}, 1, -1]}
  },
  "guard_vocabulary": {
    "zero": {"op": "=", "lhs": {"param": "t"}, "rhs": 0}
  },
  "policy": {
    "constructors": ["meet"],
    "max_depth": 1,
    "max_branches": 2
  },
  "claim": {
    "binders": [{"name": "X", "sort": "Point"}],
    "predicate": {
      "op": "and",
      "args": [
        {"op": "=", "lhs": ["coord", "X", 1], "rhs": 0},
        {
          "op": "or",
          "args": [
            {
              "op": "and",
              "args": [
                {"op": "=", "lhs": {"param": "t"}, "rhs": 0},
                {"op": "=", "lhs": ["coord", "X", 0], "rhs": 0}
              ]
            },
            {
              "op": "and",
              "args": [
                {"op": "!=", "lhs": {"param": "t"}, "rhs": 0},
                {
                  "op": "=",
                  "lhs": ["*", {"param": "t"}, ["coord", "X", 0]],
                  "rhs": 1
                }
              ]
            }
          ]
        }
      ]
    }
  }
}
```

Here `L` is `y=0` and `M` is `t*x+y=1`. Both are well-defined for every real
`t`. Their meet is defined exactly when `t != 0`.

A complete supplied proof is the following `inverse_cover.json`:

```json
[
  {
    "guard": {"cells": [[true]]},
    "dag": {
      "nodes": [{"id": "n0", "premise": "O"}],
      "outputs": {"X": "n0"}
    }
  },
  {
    "guard": {"cells": [[false]]},
    "dag": {
      "nodes": [
        {"id": "n0", "premise": "L"},
        {"id": "n1", "premise": "M"},
        {"id": "n2", "op": "meet", "args": ["n0", "n1"]}
      ],
      "outputs": {"X": "n2"}
    }
  }
]
```

Run from the directory holding `engine.py` and `checker.py`:

```bash
python engine.py inverse_request.json -o inverse_synthesized.json
python checker.py inverse_synthesized.json
python engine.py inverse_request.json --audit inverse_cover.json -o inverse_audited.json
python checker.py inverse_audited.json
```

Both positive certificates have status `PROVED`. Setting `max_branches` to
`1` enables a rational-pole certificate excluding every total single DAG at
any depth. Keeping a larger branch budget and replacing `guard_vocabulary`
with `{}` enables the constant-guard obstruction excluding every finite cover.

## 8. Certificate envelope and statuses

Every result envelope has `version`, `input`, and `status`.
`version` is `"Q107-certificate/1"`; `input` is the request being certified.

| `status` | Additional fields emitted | Meaning and checker behavior |
| --- | --- | --- |
| `PROVED` | `cover`, `supports`, `search` | A guarded proof. The checker reconstructs every mathematical obligation and the complete fixed-cover support tables. |
| `OBSTRUCTED` | `obstruction` | One of the unbounded structural certificates in Section 10. The checker verifies its hypotheses. |
| `NO_COVER_WITHIN_BUDGET` | `search` | Complete exhaustion at the request's finite depth/branch bounds and finite palettes. The checker independently enumerates raw typed terms and covers. |
| `COUNTERMODEL` | `model`, `assignment` | A supplied finite projective-plane countermodel to the separate incidence request in Section 11. |
| `REJECTED_GUARD_LEAKAGE` | `reason`; optionally `candidate` | A forbidden guard or construction data dependency. The checker reruns parsing and requires an actual `TaintError`; it does not trust the explanatory string. |
| `REJECTED_NON_TOTAL_PREMISES` | `reason`, `evidence` | A native seed/metric expression is not total on the active legal domain. This is a diagnostic status, not one accepted by the certificate checker. |
| `REJECTED_MATHEMATICAL` | `candidate`, `evidence` | A supplied cover fails a mathematical obligation. This diagnostic is not itself an independently accepted obstruction certificate. |
| `REJECTED_INVALID_CONSTRUCTION` | `candidate`, `reason` | A supplied cover has invalid topology, types, options, or canonical form. |
| `INCONCLUSIVE` | `reason`; possibly `search` and `work_units` | An explicit resource limit, memory exhaustion, or recursion exhaustion interrupted work. No mathematical negative is asserted. |

For checker-accepted statuses, `search` is an optional diagnostic field. The
checker does not infer a theorem from search statistics. A malformed request
that is not a recognized dependency rejection can raise a schema-validation
exception rather than produce a mathematical certificate.

Successful search statistics use `complete`, `generated`, `retained`,
`equivalent_terms`, and `checks`; complete finite exhaustion may additionally
report `guard_cells` and `output_assignments_checked`. A supplied audit instead
uses `{"complete":false,"mode":"supplied-DAG-audit"}`. A successful proof
need not exhaust search, so `complete:false` is compatible with `PROVED`.

Native positive proofs use the same status whether their nodes remain planar,
are spatial, or lift and project. Constructor names and types identify the
actual dimension changes.

### Diagnostic exact samples

An arithmetic query summary has `valid`, `satisfiable`, `counterexample`, and
`witness`. A present sample has `variables` and `values`; absent samples are
JSON `null`. Rational sample values are canonical strings. An algebraic value
uses `type: "real_algebraic"`, `defining_polynomial`, `isolating_interval`,
`expression`, and `squarefree: true`. Polynomial coefficients and expression
coefficients may themselves be exact values in an earlier extension. These are
selected ordered real roots, not floating-point approximations or arbitrary
solutions of the defining polynomial.

`exact.py` also exposes complete CAD records through `decide` and `quantified`.
Ordinary proof certificates need not store that whole decomposition: the
checker recomputes the decisions from the input and DAG syntax.

## 9. Fixed-cover support tables

`supports` has exactly the mathematical structure:

- `scope`: `"fixed-cover-totality-coverage-disjointness-and-conclusion"`;
- `global`: one support summary;
- `branches`: one support summary for each cover branch, in cover order.

A summary has `table`, `minimal`, and `minimal_consistent`. The table has one
row for every subset of declared axiom names. Each row has exactly `axioms`,
`valid`, and `consistent`. Axiom names are sorted; subsets are enumerated in
increasing cardinality, then in the combination order induced by that sorted
list.

For a global row, `valid` means premise totality, exhaustive coverage,
disjointness, and every branch's totality and conclusion all hold under that
subset. `consistent` means the resulting legal parameter domain has an
assignment. For a branch row, `valid` means totality and the conclusion on that
guard stratum, and `consistent` means that stratum has an assignment.

`minimal` lists all inclusion-minimal valid subsets. `minimal_consistent`
lists all inclusion-minimal subsets among rows that are both valid and
consistent. These are inclusion antichains, not just subsets of minimum
cardinality. An empty inconsistent domain can make an implication valid
vacuously; the two fields make that distinction explicit.

The checker recomputes every subset and every row before accepting the
antichains. No constructor-name annotation is treated as proof that an axiom
is necessary.

The scope is the **fixed cover written in the certificate**. It does not claim
that no different DAG or different guard assignment could use fewer axioms.
Removing axioms can enlarge the legal domain, so previously impossible guard
patterns can become relevant and coverage can acquire a support requirement.

## 10. Unbounded obstruction records

The following three structural certificates are implemented. They depend on
input formulas and constructor permissions, never on a theorem label.

### `rational_pole`

Fields are `kind`, `scope`, `parameter`, `output`, `coordinate`, `center`, and
`residue`. A concrete record for the example above is:

```json
{
  "kind": "rational_pole",
  "scope": "single-DAG-any-depth",
  "parameter": "t",
  "output": "X",
  "coordinate": 0,
  "center": "0",
  "residue": "1"
}
```

The verifier requires exactly one premise parameter; the active legal domain
must be the entire real line. Premise expressions must be globally total and
rational, and the policy must exclude the three quadratic-root intersection
constructors. The target must force
`(t-center)*output_coordinate=residue` away from the center, where `residue`
is nonzero.

Scope `single-DAG-any-depth` requires `max_branches: 1`. Scope
`all-finite-covers` additionally requires every declared guard atom to be
constant over the whole real line. This latter certificate implements a
sufficient guard-nonseparation obstruction, not every possible obstruction
from an unsolvable guard class.

### `algebraic_degree`

Fields are `kind`, `scope`, `instance`, `output`, `coordinate`, `polynomial`,
and `prime`. For a parameter-free cube-root request, a possible record is:

```json
{
  "kind": "algebraic_degree",
  "scope": "all-finite-covers",
  "instance": {},
  "output": "X",
  "coordinate": 0,
  "polynomial": [-2, 0, 0, 1],
  "prime": 2
}
```

`instance` assigns an exact rational to every premise parameter and no other
name. The verifier checks the active domain, all active axioms, and premise
definedness at that assignment. `polynomial` lists integer coefficients in
ascending degree order. It must be primitive, have positive leading
coefficient, satisfy Eisenstein's criterion at the stated prime, and have
degree greater than one that is not a power of two. The target must force the
selected coordinate to satisfy that polynomial.

At the rational instance, every implemented native constructor uses field
operations or quadratic roots. The certificate therefore excludes every finite
DAG and every finite guarded cover, including spatial lifts. It does not
assert that every polynomial of power-of-two degree is constructible.

### `affine_degree`

Fields are `kind`, `scope`, `parameter`, `output`, `coordinate`, and
`polynomial`. Scope is `all-finite-covers`. `polynomial` is a list of exact
rational coefficients in ascending degree order, with nonzero final
coefficient and degree at least two.

The verifier requires one parameter with the whole real line as active domain;
every seed must be a planar point with affine coordinate functions of that
parameter. The policy may use only `midpoint`, `affine`, and `barycenter`.
The target must force the selected output-point coordinate to equal the stated
non-affine polynomial. Each candidate coordinate is affine, so its equality
with the required polynomial holds at only finitely many inputs. Finitely many
branches cannot cover the real line.

### Discovery and verification are distinct

The automatic detector first tries the all-zero rational parameter assignment
for algebraic-degree certificates and Eisenstein primes
`2,3,5,7,11,13,17,19,23,29,31`. Its pole discovery tries center zero and residue
one. Its affine detector recognizes suitable direct polynomial conjuncts.
The certificate verifier checks the supplied data and supports the broader
records described above. Failure of these sufficient recognizers falls through
to finite synthesis; it is not an unbounded impossibility result.

## 11. Finite incidence countermodels

This interface checks a supplied finite relational structure. It does not
search for countermodels and does not assign Cartesian coordinates to its
points. Use it through `engine.countermodel(spec, model, assignment)`,
`incidence_models.verify_countermodel`, or the CLI `--countermodel` option.

### Incidence request

The request fields read by this interface are:

| Field | Meaning |
| --- | --- |
| `mode` | Exactly `"incidence_countermodel"`. This request does not use the native `Q107/1` schema. |
| `geometry` | A record with `point_sort`, `line_sort`, and `incidence_relation`, naming declarations in the supplied model. |
| `variables` | A map from free-variable names to sort names. |
| `premises` | A many-sorted first-order formula in the list syntax below. |
| `conclusion` | A formula in the same syntax. |
| `axioms` | Optional list of closed formulas; default `[]`. Each must hold in the supplied model. |

The point and line sorts must be distinct. The incidence relation must have
exactly the signature `[point_sort,line_sort]`.

### Finite model and assignment

The model has `sorts` and `relations`. `sorts` maps each nonempty sort name to
a nonempty finite list of distinct identifiers. Identifiers are strings or
integers, excluding Booleans. Identical identifiers may be used in different
sorts; terms retain their sorts.

`relations` maps each relation name to a record with `sorts` and `tuples`.
`sorts` is its ordered argument-sort list. `tuples` is a list of distinct
identifier lists of exactly that arity, each entry belonging to the
corresponding sort. There are no implicit relation tuples.

`assignment` maps exactly the request's free-variable names to identifiers of
their declared sorts. No missing or additional assignment name is accepted.

Before evaluating the requested theorem, the verifier exhaustively checks:

- each pair of distinct points is incident with exactly one common line;
- each pair of distinct lines is incident with exactly one common point;
- four points exist with no three collinear.

It then checks every optional closed axiom, requires the supplied assignment
to satisfy the premises, and requires it to falsify the conclusion.

### First-order formula syntax

Terms are variable-name strings or constant lists such as
`["const","Point",0]`. A constant's identifier must belong to its stated
sort. Formula operators are:

| Form | Meaning |
| --- | --- |
| `["true"]`, `["false"]` | Boolean constants. |
| `["and",F1,F2]`, `["or",F1,F2]` | Any finite list of subformulas, including zero. |
| `["not",F]` | Negation. |
| `["implies",F,G]` | Implication. |
| `["forall","x","Point",F]` | Universal quantification over the named finite sort. |
| `["exists","x","Line",F]` | Existential quantification over the named finite sort. |
| `["eq",s,t]` | Equality of terms of the same sort. |
| `["rel","R",t1,t2]` | Membership of the argument tuple in the named relation, with its declared arity and sorts. |
| `["incidence","p","l"]` | The declared incidence relation applied to a point term and line term. |

The entire formula is type-checked before evaluation, including branches that
could be skipped by Boolean evaluation. There are no theorem-name operators,
implicit collinearity macros, or coordinate observations in this syntax.

`verify_countermodel` returns a receipt with `point_count`, `line_count`,
`point_pairs_checked`, `line_pairs_checked`, `quadrangle`, `valid: true`,
`premises: true`, `conclusion: false`, `axioms_checked`, and
`scope: "supplied_finite_projective_plane"`. The outer `COUNTERMODEL`
certificate stores the request, full model, and assignment; the independent
checker reconstructs this receipt instead of trusting a stored summary.

## 12. Execution, limits, and completeness

### Command-line interfaces

```bash
python engine.py inverse_request.json -o inverse_certificate.json
python engine.py inverse_request.json --audit inverse_cover.json -o inverse_audit.json
python checker.py inverse_certificate.json
python checker.py inverse_audit.json
```

For the finite incidence path, the file passed to `--countermodel` has a
`model` field and an `assignment` field, while the positional request uses the
incidence schema:

```bash
python engine.py incidence_request.json --countermodel incidence_candidate.json -o incidence_certificate.json
python checker.py incidence_certificate.json
```

`--audit` and `--countermodel` are mutually exclusive. Omitting `-o` prints the
result JSON. The checker reads its positional certificate file or, if omitted,
standard input. It prints `VERIFIED` and exits zero after successful
verification; otherwise it prints `REJECTED` with a reason and exits nonzero.

`engine.py --budget N` limits search work units to a nonnegative integer.
It is distinct from the request's mathematical depth and branch bounds.
`--seconds N` supplies a positive integer POSIX alarm limit for the producer;
the default `0` installs no alarm. The checker has its own `--budget N` for
independent finite enumeration. A resource interruption is inconclusive.
The producer's work-unit count is not a bound on the arithmetic cost of one
CAD query or of support enumeration.

The producer exits zero for `PROVED`, `OBSTRUCTED`, `COUNTERMODEL`, and
`NO_COVER_WITHIN_BUDGET`; a policy-rejection receipt can be independently
verified while the producer still exits nonzero for that rejection status.

### Decided classes

With no resource interruption, bounded native synthesis is complete for the
declared finite seeds, constructor/option palettes, Boolean guard vocabulary,
depth bound, and branch bound. Every native candidate's totality and target
obligations are rational semialgebraic formulas, with explicit square-root
graphs where necessary. The exact kernel uses real-algebraic arithmetic and
full cylindrical algebraic decomposition; it is not restricted to rational
samples, generic strata, or polynomial coefficient cancellation.

The checker independently confirms bounded negatives by enumerating the raw
typed term grammar and all possible guarded coverage masks. A report that
work stopped after `N` search units is never a proof that the bounded grammar
was exhausted.

Fixed-cover support enumeration is complete over every subset of the finite
named axiom list. Finite incidence verification is complete for the supplied
finite model, assignment, and formulas. It is not a countermodel-existence
decision procedure.

Unbounded native synthesis can be approached by increasing the finite depth
and branch bounds: a finite proof, if found, is checkable. The three structural
obstructions certify particular unbounded negative classes. The package does
not decide every unbounded construction problem, and it makes no general
undecidability claim merely from that implementation boundary. Exact real
elimination remains decidable for its rational semialgebraic input language;
its computational cost can still exhaust the explicitly available resources.

`depth_probe.py` supplies a native request and a fully specified planar cover
for a separate finite-versus-finite depth comparison. It uses the same
`Q107/1` and cover formats; it adds no theorem-specific constructor or checker
rule.

The mathematical justification and distinctions between Cartesian lifting,
incidence-plane countermodels, fixed-cover supports, and unbounded obstructions
are given in `PROOFS.md`.
