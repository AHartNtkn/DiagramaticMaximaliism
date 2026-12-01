# Q69-resolution — Speculative-rendering well-posedness and certified synthesis

**Question:** Q69 · **Dispatch:** Q69-request-01  
**Status:** Closed with the precise hypotheses and obstruction results below.  
**Completed:** November 30, 2026 (America/New_York; machine logs use UTC).

The deliverable supplies complete proofs, a working exact synthesizer and analyzer, an independently implemented isolated checker, all requested contrasting worlds, a data-only fourth system chosen after the source freeze, and a self-contained offline interactive demonstrator. The prescribed unit, negative-control, Node state-agreement, isolated replay, freeze, and blind-transfer gates passed and were independently reproduced from a separate copy. There are no unfinished cases in the accepted schema.

The requested mathematical implications are resolved by exact theorems where valid and by explicit counterexamples where false. The executable scope and verification limits are stated in §§1 and 13. Start the demonstrator by opening `demo.html`; reproduce the complete evidence with the command in §11. The original request is retained unchanged in `Q69-request-01.md` as the specification record.

## 1. Exact scope of the resolution

The interaction studied here is the unweighted Euclidean nearest-target part of D2: fix the source state, handle identity, legal target set, and rendering at pointer-down; render every legal future state; extract the same handle's anchor; invert the pointer by nearest squared distance. This is the mechanism described by Horowitz, Blinn, and Heer in *Declarative Dragging* [1]. It is not a claim about every Dragology combinator or about an official certification by its authors.

Three statements suggested in the request require correction:

1. With distinct finite point sites, ordinary closed nearest-site Voronoi cells are convex and every site has positive local margin. The negative controls therefore exhibit **aliasing and zero unique-selection margin**, not a fictitious non-convex ordinary Voronoi cell.
2. Positive reach guarantees unique continuous image projection within its strict tube. It does **not** make arbitrary pointer motion monotone in a mathematical parameter. A parameter direction condition is stated and proved separately.
3. There can be no exact total analyzer for arbitrary computable-real rendering programs, and maximizing an unnormalized positive margin is unbounded under scaling. The implementation accepts an explicit exact input language and optimizes the complete disclosed finite candidate family. The mathematical theory additionally treats general closed semialgebraic images by quantifier elimination.

These are resolved obstructions with proofs, not deferred implementation tasks. The entire accepted schema, including negative cases, is implemented. The continuous executable backend supports six analytic descriptor families; it does not pretend to be a general CAD solver. See [PROOFS.md](PROOFS.md), particularly §§2–5 and §§12–14, and [SCHEMA.md](SCHEMA.md).

## 2. Finite D2: characterization and sharp margin

For one gesture, let T be its finite legal target set and a_t the anchor extracted from target t. Define

\[
N(u)=\operatorname*{argmin}_{t\in T}\|u-a_t\|^2.
\]

Every target is uniquely reachable if and only if t ↦ a_t is injective. If anchors are distinct, the pointer u=a_t uniquely selects t. If a_s=a_t for distinct states, their distance functions agree everywhere, so neither can ever be a unique minimizer. Under the implemented fixed-priority tie rule, only the least state ID in a coincident-anchor class is selected.

The closed minimizer cell is exactly

\[
C_t=\bigcap_{s\ne t}\{u:2(a_s-a_t)\cdot u\leq\|a_s\|^2-\|a_t\|^2\}.
\]

Every coefficient is rational when the anchors are rational. The analyzer emits every such halfplane and every alias pair. The independent checker recomputes them.

Let δ be the minimum pairwise anchor distance. The uniform robust radius is **δ/2 for open balls centered at the target sites**. The triangle inequality proves safety strictly below that radius; the midpoint of a closest pair proves sharpness. Reports store δ² and margin²=δ²/4, so no approximate square root enters certification. Empty gestures are reported separately; singleton target sets have infinite separation under the empty-minimum convention. These claims do not imply that arbitrary restricted pointer domains intersect every cell, or that infinite distinct site sets have positive uniform margin. Full edge cases are proved in PROOFS.md §2.

The browser freezes the gesture context. Previewing a different state does not change the speculative target set. The pointer coordinate is the desired anchor coordinate; the viewer uses zero grab offset. The exact tie rule is Unicode-code-point lexicographic order, independent of input-array order. This distinction is tested with supplementary Unicode characters.

## 3. Continuous D2: exact projection, reach, and direction

For a nonempty closed A⊆R², nearest points exist. Write P_A(u) for all nearest points and

\[
M_A=\{u:\#P_A(u)\ge2\},\qquad
\operatorname{reach}(A)=\inf_{u\in M_A} d_A(u),
\]

with empty infimum infinity. The unique projection is continuous on its domain. Thus distance strictly below reach gives unique continuous image projection, and every larger uniform radius fails somewhere. In this package, **cut-locus closure** means closure(M_A); membership in that closure is not equated with nonuniqueness at the point itself. This agrees with the reach terminology traced to Federer [2]; all needed results and example formulas are proved in PROOFS.md §§3–4.

| Full declared image | Exact reach | Exact multivalued-projection set |
|---|---:|---|
| Nondegenerate closed segment | ∞ | Empty |
| Filled closed convex polygon | ∞ | Empty |
| Circle with center c and radius R | R | {c} |
| Parabola (t,t²), t∈R | 1/2 | {(0,y): y>1/2} |
| Nonnegative coordinate rays | 0 | {(a,a): a>0} |
| Lines y=±g/2 | g/2 | {(x,0): x∈R} |

The polygon descriptor denotes the **filled polygon**. A convex polygon boundary has reach zero at a corner; arbitrarily near interior-angle-bisector pointers have two distinct nearest edge points. The orthogonal-V control makes this failure exact and executable.

For the full parabola, squared distance is

\[
F_{x,y}(t)=t^4+(1-2y)t^2-2xt+x^2+y^2.
\]

On x=0, minimizing over t²≥0 gives t=0 when y≤1/2, and t=±√(y−1/2) when y>1/2. For x>0, reflection excludes negative minimizers and the derivative cubic has exactly one positive root; x<0 is symmetric. The exact off-axis answer is therefore the unique root with the sign of x of

\[
2t^3+(1-2y)t-x=0.
\]

Certificates give that root's polynomial and a rational isolating interval. At medial pointers the minimum squared distance is y−1/4, whose infimum is 1/4; this proves the global reach 1/2. At (0,1/2), projection is unique and continuous but not locally Lipschitz: along y=1/2 its first coordinate is (x/2)^(1/3). The optical focus (0,1/4) is a different point and lies outside the cut-locus closure.

Monotonicity requires an oriented parameter and a condition on pointer motion. For a C² regular curve, a locally continuous unique interior nearest parameter t(s), and positive denominator,

\[
t'(s)=\frac{u'(s)\cdot\gamma'(t)}{\|\gamma'(t)\|^2-(u-\gamma(t))\cdot\gamma''(t)}.
\]

A nonnegative numerator therefore suffices for nondecrease. Reach alone does not impose it: a pointer moving as (sin s,0) on a straight line reverses its parameter direction despite infinite reach. PROOFS.md §5 states the differentiability and inverse-continuity hypotheses explicitly.

## 4. Reversibility, synchronization, and minimum memory

**Reversal within one fixed gesture** retraces the same selected-state sequence when the same pointer path is reversed, because it evaluates the same selector at the same positions. This does not imply reversibility after commitment: the new state may have another target set. Each finite report separately records whether the reverse edge exists and whether the old anchor uniquely returns to the old state. Rewind is an explicit UI history operation and is not counted as a reverse mathematical move.

For synchronized states S and a pane projection π:S→Y, a requested value y has the exact lift fibre π⁻¹(y). Zero lifts means inconsistency; more than one means underdetermination. An exact memoryless recovery of every reachable synchronized state exists precisely when each reachable fibre is a singleton. Coverings provide a different guarantee: a chosen initial lift and a continuous path determine a unique path lift, even when statewise fibres have multiple members. Arbitrary constraints need not provide that path-lifting property. PROOFS.md §§6–8 proves these distinctions.

The finite examples expose them directly. Two different braid-related swap histories evaluate to the same permutation. A pane showing only that endpoint cannot recover the chosen word. The coupled-bit relation S={(a,b,w)∈{0,1}³:a=b} has two lifts above the displayed pair 00 and no lift above 01. The UI reports those fibres and leaves the state unchanged for zero or multiple lifts; it does not silently choose a witness.

For z↦z^k on the circle, k≥2, a global continuous memoryless section is impossible. Lifting an argument around one base-circle turn would change the section's argument by 2π/k, contradicting equality at the endpoint. At any fixed observed point, at least k retained memory values are necessary to support all initial lifts, and a chart-dependent modulo-k sheet label is sufficient. The universal cover R→S¹ instead requires an unbounded winding count. The implementation uses an exact integer turn counter and numerical angles only for drawing.

The sampled continuation guarantee assumes the true angular change between successive nonsingular samples is strictly less than π in magnitude. Exact antipodal sample pairs are flagged as undersampled; the singular center does not update the retained branch vector. No endpoint-only method can detect unobserved extra full turns. One circuit switches the sheet of the double cover; two circuits restore it. These cases are exercised in the Node suite.

## 5. Law absorption and parallel spatial reading

Two distinct claims are kept separate:

- An **observed render equation** says two supplied finite render maps are equal after normalization.
- A **native law** holds for every well-formed state of a declared substrate under fixed native operations.

The native executable theorem template is `boundary_matching`: selected line records start and end bijectively on two ordered boundary lists. Crossings are not graph junctions. Composition glues matching boundary labels and traces paths; equivalence forgets intermediate subdivisions. The general proof certifies associativity, left unit, right unit, and inverse. The checker independently verifies that each supplied render meets that protocol. Auxiliary drag anchors are outside that selected matching subdiagram. An absent native contract means the theorem library makes no claim; it does not prove that another layout could not support a different native protocol. This follows the presentation-relative distinction in the pinned Q56 review [3] and is proved directly in PROOFS.md §9.3.

There is an exact conflict between quotient-based law absorption and target discrimination. If r factors through a quotient q and two distinct targets have the same q-value, every fixed anchor extractor gives them the same position. One must either change the requested state identity to the quotient, retain additional information or memory, or display a distinction. A rendering cannot both erase that distinction and let nearest-anchor inversion recover it. In the history benchmark, the evaluated endpoint rendering preserves all three declared word equations but separates none of its six gesture contexts; the explicit history-sheet render separates all six and preserves none of those whole-render equations. The Pareto comparison retains that conflict.

The Q58 link uses a specified observation library rather than an empirical claim about human perception. Scalar probes read a selected record's coordinate or text. Spatial probes test collinearity, common coordinates, or proper interior crossings using fixed selectors; they cannot read the query answer or mathematical metadata. Exact finite Bellman minimization computes the least worst-case observation depth, and the checker uses an independent partition-mask computation [4; PROOFS.md §11].

For every n≥2, identifying the identity permutation from individual token-position probes requires exactly n−1 observations: n−1 positions determine the last, while fewer leave two unqueried tokens that can be exchanged along the identity-answer branch. In the matrix view, all marks lie on the fixed reference diagonal exactly for the identity. In the endpoint-wiring view, two wires cross exactly when their endpoint orders disagree, so absence of crossings also characterizes identity. Each geometric predicate therefore yields depth one. These universal warrants are proved in Theorem 11.2 and independently checked on S3 and S4.

## 6. World 1: permutations, histories, and coupled views

The package exhaustively generates S3 and S4 under both adjacent-position and star-position transpositions. Every handle's target set consists of the source plus all generators in the chosen family. This deliberately permits moves that do not move the grabbed token: the resulting aliasing is an exact property of this declared interaction, not a claim that every possible permutation interface must alias.

The five natural layouts are two-line notation, a matrix, directed cycles, endpoint wiring, and a planar projection of the permutohedron. Permutohedron coordinates belong to token identities and record inverse positions, so adjacent-position swaps traverse its abstract edges before projection. Star-transposition transitions need not be polytope edges. Each natural layout also has two disclosed auxiliary-anchor variants with spacing 2 and 6. The main mathematical marks remain in place. These coordinates improve inversion but are arbitrary layout data; they do not prove new native mathematical laws.

The exhaustive natural-layout comparison gives the following separated-context counts. The S3 families have 18 contexts each, and the S4 families have 96 each. Every corresponding spacing-6 anchor variant separates all contexts.

| Natural layout | S3 adjacent | S3 star | S4 adjacent | S4 star |
|---|---:|---:|---:|---:|
| Two-line | 6/18 | 6/18 | 0/96 | 24/96 |
| Matrix | 6/18 | 6/18 | 0/96 | 24/96 |
| Cycles | 14/18 | 14/18 | 46/96 | 54/96 |
| Endpoint wiring | 6/18 | 6/18 | 0/96 | 24/96 |
| Projected permutohedron | 18/18 | 18/18 | 64/96 | 96/96 |

The natural permutohedron projection has minimum δ²=6400 for both S3 families, zero for S4 adjacent moves, and 3200 for S4 star moves. Thus the same rendered state map can be separated for one move family and aliased for another. The four complete candidate reports give every margin, boundary, repaint extent, reader metric, native-law applicability check, and Pareto decision; these are not inferred by extrapolation between families.

For S4 with adjacent-position transpositions there are 24×4=96 gesture contexts:

| Layout | Separated contexts | δ² | Robust radius² | Parallel identity depth | Certified native laws |
|---|---:|---:|---:|---:|---:|
| Two-line | 0/96 | 0 | 0 | 3 | 0 claimed |
| Matrix | 0/96 | 0 | 0 | 1 | 0 claimed |
| Cycles | 46/96 | 0 | 0 | 1 | 0 claimed |
| Endpoint wiring | 0/96 | 0 | 0 | 1 | 4 |
| Projected permutohedron | 64/96 | 0 | 0 | 1 | 0 claimed |
| Matrix, anchor spacing 6 | 96/96 | 36 | 9 | 1 | 0 claimed |
| Wiring, anchor spacing 6 | 96/96 | 36 | 9 | 1 | 4 |

An explicit alias is source 1234 with grabbed token 1 in the two-line layout. The three targets 1234, 1324, and 1243 all put that token at (100,190). Only target 2134 moves it to (200,190). The synthesized spacing-6 matrix gives every context a strictly positive uniform robust radius of 3 diagram units. Its worst endpoint repaint-area bound increases from 2500 to 3300, and its worst changed-record count increases from 4 to 6. The exact Pareto set is `matrix`, `matrix_rail_6`, `wiring`, `wiring_rail_6`; matrix has lower repaint and changed-record costs, while wiring certifies the four matching laws, so neither dominates the other. See [reports/permutation_S4_adjacent.json](reports/permutation_S4_adjacent.json).

In S3 adjacent moves, the two-line layout separates 6/18 contexts; the spacing-6 variant separates all 18. This difference is generated and checked, not extrapolated from S4. The retained-history benchmark draws actual word stages separately from evaluated endpoint views; the original sequence is not reconstructed from an endpoint. All live panes use one authoritative preview state. The compiler performs no fractional-permutation interpolation.

## 7. World 2: expression and string rewrites

The expression adapter implements the displayed associativity, commutativity, and distributivity steps. Independent polynomial expansion in the domain tests verifies every endpoint equation. Tree node records are indexed by exact child paths; repeated variable labels denote distinct nodes rather than shared mutable records.

A fixed root position aliases every legal rewrite with the no-op. The `tree_rail_24` candidate separates all six expression contexts with δ²=576 and robust radius 12. The evaluated-polynomial candidate makes all four declared render equations equal and has zero repaint cost for those rewrites, but all contexts alias. Both remain Pareto-optimal under the separate law-set and geometric objectives.

The independent-tree probe is a product of a left associativity step and a right distributivity step. The global tree layout changes records in the untouched subtree and fails locality. Fixed separate regions preserve all complement records but leave the handles aliased. Local disambiguating anchors achieve both properties:

| Layout | Separated contexts | Independent regional square | Worst changed records | Worst endpoint repaint area |
|---|---:|---|---:|---:|
| Global tree layout | 4/8 | Rejected | 24 | 106393/2 |
| Fixed regions | 0/8 | Certified | 13 | 54377/2 |
| Local disambiguated | 8/8 | Certified | 14 | 54953/2 |

The repaired squared margin is 2025, hence robust radius 45. The independent braid rewrites similarly certify disjoint substring intervals and separate all eight contexts after local disambiguation.

The overlapping braid example is `ababa`: applying `aba -> bab` on [0,3) gives `babba`, while applying it on [2,5) gives `abbab`. The intervals overlap at index 2. Both results are distinct and irreducible under the oriented rule, so they do not join under that orientation. Allowing inverse rules connects them through the source, but does not make them independent. No false disjoint-square certificate is supplied.

The general locality theorem checks all four semantic edges and a common join, disjoint record supports, literal complement preservation, and disjoint closed convex screen regions. It includes each action's handle even when stationary. Fixed coordinate interpolants then yield a product square and an explicit homotopy between the two orders. Confluence or equal endpoints alone is insufficient: the punctured-plane counterexample in PROOFS.md §10 has a once-winding loop and a zero-winding route that cannot be homotopic relative endpoints.

## 8. World 3: ordered constraints, jumps, and covers

Six systems exercise the exact analytic backend. Moving one ordered control point with fixed neighbors is an affine segment leaf. The ordered pair 0≤t1≤t2≤1 is a filled triangle, so its parameter-space projection is unique everywhere. The circle family separates radius from cover degree. The full parabola exposes the exact medial ray and its distinct focal endpoint. The V gives zero reach, and the parallel-line family gives an entire jump line with positive finite reach.

The candidate comparisons are finite and explicit. For the supplied circle family, the radius-2 injective candidate dominates the radius-1 and double-cover variants on reach and cover degree. This is not an unbounded-scale optimization claim. For the supplied parallel branches, gap 4 has reach 2 versus reach 1 for gap 2. All certificate values concern the full descriptor, independently of viewport clipping.

Every declared rational continuous query is replayed by the isolated checker. Circle radicals, symmetric parabola roots, and off-axis cubic isolators are exact algebraic answers. The browser approximates only the drawn coordinates of the selected branch. The code does not use a floating tolerance to certify a margin, a medial set, or a reach.

## 9. Synthesis, isolation, and adversarial rejection

`analyzer.py` evaluates every disclosed candidate. Finite numerical objectives are separated-context count, minimum squared separation, endpoint repaint area, changed-record count, and reader depth. Two set-valued objectives retain observed equation IDs and certified native-law IDs. Dominance requires supersets of both sets and nonworsening numerical values, with a strict improvement somewhere. Different equal-sized law sets remain incomparable. Continuous objectives are reach and cover degree. The complete nondominated list is produced by exact pairwise comparison; the proof in §12 establishes soundness and completeness for the supplied finite family.

The checker imports no producer or sibling module. It reconstructs every certified field from the input, then performs type-sensitive full comparison. It independently computes repaint unions by coordinate-compressed cells, rather than the producer's slab sweep, and reader depth by partition-mask closure, rather than the producer's recursive Bellman evaluation. It runs with `python3 -I` from a fresh temporary working directory during every full replay.

Negative tests reject altered margins, omitted targets, changed alias witnesses, false cut-locus/reach/cover claims, fake locality, missing square edges, incorrect repaint areas and reader depths, extra or missing certificate fields, malformed polygons, absent handles, noncanonical rationals, duplicate JSON keys, and changed frozen sources. A genuine negative example receives an exact failure certificate; fabricating a positive conclusion for it is rejected.

Review also corrected cross-language failures before freezing: `__proto__` identifiers now survive safe JSON parsing; every embedded input is fully validated against an immutable snapshot; unsafe numeric tokens cannot merge semantic fibres in JavaScript; bounded large fractions draw without Infinity/Infinity; Unicode ties agree with Python; and manifest verification checks source-set coverage as well as individual hashes. Details and independently reproduced counterexamples are in [REVIEW.md](REVIEW.md).

## 10. World 4: post-freeze procedural transfer

All 20 executable, test, proof, schema, and vocabulary files were frozen at `2026-12-01T03:50:20Z`. The manifest's SHA-256 is:

```text
0a4e5b1b4a3bc6bc0aae0764161bb8e1fd207a465db3b9b01d627f26b8269eba
```

A fresh agent received the frozen schema and selected **four indistinguishable chips on the triangle graph K3** at `2026-12-01T03:51:44Z`. It did not read the training datasets, generator, or reports to choose or encode the domain. The only new executable is the data encoder under the reserved `holdout/` directory; no core source imports it. The receipt binds both its bytes and its generated data to the existing manifest. These are explicit UTC timestamps; locally they fall on November 30, 2026, in America/New_York. This is a recorded procedural holdout, not an external trusted timestamp or a cryptographic assertion of prior ignorance. See [holdout-receipt.json](holdout-receipt.json) and [holdout/DOMAIN.md](holdout/DOMAIN.md).

A mathematical state is `(a,b,c)` with nonnegative integer entries summing to four. There are `binomial(6,2)=15` states. Firing vertex i requires at least two chips there, subtracts two at i, and adds one at each other vertex. Each of the three handles has an explicit self-target at every state. For a fixed vertex, subtracting the required two chips leaves six nonnegative triples summing to two; therefore exactly `3×6=18` nonself firings exist. The resulting 45 contexts have 63 target incidences. No nonself firing has a one-step reverse, even if the reversing move may use another handle: the negative of a vector with entries `(-2,1,1)` is not any permutation of that firing vector.

The encoder proves its finite table against an independent four-token enumeration and token-removal/insertion semantics. It also proves conservation, closure, the declared view fibres, render recovery of the counts, and anchor displacements. The fresh final reviewer separately reproduced the count-state enumeration and all 63 targets. No native operation law or independent rewrite square was invented for this domain.

| Layout | Separated contexts | Minimum δ² | Minimum robust radius² | Worst endpoint repaint area | Worst changed records | Scalar reader depth | Depth with spatial calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed graph | 27/45 | 0 | 0 | 960 | 3 | 2 | 2 |
| Count heights | 45/45 | 576 | 144 | 4346 | 9 | 2 | 1 |
| Barycentric simplex | 45/45 | 4608 | 1152 | 5388 | 7 | 2 | 2 |

All three candidates are Pareto-nondominated. The fixed graph minimizes repaint and record changes. Count heights provide a one-call equality-of-heights test for whether A and B have equal counts, and use less repaint area than the simplex. The simplex provides greater margin and fewer changed records than the heights. Its squared separation values are 4608 and 11520 because the selected right-triangle display metric distinguishes the three firing directions; the underlying graph does not distinguish its vertices.

The fixed graph has 18 aliased contexts and only 45 reachable target incidences out of 63. **Six self-targets are unreachable:** an A firing reduces the first coordinate of the state ID, so its target wins every tie against the source. Merely adding a no-op to a target list therefore does not guarantee return cancellation. Both separated layouts make all 63 target incidences reachable. Their robust radii are 12 and `24√2`, respectively. The independent checker also correctly refuses to infer reversibility of the 18 legal nonself moves from these positive margins.

The exact-count view has 15 singleton fibres. The sorted-count view has fibre sizes 3,3,3,6; the A-count view has sizes 1,2,3,4,5; firing residues partition the states into three fibres of size five. The eight supplied queries have lift counts `1,0,6,3,3,0,5,3`, so both inconsistency and underdetermination are tested. The reader's depth-one improvement is warranted by the actual formula `y_i=164−12n_i`, not by embedding the task answer in a record.

Continuous cut-locus analysis is inapplicable to this finite transition system. The finite certificate instead gives every coincident-anchor witness and pairwise equidistance equation. For count heights, the equality line in an active context is `y=176−12n_i`; its distance from either target anchor is exactly 12. The new data passed the unchanged producer, isolated checker, Node pointer handlers, compiler, and compiled-page tests. The manifest verified unchanged before and after those runs. Full domain proof, exact metrics, and command logs are in [holdout/RESULTS.md](holdout/RESULTS.md).


## 11. Reproduced completion gates

The final bundle has **17 systems**: 11 finite systems and 6 continuous systems. It evaluates **89 candidate renderings**, including all **3653 finite source/handle/candidate contexts**. A context count here includes the same mathematical source/handle under different candidate renderings. The analytical reports exhaust those finite tables; sampled pointer trajectories do not purport to exhaust every continuous pointer path.

The root replay completed at `2026-12-01T04:03:14.698397+00:00`. A fresh reviewer copied the unchanged bundle to a separate temporary directory and completed a second replay at `2026-12-01T04:06:07.591486+00:00`. Both used the saved inputs and certificates, and both verified the exact same manifest, receipt, report hashes, HTML bytes, and summary counts. The reviewer also independently audited the fourth domain's complete state/transition relation and the mathematical proof premises. See [verification.json](verification.json), [independent-replay.json](independent-replay.json), and [INDEPENDENT-REPRODUCTION.md](INDEPENDENT-REPRODUCTION.md).

| Gate | Result in each complete replay |
|---|---|
| Python unit and adversarial suite | 58 tests passed |
| Saved certificates | 17 producer recomputations and independent `python3 -I checker.py` verifications |
| Production pointer handlers | 687 synthetic event invocations; 686 independent finite-pointer oracle calls; 60 exact continuous-query oracle calls |
| Deterministic offline compilation | 2,649,274 bytes; zero external resources; byte-identical recompilation |
| Compiled-page rendering and routing | 89 renderings; 17 routed gestures; 69 finite and 49 continuous independently checked event decisions |
| Query controls | 21 lift-query clicks; 37 continuous-query clicks |
| Source freeze | 20 files; exact original manifest digest; checked before and after replay |
| Fourth-system receipt | Manifest, encoder, and input bytes verified |

The final `demo.html` SHA-256 is:

```text
2e252099e1d63a42edd1bc594b94447d8e83b3a67c0963f2334e77c5af7b48c7
```

The required tests use only Python and Node standard libraries. They were executed with Python 3.12.14 and Node.js 24.22.3. From the extracted package directory, the single complete reproduction command is:

```sh
python3 run_all.py --require-holdout --log reproduced-verification.json
```

This command verifies existing saved artifacts rather than rebuilding them in place. To independently inspect a certificate, synthesize another report from a disclosed family, or compile all data into a new offline page:

```sh
python3 -I checker.py data/permutation_S4_adjacent.json reports/permutation_S4_adjacent.json
python3 synthesize.py data/holdout_chip_firing.json --output /tmp/q69-holdout-report.json
python3 -I checker.py data/holdout_chip_firing.json /tmp/q69-holdout-report.json
python3 compile_demo.py data --output /tmp/q69-demo.html
python3 freeze.py verify
```

`demo.html` implements actual pointer-down/move/up handlers, frozen speculative targets, preview and commitment, synchronized SVG panes, finite Voronoi overlays, continuous medial overlays, and branch-sheet continuation. Escape cancels; Rewind restores the prior committed state. Coarse-pane queries expose zero or multiple lifts instead of changing state ambiguously. The Node suite executes those production handlers; the additional compiled-page test routes the page's registered handlers through a disclosed minimal DOM test double. Their numerical counts are execution evidence, not native browser-paint measurements.

## 12. Completion matrix

Every obligation below has a proof, an implemented exact case, a checked negative result, or a combination of those. A false requested implication is resolved by a counterexample rather than asserted as a theorem.

| Request obligation | Completed result and evidence |
|---|---|
| Exact speculative-rendering model | Fixed source, handle, targets, anchors, and tie policy; `PROOFS.md` §1; `runtime.js`; frozen-context trajectories |
| Discrete separability and sharp Voronoi margin | Injectivity characterization, exact halfplanes, δ/2 sharp open-ball radius; proofs §2; full finite certificates; alias and forgery tests |
| Natural failure and synthesized repair | Explicit S4 two-line alias; all requested natural layouts; positive-margin anchor alternatives; complete finite Pareto frontiers |
| Continuous projection, medial sets, reach | General closed-set theorem and six exact analytic descriptors; proofs §§3–4; rational/algebraic query certificates; jump and forgery controls |
| Continuity versus monotonicity | Reach-only implication refuted; exact derivative and sufficient direction condition; proof §5 |
| Local reversibility and hysteresis | Fixed-gesture retracing theorem; reverse-edge and old-anchor checks; directed chip-firing counterexample; cancellation/rewind distinctions |
| Isomorphism, projection, abstraction, arbitrary coupled constraints | Exact fibres, singleton characterization, zero/multiple-lift refusal; proof §8; history and constrained-bit tables; live pane synchronization |
| Covering monodromy and minimum memory | No global continuous section for degree k>1; k sheet distinctions; unbounded winding for universal cover; sampled-continuation boundary; proof §7; circle trajectories |
| Rewrite locality and path coherence | Four-edge/common-join tests, exact complement preservation, disjoint support/regions, product square and endpoint-fixed homotopy; proof §10; independent-tree and string cases |
| Overlapping critical pair | `ababa` gives two distinct irreducible oriented reducts; overlap verified; independence and confluence not conflated |
| Q56 law absorption | Quotient-factorization obstruction; transition-descent criterion; native boundary-matching theorem; observed and ambient law sets kept separate; proof §9 |
| Q58 parallel spatial quality | Exact grounded observation library; independently recomputed Bellman depths; universal n−1 versus one permutation identity warrants; proof §11 |
| Joint synthesis and trade-offs | Complete exact Pareto frontier over every disclosed candidate; numerical product order plus law-set inclusion; proof §12 |
| Beyond the executable descriptor list | General closed semialgebraic nearest/medial/reach formulas and quantifier-elimination characterization; proof §13; no false claim of implemented general CAD |
| Unrestricted synthesis boundary | Scaling obstruction and undecidability of computable-real collision; proof §§12,14 |
| S3/S4 adjacent and star benchmarks | Exhaustive domain generation, five natural views, two anchor variants per view, history versus evaluation; domain tests and four full reports |
| Expression and braid worlds | Associativity, commutativity, distributivity, polynomial endpoint proof, independent redex squares, overlapping critical pair; domain tests and reports |
| Ordered-control and continuous world | Ordered segment, ordered-pair polytope, full parabola, V, circle/cover, and parallel branches; exact descriptor/query replays |
| Isolated checker | Independently coded complete reconstruction; standard-library-only imports; `python3 -I` from fresh working directories; mutation rejection |
| Offline interactive demonstration | One self-contained HTML/SVG file; actual speculative future anchors; exact finite selection; overlays; synchronized preview; commit/cancel/rewind; continuous branch continuation |
| Required Node state-agreement verification | Production handler trajectories against isolated Python decisions, plus compiled-page event routing; `verification.json` and independent replay |
| Frozen unseen fourth system | Manifest predates fresh chip-firing selection; data-only encoder; unchanged core/HTML compiler/checker; bound receipt; independent semantic audit and full replay |
| Required documents and complete runnable code | This resolution, `PROOFS.md`, `VOCABULARY.md`, `SCHEMA.md`, `freeze-manifest.json`, full sources, data, certificates, tests, and reproduction instructions |

The three-world benchmark and post-freeze fourth system use the same analyzer, checker, synthesis order, rendering records, and compiler. The independent replay closes the request's specified completion gates. `REVIEW.md` records the earlier pre-freeze review; its statement that the holdout was still pending describes that earlier checkpoint and is superseded by `INDEPENDENT-REPRODUCTION.md` and the final replay evidence.

## 13. Exact boundaries of the result

The executable contract is finite rational render tables and the six stated analytic descriptor families. The theory covers more general closed semialgebraic images, but this artifact does not implement general quantifier elimination. Arbitrary renderer-program equality is undecidable; unsupported inputs are rejected. Rational strings have exact mathematical meanings within runtime memory and conversion limits. JSON numeric tokens must be safe integers, including in semantic metadata; nonintegral or larger exact numbers use the schema's strings.

Optimality is relative to the finite disclosed candidates, scale choices, record decomposition, declared visual extents, law sets, and observation library. Repaint is the union of declared old/new endpoint extents, not measured pixel repaint, elapsed rendering time, or swept animation area. Changed-record counts depend on record identity. Unit observation depth is not a claim about human perception or the arithmetic cost of evaluating a spatial predicate. The native matching theorem applies to the selected matching subdiagram and its gluing/tracing operations, not to arbitrary additional decorative records.

The generic checker certifies the supplied state and transition tables. Mathematical adapter validity has separate proofs and tests for the supplied worlds; explanatory metadata is not accepted as an arbitrary-domain proof. A compiler-valid table can describe a different mathematical system from its author's prose, which is why the adapter proofs are part of this deliverable.

The locality theorem constructs a valid continuous interpolation in its stated display space. The viewer redraws discrete endpoint states and does not animate that interpolation. Circle branch continuation assumes the stated intersample angular bound; exact antipodal and center samples are exposed, and unobserved loops cannot be recovered from sampled endpoints. Image reach alone does not repair a noninjective parameterization or a noninvertible pane projection.

The mathematical finite selector uses exact rationalized diagram coordinates. Native pointer coordinates and SVG paint have finite precision. Very small exact margins may be physically indistinguishable on a device. The supplied pointer and compiled-page tests verify the production JavaScript state decisions and event routing with synthetic events and transforms. **Native browser painting, CSS layout, and native SVG coordinate transforms were not reproduced:** the installed Chromium launcher had no browser binary, and an official binary download was denied. The optional native-browser command is supplied in `README.md`; it is distinct from the required, completed Node agreement gate. Static exported SVGs were separately rasterized and inspected.

These boundaries identify exactly what the proofs and executable evidence establish. They do not leave any case in the accepted schema as a stub or convert a failed mathematical property into a claimed success.

## References

1. Joshua Horowitz, Andrew Blinn, and Jeffrey Heer. *Declarative Dragging*, UIST 2026. [Project and implementation context](https://declarative-dragging.github.io/); [authors' final paper](https://declarative-dragging.github.io/D2.pdf); [DOI 10.1145/3830398.3830556](https://doi.org/10.1145/3830398.3830556). Used for the speculative-rendering interaction model, not as an external certification of this package.
2. Herbert Federer. *Curvature Measures*, Transactions of the American Mathematical Society 93 (1959), 418–491, §4.1. [DOI 10.2307/1993504](https://doi.org/10.2307/1993504). Used for reach terminology; the needed statements and example calculations are proved in `PROOFS.md`.
3. [Q56 law-absorption review at commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md). Used to distinguish finite render equality from general native-operation laws.
4. [Q58 parallel-spatial review at commit b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md). Used for grounded observation protocols and the separation of finite task certification from universal semantic warrants.
5. [Conceptual framework at b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md); [instance views](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/instance-views.md); [continuous dragging](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/dragging.md); [historical motivation](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/InitialDump/FirstConvo.md). These are the supplied commit-pinned context, not moving-branch sources.
6. Alfred Tarski. *A Decision Method for Elementary Algebra and Geometry*, revised edition (1951). [Publisher](https://www.ucpress.edu/books/a-decision-method-for-elementary-algebra-and-geometry/epub-pdf). George E. Collins. *Quantifier elimination for real closed fields by cylindrical algebraic decomposition* (1975), LNCS 33, 134–183. [Publisher and DOI](https://link.springer.com/chapter/10.1007/3-540-07407-4_17). These support the general decision-procedure claim in proof §13.
7. A. M. Turing. *On Computable Numbers, with an Application to the Entscheidungsproblem*, received 1936, published in Proceedings of the London Mathematical Society s2-42 (1937), 230–265. [DOI 10.1112/plms/s2-42.1.230](https://doi.org/10.1112/plms/s2-42.1.230). The required diagonal argument and computable-real reduction are also given in proof §14.

