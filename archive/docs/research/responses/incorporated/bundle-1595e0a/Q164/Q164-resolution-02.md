# Q164, request 02 — Deriving an interface that produces native reasons

## Outcome

An exact prediction of a conclusion is insufficient when the reader must produce a particular kind of native evidence. The required criterion is **uniform production of accepted evidence from the information the reader is permitted to use**. It applies to the proof semantics before a replacement assertion or picture is selected.

There is no total algorithm for deciding this criterion for arbitrary decidable proof semantics, even with two native sources, one observation, one request, and immediate native proofs for both sources. Section 3 proves this obstruction.

An attainable construction follows under an identified additional resource: a typed native proof kernel with sound, source-independent proof constructors, together with effective closure of requests under those constructors and a certified finite generation bound. The construction **discovers** a generating evidence interface, infers its evidence-slot types, fills the slots by ordinary native proof search, and generates a reader operation. It is not given a designated list of missing proof obligations with their native lifts, a translation using a preselected repair, a replacement assertion domain, or a custom graphical interpretation of the repair.

The same design kernel is instantiated for three kinds of reasoning:

1. Tracing original edges to justify a graph cycle.
2. Combining original linear equations to prove a new equation, including cancellation by negative coefficients.
3. Producing a continuity radius for an arbitrarily chosen positive tolerance, thereby discharging a universal assertion about real inputs.

The graph example diagnoses the disclosed control. The second and third examples supply the transfer beyond it. The latter two have infinite rational or real parameter spaces and are not compiled into a finite predictive table.

The theorem guarantees a sufficient reusable interface. It does not assert a uniquely weakest observation, an optimal picture, or a universal no-extension decision. Those stronger claims are either false or require further resources, specified below. This is a complete obstruction-and-construction endpoint, rather than a conjecture about an unrestricted design algorithm.

## 1. Inputs, readings, and evidence

### 1.1 Native proof policy

Let `x` denote the original native premises. Let `q` denote a fresh request permitted by the use contract. Let

\[
V(x,q,e)
\]

mean that native evidence `e` is accepted as a proof of request `q` from `x`. Define

\[
W_x(q)=\{e:V(x,q,e)\}.
\]

The designer supplies what the native subject accepts as evidence. For example, this may be an original-edge trace, coefficients attached to original equation identities, or a positive radius satisfying an epsilon–delta condition. This is the proof policy explicitly allowed in the request. It is not a supplied composite repair, a chosen basis of auxiliary claims, or a layout.

There must be a common syntax for evidence across sources being compared. A reference to edge `r` means the record with that identity in the particular original source. A coefficient at row identity `r` multiplies that original row. Equal strings do not license changing those meanings. The source-specific predicate `V` checks them.

Let `h(x)=m` be all information provided by the old marks **and every reader-visible public parameter**, including the native type and premise-index context. The legal source fibre is

\[
X_m=\{x:\text{the native premises are legal and }h(x)=m\}.
\]

The declared request set `Q(m)` is fixed by that public information. The guarantees below range over requests legal for every source in the fibre. If a use contract instead admits a request only for some sources, its criterion uses the restricted fibre of sources for which that request is admitted. The three implementations determine their legal requests from the public marks.

The old language can include every true assertion about `h`, and `h` may already be an exact continuation quotient. Nothing below relies on an incomplete search within that language.

The claim verdict is not the evidence. In the examples, a native truth predicate can be written

\[
\operatorname{True}(x,q)\iff W_x(q)\ne\varnothing.
\]

Equality of these truth values, even for all future requests, does not imply the existence of a single evidence value usable for all compatible sources.

### 1.2 Reader access is part of the question

For the basic criterion, the reader receives only `m` and the fresh request `q`; the specified public parameters are already included in `m`. It does not inspect the hidden original or invoke a native prover on that original during reading.

If native inspections are permitted, model them explicitly as a protocol. A transcript `t` records their answers, and `X_t` is the set of original sources consistent with both the marks and those answers. Apply the criterion at the protocol's final transcript. Charge every inspection and every call to a prover.

This restriction is necessary. If an unrestricted reader may invoke a complete native prover on the full original, the zero-new-mark solution is simply to do so. The absence of a common literal path does not rule out one program that calls a path search on whichever original it receives.

The delivered reader has a source-free entry point: it receives an exported public interface, not the original source. Native checking against the original is a separate audit. That distinction is tested, not just asserted in the interface description.

## 2. The criterion before choosing the repair

### Theorem 1 — evidence adequacy

For a fixed nonempty source fibre `X_m` and request `q`, a reader with no further source access can output a native evidence value valid for every compatible original exactly when

\[
\bigcap_{x\in X_m}W_x(q)\ne\varnothing.
\tag{1}
\]

For all fresh requests, the corresponding implementable condition is the existence of an allowed procedure `r` satisfying

\[
V(x,q,r(m,q))
\quad\text{for every }x\in X_m\text{ and every legal }q.
\tag{2}
\]

**Proof.** At fixed `m,q`, the reader has identical inputs for every `x∈X_m`. Its output must therefore be one element accepted for every such source, proving necessity of (1). Any element of the intersection proves sufficiency for this fixed input. Across varying marks and requests, one additionally needs an effective selector implemented by the permitted reader operations; pointwise existence alone does not supply one. ∎

At the end of an inspection protocol, replace `X_m` by `X_t`. This yields the same exact condition after all paid inspections. Randomization does not improve an absolute correctness guarantee: every output that may be returned must be accepted on the entire remaining fibre.

This criterion identifies the role of the repair without choosing its type or appearance:

> The marks must support a uniform lift from the requested conclusion to accepted evidence referring to the original premises.

There are two distinct failures:

- **Information failure:** the intersection is empty. No computation using only those marks can produce the required native reason.
- **Construction failure:** the intersection is inhabited, but the permitted operations or resource bound do not supply a selector. This does not refute the native claim.

For an actual source `x`, a native refutation is different again: the requested claim is false in `x`. A false claim is not repaired by adding marks.

### No analogue of a uniquely coarsest predictive quotient

Consider three sources, one request, and accepted evidence sets

\[
\{a,b\},\qquad\{b,c\},\qquad\{a,c\}.
\]

Any two sources can be assigned the same mark and use their common evidence. All three cannot. There are three incomparable sufficient partitions, each consisting of one pair and one singleton, and their common coarsening is insufficient.

Thus proof-sufficient readings need not have a coarsest member. Predictive partition refinement cannot be transferred unchanged to this task. A source order, a permitted observation, a proof-size objective, or another declared criterion can resolve consequential choices. The proof policy alone does not select a unique one.

## 3. A sharp general impossibility

### Theorem 2 — exact no-extension detection is undecidable in general

There is no total algorithm that, for every decidable native proof checker and finite old source fibre, decides whether the existing mark already supports accepted evidence.

**Proof.** Given a program `p`, use two sources `s₀,s₁`, one old mark, one request, and natural-number evidence. Set

\[
\begin{aligned}
V_p(s_0,w)&\iff w=0\ \lor\
\bigl(w\ge2\land p\text{ halts within }w\text{ steps}\bigr),\\
V_p(s_1,w)&\iff w=1\ \lor\
\bigl(w\ge2\land p\text{ halts within }w\text{ steps}\bigr).
\end{aligned}
\]

Both checkers halt because their simulations are bounded by `w`. Each original has an immediate native proof: `0` or `1`. Every conclusion verdict agrees. The old mark supports a common proof exactly when `p` halts: any sufficiently large halting bound is then accepted for both; if `p` never halts, the accepted sets are the disjoint singletons `{0}` and `{1}`.

An exact total no-extension decision would therefore decide halting. Such a decider cannot exist: given a supposed halting decider, construct a program that loops precisely when the decider says it halts on its own code, and halts otherwise. Applying the decider to that program's own code gives a contradiction. ∎

The obstruction persists despite short proofs for every separate source. A bound on the first source-specific proof found is not a completeness bound for common evidence.

A sufficient extra resource for exact finite witness testing is a **source-independent computable normalizer** `N` taking values in an effectively listed finite set `E₀`, with a checked law

\[
V(x,q,e)\Longrightarrow V(x,q,N(e))
\]

for every legal `x`. Such a normalizer preserves fibre intersections, so enumerating `E₀` is complete for common-witness testing. Merely knowing that an unknown image is finite would not give an effective search bound. One also needs a decision procedure for validity across the source fibre. Effective quantified-theory solving with witness extraction is another possible resource. Neither resource follows merely from a finite native state set or finite request-generation height.

The positive construction below therefore makes a narrower, explicit promise: it derives a sufficient interface in an effectively compositional proof theory. It recognizes no-new-mark cases justified by the available old evidence and constructors. It does not claim a total decision of (2) for every opaque checker.

## 4. The additional structural resource

The following contract is stated before a repair type or implementation is selected.

### 4.1 Native proof constructors

The proof kernel supplies typed constructors. A constructor has a request operation

\[
\omega(p;q_1,\ldots,q_t)=q
\]

and an operation on native evidence

\[
\widehat\omega(p;e_1,\ldots,e_t).
\]

The public parameter `p` may include a rational scalar or a vertex identity. The required soundness law is

\[
\bigwedge_i V(x,q_i,e_i)
\Longrightarrow
V\bigl(x,\omega(p;q_1,\ldots,q_t),
\widehat\omega(p;e_1,\ldots,e_t)\bigr).
\tag{3}
\]

The evidence operation uses only its arguments and public parameters. It cannot read hidden original edges, coefficients, or slopes. Operations may be partially typed: composing endpoint claims requires equality of the intermediate vertex identities.

These constructors define permitted ways of building reasons. They do not specify which composite reason to expose. Their soundness is a substantive native resource, not something extracted from an arbitrary Boolean checker. The source-specific path lists, coefficient-transfer table, continuity scale, and graphical layout remain withheld.

### 4.2 Effective constructor closure

For hypothetical evidenced requests `G`, let `Cl(G)` be the requests constructible using those hypothetical proofs, evidence already available in the old marks, and the native constructors. An effective native service supplies:

1. A closure calculation on **requests and hypothetical slots**.
2. Either an uncovered legal request `q∉Cl(G)`, with a certificate, or a coverage certificate for all legal requests.
3. A procedure decomposing each covered request into a typed constructor term whose leaves are existing or hypothetical evidence slots.
4. A finite bound `r` on strict increases of constructor closure, justified by a rank or another well-founded measure.

The service does not receive the source-specific proof values. Its output therefore cannot already supply original-edge traces, original-row coefficients, or a slope bound. It manipulates claims and possible compositions of their proofs.

The service is an identified specialist resource. In the applications it consists respectively of reachability on hypothetical endpoint requests, exact linear span of request vectors, and a positive scaling action. Their work is accounted for. The generic loop is not claimed to discover these native algebraic laws from a truth table.

The input does **not** designate which requests need additional native proofs or provide a translation using a preselected repair. The service and loop derive those obligations and the resulting decoder. An old request-space encoding can itself give canonical candidate generators: the matrix example's old reduced rowspace is recorded by basis vectors. There is no claim to discover that mathematical basis from no data. The design step determines which requests still lack available evidence, infers their source-indexed obligations, obtains their original-premise lifts, and generates readback. Supplying those lifts and a repair-specific decoder in advance would move that work into the input; the construction does not do so.

### 4.3 Native extraction and old evidence

An ordinary native prover obtains a checked proof of any selected legal request from the actual premises. This may be the full-proof baseline mentioned in the question. It is not assumed free. For total construction in the admitted scope, its termination on selected requests must be justified.

The old marks may already supply proof values. Their source-free construction must be warranted by the old reading. A bare true verdict is not silently treated as a native proof. When the full original premises are already visible, their native premise witnesses are old evidence, and the procedure can recognize that their constructor closure suffices without adding any evidence slots.

## 5. The design algorithm

Begin with the evidence already supported by the old marks. Compute its constructor closure. If all permitted requests are covered, generate the reader and add no evidence fields.

Otherwise the closure service returns an uncovered request `g`. The kernel infers the obligation

\[
\operatorname{Evidence}_x(g)
=\{e:V(x,g,e)\}.
\]

Create one slot of that type, obtain a native proof from the original premises, and check it. Add the slot's **request**, not its native value, to the closure calculation. Repeat until coverage is certified.

The displayed selection trace records:

- the requests already constructible;
- the selected uncovered request;
- its resource-relative non-generation certificate;
- its inferred native evidence type;
- the checked native value subsequently used to fill it.

An uncovered request is not a false native claim. It says that the currently available reader constructors do not produce its proof. The distinction is essential.

### Theorem 3 — termination, inferred interface, and fresh use

Under the contract in §4, the construction introduces at most `r` new slots, where `r` bounds the number of strict closure increases. If an integer rank instead has an absolute upper bound `R` and initial value `ρ₀`, the sharper bound is `R−ρ₀`. Its output has the inferred dependent record type

\[
\operatorname{Repair}_x
=\prod_{g\in G}\operatorname{Evidence}_x(g),
\tag{4}
\]

and a reader that produces accepted native evidence for every permitted fresh request.

**Proof.** Each returned gap is outside the current closure. Adding it strictly increases closure, so the stated bound permits at most `r` additions. With an integer rank bounded by `R`, each addition increases rank by at least one, giving the sharper bound. Each added value is checked to satisfy its inferred obligation. At coverage, let `d_G(q)` be the computed typed constructor term for a fresh request `q`. Substitute the stored proofs and old evidence for its leaves. Induct on the term. Leaves are valid by their checks; each constructor preserves validity by (3). The final evidence is therefore accepted for `q`. ∎

The new assertion type is the record of demanded native proof obligations. The new inferential action is evaluation of the generated constructor term. A graph-specific path picture or a matrix-specific interpretation is not needed for the theorem or the reader. The artifact uses one renderer for typed slots, primitive applications, arguments, and native values.

### Theorem 4 — finite reduction of the exact criterion

Suppose a discovered generator family `G` and its source-independent decoder cover every legal request for an old mark `m`. Then old-mark-only native evidence exists for every request exactly when

\[
\forall g\in G,
\qquad
\bigcap_{x\in X_m}W_x(g)\ne\varnothing.
\tag{5}
\]

**Proof.** Necessity follows by asking any proposed reader to answer each generator request. For sufficiency choose common evidence for the finitely many generators and substitute it into `d_G(q)`. Constructor soundness holds for each compatible original separately, so the same output is accepted by all of them. ∎

An effective selector across old marks still requires effective uniform selection of those common generator proofs. Theorem 2 prevents pretending that finite generation alone provides it.

### Equality and ambiguity

Two constructor terms may denote the same request but produce different accepted proofs. The construction needs proof acceptance, not literal equality of proof syntax. It does not identify two original edge records, two row identities, or two different proofs merely because their conclusions agree.

If each native request has exactly one accepted normalized proof, then the missing operation is forced: it is the inverse of the map that forgets a native proof and retains its conclusion. Forest paths and nonsingular square matrices have this property. Querying each generator recovers every stored generator value, so every complete evidence reader must be able to produce them. The encoding and the generator order are still choices.

For nonunique proofs, the artifact chooses deterministic native label and pivot orders and an explicit order of candidate positive radii. These choices resolve implementation ambiguity; they are not claims of intrinsic optimality. The construction does not claim the fewest bits or the fewest possible marks among all conceivable proof interfaces.

## 6. Application I: original-edge reasons

### 6.1 Native proof policy and old marks

The native source is a finite forest on named vertices with individually identified edge records. The old marks give the exact labelled degrees and path partition. The public premise-index context lists edge IDs without their endpoints; both control trees use the same neutral IDs `edge1`, `edge2`, `edge3`. This context does not disclose their incidence. Degree and partition marks already determine the outcomes and degree readings after every sequence of distinct edge insertions under the disclosed control's operation convention, with failure absorbing: an edge within a partition class fails; otherwise it merges two classes and increments its endpoint degrees. The new edge `14` is absent from both control sources.

A request `(u,v)` asks for the simple original-edge path between vertices in one old partition class. For a fresh distinct edge joining `u` and `v`, that path together with the new edge proves the cycle. The requested evidence is the ordered list of original edge references with orientations and its vertex trace. The native checker verifies original membership, incidence, endpoints, and absence of repeated vertices.

The two sources in the control are

\[
T_1=\{12,23,34\},\qquad
T_2=\{13,23,24\}.
\]

Both have degree vector `(1,2,2,1)` and one path class. Every insertion closes a cycle, so all future insertion verdicts agree. For request `(1,4)`, however, their unique evidence is respectively

\[
1-2-3-4
\quad\text{and}\quad
1-3-2-4.
\]

Their accepted evidence sets are disjoint. Theorem 1 proves failure even after exact predictive refinement. It does not infer failure merely from different chosen proof algorithms: the native simple path is unique in each tree.

### 6.2 The interface is generated from claim operations

The primitive proof constructors are identity, reversal, and composition. Their request operations are

\[
(u,u),\qquad
(u,v)\mapsto(v,u),\qquad
((u,v),(v,w))\mapsto(u,w).
\]

Closure of hypothetical request pairs is reachability in the graph formed by those pairs. This is a graph of **hypothetical claims**, not the original source graph. A gap is a legal pair whose endpoints are in different current generated classes. Its separating partition is a checkable non-generation certificate. Adding the pair merges two generated classes.

For `n` vertices in `c` old path classes, at most `n−c` additions are possible. A fixed label order selects the first uncovered pair. With no old path evidence, this discovers root-to-vertex request generators; those generators were not supplied as the repair.

Only after a request has been selected does the native prover read original edges and fill its proof slot. A fresh endpoint request is decomposed into hypothetical request edges and then evaluated on their original-edge proofs.

### 6.3 Why composition returns the required simple path

Reverse an original path by reversing its edge list and all orientations. Compose by concatenating evidence lists and canceling adjacent references to the same edge in opposite directions. Vertex traces are updated from the already validated argument traces; this operation does not look up hidden original edges.

Each cancellation preserves endpoints and removes a traversal immediately followed by its reverse. The final walk is reduced. A reduced walk in a forest cannot repeat a vertex: a shortest repeated-vertex segment would otherwise be a cycle, or a two-step immediate reversal. Thus the result is a simple path. Two distinct simple paths between the same endpoints would form a cycle, so the result is the unique original path.

This proof supplies exactly the readback required by the native policy. It does not identify composition of endpoint claims with equality of arbitrary edge-reference lists.

### 6.4 No-new and changed-source cases

Identity-only requests need no new marks: the empty path is a source-independent nullary proof. If original edge premises are already visible, their single-edge proofs generate all permitted path requests, so the compiler adds no new evidence fields. It still computes a reader term from those existing values.

Changing `T₁` to `T₂` preserves every old degree and partition mark but invalidates the old native proof slots. The path claim remains true; recompilation supplies different original-edge evidence. Deleting an edge that disconnects the requested endpoints instead gives a genuine false request, certified by a vertex cut with no original crossing edge.

General cyclic graphs are outside this forest policy. Adjacent inverse cancellation alone does not make every walk simple there. Admitting them requires a checked loop-erasure rule or a changed native acceptance condition, not silent reuse of the old proof. The executable forest adapter requires at least one named vertex; its scope is arbitrary finite nonempty labelled forests.

## 7. Application II: quantitative cancellation of original equations

### 7.1 Native semantics already decides every verdict

The source is a rational matrix `A` with `m` individually named rows and `d` columns. Its original premises are the equations

\[
Az=0.
\]

The old marks give the exact reduced rowspace, the dimension, and the original row-index type. Thus the reader already knows whether any rational request `b` belongs to the rowspace, including after adjoining further premise rows. The missing native reason is a vector of coefficients on the original row identities:

\[
\lambda A=b.
\tag{6}
\]

Equation (6) proves the universal implication `Az=0 ⇒ bz=0` by the displayed linear combination. Its checker uses exact rational arithmetic, not a sampled assignment to `z`.

The source-index type is explicitly public. A zero proof must not learn a hidden number or ordering of rows during reading.

### 7.2 Loss despite the exact rowspace

For

\[
A=\begin{pmatrix}1&1\\1&-1\end{pmatrix},
\qquad
A'=\begin{pmatrix}1&-1\\1&1\end{pmatrix},
\]

both old rowspaces are `Q²`, with the same two original row identities. For the fresh request `b=(3,5)`, the unique coefficient evidence is respectively

\[
\lambda=(4,-1),\qquad\lambda'=(-1,4).
\]

Indeed, `4(1,1)−(1,−1)=(3,5)`, whereas the swapped source requires the coefficients attached to the swapped row identities. The same accepted-evidence obstruction therefore applies to a universal equation consequence, not just an existential path.

More generally, `A` and `2A` have identical rowspaces. A coefficient vector simultaneously proving a nonzero `b` for both would satisfy `λA=b` and `2λA=b`, forcing `b=0`, a contradiction. Thus a rowspace-only fibre closed under source scaling has no uniform nonzero coefficient proof.

### 7.3 The same design kernel discovers the requested basis proofs

The native constructors are zero, addition, and rational scaling. On requests they generate linear span; on evidence they apply the same operations to original-row coefficient vectors. Their soundness follows directly from distributivity in (6).

The closure service sees only the old rowspace and the currently selected request vectors. Exact elimination returns either coverage or a request outside their span. A rank increase, or a linear functional annihilating the old request generators but not the selected request, certifies the gap. Each addition raises rank, so at most `rank(A)` new slots are needed.

This selects the request basis whose proofs are still needed. The old rowspace encoding provides canonical candidate vectors, but not their original-row proofs or a request-to-proof translation. Previously visible evidence can make some or all candidates unnecessary. The native prover fills each selected request `g_i` with coefficients `λ_i` satisfying `λ_i A=g_i`.

Collecting the inferred slots gives matrices `B` and `Λ` with

\[
\Lambda A=B.
\tag{7}
\]

The name “coefficient-transfer matrix” describes the resulting product of evidence slots. It is not the type selected in advance by the design kernel.

For a fresh request, the claim-only decoder calculates `b=μB`. The generic reader evaluates its add/scale term and produces

\[
\lambda=\mu\Lambda,
\qquad
\lambda A=\mu(\Lambda A)=\mu B=b.
\tag{8}
\]

For the first source above, the discovered coordinate requests have lifts `(1/2,1/2)` and `(1/2,−1/2)`. On request `(3,5)`, generic substitution produces `(4,−1)`. The result is an original-row certificate, not an “entailed” label.

### 7.4 No-new and changed-premise cases

The zero request has the source-independent zero coefficient vector. If all original rows and their identities are already visible, their premise proofs are old evidence; their constructor closure already equals the rowspace, and no new fields are added.

Scaling the original rows invalidates old stored lifts while preserving all rowspace verdicts. Recompilation changes the coefficients. If the source instead becomes rows `(1,1)` and `(2,2)`, request `(1,0)` is genuinely false: `z=(1,−1)` satisfies both original equations but not the requested equation. The implementation returns and checks such nullspace counterexamples. It does not call a failed old coefficient table a refutation of a still-true implication.

This application ranges over arbitrary finite matrix sizes and exact rational coefficients. When the rank is positive, its legal requests form an infinite rational vector space; rank zero has only the zero request. Neither native sources nor queries are enumerated as a finite table.

## 8. Application III: a generated action for every fresh tolerance

### 8.1 The native proof demand

Let `f_a(x)=ax` with `a>0`. The old mark states the linear family, value zero at zero, and continuity. Every continuity verdict at every point agrees for all such slopes. The mathematical argument permits positive real parameters. The executable accepts positive rational slopes and tolerances, represented exactly, and its evidence establishes the displayed assertion for **all real** inputs `x`.

A fresh request is `ε>0`. Native evidence is `δ>0` establishing

\[
\forall x\in\mathbb R,
\quad |x|<\delta\Longrightarrow|ax|<\varepsilon.
\tag{9}
\]

**Lemma 5.** For positive `a,δ,ε`, (9) is equivalent to

\[
a\delta\le\varepsilon.
\tag{10}
\]

**Proof.** If (10) holds, `|ax|=a|x|<aδ≤ε`. Conversely, if `aδ>ε`, then

\[
x=\frac{\varepsilon/a+\delta}{2}
\]

satisfies `0<x<δ` but `ax>ε`. ∎

Equality in (10) is valid because the premise of (9) uses a strict ball. The checker certifies the universal real assertion through this proved equivalence; it does not test finitely many real inputs.

### 8.2 The precise missing role is a bound, not exact identity

For a source fibre of slopes `S⊆(0,∞)`, a common native radius for every positive tolerance exists exactly when `S` is bounded above.

If `M≥a` for all `a∈S`, use `δ=ε/M`. If `S` is unbounded, any proposed `δ>0` for request `ε=1` is defeated by some `a>1/δ`.

Every finite collection of slopes has a common radius. The entire unbounded fibre does not. Consequently pairwise comparisons or any finite collection of compatible examples cannot establish adequacy here.

No finite set of possible **complete mark values** can give an all-slope evidence interface: finitely many bounded fibres have bounded union, whereas the positive slopes are unbounded. A finite glyph alphabet with unbounded-length strings is not excluded; it can encode infinitely many different bounds. This is an information obstruction even though all verdicts agree.

The role of the needed information follows from the native evidence condition: it must restrict the compatible slopes to a bounded set. It need not identify the exact slope.

### 8.3 The same compiler generates the reader

The native constructor scales a request by `t>0` and its evidence by the same factor:

\[
\varepsilon\mapsto t\varepsilon,
\qquad
\delta\mapsto t\delta.
\]

Its soundness is `a(tδ)=t(aδ)≤tε`. An empty set of positive seed requests generates none; one positive request generates all others. Constructor closure therefore has height one. The service returns the scalar unit request `1` when no positive evidence is available.

The kernel infers a slot for evidence at request `1`. Native proof search supplies `δ₁>0` with `aδ₁≤1`. The derived reader action is

\[
\varepsilon\longmapsto\varepsilon\delta_1.
\tag{11}
\]

This is a function producing native evidence for a new tolerance. The term is generated by the same request-closure and evidence-substitution algorithm used for graph composition and linear cancellation.

The implementation searches the candidate bounds `1,2,4,8,…` until it finds `M≥a`, then fills the unit slot with `δ₁=1/M`. Thus the actual mark can forget source identity: slopes `3` and `7/2` both give `M=4`. The number of comparisons is charged. For rational input slopes, the search terminates because repeated doubling exceeds any fixed positive rational.

Equivalently, the displayed radius supplies the bound `M=1/δ₁`. The construction did not receive “draw a modulus” or a bound-valued replacement language. It received the native proof condition, arithmetic constructors, and a proof-search resource, and derived the unit obligation and the reusable action (11).

If a visible bound `M≥a` was already part of the old reading, the unit witness `1/M` is derivable from it. The compiler adds no new field. The new function can be read using existing information.

### 8.4 Changed sources and changed uses

An interface produced for slope `2` may fail if reused at slope `100`, although both native continuity claims remain true. The checker rejects the stale radius and recompilation supplies a smaller one. This pair alone does not have disjoint witness sets: a sufficiently small radius works for both. The impossibility in §8.2 concerns the whole unbounded old fibre.

Changing the native function law to `f(x)=x²` invalidates the old scaling constructor. At request `1`, radius `1` is valid. Scaling both by `4` would give request `4`, radius `4`; the input `x=3` then refutes the claimed implication. The function remains continuous, but the old proof rule is unsound for the changed subject. Quadratic homogeneity scales radii by `sqrt(t)`, not by `t`. This is a scope failure of the old kernel, not a false continuity verdict. The supplied linear-policy interface cannot certify the changed rule.

## 9. Why this is more than the available baselines

The three pinned repository documents were read at commit `e466b5a`.

| Available baseline | What it already supplies | What is added here |
|---|---|---|
| Exact selection identities | All future observable distinctions, typed operation tables, distinguishing uses, and finite section constructions. | The target is source-indexed native evidence; exact predictions can still have empty evidence intersections. The general no-extension obstruction and the nonunique-repair example prevent simply reusing a coarsest quotient. |
| Auxiliary assertions in a chosen grammar | Complete equations within the specified feature grammar, preservation certificates, and fresh-use readback. | The compiler does not select among equation or predicate templates. It discovers a constructor-generating request interface and infers the obligations needed to lift it into evidence. |
| Compatible native witnesses under supplied interpretations | Actual graph witnesses, conic evaluation identities, regular-path proof transport, and their native readback. | Those native solvers may fill slots. The missing slot requests, dependent record type, query decomposition, and generic reader are generated rather than supplied as a walk-pattern or observation-identity interpretation. |

The design loop does not get a prechosen root-path table, request basis with native coefficients, continuity scale, or family-specific diagram. Its native closure backends see only old claim data and hypothetical evidence slots. The old linear rowspace includes canonical candidate vectors; it does not include their native coefficient lifts. Native extraction occurs after the gap and its type are recorded. Metamorphic checks compare sources with identical old readings: their selected requests and decompositions agree even when their native evidence values differ.

This is also why a bare common-witness theorem would not have been enough: it says whether a selected use is possible but does not generate a reusable family of requested proof obligations and its reader action. The closure construction supplies those additional steps under the stated structural resource.

### Comparison with a full native proof

A full native prover is explicitly a resource in this construction. It can also be called separately for each query, and an unrestricted symbolic system can reproduce the entire interface. No superiority over arbitrary native reasoning is claimed.

The additional output is a finite, checked family of evidence values and an operation that answers arbitrarily many fresh requests without consulting the hidden original. The source-free reader emits original-edge references, original-row coefficients, or a radius; it does not merely display a complete earlier proof or declare success.

A reader who already sees the full input may construct the same evidence directly. The no-new cases expose that comparison. A predicate or abstract-domain library that only provides truth values remains insufficient on the separating cases. A library that already provides the same evidence constructors and source-specific lifts can tie the construction. Its information and extraction work must be included in the comparison.

Proof relevance, source provenance, and uniformization have established technical precedents [4–6]. The result here is a particular evidence-interface criterion and a checked construction with explicit native resources; it is not a claim to have originated those subjects.

## 10. Cost, display, and checking

### 10.1 General accounting

Let `k` be the number of generated slots. The cost is the sum of:

1. Obtaining and validating the old claim data.
2. Every native closure/coverage calculation and certificate check.
3. Every native proof extraction for a selected request.
4. Checking and storing its complete native evidence.
5. Producing the type description, selection trace, and constructor display.
6. Decomposing a fresh request, evaluating its constructor term, and emitting the resulting native evidence.
7. Any independent audit of that result against the original premises.

Finite generation bounds `k`, not the runtime of an arbitrary prover. A timeout or budget stop is not a native counterexample. Source-independent reading and source-dependent auditing are separate costs.

If a value or expanded trace has `L` printed records, printing it costs at least `L` output operations. Sharing a proof subterm by reference does not license claiming that an expanded native edge list was produced in constant time. Exact rational arithmetic costs depend on numerator and denominator lengths as well as the counted field operations.

### 10.2 Native costs in the supplied policies

For a forest with `n` vertices and `e` edges, at most `n−c` new request slots are added. Each native path search costs `O(n+e)` graph operations. If stored path lengths sum to `L`, storing and displaying them costs `O(L)`. The selected root paths can have `L=Θ(n²)` on an `n`-vertex path source, although the original has only `n−1` edges. No compression claim follows from this construction. Each closure calculation uses the current hypothetical-request graph, not the original graph. Checking coverage requires comparing its partition with the old legal-query partition.

A fresh path uses the generated request decomposition and the stored edge lists. The executable rebuilds claim closure and the decomposition from public marks for each query. Charge that work and the lengths processed by reversal, concatenation, and cancellation. The complete displayed evaluation trace may repeat intermediate lists and can be larger than the final path. For a left-associated composition of `ℓ` visible single-edge premises, the expanded trace can store `Θ(ℓ²)` edge references. The implementation does not assert a constant-time human path-reading advantage.

For an `m×d` rational matrix of rank `r`, at most `r` new slots are added, each storing `m` source-row coefficients. Original elimination and request-span elimination are charged separately. An achievable implementation computes original row reduction with its transformation matrix once, then forms the selected lifts from it. A fresh result requires its request coordinates and the combination in (8), at most `O(rm)` scalar products/additions once those coordinates are known. The supplied implementation also records and checks elimination and decomposition work; it does not hide those operations in a unit-cost oracle.

For positive linear continuity, one new scalar slot suffices. Dyadic native search makes `1+max(0,ceil(log₂ a))` bound comparisons for rational `a>0`. Fresh reading uses one positive division to obtain a request ratio if needed and one multiplication of the stored radius. An independent audit additionally checks `aδ≤ε` and uses the proof of Lemma 5 to discharge the real quantifier.

These are computational and output-size statements. The executable's counters measure named operations, not total machine instructions, wall time, or rational bit complexity. No experiment on human readers was conducted, and no reading-speed claim is made.

### 10.3 Generic visual semantics

Every generated slot displays its request, inferred evidence type, original identities or exact scalar values, and validation result. Every operation node names a primitive constructor and its argument nodes. Following the displayed term means applying that native constructor to the already displayed evidence values. A native evidence value is shown separately from the verdict that its check succeeded.

The same renderer displays all three policies. Native type names and primitive labels come from the supplied proof semantics; they are not claimed to be discovered from an opaque checker. The generated dependent product, selection trace, and reader composition are the output of design work. This is the exact division between given and derived structure.

## 11. Scope and completion status

The structural condition can be checked or justified through a kernel soundness proof, a coverage certificate, and a strict rank increase at every selected gap. It is not the condition “belongs to one of the examples.” Other native proof systems satisfying the same contract admit the same construction.

An arbitrary effective operation set need not supply an effective finite generating presentation. Arbitrary decidable proof acceptance does not supply sound evidence-composition rules, a uniform proof selector, or a terminating native prover. Theorem 2 explains why these omissions cannot be repaired by a total universal design algorithm.

The finite-height compiler may add more information than an unrestricted optimal reader needs. Its no-new result is certified relative to the stated existing evidence and constructors. A globally exact no-new test requires the stronger uniform-lift resource of Theorem 4. No semantic impossibility is inferred merely from a constructor gap.

| Requirement in request 02 | Settled by |
|---|---|
| Criterion before selecting a missing assertion type | Evidence adequacy, Theorem 1, with explicit reader access. |
| General limitation with indistinguishable sources | Two-source halting reduction; tree and linear witness conflicts; unbounded-slope fibre. |
| Information needed to obtain a construction | Native proof constructors, effective request closure/coverage, finite generation bound, and checked native extraction. |
| Design rather than supplied native interpretation | Generator discovery, inferred dependent slots, generated decomposition, and one generic evidence evaluator/renderer. |
| Transfer between reasoning kinds | Relational edge composition, universal linear consequence by cancellation, and epsilon–delta evidence production. |
| No-new-assertion cases | Identity and zero rules, fully visible native premises, and an already visible uniform bound. |
| Fresh use producing accepted native evidence | Source-free exported reader plus independent native audit. |
| Premise/use changes and genuine counterexamples | Stale source proofs, disconnected endpoints, a nullspace counterexample, and failure of linear scaling after a quadratic change. |
| Baseline and resource comparison | §§9–10; no claimed human speed improvement. |

## 12. Files and reproduction

The complete artifact is supplied with this report:

- `q164_evidence.py`: generic interface discovery, native policies, source-free reading, independent verification, CLI, and self-tests.
- `q164_evidence_lab.html`: self-contained interactive construction and proof reader, using exact rational arithmetic and one generic display.
- Example specifications, generated interfaces, fresh query files, and verification reports are included in the complete archive.

The native operations and closure solvers are complete implementations. No unfinished proof holes are returned: inferred slots are filled and checked before an interface is reported complete. The code distinguishes an invalid stored proof, an uncovered constructor request, an out-of-scope use, and a checked native refutation.

The all-fresh-request guarantee is Theorem 3 and the coverage proofs, rather than a claim inferred from finite samples. The supplied exact tests reproduce the examples and check the independent implementations; their recorded counts and invocation instructions are in `README.md` and the verification reports.

The final Python run checked 12 compiled interfaces, 116 fresh requests, 12 detached readers, and 10 invalid native-label inputs. A separate validation program used three additional sources: a seven-vertex forest with two path classes, a four-row rational system with redundant premises, and slope `17/3`. It checked eight native outputs directly, denied native producer/checker callbacks during their construction, and checked two genuine native refutations. Each additional source was also compiled and read in separate processes after its source and full interface files had been deleted; the subsequently supplied native premises accepted the resulting evidence.

The HTML implementation passed 54 core checks and a 312-assertion Node runner covering 22 UI-event cases, 11 malformed-input cases, and all 12 Python public-reader fixtures. The 11 positive fixtures produced exactly matching native values; the remaining fixture was the deliberate rank-loss refutation. Thirty callback checks confirmed that closure and decomposition receive request descriptors without native evidence values. These are script and DOM-event checks, not a claim of browser-layout verification or a study of readers.

## References

[1] *What identity does a selection need to keep?* Pinned repository documentation, commit `e466b5a`. [selection_identities](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/selection_identities/README.md).

[2] *Discover an assertion that can be used again.* Same commit. [auxiliary_assertions](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/auxiliary_assertions/README.md).

[3] *Derive a graphical argument for a family.* Same commit. [representative_arguments](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/e466b5a/tools/engines/representative_arguments/README.md).

[4] František Farka, Ekaterina Komendantskaya, Kevin Hammond. *Proof-relevant Horn Clauses for Dependent Type Inference and Term Synthesis* (2018). [Primary preprint](https://arxiv.org/abs/1804.11250). The work constructs answer substitutions together with proof terms from proof-relevant resolution; it is cited for proof-producing type/term inference, not automatic visual design.

[5] Todd J. Green, Grigoris Karvounarakis, Val Tannen. *Provenance Semirings* (PODS 2007). [Primary paper](https://www.cs.ucdavis.edu/~green/papers/pods07.pdf). It studies how derivational source information composes and factors through provenance semantics; it does not select the evidence interfaces claimed here.

[6] Emmanuel Filiot, Ismaël Jecker, Christof Löding, Sarah Winter. *On Equivalence and Uniformisation Problems for Finite Transducers* (ICALP 2016). [Primary publication](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.ICALP.2016.125). It separates relational specifications from implementable uniform choices in stated transducer classes. The elementary impossibility in §3 is proved independently.
