# Q100 — Proofs, corrected universal claims, and exact audit semantics

This document proves the mathematical claims implemented by `q100.candidate/1` and distinguishes them from the stronger universal assertions that Q100's wording cannot support. `SCHEMA.md` specifies the executable language. The proofs below are the evidence for the new claims; the pinned sources identify the prior project's definitions and results.

The presentation-relative interpretation of law absorption follows the project's [conceptual framework][F] and [Q56][Q56]. The distinction between semantic warrant and manipulative eliminability follows [Q58][Q58]. Typed multi-view repair and request-stabilizer questions are the setting of [Q73][Q73]. The normalized midpoint family, exact noise thresholds, and nonmonotone snapping are also recorded in [Q75][Q75]. The finite-pipeline and unrestricted-undecidability distinction is consistent with [Q87][Q87]. The necessary elementary results are proved here.

## Obligation status

| Requested obligation | Status | Exact result |
| --- | --- | --- |
| Strict hierarchy of access interfaces | Proved under explicit access semantics | Coarse E1 summaries, complete/resettable experiment access, minimal strict witnesses and one combined strict model; individual candidates may collapse levels, §§2–3 |
| Mathematical information unavailable from any static figure | Refuted; corrected | Separation relative to the fixed observation/interface; finite static compilation theorem, §6 |
| E1 exposes every invariant | Refuted; corrected | Complete state invariants and observation-factorable invariants computed separately, §4 |
| Path effects, latches, and multi-view response | Proved with typed semantics | Exact traces, finite base-return effects, noninjectivity, and controlled coupled commands, §§2–5, 10 |
| Universal absorption/conditioning conflict | Refuted; corrected | Exact monotonicity conditions; normalized sharp midpoint and dimension penalties, §§7–8 |
| Quotienting necessarily destroys discrimination or repair | Refuted; corrected | Necessary and sufficient kernel conditions, with minimal counterexamples, §§9–10 |
| Defect iff dominated; incomparable iff unavoidable trade-off | Refuted; corrected | Exact product order, separating examples, and a global feasible-class frontier theorem, §§8, 11 |
| Complete auditor for arbitrary executable/continuous candidates | Refuted; corrected | Halting impossibility; complete exact audit for every valid finite declaration, §12 |
| A/L/E/U and table-freedom verdict | Proved for the declared language | Exact priority partition of finite declared pipelines; explicit intensional limits, §12 |
| Independent certificate validation | Proved at the semantic level | Exact recomputation checks every field; finite witnesses and minima are complete, §12; executable replay is recorded separately |

No row is left as an unproved universal conjecture. “Corrected” means the original assertion is either refuted by an explicit counterexample or narrowed to explicit hypotheses under which a theorem is proved.

## 1. What can be proved, and what cannot

The requested separations and audit verdicts have the following exact scope. The counterexamples rule out stronger readings; they do not replace the requested model-separation proofs.

1. The four access regimes form a hierarchy of **interfaces**, with non-strict refinement on every candidate and strict witnesses in the class of candidates. An individual candidate may collapse levels: for a one-state candidate all four algebras coincide. This is a boundary case, not an obstruction to the requested strict model separations.
2. A fixed snapshot `O(x)` is a restricted static interface. A statement about information unavailable from **any** static figure is false for finite systems: a labelled transition graph with the initial state marked statically specifies every interactive experiment.
3. If “memoryless endpoint access” permits the reader to select any finite action word and inspect its endpoint, it has the same state-distinguishing power as full deterministic finite trace access. A strict middle separation therefore requires an explicit restriction. Here E1 deliberately retains only the initial observation and the **unlabelled set** of reachable observations. It forgets the association between a gesture word and its result.
4. Hysteresis cannot in general be an action of a pseudogroup on the stated current-input space. Pseudogroup arrows are partial bijections. A latch is noninjective and requires augmented memory and a transition system or transformation monoid.
5. Observation-limited readers do not recover every state invariant. Their observable invariants are restricted by the observation map.
6. Absorption has no unconditional monotonic relation to conditioning. Observation scaling alone destroys any unnormalized numerical trade-off. Restricting a legal set with its metric fixed can improve minimum task separation while decreasing ambient legal-ball drag radius.
7. Quotienting does not intrinsically prevent task discrimination or commuting repair. Exact kernel conditions decide both.
8. A candidate with a defect need not be dominated. A dominated candidate need not be mathematically unsound. Pairwise incomparability is not a proof of global Pareto optimality or an unavoidable trade-off.
9. A total complete auditor for arbitrary computable infinite-state candidates is impossible. The executable completeness claim is for `q100.candidate/1`, an explicit finite rational language. The same algorithm applies to every valid input in that language without domain-name dispatch.
10. Finite transition edge cuts are not continuous singularity strata. The finite auditor must label them as discrete changes; a continuous dimension claim needs additional hypotheses and a separate theorem.

## 2. Operational model and observation interfaces

Let `M` be a finite rational state set obtained from a Cartesian rational grid by a declared ambient Boolean expression. Let `C` be the subset satisfying the legal-state expression. Expressions, arithmetic, comparisons, and state maps have the exact semantics fixed by the schema. Quantification in the executable audit ranges over these finite sets, not over unlisted real points.

Let `A` be the finite alphabet of ordinary gestures. Each gesture has a guard and a declared next-state expression. A false guard produces visible status `refused`; a proposed result outside `C` produces visible status `error`; each leaves the state unchanged. A legal proposed result produces status `ok` and moves to that result. Thus use total transitions `δ_a : C → C` with a separate visible status `σ_a : C → {ok,refused,error}`. Let `B` be the finite alphabet of coupled edit commands, with declared lifts and repair. E3 has commands `A ∪ B`; E2 has only `A`.

The tuple requested by Q100 needs these edit/lift choices as explicit data. Projections and repair alone do not determine how an edit is lifted. Hysteretic state must also be part of `C`; it cannot be omitted and then recovered by calling the same input state history-dependent.

Let `O : C → Y` be the fixed observation map. Its value includes exactly the view coordinates and primitive outcomes granted to the reader. Internal state IDs, repair branch IDs, and certificate metadata are not observations unless the interface explicitly exposes them.

For a word `w = a1 ... ak`, define the trace

`tr_A(x,w) = (O(x), (σ_a1(x0),O(x1)), ..., (σ_ak(x{k-1}),O(xk)))`,

where `x0=x` and `xi=δ_ai(x{i-1})`. The initial observation is included in the mathematical trace. The report records it through its source state and observation map; each stored execution record then supplies `(status, observation)` for a command. State indices printed beside these records are verifier evidence and do not become reader observations. Let `Reach_A(x)` consist of all endpoints of finite words of successful ordinary commands, including the empty word. Because unsuccessful commands leave the state fixed, allowing unsuccessful commands would not change this endpoint set. They still matter to trace equivalence because their statuses are visible.

Define signatures and equivalences:

- `s0(x)=O(x)` and `x ~0 y` iff `s0(x)=s0(y)`.
- `s1(x)=(O(x), {O(z): z∈Reach_A(x)})` and `x ~1 y` iff these signatures agree.
- `x ~2 y` iff `tr_A(x,w)=tr_A(y,w)` for every finite word `w∈A*`.
- `x ~3 y` iff the analogous equality holds for every word over `(A∪B)*`.

The epistemic algebra at level `i` is

`E_i = {U ⊆ C : x ~i y ⇒ (x∈U ⇔ y∈U)}`.

Its members are exactly the Boolean state facts determined by the complete interface signature. This statement uses counterfactual experiment access; the reset qualification below separates it from a single destructive run. An arbitrary task `T:C→Z` is recoverable at level `i` iff `~i ⊆ ker(T)`. This follows because a factorization through the set of equivalence classes exists exactly when `T` is constant on each class.

### Theorem 2.1: hierarchy

For every candidate,

`~3 ⊆ ~2 ⊆ ~1 ⊆ ~0`,

hence

`E0 ⊆ E1 ⊆ E2 ⊆ E3`.

**Proof.** E3 permits every E2 word, so `~3⊆~2`. Suppose `x~2y`. Their initial outputs agree. If `z` is reachable from `x`, choose a word reaching it. Equality of traces for that same word supplies a reachable endpoint from `y` with the same output. Interchanging `x,y` proves equality of reachable output sets, hence `x~1y`. The initial output is part of `s1`, proving `~1⊆~0`. Refining an equivalence relation enlarges its algebra of unions of equivalence classes. ∎

This theorem permits equality at any or all inclusions. It is a theorem about explicitly restricted interfaces, not a claim that dragging creates mathematical information absent from the full state-transition specification.

### Theorem 2.2: exact finite trace computation

Start with the partition `P0=ker(O)`. Refine repeatedly by requiring, for every permitted command, equal visible statuses and successor states belonging to the same current block. The stable partition is trace equivalence.

**Proof.** By induction, the partition after `k` refinements identifies exactly the states with equal traces for every word of length at most `k`. The induction step compares the first command's visible status and output, then all suffixes of length at most `k`. A stable partition is closed under every transition, so induction on arbitrary word length establishes equality of every finite trace. A proper refinement increases the number of blocks. There are at most `|C|` blocks, so stabilization occurs after at most `|C|-|P0|` proper refinements. Retaining the command that separates each pair yields a finite distinguishing-word certificate. ∎

The same result applies to comparisons between candidates by taking their disjoint union after fixing a common command alphabet and output vocabulary.

### Pair-product algorithm used by the auditor

The executable algorithm uses breadth-first search on ordered state pairs rather than partition refinement. For a pair `(x,y)`, first compare the initial outputs. If they agree, explore `(x,y)`. For each command `a`, compare `σ_a(x),σ_a(y)` and `O(δ_a(x)),O(δ_a(y))`. A difference gives the current path word followed by `a`. Otherwise enqueue the successor pair unless already visited.

**Soundness.** Every reported word follows actual declared transitions, and its last comparison is a visible disagreement. The stored state executions independently verify that fact.

**Completeness.** If a distinguishing word exists, choose one of shortest length. Every proper prefix has equal statuses and outputs, so its pair of current states is a valid product-search vertex. Searching all those vertices therefore reaches a first disagreeing edge. Conversely, if the search exhausts its queue, the visited relation agrees on outputs and statuses and is closed under all commands. Induction on word length proves equality of every trace.

**Termination and bound.** With `n=|C|`, at most `n²` ordered pairs can be enqueued. A shortest path to a visited pair has no repeated pair and length at most `n²-1`; a disagreeing outgoing edge therefore yields a word of length at most `n²`. No truncation heuristic is required.

**Minimality.** Breadth-first search visits words by length; iterating commands in lexical order gives the lexicographically first shortest distinguishing word for a fixed source pair. The executable boundary report evaluates all eligible pairs and minimizes `(length, word, source_pair)`, also using the stated orientation and endpoint tie-breakers for E0/E1. Thus its certificate is globally minimal under that declared order, not merely minimal after an arbitrary source-pair selection.

### Theorem 2.3: endpoint programming collapses the middle hierarchy

Suppose an alternative E1 interface can choose every finite ordinary word `w` and observe the endpoint output and the visible statuses belonging to that experiment. Then its equivalence is exactly `~2`.

**Proof.** Every endpoint is part of its corresponding trace. Conversely, the output at each position of a trace is the endpoint output for the corresponding prefix, and each status is returned by that prefix experiment. Agreement on all prefix experiments therefore determines the full trace. ∎

If statuses are not available to endpoint queries, the same theorem holds for the output-only trace semantics. Status visibility must be aligned when comparing the two interfaces.

### Complete experiment access versus one destructive run

The schema defines response equivalence over every experiment starting from the same state. This is a precise pairwise indistinguishability relation. Interpreting every union of its classes as a learnable fact requires either reproducible/resettable experiments from that state or trusted access to the complete declared model and its response signature. It does not promise a single policy that identifies an unknown initial state without reset.

**Finite recovery theorem with reset.** Under resettable access, every union of E2 or E3 equivalence classes is decidable by finitely many experiments. For each inequivalent state pair, choose a distinguishing word; finitely many pairs give finitely many words. The vector of responses to all these reset experiments identifies exactly the equivalence class. Any union of classes is then a Boolean function of this vector. E1's full reachable-output summary likewise needs only words of length at most `n-1`, because every reachable state has a simple successful path of that length or less. These observations justify the stated epistemic algebras under complete experiment access.

**Reset-free counterexample.** Let `C={A,B,Z,S}` with `O(A)=O(B)=O(Z)=0` and `O(S)=1`. States `Z,S` are absorbing under both commands. Define successful commands

`a(A)=S, a(B)=Z`; `b(A)=Z, b(B)=S`.

The roots `A,B,Z` have pairwise distinct trace signatures: `a` distinguishes `A` from the other two, and `b` distinguishes `B` from `Z`. Nonetheless, no single-run adaptive policy can always decide the initial-state fact `{A,B}` versus `{Z}`. If its first command is `a`, initial `B` and `Z` both produce output `0` and become the identical state `Z`; no later command can separate them. If its first command is `b`, the same argument applies to initial `A` and `Z`. An empty experiment also cannot distinguish their equal initial outputs. Thus complete trace signatures and a reset-free decision policy are different resources. ∎

For reversible gestures with accessible inverses, an experiment can restore its initial state, so this particular obstruction disappears. For latches and repairing edits the reset assumption must be explicit. The auditor proves full response equivalence and supplies pairwise distinguishing words; it does not invent a reset command.

## 3. Exact strict witnesses

All following coordinates and observations are integers. Thus they admit rational-grid encodings. All ordinary actions in the first two examples are permutations, so these examples already lie within the reversible subclass.

### 3.1 E0 strictly below E1: three states, one gesture

Let `C={x,y,z}`, `O(x)=O(y)=0`, `O(z)=1`. Let `a` exchange `x,z` and fix `y`.

Then `x~0y`. The reachable output set from `x` is `{0,1}` and from `y` is `{0}`, so `x` and `y` are separated by E1. The exact witness is `x --a--> z`, while `y --a--> y`.

The cue `p(s)=[O(s)=0]` is initially true at `x` but false after that legal gesture. It is invariant on the orbit of `y`.

Three states are minimal under a fixed deterministic output map with total gestures: two states with the same initial output have no state with a different output, so their reachable output sets coincide. With only one state there is no pair to separate.

### 3.2 E1 strictly below E2: three states, one gesture

Let the state set and output map be the same, but let

`a(x)=y, a(y)=z, a(z)=x`.

Every state reaches every state, so

`s1(x)=s1(y)=(0,{0,1})`.

The word `a` gives traces `(0,0)` from `x` and `(0,1)` from `y`. Thus `x~1y` but `x` is not `~2`-equivalent to `y`.

Again three states are minimal under total deterministic output-only actions: with at most two states, two states with equal output yield constant output on every trace. This example separates the declared coarse endpoint-set interface from action-correlated traces. It must not be described as a separation from arbitrary programmed endpoint experiments.

For a witness requiring a longer recorded word, use disjoint cycles `(x0 x1)` and `(y0 y1 y2)` with outputs respectively `(0,1)` and `(0,1,0)`. The roots `x0,y0` have the same E1 signature; the output traces agree through length two but the word `a^3` gives outputs `1` and `0`. This five-state variant makes the need to retain a word/result correlation explicit.

### 3.3 E2 strictly below E3: a faithful changing view edit

Let

`C={(b,h): b,h∈{0,1}}`,

with ordinary gestures all equal to the identity. Let two visible views be

`π1(b,h)=b`, `π2(b,h)=b*h`,

and let `O=(π1,π2)`. A coupled edit toggles the first view and retains the hidden complement:

`e(b,h)=(1-b,h)`.

Take `R=id_C`. The edit is a genuine lift of the visible toggle because `π1(e(b,h))=1-π1(b,h)`. It is itself invertible.

The states `(0,0)` and `(0,1)` have the same observation `(0,0)` and equal ordinary traces of every length. They are therefore E2-equivalent. Applying the same edit gives observations `(1,0)` and `(1,1)`, separating them at E3.

Four states are minimal for an output separation under the following explicit requirements: the two roots have the same visible source-view value, the requested edit changes that value, both roots admit the edit, and the two target observations differ while satisfying the same requested source-view value. There must be two distinct roots and two distinct targets; a target cannot equal a root because its source-view value changed. Without these requirements and without status differences, an arbitrary additional action can give a three-state E2/E3 witness, but it need not be a faithful changing view edit. With differing visible statuses, the general schema permits a two-state witness as detailed below.

### Status-based minima in the full executable language

The preceding three-state E1/E2 model and four-state coupled model use successful actions throughout; their extra states provide actual output differences. The schema additionally makes statuses visible. In that full language, **two states are necessary and sufficient** for either of these adjacent strict separations:

- For E1/E2, use `C={0,1}`, constant observation `O=0`, and an ordinary identity gesture whose guard accepts exactly state `0`. Both E1 signatures are `(0,{0})`. The one-command records are `(ok,0)` and `(refused,0)`, so E2 distinguishes the states.
- For E2/E3, use the same two states and constant observation, ordinary gestures that are all identity and always accepted, source view `π(x)=x`, and a coupled no-change edit guarded by `v=0`, with request `t=v`, identity lift, and identity repair. E2 records agree for every word. The coupled command gives `(ok,0)` and `(refused,0)`, so E3 distinguishes the states. This use of a view coordinate omitted from `O` is permitted by the schema, which does not make all geometry or view values automatically observable.

One state cannot supply two epistemically distinct roots, proving the two-state lower bound. The successful-output examples above establish the stricter separations without relying on status signaling or an unobserved guard value.

### 3.4 One model with all three strict inclusions

Take the disjoint union of the three preceding models. Include the model tag in `O`, use the first two ordinary permutations on their respective summands, and use the identity wherever an action was not previously specified. Use the coupled toggle only on the four-state summand. Each witness pair remains within one summand and keeps its established equivalences and separations. Thus a single ten-state candidate has

`E0 ⊊ E1 ⊊ E2 ⊊ E3`.

The tag prevents accidental equivalences between unrelated summands; it does not distinguish either member of a witness pair.

## 4. Invariants, observable invariants, and accidental cues

For reversible gestures, reachability partitions `C` into orbits. A Boolean function is invariant iff it is constant on every orbit. Consequently the complete invariant algebra is the powerset of the set of orbits, pulled back to `C`.

Directly observable state predicates are of the form `f∘O`. Therefore directly observable invariants belong to

`Inv_G ∩ {O^{-1}(S): S⊆Y}`.

This can be a proper subalgebra of `Inv_G`. For a minimal counterexample, take two fixed states `x,y` with equal output. Every subset of `{x,y}` is invariant, but only the empty and full sets are observation predicates. In particular, no observation experiment distinguishes the invariant fact “the state is x.”

The reachable-output profile is constant on each orbit for reversible gestures. It may identify different orbits and therefore does not in general recover the entire invariant algebra.

For directed actions, reachable-output profiles need not themselves be invariant. For the latch `0→1,1→1` with `O` equal to the state, the profiles are `{0,1}` and `{1}`. A Boolean equality-invariant satisfying `p(x)=p(δ_a(x))` for every arrow is constant on the connected components of the graph obtained by forgetting arrow directions. A forward-persistent predicate satisfying only `p(x)⇒p(δ_a(x))` is instead upward closed under reachability. These are different notions.

### Exact invariant atoms returned by the finite auditor

Form the undirected graph on `C` with an edge between the source and target of every successful ordinary transition. Its connected components are the atoms of the full Boolean invariant algebra.

**Proof.** Equality preservation along a directed transition also gives equality in the reverse direction because equality is symmetric. It therefore gives equality along every undirected path. Conversely, a predicate constant on each undirected connected component agrees at both endpoints of every successful transition. Refused and erroneous commands are identity transitions and impose no further restriction. Thus the invariant predicates are exactly unions of those components. ∎

For **observable** Boolean invariants, add an undirected edge between every pair of states with equal `O` value, then take connected components again. These enlarged components are the observable invariant atoms.

**Proof.** A predicate factors through `O` exactly when it is constant on every fibre of `O`, by the factorization proof in §9. It is invariant exactly when it is constant on every successful transition edge. Satisfying both requirements is therefore equivalent to being constant on the equivalence relation generated by both sets of pairs, which is the connected-component relation of the augmented graph. Every union of its components has both properties. ∎

This second construction is a **join of equivalence relations**, not the intersection of their sets of related pairs. The associated predicate algebra is the intersection of the two predicate algebras. This direction matters: adding equal-output edges merges atoms and reduces the available predicates.

### Theorem 4.1: exact refutation criterion

If `p(x)=true`, a legal finite drag refutes its persistence from `x` iff

`Reach_A(x) ∩ {z:p(z)=false} ≠ ∅`.

**Proof.** A refuting finite drag supplies its endpoint in that intersection. Conversely, membership in `Reach_A(x)` supplies a finite legal word reaching a false endpoint. ∎

Breadth-first search gives a shortest gesture-count witness. Every vertex and edge in the certificate must be independently checked against the legal-state predicate and declared transitions. Merely listing a false endpoint is insufficient.

Refuting persistence does not itself prove semantic unwarrantedness. A cue can correctly change when the task changes. If `d:C→I` identifies the mathematical instance and `F:I→{0,1}` is the claimed fact, semantic warrant is the separate condition

`∀x∈C, p(x)⇒F(d(x))`.

Same-instance eliminability further requires the refuting endpoint to satisfy `d(y)=d(x)`. A cue can be invariant under the available gestures yet unwarranted: take `p=true` at every state while `F∘d` is false at one state. Conversely, a warranted cue can disappear after a gesture changes the instance.

### Exact cue classes and semantic warrant

At a legal state `x`, let `P_x` be the finite set of true cue IDs. For `S⊆P_x`, define its satisfying-state set

`Sat(S)={y∈C: every cue in S is true at y}`.

Then `S` certifies `T(x)` exactly when `T(y)=T(x)` for all `y∈Sat(S)`. Enumerating the powerset of `P_x`, testing this condition, and retaining inclusion-minimal successful subsets returns **all** minimal certificates. The empty subset is allowed; it is the sole minimal certificate when the task is constant on `C`.

The schema's three **catalogue** classes are exhaustive and disjoint for a true cue: first Universal if true on all `C`; otherwise Discriminative if it belongs to at least one minimal catalogue certificate; otherwise Incidental. These labels describe what the declared predicates establish when their truth values are available. They do not assert that the raw reader can observe those predicates, or that a cue's proposed semantic meaning is valid. The separate semantic checks are (i) meaning has the same value on states with equal semantic label, and (ii) cue truth implies that meaning at every legal state.

**Completeness proof.** Every candidate subset occurs in the finite enumeration. The universal test is exactly the definition of a certificate. Removing every certificate that has a proper certificate subset leaves exactly the inclusion-minimal ones. The ordered three-case classification then assigns every true cue once. The two semantic tests enumerate every state or equal-semantic pair, so they accept exactly their stated universal conditions. ∎

### Catalogue certificates versus actual reader access

A cue predicate `p:C→{false,true}` is globally observable by the raw reader exactly when

`ker(O)⊆ker(p)`.

Equivalently, there is a Boolean function `pbar` on the image of `O` with `p=pbar∘O`. This is the factorization theorem of §9. The finite report's `observation_bad_pairs` enumerates exactly the pairs with equal `O` and unequal cue truth; its `observable` flag is true iff that list is empty. This condition concerns truth access, independently of semantic warrant, invariance, or catalogue discriminativity.

For a particular legal state `x`, define the available true-cue set

`A_x={p∈P_x: for every y∈C with O(y)=O(x), p(y)=true}`.

Thus the raw output at `x` certifies that an available cue is true. Global observability implies availability wherever the cue is true, but a globally unobservable cue can still be available at some other observation fibre. False cues are not members of these positive-cue certificates.

Let `MinCat(x)` be the complete catalogue of inclusion-minimal task certificates defined above. The raw reader's inclusion-minimal available-cue certificates are exactly

`MinRaw(x)={S∈MinCat(x): S⊆A_x}`.

The report computes this filter as `raw_minimal_cue_certificates`.

**Proof that filtering is complete.** If `S∈MinCat(x)` and `S⊆A_x`, then it certifies the task using available cues. A proper available subset cannot certify the task, because such a subset would contradict catalogue minimality. Conversely, suppose `S⊆A_x` is inclusion-minimal among available certificates. Since `S` is a catalogue certificate and the set of its subsets is finite, it has a catalogue-minimal certificate subset `K⊆S`. Then `K⊆A_x`, so raw minimality forces `K=S`. Hence `S∈MinCat(x)` and survives the filter. ∎

For each true cue at `x`, `raw_classification` is assigned in this order:

1. Unavailable if the cue is not in `A_x`.
2. Otherwise Universal if it is true on all `C`.
3. Otherwise Discriminative if it belongs to some certificate in `MinRaw(x)`.
4. Otherwise Incidental.

These are disjoint exhaustive classes for the true cues. They leave the separate catalogue classification intact.

**No extra static information theorem.** If an available certificate `S∈MinRaw(x)` exists, the task is constant on the raw observation fibre of `x`. Indeed, every state `y` with `O(y)=O(x)` satisfies every cue in `S` by availability, and therefore has `T(y)=T(x)` by the certificate property. Consequently the raw certificates never certify a task distinction between E0-equivalent states. A predicate evaluated only by an audit oracle does not refine E0, E1, E2, or E3: their signatures use the declared observation and command/status responses, not the catalogue's predicate values. ∎

An exact two-state example separates the notions. Let `C={0,1}`, `O(x)=0`, `T(x)=x`, and cue `p(x)=[x=1]` with meaning equal to the same predicate. At state `1`, `{p}` is a minimal catalogue task certificate and the cue is warranted and Discriminative. Nevertheless, states `0,1` have the same raw output and different cue truth. Thus the cue is unobservable, the pair `(0,1)` is an observation failure witness, `A_1` is empty, no raw certificate exists, and the raw classification at `1` is Unavailable.

The quality coordinate `cue_access_sound` is true exactly when every declared cue is globally factorable through the raw `O`. It does not assert task adequacy: constant observable cues can supply no nonconstant task information. A richer named modality or the geometry may determine a cue that the raw reader cannot determine; that fact does not automatically extend the raw interface. Catalogue certificates, raw certificates, and named-modality adequacy are therefore reported separately.

### Discrete walls versus continuous strata

For a finite graph, define the exact change set for a cue by

`W_p={(x,a,y): y=δ_a(x), the command is accepted, p(x)≠p(y)}`.

The auditor can enumerate this set completely. In the discrete topology every subset is both open and closed, so its topological boundary is empty. Therefore `W_p` must not be presented as a computed continuous boundary or a lower-dimensional stratum.

In a continuous extension, suppose an accessibility leaf `L` is a pure-dimensional semialgebraic manifold and each cue truth set is semialgebraic. Then the boundary relative to `L` of a cue truth set has dimension strictly below `dim L` unless it is empty; the union over finitely many cues has the same strict bound. The semialgebraic boundary argument used in the pinned [Q58][Q58] applies: a cell decomposition compatible with the truth set has full-dimensional cells open in the manifold, so only cells of lower dimension can lie on its boundary. Without tameness, the claim fails: the rational points in a real interval and their complement are both dense, so the boundary is the entire interval. A finite grid audit does not establish the continuous hypotheses or this dimension bound.

## 5. Monodromy, hysteresis, and repair branch observability

A path effect is specified relative to a projection `p:C→B` and a legal word `w`. It is a base loop when `p(δ_w(x))=p(x)`. It has a nontrivial lifted endpoint when `δ_w(x)≠x`. It has an immediately observable loop effect when additionally `O(δ_w(x))≠O(x)`.

If lifted endpoints have equal observations, an observable loop effect requires a further permitted suffix whose output traces differ. A change of an unobservable internal state ID is a structural certificate, not by itself an epistemic separation.

For a covering-space interpretation, a loop's endpoint permutation on a fibre is monodromy. Arbitrary finite transition systems do not automatically satisfy covering-space hypotheses. An auditor can certify the declared finite fibre permutation and loop; it should not infer a topological covering from those data alone.

A three-state latch, minimal under the requirement that the closed current-input path visits a different input before returning, has states

`x=(0,0), y=(1,1), z=(0,1)`

and commands

`up: x↦y, y↦y, z↦y`,

`down: x↦x, y↦z, z↦z`.

The first coordinate is the current input and the second is the latch. The path `x --up--> y --down--> z` restores current input `0` but changes the latch from `0` to `1`. The initial and final augmented states must be distinct, and a state at the different intervening input must differ from both, proving the three-state lower bound under the stated requirement. `up` is noninjective, so it is not a pseudogroup element on this state set. The augmented transition system gives exact Markov semantics; forgetting the latch causes history dependence.

For a nondeterministic repair relation, distinguish three notions:

1. Two legal repair results exist: a structural ambiguity.
2. Their visible outputs or future traces differ: an observable ambiguity.
3. The reader can deliberately select each repair branch: a controllable experiment.

Neither (2) nor (3) follows solely from branch IDs in an audit certificate. If branches are not controllable, trace languages must range over possible outcomes; an existential possible distinguishing output is not a guaranteed outcome of one experiment. A deterministic branch selector must be part of the candidate semantics if deterministic trace refinement is used.

## 6. Static compilation theorem

### Theorem 6.1

Every finite deterministic manipulable diagram has a finite static annotated graph from which an unbounded reader can determine every permitted finite experiment's trace.

**Proof.** Draw one labelled vertex for each state, print its observation, mark the initial vertex, and draw one labelled directed edge for each accepted action. Mark refusals and errors as labelled self-edges with their visible status. For any input word, follow the uniquely labelled edges and read the printed observations and statuses. The resulting sequence is exactly the operational trace by induction on word length. ∎

This construction may have poor reading cost and may violate a fixed spatial primitive vocabulary, display budget, or prohibition on transition tables. Those are genuine resource restrictions and can support a separation. They must be stated. The theorem refutes only an unrestricted claim about what no static figure could encode.

## 7. Exact conditioning quantities and their different monotonicities

Let `T:C→Z` be the task and `q:C→Q^d` the displayed rational coordinates. Use a fixed `L∞` metric and fixed scale. Define

`Δ(C,q,T)=min{ ||q(x)-q(y)||∞ : T(x)≠T(y) }`,

when there is at least one task-distinct pair, and `μ=Δ/2`. If no task-distinct pair exists, report that the discrimination threshold is unbounded or not applicable; do not silently replace it by an arbitrary finite number.

### Theorem 7.1: sharp adversarial discrimination threshold

All task labels can be uniquely recovered under adversarial observation noise of radius `<μ`. At radius `μ`, some task-distinct pair has intersecting closed noise balls.

**Proof.** If a noisy point lay within distance `<μ` of two task-distinct displays, the triangle inequality would give their distance `<2μ=Δ`, a contradiction. Conversely, choose a minimizing pair. Its midpoint is rational and has distance `Δ/2` from each endpoint. Hence closed balls of radius `μ` meet and a decoder cannot identify both labels correctly at their common point. ∎

Thus `μ` is a supremal safety threshold; strict safety requires error `<μ`. This is not generally a largest admissible closed-ball radius.

### Theorem 7.2: restriction versus separation

If `C'⊆C`, with `q,T` restricted and otherwise unchanged, then `Δ(C',q,T)≥Δ(C,q,T)` whenever both minima are defined.

**Proof.** The set of candidate pairs in the first minimum is a subset of that in the second. ∎

If only ambient `M` is restricted while `C,q,T` remain unchanged, the discrimination margin is exactly preserved.

### The actual finite drag-clearance statistic

The executable statistic is

`d_fin(C,M)=min{||x-y||∞: x∈C, y∈M\C}`.

It is `inf` when `C` is nonempty and there is no declared illegal state, and null when `C` is empty. For an ambient restriction `C⊆M'⊆M` with unchanged legal states and coordinates,

`d_fin(C,M')≥d_fin(C,M)`

in the extended nonnegative rational order. This follows because the set of competing illegal points only shrinks. In particular `M'=C` yields `inf`. This says exactly that no **declared finite illegal point** is nearer; it says nothing about undeclared points between grid sites.

Restricting `C` while keeping `M` fixed has no one-way effect on this statistic. For `M={0,1,3}`, changing `C={0,1}` to `C'={0}` changes clearance from `2` to `1`. For `M={0,2,3}`, changing `C={0,2}` to `C'={0}` changes it from `1` to `2`. These exact examples separate finite clearance from the task-separation monotonicity theorem.

The following continuous radius is a different mathematical quantity and is **not** returned as `drag_clearance` by this version of the auditor.

Define instead the ambient legal-ball radius at a legal point by

`ρ_C(x)=sup{r≥0: B∞(x,r)⊆C}`.

For `C'⊆C` and `x∈C'`, `ρ_C'(x)≤ρ_C(x)`. This follows immediately from inclusion of admissible balls. Therefore legal-ball drag radius and task-discrimination radius have opposite monotonicities under restriction; they must not be conflated.

For the rational polyhedron `C={z: a_i·z≤b_i}`, the exact radius at a legal `x` is

`ρ_C(x)=min_{i:a_i≠0} (b_i-a_i·x)/||a_i||1`,

with the usual unbounded case when there are no nonzero constraints.

**Proof.** The maximum of `a_i·v` over `||v||∞≤r` is `r||a_i||1`, attained by choosing each coordinate's sign to agree with `a_i`. The ball is legal iff each displayed inequality holds for all such `v`, yielding the formula. ∎

An independently perturbed nontrivial exact equality has ambient radius zero. This does not imply that legal intrinsic dragging on the equality locus has zero freedom.

### Scaling obstruction

Replacing `q` by `λq` for positive rational `λ` multiplies `Δ` and `μ` by `λ` without necessarily changing laws, task discrimination, or action traces. Any numerical non-improvability theorem must therefore fix a viewport/scale or quotient this freedom out.

### Grid snapping

For rational grid step `h>0` and phase `α`, use

`Q_h,α(t)=α+h*floor((t-α)/h+1/2)`

coordinatewise. The executable schema fixes `α=0`. At an exact midpoint the floor rule chooses the greater grid point, including for negative coordinates: `Q_h,0(-h/2)=0`. Its `L∞` error is at most `h/2`; therefore `h/2<μ` is a sufficient worst-case task-safety condition. Exact adequacy for the finite candidate is the kernel test

`ker(Q_h,α∘q) ⊆ ker(T)`.

The sufficient bound need not be necessary for a particular finite set and phase. Fixed-phase adequacy need not be monotone as resolution increases. At phase `0`, the points `49/100` and `51/100` snap to `0` and `1` for `h=1`, but both snap to `1/2` for `h=1/2`.

The exact scalar distance from coordinate `t` to a grid boundary is

`γ_h(t)=min(t-(k-1/2)h, (k+1/2)h-t)`,

where `k=floor(t/h+1/2)`. The finite `grid_margin` is the minimum of these values over all legal displayed coordinates. It is null on an empty legal domain.

**Proof of the margin formula and its sharpness.** The chosen coordinate lies in the half-open cell `[(k-1/2)h,(k+1/2)h)`. Its two nearest cell boundaries are the endpoints written in the formula. Perturbations of absolute size strictly smaller than the minimum cannot reach either boundary and preserve the snap result. For any radius strictly larger than it, crossing a closest boundary changes the snap result. At equality the answer depends on which boundary is reached and the positive-direction tie rule, so the margin is a supremum and strict-radius guarantee, not a universal closed-ball guarantee. A coordinate on a boundary has margin zero even if every task still snaps distinctly. ∎

### Rational signed Voronoi certificates

Let a total legal selected repair assign `p=R(m)∈C` to ambient query `m∈M`. For every distinct legal competitor `z`, define

`ν(m,p,z) = (||m-z||2² - ||m-p||2²) / (2||z-p||1)`.

All input coordinates are rational and `z≠p`, so the denominator is strictly positive and the value is rational. The report's `voronoi_margin` is the minimum over all such triples. It is `inf` when a total selected repair has no competing legal site, and null when no total legal selected repair is available.

**Theorem.** `ν` is the exact signed `L∞` distance of the query to the squared-Euclidean bisector between `p` and `z`, with positive sign on the side favoring `p`. All values are nonnegative iff every selected repair result is a Euclidean nearest legal site. A negative value certifies a strictly nearer competitor; zero certifies a pairwise tie.

**Proof.** Write `D=||m-z||2²-||m-p||2²`. At perturbed query `m+v`, cancellation of the quadratic terms gives

`||m+v-z||2²-||m+v-p||2² = D-2v·(z-p)`.

The maximum of `v·(z-p)` on `||v||∞≤r` is `r||z-p||1`, attained by the coordinatewise sign vector. Thus the exact unsigned distance to equality is `|D|/(2||z-p||1)`, with the stated sign. The comparisons `D≥0` for all competitors are exactly the definition that `p` is nearest. ∎

If all signed values are strictly positive, every selected site remains uniquely nearest under every independent query perturbation of `L∞` radius below their global minimum. This certifies robustness of those assigned-site nearest-cell statements. It does not define a continuous extension of the finite repair expression or prove that an arbitrary repair implementation selects the nearest site after an undeclared perturbation. When the minimum is zero, the assignment can already tie; when it is negative, the assignment is not nearest.

At the special query `m=p`, the formula reduces to `||z-p||2²/(2||z-p||1)`, the usual exact `L∞` inradius bound for that site's Euclidean Voronoi cell. If several sites have the same task label, preserving one site's cell is stronger than preserving the task label. The report therefore keeps Voronoi and task radii separate.

## 8. A sharp normalized absorption penalty family

The following theorem provides the requested unavoidable penalty with explicit hypotheses. It is not an assertion over arbitrary visual realizations.

Fix `n≥2`. The abstract task has distinct labels `o,p0,...,pn`. All observations lie in a display of `L∞` diameter at most `1`. A high-absorption realization interprets the native operation as geometric midpoint and absorbs the complete law schema

`p{i+1}=(o+pi)/2` for `0≤i<n`.

A lower-absorption realization may implement the successor relation by a declared nonnative protocol; it is not required to realize these equalities by native midpoint geometry. In the equally spaced realization below, map `o` to `0` and `pi` to `(n+1-i)/(n+1)`; successor is the table-free affine update `q↦q-1/(n+1)` on the prescribed inputs. An external lookup is another implementation, but is not necessary for this separation.

### Theorem 8.1: sharp midpoint obstruction

Every high-absorption realization satisfies

`pi=o+2^{-i}(p0-o)`

and consequently

`μ≤2^{-(n+1)}`.

The bound is attained in one dimension by `o=0,p0=1,pi=2^{-i}`. A lower-absorption realization can attain `μ=1/(2(n+1))` by placing all `n+2` task labels equally spaced in `[0,1]`. Thus every high-absorption realization has strictly smaller margin than that lower-absorption realization.

**Proof.** The formula for `pi` follows by induction from the midpoint equalities. In particular `||pn-o||∞=2^{-n}||p0-o||∞≤2^{-n}`, giving the upper bound on half-separation. For `o=0,p0=1`, the shortest adjacent gaps are `2^{-n}`, attained both between `o,pn` and between `pn,p{n-1}`. Hence the bound is attained. Equal spacing of `n+2` labels has adjacent gap `1/(n+1)`. The strict comparison is equivalent to `2^n>n+1`, true at `n=2` and preserved when `n` increases because `2^{n+1}=2·2^n>2n+2≥n+2`. ∎

The same equations force all displayed sites to lie on the affine line through `o,p0`. Thus the affine span has dimension at most one. In a `d`-dimensional chart, unconstrained sites have `(n+2)d` coordinate parameters, whereas midpoint-law configurations are determined by the `2d` coordinates of `o,p0`. At nondegenerate configurations this is a loss of exactly `nd` independent placement parameters. If `o,p0` are anchored, all other sites are fixed.

This separates three claims: affine span dimension, number of independent configuration parameters, and numerical discrimination margin. They are not interchangeable.

### Theorem 8.2: global frontier in the absorption/margin projection

Restrict all displays to `[0,1]` and compare the **two-coordinate projection** `(absorption, μ)`, where absorption is the Boolean statement that the complete native midpoint schema is absorbed. In this projected order, both the equally spaced lower-absorption realization and the optimal midpoint realization are globally nondominated over the declared realization class, and they are incomparable.

**Proof.** Any `n+2` distinct points of `[0,1]` have an adjacent gap at most `1/(n+1)`, since their `n+1` adjacent gaps sum to at most one. Thus the lower-absorption realization has the largest possible margin of any realization in the class. A high-absorption realization cannot match that margin by Theorem 8.1. No lower-absorption realization can dominate the midpoint realization because its absorption coordinate is smaller; no high-absorption realization can improve the midpoint realization's margin beyond its attained upper bound. The strict absorption advantage and strict margin disadvantage prove incomparability. ∎

This is a non-improvability proof over an explicit feasible class for the stated two-coordinate projection. It does not certify a full `q100` Pareto frontier: grid margin, synchronization, capabilities, warrant, and every other profile coordinate must also be checked for that claim. Full finite-menu comparisons of the public probes are separate executable results. The projected theorem is stronger than merely comparing two supplied projected profiles. Its assumptions are essential: enlarging the viewport, changing the metric, permitting arbitrary task-dependent nonlinear remapping while still calling the operation “midpoint,” or changing the task alters the class.

### An independent native-dimension penalty

Suppose a realization requires `N≥2` distinct labels to have equal positive pairwise squared Euclidean distance `s`. Then the affine span of their displayed sites has dimension exactly `N-1`; consequently an ambient Euclidean space of dimension `d` can realize the native requirement only if `d≥N-1`.

**Proof.** Translate one site to the origin and let `v1,...,v{N-1}` be the remaining displacement vectors. Every `||vi||2²=s`. From `||vi-vj||2²=s`, polarization gives `vi·vj=s/2` for `i≠j`. Their Gram matrix is `(s/2)(I+J)`. For a nonzero coefficient vector `u`,

`uᵀGu=(s/2)(Σ_i ui²+(Σ_i ui)²)>0`.

Thus the `N-1` displacement vectors are linearly independent, proving the dimension bound and equality for their affine span. Conversely, the `N` standard coordinate vectors in `R^N` have squared pairwise distance `2` and affine span dimension `N-1`. Their span, equipped with its inherited Euclidean metric, realizes the bound. ∎

The Gram matrix calculation uses rational arithmetic when `s` is rational, although choosing orthonormal coordinates for a general regular simplex need not preserve rationality. This is a theorem about Euclidean native realizations, not an assertion that every minimum-dimensional realization is a rational-grid input. A lower-absorption symbolic equality relation can be attached to labels placed at distinct rational points on a line; the metric-equality law is then supplied by its declared nonnative protocol rather than by displayed distances. The dimension penalty is universal only in the declared native equal-distance class.

## 9. Quotienting, exact coverage, and task factorization

### Theorem 9.1: factorization through a quotient

Let `q:X→Q` be surjective and `T:X→Z`. A map `Tbar:Q→Z` with `T=Tbar∘q` exists iff

`ker(q)⊆ker(T)`.

It is unique when it exists.

**Proof.** Necessity follows by applying `Tbar` to equal `q` values. For sufficiency, define `Tbar(q(x))=T(x)`. The kernel condition makes this independent of the chosen preimage. Surjectivity gives a definition at every point of `Q` and proves uniqueness. ∎

For a semantic reading `d:X→A` onto the legal abstract states, quotienting removes **exactly** the redundant encodings iff

`ker(q)=ker(d)`.

Indeed, the inclusion `ker(q)⊆ker(d)` is precisely preservation of the reading. The reverse inclusion is precisely injectivity of the induced reading `dbar:Q→A`. Surjectivity of `dbar` follows from that of `d`, so exact equality yields a bijection between quotient states and abstract legal states.

If `ker(q)` is smaller, redundant quotient states remain. If it is larger, some distinct abstract states have been identified. Whether the latter loses a particular task is decided separately by `ker(q)⊆ker(T)`.

### Theorem 9.2: repair descent

Let `R:X→X` and surjective `q:X→Q`. There exists `Rbar:Q→Q` satisfying

`q∘R=Rbar∘q`

iff

`ker(q)⊆ker(q∘R)`.

When it exists, it is unique. If `R²=R`, then `Rbar²=Rbar`.

**Proof.** Apply Theorem 9.1 to `q∘R`. For idempotence, evaluate at an arbitrary `q(x)`:

`Rbar²(q(x))=q(R²(x))=q(R(x))=Rbar(q(x))`.

Surjectivity supplies every quotient input. ∎

Thus a quotient can preserve all tasks yet fail to preserve repair. Task fibres and repair congruence are separate conditions.

### Minimal repair-descent counterexample

Let `X={a,b,c}`, legal set `C={a,c}`, and

`R(a)=a, R(b)=c, R(c)=c`.

Let `q(a)=q(b)=0`, `q(c)=1`. The restriction `q|C` is injective, so the displayed legal state is lossless. Nevertheless

`q(R(a))=0 ≠ 1=q(R(b))`

while `q(a)=q(b)`. No quotient repair exists. This requires only three states; two states cannot simultaneously provide two quotient-equivalent inputs and two distinct repaired quotient values while repair is a retraction onto a proper nonempty legal subset.

Task preservation can coexist with this failure. Take a constant task on the three states; if a nonconstant task is desired, add a fixed legal state `d` with `q(d)=2` and a second task label. The other three states have the first task label. Then `q` preserves the task and `R` preserves it, yet repair descent still fails on `a,b`.

### No universal conflict

Let `X=A×H`, choose `h0∈H`, and set `C=A×{h0}`. Let `q(a,h)=a`, `T(a,h)=a`, and `R(a,h)=(a,h0)`. Then the quotient has exact semantic coverage, preserves every task fact about `a`, and satisfies

`q∘R=id_A∘q`.

Redundant encodings, task discrimination, and commuting repair are all resolved simultaneously. Therefore an unconditional three-way impossibility claim is false.

## 10. Typed multi-view commutation and lift ambiguity

The expression “R commutes with π” is not well typed if `R:M→C` and `π:C→V` are the only supplied maps: `R∘π` is not defined. A repair square needs an ambient projection `πtilde:M→Vraw`, a repaired projection `π:C→Vlegal`, and a view repair `r:Vraw→Vlegal`. Its equation is

`π∘R = r∘πtilde`.

### Theorem 10.1: exact view-repair criterion

Such an `r` on the image of `πtilde` exists iff

`πtilde(x)=πtilde(y) ⇒ π(R(x))=π(R(y))`

for every pair of ambient states. It is unique on that image. This is Theorem 9.1 applied to `π∘R`.

A shortest or least-index pair violating the displayed implication is a complete impossibility certificate for a deterministic view repair. A witness comparing only one arbitrarily chosen branch is insufficient when the repair semantics is relational.

For linked views, task losslessness means

`ker((π1,...,πk))⊆ker(T)`.

Exact state reconstruction requires the stronger injectivity of the combined view map. Neither condition alone implies repair commutation, as the three-state counterexample shows even when the legal view is injective.

### Lifts and anchors

For a source view `π:C→V`, edit target `v`, and current state `s`, let `L(s,v)` be the declared set of legal states that satisfy the edit and all anchors. Then:

- `L(s,v)=∅` is infeasibility.
- A singleton is a unique state lift.
- At least two states give state-lift ambiguity.
- The lift is task-unambiguous iff `T` is constant on `L(s,v)`.
- The lift is immediately observation-unambiguous iff `O` is constant on `L(s,v)`.
- The lift is behaviorally unambiguous iff `L(s,v)` lies within one relevant trace-equivalence class.

The first three do not determine the latter three. Distinct stored states may have equal observations and all equal future observations.

### Equivariant lift-selection obstruction

Suppose a group `G` acts on edit requests `(s,v)` and admissible lift states compatibly. Fix a request `u=(s,v)` and let `H={g∈G:g·u=u}` be its full request stabilizer. An equivariant deterministic selector on the orbit of `u` exists iff some admissible lift `l∈L(u)` is fixed by every element of `H`.

**Proof.** If `f` is equivariant and `h∈H`, then `h·f(u)=f(h·u)=f(u)`, so `f(u)` is fixed. Conversely, given a fixed lift `l`, define `f(g·u)=g·l`. If `g·u=g'·u`, then `g'^{-1}g∈H`, so `g·l=g'·l`; the definition is well defined. Its admissibility follows from compatibility of the action, and equivariance is immediate. ∎

A minimal obstruction has one request fixed by a two-element symmetry and two admissible lifts exchanged by that symmetry. There is no fixed lift, hence no equivariant deterministic choice. One must not replace the request stabilizer by the stabilizer of `s` alone: the desired target `v` is part of what the symmetry must fix.

### The declared put must itself be equivariant

Existence of some equivariant selector does not prove that the declaration's particular lift/repair implementation is one. For a coupled declaration `e`, let `Put_e(s,t)` be its proposed lift followed by global repair, for every legal state and every target in the legal view image. The executable audit separately requires every such result to be defined and checks

`g·Put_e(s,t) = Put_e(g·s,gbar(t))`

for every view-descending symmetry `g`. Here `gbar` is its induced view permutation. Undefined results on either side are failures of this total equivariance contract, even if both sides are undefined.

This test is necessary and sufficient for the particular total put to be equivariant: necessity is the definition, and sufficiency follows because the test enumerates every argument and group element. It is logically separate from PutGet, GetPut, PutPut, commutation of view repair, existence of other legal lifts, and existence of an alternative equivariant selector. The report retains concrete `(edit,g,s,t,left,right)` failures.

### Exact criterion without equivariance of the admissible-lift relation

The preceding simple fixed-lift test requires compatibility of the entire admissible-lift relation on the request orbit. Arbitrary anchors do not automatically have that property. Let `u=(s,v)`, let `G` act on requests and states, and let `H` fix `u`. Define

`F_orbit(u)={l∈L(u): h·l=l for all h∈H, and g·l∈L(g·u) for all g∈G}`.

An admissible equivariant selector on the request orbit exists **iff** `F_orbit(u)` is nonempty.

**Proof.** An equivariant selector evaluated at `u` is fixed by `H`, and its values at `g·u` equal `g·l`, which must be admissible. Conversely, any `l` in this set defines `f(g·u)=g·l`; `H`-fixedness makes this well defined and the second condition makes every value admissible. ∎

When `g·L(u)=L(g·u)` for every `g`, the orbit-admissibility requirement is automatic and this reduces to the fixed-lift theorem. The executable audit computes the stronger exact set `F_orbit` directly, so it can decide selector existence even when the relation is not equivariant. It reports the structural stabilizer-fixed list, the orbit-admissible fixed list, full relation compatibility, and every orbit-transport failure separately. The selector conclusion is null only when the requested target is outside the ambient view image, where the declared induced action on that target is unavailable. An empty admissible-lift set at a target within that image instead gives a defined negative selector result.

Only the subgroup `D` of valid state symmetries whose actions descend through the view projection participates in this theorem. To verify that this really is a subgroup, note that the identity descends, two descended permutations compose to a descended permutation, and a descended finite permutation's inverse is one of its positive powers and therefore also descends. Each member induces a unique permutation of the ambient view image by the factorization theorem. The audit's selector result is equivariance under `D`, with excluded nondescending symmetries diagnosed; it does not assert equivariance under an undeclared action of the full group on the view.

The synchronization-quality Boolean also requires full relation equivariance, even when the weaker exact selector test succeeds. This is the schema's stronger symmetry-compatibility objective, not a claim that relation equivariance is necessary for the existence of one selector.

An exact counterexample to checking only the stabilizer is:

- `C={a,b,c,d}`, `π(a)=π(b)=0`, `π(c)=π(d)=1`;
- `g=(a b)(c d)`, which descends to the identity on the view;
- anchor `f(a)=f(b)=f(c)=0`, `f(d)=1`.

Both requests `(a,1)` and `(b,1)` admit exactly the lift `c`. Their stabilizers are identity, so every local fixed-lift test succeeds. But equivariance would require the lift at `(b,1)` to be `g(c)=d`, which violates its anchor. The full orbit comparison detects `g·L(a,1)={d}≠{c}=L(b,1)`. The exact general criterion also returns an empty `F_orbit`.

Nonbijective views do not themselves force update-law failure. The product lens

`get(v,h)=v`, `put((v,h),v')=(v',h)`

satisfies PutGet, GetPut, and PutPut by direct substitution despite hiding `h`. This is also the mechanism used in the E2/E3 strict witness before applying the second observation.

## 11. Exact non-scalarized dominance

Candidates can be compared only after fixing the same abstract task universe, law identifiers, interface meaning, metric/scale, modality vocabulary, and edit obligations. If one candidate uses another state space, a common abstract input parameterization must transport its equivalences and failure sets to this shared comparison domain. State IDs and arbitrary cue names are not semantic alignments.

The executable profile uses the following exact orders:

| Coordinate | No-worse direction |
| --- | --- |
| `A`, `A∪L`, `A∪L∪E` law-ID sets | Superset |
| Runtime syntactic table freedom | `false ≤ true` |
| Uniformly distinguished semantic-label pairs at each E0, E1, E2, E3 | Superset, separately at all four levels |
| Uniform successful command capability pairs `(semantic,command)` | Superset |
| Synchronization soundness, exact coverage, viewport compliance | `false ≤ true` |
| `cue_access_sound`: every catalogue cue factors through raw `O` | `false ≤ true` |
| Task radius, grid margin, finite drag clearance, signed Voronoi margin | Extended rational order, with `inf` greatest |
| Displayed coordinate count | Smaller integer |
| Adequate modality-ID set, including base observation and grid | Superset |
| Unwarranted and incidental `(semantic,cue)` sets | Subset, separately |

A semantic pair is uniformly distinguished exactly when **every** pair of its legal realizations lies in different reported Ei classes. A capability pair is present exactly when **every** legal realization of that semantic label accepts the command with status `ok`. The latter is a universal availability guarantee, not availability at one favorable layout.

Null numerical values are incomparable with any nonnull value and equal only to null. They are not a hidden zero. The displayed coordinate count is a resource coordinate, not intrinsic affine dimension. The finite-menu order expressly treats exact coverage and lower incidental-cue burden as favorable declared objectives; it does not infer that every redundant layout or every incidental cue is semantically unsound.

The comparison first checks equal contract ID, declared semantic universe and answers, law/cue/modality/view/edit/gesture ID sets, viewport, and grid, and sound complete task decoding. A mismatch yields `unavailable`. This validates the finite syntactic comparison contract; interpreting equal IDs as the same abstract laws and obligations remains the author's stated identification.

No weighted sum is required. Define `D≤P E` when `E` is weakly preferable in **every** declared coordinate, and strict dominance when also one coordinate is strictly preferable. Profiles equal in every coordinate are tied, even if their implementation bytes differ.

### Theorem 11.1: product dominance

The weak comparison is a preorder, becoming a partial order after quotienting candidates by equality of all profile coordinates. Strict dominance is irreflexive and transitive.

**Proof.** Every coordinate order is reflexive and transitive, and their product has those properties. Antisymmetry of the component orders implies equality of all coordinates whenever both directions hold. For strict transitivity, if `D<E` and `E≤F`, a coordinate strictly improved from `D` to `E` remains strictly improved from `D` to `F`; the analogous statement applies if the second comparison is the strict one. ∎

A dominance certificate must provide every coordinate comparison, not just a favorable scalar aggregate or the absence of one detected bug. A false comparison is refuted by one worsened coordinate, or by equality everywhere when strictness was claimed.

### Theorem 11.2: defect, domination, and global trade-off are different

1. A defect does not imply domination. In an admissible class with profiles `(sync,margin)=(0,1)` and `(1,0)`, the first candidate has a synchronization defect but neither candidate dominates the other.
2. Domination does not imply unsoundness. Two sound candidates can have equal laws, task distinctions, synchronization, and warrant while one has a larger normalized margin.
3. Pairwise incomparability does not imply global Pareto optimality. Benefit profiles `(1,0)` and `(0,1)` are incomparable; the additional feasible profile `(1,1)` dominates both.

**Proof.** Each statement follows by applying the product order to the displayed profiles. All unspecified coordinates may be fixed equal. ∎

Accordingly an executable comparison among supplied candidates can prove “E strictly dominates D,” “D and E are incomparable,” and “D is nondominated among this supplied set.” It cannot classify every potential repair or prove global unavoidability over unlisted realizations. A global claim needs a feasible-class theorem such as Theorem 8.2.

## 12. Native-interface relativity and finite completeness

The A/L/E/U classification in the executable language is a finite, presentation-relative protocol/postcondition classification. It must be stated as such. It does not synthesize every protocol admitted by Q56's broader package semantics, prove that a coordinate display is geometrically natural, or detect all possible table encodings hidden in arbitrary constants and code.

A syntactic table-freedom check is exact for the declared prohibited operators and data dependencies. Two programs can compute the same finite function, one using lookup and one using arithmetic; their extensional transition graphs cannot establish how either program was implemented. Conversely, absence of a lookup opcode alone cannot establish any unrestricted notion of “not encoding a table”: arbitrary constants or expanded conditionals can encode a finite function. Fixing a native primitive vocabulary, data-flow contract, and resource interpretation is essential.

### Exact A/L/E/U pipeline partition

For a declared law `f`, let `Raw(f)` mean `f(m)` for every `m∈M`. Let `Legal(f)` mean `C` is nonempty and `f(c)` for every `c∈C`. A declared pipeline `P:M→C` is valid iff it is defined into `C` on every ambient state and fixes every legal state. The absent repair acts as identity only where the schema permits it; an absent local map is not a declared local protocol.

Let `NativeFree` mean the ambient expression has no `lookup`. Let `LocalFree` additionally require the local expression to have no `lookup`. Classify each law by this ordered decision:

1. If `Legal(f)` is false, assign U.
2. Otherwise, if `Raw(f)` and `NativeFree`, assign A.
3. Otherwise, if the declared local map is valid, enforces `f`, and `LocalFree`, assign L.
4. Otherwise, if `Raw(f)` or a valid declared local/repair map enforces `f`, assign E.
5. Otherwise assign U.

The empty-domain gate prevents vacuous law success from being accepted as a useful legal realization. Because all valid enforcement maps end in `C`, and every supported law holds on all `C`, they cannot silently erase a legal counterexample or break another supported law after enforcement.

**Partition theorem.** Every declared law is assigned exactly one of A, L, E, U. Its assigned tier is the first satisfied priority condition above, and its diagnostic failure lists enumerate every violating ambient input for the tested predicates and pipelines.

**Proof.** Each input satisfies or fails each finite Boolean test. An ordered decision takes at most one successful branch; the final U branch supplies exhaustiveness. Every universal test is evaluated at every state in its finite domain, and the recorded failure list is its exact complement. Retraction validity is the conjunction of total legal range and identity at each legal state. The claimed priority and diagnostics therefore follow directly. ∎

“Local” here means the declared primitive expression of this schema; no spatial support radius, rewrite calculus completeness, or uniform expression-size bound is inferred. Global `table_free` checks all specified runtime expression paths, including modalities, and is distinct from the native dependency condition used for an individual A verdict. Audit-only semantic/task oracles and law/cue predicates do not become runtime native operations merely because the auditor evaluates them.

### Exact finite typing and arithmetic

The language admits finite typed expression trees and exact rational scalars. Every evaluated arithmetic operation is exact, division-by-zero invalidates the declaration, and only the selected conditional branch is evaluated. Recursive evaluation terminates because every recursive call descends to a proper subtree. Canonical reduced rational encoding gives a unique string per rational number; the parser rejects noncanonical alternatives, floating-point tokens, duplicate JSON keys, and unknown fields. These are language-validation conditions, not inferred mathematical facts about an external application.

### Theorem 12.1: no unrestricted total absorption auditor

No total algorithm can decide whether a Boolean native law holds on every state of every computably presented infinite candidate, even when the predicate at each individual state is computable.

**Proof.** Given a program `P`, use states `n∈N` and define `p_P(n)=1` iff `P` has not halted during its first `n` steps. Computing `p_P(n)` requires only a bounded simulation and terminates. The law `∀n,p_P(n)=1` holds iff `P` never halts. A total absorption decider would therefore decide nonhalting and, by negating its answer, halting. To see that halting has no total decider, suppose `H(e,e)` decided whether program `e` halts on itself. Construct a program `D(e)` that loops when `H(e,e)` says “halts,” and halts when it says “does not halt.” Applying `D` to its own code gives a contradiction in either case. ∎

### Theorem 12.2: finite exact audit completeness

For every well-formed `q100.candidate/1` declaration whose used expressions are defined, the mathematical finite algorithms terminate and decide exactly the semantic obligations listed in `SCHEMA.md`, assuming sufficient execution resources.

**Proof.** Let `m=|M|`, `n=|C|`, and let every declared list and expression tree be finite.

1. The Cartesian product of the finite axes is finite. Evaluating the ambient and legal predicates enumerates exactly `M` and `C`. Semantic/task evaluation and grouping enumerate every reading fibre, missing or unknown label, task disagreement, and exact-coverage condition.
2. Evaluating every law and declared enforcement map on all `M`, plus the identity checks on `C`, decides the priority partition just proved. A finite AST traversal lists every prohibited `lookup` path. This is complete for that syntactic predicate.
3. Every gesture and enabled coupled edit is evaluated at every legal state, producing a finite deterministic transition/status table. Membership in `M` and `C` decides declared legality. Errors and refusals are retained as visible self-transitions, never silently turned into successful moves.
4. Breadth-first search visits at most `n` states per ordinary reachability query. It returns all reachable states and shortest ordered paths. Equality of exact initial outputs and reachable-output sets computes E0 and E1. Pair-product search visits at most `n²` pairs per trace query and decides E2 and E3 by §2. Exhaustive selection across eligible pairs yields every required adjacent-boundary certificate or proves equality of that boundary.
5. Connected components on successful edges, and then on those edges plus equal-output pairs, compute exactly the two invariant atom partitions proved in §4. Searching the finite reachable endpoint list finds every requested base-return witness or certifies its absence. Enumerating same-target source pairs detects precisely successful noninjective commands. Enumerating cue-changing edges gives the exact finite wall cuts.
6. Cue powerset enumeration is finite and yields exactly the minimal catalogue task certificates and the three-way catalogue classes. Equal-observation pair tests decide each cue's factorability through `O` and enumerate every observation failure pair. The available true-cue sets are obtained by exhaustive observation-fibre checks. Filtering the catalogue certificates by those sets yields every inclusion-minimal raw certificate by §4, and decides the four-way raw classification. The conjunction of the global factorability verdicts is exactly `cue_access_sound`. All semantic-warrant failures are state or equal-semantic-pair tests. Reachability supplies the shortest refutation for every true cue at every legal start whenever one exists.
7. Every repair square is tested on every ambient state. Each declared put is tested for every legal state and target in the finite view image; all target pairs yield the finite PutPut tests. Admissible anchor-preserving lift sets are direct finite comprehensions. The closure of finitely many valid permutations is a subgroup of a finite symmetric group and has at most `m!` elements, so group generation terminates. Exhaustive descent, orbit-compatibility, stabilizer, and orbit-admissible fixed-lift checks establish exactly the selector conclusions and their distinct symmetry diagnostics in §10. Exhaustively comparing both sides of the put-equivariance equation separately decides whether the actually declared total put is equivariant.
8. All task/state distances, grid coordinates and boundary margins, finite clearances, and signed Voronoi expressions are exact rational expressions minimized over finite sets. Their empty-set cases are specified explicitly. Enumerating every task-distinct pair decides each modality-kernel inclusion. The proofs in §7 establish the meanings of the reported quantities.
9. Each comparison coordinate is an exactly computed finite set, Boolean, integer, extended rational, or null. Applying its declared partial order decides equality, dominance, incomparability, or unavailable comparison. No search over unlisted representations is claimed.

Each enumerated universal statement is true exactly when its complete failure list is empty. Each unsuccessful existential search exhausts a finite domain. Each positive search retains a directly replayable witness. Therefore the mathematical audit is sound, complete, and terminating for the declared finite semantics. ∎

This theorem does not promise practical completion for arbitrarily large finite grids, powersets, permutation groups, or expression depths on a machine with bounded memory and runtime. Python recursion limits and other resource limits remain execution limits. A resource failure is a failed execution, not a semantic verdict that a candidate law is false or unsupported.

### Independent checking and forgery meaning

The report is a deterministic function of the validated input declaration and the canonical input digest. The standalone checker independently parses the declaration, recomputes the complete semantic result, and requires exact report equality, including all keys and diagnostic entries. Thus a changed claimed invariant, illegal drag, bogus commutation outcome, forged rational margin, or false dominance result is rejected whenever it differs from the recomputed result.

The mathematical assurance is relative to the two implementations realizing these semantics; replay results and targeted adversarial tests provide executable evidence and are recorded in the resolution and test outputs. A digest binds bytes under the specified canonicalization; it is not a proof that the supplied declaration faithfully describes some external application's undeclared implementation. No such assertion is part of this audit.

### Why the unrestricted boundary remains necessary

The finite declaration does not quantify over unlisted real points, arbitrary programs, continuous paths between sampled endpoints, or all potential improvements to a representation. Atomic finite edge legality does not establish legality of a chosen geometric interpolation. The halting theorem above rules out replacing this explicit scope by a total complete arbitrary-program auditor. Within the declared language, there is one algorithm family and no mathematical-domain selector.

## Pinned context references

[F]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md
[Q56]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q56.md
[Q58]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q58.md
[Q73]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q73.md
[Q75]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q75.md
[Q87]: https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q87.md

The linked files are commit-pinned project context. The proofs in this document, rather than the archival status labels of those files, justify the corrected theorems and executable semantics used here.
