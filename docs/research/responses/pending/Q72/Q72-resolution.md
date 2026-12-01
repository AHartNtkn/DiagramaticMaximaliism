# Q72 resolution — Certified hybrid continuous/discrete dragging

**Question:** Q72-request-01.  
**Status:** Closed with an explicit executable contract and proved obstructions to the stronger unrestricted guarantees.  
**Verification:** 85 tests passed; 9 independent certificate replays passed; all 24 forged certificates rejected; post-freeze holdout passed without changing any frozen source; clean-directory reproduction passed.

## 1. Result and exact scope

The deliverable implements one domain-independent compiler for rational polynomial walls, continuous parameter maps, sign-defined facts, declared geometric invariants, and explicit transition actions. It emits the six requested operations: `chamber_leaf`, `wall_transition`, `between_homotopy`, `hysteresis_band`, `branch_switch`, and `floating_anchor`. The separate checker reconstructs every certificate from the raw input using Python's standard library and no sibling imports. The offline SVG interface uses a third exact-arithmetic implementation in JavaScript for live pointer segments. [SCHEMA.md](SCHEMA.md), [VOCABULARY.md](VOCABULARY.md), [checker-interface.md](checker-interface.md).

The compiler automatically expands determinant equations, derives derivative/clearance bounds, classifies exact states, isolates and orders wall events, evaluates transition guards, checks every affine interpolation over its entire real interval, selects a certified motion, replays atomic hysteresis, and compares full corner actions. For endpoint-based requests it generates the direct path and every path through one waypoint in the specified rational grid; it selects the first legal result without a hand-authored detour. The same executable accepts all declared controls and the post-freeze system. The exact supported-scope soundness theorem is PROOFS §9.2.

The stronger interpretation of the request is impossible or underdetermined in several places. Wall equations alone do not specify geometry, legal interpolation, a noise budget, branch semantics, or a preference among incomparable designs. Positive hysteresis cannot maintain the exact current chamber label everywhere. A nondegenerate strict triangulation cannot interpolate an edge flip continuously while fixing its sites. Arbitrary geometric path-class equality over unrestricted rational semialgebraic spaces is undecidable. These are proved boundaries, not promises silently removed from the implementation. PROOFS §§3.4, 5.3, 9.1, 9.3.

The implementation does **not** claim to compute a global CAD, infer a faithful path-groupoid presentation from arbitrary predicates, decide all possible continuous motions, or export a particular Dragology version's TypeScript API. Its relation to D2 is a formal six-operator reference algebra, executed by the supplied offline runtime. Original D2's model-driven primitives and speculative rendering are described in the [authors' paper](https://declarative-dragging.github.io/D2.pdf); the additional mathematical obligations and operator correspondence are explicit in VOCABULARY.md.

## 2. Mathematical conclusions

### 2.1 Chambers and exact wall detection

A sign vector is not necessarily a chamber: `x²−1>0` denotes two connected intervals. The compiler therefore reports actual signs and certified connected local patches, without asserting that every sign region is connected. Nonzero polynomial signs are constant on connected chambers; identically zero predicates retain the constant zero label. PROOFS §2.1.

For `w(u)=Σ cα uα` on a specified rectangle, the compiler computes rational coordinate-derivative bounds and their sum `L`, proving

\[
|w(u)-w(v)|\le L\|u-v\|_\infty.
\]

At a regular interior sample `u₀`, half the minimum of its distance to the rectangular bounds and every `|wᵢ(u₀)|/Lᵢ` is a certified patch radius. Every point of that closed patch retains its strict wall signs. This is a lower bound on clearance, not a claim that the largest inscribed ball or exact Euclidean distance was computed. A whole open chamber can have zero infimum clearance; a compact subset disjoint from the wall union has positive uniform clearance. PROOFS §§2.2–2.3.

Each affine drag segment substitutes into every wall polynomial. Exact Sturm analysis identifies all roots on the closed interval, including irrational events, repeated roots, tangencies, endpoint contacts, and identically-zero wall-following paths. A joint square-free polynomial orders simultaneous and distinct events; the original per-wall polynomials retain their actual multiplicities. Before/at/after signs and facts distinguish an auxiliary predicate zero from a semantic transition. PROOFS §§2.4–2.5; `checker.py` and `runtime.js` independently implement these checks.

The `event` label attached to a **joint square-free root** describes that auxiliary polynomial. It is not the physical crossing type of each original wall. A circle tangency retains multiplicity two in its original-wall analysis, has equal signs before and after, and receives no sign-flip action when the transition guards require a sign change. This distinction is exercised by the holdout.

### 2.2 Hysteresis, jitter, and fidelity

The score used by each latch is `sᵢ=wᵢ/scaleᵢ`. The threshold `η` has normalized-score units. A score threshold is not automatically a Euclidean-distance band, and rescaling a polynomial without adjusting its scale changes the policy. The derivative certificate translates a pointer-jitter bound into a score-jitter bound. PROOFS §3.

For a scalar Schmitt latch, a fixed jitter set of score diameter strictly below `2η` cannot produce repeated alternating updates. For the atomic vector policy, each coordinate can change at most once under that same diameter condition, hence at most `m` accepted vector updates occur. A finite-variation trace satisfies the explicit bound

\[
N_{\rm updates}\le m+\sum_i\frac{\operatorname{TV}(s_i)}{2\eta}.
\]

Bounded speed gives a dwell bound; continuity on a closed finite time interval gives uniform continuity and excludes infinitely many threshold-separated toggles there. Small consecutive steps alone are not a jitter-radius condition. PROOFS §§3.1–3.3.

Independent wall bits are unsound as chamber labels. For walls `(x,y,x+y)`, individually delayed signs can become `(+,+,−)`, which no point realizes. The implemented latch stores a whole previously visited actual vector and only replaces it atomically. The independent audit reproduces and rejects the impossible-bit forgery. `tests/test_geometry_audit.py`.

Atomic retention can stall: one differing wall close to zero can block an update while another differing score grows. Consequently there is no general global wall-location lag bound for this policy. A local lag bound requires a single relevant wall, a transverse crossing, and a lower bound on normal progress. PROOFS §3.5.

The exact state and retained state are therefore separate outputs. The UI draws the exact geometry and shows the delayed label separately. Exact Delaunayhood, coordinate order, and LP optimality are not attributed to a retained label after the pointer crosses the true wall. This separation is necessary: positive hysteresis and everywhere-exact current-state fidelity are incompatible. PROOFS §3.4.

### 2.3 Legal `between` motion and obstructions

For a proposed piecewise-affine path, every polynomial invariant is decided over every **entire** edge. Strict and weak inequalities differ at tangencies and endpoints. All alternative candidates must have identical endpoints. Selecting a legal candidate is complete relative to the specified finite catalogue, including the automatically generated finite-grid catalogue. PROOFS §§4.1–4.4.

The marker-exchange control exposes the basic failure of straight interpolation: two labelled markers exchanged by straight-line interpolation meet at the midpoint. The compiler rejects that candidate and synthesizes a legal one-waypoint planar detour from the endpoints. A finite search can still fail when a continuous path exists; the holdout deliberately demonstrates that boundary.

For fixed sites, an exact triangulation flip cannot remain an everywhere-nondegenerate strict triangulation throughout a continuous edge interpolation. Keeping both diagonals creates a proper crossing; omitting both gives a quadrilateral face rather than a triangulation. The implementation uses maximal empty-circle polygonal faces at cocircular ties and does not call a visual crossfade a legal triangulation. Hull membership changes force the affected oriented area through zero. PROOFS §§5.3–5.4.

An LP optimizer has a different obstruction: a transverse change between distinct unique optimal vertices cannot have a continuous exact optimizer selection. Motion along a tied optimal edge is legal while the objective remains on its normal-fan wall. The two LP motion tests certify these opposite outcomes. A real-root birth/death changes cardinality and forces collisions of merging roots, so it cannot be treated as a bijective branch permutation with positive marker separation. PROOFS §§7.2–7.3.

### 2.4 Corner coherence and branch memory

The checker compares finite actions on **every** register value and free-group actions on **every** basis generator. It also checks inverse generators. A path-bound corner requires legal paths with equal endpoints, extracted event words equal to the declared words, and no ambiguous event ordering. An invalid bound path cannot certify a geometric corner even if its abstract action word equals another word.

The strand controls certify

\[
\sigma_1\sigma_3=\sigma_3\sigma_1,
\qquad
\sigma_1\sigma_2\sigma_1=\sigma_2\sigma_1\sigma_2.
\]

The signed braid comparison uses the standard Artin action on a free group, not only the induced permutation. The local identities are derived in PROOFS §6; faithfulness is the cited [Shpilrain theorem](https://shpilrain.ccny.cuny.edu/braids.pdf), Theorem A, family (1), `k=1`. A deliberately false mixed-sign relation is correctly recorded as false. Horizontal triple equality is a projection event; three actual coincident planar markers impose four scalar equalities. Distinct fixed heights exclude those actual collisions in the strand controls.

Local relation coherence does not imply trivial global holonomy. The punctured-plane root-cover control has a closed base loop that exchanges two sheets; its three-sheet version needs a distinct inverse action for a reversed loop. Those directions are independently tested. A memoryless lookup exists for a chosen branch precisely when every relevant loop fixes that branch. An orbit with `r` distinct required branch states needs at least `r` memory states, or `ceil(log₂ r)` bits. Infinite holonomy orbits cannot be stored exactly in a finite branch register. PROOFS §8.

An unresolved simultaneous event is not assigned an arbitrary word. The browser preserves its unresolved diagnostic until an explicit reset or certified restart. Hysteresis history is also not identified with topological holonomy: a contractible scalar loop can change a latch state.

## 3. Contrasting worlds

The following counts are read from `reports/verification.json`. “Patches” means positive-radius local certificates, not a claim that the compiler enumerated every global connected chamber.

| Control | Wall predicates | Samples / patches | Prescribed paths | Distinct result |
|---|---:|---:|---:|---|
| Four-site Delaunay | 11 | 9 / 7 | 3 | Exact incircle flips, hull transition, cocircular quadrilateral, and excluded collision corner. |
| Five-site Delaunay | 25 | 20 / 19 | 4 | A genuine collision-free cocircular/collinear corner, transverse crossing, loop diagnostic, and wall-following collision control. |
| Three strands | 6 | 6 / 6 | 3 | Geometrically bound signed Yang–Baxter relation, false mixed-sign comparison, and simultaneous-projection ambiguity. |
| Four strands | 12 | 6 / 6 | 2 | Geometrically bound commuting disjoint crossings. |
| Polygon LP | 10 | 9 / 2 | 2 | Exact maximizer guards, normal-fan circuit, tied-face interpolation, and rejected continuous unique-optimizer interpolation. |
| Cubic coefficients | 3 | 4 / 1 | 3 | Two folds, exact discriminant cusp, root-count change, and rejected constant-root-count path. |
| Marker exchange | 2 | 3 / 2 | 2 | Midpoint collision rejected; a detour synthesized from endpoints. |
| Root-cover transport | 3 | 2 / 1 | 5 | Nontrivial two-/three-sheet transport, reverse action, and round-trip cancellation. |
| Blind overlapping-disc system | 2 | 14 / 6 | 14 | Four independently proved chambers, transverse corner coherence, tangency contracts, finite-search success and failure, and a global exclusive-transfer obstruction. |

### Delaunay validity is not inferred from area tests alone

The raw states use maximal empty-circle convex faces. Lifting each planar point `(x,y)` to `(x,y,x²+y²)` identifies empty-circle faces with lower faces of the lifted convex hull. Their projections cover the planar convex hull with disjoint interiors; generic faces are triangles with positive chosen orientation. This proves the chamber-family claim beyond the finite samples. PROOFS §5.6.

An independent implementation additionally checks all 26 generic Delaunay samples using numeric rational determinants, exact convex polygon clipping, and hull-area equality. It verifies positive orientation, empty circumcircles, pairwise zero intersection area, exact coverage, and agreement between scene polygons and fact guards. `tests/test_geometry_audit.py`.

For four sites with three fixed noncollinear sites, the moving point's circumcircle and a fixed-pair collinearity line meet only at the fixed sites, so the putative corner is a collision. For the five-site control, fix

\[
A=(-2,0),\ B=(0,-2),\ C=(2,0),\ E=(1,3),\ D=(u,v).
\]

At `D=(0,2)`, `A,B,C,D` are cocircular and `A,D,E` are collinear, with all sites distinct. The raw incircle equation is `8(4−u²−v²)` and the raw orientation `orient(A,E,D)` is `3(v−u−2)`. Their gradients have determinant `−96`, proving transversality. `E` is outside the circle. This is a genuine active flip/hull diagnostic, not the excluded four-site case. PROOFS §5.7.

## 4. Blind post-freeze experiment

The freeze was created before the fourth system was selected. It fixes 30 files: every executable source and test, the executable schemas/vocabulary, and all eight declared raw controls.

```text
Frozen file-map SHA-256:
4f945062b94aa6a73cc6899c1fa954e527d4dffb1097c07cb1e4813a4cb292c3

Freeze manifest SHA-256:
15de14f7eb9934d85f754efe6a06dca9fa3f6f95e3c425d297d77ccf7cc12ae5

Holdout raw-input SHA-256:
c1e4a5285c473489a3fb71dc0e4bf646c8ea0fd758100bdd4b92aca246ba2339
```

The source freeze timestamp is `2026-12-01T15:15:39.752063+00:00`; the independent selection timestamp is `2026-12-01T15:18:29.732730+00:00`. `holdout-record.json` binds the subsequent input to the frozen manifest. `freeze.py verify` passes after every holdout and clean-directory replay. No frozen executable was changed to accommodate the new system.

The selected system consists of two closed sensor discs with centers `(-3/4,0)` and `(3/4,0)` and radius `5/4`. Its wall equations are

\[
w_L=x^2+y^2+\tfrac32x-1,
\qquad
w_R=x^2+y^2-\tfrac32x-1.
\]

They meet at `(0,±1)` with nonzero Jacobian determinant. The four open occupancy chambers are proved connected in the specified domain, independently of the compiler's six local patches. [HOLDOUT.md](HOLDOUT.md) gives the chamber and obstruction proofs.

The unchanged tools checked 14 paths, 21 prescribed path edges, 28 joint path events, 68 generated candidate paths, three corner-action diagnostics, and 34 hysteresis samples. Ten prescribed paths are legal. The fine-grid exterior search selects candidate 14 with waypoint `(-1,-3)`; the coarse grid rejects every candidate even though an exterior detour exists. A separate exclusive-coverage transfer is globally obstructed by continuity. Tangency is accepted under the weak exclusion contract and rejected under the strict contract. Two corner statements are bound to actual geometric paths; the third is explicitly an unbound algebraic diagnostic.

## 5. Law absorption and the Pareto comparison

The compiler preserves the presentation-relative distinction required by Q56/Q58. Named point references enforce vertex–edge incidence. Continuous chamber motion preserves strict coordinate/order signs. Distinct fixed token heights exclude actual marker collisions. Incircle tests, LP maximization, root discriminants, hysteresis updates, and action comparisons remain explicit guarded or externally checked obligations. Geometry is not credited with proving those computations merely because their output is drawn. VOCABULARY.md gives the complete ledger.

`quality.py` retains incomparable designs under three declared measurements: certified fixed-base jitter margin, discrete fact-readout repaint charge, and maximum sampled normalized-score lag. It does not combine them into an arbitrary weighted score. In a single signed-distance wall model with unit crossing speed, thresholds `0`, `1/16`, and `1/8` yield incomparable exact/margin/lag designs; a redundant whole-scene repaint design is dominated. Across the nine finite trace menus, 19 designs remain nondominated. `reports/pareto.json` records every design and its units.

The measured lag is not promoted to a global geometric bound. Continuous SVG painting is excluded from the discrete repaint charge. Neither these exact finite counts nor the law-absorption proofs assert a measured human clarity or learning advantage.

## 6. Independent reproduction

Run from the extracted `Q72` directory:

```bash
python3 run_all.py --clean-room
```

The completed run records:

| Gate | Observed result |
|---|---:|
| Unit tests | 85 passed |
| Independently factored polynomial sweep | 160 cases, through degree 14 |
| Standalone isolated certificate checks | 9 passed |
| Forged certificates | 24 rejected |
| Node exact source samples | 98 matched |
| Samples delivered through actual registered pointer handlers | 98 matched |
| Certified path/candidate edges compared across JavaScript and Python | 247 matched |
| Live pointer segments independently analyzed by Python | 78 matched |
| Certified motion playbacks | 20 passed |
| Frozen files | 30 unchanged |
| Clean-directory regenerated outputs | 12 byte-identical |
| Inputs checked with `checker.py` copied alone, without sibling Python files | 9 passed |

The 12 byte-identical outputs are the nine certificates, `demo.html`, `reports/node-replay.json`, and `reports/pareto.json`. The main reproduction receipts are [reports/verification.json](reports/verification.json) and [reports/clean-room.json](reports/clean-room.json).

The negative suite rejects altered determinant coefficients, changed raw wall sources, undersized derivative bounds, false chamber signs/facts, unjustified clearance, forged hysteresis updates, illegal interpolation, changed generated waypoints, erased collision roots, falsely accepted signed corners, scrambled geometric words, erased monodromy, invented simultaneous-event order, Boolean-as-sign substitutions, and floating values substituted for exact outputs. Honest certificates reporting false assertions or rejected paths remain valid diagnostic certificates.

Independent review found and corrected substantive defects before the freeze: skipped branch transport during playback, recursion-depth dependence for a root at `2^-1100`, disagreements in accepted rational scene forms, differing candidate endpoints, and geometric corner bindings that did not include path legality. The fixes have executable regressions. [reports/independent-review.md](reports/independent-review.md), [math-audit.md](math-audit.md).

The Node replay uses a DOM/layout/event adapter and executes the production event handlers unchanged. A Chromium/Firefox rendering run was not performed. SVG coordinates, wall contours, and the holdout's inscribed drawing polygons are approximate; exact mathematical decisions use rational arithmetic and polynomial certificates.

## 7. Completion matrix

| Requested obligation | Resolution |
|---|---|
| Finite hybrid D2 vocabulary and one compiler | Implemented, schema-bound, and used unchanged across all nine inputs. |
| Exact chamber classification and clearance | Exact signs and facts, connected local patches, chamber-family proofs, and the obstruction to a positive whole-chamber minimum. |
| Exact wall detection | Complete closed-segment root analysis and ordered simultaneous-event partitions; tangency and wall-following retained. |
| Anti-chatter hysteresis | Explicit atomic automaton with proved jitter, variation, and dwell hypotheses; fidelity and global-lag limitations proved. |
| Nondegenerate `between` | Exact full-path invariant checks, automatic finite-grid detours, and explicit collision/flip/optimizer/root-bifurcation obstructions. |
| Codimension-two coherence | Geometrically bound disjoint and signed braid relations, active five-site corner diagnostic, commuting holdout crossings, and ambiguity rejection. |
| Branch memory | Full action checking, nontrivial root-cover loops, inverse-loop regression, and the sharp orbit-size memory lower bound. |
| Q56/Q58 comparison | Presentation-relative law ledger and unweighted nondominated finite design menus. |
| Mandatory contrasting worlds | Four-/five-site Delaunay; three-/four-strand permutations and braids; both polygon LP and cubic coefficients. |
| Blind fourth system | Selected and encoded after source freeze; all frozen executables unchanged and successful. |
| Executable and isolated checker | Complete producer/runtime plus `python3 -I checker.py`, pure stdlib with zero sibling imports. |
| Unit, negative, Node, freeze, and independent replay gates | Passed with the counts and receipts above. |

The remaining limitations are stated contract boundaries: no general CAD in this implementation, no universal continuous-motion search from finite-grid failure, no automatic arbitrary path-presentation discovery, no unrestricted path-homotopy decider, and no conflation of exact geometry with delayed labels. None is represented as a successful certificate.

## Deliverables

`Q72-resolution.zip` provides this report, the full proofs, vocabulary and schemas, all executable sources and tests, raw inputs and certificates, the freeze/holdout records, the self-contained `demo.html`, the review reports, and the reproduction receipts. `README.md` lists individual commands. No code or proof section is left for the reader to complete.
