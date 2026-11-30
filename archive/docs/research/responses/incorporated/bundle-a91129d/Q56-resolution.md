# Q56 — Law absorption, native operations, and exclusion of illegal states

## Resolution and scope

This paper gives a presentation-relative theory of law absorption, an invariant resource profile, exact criteria for state exclusion, and classification theorems for order embeddings, exposed-face realizations, and conservative dynamics. It applies one definition to all the benchmarks in Q56-request-01.

The intended separation is valid when the native interfaces are specified. It is not a property of the words *list*, *table*, *polytope*, or *plot*. In particular:

1. The **fixed Q01** serialized-path and multiplication-table controls fail native composition as requested; its table criterion holds exactly for discrete categories.
2. A **raw answer table with independently writable derived entries** fails the equations defining those entries. An ordinary primitive-only Boolean table with conjunction interpreted by Boolean conjunction does not fail conjunction or monotonicity. Both cases are classified below; the latter cannot honestly receive the requested negative verdict.
3. A signed rail does not enforce consistency with a **fixed source input**. Every bare quadratic sign vector is nevertheless realizable for some input.
4. A level-set trace enforces conservation, but it need not solve the prescribed differential equation. A convex hull enforces convex combinations, not combinations with arbitrary signed coefficients.
5. Excluding all illegal readings does not imply that a chosen single-valued encoding exhausts all well-formed diagrams. Exact exhaustion has an additional necessary and sufficient condition.

These are boundaries of the proved results, not unresolved proof obligations. A requirement that all serializations or all truth tables fail regardless of their declared operations is false; explicit counterexamples appear in §§5 and 8. The positive verdicts below concern the invariant stated in each row, with all additional obligations accounted for.

## Abstract

Let a subject specify candidate states, legal states, typed operations and observations, and laws. Let a substrate specify well-formed configurations, native equivalence, native construction and observation protocols, local rules, and external checks. We separate three questions: whether subject operations have native realizations; whether their interpreted laws hold on every well-formed configuration; and which candidate-state invariants hold under every reading of such configurations. This separation prevents semantic evaluation from being counted as geometric reasoning and prevents redundant diagrams from being counted as illegal states.

The resulting profile is invariant under renaming and isomorphism of all declared data. Its native, local, and external levels are strictly different. We recover Q01's exact finite-category classification in its stated gluing interface. Beyond categories, a finite poset embeds in coordinatewise order on \(\mathbb R^d\) exactly when its order dimension is at most \(d\). A finite Boolean table has an exposed-face realization in dimension at most \(d\) exactly when it admits a positive-support slack matrix whose augmented rank is at most \(d+1\). The face signatures of its canonical Boolean hull are exactly the models of its valid Horn implications and denials. Finally, a vector field preserves all levels of a function exactly when its derivative along that field vanishes. These results give exact realization thresholds and explicit illegal-state exclusion profiles in all three requested mathematical worlds.

## 1. Data and quantifiers

### 1.1 The subject

Write

\[
T=(\Sigma,\mathcal A,\mathcal M,\mathcal L).
\]

The additional symbol \(\mathcal A\) makes explicit the candidate states requested in Q56. The signature \(\Sigma\) specifies sorts, operation symbols with typed domains, and observation symbols. A sort may consist of finite structures, real vectors, functions, curves, or finite lists. Thus this definition does not restrict the subject to categories or even to finitary algebras.

Let \(b\in B\) denote supplied input data: for example a finite incidence table, a set of mixing generators, or a Hamiltonian and an energy value. For every relevant sort \(s\), specify candidate values \(\mathcal A_{b,s}\) and legal values \(\mathcal M_{b,s}\). A state invariant is a predicate on these candidate values, or on a declared tuple of them. For a family \(\mathcal I_b\) of invariants, legality may be specified by

\[
a\in\mathcal M_b\quad\Longleftrightarrow\quad
\bigwedge_{I\in\mathcal I_b}I(a).
\tag{1}
\]

The target laws \(\mathcal L\) are typed sentences. They may be equations, universally quantified implications, or statements involving the declared real/function sorts. A conservation law, for example, is the sentence

\[
\forall\gamma\ \forall t,u\in\operatorname{dom}\gamma,
\qquad H(\gamma(t))=H(\gamma(u)).
\tag{2}
\]

Quantification over curves in (2) is over the specified curve sort. It is not quantification over arbitrary discontinuous maps unless that is the declared sort.

There are two different quantifiers over inputs that will be used explicitly:

* **Uniform structural law:** for every admissible \(b\), and every well-typed configuration over \(b\), the law holds.
* **Input consequence:** for every \(b\), if a stated premise is true of \(b\), then every well-typed configuration over that same \(b\) satisfies the stated conclusion.

A true implication in one Boolean table is an input consequence. It is not a law asserting that the implication holds in all Boolean tables.

### 1.2 The substrate and the native interface

Write

\[
\mathcal S=(\mathcal C,\equiv,\mathcal O,\mathcal P;\mathsf N).
\]

Here \(\mathcal C_{b,s}\) consists of well-formed configurations of sort \(s\); \(\equiv\) is the declared native equivalence; \(\mathcal O\) and \(\mathcal P\) are native operations and observations. Every operation and observation must respect \(\equiv\). Put \(Q_{b,s}=\mathcal C_{b,s}/\!\equiv\).

The parameter \(\mathsf N\) states which protocols may use these primitives. It is essential: merely giving the extension of a function does not say whether it is computed by gluing, substitution, or a multiplication table. A protocol is a typed expression or explicitly declared family of expressions built from the native primitives. Allowed finite-collection operations, iteration, branching, and operand duplication must be stated. There is no default permission to execute arbitrary code on labels.

All such families are uniform on the observable native data. One interpreter is chosen before the quantifier over \(b\). Specialization may depend on declared public parameters, by a declared procedure; it may not choose a different constant answer program using hidden source data. Isomorphisms of the native reduct must transport that interpreter even when external source data differ. Otherwise nonuniform advice would supply an undeclared oracle.

For example, the ambient version of the Q01 boundary-composition interface is

\[
(G,H)\longmapsto[\operatorname{Glue}(G,H)],
\tag{3}
\]

using one copy of each input, with matching-color subdivision ignored by \(\equiv\). It is not the language of all algorithms on graph files. A convex protocol can instead use finite hull formation and affine combination. Different substrates have different primitives; the definition of absorption remains the same.

Native well-formedness conditions are stated before checking target laws. Conditions such as one wire at each port, strictly increasing height on directed edges, nonnegative mixture weights summing to one, and a curve typed as taking values in one fixed level set are permitted. They do not make a theorem vacuous: we separately prove which target inputs admit such realizations. Calling the predicate “this configuration denotes a legal target state” a native type is not a construction or an admissible proof of exclusion.

Opaque atoms have only their declared equality, incidence, and type information. An atom's spelling is never a numerical coordinate, an index, or a multiplication instruction. A declared map from labels to indices is additional observable data and changes the interface.

### 1.3 Encoding, source binding, and readings

An encoding supplies maps

\[
\rho_{b,s}:\mathcal M_{b,s}\longrightarrow Q_{b,s}
\tag{4}
\]

and recipes for the subject operations and observations. Several admissible encodings of one subject may be compared, but one encoding is fixed during a profile calculation.

For an operation \(f\), a native realization \(\widehat f\) must satisfy both of the following:

\[
\widehat f\text{ is defined on every tuple in its declared native domain},
\tag{5}
\]

\[
\forall\vec a\in\operatorname{dom}(f)\cap\mathcal M_b,
\qquad
\widehat f(\rho_b\vec a)=\rho_b(f(\vec a)).
\tag{6}
\]

For an observation \(p\), replace (6) by equality of its native reading and the target reading on every legal encoded argument. These are **binding obligations**. They concern the specified input and operations; a native operation on unrelated data does not satisfy them.

If the encoding specifies an exported operation or observation on all raw inputs, that raw contract is also fixed. A replacement must agree on its whole declared domain, not only on legal encodings. For example, reading a designated answer cell and recomputing an answer from other cells are different exports. Which export the interface supplies is observable operation data, not a flag saying whether a diagram is good.

Typing guards in (5) must be the previously declared structural guards, such as matching boundary sorts. One cannot remove a counterexample by silently declaring precisely that tuple ill-typed.

For exclusion, also specify a reading

\[
d_b:Q_b\longrightarrow\mathcal A_b,
\qquad d_b\rho_b=\operatorname{id}_{\mathcal M_b}.
\tag{7}
\]

This is an explicit mathematical map defined by the declared observations or by an identified recovery procedure. Examples below are endpoint pairing, reflexive reachability, a face-membership signature, a vector mean, and a time-indexed curve. Its implementation cost is recorded; writing \(d\) does not confer native status on it. When a configuration has several admissible readings, replace \(d\) by a specified relation and require every configuration to have at least one reading. Exclusion then quantifies over **all** those readings, not merely one favorable reading.

### 1.4 Preparation is part of the accounting

Building a site and reasoning on that site are separate stages. Both stages have declared primitive vocabularies.

A native preparation must be an explicit protocol from the original input tokens. For the Boolean-hull construction, the allowed preparation reads each row as its coordinate tuple, forms a finite hull, and takes coordinate support faces. For a rank rail, placing a supplied rational number and reading its sign are native; computing a congruence diagonal from a source matrix is not a rail primitive.

A statement proved about a site conditional on its correct construction is reported as conditional if preparation or source binding is external. Defining a site's type to mean “the output of whatever correct solver was used” does not convert that solver into a native construction.

No complexity claim is implicit in the word *native*. Exact hull formation or face containment can require substantial computation. Primitive status, total computation cost, and the number of later observations are separate parameters.

## 2. The resource profile

### 2.1 Local rules

A local rule is a finite typed replacement pattern with a specified boundary. It matches a finite incidence or geometric patch, preserves the declared external interface, and uses only native patch predicates. Its atom variables may be compared for equality; they cannot be queried against an undeclared subject multiplication relation. The finite family of rule schemas is uniform under renaming and independent of the number of subject atoms.

A finite multiplication table can therefore consist of bounded-size replacements without being a table-free local system. The triples naming its products are extra semantic data. Bounded replacement size and semantic independence are different conditions.

For equational laws one may use the congruence \(\equiv_R\) generated by an allowed rule family. The interpreted operations must respect this congruence, and the encoding must remain faithful to every target distinction being claimed. For non-equational laws, specify a normalization or saturation procedure and its observation map. If it is nondeterministic, all permitted completed computations must have the same declared reading. Termination on the stated input class must be proved whenever an executable total normalizer is claimed.

This does not count a repaired configuration as evidence that the original raw configuration excluded the violation. Exclusion before normalization and exclusion after normalization are different properties.

### 2.2 External resources

An external resource is an explicitly declared evaluator, lookup relation, or verifier on the source and a proposed result or certificate. Its correctness is proved by concrete mathematics. It is not an oracle for semantic equivalence between arbitrary presentations.

For a verifier \(E_b(c,w)\), the obligations include:

\[
E_b(c,w)\ \Longrightarrow\ \text{the stated source/result binding and law are correct},
\tag{8}
\]

and completeness for the legal inputs for which the protocol claims to supply a result. Empty acceptance is not a realization. When \(w\) is supplied, verification must inspect that witness; existential notation alone is not an implementation.

An external evaluator can interpret a result for every input, or a verifier can filter proposed results. These are different uses of external resources. Neither establishes a law on every unfiltered raw configuration.

### 2.3 Definition of absorption

Fix the native protocols, a supplied finite local-rule repertoire \(R\), and the supplied external repertoire \(E\). Binding is typed at the resource level where it is asserted. At level 0 the domain is \(D^0_{b,s}=Q_{b,s}\) with encoding \(\rho^0=\rho\). For a local quotient \(q_R:Q\to D^1\), use \(\rho^1=q_R\rho\); for a declared normalizer \(N:Q\to D^1\), use \(\rho^1=N\rho\). Require a reading \(d^1\rho^1=\operatorname{id}_{\mathcal M}\), so the local interpretation does not erase a distinction the subject retains.

At level 2 an accepted certificate domain can be \(D^2=\{(c,w):E_b(c,w)\}\). There is generally no total map from raw proposals into this domain. Instead supply a relation \(K^2(a,z)\) between legal values and accepted encodings, nonempty for each legal \(a\), with every related \(z\) reading as \(a\). Its projection to the raw encoding is \(\rho(a)\) when the certificate validates that encoding. A certified evaluator may instead produce a specified new output encoding; its link to the original input is then part of (8). For functional encodings write \(\rho^2\); no choice of an arbitrary witness is presumed equivariant.

In (5)–(6), replace \(Q,\rho\) by \(D^j,\rho^j\) at level \(j\). For relational encodings the operation condition is

\[
\forall\vec a,\vec z,\quad
\bigwedge_i K^j(a_i,z_i)
\ \Longrightarrow\ K^j(f(\vec a),\widehat f(\vec z)),
\tag{6a}
\]

on every legal typed input tuple, together with equality of the observation readings. The interpretation is defined on all of \(D^j\), not just on selected witnesses. This explicitly handles the changes of domain caused by local normalization and external validation.

For a law package \(F\subseteq\mathcal L\), let

\[
\mathsf{Real}_j(F),\qquad j=0,1,2,
\tag{9}
\]

mean that there exists **one coherent interpretation** of every subject symbol used by \(F\), with the following properties:

1. Every operation and observation satisfies the level-typed versions of (5)–(6) or (6a), and all fixed raw export contracts, including preparation and source binding where relevant.
2. Every law of \(F\) holds for every well-typed valuation in the interpreted configuration domains.
3. The interpretation uses only native protocols for \(j=0\); native protocols and the declared local rules for \(j=1\); and may additionally use the declared external resources for \(j=2\).
4. At level 0 the quantified domains are the entire raw \(Q_{b,s}\). At level 1 a quotient or normalized reading is explicitly identified. At level 2 any acceptance restriction is explicitly identified and satisfies (8).

Clause 2 at level 0 has the form

\[
\forall b\ \forall\eta\in\prod_{x:s\in\operatorname{FV}(\ell)}Q_{b,s},
\qquad Q_b,\eta\models\widehat\ell,
\tag{10}
\]

with the structural typing guards from §1.2. Input consequences use the implication about \(b\) stated in §1.1. Formula translation is compositional: operation and observation symbols are translated first, and logical connectives and quantifiers are retained. A true target sentence cannot simply be translated as the constant `true`.

The existential quantifier in (9) permits a native replacement for an externally implemented operation when the replacement is proved equal on every relevant input. This is the **least sufficient resource** profile. Separately record the resources actually used by the supplied implementation. In a discrete category, a table-driven implementation may actually use its table even though a native replacement suffices.

For individual laws define the disjoint classes

\[
\begin{aligned}
\mathsf A&=\{\ell:\mathsf{Real}_0(\{\ell\})\},\\
\mathsf L&=\{\ell:\mathsf{Real}_1(\{\ell\})\}\setminus\mathsf A,\\
\mathsf E&=\{\ell:\mathsf{Real}_2(\{\ell\})\}
             \setminus(\mathsf A\cup\mathsf L),\\
\mathsf U&=\mathcal L\setminus(\mathsf A\cup\mathsf L\cup\mathsf E).
\end{aligned}
\tag{11}
\]

They are respectively ambiently absorbed, locally enforced, extrinsically enforced, and unsupported by the specified resources. An unsupported class is necessary: an incorrect or incomplete encoding need not recover every law even externally.

The full invariant retains the packages \(F\) satisfying (9), not just the singleton classes. Separately realizable laws need not have compatible choices of operation bindings. No inference from all singleton verdicts to a joint implementation is made.

One can refine the profile by a resource budget \(\beta\): permitted native primitives, local patch size, number of rewrite steps, external relations inspected, geometric dimension, and preparation/readout cost. Record all pairs \((F,\beta)\) admitting a realization. A larger *available* resource repertoire can simulate a smaller one by ignoring the additional resources. Consequently this existential profile is monotone under such extensions. This does not assert that adding a compulsory quotient preserves arbitrary inequalities or relational laws.

### 2.4 Invariance theorem

**Theorem 1.** The package profile (9), the classes (11), and the exclusion profile in §3 are invariant under bijective renaming of opaque subject symbols and isomorphisms of all declared substrate data.

**Proof.** Transport configurations, boundaries, native operations, observations, rule schemas, source inputs, and encoding maps together. An induction on native expressions transports their evaluations. A local rule match transports because its typing, incidence, equality tests, and boundary are preserved. Thus a computation or congruence derivation transports step by step. External checks transport together with their declared data, not with an invented interpretation of atom spelling. Binding equations (6) remain equations. The transported isomorphism gives a bijection between all valuations in (10); hence it preserves their universal truth. Transport the single interpretation witnessing (9), and use the inverse isomorphism for the converse. Finally transport every reading in (7). The universally quantified exclusion predicates have the same truth values. ∎

Equivariance alone does not make an operation native. Multiplication-table lookup is equivariant when its entire table is transported. Its dependence on that table remains external in the specified interface.

### 2.5 The levels are strictly different

**Proposition 2.** All three levels in (11) can be inhabited.

**Proof.** Perfect matchings with path-tracing composition give native associativity and inverse equations, proved in §5.

For a strict local example, fix a nonempty atom alphabet and the subject free group. Encode a group element by its unique reduced signed word. The native state domain consists of all signed words with literal equality; the specified native role protocols for product, unit, and inverse are respectively concatenation, empty word, and reverse/sign-flip. No alternative raw exports are supplied. The equation \(ww^{-1}=\epsilon\) fails literally at \(w=a^{+}\). The two schemas

\[
a^{+}a^{-}\longrightarrow\epsilon,
\qquad a^{-}a^{+}\longrightarrow\epsilon
\tag{12}
\]

operate on two adjacent letters and test only equality of the atom. They reduce length. The reduced-word result is unique: disjoint deletions commute, and the only overlap has form \(a^{\varepsilon}a^{-\varepsilon}a^{\varepsilon}\), whose two one-step results are identical. Induction on length resolves successive divergences. One may define the free group concretely as this word quotient: reduction gives the specified section, concatenation descends, and reverse/sign-flip descends. Cancelling the middle pair of \(ww^{-1}\), then inducting on \(|w|\), proves the inverse equation. Literal inequality at a one-letter word excludes the specified native bindings and proves strictness from level 0.

For a strict external example, take the opaque one-object category interface with labels \(e,a,b,c\), visible identity \(e\), no multiplication observation, and no local rules. Let the target be the cyclic group of order four, with \(a^2=b\). The substrate permutation fixing \(e,a\) and swapping \(b,c\) fixes the input pair \((a,a)\). Every native deterministic operation must therefore return a value fixed by this permutation; it cannot return \(b\). The product binding has no native realization. A supplied multiplication table computes it exactly and supports the group laws. It therefore needs level 2 in this interface. ∎

The lower bound concerns the named reduct. Adding generator arithmetic, an order on the group elements, or multiplication itself changes the problem.

## 3. Illegal-state exclusion and exact coverage

For a candidate-state invariant \(I\), define

\[
I\in\mathsf{Exc}_b
\quad\Longleftrightarrow\quad
\forall c\in Q_b,\ I(d_b(c)).
\tag{13}
\]

For a reading relation, replace the right side by \(\forall c\forall a\,(d_b(c,a)\Rightarrow I(a))\), together with the nonempty-reading condition. This is exclusion relative to the declared reading. It is the **raw syntactic exclusion profile** when \(d_b\) is the fixed, natively bound reading of the raw fields before repair. If the reading uses an external recovery or normalization, (13) describes the output range of that recovery and is labeled accordingly. It records partial exclusion without collapsing different invariants into one binary verdict. For example, a level-set trace can exclude energy changes and still violate the differential equation.

This qualification prevents a trivial repair from masquerading as syntax. On raw coordinates \(Q=\mathbb R\), the reading \(d(x)=\min(1,\max(0,x))\) has range \([0,1]\), but the raw coordinate \(2\) remains representable. The clamped quantity and the original coordinate are different observables, even if clamping is itself native. The negative and positive controls below use their specified pre-repair readings.

If \(Q_b^E=\{c:\exists w\ E_b(c,w)\}\), quantification over \(Q_b^E\) defines a filtered profile. A property of the filtered profile is not automatically in (13). Likewise define a normalized profile by quantifying over the outputs of a specified normalizer.

The requested equality \(\rho_b(\mathcal M_b)=Q_b\) is **exact coverage by the chosen encoding**. It has the following precise relation to exclusion.

**Theorem 3 (coverage versus exclusion).** Assume (7). Then

\[
\rho_b(\mathcal M_b)=Q_b
\quad\Longleftrightarrow\quad
\left[d_b(Q_b)\subseteq\mathcal M_b
\ \text{and}\ d_b\text{ is injective}\right].
\tag{14}
\]

Moreover \(d_b(Q_b)\subseteq\mathcal M_b\) is equivalent to \(d_b(Q_b)=\mathcal M_b\).

**Proof.** The section equation gives \(\mathcal M_b\subseteq d_b(Q_b)\). If \(\rho_b\) is onto, write \(c=\rho_b(m)\), so \(d_b(c)=m\) is legal. If two configurations have the same reading, writing them as \(\rho_b(m_1),\rho_b(m_2)\) gives \(m_1=m_2\), hence equality of the configurations. Conversely, if every reading is legal, \(\rho_b(d_b(c))\) is defined. Its reading equals \(d_b(c)\), so injectivity gives \(\rho_b(d_b(c))=c\). ∎

A finite counterexample to the unqualified equivalence is \(\mathcal A=\{0,1\}\), \(\mathcal M=\{0\}\), \(Q=\{p,q\}\), \(d(p)=d(q)=0\), and \(\rho(0)=p\). Every reading is legal, but the image omits \(q\). This is redundancy, not an illegal state. A concrete example is a directed acyclic graph with a redundant transitive edge: its reachability order is legal, but it is not the canonical Hasse graph of that order under graph isomorphism.

There is a corresponding exact coverage condition for a set-valued encoding: every configuration must be an admitted encoding of at least one legal state. Its legality requirement still quantifies over every admissible reading. A set-valued convention is not silently substituted for the single-valued equality in (14).

## 4. Observable obstructions and the boundary of universality

### 4.1 Indistinguishable inputs

**Theorem 4 (native observation obstruction).** Let two source/configuration pairs have isomorphic native reducts, including every datum available to a protocol. Every invariant native decision procedure gives them the same verdict. The same holds after a table-free local calculation with a well-defined result. If correct source binding has opposite truth values on the pairs, no such protocol recognizes that binding.

**Proof.** Transport each primitive operation, predicate evaluation, branch, and local match through the isomorphism. Induction on a finite computation preserves its result. In a congruence or normalization presentation, transport the entire derivation and its observation. The inverse isomorphism supplies the converse. Thus a distinction not present in the native reduct cannot appear in its invariant result. ∎

This is a necessary obstruction, not a claim that every invariant predicate is effectively definable. The distinction between input geometry and hidden source data is part of the theorem's hypothesis.

For example, the single-object incidence and distinguished identity on four opaque labels support both \(C_4\) and \(C_2\times C_2\). They can require respectively \(a^2=b\) and \(a^2=e\). No evaluator seeing only that common reduct computes both multiplication operations. Proposition 2 gives a stronger obstruction for one fixed \(C_4\) interpretation.

### 4.2 Transporting operations defeats an absolute encoding test

**Proposition 5.** If \(h:Q\to Q'\) is a typed bijection and all declared data are transported through it—native operations and observations, permitted protocols, local rules, external resources, encodings, readings, preparation and raw export contracts, and any profiled budgets—the two interfaces have identical resource and exclusion profiles. Transporting only the native data and native contracts establishes only the corresponding ambient profile, not equality of profiles for untransported local or external resources.

**Proof.** They are isomorphic declared interfaces, so Theorem 1 applies. Explicitly, a binary operation becomes \(h(f(h^{-1}(-),h^{-1}(-)))\), and every evaluated term commutes with \(h\) by induction. ∎

Therefore arbitrary serialization cannot be excluded solely because it serializes. Its *native operations* must be part of the distinction. This is why the Q01 proof fixes gluing, and why §8 distinguishes independent answer cells from extensionally computed conjunction.

This framework is a hierarchy relative to explicit primitives, protocols, and laws. It does not select a unique privileged set of primitives for every conceivable medium. A local universal machine can implement substantial mathematics if its tape, input encoding, and rules are allowed; locality alone is not a universal explanation of diagrammaticity.

Nor does the profile assert a uniform decision algorithm for all finite program descriptions. For a program \(M\), take candidate and native number sorts \(\mathbb N\), legal sort \(\{0\}\), identity reading, and inclusion as encoding. Pin the computable native predicate \(p_M(0)=\mathrm{true}\), and for \(n>0\) let \(p_M(n)\) say that \(M\) has not halted within its first \(n\) steps. The target sentence \(\forall x\,p(x)\) is true on every legal value, while its native translation holds on all \(\mathbb N\) exactly when \(M\) never halts. Deciding absorption here would decide nonhalting. A hypothetical total halting decider is impossible by the program that halts exactly when that decider predicts that it does not halt on its own description. Thus no universal effective classifier exists at this unrestricted expressive boundary. The concrete classifications below have direct proofs and do not invoke such a classifier.

## 5. Discrete algebra: matchings, serialized paths, and tables

### 5.1 One fixed graph interface

Use finite directed multigraphs with distinct vertex and edge records, source and target maps, opaque edge colors, and ordered boundary-port maps. Native gluing identifies corresponding boundary vertices and retains the disjoint union of edge records. Native equivalence ignores isomorphic renaming and insertion/removal of an unmarked internal vertex with one incoming and one outgoing edge of the same color. The two edges must be distinct; a lone directed loop is not erased.

For the comparison operation, the admissible protocol is (3). It takes one copy of each operand and performs no semantic lookup. Equality-color subdivision is included in ambient equivalence here. If it is instead declared to be an explicit rule and equivalence is strict graph isomorphism, the relevant contractions move to the local tier. This convention is stated for every benchmark using this interface.

Distinguish the host graph sort from the admissible input/output sorts. A matching, a canonical permutation path, or a one-edge arrow is an admissible value of its own sort. Gluing first returns a host graph. To realize the subject product, its host class must equal the class of the specified admissible output, which also proves closure in the output sort. No target-table reading is assigned to every host graph. Such a reading would generally be ill defined: in the two-element group, the paths \((a,a)\) and \((a)\) are equivalent by same-color subdivision but have different table products.

Q01 itself uses **directed** comparison: the glued graph must reduce to the output by forward contractions only, followed by graph isomorphism. The ambient quotient in (3) also permits inverse subdivisions. These tests agree on the specified controls, as proved below, but they are not the same predicate on arbitrary supplied operations. An operation that always adds an extra subdivision can pass the quotient test while failing the forward-only test. Retaining directed contraction reachability instead of quotient equality recovers Q01's predicate exactly. The graph operation used to compare an output is not an unrestricted semantic quotient of its subject.

For the fixed serialized-path and table controls, \(R=\varnothing\) beyond the stated ambient equivalence. Their declared external evaluators are respectively permutation decoding/composition and the supplied finite table. This fixes the resources used in their tier assignments.

### 5.2 Perfect matchings

For \(\sigma\in S_n\), use edges

\[
p_i\longrightarrow q_{\sigma(i)},\qquad i\in[n],
\tag{15}
\]

with the single wire color. The well-formed diagrams pair every input with exactly one output and every output with exactly one input, optionally with subdivisions.

**Proposition 6.** Bijection, associativity, units, and inversion are ambient in this interface. Every permutation is realized, and no non-bijection is a reading of a well-formed matching.

**Proof.** A matching defines a bijection by its endpoint pairs. Conversely (15) realizes every bijection. Gluing matchings for \(\sigma\) and \(\tau\) produces a unique directed path from \(p_i\) through the intermediate port \(\sigma(i)\) to the final port \(\tau(\sigma(i))\). Suppressing subdivision gives the matching for \(\tau\sigma\), proving the binding equation.

For three matchings both bracketings trace the same full path, so their endpoint maps are \(\upsilon(\tau(\sigma(i)))\). Straight matching edges are units. Exchanging input/output boundaries and reversing arrows gives the inverse bijection; either composite pairs each port with itself. These arguments quantify over every well-formed matching, not just a drawn sample. Endpoint pairing is injective modulo the declared equivalence, so Theorem 3 gives exact coverage. The empty matching treats \(n=0\). ∎

This is the abstract directed-matching benchmark of Q01 [1–2]. Disjoint through-arcs in a planar rectangle with ordered endpoints cannot realize every permutation: reversed endpoint pairings alternate along the boundary and force an intersection. Plain braid isotopy also retains more information than a permutation. Symmetric matching equivalence, or the appropriate symmetric graphical calculus, must be stated; plain planar isotopy is insufficient.

### 5.3 The Q01 serialized-path obstruction

Store the word \(\sigma(1),\ldots,\sigma(n)\) as consecutive edge colors on a path. The specified product decodes the two permutations, composes them, and writes the answer as a new path. For distinct colors \(a,b\), define

\[
T_{ab}(G)=\sum_{v\in V(G)}
\deg^-_a(v)\deg^+_b(v).
\tag{16}
\]

**Theorem 7 (Q01 path obstruction).** The specified serialized-path product has no realization by protocol (3) for the uniform family \(n\ge0\); failure already occurs at \(n=2\).

**Proof.** Disjoint union adds \(T_{ab}\). When vertices are identified, their contributions become

\[
\left(\sum_v\deg^-_a(v)\right)
\left(\sum_v\deg^+_b(v)\right)
\ge\sum_v\deg^-_a(v)\deg^+_b(v).
\]

Same-color suppression preserves all colored degrees at surviving vertices. The removed vertex contributes zero to (16) because \(a\ne b\). Thus native gluing followed by native equivalence cannot lower the sum of the two input values.

Each identity path \((1,2)\) has \(T_{12}=1\). Any gluing of two copies has \(T_{12}\ge2\), whereas their specified permutation product is again \((1,2)\), with \(T_{12}=1\). This contradiction proves failure. The adjacent colors \(1,2\) give the same witness for every \(n\ge2\). ∎

This is an operation-binding obstruction. It does not say that externally computed permutation multiplication is nonassociative. Nor does it say that Q01's admissible permutation words have duplicate entries: by their declared type they do not. In contrast, raw words in \([n]^n\) admit \((1,1)\) at \(n=2\), so that broader syntax does not exclude non-bijections.

The bound applies to the declared one-copy gluing protocol. It is not a lower bound against every conceivable algorithm given indexing, arbitrary branching, or projection of operands.

### 5.4 Exact classification of the Q01 table family

Give each arrow \(f\) of a finite category \(C\) a distinct opaque color \(\ulcorner f\urcorner\), including identities. An arrow is one edge with two distinct endpoint records, even for an endomorphism. Each category object has a singleton interface. The specified product outputs the one-edge path labeled by the table entry \(g\circ f\).

**Theorem 8 (exact Q01 classification).** All ground product-binding equations have a realization by (3) if and only if \(C\) is discrete.

**Proof.** Gluing two arrow edges gives a two-edge path. Inserting or suppressing same-color subdivisions preserves the ordered sequence of maximal constant-color runs. Therefore this path is equivalent to the prescribed one-edge result exactly when

\[
\ulcorner f\urcorner=\ulcorner g\urcorner
=\ulcorner g\circ f\urcorner,
\quad\text{equivalently}\quad f=g=g\circ f.
\tag{17}
\]

Apply (17) to \((f,1_y)\) for \(f:x\to y\). It forces \(f=1_y\). Thus every arrow is an identity. Conversely, in a discrete category each composable pair is \((1_x,1_x)\), whose equal-colored edges suppress to the required result. The empty category passes vacuously. ∎

Typed paths already exclude source/target mismatches. Their concatenation is associative. Those facts do not bind a path's composite to the single arrow required by an arbitrary category table. For a nondiscrete table in this fixed interface, that ground product package is external; the complete finite table supplies it exactly.

Discreteness is not a theorem about all table-free local languages. If identities have a native structural mark and adjacent identities can be deleted, the walking-arrow category \(0\to1\) computes every product without consulting a multiplication table: every composable pair has an identity factor. These are additional rules and observations, outside (3).

As an additional control, directed graphs with native full edge incidence and composition literally equal to boundary gluing satisfy the binding test using zero contractions. For this subject the state equivalence is graph isomorphism, retaining every actual vertex record. Alternatively all such vertices can be structurally marked as essential, with only auxiliary subdivisions ignored. Forgetting actual unary vertices would fail faithfulness to the full-graph subject and is not done. Their branching and cycles do not change the native gluing verdict.

### 5.5 Arrays with native substitution

On all arrays \(u,v\in[n]^n\), declare indexed substitution to be native:

\[
(v\star u)_i=v_{u_i}.
\tag{18}
\]

Then

\[
((w\star v)\star u)_i=w_{v_{u_i}}
=(w\star(v\star u))_i,
\]

and \((1,\ldots,n)\) is a two-sided unit. On the subtype of permutation arrays, native inverse lookup adds the inverse equations and every array denotes a bijection. These facts hold on the entire respective array domains.

Thus some lists absorb these laws. Equation (18) supplies a different native interface from Q01; it is an explicit counterexample to an absolute rejection of all list encodings, not a counterexample to Theorem 7.

## 6. Order: structural axioms and an exact dimension threshold

### 6.1 Directed reachability

Take finite directed acyclic graphs, optionally drawn with a strictly increasing height along each edge. Read \(x\preceq y\) as a directed path from \(x\) to \(y\), allowing the empty path. Reflexivity follows from empty paths; transitivity follows by concatenation; antisymmetry follows because two nonempty opposite paths would give a directed cycle. These statements hold for every graph in the stated syntax.

Every finite poset is realized by its cover graph. If \(x<y\), a maximal strictly increasing chain in the finite interval from \(x\) to \(y\) consists of covers, giving a path. Conversely each path respects the poset relation. Redundant edges do not violate the axioms but prevent exact coverage by a chosen canonical Hasse encoding under graph isomorphism. Restricting to cover-only **undrawn** graphs gives canonical coverage for finite posets, with labels treated identically on both sides. If geometric placements are retained, further inequivalent drawings may remain; exact coverage then requires forgetting those placements or including them in the subject state. Using all acyclic graphs gives full order-axiom exclusion with redundancy, as Theorem 3 predicts.

A raw adjacency matrix has its designated order observation fixed to the addressed cell projection on every raw matrix. It can violate each axiom: omit a diagonal entry; set both directions between two distinct labels; or set \(R(a,b)=R(b,c)=1\) and \(R(a,c)=0\). Without a supplied completion or validity check those are unsupported order claims. An explicit check of reflexivity, antisymmetry, and transitivity makes them externally policed. Replacing the export by a closure computation changes the reading. If the same matrix is instead read as the edge relation of an acyclic graph and \(\preceq\) is reachability, it is the previous positive interface.

### 6.2 Coordinate order

For \(d\ge1\), take injective labeled placements \(p:X\hookrightarrow\mathbb R^d\) and define

\[
x\preceq_p y\quad\Longleftrightarrow\quad
p_j(x)\le p_j(y)\ \text{for all }j\in[d].
\tag{19}
\]

Every placement satisfies the three poset axioms. Injectivity is needed: equal positions for different labels would violate antisymmetry on those labels. Changes of coordinates are restricted to those preserving the declared order, or else the coordinate orders must be transported as part of the structure. Arbitrary Euclidean rotation is not an automorphism of (19).

For a finite nonempty poset \(P\), let \(\dim(P)\) be the least positive number of linear extensions whose intersection is \(P\).

**Theorem 9 (order realization threshold).** For \(d\ge1\), a finite nonempty \(P\) has an order-reflecting embedding in \((\mathbb R^d,\le_{\mathrm{coord}})\) if and only if \(\dim(P)\le d\).

**Proof.** Given a realizer \(L_1,\ldots,L_d\), send each element to its tuple of ranks. A comparison holds coordinatewise exactly when it holds in every \(L_j\), hence exactly when it holds in \(P\). These rank tuples are injective.

Conversely, fix one linear extension \(L_0\) of \(P\); it exists by repeatedly removing a minimal element from the finite poset. For each coordinate \(j\), order the elements by \(p_j\), breaking ties with \(L_0\). Each resulting \(L_j\) extends \(P\). If \(x\not\le_P y\), order reflection gives a coordinate with \(p_j(x)>p_j(y)\); that \(L_j\) places \(y\) before \(x\). Therefore the intersection of the \(L_j\) is precisely \(P\). ∎

This is the classical order-dimension criterion [7], supplied here with its proof. It is a necessary and sufficient condition on the target relation for this ambient class, rather than a restatement of universal validity in one drawing.

The threshold is sharp in every dimension \(m\ge3\). Let \(S_m\) have elements \(a_i,b_i\), with \(a_i<b_j\) exactly when \(i\ne j\). One linear extension cannot reverse two incomparable pairs \((a_i,b_i),(a_j,b_j)\): that would require

\[
b_i<a_i<b_j<a_j<b_i.
\]

Every realizer must reverse each such pair somewhere, so at least \(m\) extensions are needed. The coordinate placement

\[
a_i=e_i,\qquad b_i=\mathbf1-e_i\quad\text{in }\mathbb R^m
\]

has exactly the required order when \(m\ge3\), proving equality. Thus there is no fixed coordinate dimension realizing all finite posets. The exceptional small cases are unnecessary for this unbounded sharp family; a singleton has the positive-dimension convention \(\dim=1\), although it also embeds in the one-point space \(\mathbb R^0\).

## 7. Boolean implication: exposed faces and exact logical exclusion

### 7.1 The common subject and native construction

Let \(X\ne\varnothing\) be finite and let

\[
b:X\times[m]\longrightarrow\{0,1\}
\]

be the primitive predicate data. The subject includes designated operations for conjunction and entailment. For \(A\subseteq[m]\), the intended conjunction is the predicate true at \(x\) exactly when every \(q\in A\) has \(b(x,q)=1\). The designation of a connective is part of \(\Sigma\); a primitive atom merely named “a-and-b” is not a conjunction.

Native preparation maps a row to its coordinate vector \(v_x=(b(x,1),\ldots,b(x,m))\), forms

\[
P_b=\operatorname{conv}\{v_x:x\in X\},\qquad
F_q=P_b\cap\{p:p_q=1\},\qquad
F_A=\bigcap_{q\in A}F_q.
\tag{20}
\]

Retain the map \(x\mapsto v_x\), even if two labels have equal vectors. Predicate names index marked affine functionals; coordinate changes transport these functionals along with the points. Native readouts are membership, face intersection, and face inclusion. The empty intersection is \(P_b\). Empty and full marked sets are permitted, in addition to nonempty proper exposed faces. An empty mark is an improper face convention, not the maximum set of an affine functional on a nonempty compact polytope.

This uses all primitive rows and no precomputed implication verdict. Native hull formation and finite row-to-coordinate mapping are explicitly allowed operations. An independently supplied hull claimed to encode \(b\) would have a separate binding obligation; it is not automatically correct.

### 7.2 Exact implication theorem

**Theorem 10 (face conjunction and implication).** For every finite nonempty table \(b\), every \(A\subseteq[m]\), and every \(q\in[m]\),

\[
F_A=\operatorname{conv}\{v_x:\forall a\in A,\ b(x,a)=1\},
\tag{21}
\]

where \(\operatorname{conv}\varnothing=\varnothing\). Consequently

\[
\left[\forall x\in X,\ (\forall a\in A\ b(x,a)=1)\Rightarrow b(x,q)=1\right]
\quad\Longleftrightarrow\quad F_A\subseteq F_q.
\tag{22}
\]

**Proof.** Write \(p=\sum_x\lambda_xv_x\), with \(\lambda_x\ge0\) and \(\sum_x\lambda_x=1\). For any coordinate \(q\),

\[
1-p_q=\sum_x\lambda_x(1-b(x,q)).
\tag{23}
\]

Every summand is nonnegative. Thus \(p_q=1\) exactly when every \(x\) with \(\lambda_x>0\) satisfies \(q\). Applying this to every \(a\in A\) proves (21), including empty antecedents and impossible antecedents. If the left side of (22) holds, every generator on the right side of (21) belongs to \(F_q\), and so does its hull. Conversely a counterexample row supplies a generator in \(F_A\setminus F_q\). ∎

Conjunction is ambient intersection. Its associativity, commutativity, idempotence, and unit \(P_b\) hold on every site. If \(A\subseteq B\), then \(F_B\subseteq F_A\); inclusion is transitive. Thus weakening and chaining of entailments are ambient. Most significantly, (22) binds those native operations to the source table without an implication-specific certificate. This is the construction in the pinned implication-geometry document [3], with all quantifiers shown.

For clarity, the interpretation uses distinct sorts. The **extent sort** consists of the conjunction extents \(E_A=\{x:\forall a\in A\ b(x,a)=1\}\), with the empty extent adjoined if needed. Its encoding sends \(E_A\) to \(F_A\) and the empty extent to the empty face. This map is well defined by (21), reflects equality because \(v_x\in F_A\) exactly when \(x\in E_A\), and preserves intersection and inclusion by (21)–(22). Its geometric domain is the meet-generated family of the marked faces, with the empty face adjoined. The **individual sort** retains distinct labelled records \((x,v_x)\). The encoding \(x\mapsto(x,v_x)\) is a section of the projection back to \(x\), even when several rows have the same coordinates. The **point/signature sort** used next is separate from both of these sorts.

### 7.3 Exactly which pointwise illegal states are excluded?

Let \(V_b\subseteq\mathcal P([m])\) be the distinct row intents

\[
v(x)=\{q:b(x,q)=1\}.
\]

For \(p\in P_b\), read its face signature as \(s(p)=\{q:p\in F_q\}\). The point \(p\) is generally not a Boolean valuation vector; the signature \(s(p)\) is one.

**Theorem 11 (exact signature and Horn classification).** The signatures of all points of \(P_b\) are precisely

\[
\mathsf{Meet}^{+}(V_b)=
\left\{\bigcap_{v\in W}v:\varnothing\ne W\subseteq V_b\right\}.
\tag{24}
\]

They are exactly the Boolean valuations satisfying all positive implications \(A\Rightarrow q\) and denials \(A\Rightarrow\bot\) true on the rows of \(b\). In particular, the hull introduces no violation of any such input-valid law. It introduces no new Boolean signatures at all if and only if \(V_b\) is closed under nonempty intersections.

**Proof.** Equation (23) says that the signature of a convex combination is exactly the intersection of the row intents having positive weight. Conversely the uniform barycenter of any nonempty set of rows has that intersection as its signature, proving (24).

Every implication and denial true in all rows is preserved by nonempty intersection: if an antecedent is a subset of the intersection, it is a subset of every selected row. Every consequent belongs to every selected row, and a denial would contradict the existence of any selected row.

Conversely, suppose \(t\subseteq[m]\) satisfies all those laws. Let \(W_t=\{v\in V_b:t\subseteq v\}\). If \(W_t=\varnothing\), the denial \(t\Rightarrow\bot\) is true on all rows and false at \(t\), a contradiction. If \(\bigcap W_t\) strictly includes \(t\), choose \(q\in(\bigcap W_t)\setminus t\). The implication \(t\Rightarrow q\) is true on all rows and false at \(t\), again a contradiction. Hence \(t=\bigcap W_t\), proving the characterization. Equality with \(V_b\) is equivalent to nonempty-intersection closure by (24). ∎

This theorem gives a nontrivial exact exclusion boundary. For rows \(10\) and \(01\), the midpoint has signature \(00\). It violates none of the input-valid implications or denials, but it is not one of the original rows. Therefore the hull excludes Horn-inconsistent signatures, not every signature absent from an arbitrary row set.

To instantiate (7) on this point/signature sort, take candidate signatures \(\mathcal P([m])\), legal signatures \(\mathsf{Meet}^{+}(V_b)\), and reading \(d(p)=s(p)\). Encode a legal signature \(t\) by the barycenter of **all labelled rows** whose intents extend \(t\). The proof of Theorem 11 shows that these rows form a nonempty set with intersection exactly \(t\). Hence this barycenter has signature \(t\), proving \(d\rho=\operatorname{id}\). This encoding commutes with row renaming and allows duplicate rows. Its selected barycenters need not exhaust the entire hull, as Theorem 3 correctly distinguishes from exclusion.

Likewise, if complementary predicates are both marked by faces, a mixture of opposite truth assignments can lie on neither face. Pointwise excluded middle is not absorbed by those two face readings. Original row labels remain available for questions requiring actual input individuals. No claim that every geometric point is an original individual is made.

### 7.4 An exact dimension theorem for arbitrary finite incidence

The preceding construction uses at most \(m\) coordinates. A sharper complete criterion is possible.

An **extended exposed-face realization** of \(b\) consists of points \(p_x\in\mathbb R^d\), their nonempty hull \(P\), and marked exposed faces, allowing full and empty marks, such that \(p_x\in F_q\) exactly when \(b(x,q)=1\). Distinct labels may refer to the same point. This is appropriate when primitive predicate data cannot distinguish those labels; the label-to-point map is retained.

Let

\[
\mathsf S(b)=\{S\in\mathbb R^{X\times[m]}:
S_{xq}=0\text{ if }b(x,q)=1,
\quad S_{xq}>0\text{ if }b(x,q)=0\}.
\tag{25}
\]

The set is nonempty, since \(S_{xq}=1-b(x,q)\) is one choice.

**Theorem 12 (exact exposed-face dimension).** The minimum affine dimension of an extended exposed-face realization is

\[
d_{\mathrm{face}}(b)=
\min_{S\in\mathsf S(b)}
\bigl(\operatorname{rank}[\mathbf1\ S]-1\bigr).
\tag{26}
\]

In particular, a realization in \(\mathbb R^d\) exists if and only if the right side is at most \(d\).

**Proof.** In a realization, choose a nonnegative affine slack \(h_q\) on \(P\) with zero set \(F_q\). For a proper nonempty exposed face, an exposing affine functional gives such a slack. Use constant zero for a full mark and constant one for an empty mark. Set \(S_{xq}=h_q(p_x)\). Then \(S\in\mathsf S(b)\). Because all \(h_q\) are affine, for some real matrix \(A\),

\[
[\mathbf1\ S]=[\mathbf1\ P_{\mathrm{coords}}]A.
\]

The augmented coordinate matrix has rank at most \(d+1\), proving the necessary rank bound.

Conversely choose \(S\in\mathsf S(b)\) and place \(x\) at its row vector \(S_x\in\mathbb R^m\). All coordinates are nonnegative. The zero set of coordinate \(q\) on the hull gives precisely the required marked face, with empty/full cases understood as above. The affine dimension of the row set is \(\operatorname{rank}[\mathbf1\ S]-1\): subtracting one augmented row from the others identifies the rank with one plus the dimension of their difference span. Identify that affine span with \(\mathbb R^d\) and transport the affine slacks. This attains the rank bound. The set of possible ranks is a nonempty finite set of integers, so its minimum is attained. ∎

The theorem includes \(|X|=1\), \(m=0\), duplicate rows, and all-true or all-false predicates. For \(m=0\), the augmented matrix is the nonzero all-ones column and the minimum is zero. Requiring distinct geometric points for distinct labels is an additional condition and changes (26); two identical all-true rows illustrate this immediately.

The dimension can be forced arbitrarily high. Let \(X=[n]\), with predicate \(q_j\) true exactly when \(x\ne j\). Every slack matrix in (25) is a positive diagonal matrix, so (26) gives \(d_{\mathrm{face}}=n-1\). A simplex realizes the bound. In contrast, if \(q_j\) is true exactly at \(j\), an \(n\)-gon realizes the table in dimension two for \(n\ge3\). Dimension one is impossible because a segment has only two nonempty proper exposed faces, whereas these \(n\) singleton marks must be distinct. This proves a sharp distinction between the two incidence families, rather than merely defining a least dimension.

## 8. Truth tables: the requested control and the unavoidable boundary

### 8.1 Independently stored derived answers

To make the negative control precise, use the same signature as §7, including designated conjunction and entailment readings. A raw answer table independently stores primitive bits \(b(x,q)\), derived conjunction bits \(c(x,A)\), and, if requested, entailment bits \(j(A,q)\). In the fiber over fixed \(b\), its domain is

\[
Q_b=\{b\}\times\{0,1\}^{X\times\mathcal P([m])}
\times\{0,1\}^{\mathcal P([m])\times[m]}.
\]

Thus all derived bit assignments are permitted while the source is held fixed; all primitive assignments are possible across fibers. The designated native observations are fixed to their respective cell projections on **every** raw input. Recomputing them from other cells is a different export and is not an admissible level-0 replacement for these projections.

Legal subject states satisfy

\[
c(x,A)=\bigwedge_{a\in A}b(x,a),\qquad
j(A,q)=1\ \Longleftrightarrow\
\forall x\,[c(x,A)=1\Rightarrow b(x,q)=1].
\tag{27}
\]

The legal source is identical on the two sides of the comparison. The face interpreter reads the designated conjunction by intersection and entailment by inclusion; the raw interpreter reads their independently stored cells.

There are explicit raw counterexamples. On one row, \(a=b=1\) and \(c_{a\land b}=0\) violates conjunction introduction. The row \(a=0,b=1,c_{a\land b}=1\) violates weakening to \(a\). With \(a=1,b=0,c(x,\{a\})=1\), a stored entailment bit claiming \(a\Rightarrow b\) violates the second equation in (27). These are well-formed raw configurations and are impossible under the corresponding face readouts.

Thus (27) is not ambient in the independent-answer interface. With no local rules supplied, an evaluator or verifier checking (27) places it in the external tier. A separately supplied local Boolean-circuit normalization could move a computation to the local tier; its original raw cells would still fail raw exclusion.

This is the precise interpretation of the requested raw control **in which inconsistent derived entries are representable**. It expressly adds derived-answer fields to the primitive incidence data. It does not claim those fields were present in the pinned primitive-only input schema [3].

### 8.2 Primitive-only truth tables cannot receive the same verdict

For a finite set \(X\), let a predicate column be a function \(u:X\to\{0,1\}\). With pointwise conjunction and pointwise order,

\[
(u\wedge v)(x)=\min(u(x),v(x)),\qquad
u\le v\Longleftrightarrow\forall x\ u(x)\le v(x),
\]

the support map

\[
u\longmapsto\{x:u(x)=1\}
\tag{28}
\]

is a bijection preserving and reflecting conjunction and order. The inverse sends a subset to its indicator. Hence the conjunction, inclusion, and monotonicity laws hold for every such table. They also hold when conjunction is interpreted logically from primitive bits rather than materialized as a cell.

Every primitive Boolean matrix is legal for the arbitrary finite predicate data in [3]. There is no inconsistent primitive entry unless an additional relation between predicate symbols has been specified. Assigning it the same negative verdict as §8.1 would contradict (28) and the literal universal-validity requirement.

A distinct, valid comparison concerns query access. Suppose the native observation language permits only individual cell probes and a bounded number of such probes. On \(N\) rows with every \(a_i=b_i=1\), a deterministic correct evaluator of \(a\Rightarrow b\) must inspect every \(b_i\): flipping an uninspected \(b_i\) to zero leaves its transcript unchanged and reverses the answer. Thus no fixed bound works for all \(N\). This proves a readout bound for that specified interface. It does not prove that primitive truth tables admit inconsistent conjunctions, and it does not apply after adding global quantification, scanning, or subset testing as native operations.

The requested separation is therefore exact for §8.1 and interface-relative for §8.2. A single blanket negative for both is mathematically unavailable.

## 9. Convex mixtures

Let \(V=\{v_1,\ldots,v_k\}\subseteq\mathbb R^d\) be a finite nonempty set of possible pure states. The candidate mean-state domain is \(\mathbb R^d\). Legal states are means of probability distributions on \(V\). Native preparation is \(P=\operatorname{conv}V\); the state sort is \(p\in P\), with barycentric operations

\[
\mu_{\lambda}(p_1,\ldots,p_r)=\sum_{i=1}^r\lambda_i p_i,
\qquad \lambda_i\ge0,\quad\sum_i\lambda_i=1.
\tag{29}
\]

The coefficients and their simplex type are structural data.

**Theorem 13 (exact mixture realization and obstruction).**

1. The possible means are exactly \(P\).
2. Every operation (29) on states in \(P\) returns a state in \(P\). Iterated mixtures flatten according to multiplication of coefficients.
3. Let \(F:\operatorname{aff}(K)\to W\) be an affine injection into a real affine space. If \(F(K)\) equals a convex native state domain, then \(K\) is convex. Conversely, in the class of all convex state domains, a convex \(K\) with its inherited mixture operations has this absorption and exclusion property.

**Proof.** A probability distribution \((\alpha_j)\) has mean \(\sum_j\alpha_jv_j\), a point of the hull; a hull expression defines such a distribution. Write \(p_i=\sum_j\alpha_{ij}v_j\). Then

\[
\sum_i\lambda_ip_i
=\sum_j\left(\sum_i\lambda_i\alpha_{ij}\right)v_j.
\tag{30}
\]

The new coefficients are nonnegative and sum to one. This proves closure and the exact flattening law. Repeated rearrangement of the finite sum proves compatibility of all parenthesizations of the same weighted experiment.

For the obstruction, let \(a,b\in K\). Convexity of \(F(K)\) gives \(k\in K\) with \(F(k)=(1-t)F(a)+tF(b)=F((1-t)a+tb)\). Injectivity on \(\operatorname{aff}(K)\), not merely on \(K\), gives \(k=(1-t)a+tb\). Conversely the identity correspondence on any convex \(K\) has the stated property by the definition of convexity. ∎

The ambient injectivity assumption is essential: projecting \(\{(t,t^2):0\le t\le1\}\) onto its first coordinate is a bijection onto an interval although the source set is not convex. For the narrower class of finite-hull domains, the exact affine image must additionally be a polytope; statement 1 handles the finite-generator benchmark.

The state reading is the vector itself, so for mean states \(d\) and \(\rho\) are identities on \(P\). Every vector outside \(P\) is unrepresentable in this typed state sort, and exact coverage holds. If the subject state instead includes the chosen probability distribution, the mean map is injective exactly when the distinct vectors in \(V\) are affinely independent. Independence proves uniqueness by subtracting two coefficient vectors with sum one. A nonzero affine dependence has coefficient sum zero; its positive and negative coefficients have the same positive total, so normalizing these two parts gives distinct probability distributions with the same mean. In the dependent case an encoding of the distribution must retain additional data.

For the linked mixing example [4], let \(G\) be the supplied finite linear group and take \(V=Gx\). Each \(g\in G\) permutes \(V\), so \(g(P)=P\). Further group actions and further mixtures add no reachable mean states. The source UI's independent target field may still ask about a point outside \(P\); a query candidate is a different sort from a produced reachable state.

Affine changes of coordinates preserve (29) because

\[
F\!\left(\sum_i\lambda_ip_i\right)=\sum_i\lambda_iF(p_i)
\quad\text{when }\sum_i\lambda_i=1.
\]

This proves coordinate covariance. It does not license negative mixture probabilities: for \(P=[0,1]\), \(2\cdot1-1\cdot0=2\notin P\). Nor is “a non-convex state” a property of a single vector; the excluded states are vectors outside the specified reachable set.

For comparison, an unconstrained coordinate or scatter-plot state sort is \(\mathbb R^d\), so it admits outside points. For \(V=\{0,1\}\), the stored point \(2\) is an explicit witness. Membership becomes externally policed if an additional hull-membership verifier is used. The same plot restricted to points in \(P\) is the positive typed-state interface.

## 10. Continuous dynamics and conservation

### 10.1 The native level-set interface

Fix a smooth manifold \(M\) without boundary, a smooth function \(H:M\to\mathbb R\), and an energy value \(E\) with nonempty level

\[
L_E=H^{-1}(E).
\]

Native level-set formation is a declared geometric primitive. Native state and trace sorts are respectively \(x\in L_E\) and maps \(\gamma:[0,T]\to M\), for varying \(T\ge0\), whose images lie in \(L_E\) and which are piecewise \(C^1\) as maps into the ambient manifold. This definition also applies to singular levels. Endpoint evaluation, restriction with time origin shifted to zero, and concatenation with matching endpoints are native. Durations \(T,U\) concatenate to \(T+U\). Global differentiability at the join is not silently assumed. Parameterizations are retained whenever time is a target observable.

Every trace satisfies \(H(\gamma(t))=E\) at every time. Therefore no transition between different energy levels is a reading of a trace in this sort. Relative to the subject of energy-compatible traces, the identity encoding has exact coverage. An unindexed union of states from several levels would not suffice: a transition must preserve the common level index.

Constructing this site from a physical dynamics requires a compatibility theorem. It cannot be inferred from a picture of a contour.

### 10.2 Exact conservation criterion

**Theorem 14 (flow preservation).** Let \(X\) be a \(C^1\) vector field on \(M\), with its unique local flow \(\phi\). Then

\[
\forall x\ \forall t\in I_x,\quad H(\phi_t(x))=H(x)
\quad\Longleftrightarrow\quad
dH_x(X_x)=0\text{ for every }x\in M.
\tag{31}
\]

Here \(I_x\) is the maximal interval on which the trajectory starting at \(x\) exists. If \(E\) is a regular value of \(H\), the single level \(L_E\) is flow-invariant if and only if \(dH(X)=0\) everywhere on \(L_E\).

**Proof.** Differentiating the left side of (31) at \(t=0\) proves necessity. Conversely the chain rule gives

\[
\frac{d}{dt}H(\phi_t(x))
=dH_{\phi_t(x)}(X_{\phi_t(x)})=0.
\]

Integrating on the connected interval \(I_x\) proves sufficiency.

For a regular value, \(L_E\) is a smooth embedded submanifold with tangent space \(\ker dH\). The tangency condition restricts \(X\) to a \(C^1\) vector field on \(L_E\). Its local solutions coincide with ambient solutions by uniqueness. For a trajectory starting on \(L_E\), the times at which it remains on \(L_E\) form a relatively open set by this local argument and a relatively closed set by continuity of \(H\). The set is nonempty, so connectedness of \(I_x\) gives invariance. Necessity again follows by differentiation. ∎

For an autonomous one-degree-of-freedom Hamiltonian,

\[
X_H(q,p)=(H_p,-H_q),\qquad
dH(X_H)=H_qH_p-H_pH_q=0.
\tag{32}
\]

Thus all finite closed trajectory segments, reindexed from time zero, bind to the level-set trace interface, including at critical points; the all-level argument does not require regularity of individual levels. Theorem 14 separately covers complete maximal existence intervals, including open or unbounded intervals.

The single-level regularity hypothesis cannot simply be removed. For \(H(q,p)=q^2\), \(E=0\), and \(X=\partial_q\), the derivative \(dH(X)=2q\) vanishes on \(L_0\), but \(q(t)=t\) leaves that level immediately. This does not contradict (31), whose tangency condition is global.

### 10.3 A sharp obstruction and the unabsorbed dynamics

For the damped oscillator

\[
X(q,p)=(p,-q-cp),\quad c>0,\qquad
H(q,p)=\tfrac12(q^2+p^2),
\]

one has \(dH(X)=-cp^2\). At every point with \(p\ne0\), energy changes. Therefore no correspondence that preserves this \(H\), preserves time, and intertwines the full source dynamics can map all those trajectories into fixed-energy traces. Otherwise energy would be constant after the correspondence and hence before it, contradicting the displayed derivative. Theorem 14 supplies both sides of this classification.

Conservation alone does not recover the prescribed timed dynamics. For the undamped Hamiltonian \(H=(q^2+p^2)/2\), the constant trace \(\gamma(t)=(1,0)\) remains in \(L_{1/2}\), but

\[
\dot\gamma(t)=(0,0)\ne X_H(1,0)=(0,-1).
\]

It is illegal for the subject of solutions of Hamilton's equation. Reversed or incorrectly reparameterized motion supplies further examples. The differential equation, initial data, and any time parametrization requirements must be retained as additional constraints. An explicit derivative/equality check can enforce them, but this is not exclusion by the level-set trace sort alone. No general finite algorithm for checking arbitrary smooth-function identities is asserted.

An unconstrained time-series table admits, for example, successive states \((1,0)\) and \((2,0)\), whose energies differ. Filtering such a table by energy equality is extrinsic. Putting both endpoints in the same native level-set sort enforces conservation directly.

## 11. Post-hoc signed plots

### 11.1 The relevant subject includes the fixed input

A signed rank rail natively displays ordered rational values, their signs, equality groups, and zero positions. A fixed input matrix or Boolean table is additional source data. A chart being ordered correctly does not establish its algebraic relation to that input.

The Q54 source [5–6] uses a one-dimensional coefficient rail for quadratic forms and grouped pairs \((R,H)\) for Boolean implication. A one-dimensional rail of signs of \(R\) is a verdict-preserving projection of the latter, not the full original Boolean chart. Both distinctions matter for specifying \(\mathcal C\).

For the exclusion test, fix the source \(b\). Choose the candidate state sort to be indexed coefficient tuples, indexed sign tuples, or indexed residual tuples, according to what the view exports. Legal tuples are those arising from a valid certificate for that same \(b\). Pins or groups retain their index lists; the raw reading returns the corresponding tuple. A canonical chart gives a section of this reading on the legal tuples. If a display deliberately omits indices or multiplicities, its target is the corresponding coarser data, not an indexed tuple. For the quadratic case legality permits every rational diagonalizing certificate, independently of any particular generator's pivot order. The verifier receives the actual matrix witness and checks its agreement with all plotted marks and group/index information.

### 11.2 Rational quadratics

For a symmetric rational matrix \(A\), a congruence certificate supplies an invertible rational \(B\) and a diagonal rational \(D\) such that

\[
B^{\mathsf T}AB=D.
\tag{33}
\]

Checking (33), diagonality, invertibility, and agreement of every plotted mark and index group with \(D\) is a finite exact rational computation. It is external to the bare rail. It gives

\[
x^{\mathsf T}Ax\ge0\text{ for all real }x
\quad\Longleftrightarrow\quad
d_i\ge0\text{ for every diagonal entry of }D.
\tag{34}
\]

Indeed, putting \(x=Bz\) gives \(x^{\mathsf T}Ax=\sum_i d_i z_i^2\). A negative coefficient gives the rational counterexample \(x=Be_i\). The kernel is spanned by the columns \(Be_i\) with \(d_i=0\), since invertibility reduces \(Ax=0\) to \(Dz=0\).

For completeness, every rational symmetric matrix admits such a certificate. If a diagonal entry is nonzero, choose that coordinate vector first. If all diagonal entries vanish but \(a_{ij}\ne0\), choose \(e_i+e_j\), whose quadratic value is \(2a_{ij}\ne0\). Extend this rational vector to a rational basis. With the first diagonal entry \(d\ne0\), subtract \(a_{1j}/d\) times the first basis vector from each subsequent basis vector to eliminate its cross term. Recurse on the remaining symmetric block. If every entry vanishes, the remaining block is already diagonal. All basis changes are rational and invertible, and the dimension decreases. This proves completeness without a semantic oracle.

**Proposition 15.** Source consistency for (33) is not enforced by the rail syntax.

**Proof.** Fix \(A=I_n\). For every invertible \(B\), each diagonal entry of \(B^{\mathsf T}B\) is the positive squared norm of a nonzero column. A negative or zero pin is a well-formed rail configuration but cannot be a valid coefficient of a diagonal congruence certificate for this source. Thus the raw exclusion profile omits source consistency.

For the stronger observation obstruction, consider the same one-pin positive chart with sources \(A=[1]\) and \(A=[-1]\). The former has the valid certificate \(B=[1],D=[1]\); the latter cannot have a positive congruence coefficient. If the interface observes only the rail and opaque source identity, its native reducts are isomorphic. Theorem 4 excludes any native rail-only consistency test. The supplied rational verifier of (33), together with chart agreement, restores the binding externally. ∎

This is not a lower bound for an augmented geometry exposing and operating on all matrix entries. Such an augmentation may perform additional algebra, and must receive its own resource profile.

Every bare sign tuple \(s\in\{-1,0,1\}^n\) is realizable for **some** matrix: take \(A=D=\operatorname{diag}(s)\), \(B=I\). Consequently the assertion that arbitrary quadratic sign tuples are globally unrealizable is false. The obstruction is consistency with the fixed \(A\).

The rail absorbs the sign/order properties of the numbers supplied to it. It does not absorb the source quadratic's change-of-basis identity or the source-to-coefficient binding. A short sign readout after checking (33) remains useful, but it belongs to a different resource account from a native derivation of (33).

### 11.3 Boolean residuals

For a fixed table, premises \(\Gamma\), and conclusion \(Q\), Q54 computes

\[
G(x)=\sum_{P\in\Gamma}(1-P(x)),\qquad
H(x)=1-Q(x),\qquad R(x)=G(x)-H(x).
\tag{35}
\]

Since \(G\) is a nonnegative integer and \(H\in\{0,1\}\),

\[
R(x)<0\quad\Longleftrightarrow\quad G(x)=0\text{ and }H(x)=1.
\tag{36}
\]

Thus a negative residual is exactly a counterexample row, and nonnegative residuals at all rows certify the implication. This is a direct proof of the finite external certificate's soundness and completeness.

Fix a one-row source where every premise and the conclusion are true. Its required residual is zero. A negative rail pin is nevertheless well-formed syntax. For the two-coordinate chart, the required pair is \((0,0)\), and a supplied \((-1,1)\) is incorrect for that source. No rail or plane order relation forces equations (35); a verifier comparing the plotted values with the source entries supplies them externally.

As in the quadratic case, bare sign realizability is not the obstruction. With one premise \(P\) distinct from \(Q\), the rows

\[
(P,Q)=(1,0),\ (1,1),\ (0,1)
\]

give respectively negative, zero, and positive residuals. Independent rows realize every sequence of these signs. The full pair chart has additional universal numerical restrictions, such as \(H\in\{0,1\}\); plotting arbitrary real pairs can violate even those. Neither fact repairs binding to a particular source table.

In the declared Q54 rendering interface the source-specific algebra is supplied outside the plot, and there is no plot-local rule system computing it. Its binding obligations are therefore external. Translating the algebra into an augmented local machine would change the interface, not retroactively change the tier of the bare plot.

## 12. Uniform benchmark ledger

The same tests are used in every row: native operation/source binding; universal validity over the entire stated domain; and raw exclusion under an explicit reading. “External” refers to the supplied recovery/checking procedure. Without that procedure the corresponding claim is unsupported, rather than true by default.

| Subject and precisely declared interface | Ambiently absorbed | Local or external obligations | Raw illegal-state exclusion |
|---|---|---|---|
| Perfect matchings; boundary gluing and path tracing; matching-color subdivision ignored | Bijection, composition associativity, units, inversion | None for these laws | Every non-bijection excluded; exact coverage modulo subdivision |
| Q01 serialized permutation paths with one-copy gluing | Path incidence and any already enforced no-repeat type | Prescribed permutation product is external; Theorem 7 blocks its native binding | Actual permutation-word type excludes duplicate entries; raw \([n]^n\) does not |
| Q01 complete finite-category table, opaque arrow colors | Typed endpoints; native path concatenation as such | Ground subject product package native exactly for discrete \(C\); otherwise table-dependent in this protocol | Mismatched types excluded; false product declarations are not enforced by raw incidence |
| Directed graphs with their full native incidence and literal gluing | Specified graph composition | None for that binding | Exactly the explicitly imposed incidence/interface conditions |
| Acyclic directed graphs with reflexive reachability | Reflexivity, antisymmetry, transitivity | Correct binding to a specified input poset; cover-only canonicity if demanded | All violations of the three order axioms excluded; redundant edges still possible |
| Injective placements in coordinatewise order on \(\mathbb R^d\) | Poset axioms | An input poset embeds exactly when \(\dim(P)\le d\) | No non-poset reading; arbitrary rotations are not order symmetries |
| Boolean row hull with exposed predicate faces, conjunction by intersection | Conjunction laws and entailment monotonicity; conditional on the bound input, every input-valid Horn implication and denial | Dimension threshold (26); retain row labels when individual identity matters | Exactly Horn-inconsistent signatures excluded; exact original signatures iff nonempty-meet-closed |
| Raw adjacency entries read as the order itself | Only the stated cell/type constraints | Order axioms need completion or a check | Explicit nonreflexive, cyclic, and nontransitive matrices permitted |
| Raw answer table with independent designated compound/entailment cells | Primitive bit type | Equations (27) externally checked, or locally computed if such rules are supplied | Inconsistent stored answers permitted |
| Primitive-only truth table with extensional conjunction/order | Conjunction, intersection/inclusion, monotonicity | No such inconsistency to remove; bounded-probe query cost is separate | All primitive Boolean tables are legal absent additional relations |
| Convex-hull mean states with simplex-weighted operations | Convex closure and mixture flattening; affine coordinate covariance | Distribution identity, group-input validity, and signed operations are separate | Every outside mean excluded; exact coverage for mean-state semantics |
| Piecewise smooth traces in one fixed energy level | Conservation | Binding to source flow iff (31); prescribed timing and differential equation remain additional | Energy-changing traces excluded; incorrect dynamics can remain |
| Q54 residual and coefficient plots with no source-algebra primitives | Order/sign facts of supplied coordinates | Residual and congruence identities verified externally | Incorrect charts for the fixed source remain representable |
| Unconstrained coordinates, time series, or scatter plots | Their declared numerical/sequence syntax | Hull membership or conservation must be checked | Outside points and energy-changing records permitted |

The local tier is witnessed independently by (12). None of the bare negative controls comes with a geometry-local normalizer that enforces its target laws. A finite semantic lookup table is not promoted to that tier merely because each table rule changes two adjacent labels.

## 13. Relation to previous work

### 13.1 Shimojima

Shimojima's operational account distinguishes permitted diagram-producing actions, constraints on their results, and semantic indication. His refined free ride requires a composite permitted action to force a diagram fact that no individual instruction requires; correctness additionally requires the target entailment. [8, Definitions 4.1–4.2]

Ambient absorption supplies a structural guarantee that can support such an inference. To identify an actual free ride, also give the premise-building actions, the independently readable conclusion, and the individual-instruction condition. Universal truth of an equation alone does not establish that operational episode. The present framework also records preparation, operation binding, local normalization, and the set of invalid readings excluded. It makes no measured claim about perception or human inference time.

### 13.2 Q01 and Q54

Q01 fixes graph incidence, labels, interfaces, and composition, then proves a sufficient structural distinction using forward equal-color contractions. Section 5 explicitly separates that directed protocol from its ambient-subdivision quotient. Theorems 7–8 recover the same list obstruction and discrete-category classification for both; they do not identify the predicates on arbitrary operations. Sections 1–4 explain why these are operation-binding facts and why they do not imply a verdict for every alternative list interface. [1–2]

Q54 establishes certificate-producing constructions and independent checking for its declared schemas. Its review explicitly distinguishes common refinement rules, authored adapters, and the visual templates. [5–6] The present classification leaves that correctness intact. It separately asks whether the displayed geometry forces the source-specific algebra. Proposition 15 and (35)–(36) locate the external binding exactly.

### 13.3 Coherence and the broader substrates

Monoidal graphical coherence characterizes equality of terms in a specified categorical language by equality of diagrams. Selinger's Theorem 3.1 uses planar graphical equivalence, with its stated progressiveness qualification; Theorem 3.12 for symmetric monoidal categories uses diagram isomorphism. These are different equivalence relations. [9–10]

Coherence directly supports the matching case. The order threshold, affine slack factorization, convex-mixture equation, and differential identity require additional structures and separate proofs. Packaging an ordered set or a convex domain in a category does not make those realization theorems consequences of monoidal coherence. The common framework here is typed interpretation with declared operations and observations; its proofs can be order-theoretic, affine, or differential.

## 14. Completion, verification, and limits

### 14.1 Claims discharged

| Requested component | Result |
|---|---|
| Exact ambient/local/external taxonomy | Definitions (5)–(11); unsupported case explicit; strictness Proposition 2 |
| Renaming and substrate invariance | Theorem 1 |
| Exact image condition and graded exclusion | (13), Theorem 3, raw/normalized/filtered distinction |
| Sharp noncategorical realization theorem | Theorem 9; independently Theorem 12 |
| Exact finite logical exclusion theorem | Theorem 11 |
| Continuous classification and obstruction | Theorem 14 and damped-oscillator obstruction |
| Q01 wire/list/table controls | Propositions 6 and Theorems 7–8, with the native protocol fixed |
| Poset, face, mixture, and energy benchmarks | §§6–10, each with all-configuration quantifiers |
| Raw table and post-hoc certificate controls | §§8 and 11; source data and derived-answer fields explicit |
| Literature comparison | §13 and bibliography |
| Scope boundaries rather than universal overclaim | Theorems 3–4, Proposition 5, §§5.5 and 8.2 |

### 14.2 What is and is not classified

The results classify the stated law packages in the stated interfaces. They do not classify diagrammaticity independently of primitives or all presentations of a semantically equivalent theory. Proposition 5 proves why transported native operations prevent that strengthening.

The requested negative control for primitive-only truth tables cannot be retained if it is intended to deny their conjunction or monotonicity laws: (28) proves those laws. The intended control with inconsistent derived entries has the exact negative proof in §8.1. Similarly, Q01's legal permutation paths already exclude duplicates, arbitrary sign sequences can be realizable for another source, and conservation does not imply the full dynamics. Each stronger claim has an explicit counterexample; it is not left as an open conjecture.

One-time construction and source validation remain visible in the account. Native operations are ideal mathematical primitives with declared resource costs, not assertions of constant-time implementation. No finite effective decision procedure for all smooth functions, all programs, or all possible native interfaces is claimed.

### 14.3 Executable checks

The accompanying complete program `Q56-verification.py` uses Python's standard library and exact integers or rational numbers. It checks small finite cases and the counterexamples. The general results are proved above; bounded enumeration is not substituted for their quantifiers. Run:

```bash
python3 Q56-verification.py
```

The program checks the wire/product correspondence, the Q01 transition invariant under every partition of the six vertices of two identity paths, nontrivial same-color contractions, every reduction order of signed words of length at most five on two generators, representative category tables, all binary relations through three labels, Boolean-hull signatures and Horn closure for all nonempty row sets through three predicates, the primitive/derived-table distinction, exact mixture identities, and the explicit continuous/certificate counterexamples.

Execution on 2026-11-30 completed with exit code 0 and the following output:

```json
{
  "status": "ok",
  "checks": {
    "array_triples": 19748,
    "bare_quadratic_sign_tuples": 120,
    "binary_relations": 531,
    "boolean_positive_supports": 6376,
    "boolean_row_sets": 274,
    "coverage_counterexamples": 1,
    "exact_dynamical_checks": 6,
    "finite_category_examples": 7,
    "finite_posets": 24,
    "gluing_vertex_partitions": 203,
    "nontrivial_contraction_steps": 8,
    "paired_face_dimension_examples": 7,
    "partition_contraction_states": 203,
    "permutation_pairs": 618,
    "permutation_triples": 226,
    "primitive_column_pairs": 64,
    "rational_mixture_identities": 80,
    "signed_words_all_reduction_orders": 1365,
    "standard_poset_linear_extensions": 48
  }
}
```

## References

All project references below were read at the request's pinned commit `38de95d`; no later repository version is silently substituted. The proofs in this paper specify the facts used from them.

1. DiagramaticMaximaliism, [Q01: Which presentation data distinguish native composition from encoding?](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q01.md).
2. DiagramaticMaximaliism, [Q01 submitted argument](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/responses/incorporated/Q01R.md), especially §§1–5.
3. DiagramaticMaximaliism, [Build a figure that proves implications](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/implication-geometry.md).
4. DiagramaticMaximaliism, [From allowed transformations to a mixing diagram](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/docs/domain-problems/mixing/README.md).
5. DiagramaticMaximaliism, [Q54 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/archive/docs/research/addressed/Q54.md).
6. DiagramaticMaximaliism, [Refinement diagrams: executable schemas and checker](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/38de95d/tools/refinement_diagrams/README.md).
7. Dushnik and Miller, “Partially Ordered Sets,” *American Journal of Mathematics* **63** (1941), 600–610. The product-order definition and attribution are also stated in David Lewis and Victor Souza, [The order dimension of divisibility](https://arxiv.org/abs/2001.08549), §1–2. The finite coordinate equivalence needed here is proved in Theorem 9.
8. Atsushi Shimojima, [Operational Constraints in Diagrammatic Reasoning](https://doi.org/10.1093/9780195104271.003.0006), in *Logical Reasoning with Diagrams*, Oxford University Press (1996), pp. 27–48; refined definitions on pp. 45–46. [Publisher entry](https://academic.oup.com/book/40816/chapter-abstract/348782756).
9. André Joyal and Ross Street, [The Geometry of Tensor Calculus, I](https://doi.org/10.1016/0001-8708(91)90003-P), *Advances in Mathematics* **88** (1991), 55–112.
10. Peter Selinger, [A Survey of Graphical Languages for Monoidal Categories](https://www.mscs.dal.ca/~selinger/papers/graphical.pdf), §§3.1 and 3.5, Theorems 3.1 and 3.12 and Caveat 3.2.
11. Raman Sanyal, Frank Sottile, and Bernd Sturmfels, [Orbitopes](https://arxiv.org/abs/0911.5436), *Mathematika* **57** (2011), 275–314. The finite-group special case needed in this paper is proved in §9 directly from its definition.


