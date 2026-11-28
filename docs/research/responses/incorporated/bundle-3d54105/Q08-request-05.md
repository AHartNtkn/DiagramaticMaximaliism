# Q08-request-05 — Undecidability of faithful monoid amalgamation

## Resolution

**No algorithm with the requested guarantee exists.** The problem is undecidable even on the subclass in which all three monoids are finite, every rewrite rule has length two on the left and length one on the right, and each interface generator maps to a single generator in each factor.

The proof uses the published undecidability of weak embedding for amalgams of two finite semigroups. Adjoining a genuinely new identity and giving multiplication-table presentations transfers that theorem to exactly the promised unital, terminating, confluent input class.

All obligations of the stated decision problem are resolved.

## 1. The property being decided

Let
\[
\alpha:I\hookrightarrow P,\qquad
\beta:I\hookrightarrow Q
\]
be the promised injective unital homomorphisms, and let
\[
U=P*_I Q
\]
be the monoid presented in the question. Denote the canonical maps by
\[
j_P:P\to U,\qquad j_Q:Q\to U.
\]

For disjoint tagged generating alphabets \(X_P,X_Q\), the defining equations of \(U\) are the equations presenting \(P\), the equations presenting \(Q\), and
\[
\alpha(a)=\beta(a)
\tag{1}
\]
for each generator \(a\) of \(I\). Agreement on the generators implies agreement on every element of \(I\), so this is the monoid pushout.

**Lemma 1.** The following conditions are equivalent:

1. Both \(j_P\) and \(j_Q\) are injective.
2. There is a monoid \(M\) with injective unital maps
   \[
   f:P\hookrightarrow M,\qquad g:Q\hookrightarrow M
   \]
   satisfying \(f\alpha=g\beta\).

**Proof.** If condition 1 holds, take \(M=U\).

If condition 2 holds, the pushout property gives a unital homomorphism \(h:U\to M\) with
\[
hj_P=f,\qquad hj_Q=g.
\]
If \(j_P(p)=j_P(p')\), then \(f(p)=f(p')\), and injectivity of \(f\) gives \(p=p'\). The same argument applies to \(j_Q\). \(\square\)

No condition on the intersection \(f(P)\cap g(Q)\) is imposed.

## 2. The exact published undecidability theorem

Use Marcel Jackson, “The embeddability of ring and semigroup amalgams is undecidable,” Journal of the Australian Mathematical Society, Series A 69 (2000), 272–286, **Corollary 3.2, p. 282** [J00].

The specialization used here, stated in our notation, is:

**Source theorem.** Given two finite semigroups \(A,B\), a finite semigroup \(C\), and injective homomorphisms \(i:C\to A\), \(k:C\to B\), it is undecidable whether there are a semigroup \(T\) and injective homomorphisms \(u:A\to T\), \(v:B\to T\) with \(ui=vk\).

This is Jackson’s “weak embeddability,” defined on pp. 274–275: extra intersections are allowed. Corollary 3.2 explicitly covers two factors and an arbitrary ambient semigroup. Theorem 1.5 gives the general statement; Definition 2.9 and Theorem 3.1 give the two-factor construction behind the corollary. Thus neither a strong-intersection hypothesis nor a finite-ambient restriction enters the source problem.

We now give the complete effective transfer from that source problem.

## 3. Semigroups to unital monoids

For every semigroup \(S\), define
\[
S^\sharp=S\sqcup\{1_S^\sharp\},
\tag{2}
\]
where \(1_S^\sharp\) is a new element. Retain the multiplication of \(S\) and define
\[
1_S^\sharp s=s1_S^\sharp=s,\qquad
1_S^\sharp1_S^\sharp=1_S^\sharp.
\tag{3}
\]
Associativity follows from associativity in \(S\): identities in a triple may be removed, leaving a product in \(S\) or the new identity. Thus \(S^\sharp\) is a monoid, finite whenever \(S\) is finite.

**Always add a new identity, including when \(S\) already has an identity.** An old identity remains an element of the original subset \(S\), distinct from \(1_S^\sharp\). This convention is necessary because a semigroup embedding need not send an existing identity to the identity of its codomain.

Every semigroup homomorphism \(f:S\to T\) extends to a unital homomorphism
\[
f^\sharp:S^\sharp\to T^\sharp,\qquad
f^\sharp(s)=f(s),\quad
f^\sharp(1_S^\sharp)=1_T^\sharp.
\tag{4}
\]
If \(f\) is injective, then \(f^\sharp\) is injective: old elements map to old elements, while the new identity maps to the new identity.

Starting from the finite semigroup input of §2, put
\[
I=C^\sharp,\qquad P=A^\sharp,\qquad Q=B^\sharp,
\qquad
\alpha=i^\sharp,\quad\beta=k^\sharp.
\tag{5}
\]
The interface maps in (5) are injective and unital.

**Lemma 2.** The original semigroup amalgam admits a weak embedding into some semigroup if and only if the monoids in (5) admit injective unital maps into some monoid agreeing on \(I\).

**Proof, forward direction.** Suppose
\[
u:A\hookrightarrow T,\qquad v:B\hookrightarrow T,
\qquad ui=vk
\]
witness the semigroup embedding. Adjoin a fresh identity to \(T\) as well. Then
\[
u^\sharp:A^\sharp\hookrightarrow T^\sharp,\qquad
v^\sharp:B^\sharp\hookrightarrow T^\sharp
\]
are injective unital homomorphisms. They agree on \(C\) by assumption and on \(1_C^\sharp\) because both send it to \(1_T^\sharp\).

**Reverse direction.** Suppose injective unital maps
\[
f:A^\sharp\hookrightarrow M,\qquad
g:B^\sharp\hookrightarrow M
\]
agree on \(C^\sharp\). Restrict them to \(A,B\), respectively, and regard \(M\) as a semigroup. These restrictions are injective semigroup homomorphisms agreeing on \(C\). \(\square\)

Both directions preserve the permission for additional intersections. The ambient semigroup or monoid may be infinite.

## 4. Explicit finite convergent presentations

Let \(S\) be any finite semigroup, supplied by its multiplication table. Introduce one letter
\[
\widehat s
\]
for every \(s\in S\). This includes every old identity or zero, if present. The new identity \(1_S^\sharp\) has no generator; it is represented by the empty word \(\varepsilon\).

Construct the finite rewrite system
\[
\boxed{
\mathcal R_S=
\{\widehat s\,\widehat t\longrightarrow\widehat{st}
  :s,t\in S\}.
}
\tag{6}
\]
There is one rule for each ordered pair of elements of \(S\).

### 4.1 Termination

Every rule decreases word length by one. Hence every reduction sequence is finite. The empty word admits no reduction.

### 4.2 Unique normal forms and confluence

Every word of length at least two has an adjacent pair to which a rule applies. Therefore the irreducible words are exactly
\[
\varepsilon,\qquad \widehat s\quad(s\in S).
\tag{7}
\]

For a nonempty word
\[
w=\widehat{s_1}\cdots\widehat{s_n},
\]
let
\[
\operatorname{val}(w)=s_1\cdots s_n\in S.
\]
Associativity makes this value independent of parenthesization. Each rule (6) preserves it. Every terminating reduction of \(w\) must consequently end at the same letter
\[
\widehat{\operatorname{val}(w)}.
\tag{8}
\]

The empty word is already irreducible, and no rule can turn a nonempty word into an empty one. Thus every word, including \(\varepsilon\), has a unique normal form.

This also proves confluence directly. If \(w\) reduces to \(u\) and to \(v\), continue reducing \(u,v\). Their final normal forms agree by (7)–(8), so the two reductions join.

### 4.3 The presented monoid is exactly \(S^\sharp\)

Evaluate the empty word at \(1_S^\sharp\) and every nonempty word at its product in \(S\). The rules preserve this evaluation. Equations (7)–(8) give exactly one normal form for every element of \(S^\sharp\), with distinct normal forms having distinct values.

The multiplication of one-letter normal forms is the given table:
\[
\widehat s\,\widehat t\longrightarrow\widehat{st}.
\]
The empty word is the identity. Hence the monoid presented by \(\mathcal R_S\) is \(S^\sharp\).

In particular, an old identity of \(S\) remains a one-letter normal form distinct from \(\varepsilon\); no unintended identification of identities has occurred.

### 4.4 The interface maps are supplied on generators

Give \(C^\sharp,A^\sharp,B^\sharp\) the respective systems
\[
\mathcal R_C,\quad\mathcal R_A,\quad\mathcal R_B.
\]
Supply the generator assignments
\[
\widehat c\longmapsto\widehat{i(c)},
\qquad
\widehat c\longmapsto\widehat{k(c)}.
\tag{9}
\]

Because \(i,k\) preserve multiplication, these assignments induce exactly the homomorphisms \(i^\sharp,k^\sharp\) of §3. Each sends \(\varepsilon\) to \(\varepsilon\). Injectivity follows either from (4) or directly from the distinct one-letter normal forms.

Thus the finite transformation has produced all three promised convergent systems and both promised injective unital maps. Every generator image is a word of length one.

## 5. The answer-preserving reduction

Let \(\mathcal F\) be the finite transformation defined by (5), (6), and (9). Form its monoid pushout \(U\) using disjoint tags on the alphabets for \(A^\sharp\) and \(B^\sharp\).

By Lemmas 1 and 2,
\[
\boxed{
\begin{aligned}
&\text{the finite semigroup amalgam }(C\to A,\ C\to B)
  \text{ weakly embeds}\\
&\quad\Longleftrightarrow
A^\sharp,B^\sharp\text{ admit compatible unital embeddings over }C^\sharp\\
&\quad\Longleftrightarrow
A^\sharp\to U\text{ and }B^\sharp\to U
\text{ are both injective}.
\end{aligned}
}
\tag{10}
\]

This is an effective many-one reduction: a source instance is transformed into one target instance, and (10) preserves both answers.

Suppose an algorithm halts on every promised input of the question and correctly decides whether both canonical maps are injective. Apply it to \(\mathcal F\) of each source instance. Section 4 proves that every such target satisfies every promise. By (10), the algorithm would decide the source problem in §2, contradicting [J00, Corollary 3.2].

**Theorem 3.** There is no algorithm that halts on every promised input in the request and decides whether both canonical maps into the pushout are injective. This remains true when all three input monoids are finite, every rewrite rule is of length \(2\to1\), and each interface generator maps to a single generator.

The reduction requires no attempt to decide whether an arbitrary rewrite system converges or whether an arbitrary presented homomorphism is injective. Those properties hold by construction.

## 6. Verification of the supplied controls

### 6.1 The negative control collapses a pair in each factor

Take
\[
I=\langle x\mid\ \rangle,\qquad
P=\langle x,y\mid xy=\varepsilon\rangle,\qquad
Q=\langle x,z\mid zx=\varepsilon\rangle.
\tag{11}
\]
The chosen rewrite rules are
\[
xy\longrightarrow\varepsilon,\qquad
zx\longrightarrow\varepsilon.
\]

Each system terminates because its rule decreases length by two. A left side has no nonempty proper suffix equal to a prefix of itself, so two distinct redexes in the same word cannot overlap. Reductions at disjoint redexes commute, giving local confluence. Termination then gives confluence; equivalently, every reduction reaches the unique normal forms described next.

The irreducible words of \(P\) are
\[
y^a x^b\qquad(a,b\in\mathbb N),
\tag{12}
\]
since avoiding the adjacent subword \(xy\) forces every \(y\) to precede every \(x\). The irreducible words of \(Q\) are
\[
x^a z^b\qquad(a,b\in\mathbb N).
\tag{13}
\]
In each factor the powers \(x^n\), including \(x^0=\varepsilon\), are distinct normal forms. Therefore both maps from the free monoid \(I\) are injective and unital.

In the pushout,
\[
z=z(xy)=(zx)y=y.
\tag{14}
\]
It follows that
\[
yx=zx=\varepsilon,
\qquad
xz=xy=\varepsilon.
\tag{15}
\]
But \(yx\) is a nonempty irreducible word of \(P\), and \(xz\) is a nonempty irreducible word of \(Q\). Thus both canonical maps fail to be injective.

In fact this pushout is the infinite cyclic group, viewed as a monoid. Equation (14) identifies \(z\) with \(y\), and (15) makes \(y\) a two-sided inverse of \(x\). Conversely the assignment
\[
x\mapsto 1,\qquad y\mapsto-1,\qquad z\mapsto-1
\]
respects the equations in the additive group \(\mathbb Z\). The maps between \(U\) and \(\mathbb Z\) obtained from these assignments are inverse on their generators.

This control uses infinite factors. The finite-factor undecidability theorem is established separately by the reduction above.

### 6.2 The identity-interface control is positive

Suppose \(P=I\) and \(\alpha=\operatorname{id}_I\). The maps
\[
\beta:P=I\to Q,\qquad \operatorname{id}_Q:Q\to Q
\]
form a compatible cocone.

For any compatible cocone \(f:P\to M\), \(g:Q\to M\), compatibility forces \(f=g\beta\), so it is uniquely determined by \(g\). Hence \(Q\) satisfies the pushout property:
\[
P*_I Q\cong Q.
\tag{16}
\]
Under this identification the canonical maps are \(\beta\) and \(\operatorname{id}_Q\). Both are injective by the input promise.

## 7. Why the group case differs

For an amalgam of groups with injective interface maps, the group normal-form theorem gives injective maps of both factors into the group amalgam [LS77, Chapter IV, §2].

The pushout computed in unital monoids agrees with the group pushout in this case. To see this, a unital homomorphism from a group into any monoid sends every group element to a unit: the image of its inverse is a two-sided inverse. Consequently a pair of compatible maps from the two groups into a monoid \(M\) factors through the group of units of \(M\). The universal property of the group amalgam therefore supplies exactly the universal property required in monoids.

Thus group inputs have the positive embedding property. The finite monoids in the reduction of §§3–5 are general monoids; adjoining an identity does not supply inverses for their old elements.

The terminology is also essential. The requested property permits extra intersections of factor images. It is exactly the notion called weak amalgam embedding in [J00]. A theorem restricted to embeddings with intersection precisely the interface would require an additional argument; the cited corollary already states the needed weak-embedding result.

## 8. Finite witnesses for failure and the limit of completion

Although there is no total decision procedure, noninjectivity has an effective semidecision procedure on the promised class.

Enumerate finite equational derivations in the finite presentation of \(U\), using either direction of every equation in all word contexts. Whenever both endpoints are words over one factor’s tagged alphabet, compute their normal forms using that factor’s promised convergent system. If the normal forms differ, output the endpoints and the derivation.

This procedure is sound: the derivation proves equality in \(U\), while the distinct factor normal forms prove inequality in the factor. It is complete for negative instances: a failure of injectivity gives such a pair, and equality in a finitely presented monoid is witnessed by a finite equational derivation.

Therefore every actual collapse can be exhibited by a finite witness. An unsuccessful or nonterminating completion attempt does not supply such a witness.

There cannot also be a sound, complete semidecision procedure for the positive cases on the entire promised class. Dovetailing it with the negative semidecision procedure would halt on every promised input and decide the problem, contradicting Theorem 3.

## 9. Obligation check

| Requirement | Resolution |
| --- | --- |
| Decide the stated property or prove it undecidable | Theorem 3 proves undecidability. |
| Exactly two factors and one interface | The source result is the two-factor Corollary 3.2; the transformation preserves the span. |
| Preserve finite terminating confluent systems | Rules (6), with the proof in §4. |
| Include the empty word | It is the distinct new identity and is an irreducible word. |
| Preserve injective unital interface maps | Fresh identity extensions (4) and generator assignments (9). |
| Ordinary embedding, allowing additional intersections | The source is weak amalgam embedding; Lemmas 1 and 2 preserve that condition. |
| Arbitrary ambient monoid | The source permits arbitrary semigroups; no finite ambient witness is assumed. |
| Relate ambient embeddability to canonical pushout maps | Lemma 1 and equivalence (10). |
| Check the negative and positive controls | Equations (11)–(16). |
| Explain the group/monoid distinction | §7. |
| Avoid using failed completion as a collapse proof | The proof uses the exact embedding theorem; §8 describes genuine collapse witnesses. |

No requested obligation remains open.

## References

- **[J00]** Marcel Jackson, “The embeddability of ring and semigroup amalgams is undecidable,” Journal of the Australian Mathematical Society, Series A 69(2) (2000), 272–286. Weak-embedding definition: pp. 274–275. General theorem: Theorem 1.5. Two-factor result used here: Corollary 3.2, p. 282. [DOI](https://doi.org/10.1017/S1446788700002214). [Publisher PDF](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/D288342F249C1862BA58218B423DDFCA/S1446788700002214a.pdf/embeddability_of_ring_and_semigroup_amalgams_is_undecidable.pdf).
- **[LS77]** Roger C. Lyndon and Paul E. Schupp, Combinatorial Group Theory, Springer, 1977; reprint 2001. Chapter IV, §2: HNN extensions and free products with amalgamation. [Publisher page](https://link.springer.com/book/10.1007/978-3-642-61896-3).

---

## Appendix: original request

# Q08-request-05 · Can two word calculi be glued without losing distinctions inside either calculus?

A library has two calculi for composing labelled operations in sequence and a common interface calculus. A component can safely be reused inside the combination only if every pair of its diagrams that becomes equal there was already equal inside that component. Decide this property for the following input class.

Receive three finite string rewrite systems presenting monoids I, P and Q, each promised terminating and confluent on all words including the empty word. Receive maps from each generator of I to words of P and Q, promised to induce injective unital homomorphisms. Form the monoid U on disjoint tagged generators of P and Q with both sets of equations and the identification of the two images of each interface generator. Is there one algorithm that halts on every promised input and decides whether **both** canonical maps P → U and Q → U are injective? Give such an algorithm and a proof, or prove undecidability by a reduction preserving convergence and the two input embeddings. The result determines whether adding the foreign operations creates new equations on diagrams written solely in a component's own alphabet.

Equivalently, the question is whether P and Q embed in some monoid with their copies of I agreeing. The universal property of U proves that equivalence. Additional intersection of the two images is allowed. A normal form for the union would suffice in an instance; failure of a chosen completion procedure alone cannot witness a collapsed pair. Finite monoid multiplication tables are admissible inputs via the rules multiplying adjacent nonidentity letters, with the identity represented by the empty word. Free products with amalgamation of groups admit the group normal-form theorem. Check the differences between groups, semigroups and unital monoids and between ordinary and strong amalgam embedding when applying an existing theorem. A published impossibility on a promised subclass suffices with an explicit transfer. [Lyndon and Schupp, *Combinatorial Group Theory*](https://doi.org/10.1007/978-3-642-61896-3)

For a negative control, take I free on x, P with the single rule xy → ε, and Q with zx → ε, where ε is the empty word. Both rules decrease length and have no self-overlap. The powers of x are distinct normal forms in each component. In the pushout z = z(xy) = (zx)y = y, so yx = ε there even though yx is irreducible in P. Conversely if P = I and its interface map is the identity, the pushout is Q and both component maps are faithful. These cases leave the general decision problem open.
