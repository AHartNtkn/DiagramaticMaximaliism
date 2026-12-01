# Q63 resolution — semantic edits, geometric burdens, and ambient realizability

**Question:** Q63 · **Dispatch:** Q63-request-01  
**Status:** Closed with a corrected formal statement, exact mandatory controls, independent reviews, and successful post-freeze transfer.

## 1. Result

The requested unconditional partition of individual marks into semantic, forced-incidental, and eliminable-incidental classes is false. The conditions in the request compare different relations: sensitivity of a specified edit, existence of an alternative realization, and reachability by legal moves. They can overlap and leave a reachability obstruction unaccounted for. The inverse braid pair is a counterexample to disjointness. The Fano examples below exhibit a strictly positive reachability gap.

The replacement is an invariant collection of edit predicates and exact minimum-count quantities, relative to a complete declared interface. This resolves the formal requirement by proving the obstruction to its literal formulation and proving the strongest replacement supported by those tests. It does not assign an arbitrary priority to overlapping labels.

The executable package certifies all mandatory braid, incidence, and graph controls. It computes exact finite-catalogue Pareto frontiers, actual visual automorphism subgroups, and optimal readers for explicitly derived geometric workloads. A separate agent supplied a fresh relabeled Petersen graph after the SHA-256 freeze. The frozen analyzer and isolated checker certified crossing number two and orientable genus one without repairs.

The complete arguments are in `PROOFS.md`; precise terms are in `VOCABULARY.md`; all input, output, arithmetic, interface, and trust contracts are in `SCHEMA.md`. The self-contained `gallery.html` displays the competing media and exposes the relevant exact certificates.

## 2. Requirement closure

| Requirement in the request | Resolution and evidence |
|---|---|
| Presentation-invariant semantic/incidental partition | Counterexample to the literal partition; exact interface-isomorphism theorem for edit sensitivity, minima, reachability gaps and excess. `PROOFS.md`, common definitions and braid supplement. |
| Relation to Q56 A/L/E/U | Transport theorem for the complete native/local/external interface; checked plane-projection versus spatial-braid ledgers. Static graph/incidence facts are not counted as absorbed laws. |
| Relation to Q58 Universal/Discriminative/Incidental | Exact minimal-positive-certificate definition; task-switching separation control; Bellman-optimal finite readers tied to geometric observations. |
| Fano and AG(2,3) straight-line obstructions | Exact Sylvester–Gallai premise checks, including every point pair and noncollinearity. Fano also has a separately proved projective-pseudoline obstruction. |
| Rational realizable control | Both Pappus 9_3 and Desargues 10_3, with all incidences and nonincidences checked using rational determinants. |
| B3/B4, R2/R3/far commute, S3/S4 | Ten braid examples; thirteen rewrite traces with fifteen steps; twenty-seven crossing positions with deletion and sign-flip probes; five permutation controls. |
| External braid invariants | Exact writhe, oriented closure linking, unreduced Burau Laurent matrices, and faithful Artin action. Completeness is claimed only for the Artin equality evaluator. |
| K4, K5, K3,3, Heawood, Möbius–Kantor | Exact rational plane drawings, lower bounds attaining the certified upper bounds, surface rotations, and complete visual subgroups. Möbius–Kantor's lower bound includes a complete finite exclusion of three crossings. |
| Medium Pareto comparison | Seven verified comparisons; source-bound cost vectors, absorbed-law sets, and inclusion of actual permutation subgroups. No scalar score. |
| Standalone isolated checker | `python3 -I checker.py`, standard library only; also replayed after copying only the checker and certificate into an empty directory. Zero sibling imports. |
| Unit and forged-certificate tests | 110 Python test methods, independently replayed; 185 gallery assertions. The integration review's discovered observation-channel forgery is fixed and has regression coverage. |
| Freeze before blind transfer | Thirty-three files frozen before fresh KG(5,2) input construction. Successful package and empty-directory replays; unchanged frozen hashes; insufficient-budget result honestly reports `UNKNOWN`. |
| Deliverables | This resolution, consolidated proofs/vocabulary/schema, manifest, complete producers/checker/tests, exact certificates, replay receipts, independent reviews, transfer record, and offline HTML/SVG gallery. |

No mandatory control or verification step is deferred. The capability limits in Section 11 delimit the assertions being proved; they are not unresolved numerical claims used by the comparisons.

## 3. The corrected invariant

### 3.1 Why a partition of marks fails

In B3 consider the word

\[
x=\sigma_1\sigma_1^{-1}.
\]

Deleting either single letter changes the writhe from zero to plus or minus one. Flipping either single sign changes it to plus or minus two. Since writhe is a homomorphism from the braid group to the integers, each of those edits changes the braid. Yet Reidemeister II deletes the pair and preserves the identity braid. Thus a crossing can be sensitive to singleton edits while participating in a removable batch.

This is not peculiar to that word. Removing one signed Artin generator changes writhe by one in magnitude; flipping its sign changes writhe by two. Every such singleton edit is sensitive, even in words with substantial removable length. A count of indispensable generators and a designated set of indispensable drawn letters are different claims.

In the symmetric quotient, both signs map to the same adjacent transposition. Sign-flipping is then insensitive, but deleting a single transposition still changes the permutation. The sign distinction disappears; the swap itself does not become semantically dispensable. The S3/S4 controls test both conclusions.

### 3.2 Complete interface and decomposition

Specify valid drawings D, semantic values S with equality, decoder d:D→S, native ambient transformations G, a decoder-preserving legal-move relation R, specified edits E, and a burden b:D→N. Operation/law and query contracts are additional declared data. For a valid edit e:x→y, its sensitivity is the predicate d(x)≠d(y). An invalid target and a contract violation are recorded separately.

For a nonempty decoding fiber define

\[
\mu(s)=\min_{d(y)=s}b(y),\qquad
\nu_R(x)=\min_{y\in\operatorname{Reach}_R(x)}b(y).
\]

Because legal moves preserve d and reachability includes x,

\[
0\leq\mu(d(x))\leq\nu_R(x)\leq b(x),
\]

and therefore

\[
\boxed{b(x)=\mu(d(x))+\bigl(\nu_R(x)-\mu(d(x))\bigr)+\bigl(b(x)-\nu_R(x)\bigr).}
\]

The three terms are the **fiber minimum**, **reachability gap**, and **removable excess**. They are counts; no canonical identification of individual crossing sites is asserted. A positive minimum is called incidental only when the declared decoder erases the geometric datum in question. Minimum word length of a nonidentity braid is not automatically an incidental defect.

An empty fiber is a realizability obstruction. Its minimum is undefined, rather than a positive count in an existing realization.

An isomorphism of complete interfaces transports drawings and semantic values bijectively, commutes with the decoder, preserves the count, and transports the ambient actions, legal moves, edits, operations, laws, cases, tasks, and probes in both directions. It maps fibers and reachable sets bijectively. Hence it preserves all the predicates and quantities above, Q56 tiers, Q58 minimal certificates, and exact reader costs. Arbitrary changes of generator set or medium need not have these properties.

Straightness requires special care. The planar ambient isotopy

\[
h_t(x,y)=(x,y+tx^2)
\]

sends a straight line to a parabola. Thus straightness is not an invariant of the full planar isotopy group. The package declares Euclidean groups when measuring metric symmetry and separately specifies which layout deformations may vary curvature or intersections.

## 4. Braids, knots, and the Q56 ledger

The braid decoder uses the faithful Artin action on a free group of fixed rank n. Equality means equality in B_n, not equality of endpoint permutations or closure links. The geometric convention, composition order, positive crossing convention, and exact free-word formulas are fixed in `SCHEMA.md`.

| Law or evaluator | Signed plane projection | Spatial geometric braid |
|---|---|---|
| Far commutativity, disjoint generator indices | A: native planar isotopy | A: native spatial isotopy |
| Inverse cancellation / R2 | L: local rewrite | A: native spatial isotopy |
| Artin relation / R3 | L: local rewrite | A: native spatial isotopy |
| Writhe | E: partial invariant | E: partial invariant |
| Oriented closure pairwise linking | E: partial invariant | E: partial invariant |
| Unreduced Burau Laurent matrix | E: evaluated exactly; not used as a complete equality test | Same |
| Faithful Artin action | E: complete fixed-n braid equality | Same |

B3 has no pair of distinct generator indices at distance at least two, so its far-commutativity schema is vacuous. The B4 controls provide the nonvacuous examples. R2/R3 are proved equations of braids, but their native versus local status changes with the declared interface.

The producer and checker independently implement reduced free-word substitution and Laurent-matrix arithmetic. They check every local rewrite in its surrounding word. The stored matrices are evidence to be recomputed, not trusted assertions.

| Braid example | Signed generator indices | Drawn length | Exact minimum length |
|---|---|---:|---:|
| B3 identity | [] | 0 | 0 |
| B3 positive generator | [1] | 1 | 1 |
| B3 negative generator | [-1] | 1 | 1 |
| B3 R2 pair | [1,-1] | 2 | 0 |
| B3 positive R3 | [1,2,1] | 3 | 3 |
| B3 negative R3 | [-1,-2,-1] | 3 | 3 |
| B3 pure commutator | [1,1,2,2,-1,-1,-2,-2] | 8 | 6 |
| B4 far commute | [1,3] | 2 | 2 |
| B4 mixed-sign far commute | [1,-3] | 2 | 2 |
| B4 contextual R3 | [3,1,2,1,-3] | 5 | 5 |

The pure commutator has trivial endpoint permutation, zero writhe, and zero pairwise closure linking, yet is nonidentity. Its length-six witness is `(sigma_1 sigma_2^-1)^3`. The finite search excludes every shorter possible word and the Artin evaluator verifies equality to that witness. An independent reviewer also excluded all words of length at most five using an SL(2,Z) image. At a deliberately insufficient search cap the producer reports a lower/upper interval and `UNKNOWN`, not a guessed minimum.

For knots, the package includes an explicit Reidemeister-I curl control: its projection writhe changes while the unframed unknot type does not. Consequently braid writhe must not be reused as an invariant of unframed knot isotopy. Five oriented closure-linking controls verify the implemented component/permutation conventions. General knot equivalence and virtual-braid equivalence are outside the implemented decoder.

## 5. Incidence geometry, curvature, and a concrete reachability obstruction

### 5.1 Exact straight-line obstructions and positive controls

The incidence decoder is exact marked-point membership in named supports. For a segment, every incident marked point lies on the supporting affine line and within the displayed segment; every nonincident marked point lies off that line. For a circle the full circle equation determines membership. Unmarked intersections do not create semantic points.

Sylvester–Gallai states that a finite noncollinear real point set determines a line through exactly two of its points. The verifier checks that every point pair in Fano or AG(2,3) belongs to a designated block with at least three distinct points, and checks the combinatorial premise forcing noncollinearity in any proposed exact realization. This contradicts the theorem. The proof and primary references are reproduced in `PROOFS.md`.

| Incidence structure | Points | Blocks | Verified conclusion |
|---|---:|---:|---|
| PG(2,2), Fano | 7 | 7 | No all-straight real realization; all 21 pairs covered by triples. Six segments plus one circle realizes it exactly. Minimum number of curved named supports is one in the declared line/circle medium. |
| AG(2,3) | 9 | 12 | No all-straight real realization; all 36 pairs covered by triples. |
| Pappus 9_3 | 9 | 9 | Exact rational straight realization; zero curved supports. |
| Desargues 10_3 | 10 | 10 | Exact rational straight realization; zero curved supports. |

For Pappus, use A=(0,0), B=(1,0), C=(3,0), a=(0,1), b=(2,1), c=(5,1), X=(2/3,1/3), Y=(15/8,3/8), and Z=(13/5,2/5). The nine blocks are ABC, abc, AbX, aBX, AcY, aCY, BcZ, bCZ, and XYZ. Every positive and negative incidence is checked.

For Desargues, use O=(0,0), A=(2,1), B=(1,4), C=(5,3), A'=(4,2), B'=(3,12), C'=(20,12), X=(5,-8), Y=(-4,-3), Z=(-31,12). The ten blocks are OAA', OBB', OCC', ABX, A'B'X, ACY, A'C'Y, BCZ, B'C'Z, and XYZ. Again, every incidence and nonincidence is checked. The displayed Pappus and Desargues segment choices have respectively four and five unmarked crossings; no minimum for those crossing counts is asserted.

Fano also fails the stricter projective-pseudoline medium in which every pair meets once. Subdivision at the prescribed triple points would embed a simple graph with seven vertices and twenty-one edges in RP^2, contradicting E≤3V−3=18. A circle is not a pseudoline satisfying that medium's hypotheses. The valid circle drawings allow extra unmarked intersections and do not contradict this obstruction.

### 5.2 Four Fano drawings

All four verified Fano drawings have one circular support, the same exact point–block relation, and primitive-colored incidence stabilizer of order 24. Their actual Euclidean symmetries and unmarked crossings differ:

| Drawing | Coordinate field | Unmarked transverse crossings | Euclidean symmetry order |
|---|---|---:|---:|
| Rational midpoint drawing | Q | 5 | 2 |
| Rational incircle drawing | Q | 3 | 2 |
| Equilateral drawing | Q(sqrt(3)) | 3 | 6 |
| Rational apex-inside drawing | Q | 2 | 2 |

The full point-preserving Fano automorphism group has order 168. The order-24 stabilizer preserves which abstract line is circular; it is only an upper constraint on geometric symmetry. The exact induced Euclidean groups above are strictly smaller. The checker compares explicit permutations, not these orders alone.

### 5.3 The five-crossing drawing has decomposition 5 = 2 + 1 + 2

Restrict the drawing family to a nondegenerate triangle ABC, points D,E,F in the interiors of BC,CA,AB, concurrent internal cevians AD,BE,CF meeting at O, and the circle through D,E,F. Require exactly the Fano marked incidences.

The concurrency point O lies strictly inside triangle DEF and its circumdisk. At most one of A,B,C can lie inside that disk: if two did, their entire connecting segment would lie inside, contradicting the circle membership of its marked side point. Therefore at least two of the segments AO,BO,CO cross the circle at distinct unmarked points. This proves a family lower bound of two.

It is attained by

\[
A=(0,4),\ B=(-3,0),\ C=(3,0),\ D=(0,0),
\quad E=(5/2,2/3),\ F=(-5/2,2/3),\ O=(0,4/11),
\]

with circle `x^2+y^2-(241/24)y=0`.

If all three triangle vertices are outside the circle, the same argument gives at least three crossings. Continuous exact-incidence deformation preserves each labeled vertex's inside/outside status, because changing it would require a forbidden incidence. The rational incircle drawing attains three in this subfamily.

For the initial five-crossing midpoint drawing, an explicit path reaches that three-crossing witness. With A,B,C,D fixed as above, set

\[
E=(3t,4(1-t)),\quad F=(-3t,4(1-t)),\quad
O=(0,4(1-t)/(1+t)),\quad 2/5\le t\le1/2,
\]

and use circle

\[
x^2+y^2-\frac{25t^2-32t+16}{4(1-t)}y=0.
\]

At t=1/2 there are five crossings; at t=2/5 there are three. Positive Bernstein-coefficient certificates prove the necessary strict inequalities over the entire interval. An independent symbolic audit also verified all 21 incidence identities and all 28 nonincidence guards. This is a legal layout deformation; it is not an ambient isotopy of the whole curve union, since two extra side intersections merge into marked tangencies.

Thus, for this family, starting drawing, count, and move relation,

\[
\mu=2,\qquad\nu_R=3,\qquad b=5,
\qquad 5=2+1+2.
\]

The third crossing cannot be removed by the specified continuous moves, although a two-crossing realization exists in the same medium and family. That is a reachability obstruction, not an obstruction requiring a change of medium. No connectedness assertion about the entire all-outside family is needed. No unrestricted minimum over every conceivable mixed-primitive Fano drawing is claimed.

## 6. Graph crossings and orientable surfaces

The graph decoder records original vertices, edges, and endpoint incidence. It erases nonvertex crossings; crossing signs are absent. A planarization introduces auxiliary four-valent vertices solely for proof, and the checker verifies the alternating pairing that recovers each original edge.

| Graph | Vertices | Edges | Exact planar crossing minimum | Exact orientable genus | Full graph automorphism order |
|---|---:|---:|---:|---:|---:|
| K4 | 4 | 6 | 0 | 0 | 24 |
| K5 | 5 | 10 | 1 | 1 | 120 |
| K3,3 | 6 | 9 | 1 | 1 | 72 |
| Heawood / Fano Levi | 14 | 21 | 3 | 1 | 336 |
| Möbius–Kantor | 16 | 24 | 4 | 1 | 96 |
| Post-freeze Petersen | 10 | 15 | 2 | 1 | 120 |

Every upper bound has an exact rational piecewise-linear plane drawing. The checker reconstructs every edge path, tests all segment incidences, rules out undeclared crossings and vertex coincidences, and checks cyclic rotations and the outer face. These are topological crossing minima; the witnesses do not assert rectilinear crossing minima or minimum bend counts.

The genus certificates give complete cyclic neighbor orders. The face permutation constructs an orientable cellular embedding, and the checker computes `n−m+f=2−2g`. Genus-one rows therefore have crossing-free torus embeddings. The gallery displays the exact face polygons with identified edge labels, not a suggestive picture of a torus whose gluing was left unspecified.

Girth–Euler bounds prove the crossing lower bounds for K5, K3,3, Heawood, and the held-out Petersen graph. The same bounds only give three for Möbius–Kantor. Its stronger lower bound is separately proved by finite exhaustion: 2,024 three-edge deletion sets, 30 automorphism orbits, 22,528 rotation assignments, two surviving sphere rotations, and zero complete legal one-crossing reinsertions. The reviewer independently enumerated the plane rotations without the producer's hexagon pruning and separately checked reinsertion endpoint slots. The four-crossing upper witness closes the gap.

K4 has both a one-crossing drawing and a zero-crossing drawing. Their relation is a legal semantics-preserving redraw, not an ambient isotopy preserving an existing intersection. The count one is eliminable under that redraw contract.

The supplied plane-map/surface-map subgroup orders are respectively K4 6/24, K5 2/20, K3,3 2/36, Heawood 1/42, Möbius–Kantor 2/32, and held-out Petersen 2/6. Plane-map groups preserve the designated unbounded face; closed-surface groups do not designate one. The numbers describe these verified witnesses and the declared ambient groups.

For Fano, point/line types must be preserved. The full Heawood graph order 336 admits type exchanges; the type-preserving order is 168. The supplied typed torus-map subgroup has order 21, not 42, and the typed plane-map subgroup has order one. The verified Levi bijection transports these subgroups to the same seven-point action used by the direct Fano drawings.

Each of the five mandatory training graphs also has a checked straight-segment R3 drawing at moment-curve vertices `(i,i^2,i^3)`. Four distinct such points are affinely independent by the Vandermonde determinant, so disjoint graph edges do not intersect. This construction is an abstract-graph embedding; it supplies no straight-line Fano incidence realization. The post-freeze transfer checks plane and surface witnesses without adding an R3 certificate.

Genus is incidental to the abstract graph decoder. It can be semantic under a different decoder that records the surface embedding or homology data. Nothing here certifies correctness in an unspecified proof-net calculus merely by drawing a graph on a surface.

## 7. Exact symmetry, Pareto comparisons, and Q58 queries

For a drawing V, Aut_vis(V) is the subgroup of semantic automorphisms induced by transformations in the declared ambient group that preserve V. It is the projection of the subgroup of admissible ambient/semantic transformation pairs. Relabeling conjugates this subgroup. The checker verifies actual permutation membership, identity, closure and source provenance.

Candidate A dominates B precisely when every declared cost of A is no greater, A's absorbed-law set includes B's, A's actual visual subgroup includes B's, and at least one comparison is strict. Incomparable subgroups of the same order remain incomparable. Static graph/incidence rows have empty absorbed-law sets because no algebra of native subject operations was declared for them; verified facts about a drawing are not substituted for universal absorbed laws.

For Fano, the cost vector is `(unmarked crossings, curved direct supports, handles, ambient dimension, missing direct line supports, scalar calls, spatial calls)`. The Levi medium has seven missing direct supports. Its zero curved-support count therefore does not pretend to straighten all seven abstract lines.

The checked Fano frontier consists of the equilateral direct drawing, the apex-inside direct drawing, the planar Levi drawing, and the torus Levi drawing. The midpoint and rational incircle candidates are dominated. This is exact for the declared catalogue, costs and groups, not a maximization over all possible depictions.

For each nonplanar training graph, the plane, torus, and R3 candidates remain on the declared frontier: each changes crossings, handles, dimension, or symmetry. For K4, the sphere candidate dominates under this vector because it removes the distinguished outer face and has the larger map-symmetry group at the same crossing/genus/dimension costs. In the identity-braid comparison, the zero-crossing planar and spatial candidates remain incomparable because the spatial native interface absorbs more laws but uses dimension three; the planar R2-pair drawing is dominated. The post-freeze graph is not an additional row in these frozen comparisons.

Q58 cue classes concern a specified task over a specified family. The finite analyzer enumerates exactly all inclusion-minimal sufficient sets of positive cues. A universal cue is true on the entire family; a discriminative cue participates in a minimal task certificate; an incidental cue does not. A two-bit control switches the task and thereby switches a cue between discriminative and incidental without changing the cue's edit sensitivity. Thus these warrant classes do not coincide with the crossing classifications.

For a finite reader, the optimal worst-case call depth satisfies the Bellman recurrence

\[
V(X)=0\text{ if the answer is constant on }X,
\qquad
V(X)=1+\min_{p\text{ splitting }X}\max_v V(X\cap p^{-1}(v)).
\]

The producer and checker independently solve this recurrence using different subset encodings. Every geometric workload has 49 selected-point/selected-block cases. In all four Fano layouts, both the direct-support workload and the selected-Levi-star workload have scalar depth three and scalar-plus-spatial depth one. The scalar probes read exact displayed coordinates/coefficients; the spatial probes compute point-on-support or connectivity of the selected star and mark. They do not read stored answer bits. Selector highlighting and grouping belong to the explicit preparation contract. These are exact finite-model call depths, not human reading times.

## 8. Validation and adversarial review

The full suite has 110 Python test methods: 19 braid, 20 graph, 35 incidence, 13 finite-protocol, and 23 integration methods. It was replayed independently under isolated mode. The gallery harness has 185 explicit assertions, executes the actual inline JavaScript with a minimal DOM, and needs only Node built-ins. Exported SVG figures were rendered and visually inspected. Full browser page layout was not tested because no browser engine was available.

The tests include forged rotations, crossings, incidences, SG hypotheses, rational/quadratic values, matrix/invariant data, local rewrites, group permutations, source costs, law sets, Pareto frontiers, motion claims, reader outcomes, duplicate JSON keys, floats, NaN, manifest tampering, and copied-checker isolation.

One substantive integration flaw was found and corrected before freeze. Ordinary Python equality treated `False` like `0`, while an observation partition distinguished them. A forged geometric reader could use that discrepancy as an extra information channel, lower its reported depth from three to two, recompute its Pareto frontier, and initially pass the whole bundle. Type-sensitive canonical JSON equality now governs both the observation partition and source binding. The complete attack is a regression test. Dictionary insertion order no longer creates a spurious observation; Boolean count aliases are rejected. Review notes retain the reproduction and correction evidence.

The standalone checker is assembled from audited self-contained sections. It imports only Python standard-library modules and never imports the producer. Independent review also supplied alternate finite enumerations and symbolic calculations for the critical arguments. This is executable certificate checking plus mathematical review, not proof-assistant kernel verification of every general theorem.

After freeze, the training certificate passed both package replay with manifest verification and an empty-directory replay with only `checker.py` and the certificate. The result reported `isolated_mode: true` and `sibling_imports: []`. Regenerating the training certificate and gallery before freeze produced byte-identical outputs.

## 9. Freeze and post-freeze transfer

The manifest committed 33 files at **2026-11-30 23:57:11.841317 UTC**. Its SHA-256 is:

```text
3413639d4d4098c05ebaa91725ffe7e62c69789336c9c0760c1c679d029ae598
```

The frozen standalone checker SHA-256 is:

```text
b28808352fbefaf6fdd4349caf7d968b95a39472b905206e2e9699805f7988ca
```

The transfer agent first verified the manifest, then constructed KG(5,2) at **2026-11-30 23:58:47.248855 UTC**. Its vertices are the ten two-element subsets of a five-element set; disjoint subsets are adjacent. A fresh post-freeze random seed selected the permutation `[1,0,8,3,9,2,4,7,5,6]`. The analyzer received neutral identifier `transfer_01`, the vertex count and explicit edges, with no graph-name lookup request.

At crossing budget four, the frozen generic analyzer produced a certificate. Both the package checker and its copied empty-directory version verified it under `python3 -I`; the manifest remained unchanged. Certified conclusions are 10 vertices, 15 edges, girth five, planar crossing minimum two, orientable genus one, full automorphism order 120, plane-map order two, supplied plane-coordinate Euclidean order one, and supplied torus-map order six.

The separate transfer audit imports no Q63 production code. It independently checks the rational drawing and visual groups, enumerates all 1,024 cyclic-order assignments, and finds 40 of genus one, 664 of genus two, and 320 of genus three. All 40 minimum-genus assignments have map-symmetry order six. The input, certificate and receipt are retained, so replay does not require selecting another random seed.

At budget one the same producer returned `UNKNOWN`, exit code two, with certified crossing lower bound two. The checker rejected that search result as an unproved certificate, exit code one. No code was repaired or extended to accommodate the transfer.

The complete construction seed, input, commands, timestamps, hashes, independent witness audit, standard output/error, exit codes and scope statements are under `reports/transfer/`. Its `README.md` gives replay instructions and `receipt.json` records the outcome.

This is an operational post-freeze holdout. The local records and manifest establish the execution sequence and subsequent byte integrity relative to the recorded digest. They do not provide an external timestamp authority or establish prior mathematical ignorance of the Petersen graph.

## 10. Reproduction

Extract the package, change into its directory, and run:

```sh
python3 -I checker.py --manifest freeze-manifest.json
python3 -I -m unittest discover -s . -p 'test_*.py' -v
node test_gallery.js
python3 analyzer.py --output reports/rebuilt-training.json
python3 -I checker.py reports/rebuilt-training.json --manifest freeze-manifest.json
python3 analyzer.py --graph reports/transfer/input.json --crossing-budget 4 --output reports/rebuilt-transfer.json
python3 -I checker.py reports/rebuilt-transfer.json --manifest freeze-manifest.json
python3 -I -B reports/transfer/independent_audit.py
```

Python 3.12 and the standard library suffice for all mathematical verification and Python tests. Node.js is used only for the gallery interaction test. Open `gallery.html` directly to use the offline comparison. The delivered checker is already assembled; it need not be rebuilt.

## 11. Exact boundaries

The result is complete for its stated mandatory controls and explicit contracts. Its limits are substantive:

1. **Unrestricted presentations:** no total algorithm computes minimum burden for every computable interface. For a machine T, use constant decoding and burden zero on n exactly when T halts within n steps, otherwise one. The fiber minimum is zero iff T halts. This does not assert undecidability of the finite graph, braid or real-incidence tasks treated here.
2. **Realizability:** the incidence checker supports rational and the declared quadratic-field witnesses, Sylvester–Gallai obstructions, and the stated pseudoline obstruction. It is not a complete solver for arbitrary oriented matroids or real-algebraic incidence systems.
3. **Search budgets:** a failed bounded graph or braid synthesis returns `UNKNOWN`. The generic graph producer supports at most 16 vertices, degree at most four, and crossing budget at most four; its upper-witness search permits each crossed original edge to participate in at most one crossing and requires attainment of its genus lower bound. A failed search supplies neither an impossibility theorem nor an exact positive minimum.
4. **Symmetry:** the Pareto comparisons use exact declared Euclidean or map-homeomorphism groups. Optional topological symmetry annotations for the rational incircle, Pappus, and Desargues drawings remain explicit lower/upper bounds; no comparison treats them as exact groups.
5. **Drawing optima:** the Fano crossing theorem is for the declared triangle/cevian/circle family and move relation. Graph optima are topological plane crossing numbers. No unrestricted Fano chart optimum, minimum-bend optimum, or empirical perception optimum is inferred.
6. **Media:** the frontiers are exact for submitted candidates and cost coordinates. They do not enumerate every possible medium. Direct line support, Levi adjacency, and spatial graph embeddings have explicitly different affordances.
7. **Knot semantics:** fixed-n braid equality, oriented closure linking, and the R1 counterexample do not constitute a general knot or virtual-braid equivalence solver.
8. **Trust and display:** the mathematical theorems, finite-search completeness arguments, interpreter and verifier implementation are trusted premises documented in `PROOFS.md` and `SCHEMA.md`. Gallery rendering is explanatory; exact decisions are made by the Python checker.

## 12. Sources and project alignment

The definitions extend the commit-pinned project interfaces rather than replacing them with unconditional visual judgments:

- [Conceptual framework, b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md).
- [Q56 law-absorption review, b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md).
- [Q58 parallel spatial quality review, b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md).
- [Diagram quality guide, b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/diagram-quality.md).
- [Test domains, b228ca4](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md).

Primary mathematical references used by the proofs:

- E. W. Dijkstra, [EWD1016: A computing scientist's approach to a once-deep theorem of Sylvester's](https://www.cs.utexas.edu/~EWD/transcriptions/EWD10xx/EWD1016.html): real ordinary-line theorem and finite descent.
- N. Elkies, L. M. Pretorius, K. J. Swanepoel, [Sylvester–Gallai Theorems for Complex Numbers and Quaternions](https://arxiv.org/abs/math/0403023): real projective formulation and field distinctions.
- J. Bokowski and P. Pokora, [On the Sylvester–Gallai and the orchard problem for pseudoline arrangements](https://arxiv.org/abs/1607.05864): pseudoline obstruction context.
- J. González-Meneses, [Basic results on braid groups](https://www.numdam.org/item/10.5802/ambp.293.pdf): Artin faithfulness, geometric braids and word equality.
- D. Archdeacon, [Heffter Arrays and Biembedding Graphs on Surfaces](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v22i1p74/pdf/): rotation-system realization principle.
- W. T. Tutte, [How to Draw a Graph](https://www.cs.jhu.edu/~misha/Fall07/Papers/Tutte63.pdf): rational barycentric drawing construction; final coordinate validity is independently checked.

All numerical values in the tables are reproduced from the delivered exact certificates. No graph-name table or floating-point heuristic supplies a crossing, genus, symmetry or reader conclusion.
