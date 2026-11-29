**The proposed tensor notion has two substantial obstructions: existence fails for every theory having a closed term in each sort, and uniqueness fails even for finitely presented theories with no closed terms.** Both statements admit explicit proofs.

There is nevertheless an exact decomposition theorem for theories of finite-group actions, and there is a canonical groupoid of decompositions. The latter retains information that a lattice cannot generally retain.

I use the Kronecker tensor, whose universal property requires the operations of the two theories to commute. Its unit is
\[
\mathbb I=\mathbf{FinSet}^{op},
\]
the one-sorted theory with no specified operations or equations. For many-sorted theories, I use the tensor universal for functors preserving finite products separately in the two arguments, and take \(\simeq\) to mean equivalence of finite-product categories. This does not identify theories merely because their categories of models are equivalent. The standard one-sorted tensor and its model-theoretic characterization are given by Hyland–Power, Definition 3.2 and Theorem 3.4. [ncatlab.org](https://ncatlab.org/nlab/files/HylandPower-UnderstandingUniversalAlgebra.pdf?utm_source=chatgpt.com)

## 1. A general failure of existence

Write \(1_T\) for the terminal context of a theory \(T\). Consider the property
\[
\mathsf H(T):
\qquad
T(1_T,X)\ne\varnothing
\quad\text{for every sort context }X.
\]
Equivalently, every generating sort has a closed term. This condition is invariant under equivalence of finite-product categories.

### Theorem 1

If a finitely presented many-sorted theory \(T\) satisfies \(\mathsf H(T)\), then \(T\) has **no finite factorization into tensor-indecomposable theories**.

In particular, this applies to every one-sorted theory having a nullary term.

The proof has two parts.

### 1.1 A fixed nonunit theory absorbed by every such \(T\)

Let \(D\) have unary operations \(z,o\), a binary operation \(m\), and equations
\[
\begin{aligned}
m(x,o(y))&=x,\\
m(x,z(y))&=z(x),\\
z(o(x))&=z(x).
\end{aligned}
\tag{1}
\]

This is a finite presentation. It admits an interpretation into \(\mathbb I\):
\[
z,o\longmapsto\mathrm{id},
\qquad
m\longmapsto\pi_1.
\tag{2}
\]

However, \(D\not\simeq\mathbb I\). On the set \(\{0,1\}\), interpret \(z\) as the constant-zero function, \(o\) as the constant-one function, and \(m\) as Boolean conjunction. All three equations hold, while \(z\ne\mathrm{id}\). Thus \(D\) has distinct unary terms. A one-sorted theory equivalent to \(\mathbb I\) must send its generating sort to the one-generator context of \(\mathbb I\), which has only the identity unary operation.

Now suppose first that \(T\) is one-sorted and has a closed term \(c\). In \(T\otimes D\), commutation with that nullary term gives
\[
z(c)=c=o(c).
\]
Consequently,
\[
x
=m(x,o(c))
=m(x,c)
=m(x,z(c))
=z(x).
\]
Hence \(z=\mathrm{id}\). The third equation in (1) then gives \(o=\mathrm{id}\), and the second gives \(m=\pi_1\).

Every operation from \(D\) has therefore become a projection. Interpretation (2) supplies the inverse to the canonical interpretation of \(T\), so
\[
\boxed{T\otimes D\simeq T.}
\tag{3}
\]

The same calculation applies separately at every sort of a many-sorted theory satisfying \(\mathsf H\). Thus every such theory is tensor-decomposable into two nonunit theories.

That alone would not prove failure of finite atomic factorization: a decomposable theory might still be a tensor product of other indecomposable theories. The next step rules this out.

### 1.2 A tensor satisfying \(\mathsf H\) must have a factor satisfying \(\mathsf H\)

Let \(\mathbf2=\{0<1\}\), regarded as a category whose finite products are conjunction. Define
\[
h_A:A\longrightarrow\mathbf2,
\qquad
h_A(X)=
\begin{cases}
1,&A(1_A,X)\ne\varnothing,\\
0,&A(1_A,X)=\varnothing.
\end{cases}
\]
This is a functor: a closed term can be composed with a morphism. It preserves finite products because a product context has a closed term exactly when each factor does.

The assignment
\[
(X,Y)\longmapsto h_A(X)\vee h_B(Y)
\]
preserves finite products separately, by distributivity of conjunction and disjunction. It therefore induces a finite-product functor
\[
A\otimes B\longrightarrow\mathbf2.
\]

If neither \(X\) nor \(Y\) has a closed term, then their pure tensor maps to \(0\). That pure tensor cannot have a closed term, since its image would be a nonexistent arrow \(1\to0\).

Conversely, a closed term in either \(X\) or \(Y\) supplies a closed term in their pure tensor. Therefore
\[
\mathsf H(A\otimes B)
\quad\Longleftrightarrow\quad
\mathsf H(A)\ \text{or}\ \mathsf H(B).
\tag{4}
\]

Suppose now that
\[
T\simeq T_1\otimes\cdots\otimes T_n
\]
and \(\mathsf H(T)\). Equation (4) implies that some \(T_i\) satisfies \(\mathsf H\). But (3) makes that \(T_i\) decomposable. Thus the displayed factorization cannot consist entirely of tensor-indecomposable theories. ∎

This excludes the theories of pointed sets, monoids, groups, abelian groups, unital rings, and every finitely presented one-sorted module theory from finite atomic tensor factorization under the proposed definition.

The obstruction is stronger than the familiar observation that some theories are tensor-idempotent. It proves absence of atomic factorizations, not just failure of their uniqueness.

## 2. Removing constants does not restore uniqueness

A second obstruction occurs in theories of group actions. These are different from the theory of groups.

For a group \(G\), let \(\mathsf A_G\) be the one-sorted theory of left \(G\)-actions. Its operations with \(n\) inputs and one output are
\[
\mathsf A_G(n,1)=G\times\{1,\ldots,n\},
\]
where \((g,i)\) denotes \(g x_i\). There are no nullary operations. A finite group presentation gives a finite presentation of \(\mathsf A_G\) by unary operations and equations.

Two commuting actions are exactly an action of the direct product, so
\[
\mathsf A_G\otimes\mathsf A_H
\simeq
\mathsf A_{G\times H}.
\tag{5}
\]

To obtain a counterexample involving genuine tensor-indecomposables, we must also rule out decompositions through theories that are not group-action theories.

### Lemma: tensor factors of action theories are action theories

For a monoid \(M\), every tensor decomposition
\[
\mathsf A_M\simeq A\otimes B
\]
comes from a direct-product decomposition
\[
M\cong N\times K,
\qquad
A\simeq\mathsf A_N,\quad B\simeq\mathsf A_K.
\tag{6}
\]
This holds even when \(A,B\) are initially allowed to be many-sorted.

**Proof for one-sorted factors.** There is an augmentation
\[
\varepsilon:\mathsf A_M\longrightarrow\mathbb I,
\qquad
(m,i)\longmapsto i.
\]
It induces augmentations of \(A\) and \(B\). The canonical interpretation \(A\to A\otimes B\) has a retraction: interpret \(A\) identically and interpret \(B\) through
\[
B\longrightarrow\mathbb I\longrightarrow A.
\]
The latter interpretation uses only projections, which commute with all operations of \(A\). Therefore \(A\to\mathsf A_M\) is faithful. The same holds for \(B\).

Every subtheory of \(\mathsf A_M\) is \(\mathsf A_N\) for a submonoid \(N\subseteq M\). Indeed, if the operation \(m x_i\) belongs to the subtheory, substitution of the same variable in all inputs produces the unary operation \(m x\); conversely, composing that unary operation with \(\pi_i\) recovers \(m x_i\).

Equation (5), with monoids in place of groups, now gives (6).

**Reduction of many-sorted factors.** Every context of \(A\otimes B\) is a finite product of pure tensors. Under an equivalence with \(\mathsf A_M\), context sizes add under products. Hence the one-generator context must be equivalent to some pure tensor \(a\otimes b\).

The augmentation gives a finite-product functor
\[
\beta:B\longrightarrow\mathbb I
\]
with \(\beta(b)\) equal to the one-generator context. The separately product-preserving assignment
\[
(x,y)\longmapsto x^{\beta(y)}
\]
induces a retraction
\[
r_A:A\otimes B\longrightarrow A
\]
of \(x\mapsto x\otimes b\). Since every \(x\otimes b\) is a finite power of \(a\otimes b\), applying \(r_A\) shows that every context of \(A\) is a finite power of \(a\). Thus \(A\) is one-sorted up to equivalence. The symmetric argument handles \(B\). ∎

For groups, the monoids \(N,K\) in (6) must be groups. Consequently:

\[
\boxed{
\text{Tensor factorizations of }\mathsf A_G
\text{ are exactly direct-product factorizations of }G.
}
\tag{7}
\]

### An explicit nonunique atomic factorization

Define
\[
G_r=
\langle a,t\mid a^{11}=1,\ tat^{-1}=a^r\rangle
\cong C_{11}\rtimes_r\mathbb Z
\]
for \(r=3,9\).

These groups are finitely presented, directly indecomposable, and nonisomorphic.

To prove nonisomorphism, observe that the finite-order elements form the characteristic subgroup \(C_{11}\), and the quotient is \(\mathbb Z\). An isomorphism \(G_r\to G_s\) must induce multiplication by \(+1\) or \(-1\) on that quotient. It follows that
\[
r=s^{\pm1}\pmod{11}.
\]
But
\[
\{3,3^{-1}\}=\{3,4\},
\qquad
\{9,9^{-1}\}=\{9,5\}.
\]

For direct indecomposability, suppose \(G_r=H\times K\). Quotienting by the torsion subgroup gives \(\mathbb Z\), so one factor is finite. A nontrivial finite factor must be the entire prime-order torsion subgroup \(C_{11}\). The other factor would then be infinite cyclic and commute with it, making \(G_r\) abelian, contrary to \(r\ne1\).

Nevertheless,
\[
G_3\times\mathbb Z\cong G_9\times\mathbb Z.
\tag{8}
\]
Write the target generators as \(b,u,v\), with \(v\) generating the additional central copy of \(\mathbb Z\). An isomorphism is
\[
a\longmapsto b,\qquad
t\longmapsto u^3v,\qquad
z\longmapsto u^5v^2.
\]
The relations hold because
\[
9^3\equiv3,\qquad 9^5\equiv1\pmod{11}.
\]
The exponent matrix
\[
\begin{pmatrix}3&5\\1&2\end{pmatrix}
\]
has determinant \(1\); explicitly, the images recover \(u\) and \(v\) through \(t^2z^{-1}\) and \(t^{-5}z^3\). This construction specializes the finite-cyclic-by-infinite-cyclic cancellation phenomena studied by Baumslag and by Burrow–Steinberg. [numdam.org](https://www.numdam.org/article/CM_1974__29_3_249_0.pdf?utm_source=chatgpt.com)

By (7),
\[
\boxed{
\mathsf A_{G_3}\otimes\mathsf A_{\mathbb Z}
\simeq
\mathsf A_{G_9}\otimes\mathsf A_{\mathbb Z}
}
\tag{9}
\]
gives two different factorizations into ambient tensor-indecomposable theories.

Thus uniqueness fails even with:

- finite presentations;
- no nullary operations;
- faithful canonical interpretations of the factors;
- factors proved indecomposable against arbitrary many-sorted tensor factors.

### A positive theorem

For finite \(G\), equation (7) and the Remak–Krull–Schmidt theorem give:

> **Every theory of actions of a finite group has a finite tensor factorization into ambient tensor-indecomposable theories, unique up to permutation and equivalence.**

Its factors are the action theories of the directly indecomposable group factors. This is a divisor-closed class: a tensor factor of such a theory is again a finite-group action theory. The group-theoretic uniqueness theorem and algorithms for finding these decompositions are treated by Wilson. [arxiv.org](https://arxiv.org/pdf/1005.0548?utm_source=chatgpt.com)

## 3. What “largest class” can mean

Let \(M\) be the commutative monoid of equivalence classes of finitely presented theories under tensor product, and let \(\mathcal A\) be its set of atoms.

There is a canonical homomorphism
\[
\pi:\mathbb N^{(\mathcal A)}\longrightarrow M,
\qquad
(n_A)\longmapsto
\left[\bigotimes_A A^{\otimes n_A}\right],
\tag{10}
\]
where the superscript \((\mathcal A)\) means finite support.

The fiber
\[
\pi^{-1}([T])
\]
is precisely the set of finite atomic factorizations of \(T\), modulo permutation and factor equivalence.

Therefore the largest **pointwise** class exists:
\[
\mathcal U=
\{T:\lvert\pi^{-1}([T])\rvert=1\}.
\tag{11}
\]
This is an exact description, but it restates the factorization property rather than recognizing it through independent structural invariants.

Moreover, \(\mathcal U\) is not tensor-closed. Each of the three factors in (9) belongs to \(\mathcal U\), while the tensor product in (9) does not.

If instead uniqueness is evaluated **only among factors belonging to a chosen tensor-closed class**, there need not be a greatest such class. For example, the classes generated respectively by
\[
\{\mathsf A_{G_3},\mathsf A_{\mathbb Z}\},
\qquad
\{\mathsf A_{G_9},\mathsf A_{\mathbb Z}\}
\]
are each internally free commutative monoids on two generators. In \(G_r^a\times\mathbb Z^b\), the torsion subgroup has order \(11^a\), and the quotient by torsion has rank \(a+b\), so the exponents are determined. A factorial class encompassing both classes would contradict (9).

That relative statement does **not** prove that no greatest tensor-closed subclass of the ambient class \(\mathcal U\) exists. Those are different questions.

### A structural criterion for restricted classes

A useful theorem can be stated independently of Lawvere theories.

Let \(\mathcal C\) be closed under tensor products and ambient tensor factors. Suppose:

1. **Factor descent is well-founded:** there is no infinite sequence
   \[
   T_0\simeq T_1\otimes B_0,\quad
   T_1\simeq T_2\otimes B_1,\quad\ldots
   \]
   with every \(T_i,B_i\) nonunit.

2. **Refinement holds:** whenever
   \[
   \bigotimes_{i=1}^m A_i
   \simeq
   \bigotimes_{j=1}^n B_j,
   \]
   there are \(C_{ij}\in\mathcal C\) such that
   \[
   A_i\simeq\bigotimes_j C_{ij},
   \qquad
   B_j\simeq\bigotimes_i C_{ij}.
   \]

3. The unit has no nontrivial tensor factorization.

Then every theory in \(\mathcal C\) has a finite unique atomic factorization.

**Proof.** Well-founded induction gives existence: split a nonatom and apply induction to its factors. For uniqueness, refine two atomic factorizations into the matrix \(C_{ij}\). Each row has exactly one nonunit entry because its product is an atom; each column has exactly one for the same reason. These entries match the two lists bijectively. ∎

Conversely, a class with finite unique factorization has these properties, using atomic multiplicities to construct refinements and atomic length to prove well-foundedness.

The remaining classification problem is therefore to identify substantial divisor-closed classes for which descent and refinement hold. Theorem 1 obstructs descent; equation (9) obstructs refinement.

## 4. A canonical groupoid exists; a lattice generally does not

There are two different notions of decomposition worth retaining.

### Abstract factorizations

An abstract factorization is a finite family
\[
(T_i)_{i\in I}
\]
whose tensor product is equivalent to \(T\). An equivalence between two such families consists of a bijection of index sets and equivalences between the matched factors.

Restricting to atomic factors gives a groupoid whose connected components are exactly the fiber in (10).

### Factorizations with a specified identification

A more informative groupoid has tuples
\[
\left((T_i)_{i\in I},\,
\phi:\bigotimes_iT_i\xrightarrow{\simeq}T\right).
\tag{12}
\]
A morphism consists of a bijection \(\sigma:I\to J\) and factor equivalences \(f_i\), satisfying
\[
\phi'\circ
\left(\bigotimes_i f_i\right)
\circ c_\sigma
=\phi,
\tag{13}
\]
where \(c_\sigma\) is the tensor permutation. Here equivalences are taken modulo natural isomorphism; retaining those natural isomorphisms instead gives a corresponding 2-groupoid.

This construction is invariant under equivalence of \(T\). It records both the factor types and how they are identified with \(T\).

Those two kinds of information need not be determined together. For
\[
T=\mathsf A_{C_2\times C_2},
\]
the atomic multiset is uniquely
\[
\{\mathsf A_{C_2},\mathsf A_{C_2}\}.
\]
But \(C_2^2\) has three order-two subgroups, and any two form a direct-product decomposition. Its automorphisms permute the three possible unordered pairs transitively. There is consequently no automorphism-invariant choice of the embedded factors.

### Refinement

A refinement replaces each \(T_i\) by a finite tensor factorization. Formally, a refinement of a family indexed by \(I\) by one indexed by \(J\) consists of a surjection \(p:J\to I\) and equivalences
\[
T_i\simeq\bigotimes_{j\in p^{-1}(i)}S_j,
\]
compatible with the chosen identification with \(T\), if that identification is retained.

After excluding unit factors and passing to equivalence classes, this gives a refinement poset.

It need not be a lattice. The two atomic factorizations in (9) have no common refinement: an atomic factor cannot be refined into several nonunit factors.

Even unique atomic factorization does not ensure a lattice of abstract decompositions. For eight identical atoms, consider groupings of sizes
\[
(4,4)
\qquad\text{and}\qquad
(3,3,2).
\]
They have incomparable maximal common refinements
\[
(3,3,1,1)
\qquad\text{and}\qquad
(3,2,2,1).
\]
There is no common refinement with three groups, since \(3,3,2\) cannot be grouped into \(4,4\). This is realized by the theory \(\mathsf A_{(C_2)^8}\).

Thus the groupoid and refinement category are available canonically. A lattice requires additional hypotheses or additional labels.

## 5. Coproducts: a different existence obstruction and a different positive theorem

For freely combining operations on the same sorts, work with coproducts in the category with those sorts fixed. Their presentations take the operations and equations of both factors without adding interaction equations. Their coprojections need not be faithful. [ncatlab.org](https://ncatlab.org/nlab/files/HylandPower-UnderstandingUniversalAlgebra.pdf?utm_source=chatgpt.com)

### A theory with no finite coproduct factorization into atoms

In the one-sorted category, let
\[
E=\langle\varnothing\mid x=y\rangle.
\]
Its models are sets of cardinality at most one. It has no closed terms, and
\[
E\sqcup E\cong E.
\]

In fact, \(E\) has no finite coproduct factorization into nonunit coproduct-indecomposables.

Suppose
\[
E\cong A_1\sqcup\cdots\sqcup A_n.
\]
The coprojections force every \(A_i\) to have no closed terms.

If \(A_i\not\cong E\), it has a model with at least two elements: some set of operations \(A_i(k,1)\) has at least two elements, and the product-preserving representable functor \(A_i(k,-)\) supplies such a model. Its free algebra on countably many generators is then countably infinite: different generators remain distinct, and a finite signature has only countably many terms.

If every \(A_i\not\cong E\), transport these structures onto the same countably infinite set. That set acquires a model of their coproduct, contradicting its identification with \(E\).

Thus some \(A_i\cong E\), but \(E\cong E\sqcup E\) makes that factor non-atomic. ∎

This particular obstruction is excluded by assumptions requiring the structural theory of projections to embed faithfully. It nevertheless shows that finite presentation alone is insufficient.

### Grushko gives a positive coproduct theorem

For group-action theories,
\[
\mathsf A_G\sqcup\mathsf A_H
\simeq
\mathsf A_{G*H}.
\tag{14}
\]

Moreover, arbitrary fixed-one-sort coproduct factors of \(\mathsf A_G\) are themselves group-action theories. The augmentation/retraction argument from §2 works for coproducts as well. It makes each factor a faithful subtheory of \(\mathsf A_G\), hence a unary action theory; the induced retraction of unary-operation monoids makes its monoid a group.

Consequently Grushko’s theorem yields:

> **For every finitely presented group \(G\), \(\mathsf A_G\) has a finite coproduct factorization into ambient coproduct-indecomposable theories, unique up to permutation and equivalence.**

The factors come from the freely indecomposable group factors, with each free-generator factor contributing \(\mathsf A_{\mathbb Z}\). Grushko’s existence and uniqueness statements are stated in Diao–Feighn, Theorem 1.1. The free factors remain finitely presented because they are retracts of \(G\). [arxiv.org](https://arxiv.org/pdf/math/0510198?utm_source=chatgpt.com)

Thus the same theories have different decomposition theories under tensor and coproduct:
\[
\text{tensor}\longleftrightarrow\text{group direct product},
\qquad
\text{coproduct}\longleftrightarrow\text{group free product}.
\]

## 6. Pushouts and distributive laws require additional data

### Pushouts

An arbitrary pushout presentation is too permissive to identify mathematical factors.

Given a finite presentation
\[
T=\langle\Sigma\mid \ell_e=r_e\rangle,
\]
let \(F_\Sigma\) be the free theory on \(\Sigma\), and let \(K\) be free on one operation of the appropriate profile for each equation. The equation sides induce
\[
\ell,r:K\rightrightarrows F_\Sigma.
\]
Then
\[
\boxed{
T\cong F_\Sigma\sqcup_{K\sqcup K}K,
}
\tag{15}
\]
where the span maps are \([\ell,r]\) and the fold \(K\sqcup K\to K\).

A cocone over this span is exactly an interpretation of \(F_\Sigma\) identifying each \(\ell_e\) with \(r_e\). This proves (15).

So unrestricted pushouts already express every finite presentation through finite free theories. This is a quotient construction: the fold identifies operations. It does not establish a decomposition over an embedded common subtheory.

A substantive pushout decomposition theorem must specify:

- the permitted interface theories;
- whether interface interpretations and factor interpretations must be faithful;
- which pushout decompositions count as proper;
- the equivalence relation between decomposition diagrams.

Without those choices, there is no specified notion of pushout-indecomposability to classify. Requiring merely a pushout also admits
\[
T\sqcup_T T\cong T.
\]

### Distributive laws

A distributive law is part of the combination data. The two theories alone do not determine the composite.

For example, let
\[
W_G(X)=G\times X
\]
be the action monad of \(G\). An action
\[
\alpha:H\to\operatorname{Aut}(G)
\]
gives a distributive law
\[
W_HW_G\Rightarrow W_GW_H,
\qquad
(h,g,x)\longmapsto(\alpha_h(g),h,x),
\]
whose composite is the action monad of \(G\rtimes_\alpha H\).

For \(G=C_3\) and \(H=C_2\), the trivial action gives \(C_6\); inversion gives \(S_3\). The factors are the same, but the laws and composites differ.

Cheng supplies a native formulation for Lawvere theories through factorization systems over \(\mathbf{FinSet}^{op}\). The relevant uniqueness is modulo zigzags of structural maps; it is not literal uniqueness of the intermediate context. [arxiv.org](https://arxiv.org/pdf/1112.3076?utm_source=chatgpt.com)

For three or more monads, compatible pairwise laws must also satisfy coherence conditions. Cheng’s iterated-distributive-law theorem uses Yang–Baxter equations to obtain coherent composite monads. [arxiv.org](https://arxiv.org/abs/0710.1120?utm_source=chatgpt.com)

## 7. A precise theorem for preserving diagrammatic completeness

Atomic factorization is not required for modular completeness. What is required is control of the interaction equations.

Here is one sufficient theorem.

Let \(A,B\) be theories over the same structural theory \(J\), and let \(C\) be the intended composite theory. Suppose:

1. Diagrammatic calculi \(D_A,D_B\) present \(A,B\) faithfully.

2. A specified collection \(R\) of mixed diagram equations is sound in \(C\).

3. Every combined diagram is provably equal, using the local equations and \(R\), to
   \[
   b\circ a,
   \qquad a\in A,\quad b\in B.
   \]

4. For every pair of contexts \(X,Z\), composition induces a bijection
   \[
   \frac{
   \displaystyle\bigsqcup_Y B(Y,Z)\times A(X,Y)
   }{
   (b\circ j,a)\sim(b,j\circ a),\ j\in J
   }
   \;\xrightarrow{\;\cong\;}\;
   C(X,Z).
   \tag{16}
   \]

Then the combined diagram calculus is sound and complete for \(C\).

**Proof.** Soundness follows from local soundness and assumption 2. Normalize two diagrams having the same denotation to pairs \((b,a)\) and \((b',a')\). By injectivity in (16), the pairs are connected by the specified structural identifications. Local completeness proves the equalities in the corresponding \(A\)- and \(B\)-expressions. Composing these equalities proves equality of the normalized diagrams and hence of the original diagrams. Surjectivity in (16) gives a diagram for every morphism of \(C\). ∎

The two substantive obligations are therefore:

\[
\boxed{
\text{normalization using mixed equations}
\quad+\quad
\text{uniqueness modulo the interface}.
}
\]

Completeness of the separate calculi does not establish either obligation.

There are existing results of this form. Bonchi–Sobociński–Zanasi decompose Lawvere theories arising from suitable linear equational presentations into a PROP for the algebraic operations and a PROP for copying and discarding. Their theorem has a material hypothesis: nonlinear equations can require an additional quotient. Their abelian-group example explicitly requires the nonlinear inverse equation as such a quotient. [discovery.ucl.ac.uk](https://discovery.ucl.ac.uk/id/eprint/10046407/1/main.pdf?utm_source=chatgpt.com)

More generally, finite-product theories admit graphical presentations using operation generators, copying, discarding, and the relevant equations. Selinger’s finite-product coherence theorem makes precise the required diagrammatic equalities. This provides presentation completeness; it does not select independently developed mathematical domains or establish completeness using geometric deformation alone. [arxiv.org](https://arxiv.org/pdf/0908.3347?utm_source=chatgpt.com)

The unresolved part of the proposed programme is therefore specific: an independent structural characterization of the full class \(\mathcal U\), decomposition theorems for specified admissible interfaces, and a generation theorem from a specified collection of independently developed diagrammatic calculi. The results above establish substantial exclusions and positive families, but do not supply that largest-class characterization or that generation theorem.
