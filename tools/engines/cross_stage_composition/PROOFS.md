# Composing carrier, proof and interaction semantics

This document proves the semantic criteria, finite interference examples, and correctness boundaries implemented by `engine.py` and independently checked by `checker.py`. `SCHEMA.md` fixes the executable finite relational/Horn/rational language. General theorems below are stated for their exact hypotheses; executable completeness is restricted to that finite language. The last section relates these definitions to carrier discovery, visual proofs and interactive repair.

## 1. A typed unified semantic record

The general semantic record permits arbitrary typed sets. The finite executable specialization fixes a finite set `W` of subject instances and finite rational ambient sets. An instance may itself be an r-tuple of elements of a many-sorted subject algebra. Thus a task `T : W -> Y` includes the earlier notation `T : A^r -> Y` without confusing an equivalence on `A` with an equivalence on `A^r`. Factorization, conjugacy, congruence, and simulation/reflection theorems below apply to arbitrary sets under their stated hypotheses. Finite antichain, Bellman, trace-refinement, and synthesis algorithms claim completeness only for their stated finite domains.

Use the record

\[
\mathcal D=(\mathcal S,\Phi,\Pi,\mathcal I,\mathcal T).
\]

Its fields have the following types.

* `S` declares the finite subject sorts, source operations/relations, and the source instances `W`. Source operation tables are specification data, not runtime carrier programs.
* `Phi` declares a finite rational ambient set `M subset Q^d`, a nonempty legal set `C subset M`, a realization `phi : W -> C`, native operations and predicates as typed expression syntax, and the required realization bridges. If `phi` is called an embedding, it is injective. A task quotient is instead explicitly a surjective map to an equivalence quotient followed by an injective realization.
* `Pi` declares finite state atoms with predicates on `M`, premises `Gamma`, a finite labelled Horn rule system, targets, and a proof policy. Every admitted rule is checked against its predicate interpretation. Its antichains are **Horn derivation supports**, not automatically complete semantic supports.
* `I` declares a total retraction `R : M -> C` with `R(c)=c` for every `c in C`; raw gestures; command statuses; transaction visibility; linked views; local view repairs; cues; display charts; quantizers; and the initial states. All memory on which commands depend is part of the state.
* `T` declares tasks, authorized semantic signatures, observation channels, paid primitive actions, action locations, rational costs, switching distances, an initial view, and any coupling fee.

This is one typed record with several maps between explicitly different sets. It is not a claim that all those sets are identical. Removing a map can remove a requested question: without the source bridge one cannot check faithful realization; without raw `M` one cannot distinguish ambient from legal validity; without primitive actions one cannot recover read cost from observations; without rule labels one cannot recover proof supports; without raw gesture states one cannot check retraction/view commutation. There is no coordinate-free uniquely smallest tuple required by the assignment. “Minimal” is therefore relative to the requested semantics and a chosen syntax.

A raw record is a candidate. It is a **Certified Diagrammatic System for a stated contract** when the supplied certificates establish every requirement of that contract. Reports also retain failed candidates and their counterexamples; a failed interactive candidate is not called a certified proof-by-dragging system merely because its carrier realizes the source.

For a native source operation `f : A_1 x ... x A_k -> A_0` and realized sort maps `phi_i`, require

\[
F(\phi_1(a_1),\ldots,\phi_k(a_k))=\phi_0(f(a_1,\ldots,a_k)).
\]

Native relations require the corresponding biconditional on every source tuple, including negative tuples. Full ambient equation absorption additionally requires each native operation to be defined and closed on its declared ambient sort and the equation to hold on every ambient assignment. Merely checking embedded source tuples does not establish ambient absorption.

## 2. Law tiers and table-freeness are different predicates

For a law predicate `ell : M -> Bool`, write

\[
\operatorname{Raw}(\ell)\iff\forall x\in M\;\ell(x),\qquad
\operatorname{Legal}(\ell)\iff C\ne\varnothing\land\forall c\in C\;\ell(c).
\]

Let `Native(e)` mean admission by the declared native grammar, including its opcode, parameter, and size conditions. It is stronger than absence of a literal lookup opcode when the grammar imposes additional restrictions. The predicate-law classifier uses the fixed-candidate priority with that explicit grammar-relative admission predicate, rather than identifying E with truth only on the source image:

1. If `Legal(ell)` fails, its tier is U.
2. Otherwise it is A if `Raw(ell)` holds and the required ambient interface is native-admitted.
3. Otherwise it is L if an admitted local enforcement map is a valid retraction/enforcer and both the required ambient and local programs are native-admitted.
4. Otherwise it is E if `Raw(ell)` holds or a valid admitted local/global map enforces it.
5. Otherwise it is U.

The global runtime table-freeness audit is separate. It checks the designated runtime expression paths; a law can retain tier A while an unrelated new runtime program makes that audit fail. In the executable profile the audited fields are exactly the construction/native interface and selected retraction described in `SCHEMA.md`. A cue outside that grammar is not automatically an additional audited path unless the schema designates it.

For equation laws the executable profile distinguishes two interpretations. The **raw native operation** is `F` on `M`. The **legal operation executed with repair** is `F_C=R composed with F` on legal arguments. `law_checks.raw` and the A branch concern the first interpretation. `law_checks.legal` and the interactive `normalized_laws` obligation concern the second. A valid retraction can change the second operation even though the raw ambient equation stays absorbed. Applying the fixed-candidate single-predicate priority to one interpretation does not identify it with the other interpretation. When A fails, the implemented L/E branches require legal validity under the selected normalized operations and classify the enforcer's syntax as native or external.

For clarity, the executable branch predicates, including failed candidates, are exactly these. Write `N` for required native-interface admission, `Closed` for raw-operation totality/closure, `Rok` for validity of the selected retraction, `RN` for its native admission, and `Legal_R` for its normalized legal-law check. Then A is `M nonempty and C nonempty and Raw and N and Closed`. If that fails, L is `C nonempty and Legal_R and Rok and N and RN`; E is `C nonempty and Legal_R and Rok and not(N and RN)`; all other cases are U. This is the stated finite adapter. The general fixed-candidate raw-but-nonnative E branch is not silently used to certify an invalid native realization. Construction admission, `N`, and `RN` together form the separate executable `table_free` field.

**Theorem 2.1 — exact tier-A preservation.** Suppose `ell` has tier A in `D`, and a typed transformation gives target predicate `ell'`, ambient set `M'`, legal set `C'`, and ambient program `e'`. It preserves tier A for this law if and only if

\[
C'\ne\varnothing,\quad \forall c\in C'\;\ell'(c),\quad
\forall x\in M'\;\ell'(x),\quad \operatorname{Native}(e').
\]

**Proof.** These are exactly the priority classifier's legal-validity gate and tier-A branch. If any conjunct fails, that branch cannot return A. If all hold, it returns A before considering enforcement maps. Because `C' subset M'`, the legal universal conjunct is redundant once nonemptiness and raw truth are separately known, but retaining it makes the classifier correspondence explicit. ∎

Here `e'` denotes the required interface programs collectively, so its admission predicate includes every designated native dependency. This statement presupposes a well-typed realization. For a native equation, `Raw` means universal equation truth under its closed, total native operations. Source equation truth and the operation-realization bridges are separate required conjuncts for claiming source-law absorption; they are established before comparing that absorption profile.

All exact tier preservation claims are consequently decidable by evaluating the priority classifier on both sides. A semantic commutative square alone cannot prove lookup-freeness: syntax is additional input.

**Proposition 2.2 — table-freeness is intensional.** There is no test of a program's finite input/output function alone that decides whether its syntax uses an external table evaluator.

**Proof.** On `{0,1,2}`, the native expression `x(2-x)` and the external table `[0,1,0]` denote the same retraction. The first is admitted by the probe's native grammar and the second is not. An extensional test receives identical functions for both and therefore cannot distinguish their syntax. This is the actual comparison in `probes/07_external_enforcement.json`. ∎

This does not establish a universal notion of geometric intrinsicness. If the grammar permits arbitrarily large numeric literals and powerful digit extraction, an arithmetic literal may encode a source table. The certified property is the stated syntax/parameter/size contract, not the unknown historical origin of constants.

**Proposition 2.3 — fixed legal validity survives retraction replacement.** If `M`, `C`, the law interpretation, and native programs remain fixed, replacing one valid retraction by another cannot falsify any predicate true on every legal state. It cannot alter `Raw(ell)` or the ambient interface's native admission, so it cannot downgrade a tier-A law.

**Proof.** Every replacement output belongs to `C`; every state of `C` satisfies the predicate. The raw set and program used by the A classifier have not changed. ∎

Changing the local/global enforcement declaration can alter L/E classification. Changing a view or cue can alter read cost. A proof premise or invariant that is true only on some legal states can be lost after retraction replacement; §10 gives the required witness.

### 2.4 Raw absorption does not imply absorption after operation normalization

Let `M={00,10,01,11}`, `C={00,10,01}`, and let `F` be coordinatewise Boolean maximum. It is associative on `M`. The retraction fixing `C` and sending `11` to `00` gives legal operation `a star b=R(F(a,b))`. Put `a=10` and `b=01`. Then

\[
(a\star a)\star b=00,\qquad a\star(a\star b)=10.
\]

Indeed `a star a=a`, `a star b=00`, and `a star 00=a`. Thus the normalized operation is not associative. Both computations use legal inputs and legal outputs. A singleton source algebra, with its sole element realized at `00` and every legal point decoding to that source element, satisfies the finite source-realization bridge. Consequently checking the canonical source image alone would miss this legal-state failure. The raw A law is still true; the changed normalized operational law fails the separate interaction obligation.

## 3. Typed transformations and the actual invariant group

A general transformation is a record of typed maps, not necessarily an isomorphism. Its maps include the state map `h`, a source-instance map if the subject changes, atom/axiom translations, query translations or simulation data, and command translations. The source-realization square must commute. Every preservation assertion is an additional checked property of that record.

### 3.0 Partial maps and composition

For fixed compatible signatures, a partial state map is `(U,h)` with `U subset M` and `h:U->M'`. Each operation or transition square is required on its explicitly retained domain. If a transformation claims to retain an entire operation/command fragment, `U` must be closed under that fragment and its images must satisfy the matching target-domain conditions. A jump cut is such a restriction; it cannot silently retain a claim quantified over points that it removed.

Compose `(U,h):M partial->M'` and `(V,k):M' partial->M''` by

\[
(V,k)\circ(U,h)
=\bigl(\{x\in U:h(x)\in V\},\;k\circ h\bigr).
\]

The identity is `(M,id)`. Domains of either association of three maps are exactly the points at which all three successive values are defined, and their values are equal by function composition. Thus identities and associativity hold. Retained commutative squares compose: for example,

\[
khF=kF'h=F''kh
\]

on every typed retained argument tuple. The same calculation applies to retractions, atoms, and gestures. Operation closure of the composite domain follows from closure of `U,V` and the operation square for `h`.

Atom/axiom maps and observation/command translations compose alongside the state map. This defines a category of the stated partial semantic morphisms. Proposed maps that fail a required square are recorded as failed proposals, not admitted morphisms. A partial morphism only transfers assertions on its retained domain. Whole-source preservation additionally requires all intended source images, proof-domain instances, and visible reachable states to be retained; whole-ambient preservation requires the relevant coverage or model-conservativity condition below.

For invertible chart transport, choose a bijection `h : M -> M'` and set

\[
C'=h(C),\quad \phi'=h\phi,\quad
R'=hRh^{-1},\quad G'_g=hG_gh^{-1},
\]

\[
p'=p h^{-1},\qquad \pi'_i=\pi_i h^{-1},\qquad
F'=hF(h^{-1},\ldots,h^{-1}).
\]

Transport each query without changing its cost, active-view behavior, or root fee. Transport proof rules and labels bijectively.

**Theorem 3.1 — conjugacy preservation.** This transport preserves source realization, native closure and equations, predicate truth, legal and raw validity, proof derivability/supports, retraction and view commutation, visible traces up to the declared output renaming, and exact reader cost. It also preserves lookup-free status if the actual target syntax lies in the same admitted grammar.

**Proof.** Operation preservation follows by cancelling adjacent `h^{-1}h`; equation terms satisfy `t'(h x)=h(t(x))` by term induction. Predicate truth follows from `p'(h x)=p(x)`. Retraction and transition diagrams follow by the same cancellation. Horn derivations transport node by node, and the inverse transport reflects them. Paid policies transport node by node with equal branch partitions and edge costs. The inverse gives equality of optima. Syntax membership is not a consequence of those equalities and is checked separately. ∎

An invertible rational affine chart is an example when the grammar is closed under the required affine maps and inverses. Holding predicate and operation formulas fixed instead of transporting them requires automorphisms of that fixed interpretation.

**Theorem 3.2 — robust absorption invariant group.** Let a declared group `G` act on a state universe `Omega`; let `B_ell={x:ell(x)}` be the truth set of each retained law. Then

\[
G_{\rm abs}=\{g\in G:\;g(B_\ell)=B_\ell\text{ for every retained }\ell\}
\]

is exactly the group of transformations preserving every retained law on every subset of `Omega`, and hence preserving every tier determined by the transported ambient/legal subsets when syntax conditions are held fixed.

**Proof.** Setwise stabilizers are subgroups; their intersection is a subgroup. If `g(B_ell)=B_ell`, then `ell(gx)=ell(x)` for every `x`, so universal truth is preserved on every subset. Conversely, preservation on every singleton `{x}` gives `ell(gx)=ell(x)`; bijectivity then gives equality of truth sets. ∎

To preserve the complete native interpretation, include operation graphs and retained primitive relations among the relations stabilized. This gives the automorphism group of that interpretation. The group for a selected law vocabulary can be larger.

**Why a fixed candidate's profile need not define a group.** Let `G=S_3`, let its state universe be `{1,2,3}`, use ambient subset `{1}`, and let the sole law have truth set `{1,2}`. Both permutations `(12)` and `(23)` preserve truth on the initial subset. Their composition `(23)(12)` sends `1` to `3` and does not. Therefore the transformations preserving one candidate's current Boolean law profile need not be closed under composition. Quotients, retractions, and cue strengthenings are not invertible in general and belong to the transformation category, not to an invariant group.

## 4. Exact reader cost, including switching

The abstract reader instance set is `X`. In the executable schema, `X=C`, the set of **all legal points**, with task `T_C(x)=T(decode(x))`; it is not restricted to canonical source images. Thus every extra legal point that decodes to a source class participates in the reader proof. For nonempty knowledge set `S subset X` and active view `v`, each paid action `a` has a deterministic result `a(w)`, a view `v_a`, and rational cost `c_a >= 0`. It is admitted only if it is profile-enabled and factors through its declared local view observation on all relevant instances. Let `delta` give nonnegative switching distances satisfying the triangle inequality and zero diagonal, and let `f` be the one-time coupling fee. These distances may be asymmetric, and different views may have zero distance.

Write `S[a=z]={w in S:a(w)=z}`. An action is informative on `S` when at least two such sets are nonempty. Define

\[
D(S,v)=\begin{cases}
0,&T\text{ is constant on }S,\\[2mm]
\displaystyle\min_{a\text{ informative on }S}
\left(\delta(v,v_a)+c_a+\max_zD(S[a=z],v_a)\right),&\text{otherwise},
\end{cases}
\]

where an empty minimum is infinity. Then `C_P=f+D(X,v_0)` under the pinned fee convention. The executable profile takes `f` from optional `reader.coupling_cost` (default zero), uses the distinguished initial context `@start`, permits nonnegative primitive costs, and replaces input switching edges by their all-pairs shortest-path distances. Those distances satisfy the triangle inequality needed below. The coupling fee is charged even when the task is constant.

**Theorem 4.1 — Bellman exactness.** `D(S,v)` is the minimum worst-case cost of a correct deterministic adaptive reader from `(S,v)`.

**Proof.** Induct on `|S|`. A constant task requires no read; zero is a lower bound because all costs are nonnegative. A correct reader for a nonconstant task must eventually perform an informative action. Any preceding noninformative actions give no knowledge. Delete them and move directly to the first informative action: the switching triangle inequality and nonnegative primitive costs make this no more expensive, and the first informative action establishes the same next active view. For that first action `a`, an adversary can choose the output fiber with maximal continuation cost. Every nonempty fiber has smaller cardinality, so the inductive lower bound is the displayed alternative. Conversely choose a minimizing action and the inductively optimal continuation for each fiber. This constructs a reader attaining the alternative. If no informative action exists, every possible transcript is compatible with two task values, so no correct reader exists. ∎

This proof covers zero-cost informative actions. It does not require an acyclic positive-cost graph because knowledge-set cardinality strictly decreases at every retained step.

**Theorem 4.2 — sharp preservation and a structural sufficient criterion.** A transformation preserves the exact root read cost iff its two independently verified Bellman root values, including fees, are equal. A bijection of subject instances, task labels, active views, and paid actions that preserves each action partition, action cost, switching distances, initial view, and fee is sufficient, but not necessary, for that equality.

**Proof.** The iff follows from Theorem 4.1. Under the structural condition every alternative in the recurrence corresponds to an equal alternative; induction on subset cardinality proves equality at all paired knowledge states. It is not necessary: adding an unused duplicate action changes the action set while leaving every optimum unchanged. ∎

A selected policy alone proves an upper bound. A Bellman certificate must also account for every enabled alternative to certify the lower bound. Root equality can occur even when some non-root values, primitive partitions, or observations change.

An equivalent certificate makes the iff operational. If the source optimum is a finite rational `c`, exact preservation holds iff the target has both (i) a correct policy of total cost at most `c`, and (ii) lower-bound values `L(S,v)` with `f'+L(X',v_0')>=c`, value at most zero on task-constant states, and, for **every** informative action,

\[
L(S,v)\le\delta(v,v_a)+c_a+\max_z L(S[a=z],v_a).
\]

Induction on subset cardinality proves `L<=D`; hence the two certificates sandwich the target optimum at `c`. Necessity follows by choosing an optimal policy and the exact Bellman values. If the source optimum is infinity, preservation is equivalent to the target's full enabled-query tuple failing `ker P subset ker T`, by Theorem 4.3. Thus the iff can be independently verified without treating observation equality as a cost argument.

**Counterexample to observation-kernel sufficiency.** Let `W={00,01,10,11}` and let the task be parity. Two unit-cost bit queries have exact worst-case cost 2: either first bit leaves both parity values possible, and the second bit suffices. One unit-cost query returning the entire ordered pair has cost 1. The aggregate observation in both systems is injective and has the same kernel. Thus equal aggregate observation kernels do not imply equal read cost.

Even an invertible affine display chart can alter the cost of coordinate primitives if the primitives are not transported. On worlds `{(0,0),(0,1),(1,0)}` with task `T(x,y)=x`, reading old coordinate `x` costs one. After the shear `(u,v)=(x+y,y)`, suppose the permitted unit-cost actions are the displayed coordinate reads `u` and `v`. Reading `u` leaves worlds `(0,1),(1,0)` unresolved; reading `v` leaves `(0,0),(1,0)` unresolved. Thus every first action has an unresolved branch, and two reads are necessary and sufficient. The complete coordinate observations remain injective. This is why chart invertibility is not itself a reader-cost certificate.

Adding observations or enriching a view preserves old query measurability if the old view is a projection of the enriched view. If all old paid actions, costs, switching routes, and fees remain available, old policies remain executable, so enrichment cannot increase the optimum. It preserves the optimum exactly when the target Bellman value does not decrease. An enrichment with changed costs or a different primitive policy has no such monotonicity guarantee.

**Theorem 4.3 — finite reader existence.** Let `P` be the tuple of all enabled measurable primitive results. Then a finite correct reader exists iff `ker P subset ker T`.

**Proof.** If two worlds have the same result for every action and different task values, they produce the same transcript under every adaptive policy. Conversely, querying all finitely many actions determines the `P` class and hence the task whenever the kernel inclusion holds. ∎

The observation tuple can distinguish more than the paid primitive language. Therefore observation adequacy by itself need not imply a finite reader.

## 5. Quotients: factorization, congruence, and negative instances

Let `theta` be an equivalence on a subject sort `A` and `q:A->A/theta` its quotient.

**Theorem 5.1 — exact descent.**

* An r-ary task descends iff coordinatewise `theta^r subset ker T`.
* An n-ary operation `f` descends iff `a_i theta b_i` for all `i` implies `f(a_1,...,a_n) theta f(b_1,...,b_n)`.
* A retained n-ary relation descends with truth and falsity preserved iff its truth value is unchanged under every coordinatewise `theta` replacement.
* A state predicate `p` descends through a state quotient `q` iff `ker q subset ker p`.

**Proof.** In each case the proposed quotient value is defined by choosing representatives. The stated condition is precisely independence from those choices. If a descended map exists, equal quotient inputs must give equal results, which proves necessity. ∎

Congruence of operations alone does not preserve all Horn implications. Let an algebra have states `{0,1,2}`, unary operation `f(0)=1, f(1)=0, f(2)=0`, and quotient classes `{0,1}` and `{2}`. This is an operation congruence. The original algebra satisfies `f(x)=x -> x=y` for all `x,y`, because `f` has no fixed point. The quotient fixes the first class, so choosing `x=[0]`, `y=[2]` falsifies the implication. New equalities in a quotient can make an implication's antecedent true. To retain a proof by direct semantic descent, every atom/guard actually used needs the specified reflection property, or an independent target proof is required.

Requiring the entire equality relation on `A x A` to reflect through `q x q` would force `q` injective. Nontrivial quotients therefore preserve a declared retained predicate vocabulary, rather than every possible equality assertion.

## 6. Premise-driven Horn provenance and exact support preservation

Let `At` be finite atoms, `Lambda` finite ambient-axiom labels, and `Gamma subset At` the supplied premises. A rule is `(body, head, support)` with finite `body subset At` and `support subset Lambda`. For each carrier and tier policy, disable rules whose labelled ambient obligations are not certified at the required tier. For `B subset Lambda`, `Cl_B(Gamma)` is the least set extending `Gamma` and closed under enabled rules whose support is a subset of `B`.

A legal derivation DAG starts only from supplied premises or admitted zero-body rules. Each noninitial node uses a declared rule and already available body nodes. No target atom is inserted into the premise set. Semantic soundness requires each used rule to be valid under the relevant axiom interpretations and each expression/guard used by its nodes to be defined on the admitted proof domain.

For target `q`, define

\[
\mathsf{Supp}(q)=\operatorname{Min}_{\subseteq}
\{B\subseteq\Lambda:q\in\operatorname{Cl}_B(\Gamma)\}.
\]

This is the antichain of all inclusion-minimal Horn derivation supports. Distinct supports of different cardinality can both be required. Neither `min |B|` nor one selected proof reconstructs this antichain.

**Theorem 6.1 — derivation soundness.** If every premise holds on a state, every enabled labelled obligation used by a derivation holds there, and every rule is semantically valid there, its target holds there.

**Proof.** Induct on a topological order of the finite DAG. Premise nodes hold by assumption. For a rule node, all body nodes hold by induction and its support obligations hold by assumption; validity of that rule gives its head. ∎

**Theorem 6.2 — support-antichain preservation iff.** Let `sigma:Lambda->Lambda'` be a bijection, and pair premises and target atoms by an atom translation. Then

\[
\mathsf{Supp}'(q')=\{\sigma(B):B\in\mathsf{Supp}(q)\}
\]

iff, for every `B subset Lambda`,

\[
q\in\operatorname{Cl}_B(\Gamma)
\quad\Longleftrightarrow\quad
q'\in\operatorname{Cl}'_{\sigma(B)}(\Gamma').
\]

**Proof.** Horn derivability is monotone in the enabled-label set. Every true label set has a minimal true subset because the label lattice is finite. Consequently its truth set is exactly the upward closure of its minimal antichain. Equal translated antichains give equal truth sets, and equal truth sets give equal minimal elements. ∎

A one-way proof translation establishes only forward derivability. It allows a target system to acquire smaller or incomparable new supports. A useful sufficient condition for equality is both proof simulation and proof reflection for every label subset. Directly verifying the finite biconditionals is the sharp target-specific test; whole-calculus isomorphism is not necessary.

### 6.3 Semantic warrant, nonvacuity, and model conservativity

For a general proof policy, let `B` be an axiom subset and let `Inst_D(B)` be the premise-instance domain required by that policy. A semantic existential-output claim may restrict this to well-formed premise instances; a fixed-DAG totality claim must retain its whole declared raw premise base. Let `Good_D(B,x)` express the chosen **instancewise** obligation: existence of a well-formed output satisfying the semantic conclusion, or total validity of a specified fixed DAG on instance `x`. These are different predicates; no one is substituted for another. Define

\[
\operatorname{Cons}_D(B)\iff\operatorname{Inst}_D(B)\ne\varnothing,
\]

\[
\operatorname{Bad}_D(B)=\{x\in\operatorname{Inst}_D(B):\neg\operatorname{Good}_D(B,x)\}.
\]

The exact theorem-validity test is `Bad_D(B)=empty`; the nonvacuous warrant test additionally requires `Cons_D(B)`. Therefore a translation preserves the complete validity/nonvacuity profile iff, for **every** relevant axiom subset, the two instance sets agree on emptiness and the two counterexample sets agree on emptiness. This is a sharper assertion than preserving the fully enabled theorem, and it is not implied by preserving one DAG.

A structural sufficient certificate is a total surjection

\[
h_B:\operatorname{Inst}_D(B)\twoheadrightarrow
\operatorname{Inst}_{D'}(\sigma B)
\]

with `Good_D(B,x)=Good_D'(sigma B,h_B(x))`. It preserves nonemptiness in both directions; it preserves existence of a bad instance by mapping one forward or lifting one backward. Consequently it preserves every validity and consistency test. A forward map alone can miss target counterexamples; a quotient that removes source counterexamples without reflecting `Good` can introduce new weaker supports. For existential-output semantics, the `Good` equality requires output witnesses to map forward and lift backward. For fixed DAG semantics it requires every partial constructor's definedness and every admitted branch to be transported, not merely equality of the final term after cancellation.

A bounded-policy theorem has a different quantifier order. For admitted DAG family `Policy_D(B)` define

\[
\operatorname{PolicyValid}_D(B)
\iff\exists d\in\operatorname{Policy}_D(B)\;
\forall x\in\operatorname{Inst}_D(B)\;
\operatorname{Good}_D(B,d,x).
\]

The chosen DAG may depend on `B`, but it must work for **every** instance of that premise domain. This is not `forall x exists d`. Its sharp preservation criterion is equality of the two displayed Boolean policy-validity predicates, and equality of nonvacuity, for every relevant `B`. Equivalently, source and target agree on whether some admitted DAG has an empty bad-instance set. For a finite policy family, failure is certified by one bad instance for every admitted DAG.

The surjective model transport above supplies policy preservation when accompanied by a bijection of admitted DAG families with pointwise `Good` reflection. More generally, forward translation of every source DAG and reflection of every target DAG suffices. Forward translation alone proves one direction; it does not exclude new target proofs and new smaller supports. These extra conditions prevent silently allowing a different proof to be chosen for each individual instance.

In the executable Horn fragment, a particularly simple sufficient criterion is a surjection of raw state sets reflecting every atom used by the proof policy, including definedness, together with identical translated rules and labels. Every ambient implication is then enabled on the source iff it is enabled on the target, so closure and supports agree. Premise nonvacuity is checked separately on legal states. Every legal atom agrees with its decoded source atom, and canonical images exist; hence valid realizations preserve the existence of a legal premise instance whenever the source premise interpretation is unchanged.

If validity is monotone but nonempty-model consistency is not, the family of **consistent valid** supports need not be upward closed. Its minimal antichain alone therefore need not determine its full validity predicate. Theorem 6.2 applies to positive Horn derivation supports; a semantic-policy comparison must retain the validity/consistency tables or prove a suitable consistency hypothesis.

**Specific-DAG preservation is separate.** A particular translated DAG survives iff its translated premises are admitted, each node's partial expressions remain defined on the required domain, each translated rule instance is admitted, its support labels remain enabled, and its conclusion is the translated target. This can be checked node by node. Even if that DAG survives, the minimal antichain can change: source rule `p --{a}--> q` has support `{{a}}`; adding target rule `p --{}--> q` leaves the old DAG legal but changes the target antichain to `{empty}`. Conversely, replacing an intermediate atom/rule chain with a different chain using the same labels can preserve the antichain while eliminating the original DAG.

**Antichain computation.** Give every premise the antichain `{empty}` and other atoms the empty antichain. Repeatedly propagate a rule by taking all unions of one support from every body atom and the rule's own labels, union these with the current head supports, and remove every strict superset. The process terminates because only finitely many subsets of `Lambda` exist. Its result equals the definition above: each propagated support has a derivation by construction; conversely induction on any derivation puts some subset of its support in the computed antichain. Thus the upward closure agrees with all derivable label sets, which determines the minimal antichain.

The executable profile assigns each Horn rule its singleton axiom label. A rule is enabled precisely when its implication is defined and true on every raw point. This is the singleton-label specialization of the definition above. This uses positive Horn derivation provenance. If supports are instead defined by semantic model validity plus nonempty-model consistency, the consistency predicate must be stored separately: requiring consistency can destroy upward closure. Nothing here asserts completeness for unrestricted geometric entailment or a geometric cover policy.

### 6.4 Antichain algebra

For finite label antichains `A,B`, define

\[
A\oplus B=\operatorname{Min}(A\cup B),\qquad
A\otimes B=\operatorname{Min}\{a\cup b:a\in A,b\in B\},
\]

with `0=empty` and `1={empty}`. If `Up(A)={S:there is a in A with a subset S}`, then

\[
\operatorname{Up}(A\oplus B)=\operatorname{Up}(A)\cup\operatorname{Up}(B),
\]

\[
\operatorname{Up}(A\otimes B)=\operatorname{Up}(A)\cap\operatorname{Up}(B).
\]

For the second equality, `S` extends a union `a union b` iff it extends both `a` and `b`; deleting strict supersets does not change upward closure. An antichain is uniquely determined by its upward closure. The laws of union and intersection consequently prove associativity, commutativity, distributivity, idempotence, and the stated identities for these operations. Alternative proofs use `oplus`; all premises of a rule use `otimes`. Retaining only one smallest local support is invalid: with alternatives `{a}` or `{b}` at one premise and mandatory `{b}` at another, choosing `{a}` locally loses the globally minimal union `{b}`.

## 7. Linked views, cues, and exact factorization

**Theorem 7.1 — view-repair factorization.** For `R:M->C` fixing `C` and `pi:M->V=pi(M)`, a deterministic local repair `r:V->pi(C)` with `r pi=pi R` exists iff

\[
\ker\pi\subseteq\ker(\pi R).
\]

**Proof.** Necessity follows by applying `r` to equal view values. For sufficiency define `r(v)=pi(R(x))` for any `x` with `pi(x)=v`. The kernel inclusion makes this independent of the chosen `x`; its value belongs to `pi(C)`. For `v=pi(c)` with `c in C`, choose `x=c`; then `r(v)=pi(c)=v`, so it is a view retraction. ∎

For different raw/legal projections, replace `pi R` with `pi_legal R` and the input kernel with `ker pi_raw`.

**Theorem 7.2 — least repair-stable enrichment for fixed R.** Let `e=(pi,pi R)`. Then the local repair `(v,w)->(w,w)` commutes with `R`. Every enrichment `j` from which both `pi` and `pi R` can be recovered factors onto `e`. Equivalently `ker e=ker pi intersect ker(pi R)` is the coarsest equivalence refining `ker pi` that permits the required repaired output.

**Proof.** Since `R R=R`, `e R=(pi R,pi R)`. If `pi=a j` and `pi R=b j`, then `e=(a,b)j`. ∎

This is minimality by factorization, not by dimension, expression size, or read cost. Its additional coordinate becomes a paid primitive or visible cue only if the specification says so. Arbitrary further refinements still need repair-stability if their full enriched outputs must commute.

**Theorem 7.3 — greatest warranted observable strengthening.** For initial cue predicate `P`, intended meaning `B`, and observation `O`, the greatest predicate `Q` satisfying `Q subset P intersect B` and observability through `O` is

\[
Q_{\max}=\{x:O^{-1}(O(x))\subseteq P\cap B\}.
\]

An exact observable cue equal to `B` exists iff `ker O subset ker 1_B`; if it must strengthen `P`, additionally `B subset P` is required.

**Proof.** Observable predicates are precisely unions of complete observation fibers. Every admissible such fiber must lie in `P intersect B`; taking all of them gives the greatest admissible union. Equality to `B` is possible precisely when `B` itself is a union of fibers. ∎

The empty cue can satisfy one-way warrant while violating required coverage or discrimination. One-way `cue -> meaning` and two-way exactness are distinct contracts.

### 7.4 Exact viewport adequacy and margin

For the executable viewport, a display map `d:C->Q^k` must take values in `[0,1]^k`. With `b` bins per axis, the cell of `0<=y<1` is `floor(by)` and the cell of `y=1` is `b-1`. Write `q_b` for coordinatewise quantization. A task can be recovered from the viewport iff

\[
\ker(q_b d)\subseteq\ker T_C.
\]

**Proof.** Equal cells must determine equal task values; if they do, define the task on a cell by choosing any legal point rendered there. Independence from that choice proves sufficiency. ∎

This is the exact criterion, not a sufficient distance bound. For one displayed coordinate let

\[
\gamma_b(y)=\min\bigl(\{y,1-y\}\cup
\{|y-j/b|:1\le j<b\}\bigr).
\]

The candidate margin is the minimum over all displayed legal coordinates. It is rational; it is negative for an out-of-range point and zero on any bin or viewport boundary. If the margin is positive, every perturbation of all coordinates with L-infinity norm strictly smaller than that margin stays in the same viewport cells. Each boundary is at distance at least the margin, so no such perturbation crosses one. Zero margin does not imply an existing task collision: two different task values can occupy distinct cells while one is exactly on a boundary.

The selected chart is only a display map in this schema. Therefore changing it leaves raw predicates, native operations, and static Horn implications unchanged. It can change viewport adequacy, margin, visible traces, and any primitive that reads display coordinates. A singular chart may be admitted as a candidate but is not an invertible semantic coordinate transport. Evaluating every offered rational chart gives an exact result over those options; the capacity obstruction below additionally quantifies over all charts satisfying that same cell-capacity contract.

## 8. Proof-to-interaction compilation: exact safety and no accidental cues

Let a command machine record every visible state and command status. A command may be a transaction whose raw intermediate states are hidden, or may expose some prefixes; this choice is part of the input semantics. Let `H` be its reachable visible states from the declared initial states. Let `V` be the conjunction of proof premises, guards/definedness requirements, and the protected proof invariants. A forward-persistent invariant `p` requires `p(x) -> p(y)`; an equality invariant requires `p(x)=p(y)` on each admitted transition. These are distinct tests.

**Theorem 8.1 — exact compilation safety.** A fixed compiled proof is safe on all declared executions iff every initial state satisfies its proof-domain obligations and every reachable visible execution state satisfies the required premises, guards, and invariants, with every executed rule/constructor defined. Equivalently, a violation has a finite visible execution prefix ending at a failed obligation. If the compiler promises closure from every state satisfying `V`, this is equivalent to the local condition that every enabled visible transition from `V` ends in `V`, together with totality/status conditions.

**Proof.** Necessity is immediate from the meaning of safety. For sufficiency, every execution prefix ends at a state in `H`, and the hypothesis supplies the obligations at that state. The derivation-soundness theorem then applies whenever a conclusion is presented. The all-`V` local version implies the property by induction on prefix length; conversely a failed edge gives a one-step counterexample when every state of `V` is an allowed initial state. ∎

Checking all legal states can be a stronger sufficient test when only some are reachable. Checking only transaction endpoints is insufficient when the raw prefix is visible.

### Accidental cues require a declared semantic comparison

Let `X_obs` be the declared domain of observational comparisons, `K:X_obs->Kvals` the authorized semantic signature, and `O:X_obs->Obs` the **complete declared visible output**, including any visible phase/status information. It is mathematically impossible to decide an unspecified “accidental” relation; `K` determines which distinctions are authorized. The executable profile compares starts from every legal point, so `X_obs=C`, even when proof safety starts from a smaller selected initial set. This observational domain is not silently restricted to the proof's reachable states.

**Theorem 8.2 — static factorization iff.** The visible output exposes no distinction beyond `K` iff

\[
\ker K\subseteq\ker O,
\]

equivalently iff a function `o:K(X_obs)->Obs` exists with `O=o K`.

**Proof.** This is the representative-independence argument of Theorem 5.1. ∎

This requirement points in the opposite direction from task adequacy `ker O subset ker T`. Requiring both means that visible distinctions stay within the authorized semantics while retaining the task distinctions. Cue warrant alone does not imply the first kernel inclusion.

**Theorem 8.3 — exact trace criterion for deterministic finite interfaces.** For a deterministic, status-totalized command machine, let `x approximately y` mean equality of output/status traces for every finite command word. A command emits a finite word of all its visible intermediate observations, its terminal observation, and its status. It is the greatest relation satisfying:

1. `O(x)=O(y)`;
2. for each command, the entire emitted visible word and status agree and the successor states are again related.

No accidental command-dependent cue relative to initial signature `K` exists iff `ker K subset approximately`.

**Proof.** Trace equality gives initial-output equality. For any first command, its emitted word/status and every continuation trace must agree, proving the successor condition. Conversely initial-output equality and recursive emitted-word/successor agreement imply equality of the trace for a word by induction on its length. Taking the greatest such relation gives exactly trace equality. The final iff is the definition of trace factorization through `K`. ∎

Finite partition refinement computes this relation. A stronger local condition is that each emitted word/status and each successor's `K` value be constant on `K` fibers; together with initial-output factorization it is necessary and sufficient for a deterministic quotient machine on `K(X_obs)`, when the compared state domain is transition-closed. That quotient condition is sufficient for trace factorization, but **not necessary for trace factorization alone**: `K` can retain distinctions that no output ever reveals. Keep these assertions separate. The observation vocabulary is the one declared by the interaction schema; a separate paid reader action or an undeclared rendering channel is not silently added to that vocabulary.

### Simulation and reflection

A map `h` between nondeterministic command machines is a forward simulation when every source edge has a corresponding target edge. It reflects target steps when every edge from an image state lifts to a source edge with the stated target image. If target initial states lift, step reflection lifts every target trace; if a protected predicate satisfies `V'(h x)=V(x)`, source safety implies target safety. Forward simulation alone does not suffice: the target can have additional bad transitions. Forward simulation plus reflection, observation commutation, and exact initial-set coverage `h(I)=I'` gives equality of trace behavior. These conditions compose by composing their lifts; they are structural sufficient conditions for transfer, while Theorems 8.1–8.3 give the exact property-specific finite tests.

### 8.4 Tier-qualified compilation theorem

Fix the compiled proof, its declared proof domain, its complete visible trace vocabulary, and the invariant predicates for which an A/L absorption claim is requested. The compiler satisfies the contract “sound proof execution, no accidental cues, and every designated invariant at A or L” iff all three following tests hold:

1. Its premise/guard/definedness and visible-state obligations satisfy Theorem 8.1, including all visible prefixes and the actual normalized operations.
2. Its traces satisfy `ker K subset approximately` from Theorem 8.3, and every declared cue satisfies its one-way or two-way meaning contract.
3. Every predicate asserted as an absorbed invariant passes its A or L branch of the declared grammar-relative classifier on the stated raw/legal proof domain.

**Proof.** Necessity follows separately from the three clauses of the contract. For sufficiency, the first test makes the fixed derivation applicable at every visible execution state; induction through the proof DAG gives its conclusions. The second test gives semantic cue warrant and equality of every authorized-equivalent trace. The third supplies the claimed ambient/native-local tier, rather than inferring that tier from mere execution safety. ∎

These are concrete finite tests in the executable specialization: reachability and term evaluation; deterministic trace refinement and finite implications; raw/legal universal law checks and syntax admission. Their conjunction is sharp because failure of any conjunct falsifies the corresponding promised clause.

Reachability safety alone is not an A/L certificate. In §10.2, the premise `x=0` is false at legal state 1, so it is not a globally L-enforced predicate on `C={0,1}`. It is preserved on the specified initial-state execution domain under the safe compiled transaction. The ambient implication `P->Q` remains A; premise survival is a separate transition obligation. A claim that a premise itself has tier A or L on a **guarded proof domain** must declare that domain and its admitted enforcement syntax explicitly; silently deleting the other legal states does not prove a global claim.

More precisely, a guarded compilation contract supplies a raw domain `M_G` and legal domain `C_G` by declared admitted predicates, a stated subject/premise domain whose canonical realizations lie in `C_G`, and an enforcement map `R_G`. It must establish:

* `C_G` and the intended initial/premise-instance domain are nonempty;
* `C_G subset M_G`, every intended premise instance is retained, and the retained native operations and proof constructors are total and closed on their stated guarded argument domains;
* `R_G:M_G->C_G` is total and fixes every `c in C_G`;
* every accepted transaction has its raw prefixes in `M_G`, every visible prefix in `C_G`, and its final repaired state in `C_G`; refusal leaves the state unchanged;
* the guarded atom interpretations, source bridges, and premises remain valid on precisely the domain claimed by the proof.

For an invariant `v`, its A branch additionally requires its native interpretation to hold on every `M_G` point. Its L branch requires truth on every `C_G` point and native admission of the enforcing map/interface. A legal equation is evaluated under the actual normalized operations. These checks supply the anti-vacuity, closure, and admitted enforcement hypotheses of the tier-qualified theorem. Selecting the reachable states after running a program and calling that set an ambient domain proves none of those syntax or domain obligations.

In the delivered executable adapter, `proof_invariants` is a **safety** certificate. To require a designated invariant at A/L, declare it as a law and set its minimum accepted tier to L (or A). If it is conditional, declare the guarded source/domain and its native enforcement explicitly, or declare the guarded implication as the law while separately checking premise preservation. The law/source check rejects a purported unconditional subject law that is false on some declared source state. The compiler's tier-qualified guarantee is conditional on these explicit law/domain checks; probe 3 does not silently claim global tier L for its premise or conclusion predicates.

## 9. Epistemic levels

Use the pinned definitions: E0 compares initial observations; E1 adds the set of observations reachable under successful ordinary commands; E2 compares every ordinary-command trace including statuses; E3 compares every trace with coupled edits also admitted. Then

\[
\sim_3\;\subseteq\;\sim_2\;\subseteq\;\sim_1\;\subseteq\;\sim_0.
\]

**Proof.** Equality of the larger trace language implies equality on the smaller command language. Equality of ordinary traces implies equality of their reachable successful endpoint observations, which implies equality of initial observations. ∎

No inclusion is necessarily strict. Counts of equivalence classes are possible declared objectives, but they do not determine partition refinement or task adequacy. The complete partitions should remain in the certificate. Full trace distinction is not automatically a strategy for learning in one destructive run; that additional experimental model is not assumed.

## 10. Three finite interference witnesses and minimality claims

### 10.1 Carrier versus repair: three task classes, two viewport cells

Take `W={a,b,c}` with three distinct task values. Fix one viewport axis to have exactly two admissible quantized cells, labelled 0 and 1. A d-dimensional viewport therefore has at most `2^d` output tuples. The allowed repair language changes chart parameters but cannot add axes, cells, out-of-viewport exceptions, or an extra rendered identity channel.

In `probes/02_carrier_repair.json`, the first carrier is a scalar realization at `0,1,2`. A unit-cost primitive reading its raw coordinate solves the task in one read. Its display chart is `d(x)=x/4+1/4`, with outputs `1/4,1/2,3/4`; the latter two occupy cell 1, so the reported collision is concrete. The second is the two-dimensional triangle

\[
\phi'(a)=(0,0),\qquad \phi'(b)=(1,0),\qquad \phi'(c)=(0,1).
\]

Its coordinate primitives have unit cost; no one coordinate distinguishes all task values, and both do, so its worst-case primary read cost is 2. The chart `d(x,y)=(x/2+1/4,y/2+1/4)` sends the triangle to three distinct two-dimensional cell centers. Both candidates have the same A-law set and the same one-axiom proof support. Their selected retractions fix all their raw points. In the explicitly declared candidate language, modulo the declared coordinate isomorphisms, the scalar candidate uniquely minimizes both dimension and this primary cost.

**Impossibility.** Every scalar viewport repair satisfying the viewport bounds has at most two outputs for three task classes. By the pigeonhole principle it identifies two different task values; hence `ker viewport` is not a subset of `ker T`. A repair violating the bounds already fails the viewport contract. This argument covers every repair satisfying the fixed capacity contract, not just an enumerated list of affine charts. The triangle uses three distinct grid outputs and has zero viewport collision defects. Thus greedy selection discards the only jointly feasible candidate even though it is Stage-1 dominated. The scalar's margin is zero; the triangle's is `1/4`.

Three task classes are minimal for this specified two-cell capacity obstruction: two distinct real positions can be sent to the two distinct cell centers by an affine chart, whereas three task values require three output classes. The primary raw-coordinate access model and the quantized secondary modality are explicitly different. If `C_P` were defined only from the failed two-cell modality, the scalar candidate would have infinite cost and would not be the claimed Stage-1 optimum.

An alternative linked-view obstruction, useful as an extra test, has legal states `{a,b}` and one illegal raw state `c`:

| State | pi1 | pi2 |
|---|---:|---:|
| a | 0 | 0 |
| b | 1 | 1 |
| c | 0 | 1 |

Any global retraction fixes `a,b`. Commutation with `pi1` forces `R(c)=a`; commutation with `pi2` forces `R(c)=b`. Hence no global retraction commutes with both fixed views. A tag distinguishing `c` can remove the obstruction if the candidate language permits the enriched views. Three raw states are minimal for this example: with one legal state a constant retraction commutes; with two raw states and two legal states the retraction is identity. Arbitrary enrichment is not allowed in the obstructed candidate, because Theorem 7.2 otherwise repairs every fixed finite retraction.

### 10.2 Repair versus proof and raw law absorption

The concrete `probes/03_repair_proof.json` uses raw `M={0,1,2}`, legal `C={0,1}`, initial state 0, hidden raw gesture `g(x)=2`, and view `pi(x)=min(x,1)`, hence `pi=(0,1,1)` in that order. Let

\[
R_{\rm good}=(0,1,0),\qquad R_{\rm view}=(0,1,1).
\]

Both are valid retractions. Take premise `P(x) iff x=0`, conclusion/invariant `Q(x) iff x=0`, and the ambient implication `P -> Q`, which is valid on every raw state. A proof using this premise and implication is valid at state 0.

Under `R_good`, every committed gesture returns to 0; the premise and conclusion invariant survive. But states 1 and 2 have equal raw view and different repaired views, so no commuting local view repair exists. Under `R_view`, `pi R_view=pi`, so the identity local view repair commutes. The first committed gesture reaches 1, where both `P` and `Q` are false. Thus repairing the view square invalidates the premise needed to present the original proof conclusion after dragging.

The ambient implication `P -> Q` remains true. It is the proof's applicability and interactive invariant that fail; saying that this unchanged implication itself became false would be incorrect. The raw state 2 must be hidden by the successful transaction, or the `R_good` system also violates the premise during its visible prefix.

The canonical enrichment `(pi,pi R_good)` has local repair `(v,w)->(w,w)`. The actual probe offers the equally valid refinement `(pi(x),x)`, which is injective on all three raw states. Its local repair maps this observed pair to `(pi(R_good(x)),R_good(x))`; the second coordinate determines `x`, so this is well defined. Joint synthesis retains `R_good` with that enriched view. It has a commuting view square and preserves the proof at every visible endpoint. The enrichment introduces no new paid query, so the exact primary read cost remains 1. The raw law `x>=0` remains A and the static proof-support antichain remains `{{ambient_implication}}` for every offered retraction/view choice.

This uses the minimal number of raw states for a nontrivial change between two retractions: two distinct legal targets and one nonlegal input. An actual A-to-E downgrade requires changing ambient/native/legal declarations or the grammar/enforcement data, as Proposition 2.3 proves; it cannot be caused by a valid retraction change alone under unchanged declarations.

A second operation-level witness uses §2.4. Before repair choose

\[
R_0(x,y)=(x,y(1-x));
\]

it fixes the triangle and sends `11` to `10`. The legal join is the maximum on the chain `00<01<10`, so it is associative. Choose linked view `pi(x,y)=x+y-2xy`, whose fibers are `{00,11}` and `{10,01}`. The first fiber has different repaired view values under `R_0`, so the view square fails. Replace `R_0` with

\[
R_1(x,y)=(x(1-y),y(1-x)).
\]

Now `pi R_1=pi`, so the identity local repair commutes. But the normalized legal join is exactly the nonassociative operation calculated in §2.4. Thus a repair of the view square destroys the operational associativity invariant while the raw associativity law remains A. Retaining `R_0` and using the canonical enrichment `(pi,pi R_0)` satisfies both obligations. On the Boolean square the extra coordinate is `x+y-xy`; on legal points the enriched view is `(pi,pi)`, so it adds no legal-state distinction.

For a full two-state source realization, take source values `{0,1}` with operation maximum, canonical images `00,10`, and decoder `x+y` on the legal triangle. The extra legal point `01` decodes to source state 1. The raw maximum operation realizes source maximum on the canonical images, but the extra legal point is still included in normalized-law checks. Legal points `10,01` have the same source signature and the same enriched view. With viewport observation disabled, no extra visible channel separates them; a query of `x+y` reads the source task in one action. Thus the enriched `R_0` candidate can satisfy the full authorized-observation contract while the plain `R_1` candidate exposes the normalized-law failure. This is an algebraic reason to audit all legal states and normalized laws separately from raw absorption.

#### Raw-theorem loss and an A-to-E downgrade

`probes/08_ambient_repair.json` supplies the literal raw-theorem and law-tier interference. It changes the raw ambient interpretation as part of a view repair; it does not claim that a retraction-only change can falsify an unchanged raw law.

The subject and legal domain are both `{0,1}`, with identity embedding and decoder. In both media the premise is constantly true, and the **same fixed formula** `x>=0` interprets the goal and the declared law. The sole Horn rule is `premise -> goal`, labelled `ambient_implication`. There are no gestures. The task distinguishes the two legal states, a unit-cost raw-coordinate query reads it, and the display is `x/2+1/4` with two viewport bins.

The original raw set is `M={0,1,2}`, with native retraction `R(x)=x(2-x)` and plain linked view `pi(x)=min(x,1)`. The law is true on every raw point and has tier A. The ambient implication is valid, and the target support antichain is `{{ambient_implication}}`. But the view fiber `{1,2}` has repaired outputs with different views: `pi(R(1))=1` and `pi(R(2))=0`. Thus the plain interface fails view commutation. Its offered enrichment `(pi(x),x)` fixes this defect without changing the ambient theorem or tier.

The competing repair relocates the nonlegal raw state, giving `M'={-1,0,1}`, while retaining `C={0,1}`, the embedding, decoder, and fixed goal/law formula. Its selected external retraction satisfies

\[
R'(-1)=0,\qquad R'(0)=0,\qquad R'(1)=1.
\]

On the sorted raw-point list `[-1,0,1]`, its table of output **indices** is `[1,1,2]`. It is a valid retraction. The unchanged view formula now takes the three distinct values `-1,0,1`, so it admits a deterministic local repair. On legal points the view, task, cues, and display agree with their original meanings. Every initial point is legal and satisfies the premise, goal, and law; with no gestures, proof-execution safety introduces no failing transition. Consequently this candidate has zero interactive defects, exact reader cost 1, and grid margin `1/4`.

Nevertheless, raw point `-1` makes the premise true and the goal false. It is a countermodel to the formerly ambient implication itself. The rule is disabled, and with no alternative rule the ambient target-support antichain is empty. The fixed law also fails at `-1`, while the external retraction enforces it on every legal output. Therefore its tier is E rather than A. The selected runtime loses native/table-free admission because the retraction is an external table. Choosing a native implementation of the new retraction could give L, but would not restore the falsified raw theorem.

The explicit proposed state map is

\[
h(x)=x-\tfrac32x(x-1),
\]

which maps `(0,1,2)` to `(0,1,-1)`. It is a bijection of the two finite raw domains, fixes every legal point and source image, and satisfies `h R=R' h` on all three raw points. Thus even those commuting conditions do not suffice for proof or law preservation. Atom reflection fails exactly at `x=2`: the source goal is true, but the target goal at `h(2)=-1` is false. This is a fixed-formula ambient relocation, not the conjugate predicate transport of Theorem 3.1.

Joint synthesis can retain the original medium and enrich its view, obtaining zero interactive defects together with the original A law, ambient proof support, and exact read cost. The competing relocation repair fixes the interactive view contract while losing both the raw theorem and A absorption. This supplies Part A.3(b) without identifying premise loss or normalized-operation failure with raw-theorem falsity.

### 10.3 Proof quality versus read cost

The core access separation can use three worlds `00,01,10` with task `T(x,y)=x or y`. A unit-cost primitive returning `T` has cost 1. Unit-cost coordinate primitives `x,y` have cost 2: each first coordinate leaves a fiber with both task values, and the second coordinate suffices. Three worlds are minimal for a finite unit-cost 1-versus-2 separation. On two worlds with different task values, any nonconstant primitive distinguishes them and costs one; if every primitive is constant, the task is unreadable. Four parity worlds give the symmetric version used by `probes/04_proof_read.json`.

The shipped `probes/04_proof_read.json` uses four source values `0,1,2,3` with parity labels `0,1,1,0`. Its scalar realization has raw states `{0,1,2,3,4}`, legal states `{0,1,2,3}`, native retraction `min(x,3)`, and predicates `P=H=Q=(x<4)`. The implications `a:P->H` and `b:H->Q` hold on every raw state, while `c:true->Q` fails at raw state 4. Thus the target has the supplied-premise proof using the labelled chain

\[
P\xrightarrow{\{a\}}H\xrightarrow{\{b\}}Q,
\]

with ambient support `{a,b}`. One raw scalar read costs 1 and determines parity. The stronger realization is the full Boolean square, encodes the integer by its two bits, and sets `P,H,Q` true on every raw point. Therefore `c` is ambient-valid and gives support `{c}`. Only the two unit-cost coordinate primitives are enabled, so parity needs two reads. Native predicate evaluations and rule validity, rather than input names, establish these assertions. The exact antichains are `{{a,b}}` and `{{a,b},{c}}`; their minimum support cardinalities and derivation depths are respectively 2 and 1. The actual labels are `first_step`, `second_step`, and `ambient_goal`.

The scalar has dimension 1, the square dimension 2. Both have the same A-law set, zero interactive defects, fully distinguishing viewport observations, and margin `1/8` under their declared four-bin charts. The square improves proof support/depth, while the scalar improves dimension and read cost. Hence both are on the componentwise frontier.

This establishes a trade-off in the explicitly declared joint language. It cannot prove that adding an ambient theorem must increase cost in every possible language: one could retain the direct primitive, add the theorem, and have both properties. The prohibited combination must be excluded by a stated native/primitive/dimension/grammar contract, not by a hard-coded probe name. Likewise, syntax-provenance supports are not claimed to equal all semantic supports when atoms happen to have extensionally equivalent interpretations.

### 10.4 Strict three-stage infeasibility with every pair feasible

`probes/05_joint_impossible.json` has source values `0,1,2`, three distinct task labels, and source atoms `premise`, `goal`, and `law` all true. The required law is the predicate `law` at tier A. The sole proof rule is `premise -> goal`, labelled `ambient_implication`. There are no gestures; all canonical source states are initial. All three candidate realizations are valid.

The first medium is the three-point scalar carrier of §10.1, with all proof atoms true and the nonnegative law true on its raw set. It passes A absorption and the proof requirement but fails the two-bin viewport contract.

The second medium is the full Boolean square with legal triangle `x+y<=1`. Its realization is the triangle encoding and its decoder is `x+2y`. The atoms `premise` and `law` are identically true; `goal` is `x+y<=1`. The native retraction is

\[
R(x,y)=(x(1-y),y(1-x)),
\]

which fixes the triangle and sends `11` to `00`. The law is A, all legal proof atoms agree with the source, and the viewport separates the three source classes. But the ambient implication fails at raw point `11`, so the target has no Horn derivation from the supplied premise. This medium fails only the proof member of the three-stage core.

The third medium uses the same square, legal triangle, retraction, decoder, and display. It interprets **all three** atoms by `x+y<=1`. The implication `premise -> goal` is now valid on the full raw square, because its two predicates agree. It has the one-label proof, and interaction has zero defects. The raw law fails at `11`; the native retraction enforces it on legal states, so its tier is L and it fails the required A tier.

Therefore the exact conflict core is

\[
\{\texttt{law:legal\_law},\texttt{proof:goal},\texttt{interaction}\}.
\]

Every candidate fails a member. Deleting the law requirement admits the third; deleting the proof requirement admits the second; deleting interaction admits the first. Every proper subset is therefore feasible. This proves a genuinely three-way inclusion-minimal conflict, not merely three unrelated local failures. It also proves local feasibility of every individual stage and every pair of stage requirements.

### 10.5 Clean composition and additional controls

In `probes/01_clean.json`, raw states are `{0,1,2}`, legal states `{0,1}`, and retraction `x(2-x)` maps the pending state 2 to 0. The base view `min(x,1)` fails the pair `(1,2)` factorization test. Its enrichment `(min(x,1),x)` is injective on the raw set and admits the induced local repair. The one paid raw-coordinate query is unchanged, so read cost stays 1. The law `x>=0` stays A, the premise and target are constantly true, and the support antichain stays `{{ambient_implication}}`. The hidden gesture to raw state 2 commits legally to 0. Legal display points `1/4,3/4` have margin `1/4`. Thus the repair fixes the defective view square while preserving carrier absorption, runtime grammar admission, the proof family, reader cost, and every previously satisfied interactive obligation.

In `probes/06_quotient.json`, source operation `f(x)=3-x` on `{0,1,2,3}` is an involution, and the task identifies `{0,3}` and `{1,2}`. The map

\[
q(x)=x(3-x)/2
\]

has exactly those fibers and takes values 0 and 1. It satisfies `q(3-x)=q(x)`, so the quotient operation is identity. The involution law remains A, all constant source atoms descend, and the single-query reader cost remains 1. The attempted section `s(z)=z` is not an operation homomorphism: `s(f_quotient(0))=0` but `f(s(0))=3`. The attempted collapse to constant 0 fails task transport on source value 1. These are distinct checked failures; one is not substituted for the other.

In `probes/07_external_enforcement.json`, the native polynomial and external table from Proposition 2.2 implement the same retraction. The law `x<=1` is false at raw point 2 and true at every legal point. The native enforcer gives L, the table gives E, and only the native candidate is runtime table-free under the declared grammar. Their state-transition functions, proof supports, exact reader cost, and view repair behavior agree. This is a direct control against treating table-freeness or L/E status as an extensional function property.

## 11. Finite joint synthesis and exact obstruction certificates

Let `U_0` be the finite set of all candidate selections generated by the declared medium and expression alternatives: every Cartesian choice of embedding coordinates, display chart, retraction, view enrichment, and cue variant. Proof closure and query admission are computed from each such selection. Grammar bounds **filter those declared alternatives**; the implementation does not enumerate every possible AST below the size bound or every rational constant. Let `U` be the subset with a valid source realization. Both valid and failed candidates remain in the report. A search limit that stops before exhausting `U_0` cannot certify infeasibility.

For each `u in U`, compute from the raw input:

* the source bridge and native/tier/table-free results;
* every enabled labelled implication and every target support antichain;
* all Bellman states and the exact root cost;
* every interactive transition, factorization obligation, cue condition, modality kernel, visible proof invariant, and epistemic partition;
* exact rational grid/collision/margin values.

The executable objective orders are independent: dimension decreases; the set of A laws increases by inclusion; the set of proved targets increases by inclusion; each target's minimum support cardinality and minimum proof depth decrease; exact read cost decreases; defect-category count decreases; each of the four source epistemic partitions becomes finer by equivalence-relation inclusion; margin increases. The ledger retains actual law sets, antichains, partitions, and defects. Class counts are reported and used in the specified greedy tie ordering, but class-count comparison does not replace partition refinement in the joint frontier. No weighted sum across these coordinates is used.

**Theorem 11.1 — complete finite Pareto synthesis.** Exhaustive exact evaluation of `U_0`, followed by the definition of coordinatewise dominance on `U`, returns exactly the nondominated valid realizations of the declared universe. Filtering additionally by all hard requirements before applying dominance returns exactly its feasible frontier.

**Proof.** Every admitted selection is enumerated by the definition of `U_0`; evaluation decides exactly which satisfy realization and hence belong to `U`. Every score equals its semantics by the preceding exhaustive finite checks. A candidate is removed exactly when another candidate in the relevant comparison set is no worse in each objective and strictly better in at least one. This is precisely failure of Pareto nondominance, whether the comparison set is `U` or its feasible subset. ∎

This does not declare every point on the frontier jointly feasible: feasibility and objectives must be reported separately. A frontier among all candidates can show the cost of relaxing a hard requirement; a frontier among jointly feasible candidates answers the strict synthesis question.

**Theorem 11.2 — exact finite infeasibility and minimal cores.** Let `Req` be hard requirements. A certificate choosing for every `u in U` one actually failed requirement proves joint infeasibility. A subset `K subset Req` is an inclusion-minimal conflict core iff (i) every candidate fails some requirement of `K`, and (ii) for each `r in K` there exists a candidate satisfying every requirement of `K-{r}`.

**Proof.** Condition (i) is exactly unsatisfiability within `U`. If condition (ii) holds, deleting any single requirement restores feasibility. Every proper subset omits at least one member, and its witness also satisfies that subset; therefore no proper subset is infeasible. Conversely, inclusion-minimality supplies the witnesses after each single deletion. ∎

Section 10.4 gives the actual raw predicates realizing a genuinely three-stage minimal core. If `U` is empty, the empty-universe certificate is a realization failure, not an example of individually feasible stages with incompatible joint requirements.

An independent checker can recompute every one of these semantics from raw input without importing enumeration or optimization code. A broken law gives a raw state/tuple, a failed kernel inclusion gives a pair, a failed proof invariant gives a reachable prefix, and a failed Bellman lower bound gives a cheaper enabled alternative or wrong branch value. Failure of existence of a particular derivation support is certified by complete Horn closure, not by absence of one attempted proof.

### 11.3 Greedy comparison, ledger, and checker correctness

The greedy baseline is exactly the three lexicographic filters in `SCHEMA.md`, with **all ties retained** at each stage. Computing each coordinate from the same raw candidate semantics, taking the minimum tuple, and retaining precisely its equalities proves the reported stage sets by definition. A separation certificate consists of (i) the complete greedy retained sets, (ii) their failed hard requirement witnesses, and (iii) a jointly feasible candidate. Section 10.1 proves such a separation independently of the implementation.

The transformation ledger enumerates every explicitly supplied cross-medium map for every compatible pair of choices and every automatic one-choice same-medium alternative. The state map must be defined and land in the target raw set. The legal, embedding, task, operation, and atom squares are then universal equalities over explicit finite domains. Their exhaustive truth table or a concrete first counterexample is a complete certificate. The ledger separately compares law tiers, normalized laws, grammar admission, Horn antichains, Bellman optima, and interactive obligations. Equality of a numerical score can be reported for a failed map, but it does not convert that map into a certified semantic morphism.

A lost member of a **minimal** support antichain need not mean loss of derivability under that label set: it may now have a smaller sufficient subset. Because the full antichain determines the Horn derivability predicate by upward closure, the checker can distinguish a changed minimal family from loss of a proof under a particular enabled-label set.

For a report accepted by an independent evaluator implementing these definitions, every claimed field follows from a finite universal check, an exact rational computation, or a proved finite recurrence above. Recomputing the whole selection universe prevents omission of a better candidate, a cheaper reader action, a smaller support, or a feasible core witness. Checking only the supplied winning policy would not provide any of those completeness guarantees. The implemented checker imports neither synthesis logic nor probe-generation code; its verification is relative to the raw specification and these mathematical definitions.

## 12. Renaming invariance

**Theorem 12.1.** Bijective renaming of subject IDs, candidate IDs, atoms, axiom labels, views, and commands, with every reference renamed consistently and all numeric expressions/relations unchanged, preserves all semantic scores and gives a bijection of certificates and Pareto candidates.

**Proof.** Renaming is an isomorphism of the finite typed input. Predicate evaluations use referenced values rather than the spelling of names. Horn closure transports by induction; Bellman action partitions and values transport by subset induction; reachability and trace partitions transport by path induction; kernel pairs and dominance inequalities transport pointwise. ∎

If equal-score candidate presentation uses lexical identifiers as a deterministic tie breaker, the selected representative's spelling may change. The invariant mathematical result is the set of tied winners/frontier candidates up to the input renaming, not a lexical favorite.

## 13. Decidability and complexity boundaries

### 13.1 Complete decidable class

The following all terminate for the finite fragment: expression evaluation on the declared rational sets; finite source/native bridge checks; full raw/legal law truth; AST grammar-admission checks; Horn support propagation or enumeration of all label subsets; exact Bellman recursion; reachability and finite trace partition refinement; finite kernel/factorization checks; rational quantization and finite chart evaluation; complete enumeration of the declared finite expression alternatives; and pairwise Pareto filtering.

The bounds can be exponential. With `n=|C|` in the executable profile, the reader has at most `(2^n-1)|Views|` nonempty knowledge/view states. With `m=|Lambda|`, a support antichain can have exponentially many members. Finite completeness does not imply a polynomial algorithm.

### 13.2 Reader optimization is NP-hard, even with other stages fixed

Given a finite SET COVER instance with universe `U` and sets `S_1,...,S_k`, create worlds `{star} union U`, task `T(star)=0`, `T(u)=1`, and a unit-cost binary primitive `a_i` returning 0 on `star` and membership in `S_i` on `u`. Use one view, zero switching costs, zero fee, and trivial fixed law/proof/interaction data.

On the `star` execution every query returns 0. A correct tree can terminate with task 0 only after its queried sets cover every `u`: an uncovered `u` has the identical all-zero transcript but task 1. Thus that path has length at least the minimum cover cardinality. Conversely query a minimum cover in any order, return 1 at the first positive result, and return 0 if all are zero. This policy's worst-case cost equals the cover cardinality. Therefore

\[
C_{\mathcal P}=\tau(\{S_i\}).
\]

For a self-contained reduction from CNF satisfiability to the relevant cover problem, put one marker `v_i` per variable and one marker `c_j` per clause in the universe. Each literal set contains its variable marker and all clauses that literal satisfies. A cover of at most the number of variables must choose exactly one literal set per variable; it covers all clauses iff those literals define a satisfying assignment. Thus deciding `C_P <= n` decides CNF satisfiability. The standard NP-hardness baseline is Cook's theorem; the reduction here is explicit.

For the restricted explicit finite binary unit-cost input, the decision problem is also in NP: a pruned informative decision tree has at most `|W|` nonempty leaves and `|W|-1` internal binary nodes, and correctness/cost can be checked on every input world. Hence this restricted decision problem is NP-complete. The joint problem inherits NP-hardness with all non-reader coordinates held fixed.

Primary reference for the baseline theorem: Stephen A. Cook, [*The Complexity of Theorem-Proving Procedures* (1971)](https://www.cs.toronto.edu/~sacook/homepage/1971.pdf), author-hosted scan. The reader and set-cover reductions above are given in full.

### 13.3 An unbounded ambient-law extension is undecidable

Suppose the ambient domain may be natural numbers and each law is given by an arbitrary total computable Boolean predicate. For a program `P`, define `ell_P(n)` to be true iff `P` has not halted during its first `n` steps. Evaluating this predicate terminates because only `n` simulation steps are needed. Then

\[
\forall n\;\ell_P(n)\quad\Longleftrightarrow\quad P\text{ never halts}.
\]

A procedure deciding all such ambient law claims would decide halting by negation. For completeness, halting is undecidable by diagonalization: if a total predicate `H(p,x)` decided whether program `p` halts on `x`, define a program `D(p)` that loops when `H(p,p)` says “halts” and halts otherwise. Applying `H` to `(D,D)` contradicts either returned answer. Thus the alleged universal law procedure cannot exist.

Joint synthesis containing this one-candidate law subproblem cannot be a total decision procedure either. This establishes an undecidability boundary without relying on continuous-topology results. It does not assert that every infinite geometric subclass is undecidable.

The set of universally true `ell_P` predicates is not recursively enumerable: if it and the halting set both had effective enumerations, dovetailing them would decide halting. Therefore no effective finite-certificate language can both be sound and certify every such universal truth. The finite delivered engine avoids this boundary by explicitly finite raw domains and bounded candidate grammars.

### 13.4 Real, rational, and bounded-template scope

A decision theorem for a separately specified real-coefficient template class is an additional hypothesis. Even such a theorem would not decide synthesis over all continuous maps or all expression sizes. Nor would a real-existence test decide rational existence: `a^2=2` has real solutions and no rational solution. If a rational solution were written as coprime integers `p/q`, the equality `p^2=2q^2` would force `p` even and then `q` even, a contradiction. Finite rational-height/size enumeration is a separate complete finite problem. The engine's finite offered-chart certificate excludes every offered chart; an all-rational-affine impossibility needs an additional all-chart argument such as the capacity proof in §10.1.

## 14. Composition of certified transforms

For a selected list of predicates to preserve, let a certified morphism include the typed maps and certificates establishing those exact properties. Identity maps have identity certificates. For composable morphisms, compose the typed maps, atom/label translations, and simulation/reflection maps. Equality of raw/native semantics is transitive; equality of exact Bellman optima is transitive; the all-label-subset proof equivalences compose; retraction/view commutative squares compose; and proof-domain/trace invariants transport along composed simulations with reflection where required. Therefore the selected preservation class is closed under composition.

Table-free closure requires the syntactic grammar to be closed under the actual substitutions used in composition, or the composite syntax must be checked anew. Numerical root-cost equality can compose even when no action-system isomorphism exists. A proof antichain equality certificate does not by itself supply a surviving chosen DAG, and a surviving DAG certificate does not supply antichain equality. These distinctions are necessary for a correct cross-stage ledger.

## 15. Statements that must not be made without qualification

1. “Every valid retraction change can downgrade an unchanged tier-A law.” This is false by Proposition 2.3.
2. “An unchanged ambient implication becomes false when its premise is lost during dragging.” Its applicability changes; its truth need not.
3. “Equal observation kernels preserve exact reader cost.” False by the pair-query example.
4. “Preserving one proof preserves its minimal support antichain.” False after adding a shorter or differently labelled proof.
5. “Operation congruence preserves all Horn implications.” False by the finite fixed-point quotient example.
6. “All repairs preserving one current absorption profile form a group.” False by the three-state permutation example; noninvertible repairs cannot be group elements at all.
7. “An unrepairable finite view remains unrepairable when arbitrary enrichment is free.” False by the canonical enrichment theorem.
8. “The finite candidate optimum is the unique optimum among all geometric encodings.” No such inference follows; the grammar, parameters, dimension convention, and symmetry quotient must be stated.
9. “Every theorem-enabling lift must increase read cost.” The witness proves a trade-off in its declared native/primitive language; retaining a free direct task primitive would remove it.
10. “No candidate in the offered list works, so no rational affine chart works.” The first is finite infeasibility; the second requires its own quantified certificate.
11. “Horn derivation supports are all semantic supports.” This needs a separate completeness theorem for the specific semantics.
12. “Cue warrant alone excludes all accidental information.” It checks the declared implication; factorization through an authorized signature is a distinct stronger contract.

## 16. Relationships to other diagram formalisms

The references below identify the definitions being connected. The proofs in this document are self-contained; the finite executable specialization and its limitations are explicit above.

* [Conceptual framework at `d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/docs/framework.md): the ambient/legal/external distinction is retained as a grammar-relative enforcement classification. A finite declared ambient grid is not a claim about every real point of a continuous medium.
* [compositional carriers](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/compositional_carriers/PROOFS.md): native operation squares and positive/negative relation preservation are retained. Source-tuple preservation is explicitly separate from an equation on the full ambient domain.
* [task-conditioned synthesis](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/task_carrier_synthesis/PROOFS.md): task quotients use the task's actual arity; paid primitives must factor through their own local view; the reader keeps active-view costs, all alternatives, and the root fee. Native ambient equation truth is distinct from a user's scalar objective labelled “tier.”
* [premise-driven visual proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/multistep_visual_proofs/PROOFS.md) and [guarded proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/guarded_3d_proofs/PROOFS.md): premises, guards, totality, permitted branches, fixed-DAG warrant, policy warrant, and semantic warrant remain distinct. The executable specialization is finite Horn derivation provenance, rather than a completeness claim for arbitrary geometric constructors or cover policies. Section 6.3 states the additional semantic model-conservativity conditions.
* [candidate auditor](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/candidate_auditor/PROOFS.md): law admission, observable cue warrant, preservation, and epistemic trace equivalences are distinct obligations. The IR declares which statuses and transaction prefixes are visible. The artifact additionally separates raw operations from their retraction-normalized legal execution.
* [interactive repair](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/interactive_repair/PROOFS.md): the exact view-fiber obstruction, canonical enrichment, and observable cue-strengthening criterion are retained. Existence for a fixed global retraction is not confused with existence for every allowed global retraction.
* [nonlinear repair](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/tools/engines/nonlinear_repair/PROOFS.md): the executable viewport uses its stated bounded floor-cell convention, not the different nearest-grid convention used by the candidate auditor and interactive repair engine. The finite rational catalogue does not claim completeness for arbitrary continuous repairs, all semialgebraic maps, continuous curved walls, or unbounded dimension.

The set-theoretic factorization proofs do not automatically establish continuity. For a continuous quotient, a descended map is continuous when the quotient map has the required quotient-topology property, or when continuity is proved directly. Compact-to-Hausdorff continuous surjections are quotient maps; deleting a jump locus can remove compactness. These topological obligations are outside this finite engine and must be added to any continuous adapter.
