# Q164 — Resolution: derive assertions from distinguishable continuations

## Result and scope

The design step is **close the current observations under precomposition with native operations**. A failed reading identifies two native states that the marks identify but a continuation distinguishes. Pulling the final observation backward through that continuation gives a new assertion. Repeating this step produces the least refinement that supports exact prediction after every permitted continuation.

This resolves the requested endpoint on explicit finite families. It also gives a separately proved extension to forests with arbitrarily many interior vertices. The construction derives a connectivity relation for forests and an ordered sequence for FIFO queues. Neither relation is supplied to the synthesis algorithm as a replacement domain. The same algorithm, given different removal semantics, derives no sequence distinction at all.

The contribution here is a complete construction, proof, native interpretation, and inspectable artifact. The underlying refinement principle belongs to established work on semantic completion and abstraction refinement; no novelty or advantage over unrestricted predicate synthesis is claimed.

| Requirement | Resolution |
|---|---|
| Every old assertion still permits a misleading continuation | The observation-fibre obstruction in §2 applies to the entire Boolean old language. |
| Determine what assertion operation to add | Add native preimage `[a]P`; compute its least finite observational closure, §3. |
| Same design step on different losses | Forest incidence is recovered as path connectivity, §5; queue multiplicities are refined to sequence order, §6. |
| Withhold the repairs in the controls | Neither connectivity nor prefix order is an input assertion template. The controls are not used as discovery evidence. |
| Prove the new assertion from the premises | Native source membership, checked quotient transitions, and the structural proofs in §§4–6. |
| Reuse after construction | The HTML accepts a new source and a new continuation after its finite model has been compiled. |
| Change a premise or operation | Changed source, idempotent insertion, and unordered removal, §7. |
| Compare with menus, synthesis, and native proof | Exact scope and costs in §§8–9. |
| Transfer limits and choice between extensions | Observation-only obstruction, finite resource bound, bounded horizon, and infinite-family limits in §§2, 8, 10. |

There is no remaining conjecture needed for this result. Its completeness is relative to the stated native states, operation alphabet, observations, and finite enumeration resource. It does not assert that an unrestricted infinite subject always has a computable finite assertion language.

## 1. Input contract: what is supplied and what is withheld

### 1.1 General finite input

The designer receives:

\[
\mathcal N=(S,A,(T_a)_{a\in A},h,P,G).
\]

Here:

- `S` is a nonempty finite set of native states, with an enumerator and an exact decoder to the original data.
- `A` is a finite set of native action labels. Its order is only an implementation convention.
- Each `T_a : S → S` is a total deterministic native operation.
- `h : S → O` is the reading of the old marks. Only its finite image matters.
- `P ⊆ S` is the set permitted by the original premises. A fully specified source has `P = {s}`.
- `G ⊆ S` is the target and is readable from `h`: `G = h⁻¹(V)` for some set `V` of observation values.

For an action word `w = a₁…aₜ`, define

\[
T_\epsilon=\mathrm{id},\qquad
T_{a_1\cdots a_t}=T_{a_t}\circ\cdots\circ T_{a_1}.
\]

The claim family is

\[
\forall s\in P,\quad T_w(s)\in G.
\tag{1}
\]

The reader may choose `w` after the assertion language is constructed. Failure is an explicit absorbing native result in both examples. It denotes a violated claim, not a secretly forbidden action. A safe verdict applies to the stated continuation; arbitrary insertions or removals are not promised to succeed.

The old assertion language is deliberately generous:

\[
L_0=\{h^{-1}(U):U\subseteq h(S)\}.
\tag{2}
\]

Thus it already permits every Boolean assertion about the old observations, not merely conjunctions of a few selected predicates.

The available mathematical resources are finite enumeration, equality, tuples, Boolean operations, function composition, native action execution, and equality of finite truth tables. The designer may compute on the exact native premises. The old graphical reader receives only the old observation when making an inference *from those marks*. A direct proof that reads the discarded native data is a separate, legitimate baseline.

### 1.2 Information not supplied to synthesis

The input does not specify:

- a connectivity predicate or a partition assertion type;
- a prefix predicate or an ordered queue assertion type;
- a menu choosing between those types;
- their update rules or their graphical encodings;
- a decisive lemma for the selected source.

Native graphs do supply vertex identities, edge endpoints, and cycle semantics. Native queues do supply ordered words and head-removal semantics. Those distinctions already exist in the subject. The construction determines which of them must survive in the assertion language; it does not invent information absent from the premises.

The implementations separate the native adapters from `derive`. The latter receives only state indices, action indices, observations, and transitions. It has no branch selecting graph, queue, connectivity, parity, or order analysis.

### 1.3 Inspection cost

Let `N = |S|`, `m = |A|`, `C_T` be the cost of evaluating one native transition, and `C_h` the cost of evaluating one native observation. Obtaining the explicit tables costs

\[
C_{\rm enumerate}+NmC_T+NC_h.
\tag{3}
\]

This resource is charged, not treated as a free solver oracle. For graphs, the adapter executes a direct cycle test; for queues, it executes the specified removal operation. Further costs appear in §8.

## 2. The exact obstruction in the old reading

For premises `P`, define their old observational saturation

\[
H_0(P)=h^{-1}(h(P)).
\tag{4}
\]

**Lemma 1 — strongest collective old assertion.** The intersection of every assertion in `L₀` true of every state in `P` is exactly `H₀(P)`.

**Proof.** Every such assertion is `h⁻¹(U)` with `h(P) ⊆ U`, so it includes `h⁻¹(h(P))`. Conversely, `h⁻¹(h(P))` itself belongs to `L₀` and is true of all of `P`. ∎

**Corollary 1 — failed inference.** Suppose (1) is true, but there is a state `z ∈ H₀(P)` for which `T_w(z) ∉ G`. Then no sound inference using only all true old assertions can establish (1) under the old reading.

**Proof.** `z` satisfies their entire conjunction and refutes the proposed conclusion. This is a countermodel to the inference from old marks. It is not a counterexample to the original premises unless `z ∈ P`. ∎

For a singleton source, the exact best old answer to a reader-chosen continuation is obtained from

\[
\{h(T_w(t)):h(t)=h(s)\}.
\tag{5}
\]

The artifact computes this set. It does not compare against a weaker, repeatedly overapproximated abstract execution. If every value in (5) is safe, the old reading proves safety; if every value is failed, it proves failure; otherwise the old reading cannot decide.

There is also a sharp information-access obstruction. If the designer receives only `h(s)`, then two sources `s,t` with the same observation but different answers after `w` present identical inputs to the designer. No deterministic answer based only on that input can be correct for both. The attainable construction therefore uses the explicitly supplied exact native source and native semantics.

For an invariant interpretation, let `R` be all states reachable from given initial states under the specified action alphabet. If `z ∈ h⁻¹(h(R))` has a continuation to failure, no old-definable inductive safe set can include `R`: it would include `z`, and inductivity would include its failed endpoint. This is the same obstruction, not a separate assumption about the examples below.

## 3. One construction of the new assertion language

### 3.1 The new operation

Adjoin the assertion-forming operation

\[
[a]Q=T_a^{-1}(Q),\qquad
s\models[a]Q\iff T_a(s)\models Q.
\tag{6}
\]

Its iterates are `[w]Q = T_w⁻¹(Q)`. A complete algebraic grammar is

\[
\varphi ::= \operatorname{Obs}(U)
\mid \neg\varphi
\mid (\varphi\land\varphi)
\mid [a]\varphi,
\]

with `⟦Obs(U)⟧ = h⁻¹(U)` and the ordinary Boolean interpretations.

This chooses the endpoint explicitly allowed by the request: a **new operation for forming assertions**. It does not claim to synthesize an unrestricted mathematical ontology. Native contexts determine the resulting predicates, and the proofs below identify the native relations they express.

A witnessed disagreement gives a concrete first assertion. If `h(s)=h(t)` but `h(T_w(s))≠h(T_w(t))`, then

\[
[w]\operatorname{Obs}(\{h(T_w(s))\})
\tag{7}
\]

distinguishes them. No search over names of assertion languages is involved.

### 3.2 Finite construction

Define equivalence relations

\[
sE_dt
\iff
\forall w\in A^*,\ |w|\le d:
h(T_w(s))=h(T_w(t)).
\tag{8}
\]

They can be calculated without enumerating all action words:

\[
E_0=\ker h,
\qquad
E_{d+1}=E_0\cap
\bigcap_{a\in A}(T_a\times T_a)^{-1}(E_d).
\tag{9}
\]

Operationally, replace the class label of state `s` by the tuple

\[
\left(h(s),\bigl([T_a(s)]_{E_d}\bigr)_{a\in A}\right),
\tag{10}
\]

and assign equal labels to equal tuples. Stop at the first unchanged partition. Denote it by `E*` and write `q(s)=[s]_{E*}`.

**Theorem 2 — completion, exactness, and necessity.**

1. If `p=|h(S)|`, there are at most `N−p` proper refinements.
2. The final equivalence satisfies
   \[
   sE^*t\iff\forall w\in A^*:h(T_w(s))=h(T_w(t)).
   \tag{11}
   \]
3. Each action has a well-defined quotient update
   \[
   \delta_a(q(s))=q(T_a(s)).
   \tag{12}
   \]
4. Every generated assertion is a union of `E*` classes, and every union of those classes is definable by the generated grammar.
5. Every distinct pair of quotient classes has a distinguishing continuation of length at most `N−p`.
6. Any deterministic compositional reading preserving the old observations must distinguish every pair distinguished by `q`.

**Proof.**

Equation (8) at depth zero is `ker h`. A word of positive length has a first action followed by a shorter word, which proves recurrence (9) by induction on depth. The partitions refine successively. Each proper refinement increases the number of nonempty classes, from `p` to at most `N`, proving item 1.

At stability, equal classes have equal old observations and equal successor classes for every action. Induction on word length gives the forward implication of (11). The reverse implication follows from (8). This also proves that (12) is well-defined and exact under arbitrary action composition.

Every generated formula is constant on `E*` classes: use induction on its grammar, with (12) for the preimage case. For the converse, choose one native representative `r_c` per class. For every other class `d`, choose a word `w_cd` distinguishing `r_c` and `r_d`. Then class `c` is exactly the truth set of

\[
\theta_c(s)=
\bigwedge_{d\ne c}
\left[h(T_{w_{cd}}(s))=h(T_{w_{cd}}(r_c))\right].
\tag{13}
\]

Each conjunct is an instance of (7). Stability makes its truth constant on each final class; the conjunct indexed by `d` excludes class `d`. Finite disjunction defines any union. If there is only one class, the empty conjunction is true.

If `r` is the number of proper refinement rounds, then the final equivalence is `E_r`. Hence distinct final classes differ on a test of length at most `r≤N−p`, proving item 5.

Finally let another reading `f:S→D` have updates `u_a:D→D` and a decoder `v:D→O` satisfying `f∘T_a=u_a∘f` and `h=v∘f`. Equality `f(s)=f(t)` propagates through every action word and then through `v`, so (11) implies `sE*t`. Thus `f` refines `q`. ∎

The theorem gives a unique coarsest semantic reading up to a bijection of class labels. It does not select a uniquely best layout, color scheme, or reading for a single fixed proof.

The selection is also invariant under renaming native states and actions. If bijections commute with the native transitions and preserve observations up to renaming, they carry every `E_d` class to the corresponding renamed class. This follows directly from (8), by replacing each action word by its renamed word. The procedure therefore cannot depend on a state or action being named “graph,” “parity,” or “order.”

### 3.3 Proving a submitted claim

Translate premises to the finite set of marks

\[
Q_P=\{q(s):s\in P\}.
\]

For each mark, follow `δ_w`; decode the final old observation. Equation (12) proves that (1) holds exactly when all these decoded outcomes satisfy the target. If a failed outcome is found, its recorded native representative from `P` and the submitted action word give an actual refutation. The construction never repairs a false native claim by changing its assertion language.

For a safe transition system, the invariant corollary is also exact: if native reachability gives a safe set `R`, then `q⁻¹(q(R))` is safe and inductive. Stability proves inductivity; preservation of `h` proves safety. Native reachability and its cost are additional work, not implicit in the quotient construction.

## 4. What the marks mean and how their use is checked

The generic output is a finite directed graph of assertion marks. Its semantics is:

- A node labelled `c` asserts `θ_c(s)`, equivalently `q(s)=c`.
- An arrow `c —a→ d` asserts `∀s∈q⁻¹(c), T_a(s)∈q⁻¹(d)`.
- Each node displays its common old observation.
- A separator between two nodes displays an actual native action word and the two different resulting observations.

The class number is only an abbreviation for (13). Its meaning is inspectable through native state membership and its continuation tests. Colors have no inferential role.

The Python reference certificate records the native state decoder, action labels, class membership, quotient transition table, old observations, and pairwise distinguishing words. Its checker verifies:

1. Every native state has exactly one listed class.
2. Every state's old observation equals the displayed class observation.
3. Every native transition agrees with its displayed quotient arrow.
4. Every claimed separator actually produces different native observations.

Items 1–3 prove all-word soundness by induction, without testing infinitely many words. Item 4 proves that the reading has not split semantically indistinguishable classes. The additional finite word tests in the report are executable regression evidence, not a substitute for this proof.

The HTML certificate instead exports the complete native model, the generated partition, and its transition table. Its checker verifies items 1–3; the interface constructs shortest separators on demand. Its minimality follows from the refinement proof, not from a nonexistent exported list of all pairwise witnesses. Both formats make the exact future-reading rule checkable.

The source edge list or queue word remains available beside the marks. Equal graph marks need not mean equal edge sets. No inverse reconstruction of erased graph edges is claimed. Every vertex identity used by a relation entry is an original vertex label; every recovered queue symbol is associated with its original input position.

The HTML computes the graph relation from the *derived quotient's response to an action*. It recovers queue order by repeatedly finding the unique successful take action in that quotient. It does not feed either interpretation into the generic refinement routine.

The general design resources are labelled tables, nodes, arrows, and native action parameters. The algorithm constructs the semantic assertions and update table. The output proofs justify the two native decodings and their renderers; no claim is made that the algorithm invents English concept names or arbitrary graphic layouts. The generic assertion graph already supports every certified use without either specialized decoding.

## 5. Family A: forests, where degrees erase path incidence

### 5.1 Native input

Fix `k≥1` distinctly labelled vertices `1,…,k`. Safe native states are undirected forests on these vertices. A safe forest has no loop and no parallel edges. There is also an absorbing `FAIL` state.

For every unordered pair `u≠v`, the action `add(u,v)` appends a **new edge record** with those endpoints. The operation returns the updated forest if it is acyclic, and `FAIL` otherwise. Two records with equal endpoints form a two-edge cycle. This is not idempotent set insertion. Section 7 changes that premise explicitly.

The starting marks show the exact labelled degree vector and the current safe/failure flag:

\[
h(F)=(\mathrm{safe},\deg_F(1),\ldots,\deg_F(k)),
\qquad h(\mathrm{FAIL})=\mathrm{failed}.
\tag{14}
\]

After failure the specified reading retains only failure. The fixed vertex count and the current edge count are already determined on safe states, the latter by half the sum of degrees. The permitted claim is that a proposed finite insertion sequence leaves the graph acyclic.

The native adapter enumerates forest edge sets and applies a cycle test to every proposed insertion. It does not supply a connectivity assertion to `derive`.

### 5.2 Failure of every old assertion

Take the actual source and misleading alternative

\[
F=\{13,24\},\qquad H=\{12,34\}.
\]

Both are forests and have labelled degree vector `(1,1,1,1)`. For `P={F}`, the state `H` satisfies every old assertion true of the premise. Yet

\[
\operatorname{add}_{12}(F)=\{13,24,12\}
\]

is a tree, whereas `add₁₂(H)` has two distinct records with endpoints `1,2` and fails. Lemma 1 proves collective old-language inadequacy. The alternative `H` is not the actual source in this proof.

Even arbitrary arithmetic predicates, residues, signs, and order comparisons of the degree values do not help: their truth depends only on the same vector. The fixed total order of vertex labels is also identical for the two sources.

### 5.3 What the common construction derives

Let `Acyclic` denote the current target. For `u≠v`, form the generated test

\[
R_F(u,v)=\neg[\operatorname{add}_{uv}]\operatorname{Acyclic}(F),
\qquad R_F(u,u)=\mathrm{true}.
\tag{15}
\]

**Lemma 3 — native interpretation of the generated test.** For a forest `F`, `R_F(u,v)` holds exactly when a path in `F` joins `u` to `v`.

**Proof.** If such a path exists, its edges together with the new edge form a cycle. If the original path is one edge, the cycle uses the two distinct parallel edge records. Conversely, a cycle after insertion must use the new edge because the original graph was acyclic. Removing the new edge from that cycle leaves an original path from `u` to `v`. ∎

Path connectivity is therefore the *output interpretation* of the new test, not an input assertion template. It is reflexive, symmetric, and transitive: use the empty path, path reversal, and concatenation followed by removal of repeated vertices. Let `π_F` be its partition of the original vertex labels.

**Theorem 4 — exact forest reading.** The least complete refinement of (14) is

\[
F\longmapsto(\deg_F,\pi_F),
\tag{16}
\]

plus the failure mark.

**Proof.** If two forests have equal degree vectors and equal partitions, an insertion within one class fails for both. An insertion between two different classes succeeds for both, increments exactly the same two degrees, and merges exactly those two classes. Hence (16) has deterministic native updates and preserves (14).

Different degree vectors are already distinguished by (14). Different partitions disagree about whether some distinct pair belongs to one class; (15) distinguishes that pair by one action. The necessity part of Theorem 2 now proves exactness and minimality. ∎

For the acyclicity target alone, the least reading is just `π_F` plus failure. It has exactly `B_k+1` values, where `B_k` is the number of partitions of the `k` labels: each partition is realized by choosing a tree on each class, and any two partitions are separated by a pair test. **This is not the class count for the degree-preserving reading.**

### 5.4 The new diagram and a fresh use

A matrix entry `(u,v)` marked `1` means `R_F(u,v)`; a displayed partition class asserts that its labels are joined pairwise by paths in the source. Such a class does not assert that all pairs are adjacent.

For `F={13,24}`, the new marks are

\[
\pi_F=\{\{1,3\},\{2,4\}\}.
\]

The reader's insertion `12` joins two different classes. It is licensed, merges them, and yields degree vector `(2,2,1,1)` and one class `{1,2,3,4}`. If the reader next chooses `34`, its endpoints now belong to one class. The new edge produces the concrete cycle with path `3–1–2–4` and the closing edge `4–3`. This is a genuine refutation of the longer continuation from the actual source.

The original edge records justify the initial partition. A general source certificate may list, for each class, a spanning tree using original edge identities and check that every original edge has endpoints in that class. The spanning paths prove the asserted positive relations; absence of cross-class edges proves the negative relations. Alternatively the native cycle probes in (15) and the finite certificate suffice.

### 5.5 An unbounded-source transfer proved separately

Now allow any finite forest with `k` named boundary vertices and arbitrarily many interior vertices. Each action on boundary labels `u≠v` allocates a fresh interior vertex `x` and inserts edges `u–x` and `x–v`. Fresh names follow a fixed allocation rule; their spelling has no role in the target reading.

The same proof as Lemma 3 shows that the addition is safe exactly when the boundary vertices were in different path classes. A safe addition merges those classes. Trees with no boundary vertex cannot affect any permitted action. Thus the target-only interface still has exactly `B_k+1` values, despite unbounded native source size and unbounded continuation length.

This is a theorem from the native path argument, not an extrapolation from small enumerations. Unbounded degree and vertex-count annotations would make the observation set infinite; the finite count refers only to the acyclicity interface. Allowing actions to name arbitrary interior vertices changes the contract and requires a richer reading.

## 6. Family B: queues, where counts erase sequence

### 6.1 Native input and collective failure

Fix a nonempty finite alphabet `Σ`, of cardinality `c`, and a length bound `n≥0`. Native safe states are words in `Σ^{≤n}`, together with an absorbing failure state. The operation `take(a)` removes the first symbol when it equals `a`, and otherwise fails. Taking from the empty word fails.

The old marks show the exact histogram and the current safe/failure flag:

\[
h(x)=(\mathrm{safe},(|x|_a)_{a\in\Sigma}).
\tag{17}
\]

They therefore already determine the total length and every Boolean relation among the counts. The source word is supplied by the native premises; a proposed word of requests is the continuation.

The sources `ab` and `ba` have the same old marks, but `take(a)` succeeds only on `ab`. Hence, for actual premise `ab`, the alternative `ba` refutes the old graphical inference while satisfying all its true assertions.

The stronger example `aba` versus `aab` has both the same histogram and the same first symbol. After the requests `a,b`, the first leaves `a`, whereas the second fails on request `b`. Merely adding a one-step head test is insufficient for reusable prediction.

### 6.2 What the same operation derives

For a request word `v`, define the generated assertion

\[
P_v(x)=[\operatorname{take}(v)]\operatorname{Safe}(x).
\tag{18}
\]

**Lemma 5 — native interpretation.** `P_v(x)` holds exactly when `v` is a prefix of `x`.

**Proof.** The empty request succeeds on every safe word. For a nonempty request `av`, success requires the source's first symbol to be `a`, after which the claim reduces to `v` and the source tail. Induction proves the equivalence, including failure when the request outlasts the source. ∎

**Theorem 6 — exact queue reading.** The least all-continuation reading distinguishes every different word and failure. Its number of values is

\[
1+\sum_{i=0}^{n}c^i.
\tag{19}
\]

**Proof.** If two words first differ at position `j`, request the first word's prefix through position `j`. It succeeds on that word and fails on the other. If one word is a strict prefix of the other, request that prefix and the next symbol of the longer word. It succeeds only on the longer word. Thus no two different words have the same target outcomes under all continuations. Conversely, the literal word has the required head/tail updates and predicts all old histograms. Failure is distinguished by the current target. ∎

Consequently the new sequence is forced by future-use requirements. The constructor was not told to fit parameters to a sequence domain.

A reader can recover it directly from the generated quotient. The current old histogram tells whether the word is empty. At a nonempty safe mark exactly one `take(a)` arrow leads to a safe mark. Record that `a`, follow the arrow, and repeat. Lemma 5 proves that the recovered symbols are exactly the original ordered word. The number of successful steps is its original length.

### 6.3 New marks and a fresh use

The displayed sequence lists each recovered symbol with its original input index and a head marker. An arrow from position `i` to `i+1` means immediate succession in the native queue, not adjacency of vertices or equality of identities.

For source `abba`, the reader can enter the fresh requests `ab`. Compare the first request with the first recovered symbol, advance the head, then do the same for the second request. The remaining queue is `ba`, and the inferred remaining histogram is `(1,1)`. Changing the request to `aa` fails at the second action. Changing the source from `aba` to `aab` while retaining requests `ab` likewise gives a real failed run despite identical old marks.

The old histogram reading for `abba` has six possible words. Exactly two accept requests `ab`; four fail. The new reading selects the actual ordered word and gives one exact answer. The executable report computes this entire old fibre.

### 6.4 Bounded future use is a genuine design choice

If only continuations of length at most `d` are promised, the least reading is `E_d` from (8), rather than necessarily `E*`.

For queues it is precisely the histogram together with the first `min(d,|x|)` symbols. Equal such data give the same success/failure and residual counts after every request of length at most `d`. Conversely, a first differing symbol within those positions gives a distinguishing request by Lemma 5.

After one action, an `E_d` mark guarantees only an `E_{d−1}` result. It is not generally a stable same-horizon interface. This is the price of choosing the weaker promise. For binary words of length `n≥2`, the pair `a^{n−2}ab` and `a^{n−2}ba` requires a test of length `n−1`; the old histogram determines the final symbol once the first `n−1` are known. Forests, in contrast, reach their stable reading after at most one refinement round.

## 7. Changed premises and changed operations

These cases distinguish a real counterexample from a language that has become inadequate.

### 7.1 Change the actual source: a genuine refutation

Replace forest source `{13,24}` by `{12,34}`, leaving the old degree marks and proposed insertion `12` unchanged. The new partition changes. The insertion now fails in the actual source, so a stronger assertion cannot prove the old claim.

Similarly, replace queue source `aba` by `aab` while keeping requests `ab`. The histogram and first symbol remain unchanged, but the actual execution fails. The artifact reports the first failed step rather than calling it a spurious counterexample.

### 7.2 Change insertion semantics: the former extension is insufficient

Change `add(u,v)` to **idempotent simple-edge insertion**. If the edge already exists, the operation does nothing. In a forest,

\[
[\operatorname{add}_{uv}]\operatorname{Acyclic}
\iff
\neg R_F(u,v)\ \lor\ \{u,v\}\in E(F).
\tag{20}
\]

The old interpretation (15) no longer recovers all connected pairs.

Consider

\[
F_1=\{12,23,34\},\qquad
F_2=\{13,23,24\}.
\]

Both have degree vector `(1,2,2,1)` and a single path class. Idempotent insertion `12` is safe for `F₁`, since the edge is already present, but creates a cycle in `F₂`, using the original path `1–3–2`. Therefore `(degree, partition)` is no longer a complete reading. The same generic construction, given the changed transition table, separates these states. On the four-vertex finite model it derives 39 classes, compared with 33 for distinct-edge insertion. That numeric fact is checked, not extrapolated to all vertex counts.

This is a limit of a previously successful assertion language under a changed operation. It is separate from the source refutations in §7.1.

### 7.3 Change removal semantics: no order extension is needed

Change `take(a)` to remove the first matching `a` anywhere in the word, failing only when none exists. The particular choice of matching position affects the remaining native order but not any future histogram or success result under these operations.

The old histogram updates by decrementing its `a` entry, or fails when that entry is zero. Thus it is already stable. Formula (9) makes no proper refinement. For the binary length-four universe, the procedure retains 16 classes, instead of the 32 required by FIFO semantics.

Identical action labels and identical old marks therefore lead to different assertion extensions because their native meanings differ. The procedure does not always add order, parity, or every available distinction.

## 8. Costs and the actual gain

### 8.1 Generic construction and checking

Let `Q` be the number of derived classes. After the native tables have been obtained:

- The supplied Python refinement uses expected hashing time `O((m+1)N²)`. A deterministic implementation using sorted signatures has bound `O((m+1)N² log N)` under the same finite-word cost model.
- The implementation derives shortest separators by one reverse breadth-first search on unordered pairs of quotient classes. There are fewer than `Q²/2` pairs and at most `m` outgoing action edges per pair, giving `O((m+1)Q²)` search work and storage.
- It stores expanded separator words. Their total size is at most `O(Q²N)` action labels; this expansion is separately charged. Parent pointers could retain the same proof with less duplication.
- Checking native provenance, observations, and every quotient arrow takes `O(N(m+1))` table checks. Checking all expanded separators takes `O(Q²N)` further table steps.
- A submitted continuation of length `t` takes exactly `t` quotient transitions plus observation decoding. It requires no fresh predicate synthesis.

These are word-operation bounds: indices need `O(log N)` bits. Original native observations must first be computed and compared; that cost is not erased by assigning them numeric indices.

The finite graph adapter enumerates all edge subsets of size at most `k−1`, then retains those passing its native cycle test. With `M=binomial(k,2)`, it examines

\[
\sum_{j=0}^{\min(k-1,M)}\binom Mj
\]

candidates, each test taking `O(k+j)` with adjacency lists. It then evaluates every native-state/action pair. The queue universe has the size (19); the provided Python adapter stores literal tuples, so copying and histogram computation also incur costs proportional to their lengths. The finite constructor is not claimed to be an efficient algorithm on succinctly specified large subjects.

### 8.2 Native structural implementations after the theorem

For a forest with `v` vertices and `e` edges, one traversal computes its path partition in `O(v+e)` operations. Alternatively, the direct generic one-step probes (15) take `binomial(k,2)` cycle tests, or `O(k²(v+e))` work. The difference is charged to native translation and optimization; the faster traversal is not something the finite generic code is claimed to discover automatically.

A boundary partition can be displayed using one class label per boundary vertex, `O(k log k)` bits, or as a full Boolean relation matrix using `k²` entries. A reader compares two indexed class labels in `O(1)` word operations to decide one insertion. With a simple label array, a successful merge relabels at most `k` entries, so a continuation of length `t` costs `O(kt)` updates after the partition has been established. The source edge list remains available for recovering original paths and edge identities.

For a queue of length `n`, reading its native sequence and creating a sequence display takes `O(n)` symbols. Recovering it through all quotient action probes takes `O(cn)` transitions. Once displayed, a request sequence of length `t` takes `O(t)` symbol comparisons and head advances, with early termination on failure.

### 8.3 Expressive gain and necessary information

The old reading fails by nonexpressibility, not by a proposed finite inspection budget. Unlimited calculation on the old degree vector or histogram does not separate the exhibited equal observations. No cost lower bound is needed to establish that failure.

For reusable target prediction, Theorem 2 gives a separate information lower bound. Any graph reader covering all boundary partitions needs at least `B_k+1` different meanings, including failure. Any bounded queue reader needs at least the number in (19). A fixed-width binary encoding of these `Q` meanings therefore needs at least `ceil(log₂ Q)` bits. This counts distinguishable meanings, not how many pixels make a good drawing.

For arbitrary black-box transition tables, promising correct one-step answers on every safe source also requires inspecting every relevant safe-state/action entry in the worst case. If one entry is unread, two tables can agree on everything inspected while sending that pair respectively to a safe state and to failure. This is an information lower bound in that oracle model. It is not a lower bound for a fixed initial source with unreachable transitions, nor for structured graphs whose semantics permit a mathematical shortcut.

The gain over the old marks is the ability to decide fresh continuations from certified new marks. A native proof or symbolic method may equal or beat construction cost. No uniform speedup is asserted.

## 9. Comparison with the requested baselines

### Supplied menus of abstract domains or lemmas

A menu whose predicates are all functions of the old observations still fails by Lemma 1, even if the menu includes every arithmetic relation among those observed numbers. The forest pair makes this failure explicit. The constructor instead adds tests using native operations, which need not factor through the old observation.

A menu already supplying graph connectivity and exact queue order can solve these examples. A menu supplying arbitrary native truth tables or the operator (6) can reproduce the whole construction. There is no separation from every conceivable menu: one may include the exact answer. What is derived here is the specific finite congruence, witnessed by continuations, without selecting a named domain or fitting its parameters.

Under idempotent insertion the demanded relation changes; under unordered removal no extra relation is demanded. Those controls test semantic selection rather than a fixed recommendation.

### Counterexample-guided refinement and predicate/invariant synthesis

The construction is compatible with CEGAR. A refinement engine can choose the distinguishing continuation (7), compute its preimage, and continue until stable. Interpolation or weakest-precondition methods can generate the same predicates. They need not be confined to a fixed menu.

Giacobazzi, Ranzato, and Scozzari construct complete abstract-domain extensions under stated semantic hypotheses [1]. Ranzato and Tapparo give minimal refinements preserving an inductively generated language [2]. Clarke and colleagues refine abstractions in response to spurious counterexamples [3]. McMillan derives refinement assertions from refuted paths and discusses strongest postconditions and weakest preconditions as limiting interpolants [4]. The construction here is a finite specialization of these ideas, with its own explicit proof and native visual contract.

For a particular claim, demand-driven refinement may need fewer tests than full completion. Full completion deliberately pays for every future continuation in the specified action alphabet. Predicate abstraction supplied only with the old predicates cannot add missing distinctions without another refinement resource; this narrower input contract should not be confused with unrestricted predicate discovery.

### Direct native proof

For one graph insertion, a direct path search proves the result in `O(v+e)` operations. For queue requests, direct head comparisons take `O(t)` steps. These can be cheaper than compiling the entire finite universe. The native partition or sequence proof may also give exactly the same reusable summary.

The artifact's extra deliverable is a visible inference interface with certified denotation, native identities, updated marks, and a precise reading cost. A symbolic method producing those same outputs ties this result; it is not excluded by terminology.

## 10. Assumptions, limits, and the diagnostic controls

### Limits of transfer

The finite theorem requires complete enumeration and total deterministic operations. Partial operations can be made total only after explicitly specifying what undefined execution means. Nondeterministic systems need a chosen may/must interpretation; the theorem does not silently substitute one.

The native decoders and primitive cycle/removal meanings are the trusted input. The certificate checker verifies the derived language relative to them. It does not prove that an unrelated implementation of a queue or allocator has those semantics.

Allowing unbounded FIFO words gives infinitely many different future behaviours by Theorem 6's separation proof. The same contextual definition still makes mathematical sense, but no fixed finite set of marks can cover them exactly. An unbounded ordered-word assertion type works, at unbounded storage cost. The graph boundary result in §5.5 has a finite target interface for a separately proved reason.

Deletion, rewiring, naming new boundary vertices, or observations beyond the stated old measurements may require more distinctions. In particular, deleting a specified edge cannot in general be updated from only degrees and a path partition: the paths that witness the relation may use different edge records. No such deletion rule is licensed here.

The all-continuation semantic quotient is canonical relative to the contract, but its graphical rendering is not. For a single fixed continuation, the yes/no predicate for that continuation can be smaller. The finite-horizon choice in §6.4 states exactly what reduced future use permits.

### Status of the two supplied controls

For the polynomial control, substitution into a valid polynomial equation gives a univariate polynomial vanishing at all nonnegative integers, hence the zero polynomial. Thus every such equation holds on the entire real parabola. At `(-1/2,3/4)`, the update gives `(1/2,−1/4)`, so even the collective polynomial equations together with the current target do not establish one-step preservation. The additional invariant `x≥0 ∧ y≥0` is true initially and is preserved because `x+1≥0` and `y+2x≥0`.

For the half-space control, each affine half-space including reachable integers `4` and `6` also includes their midpoint `5`. The full old half-space information and current avoidance of `7` therefore admit `5`, whose next state under `+2` is `7`. Evenness is initially true and preserved by `+2`; permitting `+1` gives an actual path to `7`.

Those statements verify the controls but do not count as discovery evidence: the request already discloses their repairs. Nor is the finite algorithm claimed to synthesize sign or residue invariants for those unbounded ambient state sets. The independent forest and queue constructions supply the required evidence instead.

## 11. Reproducible artifact and recorded verification

Files:

- `q164_lab.html`: self-contained interactive inspector; no network access or external libraries are required. Open it in a browser, build a finite model, then choose a source and continuation. It displays the strongest old answer, the derived reading, the exact quotient walk, and native provenance. Its generated relation and sequence are independently recoverable from action responses. Export saves the current certificate.
- `q164_check.py`: complete Python standard-library implementation, native adapters, CLI, certificate export, and verifier.
- `q164_lab_check.cjs`: complete Node standard-library runner for the HTML algorithm and certificate round trips. It tests executable behavior without claiming visual browser inspection.
- `q164_ui_check.cjs`: complete DOM-event simulation for the default graph and three queue boundary/failure cases.
- `q164_check_report.json`: reproducible test results.
- `graph_certificate.json` and `queue_certificate.json`: example native meanings, quotient arrows, and separating continuations.

From the extracted directory, run:

```bash
python3 q164_check.py selftest --json q164_check_report.json
python3 q164_check.py graph --vertices 4 --edges 1-3,2-4 --continue 1-2 --certificate graph_certificate.json
python3 q164_check.py queue --alphabet ab --bound 4 --word abba --continue ab --certificate queue_certificate.json
node q164_lab_check.cjs
node q164_ui_check.cjs
```

The CLI also accepts longer continuations, empty queues, and changed initial edge lists. For a refutation, try graph continuation `1-2,3-4` from the same graph, or queue continuation `aa` from `abba`. The finite theorem covers every parameter size for which the enumerator finishes; the browser interface deliberately limits its controls to small universes.

The recorded verifier passed 104,830 exhaustive native-state/short-continuation checks, in addition to checking all quotient arrows, all recorded pair separators, and the independent native characterizations. This is finite executable evidence; the all-length guarantee is Theorem 2.

| Native model | Native states | Old meanings | Derived meanings | Proper refinement rounds |
|---|---:|---:|---:|---:|
| Four vertices; target only | 39 | 2 | 16 | 1 |
| Four vertices; exact labelled degrees | 39 | 31 | 33 | 1 |
| Five vertices; target only | 292 | 2 | 53 | 1 |
| Five vertices; exact labelled degrees | 292 | 137 | 172 | 1 |
| Binary FIFO; length at most four | 32 | 16 | 32 | 3 |
| Binary unordered removal; length at most four | 32 | 16 | 16 | 0 |
| Four vertices; idempotent insertion; labelled degrees | 39 | 31 | 39 | 1 |

The self-test covers forests on one through five vertices, one-, two-, and three-symbol queue cases, zero length, failure states, repeated-edge cycles, the changed semantics, and disjoint display tags for failure versus a legitimate word `FAIL`. An additional CLI check, `python3 q164_check.py queue --alphabet FAIL --bound 4 --word FAIL --continue F`, verifies 342 states and correctly leaves `AIL`. Native failures are exported as a distinct tagged value so that the word `FAIL` cannot be mistaken for failure.

The independent HTML algorithm passed checks on 16 models, 1,017 states, and 5,080 state/action transitions. Its native semantics and generated equivalences were compared with the Python implementation on those same models, and all 16 exported certificates passed JSON round trips. The DOM simulation passed 39 assertions on four cases. No real-browser rendering or screenshot inspection is claimed.

## References

[1] Roberto Giacobazzi, Francesco Ranzato, Francesca Scozzari. *Making Abstract Interpretations Complete*. Journal of the ACM 47(2), 2000, 361–416. [Author-hosted paper](https://www.sci.unich.it/~scozzari/paper/JACM00.pdf).

[2] Francesco Ranzato, Francesco Tapparo. *Generalizing the Paige–Tarjan Algorithm by Abstract Interpretation*. [arXiv:cs/0612120](https://arxiv.org/abs/cs/0612120).

[3] Edmund M. Clarke, Orna Grumberg, Somesh Jha, Yuan Lu, Helmut Veith. *Counterexample-guided Abstraction Refinement*. [Carnegie Mellon institutional record and paper](https://kilthub.cmu.edu/articles/journal_contribution/Counterexample-guided_Abstraction_Refinement/6604547).

[4] Kenneth L. McMillan. *Lazy Abstraction with Interpolants*. CAV 2006. [Author-hosted paper](https://mcmil.net/pubs/CAV06.pdf).
