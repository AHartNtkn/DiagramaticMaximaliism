**Under an algorithmic reading of your conditions, a universal construction exists for the entire class—but it loses all distinctions between proofs of the same sequent.** A stronger construction that faithfully identifies proofs modulo rule permutations encounters a complexity obstruction already for multiplicative linear logic with units.

This separates three questions:

1. Which consequence relations admit finite, polynomial-time-checkable relational certificates?
2. Which proof calculi admit efficient relational invariants that preserve a specified equivalence of proofs?
3. Which such invariants have correctness and composition defined by an independently specified class of geometric operations?

Your conditions substantially formalize the first question, partially constrain the second, and leave the third unspecified. The distinction matters because the first question has a general answer.

## 1. A universal construction permitted by the algorithmic conditions

The following proposition is a deduction from the specification.

### Proposition

Let \(L\) have a standard effective grammar of sequents and computably enumerable derivability. Then there exist:

\[
\Sigma_L,\qquad B_L,\qquad \mathcal C_L,\qquad \mathcal M_L
\]

satisfying the requested existence equivalence, polynomial-time checking, connective compositionality, isomorphism invariance, and the prohibition on storing inference applications or derivation ancestry.

If consequence in \(L\) validates identity and cut, the construction also admits computable identity and cut operations. All derivations of a fixed sequent induce isomorphic certificates.

The qualification is that the correctness checker executes a bounded computation of a recognizer for \(L\). Whether your phrase “do not quantify over sequent derivations” excludes that computation needs a more precise definition.

### 1.1 Boundary structures

Choose a finite relational signature for rooted, ordered formula trees and sequent lists. Use unary predicates for grammatical tags and binary relations for child positions and list successors. Encode propositional-variable names by finite bit paths, so infinitely many variable names do not require infinitely many relation symbols.

Write \(E(J)\) for the resulting structure. Choose the encoding so that

\[
E(J)\cong E(K)\iff J=K,
\]

where equality on the right means equality of the chosen canonical sequent syntax.

Recognition and decoding of these structures are polynomial-time operations. The formula translation is compositional: constructing

\[
E\bigl(c(A_1,\ldots,A_k)\bigr)
\]

adds a \(c\)-labelled root and child-position relations to disjoint copies of the argument trees.

Add a unary predicate \(\mathsf{Tick}\). Let \(D_n\) be a structure with \(n\) vertices, each satisfying \(\mathsf{Tick}\), and no other relation tuples. Define

\[
B_L(J)=E(J)\sqcup D_1,
\qquad
P(J,n)=E(J)\sqcup D_n.
\]

The symbol \(\sqcup\) denotes disjoint union. The added singleton does not affect connective compositionality.

### 1.2 Source correctness

Fix a deterministic machine \(T_L\) such that

\[
T_L(J)\text{ accepts}\iff L\vdash J.
\]

Such a machine can be obtained effectively from an effective finite calculus by enumerating and checking finite derivations. Arrange that acceptance takes at least one transition.

For a derivable \(J\), let \(\tau_L(J)\) be its first accepting time. Define \(\mathcal C_L\) as the isomorphism closure of

\[
\left\{
P(J,n):
T_L(J)\text{ first accepts at transition }n
\right\}.
\]

Membership is polynomial-time decidable in the explicit size of the supplied structure:

1. Check that the vertices not satisfying \(\mathsf{Tick}\) form a valid structure \(E(J)\), and decode \(J\).
2. Check that the \(n\) tick vertices have no other labels or incident relation tuples.
3. Simulate \(T_L(J)\) for \(n\) transitions, accepting exactly when its first acceptance is at transition \(n\).

Since \(n\) vertices are explicitly supplied, this bounded simulation takes polynomial time in the input size. The structure records the conclusion and a cardinality. It records no inference application, derivation edge, or computation history.

### 1.3 Admissible homomorphisms

For structures of the displayed forms, require

\[
h:P(K,n)\longrightarrow B_L(J)
\]

to satisfy:

- Its restriction to \(E(K)\) is an isomorphism onto \(E(J)\).
- Every tick vertex maps to the unique tick vertex of \(B_L(J)\).

These are structural conditions on a supplied map. They are polynomial-time checkable: checking that a given bijection is an isomorphism does not require solving the problem of whether some isomorphism exists.

Consequently,

\[
\begin{aligned}
\exists P\in\mathcal C_L\;\exists h\in\mathcal M_L
\;(h:P\to B_L(J))
&\iff T_L(J)\text{ accepts}\\
&\iff L\vdash J.
\end{aligned}
\]

Soundness follows because the isomorphism restriction forces the source to encode the same sequent as the target. Completeness follows by taking \(P(J,\tau_L(J))\) and folding its tick vertices onto the target tick.

### 1.4 Rule permutations

For each derivable \(J\), there is exactly one isomorphism class of certificates **over the fixed target \(B_L(J)\)**.

Explicitly, if

\[
h:P\to B_L(J),
\qquad
h':P'\to B_L(J)
\]

are valid certificates, their syntax restrictions determine an isomorphism

\[
\alpha_{\mathrm{syn}}
=(h'_{\mathrm{syn}})^{-1}h_{\mathrm{syn}}.
\]

Both sources have \(\tau_L(J)\) tick vertices. Extend \(\alpha_{\mathrm{syn}}\) by any bijection between those vertices. Then

\[
h'\alpha=h.
\]

A derivation-to-certificate map can therefore ignore everything except the conclusion:

\[
Q_L(\pi)=
\left(
P(J,\tau_L(J))\longrightarrow B_L(J)
\right),
\qquad J=\operatorname{concl}(\pi).
\]

It is computable, although its running time need not be polynomial in \(|\pi|\). Every permutation of independent rules preserves its output up to isomorphism. So does every other change of derivation that preserves the conclusion.

### 1.5 Identity and cut

Write \(\kappa_L(J)\) for the canonical certificate of a derivable sequent.

Define

\[
\operatorname{id}_A=\kappa_L(A\vdash A).
\]

For certificates with a specified legal cut interface, compute the resulting sequent \(J\), run \(T_L(J)\) until acceptance, and return \(\kappa_L(J)\).

Cut admissibility guarantees termination. Whenever two compositions have the same resulting sequent, their certificates are isomorphic over its boundary. Thus identity and associativity hold on certificate isomorphism classes.

This operation produces a new structure and homomorphism. Ordinary composition of the displayed homomorphisms would not suffice: maps

\[
P_1\to B_L(J_1),
\qquad
P_2\to B_L(J_2)
\]

generally have incompatible domains and codomains.

### What this proves about the specification

With an effective boundary translation, the exact expressive power of such existential finite certificates is **computable enumerability**.

The converse is immediate: enumerate finite \(\Sigma_L\)-structures and finite maps into \(B_L(J)\), testing \(\mathcal C_L\) and \(\mathcal M_L\). This semidecides derivability.

Thus, under this reading,

\[
\boxed{
\text{effective finite relational certificates with polynomial checking}
\iff
\text{computably enumerable derivability}.
}
\]

Identity and cut add the corresponding closure requirements. The subformula hypothesis is unnecessary for this construction.

The problem is the interpretation of the checker. Its stated predicate is a bounded machine execution, with no variable ranging over sequent derivations. Nevertheless, that execution may perform proof search internally. If your prohibition excludes this, the specification needs a formal restriction on permitted checking procedures. Merely forbidding derivation records in the certificate does not exclude it.

## 2. The subformula property does not supply a size bound

The distinction between checking complexity and certificate size is essential here.

Full propositional linear logic has a finite cut-free sequent calculus with the subformula property, yet its provability problem is undecidable. Lincoln, Mitchell, Scedrov and Shankar prove undecidability in Theorem 3.7, cut elimination in Theorem A.3, and the subformula property in Corollary A.4. [curien.galene.org](https://curien.galene.org/ECI2023/Lincoln%2B-decision-LL.pdf?utm_source=chatgpt.com)

The reason that finitely many subformulas do not give finitely many possible sequents is visible in contraction:

\[
\frac{\vdash\Gamma,?A,?A}
     {\vdash\Gamma,?A}.
\]

Backward search can increase the multiplicity of \(?A\) without introducing another formula.

Moreover, if every derivable sequent \(J\) had some valid certificate of size bounded by a computable function \(b(J)\), derivability would be decidable: enumerate and check the finitely many candidates of size at most \(b(J)\). Hence no such bound can hold for that logic.

A useful efficiency requirement is therefore a bound relative to a **supplied derivation**,

\[
|Q_L(\pi)|\le p_L(|\pi|),
\]

rather than a bound relative to the conclusion alone. Your present statement imposes neither this bound nor a polynomial-time derivation-to-certificate translation.

## 3. Faithful proof identity gives a conditional obstruction

The permutation requirement currently says only

\[
\pi\equiv_L\rho
\quad\Longrightarrow\quad
Q_L(\pi)\cong_J Q_L(\rho),
\]

where \(\equiv_L\) is the equivalence generated by the permitted rule permutations.

The construction above satisfies this by identifying all proofs of \(J\). To preserve the specified proof identity, require the converse:

\[
\boxed{
\pi\equiv_L\rho
\iff
Q_L(\pi)\cong_J Q_L(\rho).
}
\tag{*}
\]

Here \(\cong_J\) means an isomorphism of source structures commuting with their maps to the fixed boundary \(B_L(J)\).

This strengthens the problem substantially.

### Conditional obstruction theorem

Suppose, for every calculus in the proposed class:

1. \(Q_L\) is computable in polynomial time.
2. Its finite structures and relation tuples are explicitly encoded.
3. Equation \((*)\) holds for the specified rule-permutation equivalence.

Then, for multiplicative linear logic with units and its standard permutation equivalence,

\[
\mathrm{NP}=\mathrm{PSPACE}.
\]

**Proof.** Heijltjes and Houston prove that deciding whether two MLL proofs with units are related by inference permutations is PSPACE-complete. [lmcs.episciences.org](https://lmcs.episciences.org/1625/pdf?utm_source=chatgpt.com)

Given two proofs, compute their relational certificates in polynomial time. A proposed isomorphism over their common boundary is a polynomial-size certificate: guess a bijection, check preservation and reflection of each relation, and check commutation with the boundary maps. Consequently, isomorphism of these certificates is in NP.

By \((*)\), proof equivalence would therefore be in NP. PSPACE-completeness gives

\[
\mathrm{PSPACE}\subseteq\mathrm{NP},
\]

hence equality. ∎

This argument does **not** assume graph isomorphism is in P. If the target equality were itself polynomial-time decidable, the stronger consequence would be \(\mathrm P=\mathrm{PSPACE}\).

The original one-way implication remains compatible with this result because it permits additional identifications. The obstruction also disappears if the translation is allowed superpolynomial cost.

There is a further issue with the input to a classification theorem: a consequence relation alone does not specify proof identity. Duplicating an axiom schema under two distinct rule names leaves derivability unchanged but introduces two one-step derivations that no permutation of independent rules interchanges. A theorem about faithful proof identity therefore needs a calculus and a specified proof congruence as input, or a presentation-independent substitute for that data.

## 4. What existing constructions establish

The literature supplies substantial positive results, with different choices of proof equivalence and composition.

| Setting | Established result and relevant qualification |
|---|---|
| Classical propositional logic | Hughes proves soundness and completeness using coloured cographs and skew fibrations, with polynomial-time correctness checking. The Annals paper also states a polynomial translation from sequent proofs with cuts to combinatorial proofs with encoded cuts. [annals.math.princeton.edu](https://annals.math.princeton.edu/wp-content/uploads/annals-v164-n3-p09.pdf?utm_source=chatgpt.com) |
| Intuitionistic propositional logic with \(\land,\Rightarrow\) | Heijltjes, Hughes and Straßburger give polynomial translations in both directions and characterize equality of their combinatorial proofs by **nonduplicating** rule permutations. The connective restriction and the restriction on permutations are part of the result. [lix.polytechnique.fr](https://www.lix.polytechnique.fr/~lutz/papers/icp.pdf?utm_source=chatgpt.com) |
| Multiplicative linear logic with units and exponentials | Acclavio constructs combinatorial proofs and an internal normalization procedure using a specially defined calculus and proof equivalence. The theorem does not provide an efficient faithful quotient by every standard unit or weakening permutation. [arxiv.org](https://arxiv.org/abs/2112.14962?utm_source=chatgpt.com) |

Composition is a separate obligation. *Normalization Without Syntax* proves confluence and strong normalization for intuitionistic combinatorial proofs, using a mechanism corresponding to **closed cuts**, with no abstraction below a cut. Its abstract mechanism applies to suitable existing notions of typed normal form; it does not construct those notions from arbitrary analytic calculi. [drops.dagstuhl.de](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.FSCD.2022.19?utm_source=chatgpt.com)

There is also research directed at families rather than individual logics. Ralph and Straßburger’s *Towards a Combinatorial Proof Theory* retains an MLL-style linear proof structure and varies the class of graph homomorphisms that handles structural rules. This produces families of substructural logics. The direction of construction starts from combinatorial data; it is not an algorithm accepting an arbitrary analytic calculus. [lix.polytechnique.fr](https://www.lix.polytechnique.fr/Labo/Lutz.Strassburger/papers/CPT.pdf?utm_source=chatgpt.com)

These results support a reusable mathematical mechanism:

\[
\text{linear proof constraints}
\quad+\quad
\text{a map accounting for structural rules}.
\]

A general theorem based on this mechanism would need hypotheses ensuring that arbitrary proofs factor in the required way, that the factors have independent polynomial correctness tests, and that cut respects the factorization. The cited results do not provide necessary and sufficient conditions for all finite analytic calculi.

## 5. Quantified, modal, higher-order and dependent extensions

### First-order logic: an established extension

Hughes’s *First-order proofs without syntax* extends combinatorial proofs to classical first-order logic without equality. Theorem 6.4 gives soundness and completeness; Theorem 14.3 gives polynomial-time correctness checking. The construction adds binding and unification dependencies to the graph-theoretic conditions. [arxiv.org](https://arxiv.org/pdf/1906.11236?utm_source=chatgpt.com)

Hughes, Straßburger and Wu subsequently prove a decomposition theorem and **full completeness**: every combinatorial proof is the image of a syntactic proof in their deep-inference system. Here full completeness is surjectivity of the translation; it does not by itself establish an exact quotient by all sequent-rule permutations. [arxiv.org](https://arxiv.org/abs/2104.13124?utm_source=chatgpt.com)

For unit-free first-order multiplicative linear logic, Hughes’s unification nets provide a more specific package: implicit existential witnesses, quadratic correctness checking, and local linear-time cut elimination. Their canonicity accounts for witness replacement as well as rule commutations. [arxiv.org](https://arxiv.org/abs/1802.03224?utm_source=chatgpt.com)

The extension of your input hypothesis must change. For example, the premise of a universal-left rule uses \(A[t/x]\), which need not be a literal subformula of \(\forall x\,A\). A quantified version needs a precise substitution-instance condition and explicit treatment of eigenvariable dependencies.

### Modal logic: family-level constructions exist

Acclavio and Straßburger establish sound and complete combinatorial proof systems for the normal and non-normal modal logics in the **S4-tesseract**. Their construction replaces cographs by relation webs and modifies the skew-fibration conditions to account for modalities. [lix.polytechnique.fr](https://www.lix.polytechnique.fr/~lutz/papers/CPKfinal.pdf?utm_source=chatgpt.com)

This gives a systematic family-level extension. It does not establish a compiler for every modal calculus satisfying an analytic condition, and its soundness/completeness theorem should not be treated as an automatic theorem about canonical proof identity or internal cut composition.

### Higher-order logic: distinguish derivability from full validity

For **derivability in a specified effective higher-order calculus**, the computable-enumerability argument of §1 still applies.

For **full standard higher-order validity**, there is an unconditional obstruction. Full second-order validity has no complete recursive axiomatization; Henkin’s completeness theorem instead uses general models. [Cambridge Core](https://www.cambridge.org/core/journals/journal-of-symbolic-logic/article/abs/completeness-in-the-theory-of-types1/551D2896D3C6F197030D3D8EEA911F1E?utm_source=chatgpt.com)

The necessary condition proved in §1 therefore gives:

\[
\boxed{
\text{Full second-order validity cannot have complete finite certificates
with decidable checking.}
}
\]

Polynomial checking is already too strong because even decidable checking would make the validities computably enumerable. This obstruction concerns full semantics, not Henkin semantics or the theorem set of a chosen effective calculus.

There is also a narrower obstruction to extending first-order unification nets. Unrestricted second-order unification is undecidable, including severely restricted instances studied by Levy and Veanes. [microsoft.com](https://www.microsoft.com/en-us/research/wp-content/uploads/2000/01/1-s2.0-S0890540100928773-main.pdf?utm_source=chatgpt.com) A construction that erases witnesses and then requires its checker to decide arbitrary higher-order unifiability cannot retain the first-order checking theorem. Supplying witnesses or restricting the admissible unification problems changes that question.

### Dependent logic: conversion must be included in the cost model

A dependent extension must specify at least:

- The judgments and contexts translated into boundary structures.
- The relations describing binding and dependencies.
- The action of substitution on certificates.
- The treatment of definitional equality.

The last item creates a concrete complexity issue. Even simply typed \(\beta\)-convertibility is TOWER-complete; Nguyên’s result also covers \(\beta\eta\)-convertibility. [lmcs.episciences.org](https://lmcs.episciences.org/14215?utm_source=chatgpt.com)

Thus a checker cannot silently invoke unrestricted conversion on compact terms while claiming polynomial time in those terms. Explicit conversion evidence can change the relevant certificate size, and restricted conversion can change the decision problem. Neither observation gives a general relational proof theorem for dependent type theories.

## 6. The classification that can presently be justified

There are three different conclusions.

**For the algorithmic certificate conditions:** the maximal class is exactly the computably enumerable consequence relations with effective syntax, together with identity and cut closure when those operations are required. The construction in §1 proves this. Every effectively presented logic in your proposed propositional class qualifies.

**For polynomial translations faithful to a specified proof equivalence:** equivalence must at least admit NP certificates through finite-structure isomorphism. This excludes a universal theorem covering standard MLL-with-units proof equivalence unless \(\mathrm{NP}=\mathrm{PSPACE}\). That condition is necessary; no sufficiency claim follows.

**For the intended notion of structural proofs without derivation syntax:** I do not have a necessary-and-sufficient characterization. The missing restriction is mathematically substantive: it must exclude bounded proof search hidden in correctness checking and unrestricted reproving hidden in cut composition, while admitting the graph-theoretic correctness tests and normalization procedures of the positive examples.

A precise strengthened research problem therefore needs to fix three additional pieces of data:

\[
\boxed{
\text{permitted correctness predicates},\qquad
\text{permitted composition operations},\qquad
\text{the proof equivalence to preserve}.
}
\]

Once those are fixed, maximal-subclass questions become determinate. The existing literature demonstrates reusable constructions across specified families; analyticity alone does not supply the required classification.
