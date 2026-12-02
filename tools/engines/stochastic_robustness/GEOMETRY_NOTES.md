# Exact geometric warrant, repair, and resolution

This file specifies and proves the geometric results implemented by
`geometry.py`. Run the geometric regression and property tests with
`python -m unittest test_geometry` from the deliverable directory.

## 1. Decided input class and conventions

A box is a nonempty product of finitely many bounded intervals with rational
endpoints. Each endpoint has an independent inclusion flag. A degenerate
interval `[a,a]` is permitted; either open endpoint would make it empty and
is rejected. All boxes have the same positive dimension. Each of the three
lists `positive`, `negative`, and `cue` denotes a finite union of boxes.
An empty list denotes the empty set. If every list is empty and no viewport
is supplied, the output dimension is zero.

Write these three unions as `P`, `N`, and `Q`. The semantic display records
have truth labels; `P` and `N` are their respective geometric images.
Multiple records may have identical coordinates. Thus `P intersect N`
indicates that a coordinate has both possible truth labels. The auditor
reports such ambiguity with an exact rational point. Intersections between
records of the same truth label introduce no contradictory truth labels.

The displacement function is either

\[
 D_\infty(x,y)=\max_i|x_i-y_i|,
 \qquad D_2(x,y)=\sum_i(x_i-y_i)^2.
\]

`l2_squared` means the second expression: `epsilon` is the **squared**
Euclidean radius. Squared Euclidean distance is not a metric. No square
root is evaluated or encoded as a rational number. All arithmetic in the
auditor uses `fractions.Fraction`; inputs accept integers and integer or
signed-fraction strings, not JSON floating values or decimal/scientific
strings. Unknown geometry and box fields are rejected.

All quantifiers below may range over rational coordinates. Every attained
minimum and every reported violation in this input class has rational
coordinates, so the same yes/no conclusions hold if the input boxes are
interpreted over the reals. The uncertainty rule is evaluated only on the
reachable observation domain when counting its three visual labels.

## 2. Distances and endpoint attainment

For two coordinate intervals `I,J`, define the nonnegative closure gap

\[
 g(I,J)=\max(0,\inf I-\sup J,\inf J-\sup I).
\]

If the closures overlap, choose a rational point in their intersection;
otherwise choose their nearest endpoints. These are rational closure
minimizers. The coordinate infimum is attained precisely when either:

1. the intervals intersect as actual sets, giving gap zero; or
2. their gap is positive and both nearest endpoints belong to the intervals.

For boxes `A,B`, let `g_i` be their coordinate gaps. Independent coordinate
choices give

\[
 \delta_\infty(A,B)=\max_i g_i,
 \qquad \delta_2(A,B)=\sum_i g_i^2.
\]

For squared Euclidean distance, the infimum is attained if and only if
**every** coordinate infimum is attained. Indeed each squared coordinate
distance is at least `g_i^2`, and equality in their sum requires equality
in each coordinate.

For the infinity norm, writing `r=max_i g_i`, the infimum is attained if
and only if every axis with `g_i=r` has an attained coordinate infimum.
Axes with `g_i<r` admit rational interval points at distance strictly below
`r`, even when their coordinate infima are unattained. If `r=0`, every axis
is maximal, so this criterion becomes actual box intersection. In
particular, requiring all coordinate minima to be attained when `r>0`
would be an incorrect test for the infinity norm.

For finite unions, the union infimum is the minimum of the finitely many
box-pair infima. It is attained if and only if at least one pair attaining
that minimum has an attained box-pair infimum. If either union is empty,
the infimum is the sentinel `infinity`, with `attained=false`. The
`endpoint_safe=true` field then means that every finite tolerance is safe;
it does not introduce an infinite-radius observation model.

### Rational witnesses above an unattained infimum

Let `a_0,b_0` be rational closure minimizers for a minimizing box pair, and
let `a_1,b_1` be the rational coordinate midpoints of those boxes. These
midpoints satisfy every open inequality. For `0<t<1`, define

\[
 a_t=(1-t)a_0+ta_1,\qquad b_t=(1-t)b_0+tb_1.
\]

These points belong to the actual boxes. Both displacement functions are
convex in the difference vector. For the squared Euclidean case this
follows directly from

\[
 \|(1-t)u+tv\|^2
 =(1-t)\|u\|^2+t\|v\|^2-t(1-t)\|u-v\|^2.
\]

Write `delta=D(a_0,b_0)` and `A=D(a_1,b_1)`. For `epsilon>delta`, the exact
rational choice

\[
 t=\min\left(\tfrac12,
       \frac{\epsilon-\delta}{2(A-\delta+1)}\right)
\]

is strictly positive and gives `D(a_t,b_t)<epsilon`. This proves termination
constructively without numerical approximation or a search over floating
tolerances. At an attained endpoint the auditor instead constructs an
actual minimizing pair.

## 3. Warrant, the safe tolerance interval, and fragility

The positive cue warrants truth at tolerance `epsilon` exactly when

\[
 \neg\exists q\in Q\;\exists n\in N:
       D(q,n)\le\epsilon.
\]

This is a one-sided warrant: absence of the cue makes no false assertion.
In particular an empty cue is safe at every finite tolerance.

Let `delta=inf D(Q,N)` and let `a` record attainment. The exact test is

\[
 \mathsf{Safe}(\epsilon)
 \iff \delta=\infty\ \lor\ \epsilon<\delta
       \ \lor\ (\epsilon=\delta\land\neg a).
\]

The proof follows from the definition of infimum. Below it there is no
violating pair. At it a pair exists exactly when it is attained. Above a
finite infimum a pair exists, with the rational construction in Section 2.

At zero this criterion tests actual intersection, not intersection of
closures. Thus `Q={0}` and `N=(0,1]` give a sound zero-tolerance cue, while
`Q=N={0}` do not. When the cue is sound and `delta` is finite, its set of
safe nonnegative tolerances is `[0,delta)` if the distance is attained, and
`[0,delta]` otherwise. A threshold need not be a **maximum** safe tolerance.
When the cue is already unsound, the safe set is empty; the reported zero
distance is not claimed to be its safe maximum.

A cue is called fragile when it is sound at zero and fails at every
positive tolerance. The preceding equivalence proves

\[
 \mathsf{Fragile}\iff
 (Q\cap N=\varnothing)\land\inf D(Q,N)=0.
\]

For finite bounded box unions, zero infimum implies a common closure
point for some box pair. Let that rational point be `z`, and let `a,b` be
the two rational midpoint anchors. The emitted certificate means

\[
 q_n=z+\frac{a-z}{n+1},\qquad
 n_n=z+\frac{b-z}{n+1},\qquad n\ge1.
\]

Every `q_n` belongs to the cue box and every `n_n` to the negative box. If
`A=D(a,b)`, their displacement is exactly `A/(n+1)` for the infinity norm
and `A/(n+1)^2` for squared Euclidean distance. Soundness ensures `A>0`.
For any positive rational tolerance one can choose an integer `n` making
this expression at most that tolerance. This is a certificate for all
positive tolerances, separate from the concrete witness at the input
tolerance.

The rationality and boundary-contact statements require the stated input
class. For arbitrary subsets of the rational line, `Q={0}` and
`N={r in Q:r>0 and r^2>2}` have infinity-norm separation `sqrt(2)`. For
squared distance, replacing `r^2>2` by `r^4>2` gives separation `sqrt(2)`
again. Thus rational coordinates alone do not force a rational infimum.
For unbounded sets, zero separation need not give a common finite closure
point: `{(n,0):n>=1}` and `{(n,1/n):n>=1}` have zero separation and disjoint
closures. The general theorem is about zero distance; the finite bounded
box specialization justifies the endpoint certificate.

## 4. Exact negative-aware erosion

For the infinity norm define the existential closed-ball neighborhood

\[
 B_\epsilon(N)=\{y:\exists n\in N,\ D_\infty(y,n)\le\epsilon\}.
\]

For one input box, subtract `epsilon` from every lower endpoint and add it
to every upper endpoint, preserving its endpoint flags. This gives its
neighborhood exactly. Necessity follows coordinatewise. For sufficiency,
each coordinate interval intersects the closed interval of radius
`epsilon` about `y_i`; select a rational point in each intersection. Open
faces stay open: an excluded nearest endpoint cannot witness equality in
the distance bound. Neighborhoods distribute over finite unions.

The emitted repaired cue is

\[
 E_\epsilon(Q,N)=Q\setminus B_\epsilon(N).
\]

It is safe because no retained cue point has a negative point within the
specified tolerance. It is the **largest safe subcue of the original
cue** under set inclusion: any safe subcue must omit every point of
`Q intersect B_epsilon(N)`. This operation is negative-aware erosion; it
need not equal the morphological erosion `Q minus a radius-epsilon ball`
relative to the complement of `Q`. The latter depends on all points not
in the cue, rather than on the specified negative meaning.

Finite box difference is exact. Intersect the minuend with the subtracted
box. At each axis, emit the lower and upper slabs outside that
intersection, then restrict that axis to the intersection before treating
the next axis. The first axis where a point leaves the intersection
assigns it to exactly one emitted slab. Complementing the cut endpoint
flags retains the correct faces, including degenerate faces. Subtracting
each negative-neighborhood box in sequence computes the difference of
the finite unions. The resulting number of boxes can grow; no polynomial
bound or globally minimal box description is claimed.

Euclidean-ball neighborhoods are not generally finite unions of axis
boxes. The squared-Euclidean audit therefore omits a finite-box erosion
candidate and states that restriction explicitly. It still computes
exact original-cue distances, violations, binary obstructions, rescaling,
and uncertainty channels in that mode.

## 5. Total binary decoders and the uncertainty channel

For an observation coordinate `y`, define the exact possible-meaning set

\[
 \Gamma_\epsilon(y)=
 \{\mathsf{true}:\exists p\in P,\ D(y,p)\le\epsilon\}
 \cup
 \{\mathsf{false}:\exists n\in N,\ D(y,n)\le\epsilon\}.
\]

On reachable observations this set is nonempty. Its singleton values
receive the `certain true` and `certain false` styles; its two-element
value receives the `uncertain` style. An empty set means the observation
is unreachable under the input model and is outside the three-style
domain. Every compatible semantic label belongs to `Gamma`. Conversely,
any truthful set-valued decoder must include `Gamma(y)` at each
observation. Thus this rule is the unique pointwise smallest truthful
possible-meaning decoder.

A **total correct robust binary decoder** exists exactly when the two
reachable-observation neighborhoods are disjoint. If they overlap, one
observation is compatible with both labels and either binary choice is
wrong for one of them. If they are disjoint, use `true` on the positive
neighborhood and `false` elsewhere.

For the infinity norm, neighborhood overlap holds exactly when some
`p in P,n in N` have `D_infinity(p,n)<=2epsilon`. The forward implication
is the triangle inequality; the reverse implication uses the rational
midpoint `(p+n)/2`. For squared Euclidean displacement it holds exactly
when some pair has `D_2(p,n)<=4epsilon`. The forward implication follows
from

\[
 \|p-n\|^2\le2\|p-y\|^2+2\|n-y\|^2,
\]

and the midpoint proves the reverse implication. The midpoint has
squared displacement `D_2(p,n)/4` from each source point. All three points
in each obstruction certificate are rational.

Consequently `binary_decoder.separation` stores the **source separation**,
and `radius_factor` is `2` or `4`. Equality obstructs a decoder exactly
when that source separation is attained. These obstructions concern total
correct classification of both truth labels. They do not rule out a safe
partial positive cue, since the empty positive cue remains safe.

There is no objective-free theorem that a three-style channel strictly
Pareto-dominates every two-style channel. When the neighborhoods are
disjoint, a binary decoder already communicates the exact truth at every
reachable observation, using two styles. When they overlap, no correct
total binary decoder is feasible; that is an infeasibility theorem, not a
numerical cost comparison. A Pareto statement requires explicit feasible
families and objectives, which the engine supplies in Section 7.

## 6. Affine scale bounds and universal viewport obstruction

The implemented affine family is `x -> s*x+t`, with positive **uniform**
rational scale `s` and rational translation `t`. Rotations, shears,
nonuniform coordinate scales, nonlinear layouts, and label changes are
outside this family. The viewport must fit the entire original input
display `P union N union Q`, before any cue erosion.

Let `L_i,H_i` be the coordinate extrema of that union and let `v_i` be the
viewport width. For each positive source width `w_i=H_i-L_i`, feasibility
requires `s*w_i<=v_i`. Therefore the finite scale supremum is

\[
 s_* = \min_{i:w_i>0}v_i/w_i.
\]

For `0<s<s_*`, centering the source envelope within the viewport gives a
valid translation. At `s=s_*>0`, the same centered translation works if
and only if every source extreme aligned with an open viewport face is
excluded from the actual source set. The flags on the source envelope
record whether some input box attains each coordinate extreme. On an
axis with saturated width there is no alternative translation that could
repair a failed endpoint condition. Unsaturated axes have strict slack.
These observations prove both necessity and sufficiency of the reported
scale attainment test.

If `s_*=0`, there is no admissible positive scale. If every source width
is zero, translations fit the source point for every positive scale and
there is no finite upper bound. Empty sources likewise have no finite
bound. With no viewport the scale family is unbounded.

Open viewport faces can prevent attainment. Mapping `[0,2]` into `(0,6)`
allows every `0<s<3` but not `s=3`; a maximal admissible rational scale does
not exist. The output reports supremum `3`, `attained=false`, and includes
the admissible rational candidate `3/2`. Mapping `(0,2)` into `(0,6)`
does allow `s=3`. Finite input scale lists are supplemented with `s_*`
when attained, or `s_*/2` otherwise. No maximum is fabricated.

Distances scale by `s` for the infinity norm and `s^2` for squared
Euclidean displacement; attainment is unchanged. Thus the largest
admissible scale maximizes a positive cue margin whenever that scale
exists. A zero separation remains zero under every admissible positive
scale. Uniform rescaling cannot cure a knife-edge contact.

There is also a stronger obstruction independent of the affine family.
For a viewport of widths `v_i`, every two points in it satisfy

\[
 D_\infty(x,y)\le V_\infty=\max_i v_i,
 \qquad D_2(x,y)\le V_2=\sum_i v_i^2.
\]

If both truth labels must remain nonempty and `V_infinity<=2epsilon`, or
`V_2<=4epsilon`, every placement of those labels in the viewport has a
cross-label pair with intersecting perturbation neighborhoods. No total
correct robust binary decoder exists for **any such layout**. This holds
at equality even if the viewport diameter itself is unattained, because
every actual pair then has distance at most the displayed bound. The
`any_layout_viewport_obstruction` certificate states this global
viewport conclusion. If that certificate is absent, the engine does not
infer arbitrary-layout feasibility from its affine candidates.

## 7. Finite candidate family and the exact Pareto certificate

For the identity transformation and each selected positive scale with its
centered translation, the auditor lists:

1. the original one-sided positive cue;
2. exact negative-aware erosion, in infinity-norm mode;
3. the exact possible-meaning uncertainty rule;
4. the total binary decoder, marked infeasible if its neighborhoods overlap.

A candidate is feasible exactly when its assertions are safe and the
entire transformed input display fits the viewport, if one is given.
Unsafe candidates receive zero certified records.

The information-coverage objective is the number of **entire input
truth-labelled box records** whose every nominal point receives the
correct singleton assertion. This is an explicit finite task score, not
Lebesgue volume and not a count of arbitrary rational points. It retains
the intended weight of degenerate input point records. Duplicate or
overlapping input records count separately; changing the record
decomposition can change this objective.

For a one-sided cue, a positive record is certified exactly when it is a
subset of the cue union; negative records receive no assertion. For the
uncertainty channel, a positive record is certified exactly when its
epsilon-neighborhood test against the negative union has no violation;
negative records are treated symmetrically. A feasible total binary
decoder certifies every input record. These statements concern all
nominal coordinates of each record. They do not promise singleton output
for every perturbed observation of that record; the uncertainty rule
remains truthful at every such observation, including its uncertain
outputs.

Description complexity is the sum of three declared integer costs:

- number of region tests: output cue boxes for explicit cues, positive
  plus negative input boxes for the uncertainty rule, and positive input
  boxes for the total binary rule;
- number of visual labels: two for a one-sided cue or binary decoder,
  three for uncertainty on the reachable domain;
- number of affine parameters: zero at the identity, otherwise `d+1`.

The auditor maximizes information coverage and minimizes this complexity.
It reports exactly those feasible candidates for which no listed feasible
candidate is at least as good on both objectives and strictly better on
one. Pairwise comparison is a complete proof for this **finite candidate
family**. Equal objective pairs remain on the frontier. No universal
optimality over all layouts, all cue formulae, all box decompositions, or
all possible cost models is claimed.

## 8. Output and checker obligations

`audit_geometry(raw)` returns JSON-safe dictionaries, lists, strings,
integers, booleans, and nulls. The principal records are:

- `cue_warrant`: zero soundness, tolerance safety, exact distance threshold
  with attainment, fragility, a rational violation when unsafe, and the
  endpoint-approach certificate when fragile;
- `semantic_ambiguity`: an actual positive/negative intersection point,
  or null;
- `binary_decoder`: exact source separation, radius factor, an actual
  rational midpoint obstruction when the current layout is impossible,
  and the universal viewport obstruction when its diameter bound applies;
- `repairs`: the finite candidate records, their explicit cue unions or
  declarative rules, exact transforms, feasibility, certified record
  indices, objective values, frontier identifiers, and scale bound.

An independent checker should recompute interval endpoint feasibility,
box-pair infima and attainment, memberships and displacement of each
reported witness, semantic ambiguity, endpoint-approach equations,
viewport widths and extremal flags, erosion equality, whole-record
coverage, complexity, and pairwise Pareto dominance. None of these checks
requires trusting the optimizer or evaluating floating values.
