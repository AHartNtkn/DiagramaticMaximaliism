# Q91 exact input, receipt, and proof-term schema

The executable authority is `checker.py`; `engine.py` constructs proof terms
and invokes that checker with `--materialize`. The accompanying
`q91.receipt.schema.json` gives structural JSON Schema definitions for a
pipeline input, proof terms, a receipt bundle, and an individual receipt.
Matrix dimensions, rational equations, finite quantifiers, reference integrity,
canonical hashes, and duplicate-key/numeric-token rejection are checker
obligations, not substitutes for JSON Schema validation.

## 1. Commands and trust boundary

```sh
python3 engine.py upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 -I checker.py upstream-runs/interop-input.json upstream-runs/interop-receipt.json
python3 -I checker.py upstream-runs/interop-input.json upstream-runs/native-proof-terms.json --materialize
```

Ordinary checking recomputes the complete canonical receipt DAG from the input
and its supplied proofs, then requires exact equality with the submitted
bundle. It executes no native producer and imports no sibling module. The
producer and checker use one trusted structural interpreter; they are not two
independent implementations of the receipt algebra. The QP solver is separate:
the checker validates its primal/KKT or Farkas equations directly.

`--expect-root SHA256` additionally pins the bundle's `root_sha256` to a digest
obtained from a trusted source. Without that anchor, a party can replace a
complete input and its consistently recomputed report. Hashing establishes
binding, not authorship, chronology, or truth of externally attested claims.

## 2. JSON, identity, and rational arithmetic

All records reject unknown fields unless explicitly described as arbitrary
JSON. No object may repeat a key. Decimal/exponent numeric tokens, NaN,
infinity, and Boolean substitutions for numerical inputs are rejected. Numeric
input is an integer token or a string matching
`[+-]?[0-9]+(?:/[1-9][0-9]*)?`. Denominators are positive. Input strings need not
be reduced; output rationals use `str(Fraction(value))`, for example `"0"`,
`"2"`, and `"-3/5"`. Python/runtime resource limits still apply.

An ID is a nonempty string. An ID list has distinct members. Atom IDs may not
include `::`, which separates a stage ID from a law ID in receipts. Arrays
retain their declared order. A reference denotes an existing record by its ID;
it does not copy that record or execute a program named by the ID.

Define `C(v)` as UTF-8 JSON with sorted object keys, compact comma/colon
separators, `ensure_ascii=False`, and no nonfinite values. `H(v)` is SHA-256 of
`C(v)`. Canonical hashing normalizes object-key order, not mathematical rational
equality: integer `1`, string `"1"`, and string `"2/2"` have different hashes.
Rational arithmetic treats all three as the same number when they occupy a
numeric field. Arbitrary JSON labels use exact canonical-JSON equality, so
`true` differs from integer `1`, and strings retain their spelling.

## 3. Pipeline root and finite scope

The root has exactly:

```haskell
Pipeline = {
  schema       :: "q91.pipeline/1",
  name         :: NonemptyString,
  contexts     :: Distinct [ContextId],
  atoms        :: [Atom],
  compositions :: [Composition],
  couplings    :: [Coupling],
  squares      :: [Square],
  catalogs     :: [Catalog]
}
```

`contexts` is nonempty. Every other root list may be empty. A context token is
an alias for the same fixed root input being checked; it is not an additional
execution payload, a quantified unknown environment, or a claim about all
inputs with that label. The universe digest is
`H({"root_input":H(Pipeline),"contexts":sort(contexts)})`. Every receipt uses
this same universe. An atom's scope is a subset of `contexts`; a composition's
scope must be a subset of the intersection of every child's scope. A bound
atom's scope must also be a subset of its source atom's scope.

Atom and composition IDs are distinct across their combined lists. Coupling,
square, and catalog IDs are separately unique within their respective lists.
Atoms are evaluated in order. Compositions follow all atoms and are evaluated
in order; every referenced child must already have a receipt.

## 4. Atoms and explicit value binding

Each atom has exactly `id`, `doctrine_tag`, `kernel`, `scope`,
`base_cost_vector`, `data`, and `bind`.

- `doctrine_tag` is a nonempty descriptive string. It grants no proof authority.
- `kernel` selects one of the six mathematical interfaces below.
- `base_cost_vector` is three nonnegative rationals in the order
  `[repair, visual, sequential]`.
- `bind` is null or exactly
  `{source,source_key:"point",target_key:"point"}`. The source names an earlier
  atom with a rational-vector `output.point`. The target has an explicit
  `data.point:null` slot. The checker copies the source vector into that slot
  before checking the target's mathematics. A prefilled target point cannot be
  called bound merely because its numbers happen to agree.

Costs are declared abstract nonnegative penalties. The QP kernel adds its
exact squared-distance objective to the repair coordinate. The finite-repair
kernel adds the queried external-repair distances after local reduction.
External attestations add their declared three-vector. No other kernel infers
perceptual time, physical work, device latency, or adaptive reader cost from a
label or a list length. Native Q88 costs require the explicit translation in
`INTEGRATION.md`.

### 4.1 `finite_algebra`

Data: `{sorts,operations,laws}`.

`sorts` is a nonempty mapping from sort IDs to positive cardinalities; sort S
denotes indices `0 .. sorts[S]-1`. `operations` maps an operation name to
`{inputs:[sort names],output:sort name,table:[output indices]}`. The table is
flat in mixed-radix lexicographic argument order, with the last input varying
fastest. A nullary operation has a one-entry table.

Each law is `{id,variables:[sort names],left:Term,right:Term}`. JSON terms are
`["var",index]` or `["op",name,term1,...]`, including `["op",name]` for a
nullary operation. Variable indices and supported operation arities/sorts are
checked. A missing sort or operation makes a syntactically valid law
unsupported; malformed terms are rejected. Every assignment is enumerated for
a supported equation. A holds iff every assignment satisfies it. U records a
false or unsupported equation. L/E are empty. The output reports each law's
`id,tier,supported,counterexample`, the sorts, and total sort cardinality.

The first counterexample is lexicographic in the ordered variable indices.
This is finite native-table truth, not a theorem that the table is intrinsically
spatial or that every algebra of the same informal name obeys the law.

### 4.2 `polyhedral_repair`

Data: `{A,b,point,weights,law_ids?}`. `point` is a nonempty rational n-vector
after any binding; `weights` has n strictly positive entries; A is m-by-n and b
has length m. The legal set is `{z in Q^n : Az <= b}`, interpreted with its real
completion for projection. It may be unbounded or lower-dimensional. No
compactness assumption is needed for the strictly convex coercive objective

`sum_j weights[j] * (z[j]-point[j])^2`.

`law_ids`, if supplied, has exactly m distinct IDs; otherwise row i has ID
`row:i`. For a feasible query a universally true zero-row inequality is A and
every other enforced row is E. For an infeasible query every row is U. This
classification concerns enforcement on the unrestricted ambient coordinate
domain, not arbitrary logical implications between a selected subset of rows.

Proof terms are required; see Section 8. A feasible output has
`{status:"feasible",point,cost,multipliers}`. An infeasible output has
`{status:"infeasible",multipliers}` and supplies no repaired point. Binding a
later stage to an infeasible result is rejected.

### 4.3 `geometry`

Data: `{points,edges,symmetry,vertex}` with the optional placement field `point`.
`points` is a nonempty list of equal-length, positive-dimensional rational
coordinate vectors. Each edge is `{ends:[i,j],squared_length:q}`, with distinct
valid endpoint indices. The squared length is checked exactly. The kernel
constructs the rigidity matrix from edge difference vectors and computes its
exact rational rank. It does not infer global or universal rigidity from rank.

`symmetry` is null or `{matrix,permutation}`. Its matrix is orthogonal, its
permutation is bijective, every declared vertex is mapped to the indicated
vertex, and the undirected edge relation is invariant. `vertex` selects the
point port. An optional bound or explicit placement point translates the
entire configuration so the selected vertex reaches that point; relative edge
vectors and rigidity rank are preserved. The output gives the translated
points, selected point, squared lengths, rank, and the checked symmetry with
its induced affine offset. A translation does not move one vertex while
leaving the remaining linkage fixed.

### 4.4 `reader`

Data has exactly `{states,observations,tasks,cues,metric,point,matrix,offset}`.

`states` is a nonempty list of distinct arbitrary JSON labels. `observations`
is a nonempty map from reader IDs to state-order lists of arbitrary JSON
observations. Each task is `{id,values:[JSON]}` with one value per state. For
each reader and task, adequacy means equal observations imply equal task
values. The output records a counterexample pair or `adequate:true` for each
combination. Equality is canonical-JSON equality, not numeric coercion.

A cue is `{id,fires:[bool],truth:[bool]}`. Both arrays have one entry per
state. Its positive implication is valid iff every true `fires[i]` has
`truth[i]:true`. The output lists every false implication index. Every failed
cue ID is retained in the receipt's degraded list. The reader's positive
warrant is sound iff every declared task/reader adequacy condition and every
declared cue implication succeeds.

The separate coordinate port is the affine map
`matrix * point + offset`. Its dimensions are checked; empty point, matrix,
and offset arrays express no coordinate port calculation. The observation
tables and this affine map are both explicit input data. Neither is inferred
from the other.

`metric` is null or `{points,labels,norm_tag,scale_denominator,space?}`. Metric
sites are a separately declared finite list, with one arbitrary JSON label
per site. They need not be the reader states or its observation values. The
kernel certifies the stated metric sites only. `space` defaults to
`"coordinates"` and names the coordinate frame used for comparison. See
Section 7 for exact margin semantics.

### 4.5 `finite_repair`

Data: `{states,legal,metric,edges,queries,laws,rules}`.

States are distinct JSON values. `legal` is a nonempty list of distinct valid
state indices. `queries` lists valid source indices; repetition charges the
corresponding query again. `metric` is `hamming`, `L1`, or `bfs`.
Hamming/L1 require equal-length vector states; L1 entries are rationals.
Hamming compares coordinates by canonical JSON. BFS uses the declared
undirected `edges`, each `[source index,target index]`; every state must reach
a legal state. Ties choose the least legal-state index.

`rules` is a list of directed state-index pairs. At most one rule starts at a
given state. Every path must terminate; cycles reject. Let l(i) be the terminal
local result, e(i) the nearest legal state, and a(i)=e(l(i)). A law is
`{id,truth:[bool]}` over all states. Tier priority is: A if true on every state;
otherwise L if true on every l(i); otherwise E if true on every a(i); otherwise
U. This is a declared finite local-rule protocol, not a table-free universal
rewrite theorem. Local and external maps are distinct declared protocol levels;
their exact output maps remain visible in the receipt. The kernel rejects a
protocol if any law true on every local output becomes false on any active
output. Thus external repair must preserve every locally enforced law.

Output: `external_map`, `local_map`, `active_map`, `external_costs`, and queried
records `{source,after_local,target,cost}`. The repair cost is the sum of
external distances from the local-normalized queried states.

### 4.6 `external_attested`

Data has exactly `source_schema`, `source_input`, `source_output`,
`source_input_sha256`, `source_output_sha256`, `law_profile`, `sound`,
`degraded_cues`, `cost_vector`, `exact_margin`, `norm_tag`,
`scale_denominator`, `native_checker`, `source_pin`, and `scope_note`.

Both document hashes are H of the supplied JSON. The report's own schema must
equal `source_schema`. `law_profile` is exactly `{A:[IDs],L:[IDs],E:[IDs],U:[IDs]}`
with no repeated ID or cross-tier assignment. Recognized extraction rules are:

| Report schema | Required consistency |
|---|---|
| `q83.substrate/1` | Native `input_sha256` equals H(source_input); `tiers` determines `medium/<id>/law/<id>` A/U membership. |
| `q87.certificate/1` | Native `source_sha256` uses sorted compact JSON with ASCII escaping; `ledgers[].laws[].tier` determines `ledger/<id>/law/<id>` membership. |
| `q86-v1` | Removing `certificate` from every output case reproduces the input case list; no tier is invented. |
| `q88-certificate-1` | Native `subject_hash` equals H(source_input); no tier is invented. |
| Another report schema | Its explicit `law_profile` is used if present; otherwise all four sets are empty. |

The checker recursively visits the entire source output. Every dictionary key
`sound` must have a Boolean or null value. For every value other than `true`,
its canonical JSON path array is included as a string in `degraded_cues`.
For example, a path through an array index and dictionary keys has the form
`["layouts",0,"audits","both/raw","claims",0,"sound"]`. The sorted path list
must agree exactly; `sound` is true iff the list is empty. Thus null remains
unestablished and false remains refuted. A valid native report of a negative
result is still a correct report, while its aggregate positive-warrant flag is
conservatively false.

`exact_margin` must be null, `norm_tag` must be `none`, and
`scale_denominator` must equal one. Numeric margins need a separate supported
metric kernel. `native_checker` is documentary JSON, not executable code or an
authority token. `source_pin` and `scope_note` are nonempty strings. All native
internal mathematics remains external attestation even after extraction
consistency and hashes pass. `interop.py` separately runs the pinned native
checkers and demonstrates narrower independently checked slices.

## 5. Coupling and commutation analysis

### Finite coupling

Data: `{id,kind:"finite",domains,seams,bridges}`. Each domain is
`{id,values:[distinct JSON]}` and is nonempty. A seam is
`{id,left,right,left_map,right_map}`; each map is a list indexed by its domain.
It requires exact equality of the two selected map values. A bridge is
`{id,variables:[distinct domain IDs],allowed:[[indices]]}` and requires the
chosen tuple of domain indices to be in its finite allowed relation. An empty
allowed relation is a valid impossible bridge.

The checker enumerates the complete Cartesian product in declared domain
order. It reports all compatible index tuples, a witness for each individual
constraint and each pair of constraints when one exists, and, if impossible,
the first minimum-cardinality unsatisfiable constraint subset in declared
order. This is an exhaustive finite conflict core, not a claim about omitted
domain values.

### Rational polyhedral coupling

Data: `{id,kind:"polyhedron",A,b,n}` with positive dimension n and A m-by-n.
Proof terms give either an exact feasible point or a nonnegative Farkas
multiplier vector. This analysis certifies the joint system `Ax<=b`.
The receipt `PULLBACK` operator currently binds finite coupling assignments;
polyhedral coupling certificates are recorded in the bundle's analysis.

### Finite square

Data: `{id,kind:"finite",rho,pi,bar}`. For n=`len(rho)` and m=`len(bar)`, n,m
are positive, rho maps n indices to n indices, pi has n entries in m, and bar
maps m indices to m indices. The kernel tests every index for
`pi[rho[i]] == bar[pi[i]]`, reporting every defect and the first index. These
are explicit functions; this primitive alone does not prove that rho is a
nearest-point repair or a retraction onto an independently specified legal set.

### Rational projection square

Data: `{id,kind:"projection",region,points,keep}`. Region is the QP data from
Section 4.2 with a concrete point vector defining its dimension. `points` is a
nonempty ordered probe list in that dimension; each probe replaces the region's
point. `keep` is positive and strictly smaller than the dimension. Projection
retains the first `keep` coordinates. The projected legal set is computed by
exact Fourier–Motzkin elimination; projected repair uses the first weights.

Each probe supplies ambient and projected QP certificates. If every original
constraint row uses only retained coordinates or only discarded coordinates,
the diagonal metric and legal set split into a product; the checker reports
`commutes` for all rational inputs, with the real-completion interpretation.
Otherwise it reports an exact defect at the first failing declared probe, or
`probe_agreement` if those probes agree. Probe agreement is not universal
commutation. Redundant coupled rows can prevent recognition of a true product
theorem: this syntactic test is sufficient, not necessary.

### Rational symmetry square

Data: `{id,kind:"symmetry",region,points,matrix}`. Matrix M is square in the
region's dimension. For W=`diag(weights)`, the kernel checks `M^T W M=W`.
It also checks invertibility and exact equality of the positively normalized
halfspace-row sets before and after substitution z↦Mz. These sufficient
hypotheses imply equivariance of unique projection. The two certified probe
results are `M*rho(x)` and `rho(M*x)`. Without all hypotheses, only a defect or
probe agreement is claimed. Equality of the stored row sets is sufficient for
polyhedral invariance; the checker does not decide every equivalent inequality
description.

## 6. Composition and Pareto catalogs

A composition is `{id,operator,children,scope,parameters}` with a nonempty
distinct child-ID list. The four operators have these required parameters:

| Operator | Required parameters | Checked meaning |
|---|---|---|
| `PARALLEL_PRODUCT` | none | Product trace of every declared child. |
| `SERIES` | `connections` | At least two children; each adjacent pair has a checked point-port binding. |
| `PULLBACK` | `coupling,assignment,bindings` | Assignment belongs to the named finite coupling's solution list; every child and domain is explicitly bound. |
| `PARETO_SELECT` | `selected` | The selected IDs are exactly the nondominated children under comparable margins, three costs, and tier-qualified law-set inclusion. |

A series connection is
`{source,source_key:"point",target,target_key:"point"}`. It requires both exact
value equality and the target atom's matching `bind` record. A pullback binding
is `{child,key,domain}` and equates the child's named output field with the
domain value selected by the corresponding assignment index. Assignment
entries are indices, not copies of domain values.

`margin_conversions` is optional for every operator; Section 7 specifies it.
An optional `synchronization` list makes explicit universal repair/projection
or repair/symmetry promises, using a square ID and the participating atom IDs.
A projection requirement is `{square,repair,projection}`; a symmetry
requirement is `{square,repair,action}`. The named square must have universal
`commutes` status, not merely probe agreement. Its exact A, b, and weights must
equal those of the named `polyhedral_repair` child after resolving bindings.
For projection, the named reader child directly binds that repair's point and
uses precisely the first-coordinate projection matrix and zero offset. For
symmetry, the named geometry child uses the same checked matrix and its placed
affine symmetry must have zero offset: a linear square does not certify a
different affine action. All participants are children of this composition.
The output records each requirement and H of its square input and conclusion.
A value chain alone does not assert that independently chosen repair maps
commute. A defect square remains useful analysis evidence, but it cannot
satisfy a synchronization requirement.

Law IDs in atomic receipts are `atom_id::local_law_id`. Product, series, and
pullback composition take the union separately at each tier; they do not turn
an E or L law into A. Laws apply to the corresponding stage projections of the
execution trace. Pareto selection takes the intersection at each tier across
the surviving alternatives. Its dominance comparison uses distinct tokens
`A|law`, `L|law`, and `E|law`; U does not become an achieved law. A larger law
count cannot substitute for a superset of these tokens.

Product/series/pullback costs sum over the explicitly named children. Pareto
selection reports componentwise worst-case costs over its survivors. These
aggregates can overcount a dependency named through multiple children; the
declared sum is the semantics, not an inferred minimal implementation cost.
Provenance, soundness, and degraded flags are conservatively inherited from
all children, including alternatives excluded by Pareto selection.

### Two-stage catalog

A catalog has `{id,stage1,stage2,norm_tag,scale_denominator}`. Each row is
`{id,laws,costs,margin,interface}`. The two stages use the same positive cost
arity; all costs and margins are nonnegative rationals. Law IDs are distinct
within a row; interface IDs are nonempty strings. Empty stage lists are valid.

Rows join iff interface strings are identical. Joint law sets are unions,
costs add componentwise, and joint margin is the minimum. The full declared
Cartesian pullback is enumerated. The report compares the exact global front
with (a) local stage-1 Pareto filtering and (b) local filtering restricted to
identical interfaces. The latter is certified only for this stated model,
where interface equality determines all continuation eligibility and the
objective combines monotonically. Equality of preserved objective vectors is
checked; equality of all surviving design IDs is not promised.

Catalog rows are an explicit finite design model. They are not implicitly
references to atomic receipts. A catalog's declared law IDs and penalties need
an explicit modeling justification if they are used to describe a physical
artifact or another engine's uninspected output.

## 7. Exact margins and conversion bounds

For rational metric sites p_i with labels l_i, let D be the minimum distance
over pairs with unequal labels. If there is no such pair, the margin is null.
Coincident sites with unequal labels give zero. Let s>0 be the declared scale.

| Tag | Pair quantity | `exact_margin` | `norm_metadata.quantity` |
|---|---|---|---|
| `L_inf` | `max_j abs(p_i[j]-p_k[j])` | D/(2s) | `radius` |
| `L1` | `sum_j abs(p_i[j]-p_k[j])` | D/(2s) | `radius` |
| `L2_squared` | `sum_j (p_i[j]-p_k[j])^2` | D/(4s^2) | `squared_radius` |

`L2_squared` names a squared Euclidean quantity, not a norm satisfying the
triangle inequality. These are nearest-label site-separation budgets for the
declared metric sites. They do not claim that arbitrary observation-table
predicates have the same robustness radius.

A conversion is exactly `{child,target_norm:"L_inf",target_scale:t,value:v}`.
With old margin m, scale s, and coordinate dimension d, the checker requires
v>=0, t>0 and respectively:

| Source tag | Exact sufficient inequality |
|---|---|
| `L_inf` | vt <= ms |
| `L1` | dvt <= ms |
| `L2_squared` | d(vt)^2 <= ms^2 |

It changes the quantity to a certified lower bound in L-infinity and retains
the same dimension and space ID. Undefined margins cannot be converted. Each
child is converted at most once per composition. There is no unsupported
coordinate transformation or change of space hidden in a conversion.

After conversion, all defined child margins must agree in norm tag, exact
scale, dimension, space ID, and radius-versus-squared-radius quantity. If all
selected children have a margin, composition returns their minimum; otherwise
it returns null. A composite margin is always labeled
`certified_lower_bound`, not a proved optimal radius. In SERIES it is a common
budget for separately perturbed declared stage metric sites. It is not a
root-input robustness radius: perturbation transport through a nonlinear
repair would require additional stability bounds absent from this schema.

## 8. Proof terms and receipt fields

Proof terms have exactly `{atoms:{...},couplings:{...},squares:{...}}`.
`atoms` has exactly one entry per `polyhedral_repair` atom and no entries for
other atoms. `couplings` has exactly one entry per polyhedral coupling and none
for finite coupling. `squares` has exactly one entry per rational square and
none for finite squares.

A feasible QP certificate is `{status:"feasible",point:z,multipliers:lambda}`.
The checker verifies Az<=b, lambda>=0, complementary slackness, and
`2W(z-x)+A^T lambda=0`. These imply the unique global minimizer. An infeasible
certificate is `{status:"infeasible",multipliers:y}` with y>=0, yA=0, yb<0.
A feasible polyhedral coupling certificate omits multipliers and has exactly
`{status:"feasible",point}`. Rational-square proof entries are probe-order
lists `{ambient:QPCertificate,other:QPCertificate}`; both must be feasible.

Every receipt has exactly these fields:

| Field | Meaning |
|---|---|
| `receipt_id,doctrine_tag,schema_version,operator` | ID, label, `q91.receipt/1`, and ATOMIC or a composition operator. |
| `input_sha256,output_sha256,receipt_sha256` | Canonical bindings described below. |
| `scope` | `{universe_sha256,members:[context IDs]}`. |
| `absorbed_laws` | Stage-qualified A IDs. |
| `enforced_laws` | Exactly `{L:[IDs],E:[IDs]}`. |
| `unsupported_laws` | Stage-qualified U IDs. |
| `cost_vector,cost_axes` | Three rational strings and exactly `["repair","visual","sequential"]`. |
| `exact_margin,margin_kind` | Rational string or null; `exact`, `certified_lower_bound`, or `undefined`. |
| `norm_tag,scale_denominator,norm_metadata` | Norm/quantity tag, rational scale, and `{dimension,space,quantity}`. |
| `warrant_status` | `{provenance,sound,degraded_cues}`; provenance is `checked_by_kernel` or `external_attested`. |
| `warrant_kernel` | `{tag,certificate}`; arithmetic proof terms, composition parameters, or null. |
| `output` | The kernel result or composition trace. |
| `children` | Referenced child receipt digests, not child IDs or duplicate stored receipts. |
| `input_binding` | The atom's explicit point binding, or null. |

For an unbound atom, input hash is
`H({kernel,data,bind,base_cost_vector})` using the exact resolved data. A bound
atom wraps that digest as
`H({resolved_input_sha256:hash,upstream:[source_receipt_sha256]})`.
For a composition it is
`H({operator,children:[child receipt digests],parameters})`.
`output_sha256=H(output)`. `receipt_sha256` hashes the entire receipt before
that field is added. Scope and every tier/cost/warrant field are therefore
bound by the receipt digest even when not separately present in the input-hash
subrecord.

A bundle has exactly `schema:"q91.bundle/1"`, `input_sha256`, `proofs`,
`receipts`, `analysis:{couplings,squares,catalogs}`, `trust_boundary`, and
`root_sha256`. Its input hash is H of the complete pipeline. Its root hash is H
of the complete bundle before adding `root_sha256`. The checker recomputes
every receipt and analysis value, so an attacker cannot fix a changed tier,
scope, cue, or cost by updating only the outer hash.

Successful ordinary verification prints `q91.verification/1` with acceptance,
the root and input digests, receipt count, and counts of checked versus external
provenance. A nonzero exit and `{accepted:false,error}` rejects the claim. A
resource failure or malformed input is not an impossibility certificate.
