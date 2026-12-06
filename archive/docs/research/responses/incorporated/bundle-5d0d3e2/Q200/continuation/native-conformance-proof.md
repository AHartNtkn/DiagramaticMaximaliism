# Native reader tests derived from validity and permitted observations

## Result and precise coverage

The new constructor derives native trials from the original laws, the two previously specified native queries, the specified affine source operation, and the declared physical comparison channels. It does not accept a preferred success probe. It enumerates every nonempty answer and observation cell, including all equality strata, and then derives native source states for those cells.

The result is complete for the declared value-comparison protocols. It is not a claim that those protocols describe every possible reader operation or that the two display profiles exhaust possible media. It also does not infer human error probabilities from a permitted-error set. These distinctions are necessary: a value-coordinate comparison and inspection of a conic in native coordinates have different observation semantics.

The executable specification is `native_trial_synthesis.py`. Its independent boundary audit is `native_trial_audit.py`. Run both from the package root:

```sh
python3 continuation/native_trial_synthesis.py
python3 continuation/native_trial_audit.py
```

The first command reads `continuation/native-trial-contract.json` and the unchanged `upstream/main-source.json`. It writes a code/input/contract hash record before numerical result generation, then writes every trial and an output hash manifest. The freeze record is a reproducible dependency record; it does not assert an externally trusted timestamp or historically blinded preregistration.

## 1. What native validity requires a reader to distinguish

Let a native trial be a state-query pair \(t=(x,q)\). Let \(V(t)\) be the set of answers or witnesses valid for that pair. For a design, permitted read policy, and resulting observation history \(h\), let \(K_h\) be the set of trials compatible with that history. The reader can finish correctly at that history exactly when

\[
\bigcap_{t\in K_h} V(t)\ne\varnothing.
\]

**Proof.** Any answer the reader returns after the same history must be valid for every compatible trial. Such an answer belongs to the intersection. Conversely, any member of a nonempty intersection is valid for every compatible trial. This is an existence statement; an executable reader additionally needs a permitted and charged procedure for finding that member.

Thus the native task supplies obstructions: sets of trials whose valid-answer intersection is empty. A successful read protocol must prevent every member of such an obstruction from remaining compatible with one terminal history. This derives consequential distinctions without assigning scores to crossings, alignments, shapes, or other graphical features.

Opposite Boolean answers give two-trial obstructions. General witness tasks can need larger obstructions. Pairwise nonempty intersections do not imply a common witness: the sets \(\{a,b\}\), \(\{b,c\}\), and \(\{a,c\}\) have pairwise intersections and an empty joint intersection. If the answer alphabet \(A\) is finite, every empty valid-answer intersection has an obstruction of at most \(|A|\) trials: for each \(a\in A\), choose one trial for which \(a\) is invalid. The selected trials jointly refute every possible answer.

An infinite answer domain needs further structure. For example, \(V(n)=\{m\in\mathbb N:m\ge n\}\) has nonempty intersections for every finite selection of trials and an empty intersection over all \(n\). No finite obstruction proves that failure. Compactness hypotheses or a symbolic universal proof can replace a finite obstruction list; an arbitrary finite sample cannot.

This distinction also prevents an overstrong feature requirement. If the native request is only the conjunction of two predicates, the valid answer is one bit. Making both predicate bits recoverable is a stronger promise. A source-side calculation that supplies the conjunction may be preferable if its computation, instruction, selection, and delivery costs are permitted and lower. The generated records therefore report correctness of the two predicate bits and correctness of their conjunction separately.

## 2. The native conformance quotient

For a fixed family of permitted read protocols, two native trials may be identified only when that identification preserves:

1. the requested native answer or valid-answer set;
2. the available reader actions and the possible observation outcomes after every permitted action history;
3. the cost distinctions relevant to the stated promise;
4. any source branch, selection identity, or source transformation needed by the requested conclusion.

If these data admit an effectively constructible finite quotient, selecting one trial per quotient class is a complete native conformance suite for that model. Every omitted trial has the same validity and permitted behavior as a selected trial. For adaptive protocols, preservation must be a transition-stable relation, not equality of one initial observation. In a finite transition model it can be obtained by partition refinement from native validity, available actions, costs, and observation transitions.

The theorem does not add a whole-image test, a source codebook, or an arbitrary Boolean classifier to the reader's abilities. Those are reader operations only when independently supplied, with their instructions and costs. Nor does one successful human response on each representative prove that a human has the assumed equivalence. The theorem concerns the explicitly declared observation relation. Human performance evidence requires its own experimental model.

The implementation below constructs a finer quotient than the coarsest permissible one. It uses complete signs of all native-answer and observation-boundary expressions. Different sign cells can have identical protocol behavior; retaining both is harmless and exposes boundary cases directly. The additional behavior-class counts merge only identical declared threshold/error/branch-degeneracy behaviors. They do not certify branch-specific human uniformity.

## 3. Source and inverse derived before choosing trials

The unchanged source supplies

\[
r=x^2+4xy+5y^2,\qquad
c=5x^2+28xy+41y^2,\qquad r\le20.
\]

Exact simultaneous diagonalization gives

\[
\binom{x}{y}=
\begin{pmatrix}3&1\\-1&-1\end{pmatrix}
\binom{a}{b},\qquad
r=2a^2+2b^2,\qquad c=2a^2+18b^2.
\]

Consequently the attainable value set is exactly

\[
0\le r\le20,\qquad r\le c\le9r.
\]

Every attainable value has the inverse formulas

\[
a^2=\frac{9r-c}{16},\qquad
b^2=\frac{c-r}{16},\qquad
(x,y)=(3a+b,-a-b).
\]

There are four distinct inverse sign branches in the open triangle, two on each sloping edge away from the origin, and one at the origin. The constructor derives these formulas from the rational matrices rather than embedding the displayed basis or a desired source point. It rejects inputs outside its supported exact source class. Distinct rational generalized eigenvalues are ordered exactly; floating-point sorting is not used.

The complete inverse identity proves the source correspondence for all real values in the triangle. Substitution of each generated algebraic trial into both original laws additionally verifies the implementation. Finite trials do not themselves prove exact recovery of every real source vector from a finite display.

## 4. Fixed reader instructions, selection, and bounded errors

The prior atlas already labels the two value axes and retains a selected native state. The conformance contract fixes this protocol:

1. Retain that same source state for both readings.
2. Compare its first value coordinate with \(R\), accepting when the observed signed slack is nonnegative.
3. Compare its second value coordinate with \(C\), accepting when the observed signed slack is nonnegative.
4. For the joint query, return the conjunction.

The two signed native slacks are \(s_1=r-R\) and \(s_2=C-c\). For profile error bounds \(e_1,e_2\), the permitted observation signs are

\[
O_i(s_i)=\{\operatorname{sgn}(s_i+\eta): -e_i\le\eta\le e_i\}.
\]

The contract uses the Cartesian product \(O_1\times O_2\): the two scalar comparison errors may vary independently over their full closed intervals. Correlated or state-dependent noise needs a different relation and, if it creates additional boundaries, a refined quotient. No probability distribution is inferred.

The original two-pixel relative comparison bound and data rectangles imply these value-unit bounds for the original laws:

| Display profile | Data width × height | First-value error | Second-value error |
|---|---:|---:|---:|
| One value plot | 510 × 480 | \(4/51\) | \(3/4\) |
| Four sheets | 238 × 218 | \(20/119\) | \(180/109\) |

These bounds are derived by multiplying two pixels by the corresponding value range divided by the physical axis length. The first range is 20 and the second is 180.

Equality matters. A true predicate with slack \(+e\) is guaranteed to remain accepted because its worst observed slack is zero. A false predicate with slack \(-e\) is not guaranteed to remain rejected because its greatest observed slack is zero, which the inclusive rule accepts. The generator retains both boundary types. It also supports zero error exactly.

This protocol costs two coordinate comparisons. The conformance calculation does not set selection, retention, sign resolution, source certification, or instruction costs to zero. Those costs remain those of the independently fixed reader contract. New coordinate meanings must be taught or already legitimate. An inverse formula or native source certificate warrants the coordinate interpretation; locating a mark does not supply that warrant. The JSON truth answers are analyst-side audit data and must remain hidden until a reader has answered in any actual diagnostic session.

## 5. Complete planar trial construction

For each query, the constructor forms these lines:

- attainable-domain boundaries: \(r=0\), \(r=20\), \(c=r\), \(c=9r\);
- native-answer boundaries: \(r=R\), \(c=C\);
- for each physical profile, observation boundaries: \(r=R\pm e_1\), \(c=C\pm e_2\).

Both supplied queries produce fourteen distinct lines. Every native predicate bit, permitted sign set, and inverse-branch degeneracy is constant on each complete line-sign cell.

The exact arrangement algorithm enumerates all pairwise line intersections in the triangle. On each line it sorts the intersection points by a rational tangent coordinate. Adjacent points delimit each open edge interval. It then samples both sides of each edge midpoint using a sufficiently small exact rational normal offset. The offset is at most half the distance, measured along that normal, to every other line whose sign could change. Duplicate complete sign vectors are merged.

**Coverage proof.** Every zero-dimensional cell is an intersection of two independent line normals and is explicitly enumerated. Every one-dimensional cell lies on a line between consecutive enumerated intersections and receives its midpoint. Every open two-dimensional cell is a bounded convex polygon with at least one edge. At an interior point of that edge, only the edge's own line has zero value; a sufficiently small normal offset to the appropriate side preserves all other signs and enters the adjacent open face. The explicit offset satisfies that condition. Thus every nonempty cell in every dimension is represented. Complete sign cells are convex, so the same sign vector cannot identify disconnected trials with different boundary behavior.

The implementation additionally checks the rank of every zero pattern, the subdivision identity \(V-E+F=1\), and 6,561 exact rational witnesses for each query. The finite grid is an implementation check. The line-arrangement argument establishes coverage between grid points.

Every selected value representative is pulled back to all its valid native sign branches. The constructor does not take the source's named probe list as its list of success cases.

## 6. Native source histories: the affine operation and the false chord

Pointwise value trials do not, by themselves, establish that a drawn path denotes the intended native operation. The preexisting task supplies native endpoints \(J=(3,-1)\), \(K=(1,-1)\) and affine selection

\[
p(t)=(1-t)J+tK=(3-2t,-1),\quad 0\le t\le1.
\]

Substitution into the source gives

\[
r(t)=2-4t+4t^2,\qquad c(t)=2-4t+20t^2.
\]

The straight chord between the endpoint value pairs instead gives

\[
\widetilde r(t)=2,\qquad\widetilde c(t)=2+16t.
\]

The history constructor forms every native-answer and permitted-observation boundary polynomial for both the native path and the proposed value chord. It retains all their real roots in \([0,1]\), both endpoints, and one exact algebraic midpoint of every intervening open interval. A polynomial sign cannot change inside an interval without a root. Thus the complete permitted behavior of both proposed read protocols is constant on every generated parameter cell. The chord is judged against the native path's answers, never against its own invented selection semantics.

For the prior query \(R=3/2,C=11\), this construction yields 22 cut points and 21 open intervals. The familiar midpoint follows directly: native values are \((1,5)\), whereas the straight chord gives \((2,10)\). The native joint answer is false and the chord's ideal answer is true. The suite also covers every other behavior interval and every equality point, including error-band boundaries; it is not a test of that midpoint alone.

## 7. Law change: proportional readings change the quotient and inverse

The previous proportional-law falsifier replaces the second law by \(c=3r\), keeping the source domain and query. The attainable value set becomes the segment

\[
0\le r\le20,\qquad c=3r.
\]

The constructor therefore uses a one-dimensional arrangement. It derives cuts from \(r=R\), \(3r=C\), the corresponding error-band boundaries, and the two domain endpoints. For the retained query \((9,30)\), there are twelve cut points and eleven open intervals.

A positive value now has a continuous ellipse of native preimages. For this source a complete parametrization is

\[
x=\sqrt r\cos\theta-2\sqrt r\sin\theta,\qquad
y=\sqrt r\sin\theta,\qquad 0\le\theta<2\pi.
\]

The generator proves the native identities symbolically and records the parameterized family. It records one test point at \(\theta=0\) per value cell for the angle-invariant value protocol. It does not present that finite list as a test of angle-sensitive observations. Four sign labels no longer recover a selected source vector. A task requiring that vector needs the retained native selection, an angle or equivalent parameter, or another native reading. This is a concrete change in the information required by the native task.

## 8. Reproducible results

| Native use | Zero-dimensional cells | Open edge/parameter intervals | Open planar faces | Total value/parameter cells | Native trial records |
|---|---:|---:|---:|---:|---:|
| Qualification, \(R=9,C=30\) | 48 | 83 | 36 | 167 | 597, all finite branches |
| Blend thresholds over the full source domain, \(R=3/2,C=11\) | 47 | 81 | 35 | 163 | 561, all finite branches |
| Native affine history \(J\to K\) | 22 | 21 | — | 43 | 43, specified source history |
| Proportional-law variation | 12 | 11 | — | 23 | 23 points plus continuous inverse families |

The first two suites have respectively 130 and 135 distinct sign-invariant threshold/error/degeneracy behavior classes. The proportional suite has 20. The JSON keeps the finer geometric subdivision and all its equalities.

For the original laws, the one-plot error intervals are subsets of the four-sheet intervals in both coordinates. Consequently every possible sign pair under the one plot is also possible under four sheets. If every four-sheet outcome is correct, every one-plot outcome is correct. This proves the implication over the entire continuous domain for both the two-bit and joint-bit promises. The generated cell checks verify the implementation of the implication.

The implication is strict. In qualification cell `case-010`, the generated representative has

\[
r=1083/119,\qquad c=3265/357.
\]

Its first slack is \(12/119\), and

\[
4/51 < 12/119 < 20/119.
\]

Both native predicates are true. Every one-plot permitted outcome accepts them; a permitted four-sheet error can reject the first. Across the complete subdivisions there are 56 qualification cells and 54 blend-threshold cells with a guaranteed two-bit answer under one plot and without that guarantee under four sheets. For the conjunction-only promise, the corresponding counts are 56 and 58; the separate audit computes both promises explicitly. No reverse cells exist for either promise, as the interval-inclusion proof requires. These are counts of sign cells, not source-space probabilities, areas, frequencies of human error, or expected performance.

For the affine-history suite, the one-plot native-path protocol lacks guaranteed joint correctness in four cells; the one-plot straight-chord protocol lacks it in twelve. This also counts cells, not the probability of an error. A probability requires an independently specified distribution over native selections and errors.

`native-trial-audit.json` reports a passed audit. The audit checks every output hash; the origin, edge and interior inverse counts; inclusive equality and zero-noise semantics; the difference between joint and two-bit correctness; rank-zero open faces; eigenvalues separated by \(10^{-40}\) and eigenvalues exceeding the floating-point range; the proportional continuous inverse; and the independently specified affine history. All thirteen generated output artifacts matched their recorded hashes.

## 9. Reader calibration is a separate problem

If the reader access facts are only partially known, let \(\Theta\) be the access models consistent with the supplied evidence. Let \(G_\theta\) be the set of designs meeting the native validity and resource promise under model \(\theta\). After a calibration history \(h\), let \(\Theta_h\) be the still-compatible models. An exact design-selection procedure may stop at that history exactly when

\[
\bigcap_{\theta\in\Theta_h}G_\theta\ne\varnothing,
\]

with a permitted method of choosing a member. Necessity and sufficiency follow by the same common-witness argument, with designs as the possible outputs. This can derive diagnostic access experiments when their allowed actions, outcomes, and costs are supplied. Such experiments do not replace the native conformance suite.

Finite successful trials cannot in general certify a smaller adversarial error bound. If every small-bound observation history is also permitted by a larger-bound model, a clean finite history never refutes the larger bound. A uniformly terminating exact procedure cannot distinguish those models by waiting for favorable observations. The useful missing datum is then a trusted physical bound, an informative calibration operation with nonoverlapping possible histories, or an explicit statistical model and allowed confidence error. Merely adding more favorable native trials does not supply any of them.

## 10. What this closes, and what it does not assume

This continuation supplies a reusable construction and coverage proof for the native tests of the stated comparison protocols, including equality, permitted-error outcomes, inverse branch changes, the specified native source history, and a proportional-law variation. It eliminates selection of a favorable named source point as the evidential basis for those claims.

The broader theorem in `general-method.md` supplies the separate physical-coverage and stopping conditions. This constructor discharges native conformance for its declared protocol contract. Its two profile inputs are not a complete universe of possible figures. The method can be applied to every candidate in a certified complete contract, or refined when another candidate has different observation boundaries. Native-coordinate conic inspection, distinct-center quadratic pairs, source operations beyond the specified affine history, unknown reader faculties, and exact continuous witness outputs are not silently absorbed into this finite line arrangement.

Exact stopping for a native trial suite is recognizable here: all derived sign cells have been generated, all dimensions and inverse regimes are accounted for, and every declared protocol's validity and observation sets are constant on each cell. That is a proof of conformance coverage under the contract. It is not a universal stopping theorem for unspecified media or unspecified readers.
