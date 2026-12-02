# Q99 PROOFS — General theory, impossibility boundaries, and the exact executable fragment

**Disposition:** the unrestricted positive specification is refuted. The corrected policy-relative specification below has a sound executable certificate checker. Its restrictions are stated explicitly; no restricted implementation is claimed to establish the impossible unrestricted classification.

## 0. Status and notation

The unrestricted Q99 specification cannot be satisfied. Construction provenance is not an extensional property of a map; unrestricted semantic non-leakage and theorem minimization are undecidable; and the four requested mathematical diagnoses are neither exhaustive nor pairwise disjoint. These are limitations of the specification, independent of implementation.

A rigorous positive resolution is relative to an explicit construction language, interpreted primitive operations, observation language, bridge calculus, ambient axioms, stratum class, and proof checker. The theorems below state those dependencies. An implementation of a smaller fragment must identify its fragment separately.

Let \(\Theta\) be the set of legal subject parameters. Let \(\mathcal C\) be a set of geometric configurations. Write \(L(\theta,c)\) for the legal-layout relation, with \(\theta\in\Theta\) and \(c\in\mathcal C\). A displayed configuration is one particular \(c\) satisfying that relation. A deterministic constructor \(\rho\) is the special case \(L(\theta,c)\iff c=\rho(\theta)\).

Write \(B\) for fixed background assumptions, \(A\) for nominated ambient axioms, \(\Gamma\) for instance premises, and \(\psi\) for a goal. Semantic entailment ranges over every structure satisfying the displayed assumptions. A countermodel to entailment must satisfy every retained assumption and falsify the goal. A counter-instance to a subject claim is a legal parameter at which that claim is false. An uncovered parameter is a legal parameter omitted by a submitted cover; it need not be a counter-instance.

The usual meanings of connected subset, connected component, semialgebraic set, logical model, and automorphism are used. “Minimum” and “inclusion-minimal” are distinct. The proposed definition is called policy-relative freeness; it is not a claim to recover an author's intentions or the historical origin of an expression.

## Theorem 1. No extensional classification can recover oracle provenance

Suppose a native construction program \(r\) denotes a map \(\Theta\to\mathcal C\), and suppose \(\varphi(\theta)\) is true for every \(\theta\in\Theta\). Let \(c_-\in\mathcal C\), and define a second program by

\[
s(\theta)=
\begin{cases}
r(\theta),&\operatorname{Oracle}_{\varphi}(\theta)=\mathrm{true},\\
c_-,&\operatorname{Oracle}_{\varphi}(\theta)=\mathrm{false}.
\end{cases}
\]

Then \(s\) invokes the target oracle, but \(s(\theta)=r(\theta)\) for every legal parameter. Consequently, no classifier depending only on the extensional map can accept every oracle-free native construction and reject every oracle-using construction.

**Proof.** The hypothesis on \(\varphi\) makes the first branch execute at every legal parameter. Thus the two programs have equal denotations. Any extensional classifier assigns equal classifications to equal maps, whereas the requested provenance classifications differ. This is a contradiction. \(\square\)

An alternative example computes and discards the oracle result before executing \(r\). The displayed construction therefore cannot reveal all forbidden computations even when those computations leave no coordinate dependence.

Requiring factorization through a premise map \(\pi:\Theta\to D\) does not solve the problem. If the target answer is determined by \(\pi(\theta)\), an answer plot can also factor through \(\pi\). If \(\pi\) is injective, every map factors through its image. Equivariance does not solve it either: extensionally equal maps have identical equivariance properties.

The theorem does not prohibit checking a submitted construction derivation in a restricted language. That check establishes admissibility of the derivation, rather than a fact about every extensionally equal program.

## Theorem 2. Exact runtime non-leakage is undecidable for arbitrary total constructors

Assume a construction language admits bounded simulation of an arbitrary machine and a total target oracle. There is no algorithm deciding whether a given total constructor invokes that oracle on no legal input.

**Proof.** For a machine \(M\), construct \(K_M(n)\) as follows: simulate \(M\) for \(n\) steps; invoke the total target oracle if and only if that bounded simulation detects termination; then return a fixed configuration \(c_0\). This program terminates for every natural-number input. It invokes no oracle on any input if and only if \(M\) never terminates. A decision procedure for the stated property would therefore decide machine termination, which is impossible. \(\square\)

For completeness, the termination impossibility has the diagonal proof. If a total procedure \(H(e,x)\) decided whether program \(e\) terminates on input \(x\), define \(D(e)\) to loop when \(H(e,e)\) says termination and terminate otherwise. Applying \(H\) to the code \(d\) of \(D\) on input \(d\) contradicts either answer.

Rejecting every syntax tree with an oracle node is decidable, but it also rejects a tree whose oracle node is unreachable. That is a conservative syntactic rule, not exact semantic non-leakage. The computability and decision-problem foundations are given in the primary sources [1] and [2].

## Theorem 3. An unrestricted semantic bridge collapses freeness

Suppose \(\forall\theta\in\Theta\,\varphi(\theta)\) is true. If a free-theorem definition permits any semantically valid bridge from an observable geometric predicate to \(\varphi\), then a trivial substrate suffices.

**Proof.** Choose a constant native constructor \(\rho(\theta)=c_0\) and the observable predicate \(p(c)\equiv(c=c)\). Equality reflexivity proves \(p(\rho(\theta))\). The implication

\[
p(\rho(\theta))\Rightarrow\varphi(\theta)
\]

is semantically valid because its conclusion is true at every legal parameter. Hence both the ambient entailment and unrestricted bridge obligations hold. \(\square\)

The conclusion applies even when the original subject theorem is difficult. All its difficulty can be transferred into the bridge. To exclude this collapse, the bridge calculus and its proof dependencies must be fixed and audited.

A requirement that an ambient axiom appears in a proof is also insufficient: a redundant use can be inserted. Semantic necessity relative to fixed background assumptions requires deletion countermodels, as in Theorem 17. If the background already entails the target, no ambient axiom is semantically necessary for that target. A theorem can still have a useful geometric proof, but semantic necessity and usefulness are different properties.

## Definition 4. A precise policy-relative free inference

Fix a policy

\[
K=(L_{\mathrm{src}},L_{\mathrm{geo}},B,A,
\Sigma_{\mathrm{native}},\mathcal P,\mathcal B,\mathcal K).
\]

Here \(L_{\mathrm{src}}\) and \(L_{\mathrm{geo}}\) are fixed subject and geometric languages; \(B\) is the background theory; \(A\) is a specified list of ambient axioms; \(\Sigma_{\mathrm{native}}\) is a typed, interpreted construction signature; \(\mathcal P\) is a permitted observation syntax; \(\mathcal B\) is a permitted bridge calculus; and \(\mathcal K\) is a sound proof checker. Complexity bounds refer to these fixed signatures and their declared costs. Giving a complicated decision function a new primitive name does not preserve the policy.

An admissible constructor has a derivation whose leaves denote declared premise fields or permitted constants and whose operation nodes belong to \(\Sigma_{\mathrm{native}}\). The policy specifies which values may enter coordinates. In particular, a field carrying the target answer is not accepted merely because it is renamed as an input parameter. The primitive interpretations, input specification, and admissibility rules are assumptions of the audit.

A policy-relative free universal proof supplies the following:

1. An admissible construction derivation.
2. A totality proof
   \[
   \forall\theta\in\Theta\,\exists c\,L(\theta,c).
   \]
3. A permitted observation \(p\in\mathcal P\).
4. An ambient proof, using the declared axioms and allowed rules, of
   \[
   \forall\theta\in\Theta\,\forall c\,
   \bigl(L(\theta,c)\Rightarrow p(\theta,c)\bigr).
   \]
5. A bridge proof in \(\mathcal B\) of
   \[
   \forall\theta\in\Theta\,\forall c\,
   \bigl(L(\theta,c)\land p(\theta,c)\Rightarrow\varphi(\theta)\bigr).
   \]
6. If nonzero ambient contribution is part of the policy, a nonempty semantic support for a specified goal, with the countermodels required for the claimed minimality notion.

The observation is allowed to refer to the named premise marks represented in \(c\); writing \(p(\theta,c)\) makes any such dependency explicit. A stricter policy may require the observation to be a predicate of \(c\) alone.

The universal quantifier over \(c\) excludes accidental layout cues. Totality excludes vacuous “proofs” obtained by declaring every layout illegal at a troublesome parameter. The bridge is a checked proof obligation, not an unverified natural-language explanation.

Native operations are computations. The policy decides which geometric computations are admitted; no theorem identifies an absolute boundary between all computations and all geometry.

## Theorem 5. Policy-relative invariance under interpreted isomorphisms

Suppose an isomorphism transports the subject and geometric interpretations while preserving the primitive-operation meanings, admissibility rules, ambient axioms, observation syntax, and bridge rules. A policy-relative free proof transports to a policy-relative free proof.

**Proof.** Construction-term evaluation commutes with the isomorphism by induction on the term derivation: premise values and permitted constants transport correctly, and each primitive operation commutes by hypothesis. Formula truth is preserved by induction on formulas. Every proof step transports to an allowed proof step because its rule is preserved. Totality, universal scope, and the bridge therefore transport. For semantic-support countermodels, transport each model and its distinguished tuple; satisfaction of retained axioms and failure of the goal are preserved. \(\square\)

This is invariance under an interpretation-preserving change of notation or geometry. It is not invariance under replacement by arbitrary extensionally equal executable code, which Theorem 1 rules out.

## Theorem 6. Finite-stratum universal soundness

Let \(I\) be finite. For each \(i\in I\), let \(C_i\subseteq\Theta\), choose \(\theta_i\in C_i\), and choose \(c_i\) with \(L(\theta_i,c_i)\). Suppose the checker verifies:

\[
\Theta=\bigcup_{i\in I}C_i,
\tag{6.1}
\]

\[
p(\theta_i,c_i)\quad\text{for every }i,
\tag{6.2}
\]

\[
\forall i\in I\ \forall\theta\in C_i\ \forall c,\quad
L(\theta,c)\Rightarrow
\bigl(p(\theta,c)\leftrightarrow p(\theta_i,c_i)\bigr),
\tag{6.3}
\]

together with the totality and bridge obligations of Definition 4. Then

\[
\forall\theta\in\Theta,\quad\varphi(\theta).
\]

**Proof.** Fix \(\theta\in\Theta\). Coverage gives an index \(i\) with \(\theta\in C_i\). Totality supplies \(c\) satisfying \(L(\theta,c)\). Equations (6.2) and (6.3) imply \(p(\theta,c)\). The bridge implies \(\varphi(\theta)\). The parameter was arbitrary. \(\square\)

For soundness, the forward transport implication from the representative to every legal layout suffices. Equivalence is needed only when claiming an invariant observation profile. A cover may overlap. If the certificate claims a partition, the checker must additionally establish \(C_i\cap C_j=\varnothing\) for distinct indices. Representative legality also establishes that each displayed stratum is nonempty.

The representative does not establish transport. Once a positive representative is fixed, the assertion that every parameter has the same truth value already entails universal truth on that stratum. The practical content lies in an independently justified transport rule, such as exact sign invariance or an appropriate geometric normal form.

## Theorem 7. Geometric induction with complete layout coverage

Let \(n_0\in\mathbb N\), let \(L_n\) be the nonempty set of legal configurations at \(n\), and let \(R_n(c,c')\) be a declared geometric predecessor-successor relation. Suppose:

\[
\forall c\in L_{n_0},\quad p(n_0,c),
\tag{7.1}
\]

\[
\forall n\ge n_0\ \forall c'\in L_{n+1}\
\exists c\in L_n,\quad R_n(c,c'),
\tag{7.2}
\]

\[
\forall n\ge n_0\ \forall c\in L_n\ \forall c'\in L_{n+1},\quad
R_n(c,c')\land p(n,c)\Rightarrow p(n+1,c'),
\tag{7.3}
\]

and

\[
\forall n\ge n_0\ \forall c\in L_n,\quad
p(n,c)\Rightarrow\varphi(n).
\tag{7.4}
\]

Then \(\forall n\ge n_0\,\varphi(n)\).

**Proof.** By induction, prove \(\forall c\in L_n\,p(n,c)\). Equation (7.1) is the base. For a legal \(c'\in L_{n+1}\), equation (7.2) gives a legal predecessor \(c\). The induction hypothesis and (7.3) give \(p(n+1,c')\). Since \(L_n\) is nonempty, choose one of its configurations and apply (7.4) to obtain \(\varphi(n)\). \(\square\)

The direction of coverage in (7.2) matters. Merely constructing some successor for each predecessor proves an invariant on the reachable sequence; it need not cover every legal layout. For a deterministic constructor \(\rho(n)\), checking the declared step from \(\rho(n)\) to \(\rho(n+1)\) gives the required coverage.

As a simple family separating prefix testing from induction, for every \(N\ge1\) define \(f_N(n)=N+1-n\). Then \(f_N(n)>0\) for \(1\le n\le N\), but \(f_N(N+1)=0\). A positive finite prefix therefore cannot establish positivity for all natural-number parameters.

## Theorem 8. An omitted boundary can refute the universal claim

Let \(\Theta=[0,1]\) and construct

\[
A=(0,0),\qquad B=(1,0),\qquad C_t=(0,t).
\]

The determinant of \(B-A\) and \(C_t-A\), twice the oriented area, equals \(t\). Hence the claim of strictly positive oriented area is true on \((0,1]\) and false at \(t=0\).

**Proof.** The determinant is \(1\cdot t-0\cdot0=t\). At every point of the submitted positive stratum it is positive. At the omitted boundary parameter all three marks are collinear and the determinant is zero. \(\square\)

The parameter \(0\) is an exact rational counter-instance. Checking this instance does not require estimating the displayed area.

## Theorem 9. Incomplete coverage does not imply a false target

There exists an incomplete certificate cover for a universally true target.

**Proof.** Take \(\Theta=[0,1]\), target \(\varphi(t)\equiv t^2\ge0\), and submitted cover \((0,1]\). The parameter \(0\) is uncovered, while \(\varphi(0)\) is true and the target is true throughout \(\Theta\). \(\square\)

Accordingly, a cover failure may emit an uncovered parameter. It may call that parameter a target counter-instance only after separately verifying \(\neg\varphi\) there. The two witness types must not be identified by the schema.

## Theorem 10. Finite Boolean observations always admit an unrestricted finite profile partition

Let \(\mathcal P=\{p_1,\ldots,p_m\}\) be finite Boolean observations of a deterministic construction, and define

\[
h(\theta)=
\bigl(p_1(\rho(\theta)),\ldots,p_m(\rho(\theta))\bigr)
\in\{0,1\}^m.
\]

If arbitrary subsets of \(\Theta\) are allowed as strata, there is a profile-invariant partition with at most \(2^m\) nonempty strata.

**Proof.** Use the nonempty fibers \(h^{-1}(v)\) for \(v\in\{0,1\}^m\). Distinct fibers are disjoint, their union is \(\Theta\), and the profile is constant on each fiber. \(\square\)

Therefore infinite geometric oscillation alone cannot prove that every finite profile partition is impossible. Such an obstruction needs a restricted stratum class, a description bound, an infinite-valued invariant, or a more restrictive proof grammar.

For a universally true Boolean target, if its truth value is the only required profile and arbitrary strata are permitted, the minimum is one. A requirement to distinguish equality, rank, orientation, or degeneracy must be stated as an additional profile or proof-method obligation.

## Theorem 11. Explicit infinite-bifurcation obstruction for connected or semialgebraic strata

Let \(\Theta=[0,1]\). Set \(g(0)=0\). For \(n\ge1\) and
\(1/(n+1)\le t\le1/n\), set

\[
g(t)=(-1)^n
\left(t-\frac1{n+1}\right)
\left(\frac1n-t\right).
\]

Let the required profile be \(h(t)=\operatorname{sign}(g(t))\). There is no finite partition of \(\Theta\) into connected profile-invariant strata, and no finite partition into semialgebraic profile-invariant strata.

**Proof.** At overlapping interval endpoints the two definitions give zero, so \(g\) is well defined and continuous away from zero. On the \(n\)-th interval,

\[
|g(t)|\le
\frac14\left(\frac1n-\frac1{n+1}\right)^2,
\]

which tends to zero. Thus \(g\) is also continuous at zero. Its zero set is exactly

\[
Z=\{0\}\cup\{1/n:n\ge1\}.
\]

A connected subset of the real line with two distinct points includes the interval between them. Since \(Z\) has no nonempty interval, each connected subset of \(Z\) is a singleton. Every connected invariant stratum meeting \(Z\) lies in \(Z\). Infinitely many such strata are therefore required.

For the semialgebraic claim, a semialgebraic subset of the line is a finite union of points and intervals. In a quantifier-free polynomial definition, this follows by cutting at the finitely many real roots of its finitely many nonzero defining polynomials; every sign is constant between consecutive cuts. A semialgebraic subset of \(Z\) therefore has finitely many points. Finitely many such subsets cannot cover \(Z\). \(\square\)

The three unrestricted fibers of the sign function still form a finite partition, consistently with Theorem 10. The example has a semialgebraic parameter domain and a continuous construction, but the construction is not semialgebraic. Thus neither of those two hypotheses by itself supplies the positive finite-cell theorem.

This is an obstruction to the specified profile and partition method. It does not exclude a finite proof of every statement about \(g\): for example, \(g(t)^2\ge0\) has a uniform algebraic proof without resolving the sign profile.

## Theorem 12. Positive effective semialgebraic boundary

Suppose \(\Theta\subseteq\mathbb R^k\) has an effective semialgebraic description over rational or effectively represented real-algebraic coefficients. Suppose a deterministic total constructor \(\rho:\Theta\to\mathbb R^r\) has an effective semialgebraic graph, and the finitely many observations \(p_1,\ldots,p_m\) are effectively semialgebraic. Then there is an effective finite semialgebraic cell partition of \(\Theta\) on which every \(p_j(\rho(\theta))\) is constant. Cells and representative points can be represented exactly using real-algebraic data.

**Proof.** For each profile \(v\in\{0,1\}^m\), its inverse image is defined by the formula asserting the existence of a point on the graph of \(\rho\) satisfying the Boolean observation pattern \(v\). Quantifier elimination for real closed fields gives an effective semialgebraic description of this inverse image. Collect the finitely many polynomials in these descriptions and in the domain description. A sign-invariant cylindrical algebraic decomposition provides a finite cell decomposition compatible with all these sets, with exact sample points. Restricting to cells lying in \(\Theta\) gives the required partition. Every profile is constant because every defining sign is constant. These are the quantifier-elimination and decomposition results of Collins [3]. \(\square\)

The theorem requires effective descriptions of the domain, construction graph, and observations. Semialgebraicity of \(\Theta\) alone is insufficient. Continuity of \(\rho\) is not required.

For a nondeterministic legal-layout relation \(L(\theta,c)\), the predicate

\[
U_j(\theta)\equiv
\forall c\,\bigl(L(\theta,c)\Rightarrow p_j(\theta,c)\bigr)
\]

is also effectively semialgebraic when \(L\) and \(p_j\) are. One may partition the parameter space using these universal predicates after quantifier elimination, but a witness for \(U_j\) must certify all legal layouts. A single positive layout does not establish \(U_j\). Alternatively, decompose the joint parameter-layout domain and check every legal joint cell.

Exact real-algebraic representatives need not be rational. The theorem also permits cells that are not axis-aligned boxes. Therefore a verifier restricted to rational axis-aligned cells and selected polynomial certificates does not implement the full theorem. The theorem supplies a mathematical completeness boundary for the semialgebraic scope, not completeness of any particular smaller implementation, nor a provenance classification for arbitrary programs.

## Theorem 13. Exact relative stratum minima

Fix a required profile \(h:\Theta\to V\) and a class \(\mathfrak C\) of admissible nonempty strata. Define

\[
\nu_{\mathfrak C}(\Theta,h)=
\min\left\{|I|:
\Theta=\bigsqcup_{i\in I}C_i,\
C_i\in\mathfrak C,\
h|_{C_i}\text{ constant}\right\},
\]

where the minimum is over finite partitions and the value is \(\infty\) if no such partition exists.

If every nonempty subset is admissible, then \(\nu_{\mathfrak C}(\Theta,h)\) is the number of nonempty fibers when that number is finite, and is \(\infty\) otherwise.

If every connected nonempty subset is admissible, then the minimum is the total number of connected components of the nonempty fibers when that total is finite, and is \(\infty\) otherwise.

**Proof.** An invariant stratum lies in exactly one fiber, giving the first lower bound; the fibers attain it. A connected invariant stratum lies in exactly one connected component of a fiber, giving the second lower bound; those connected components themselves attain it. \(\square\)

The second equality does not automatically hold for convex cells, cylindrical cells, smooth strata, or cells homeomorphic to open balls. A connected fiber need not belong to any of those stricter classes.

If a proof schema is also prescribed, define separately

\[
\nu_{\mathfrak C,\mathfrak R}(\Theta,h)
\]

by requiring each stratum to admit a uniform derivation in the allowed schema \(\mathfrak R\). This number can exceed the profile minimum. Two strata can merge under a profile-based method if their profiles agree and their union is admissible; with a proof-schema restriction, a uniform allowed derivation on the union is an additional obligation.

These are three different quantities: the number of distinct observation profiles, the number of connected invariant strata, and the minimum number of strata admitting proofs in a specified schema. None is an absolute invariant of the target theorem without its stated additional data.

## Theorem 14. Finite closed covers and disjoint partitions differ

Let \(\Theta\) be connected. A finite pairwise-disjoint partition of \(\Theta\) into nonempty subsets that are closed relative to \(\Theta\) has exactly one member.

**Proof.** For any member \(C_i\), its complement in \(\Theta\) is the finite union of the other closed members, hence is closed. Thus \(C_i\) is both open and closed relative to \(\Theta\). Connectedness implies \(C_i=\Theta\), since \(C_i\) is nonempty. \(\square\)

Consequently, finite closed boxes can form a sound overlapping cover, but several nonempty closed boxes cannot form a pairwise-disjoint partition of a connected domain. A stratum partition can instead use explicit ownership of faces, relative open intervals, and lower-dimensional strata. A kernel using closed boxes should say “cover” unless it verifies a suitable disjointness convention. The soundness theorem for covers remains valid.

## Theorem 15. Automorphism obstruction to weak-language geometric inference

Let \(M\) be a structure for a weak geometric language \(L_1\), and let \(g\) be an automorphism of \(M\). Every parameter-free \(L_1\)-formula \(q\) satisfies

\[
M\models q(a)\iff q(g(a)).
\]

If fixed parameters are allowed, the same conclusion holds for automorphisms fixing those parameters.

**Proof.** Atomic formulas are preserved by the defining properties of an automorphism. Boolean connectives preserve equivalence. Quantifiers are preserved because the automorphism is a bijection. Induction on formulas proves the statement. \(\square\)

If an allowed constructor is equivariant and an observation is invariant, the resulting observable predicate on inputs is invariant. Suppose two legal tuples \(a\) and \(g(a)\) have different target truth values, with \(\chi(a)\) true and \(\chi(g(a))\) false. No such invariant observable can both be true at \(a\) and soundly imply \(\chi\) on every legal tuple. Otherwise it would also be true at \(g(a)\), contradicting soundness.

### Explicit affine automorphism

On the affine plane, let \(F(x,y)=(x+y,y)\). For every scalar \(t\),

\[
F((1-t)u+tv)=(1-t)F(u)+tF(v).
\]

Thus it preserves affine combinations, collinearity, and betweenness. The Euclidean-perpendicular vectors \(e_1=(1,0)\) and \(e_2=(0,1)\) are sent to \((1,0)\) and \((1,1)\), whose Euclidean dot product equals \(1\). Euclidean perpendicularity is therefore not definable in the parameter-free pure affine language.

The legality hypothesis is essential: if the source premise already requires Euclidean orthogonality, the sheared tuple is not a legal source instance. The automorphism proof then establishes nondefinability of that metric premise in the affine language, rather than directly refuting a conditional Euclidean theorem.

The obstruction is relative to the fixed construction and observation language. It does not rule out an enriched encoding that provides metric data or a bridge that already proves the target.

## Theorem 16. A concrete substrate countermodel for a universal metric identity

The axioms of real normed vector spaces do not entail the parallelogram law

\[
\|u+v\|^2+\|u-v\|^2
=2\|u\|^2+2\|v\|^2,
\]

whereas an inner-product norm satisfies it.

**Proof of sufficiency.** Substitute \(\|x\|^2=\langle x,x\rangle\) and expand the two terms on the left by bilinearity. The two cross-term sums cancel, leaving
\(2\langle u,u\rangle+2\langle v,v\rangle\).

**Weak-theory countermodel.** On \(\mathbb R^2\), interpret
\(\|(x,y)\|_1=|x|+|y|\). It is nonnegative and vanishes exactly at zero. For every real scalar \(\lambda\),
\(\|\lambda(x,y)\|_1=|\lambda|\|(x,y)\|_1\).
For vectors \(x,y\), apply the scalar inequality
\(|a+b|\le|a|+|b|\) to each coordinate and add, obtaining
\(\|x+y\|_1\le\|x\|_1+\|y\|_1\).
Thus every norm axiom holds.

At \(u=e_1,v=e_2\), both \(\|u+v\|_1\) and \(\|u-v\|_1\) equal \(2\), while \(\|u\|_1=\|v\|_1=1\). The left side is \(8\), and the right side is \(4\). The universal claim therefore fails in a model of the weak theory. \(\square\)

This proves that some strengthening excluding this countermodel is needed. It does not prove that one specified strengthening is uniquely necessary. For the displayed bilinear expansion alone, symmetry and positive definiteness are not individually necessary hypotheses. Their necessity must not be claimed without separate countermodels.

A Boolean assignment falsifying a symbol named “metric axiom” is only a Boolean countermodel unless an interpretation into a geometric model is supplied. A rational tuple failing an equation is only a target witness until satisfaction of the whole weak theory is established. The proof above performs both tasks.

## Theorem 17. Exact inclusion-minimal and minimum-cardinality support certificates

Fix \(B,\Gamma,A,\psi\), with \(A\) finite. A support is \(J\subseteq A\) such that \(B\cup\Gamma\cup J\models\psi\).

A proof of this entailment together with, for every \(a\in J\), a model

\[
M_a\models
B\cup\Gamma\cup(J\setminus\{a\})\cup\{\neg\psi\}
\]

certifies that \(J\) is inclusion-minimal.

**Proof.** The derivation establishes that \(J\) is a support. For each deletion, \(M_a\) refutes entailment from that deletion. If a proper subset \(J'\subsetneq J\) entailed the goal, choose \(a\in J\setminus J'\). Monotonicity would make \(J\setminus\{a\}\) entail it, contradicting \(M_a\). \(\square\)

To certify minimum cardinality \(|J|=k\), it suffices instead to provide the support proof and, for every \(K\subseteq A\) with \(|K|<k\), a model

\[
M_K\models B\cup\Gamma\cup K\cup\{\neg\psi\}.
\]

**Proof.** Every nominated support with smaller cardinality is explicitly refuted. The supplied \(J\) attains cardinality \(k\). \(\square\)

Deletion models alone do not prove minimum cardinality. For example, take background formulas
\[
a\Rightarrow\psi,\qquad b\land c\Rightarrow\psi
\]
and nominated axioms \(A=\{a,b,c\}\). Both \(\{a\}\) and \(\{b,c\}\) are inclusion-minimal. For the latter, deletion countermodels set \(a\) and \(\psi\) false and set only the retained member of \(\{b,c\}\) true. Nevertheless its cardinality is not minimum.

The set of axioms appearing in a particular derivation is a third notion and can exceed either semantic minimum. The goal being minimized must be fixed: the final subject claim, an observable geometric conclusion, or a conjunction of certificate obligations need not have the same supports.

If nonvacuity is part of the claim, also establish satisfiability of \(B\cup\Gamma\cup J\), or supply an intended model. An inconsistent support entails every goal but does not establish a realizable geometric inference.

## Theorem 18. Unrestricted support minimization is undecidable and presentation-dependent

There is no algorithm computing an inclusion-minimal semantic support for every first-order input \(B,\Gamma,A,\psi\), even when \(A\) has one member and a support is already supplied.

**Proof.** Given an arbitrary first-order sentence \(\psi\), set
\[
B=\Gamma=\varnothing,\qquad A=\{\psi\},
\]
with goal \(\psi\). The set \(A\) is certainly a support. If \(\psi\) is logically valid, its unique inclusion-minimal support is empty. Otherwise its unique inclusion-minimal support is \(\{\psi\}\). A total minimization algorithm would decide first-order validity, contrary to the Entscheidungsproblem theorem [1, 2]. \(\square\)

Minimum support is also relative to axiom presentation: replacing \(a_1,\ldots,a_m\) by their conjunction changes the units being counted. A cardinality minimum cannot be called an intrinsic numerical property of geometry without fixing those units and the background theory.

The reduction can require the supplied support to be satisfiable. Replace an arbitrary sentence ψ by \(Q\lor\psi\), where Q is a fresh propositional symbol (or a fresh predicate applied to a named element). Setting Q true gives a model of this one-axiom support independently of ψ. The sentence \(Q\lor\psi\) is logically valid exactly when ψ is valid: the reverse implication follows by setting Q false. Thus the nonvacuity requirement does not make unrestricted support minimization decidable.

For a finite decidable fragment, supports can be enumerated and checked exactly. This is a positive result for that fragment, not a contradiction of the theorem.

## Theorem 19. Universal bounded-instance truth is not decidable in general

For a machine \(M\), define the decidable instance predicate

\[
\varphi_M(n)\equiv
\text{“\(M\) has not terminated during its first \(n\) steps.”}
\]

There is no sound total procedure deciding all sentences
\(\forall n\in\mathbb N\,\varphi_M(n)\).

**Proof.** The universal sentence is true exactly when \(M\) never terminates. Its negation has a finite witness whenever \(M\) terminates. A total decision procedure for the universal sentences would decide termination, contradicting the diagonal argument in Theorem 2. \(\square\)

This theorem does not prevent a terminating checker for finite proof certificates in an effective calculus. It prevents identifying such a checker with a complete theorem finder or a complete classifier of arbitrary semantic inputs.

## Theorem 20. The four proposed diagnoses are not an unrestricted exact partition

The proposed mathematical properties underlying “certified free,” “post-hoc plot,” “incomplete strata,” and “insufficient substrate” do not partition all candidate proof specifications.

**Proof of nonexhaustiveness.** A malformed input is not a geometric proof specification. Even restricting to well-formed candidates, an invalid proof of a true claim with a complete domain, native constructor, and adequate substrate need not have any of the three stated rejection properties. A false minimum-support declaration for an otherwise valid proof provides another example. Theorem 9 supplies an incomplete cover without the target counter-instance demanded by the strongest reading of the incomplete-strata verdict.

**Proof of overlap.** An oracle-generated sign display can omit a boundary at which its asserted universal target fails. Oracle dependence and incomplete domain coverage are independent facts about that same candidate. The candidate can additionally use a weak ambient theory with a countermodel to the purported inference. The mathematical defects therefore coexist. \(\square\)

A priority rule can return one selected diagnosis, making the returned tags mutually exclusive operationally. That does not make the underlying failure properties mutually exclusive. A sound implementation needs additional statuses, such as invalid certificate or unsupported fragment, or a precisely stated promise domain with separate rejection outside that domain.

Unsupported input must not be labeled as an insufficient substrate without a checked countermodel to the stated inference. An incomplete cover must not be labeled as a false universal target without checking the target at the supplied parameter. A forbidden constructor node establishes failure of the declared provenance policy; it need not establish any historical claim about how the author computed the diagram.

## 21. Consequences for a restricted polynomial proof kernel

An affine-coordinate kernel with rational polynomial identities, Gram layout variables, declared affine layout axioms, products of closed rational intervals as parameter domains, exact parameter partitions into products of open intervals and singleton cuts, and a particular geometric induction rule can be mathematically useful and sound. Its claims should state the following boundaries:

- Native construction means admissibility in its exact syntax and primitive interpretations.
- Observation and bridge obligations mean the formulas checked by that kernel.
- Polynomial certificates establish the exact identities or inequalities their checking rules justify.
- Quantification over allowed layout variables is needed to eliminate accidental-coordinate proofs.
- Products of open intervals and singleton cuts can give a disjoint exact partition of a closed box when every interval sector and boundary cut is accounted for. Closed boxes alone give a cover unless a disjoint face convention is separately checked.
- A polynomial sign proof on a closed box handles its boundary without numerical sampling.
- Natural rectangle disjoint-union induction establishes the families satisfying its exact base, disjointness, recurrence, and invariant obligations.
- Minimal support is relative to the nominated axiom units, fixed background, and stated goal; the output must distinguish inclusion-minimal from minimum-cardinality.
- Profile count, connected-stratum count, and the minimum permitted by a proof schema are separate reported quantities.
- Rejection by the implemented certificate rules is not proof of nonexistence of every mathematical proof.
- No domain-name dispatch is a property of implementation. It does not imply unrestricted expressive power or completeness.

The general soundness arguments compose: sound primitive interpretations and proof rules establish the local obligations; Theorem 6 or Theorem 7 establishes universal scope; a checked bridge transfers the observation to the subject claim. A bug-free restricted checker therefore needs no unrestricted decision procedure.

## 22. Primary sources

The constructions, reductions, counterexamples, and elementary proofs above are given explicitly. The following primary publications support the cited general decision-theory and semialgebraic results:

1. Alonzo Church, “A note on the Entscheidungsproblem,” *The Journal of Symbolic Logic* 1(1), 1936, pp. 40–41. DOI: https://doi.org/10.2307/2269326. Official article page: https://www.cambridge.org/core/journals/journal-of-symbolic-logic/article/abs/note-on-the-entscheidungsproblem/9461BEAD94BB16D56EC78933D7D67DEF. The associated correction is https://doi.org/10.2307/2269030.
2. A. M. Turing, “On Computable Numbers, with an Application to the Entscheidungsproblem,” *Proceedings of the London Mathematical Society*, s2-42, pp. 230–265. DOI: https://doi.org/10.1112/plms/s2-42.1.230. Official article page: https://londmathsoc.onlinelibrary.wiley.com/doi/10.1112/plms/s2-42.1.230. Primary-paper scan: https://www.cs.virginia.edu/~robins/Turing_Paper_1936.pdf. The paper's correction is https://doi.org/10.1112/plms/s2-43.6.544.
3. George E. Collins, “Quantifier elimination for real closed fields by cylindrical algebraic decomposition,” in *Automata Theory and Formal Languages*, LNCS 33, 1975, pp. 134–183. DOI: https://doi.org/10.1007/3-540-07407-4_17. Official article page: https://link.springer.com/chapter/10.1007/3-540-07407-4_17. Author-corrected reprint in *Quantifier Elimination and Cylindrical Algebraic Decomposition*, 1998, pp. 85–121: https://link.springer.com/chapter/10.1007/978-3-7091-9459-1_4.

## 23. The exact background and the implemented policy

The executable system fixes the following background **B**. These assumptions are not silently counted as removable entries in the input's axiom list:

1. Scalars are real numbers, with rational constants, their usual ordered-field operations, and the usual polynomial interpretation.
2. Points are coordinate pairs in the standard affine plane. The native operations are direct affine coordinates from subject parameters, rational affine combinations whose weights sum to one, and translation by the difference of two previously constructed points.
3. A layout is a real tuple `layout`. A symmetric bilinear form has matrix

   \[
   G(\ell)=\begin{pmatrix}g_{00}(\ell)&g_{01}(\ell)\\g_{01}(\ell)&g_{11}(\ell)\end{pmatrix},
   \]

   with rational affine entries. The observation `q(P,Q)` means

   \[
   (Q-P)^T G(\ell)(Q-P).
   \]

   **The background does not require this form to be positive definite, positive semidefinite, or Euclidean.** A countermodel with an indefinite form is a genuine model of this declared background. It would not be a countermodel to the stronger theory of positive-definite metrics.
4. Coordinate projection and signed determinants have their standard definitions. `area(P,Q)` means the signed product \((Q_x-P_x)(Q_y-P_y)\). In a real-family formula it is signed rectangle area. It becomes a lattice-point count only in the integer rule, after integral endpoints and endpoint order have been verified.
5. The integer rule additionally uses ordinary natural-number induction, the fact that \([a,b)\cap\mathbb Z\) has \(b-a\) elements for integers \(a\le b\), the Cartesian-product counting rule, and finite additivity for pairwise-disjoint finite sets. The interval-count statement follows from the bijection \(j\mapsto a+j\) from \(\{0,\ldots,b-a-1\}\); the product and addition rules follow from the corresponding explicit bijections.

The optional finite axiom list **A** consists of affine equalities, weak inequalities, or strict inequalities in layout variables alone. It cannot mention subject parameters or declare the target theorem as an axiom. It can, for example, calibrate a metric axis, require orthogonality, or impose nonnegativity in a particular direction. The input cannot install Python functions, new native operations, new proof rules, or callback predicates.

For a real family, the parameter domain is a nonempty product of closed intervals, possibly unbounded or reduced to singletons. The construction is a fixed finite affine expression graph. The legal configurations for a parameter are its constructed points paired with **every** real layout satisfying A. A rational satisfying layout supplied in the certificate proves that this legal-layout set is nonempty. Because A mentions layout variables only, the same layout proves existence for every parameter.

This is a particular interpretation of the abstract legal-configuration relation from Definition 4. It does not claim to enumerate every possible rendering of an arbitrary geometric presentation. A new notion of legal layout requires a new interpreted policy and a corresponding soundness argument.

The source claims admitted by this implementation are conjunctions of polynomial geometric observations compared with declared scalar expressions. Their interpretation is literal. There is no arbitrary semantic-bridge theorem field: the bridge is expansion of the fixed observations and an explicit comparison. The integer claim is a specified rectangle count equal to a specified polynomial formula.

The syntactic requirement that an observation mention a geometric measurement is **not** proof of necessary geometric contribution. For example, multiplying a coordinate measurement by zero can leave a scalar-only formula. The general impossibility and bridge-collapse theorems remain applicable. The positive tag `CERTIFIED_FREE_THEOREM` means **native, universally proved, policy-relative inference in this fixed system**, with the reported optional supports. It does not assert a policy-independent distinction between all genuinely geometric arguments and all disguised calculations.

## Theorem 24. Soundness of the rational polynomial kernel

The sparse polynomial operations in `Ring` preserve their declared real polynomial denotations.

**Proof.** A stored term is a rational coefficient times a monomial with its displayed nonnegative integer exponent vector. Addition collects coefficients of identical monomials. Multiplication adds exponent vectors and multiplies rational coefficients. Power repeats multiplication. Substitution replaces variables by polynomials and distributes the finite sums and products. Evaluation uses those same finite real operations on exact rational inputs. Induction over these operations establishes their denotations. Removing zero coefficients and sorting distinct exponent vectors changes no polynomial. Equality of normalized sparse dictionaries therefore proves polynomial identity. All rationals use `fractions.Fraction`; neither input nor arithmetic uses floating-point approximations. □

A cone certificate for a target polynomial f has the checked identity

\[
f=\sum_i h_i e_i+\sum_j c_j s_j^2\prod_{r\in F_j}g_r,
\]

where the \(e_i=0\) are current equality assumptions, each \(g_r\ge0\) or \(g_r>0\) is a current inequality assumption, each \(c_j\in\mathbb Q_{>0}\), and \(h_i,s_j\) are rational polynomials. Repeated factors are permitted.

For an equality target, the second sum must be empty. For a weak inequality, every term in the second sum is nonnegative. For a strict inequality, the checker requires at least one term whose square is a nonzero rational constant and whose factors are all strict assumptions. That term is positive. Thus the accepted certificate entails the requested equality, weak inequality, or strict inequality for **every** real assignment satisfying the current assumptions. The other terms cannot cancel this positivity because they are nonnegative. □

The strict rule is sufficient, not complete. For example, a nonconstant square that never vanishes on a complicated domain may need a different certificate. Search exhaustion does not establish that no proof exists.

## Theorem 25. Exact cell coverage and universal observation profiles

For each scalar parameter, sort its rational cuts and its finite domain endpoints. Keep each cut as a singleton and keep every nonempty open interval between consecutive cuts, including the allowed unbounded intervals. The Cartesian products of these one-dimensional sets form a finite, pairwise-disjoint partition of the entire declared domain.

**Proof.** Real trichotomy gives unique membership in a cut singleton or an interval between adjacent cuts. Taking products preserves existence and uniqueness of membership. Every endpoint, face, edge, and intersection of faces is a product with some singleton factors and is therefore included. □

Every cell has an exact rational representative: the cut itself for a singleton; the midpoint for a bounded open interval; one unit beyond a finite endpoint for a half-line; zero for the whole line. Thus the Cartesian representatives require no algebraic approximation in this fragment.

For each accepted proof cell, the checker reconstructs its assumptions and checks the target cone proof. Theorem 24 proves the target throughout that cell and for every permitted layout. It does not infer the target from the representative. Exact index equality between the reconstructed cells and the certificate's cell list establishes coverage.

For each profile observation, the checker also verifies one of \(p<0,p=0,p>0\) throughout the cell under the **full declared axiom list**. It checks that the representative with the supplied legal layout has the reported sign. These two checks establish existence and uniformity separately. Theorem 6 now yields the universal conclusion.

The full semialgebraic theorem in Theorem 12 is broader. This implementation does not compute cylindrical algebraic decompositions, isolate arbitrary algebraic roots, or accept a rational point as a substitute for an irrational cell representative.

## Theorem 26. The executable support certificates give semantic minima

Let A be the exact nominated list of optional layout constraints, and let ψ be the declared universal claim over the complete parameter family and all permitted layouts. An accepted real-family certificate supplies, for **every subset** \(J\subseteq A\), exactly one of:

- cone proofs of ψ over every canonical parameter cell using J; or
- a rational subject parameter and rational layout satisfying J and falsifying at least one conjunct of ψ.

The first case proves \(B+J\models\psi\) by Theorems 24–25. In the second case, interpret the entire affine plane over \(\mathbb R\), with its standard operations, and interpret its bilinear form by the supplied rational matrix \(G(\ell)\). This is a global model of B. The checker evaluates each retained layout constraint and the target exactly. Hence the tuple gives a real countermodel to \(B+J\models\psi\), not merely a Boolean valuation of a symbol named “metric.”

Consequently the classification of all subsets is semantically exact whenever this certificate is accepted. The inclusion-minimal supports are precisely the proving subsets with no strictly smaller proving subset. The minimum cardinality and every support attaining it follow by finite enumeration. Unsupported subsets are ruled out by actual models, not by failure of the engine's proof search. Deletion models for every minimal support are present among these subset records. □

There may be several incomparable minima. The numbers are relative to B, the finite nominated units in A, and the exact family and claim. In particular, an empty optional support does **not** mean an axiom-free mathematical proof. The fixed arithmetic, affine, counting, and induction background remains in force.

The engine's bounded rational search need not find a model for every false subset claim, and its cone search need not find a proof for every true one. In either case it reports `INCONCLUSIVE`. The checker never turns those search limits into a mathematical lower bound.

## Theorem 27. Exact profile and connected-stratum minima in the real fragment

Let h be the verified tuple of observation signs on the parameter domain. Theorem 25 makes h independent of the chosen legal layout and constant on each canonical cell.

For arbitrary semialgebraic strata, allowing disconnected sets, the exact minimum is the number of distinct verified sign tuples. Each stratum must lie in a fiber of h, and each fiber is a finite union of canonical cells and hence is an admissible semialgebraic stratum.

For arbitrary **connected** semialgebraic strata, construct a graph with one vertex per canonical cell. Join two vertices exactly when they have the same profile and one cell is a face in the closure of the other. Incidence of every codimension is included, not just adjacent facets. The exact minimum is the number of graph connected components.

**Proof.** Each cell is connected. If a connected set meets the closure of another connected set, adjoining that limit set preserves connectedness; in particular a cell together with one of its nonempty faces is connected. Therefore a connected graph of these cells has connected union.

Conversely, the finite Cartesian cell decomposition has the property that if one cell meets the closure of another, the first is a face of the second. The closure of a finite union is the union of its closures. Thus two distinct graph components cannot have one union meet the closure of the other within the profile fiber: such a meeting would supply a face-incidence edge. Each graph-component union is therefore relatively closed and relatively open in the fiber. They are exactly its topological connected components. They are semialgebraic finite unions. Apply Theorem 13. □

These are not minima over convex cells, smooth manifold strata, cylindrical cells, proof lengths, or all possible observation languages. The checker does not claim those other minima. For example, two cells with the same profile may merge into a disconnected semialgebraic stratum while remaining two connected strata. If only the truth value of a universally true claim is observed, the minimum unrestricted profile count is one.

## Theorem 28. Geometry-preserving rectangle induction

For an integer n at least the declared start, a rectangle denotes

\[
R_n=([a_x(n),b_x(n))\times[a_y(n),b_y(n)))\cap\mathbb Z^2,
\]

where each endpoint coordinate is an integral affine expression. The checker verifies:

1. `next` is exactly the coordinate substitution \(n\mapsto n+1\) in `whole`.
2. The designated old piece equals `whole` exactly, so the old lattice points map to their identical coordinates.
3. All symbolic endpoint expressions have a uniform weak order for every real \(n\ge n_0\), proved by the cone kernel. In particular the order holds for every legal integer n.
4. On every atom of the resulting endpoint grid, the sum of piece-membership indicators equals the successor-membership indicator. Hence every lattice point of the successor belongs to exactly one piece; no piece extends beyond it.
5. At the start, the formula F, the declared initial count b, and the actual rectangle count agree.
6. The sum of counts of the newly added rectangles equals the declared increment d(n), and the polynomial identity \(F(n+1)-F(n)=d(n)\) holds.

Half-open interval conventions make the lattice partition disjoint even along boundaries. Coincident endpoints give empty atoms and do not invalidate the multiplicity argument. Integrality and order justify the product formula for each rectangle count.

The verified partition yields \(|R_{n+1}|=|R_n|+d(n)\). The verified base and recurrence yield \(|R_n|=F(n)\) for every \(n\ge n_0\) by induction. If \(a_{n_0}=b\) and \(a_{n+1}=a_n+d(n)\), the same induction proves \(a_n=|R_n|=F(n)\). This is a geometry-preserving universal proof, with the old lattice points embedded by identity. □

Checking a numerical prefix or the scalar formula alone would omit obligations 1–4. The checker rejects such a claimed induction. Its optional axiom support is empty because this integer fragment uses only the fixed background B. It does not claim a global minimum number of induction schemata or a real-stratum minimum for this discrete family.

## Theorem 29. Soundness of the three substantive rejection certificates

**Post-hoc display.** The diagnostic grammar gives `answer_sign(f)` the value \(\operatorname{sgn}(f)\). `lookup_sign(f,[a,b,c])` applies the displayed three-entry table to the signs −1, 0, 1. These operations are interpreted so that display soundness can be checked; they are excluded from native proof construction. Taint is retained through affine combinations and translations, and an accepted positive certificate cannot use any diagnostic answer node.

For a post-hoc rejection, every answer node must refer to the same declared scalar source f. The final observation must depend only on the answer symbol. The checker checks the equivalence between the source comparison and the displayed comparison separately for −1, 0, and 1. Exactly one of those signs applies to every real value of f. Thus the display is pointwise sound, including when the source claim is false, but the construction fails the native policy. No theorem about f was obtained from the geometry of the rail. □

The checker makes no historical-provenance claim and does not identify every hidden computation in arbitrary external code. An unknown opcode, a nonlinear coordinate expression, or an unverified diagnostic display is an invalid input or certificate, not automatically a sound post-hoc display.

**Incomplete strata.** For real families, all declared covered cells must have valid universal target proofs. The supplied counter-instance must satisfy the full ambient theory, lie in an omitted canonical cell, and falsify the actual claim. For integer prefixes, every integer in the declared prefix is checked exactly, and the counter-instance must be a later legal integer at which the actual count disagrees with F. These checks establish the advertised defect. □

If coverage is incomplete but no false target is exhibited, this particular rejection certificate is unavailable. The engine returns `INCONCLUSIVE`, optionally identifying an uncovered parameter. This respects Theorem 9.

**Insufficient substrate.** The real-family coverage must be complete. The supplied tuple must satisfy every retained ambient axiom and falsify the target, in the globally interpreted affine-bilinear structure from Theorem 26. Therefore the declared substrate does not entail the claim for this construction and family. □

This is relative non-entailment. It does not prove that no other encoding in the weak language could establish a different formalized claim, or that exactly one stronger axiom presentation is necessary.

These failure properties can overlap. The executable diagnostic policy checks a sound answer display first, then an omitted-case refutation, then a complete-family substrate countermodel, then a universal positive certificate. The returned tag is selected by protocol; mathematical defects are not made disjoint by renaming them.

## 30. The four public probe families

The same polynomial and construction rules apply to every example below. Their descriptive names have no semantic effect.

### A. Continuous midpoint inequality and answer plots

Let \(t\in\mathbb R\). Construct

\[
O=(0,0),\quad U=(1,t),\quad V=(1,-t),\quad M=(U+V)/2=(1,0).
\]

Use \(G=\operatorname{diag}(1,h)\). The midpoint defect is

\[
\Delta(t,h)=\tfrac12(q(U)+q(V))-q(M)=h t^2.
\]

The three optional ambient units are \(h=1\), \(h>0\), and \(h\ge0\). Each singleton is a sufficient support for \(\Delta\ge0\), and the empty set is insufficient: \(h=-1,t=1\) gives −1. Thus the minimum support size is one, with three distinct inclusion-minimal and minimum-cardinality supports.

Under the full declared theory, \(h=1\). The gap profile is positive on \(( -\infty,0)\), zero at 0, and positive on \((0,\infty)\). There are three canonical connected strata and two unrestricted profile strata. The weak inequality itself has a single uniform proof, \(h t^2\ge0\), whenever \(h\ge0\). This explicitly distinguishes proof-schema count from equality-profile stratification.

The diagram construction performs only affine operations on the premise parameter. It never constructs a point with coordinate \(h t^2\). The quadratic expressions arise in the licensed measurement and its exact proof.

The answer-rail counterprobe constructs a point whose coordinate is \(\operatorname{sgn}(t^2)\), then conceals it behind an affine relay. The table variant replaces its sign coordinates by −4, 0, and 7. Both are sound sign displays; both fail the native-construction policy. The pointwise sign-equivalence check is independent of a visual reading of their positions.

### B. Square-shell combinatorial induction and a deceptive prefix

For \(n\ge1\), take \(R_n=[0,n)^2\cap\mathbb Z^2\). The verified half-open partition is

\[
[0,n+1)^2=[0,n)^2\;\sqcup\;([n,n+1)\times[0,n+1))\;\sqcup\;([0,n)\times[n,n+1)).
\]

The corner belongs only to the first added rectangle. The added counts are \(n+1\) and n, giving \(2n+1\). The base has one point, and \((n+1)^2-n^2=2n+1\). Therefore

\[
1+3+\cdots+(2n-1)=|R_n|=n^2
\]

for every \(n\ge1\). The checker verifies the four endpoint-grid atoms, the disjoint membership counts, and identity preservation of the old rectangle.

The false prefix formula is

\[
F(n)=n^2+((n-1)(n-2)(n-3))^2.
\]

It agrees at n=1,2,3; at n=4, the rectangle count is 16 while F is 52. The added nonlinear expression belongs to the proposed scalar conclusion, not to an illicit nonlinear native coordinate constructor. The checker evaluates the finite prefix and the explicit later counter-instance and returns an incomplete-scope rejection.

### C. Metric calibration versus an affine-bilinear substrate

Take \(U=(t,0),V=(0,1),W=U+V\) and arbitrary symmetric G. Then

\[
q(W)-q(U)-q(V)=2t g_{01}.
\]

The strong theory nominates \(g_{00}=1,g_{01}=0,g_{11}=1\). Its unique inclusion-minimal optional support for the Pythagorean equality is \(\{g_{01}=0\}\). Diagonal unit calibration is unused in the inference.

The weak theory keeps the same affine plane and arbitrary symmetric form, omitting all three optional calibrations. At \(t=1\), the positive-definite rational form

\[
G=\begin{pmatrix}1&1\\1&2\end{pmatrix}
\]

gives \(q(W)=5\), \(q(U)+q(V)=3\), and defect 2. It is \(A^TA\) for the invertible affine shear matrix

\[
A=\begin{pmatrix}1&1\\0&1\end{pmatrix}.
\]

The identity map on points preserves the entire affine reduct when the form is changed. Equivalently, the shear preserves affine combinations and changes Euclidean perpendicularity. The weaker substrate therefore does not force the metric inference. The engine may emit another exact symmetric-form countermodel; every emitted tuple is checked against the same global background.

The broader normed-space versus inner-product separation, which does not restrict norms to quadratic forms, is proved in Theorem 16. The executable kernel is explicitly narrower and does not pretend that its Gram-matrix language describes every norm.

### D. Hidden codimension-one degeneracy

For \(t\ge0\), construct

\[
A=(-1,0),\quad B=(1,0),\quad C=(0,-t),\quad D=(0,t).
\]

The two signed orientation products used by the proper-crossing criterion are both \(-4t^2\). The observations in the file negate these products and require both to be strictly positive. For \(t>0\), both segments have nonzero length and each pair of endpoints lies on opposite sides of the other's supporting line; their intersection parameter is one half on both segments. At \(t=0\), C=D, both products vanish, and proper crossing fails. The ordinary set-theoretic intersection still exists, so replacing proper crossing by intersection would change the statement.

The candidate proves only the open cell \((0,\infty)\). The checker reconstructs the missing singleton \(\{0\}\), verifies the generic proofs symbolically, and evaluates the exact counter-instance \(t=0\).

## 31. Relation to the commit-pinned project context

The following are the actual pinned project sources, retrieved before finalizing this policy:

- [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/framework.md) and [visual proofs](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/docs/domain-problems/visual-proofs.md): distinguish premise construction, licensed observation, and universal warrant.
- [Q54](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q54.md): a signed rail can display a correct externally derived result without supplying its source consistency.
- [Q56](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q56.md): native-interface relativity, invariance under transport of the full interface, and unrestricted absorption undecidability.
- [Q58](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q58.md): universal warrant must quantify over every legal layout; a renderer's policy does not establish an intrinsic theorem.
- [Q68](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q68.md): finite-prefix agreement cannot replace a uniform step.
- [Q92](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/8ac6da0/archive/docs/research/addressed/Q92.md): table-free realization is relative to a declared grammar; unproved cases remain uncertified.

These sources are used for project continuity. The impossibility reductions, certificate rules, exact minima, and probe arguments in this document are given explicitly above and can be checked independently of that history.

## 32. Certificate record and exact non-stratifiability criteria

The requested abstract certificate can be written as

\[
\Pi=(K,\Theta,\mathcal S,r,\mathcal P,\mathcal D,\mathcal W,\mathcal I).
\]

Here K is the fixed policy, and r is a submitted construction derivation with denotation ρ. The remaining fields specialize as follows.

| Field | Finite continuous case | Unbounded discrete case |
|---|---|---|
| \(\mathcal D\) | Exact admissible partition and its membership formulas | Base range and a predecessor/successor relation |
| \(\mathcal W\) | A legal representative of each nonempty stratum | Legal base configurations |
| \(\mathcal I\) | Proofs of coverage, nonemptiness, sign invariance, observation truth, and the restricted bridge | Proofs of complete successor coverage, geometric invariant preservation, and the restricted bridge |

Construction totality, support proofs, and any claimed minimality countermodels are explicit evidence in \(\mathcal I\). The abstract tuple includes K and the construction derivation because the denotation ρ alone cannot express the required provenance claim. Omitting K from notation may be convenient only when it is fixed globally.

For a deterministic finite-valued required profile \(h:\Theta\to V\), the following give **exact** partition-method boundaries:

1. Arbitrary subsets are admitted: a finite invariant partition exists if and only if the image \(h(\Theta)\) is finite.
2. Arbitrary connected subsets are admitted: a finite invariant partition exists if and only if the sum of the numbers of connected components of all nonempty fibers is finite.
3. Semialgebraic strata are admitted and the profile image is finite: a finite semialgebraic invariant partition exists if and only if every fiber \(h^{-1}(v)\) is semialgebraic. Necessity follows because a fiber is a finite union of strata. Sufficiency follows by taking the fibers themselves; if cells are required, refine these finitely many semialgebraic fibers by a compatible cell decomposition.

The first two equivalences follow from the matching lower and upper bounds in Theorem 13. The third distinguishes existence from having an effective semialgebraic description of each fiber. Effective descriptions are required by the algorithmic result in Theorem 12.

These are obstructions to the specified finite profile-partition method. They are not assertions that no finite proof in any language can establish a theorem about the same family. Nor do they make the three requested failure modes exhaustive: incorrect construction, an inadmissible bridge, insufficient proof rules, and forged minimality are additional failures.

There is also no unrestricted algorithm for these minima even when the profile has two possible values and is computable on every input. Given a machine M, set \(h_M(0)=0\), and for \(n\ge0\) let \(h_M(n+1)=1\) exactly when M terminates within n simulation steps; otherwise set it to zero. This is a total computable profile on \(\mathbb N\). Its image has size one if M never terminates and size two if M terminates. By criterion 1, computing the unrestricted minimum profile-stratum count for all such input programs would decide termination, contradicting Theorem 2. This is a theorem about unrestricted computable profiles, not about the decidable semialgebraic fragment.

## 33. Completeness statements that are and are not established

The implementation is complete **as a replay procedure for its checked evidence rules**: each supported envelope is subjected to every corresponding obligation. The formal soundness theorem applies to every accepted envelope, not only the public examples. The engine is not complete as a producer of such evidence.

Even within the real-family expression language, the strict claim

\[
(t^2-2)^2>0\qquad(t\in\mathbb R)
\]

is false only at \(t=\pm\sqrt2\). Neither counter-instance is rational: if a reduced fraction \(a/b\) had square 2, then \(a^2=2b^2\) would force both a and b even, contradicting coprimality. Thus a rational-countermodel-only system cannot issue its exact false-instance verdict for this input. It must remain inconclusive or accept an extended algebraic-number certificate language. Numerical sampling cannot repair this limitation.

More broadly, real-family truth in a fully specified semialgebraic language is decidable by real-closed-field methods [3]. The bounded search implemented here does not implement that full decision procedure. Its limits in this fragment are an explicit engineering restriction, not a claim of undecidability of polynomial real arithmetic. The undecidability theorems concern the unrestricted programming and logical generality requested by the original problem.

Likewise, `INVALID_CERTIFICATE` means that the submitted evidence failed its contract. It never means that no other proof exists. `INCONCLUSIVE` means that the engine has not produced sufficient evidence. An accepted substrate countermodel, by contrast, does prove semantic non-entailment in the stated background.
