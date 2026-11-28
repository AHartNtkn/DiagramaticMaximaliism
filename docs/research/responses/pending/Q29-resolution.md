# Q29 — Decidable recognition and synthesis of free symmetric monoidal diagrams

**Status: resolved.** Under the stated promise that a total source-equality program is supplied, the requested recognition and synthesis problem is decidable. A successful target can always be chosen from a subset of the supplied generators, with their original ordered input and output sorts. Exact rational linear algebra then bounds every generator image, leaving a finite search and finitely many calls to the supplied equality program.

The proof below applies to the precise acyclic port-graph language in the request, including empty interfaces, zero-port generators, disconnected diagrams, and structural permutations. It does not introduce additional equations on target graphs.

## 1. The theorem

Let

\[
\mathcal C=\mathsf F_S(G)/E
\]

be the presented strict symmetric monoidal category. Here:

- \(S\) is the finite set of wire sorts;
- \(G=\{g_1,\ldots,g_n\}\) is the finite generator signature, with each \(g_i:u_i\to v_i\) typed by ordered words over \(S\);
- \(E=\{\ell_a=r_a:1\leq a\leq m\}\) is the finite list of equations between parallel terms;
- \(\mathsf F_S(G)\) denotes the free strict symmetric monoidal category, with the graph equality specified in the request;
- a total program deciding equality in \(\mathcal C\) is supplied.

**Theorem.** There is an algorithm that terminates on every such promised input and returns exactly one of the following:

1. **No:** no finite signature gives the requested isomorphism.
2. **Yes:** a subset \(B\subseteq G\), a fresh target primitive \(b_g\) of the same ordered type as each \(g\in B\), and a parallel target diagram \(D_i\) for each source generator, such that the substitutions

   \[
   F(g_i)=D_i,
   \qquad
   H(b_g)=g
   \]

   induce mutually inverse strict symmetric monoidal functors

   \[
   \mathcal C\underset{H}{\overset{F}{\rightleftarrows}}
   \mathsf F_S(B).
   \]

Both functors fix the wire sorts. The algorithm may require

\[
F(g)=b_g\qquad(g\in B)
\]

without losing any positive instance. Thus the inverse image of every target primitive can be a single supplied generator; searching for arbitrarily large inverse terms is unnecessary.

The target is the ordinary free graphical category. The correspondence between the symmetric monoidal axioms and graph isomorphism is the coherence result stated in Selinger, Theorem 3.12 [1]. The recognition argument below is proved directly.

## 2. A computable invariant fixes the number of target primitives

For a source term \(t\), define its generator-count vector

\[
\nu(t)\in\mathbb N^n.
\]

The \(i\)-th coordinate counts the generator-labelled vertices labelled \(g_i\) in the free diagram of \(t\), before imposing \(E\). Equivalently, define it recursively by

\[
\begin{aligned}
\nu(g_i)&=e_i,\\
\nu(\mathrm{id})&=0,\\
\nu(\sigma)&=0,\\
\nu(t\circ s)&=\nu(t)+\nu(s),\\
\nu(t\otimes s)&=\nu(t)+\nu(s),
\end{aligned}
\]

where \(e_i\) is the \(i\)-th standard basis vector and \(\sigma\) is any structural permutation.

Form the integer matrix \(D\) whose \(a\)-th row is

\[
d_a=\nu(\ell_a)-\nu(r_a),
\]

and define

\[
L=\operatorname{span}_{\mathbb Q}\{d_1,\ldots,d_m\},
\qquad
V_{\mathcal C}=\mathbb Q^n/L.
\]

### Lemma 1: equality preserves the count class

If \(s=t\) in \(\mathcal C\), then

\[
\nu(s)-\nu(t)\in L.
\]

**Proof.** Every strict symmetric monoidal axiom preserves generator counts. Applying a defining equation changes the count vector by its row \(d_a\), or by \(-d_a\) in the reverse direction. Placing an equation in a well-typed composition or tensor context adds the same counts to both sides. Reflexivity, symmetry, and transitivity preserve membership of the count difference in \(L\). Induction on an equational derivation proves the assertion. ∎

Only this implication is used. Equal count classes need not imply equal arrows.

### Lemma 2: inverse substitutions induce inverse linear maps

A generator substitution defining a strict symmetric monoidal functor induces a linear map between the corresponding count spaces. Send \([e_i]\) to the count class of the image of \(g_i\).

The map is well-defined: the substitution respects each defining equation, so Lemma 1 sends every source relation vector into the target relation span. Substitution adds generator counts according to its count matrix; consequently composition of substitutions induces composition of linear maps.

If two substitutions are inverse on arrows, their induced linear maps are inverse, because they are inverse on every generator class. Thus \(V_{\mathcal C}\) is an invariant of the required isomorphisms. This argument respects all typing restrictions; it never assumes that an arbitrary vector relation can be realized by a typed equation.

For a free target on a signature \(T\), there are no nonstructural equations, so

\[
V_{\mathsf F_S(T)}=\mathbb Q^T.
\]

Therefore every successful target has exactly

\[
\boxed{|T|=k:=\dim_{\mathbb Q}V_{\mathcal C}
      =n-\operatorname{rank}_{\mathbb Q}D.}
\]

The finite presentation determines this number before any source-equality call.

## 3. Target primitives can be chosen from the supplied generators

The following strengthens the surjectivity observation in the request. In particular, it removes the possible extra straight wires in the image of a selected generator.

### Lemma 3: primitive normalization

Suppose

\[
J:\mathcal C\longrightarrow\mathsf F_S(T)
\]

is a strict symmetric monoidal functor that is surjective on arrows and fixes the wire sorts. For every target primitive \(b:U\to W\), some source generator \(g:A\to Z\) has image equal to that single primitive with input and output permutations, and with no direct boundary-to-boundary wires.

**Proof.** Choose a source term \(t:U\to W\) for which \(J(t)\) is the isolated primitive \(b\). The sum of the target vertex counts of the generator uses in \(t\) is one. Exactly one generator use, labelled by some \(g\), therefore has an image with a vertex; its image has precisely one vertex labelled \(b\). Every other generator use has a zero-vertex image, hence a structural permutation.

Replace those other generator uses in \(t\) by their structural images, retaining the selected \(g\) as a formal vertex. Call the resulting one-vertex graph \(K\). It has boundary \(U\to W\) and one vertex of type \(A\to Z\).

In any acyclic graph with exactly one vertex, every input slot of that vertex is wired from a boundary input, and every output slot is wired to a boundary output. An edge from the vertex back to itself would be a directed cycle. All remaining wires therefore connect boundary inputs directly to boundary outputs.

Let \(p\) be the number of these direct wires in \(J(g)\), and let \(q\) be their number in \(K\). Counting input ports gives

\[
|A|=|U|+p,
\qquad
|U|=|A|+q.
\]

Thus \(p+q=0\), so \(p=q=0\). Every boundary port is incident to a slot of the unique vertex. The wiring of \(J(g)\) is therefore exactly

\[
J(g)=\pi_{\mathrm{out}}\circ b\circ\pi_{\mathrm{in}},
\]

for typed structural permutations \(\pi_{\mathrm{in}}:A\to U\) and \(\pi_{\mathrm{out}}:W\to Z\). This also proves the corresponding assertion for the output ports. ∎

Different target primitive labels require different selected source generators: a fixed generator image cannot simultaneously have exactly one vertex of two different labels.

Now assume that \(J\) is an isomorphism. Select one such generator \(g_b\) for every \(b\in T\), and let \(B\) be their set. Introduce a fresh primitive \(b_{g_b}\) with exactly the ordered type of \(g_b\). The map

\[
b_{g_b}\longmapsto J(g_b)
\]

extends to an isomorphism \(\mathsf F_S(B)\to\mathsf F_S(T)\): it bijects the primitive labels and permutes their input and output ports. An explicit inverse sends

\[
b\longmapsto
\pi_{\mathrm{out}}^{-1}\circ b_{g_b}\circ
\pi_{\mathrm{in}}^{-1}.
\]

Composing this inverse with \(J\) produces an isomorphism \(F\) satisfying

\[
F(g)=b_g\qquad(g\in B).
\]

Its inverse necessarily sends \(b_g\) to the original source generator \(g\). Hence every positive instance has the normalized form stated in the theorem.

This proof also covers scalar primitives \(b:I\to I\). In that case the selected source generator must itself have empty input and output lists.

## 4. Exact counts make the forward search finite

Compute \(k=\dim V_{\mathcal C}\). Enumerate all \(k\)-element subsets

\[
B=\{g_{b_1},\ldots,g_{b_k}\}\subseteq G
\]

whose classes \([e_{b_1}],\ldots,[e_{b_k}]\) form a basis of \(V_{\mathcal C}\). Use the source index order to order each subset; there is no need to enumerate its permutations.

For each such subset, compute the unique rational coordinates

\[
[e_i]=\sum_{j=1}^k c_{ij}[e_{b_j}].
\]

Discard the subset if any \(c_{ij}\) is negative or nonintegral.

For a normalized isomorphism from Section 3, the induced linear isomorphism sends \([e_{b_j}]\) to the standard basis vector corresponding to \(b_{g_{b_j}}\). It follows that

\[
\boxed{c_{ij}=
\text{number of vertices labelled }b_{g_{b_j}}
\text{ in }F(g_i).}
\]

Thus each generator image has the exact total vertex count

\[
N_i=\sum_{j=1}^k c_{ij}.
\]

These are exact counts for the chosen candidate basis, not lower bounds or an open-ended size search.

### An explicit matrix calculation

Let \(r=\operatorname{rank}D=n-k\), and select \(r\) independent rows of \(D\), forming an \(r\times n\) matrix \(A\). Let \(J_B\) be the complement of the indices of \(B\), so \(|J_B|=r\).

The subset \(B\) is a quotient basis exactly when the square column submatrix \(A_{J_B}\) is invertible. In that case the coordinate matrix is

\[
C_B=I_k,
\qquad
C_{J_B}=-A_{J_B}^{-1}A_B.
\]

Here the displayed row blocks refer respectively to selected and unselected source generators. All calculations use exact rational arithmetic.

It is essential to enumerate every eligible subset. For example, consider generators

\[
h:X\to X,
\qquad
g:X\otimes X\to X\otimes X,
\]

with the equation \(g=h\otimes\mathrm{id}_X\). Both generator classes give a basis of the one-dimensional count space. Choosing \(B=\{h\}\) succeeds. Choosing \(B=\{g\}\) fails because a one-vertex graph of type \(X\to X\) cannot use a primitive of type \(X\otimes X\to X\otimes X\). The proof guarantees a successful subset when the source is free, not that an arbitrary vector-space basis succeeds.

## 5. Enumerating all diagrams at a prescribed count vector

Fix an eligible subset \(B\). Give each target primitive exactly the ordered type of its selected source generator. For a source generator \(g_i:u_i\to v_i\), allocate exactly \(c_{ij}\) numbered vertices of each target label \(b_{g_{b_j}}\), with their specified ordered slots.

Define the finite port sets

\[
\begin{aligned}
P_i&=\{\text{boundary input ports}\}\sqcup
     \{\text{output slots of allocated vertices}\},\\
Q_i&=\{\text{boundary output ports}\}\sqcup
     \{\text{input slots of allocated vertices}\}.
\end{aligned}
\]

The wire sort of every port is prescribed. Enumerate every sort-preserving bijection

\[
\omega:P_i\longrightarrow Q_i.
\]

Each such bijection specifies all wires. Retain it exactly when the directed dependency graph on its allocated vertices is acyclic. This includes rejecting an edge from a vertex output to an input of the same vertex.

If producer and consumer counts differ for any sort, there is no such diagram. Otherwise, writing \(p_{i,s}\) for the number of producer ports of sort \(s\), there are

\[
\prod_{s\in S}p_{i,s}!
\]

matchings before the acyclicity check. Every permitted diagram with the required counts appears under some numbering of its vertices. Duplicate isomorphic diagrams may be retained; they do not affect finiteness or correctness.

Zero-port vertices require no special restriction. They are allocated even though they contribute no ports. If \(N_i=0\), this procedure enumerates precisely the sort-preserving bijections from the input boundary to the output boundary. There are no directed circles without vertices, because the requested diagrams are acyclic.

For each selected generator \(g_{b_j}\), restrict its image to the bare primitive \(b_{g_{b_j}}\), with boundary positions wired to the correspondingly ordered slots. Section 3 proves that this restriction is complete.

### Comparing diagrams

Graph isomorphism here is decidable by a finite enumeration: try all bijections between internal vertices that preserve labels, preserve each vertex's input and output slot indices, and fix the ordered boundary ports. Check whether the induced map preserves every wire. This also treats repeated scalar vertices correctly.

### Converting a graph to a term

The source-equality program takes terms, so construct a term for every retained graph as follows. Choose a topological order of its vertices. Maintain an ordered list of live producer ports, initially the input boundary ports. At a vertex:

1. locate the live producers wired to its input slots;
2. apply a structural permutation placing those producers first, in input-slot order;
3. apply the vertex generator tensored with identities on the remaining live wires;
4. replace the consumed producers in the list by that vertex's output ports.

The inputs are available because every predecessor vertex has already been processed. After the last vertex, permute the remaining live producers into boundary-output order. Empty input lists, empty output lists, and zero-port vertices obey the same construction. Substituting source generators for target primitives then gives a parallel source term.

## 6. The complete algorithm

1. Compute \(D\), its rank \(r\), and \(k=n-r\).
2. Enumerate every \(k\)-element subset \(B\subseteq G\).
3. Keep it only when it is a basis of the rational quotient and all computed coordinates \(c_{ij}\) are nonnegative integers.
4. Create the target signature with one primitive of the same ordered type as each selected source generator.
5. Fix the images of selected generators to their corresponding bare primitives. For every other generator, enumerate all diagrams at its own boundary with the prescribed count vector.
6. For each complete tuple of generator images \((D_1,\ldots,D_n)\), define \(F(g_i)=D_i\) and \(H(b_g)=g\).
7. Check each defining equation by target graph isomorphism:

   \[
   F(\ell_a)\cong F(r_a)
   \qquad(1\leq a\leq m).
   \]

   Reject the tuple if any check fails.
8. Use the supplied equality program to check

   \[
   H(D_i)=_{\mathcal C}g_i
   \qquad(1\leq i\leq n).
   \]

   The checks for selected generators are automatic and may be omitted.
9. If all checks pass, return the target signature, the diagrams \(D_i\), and the source terms \(H(b_g)=g\).
10. If every tuple for every subset fails, return **No**.

### Soundness

Step 7 makes \(F\) well-defined on the quotient by \(E\). The target is free, so the assignment defining \(H\) always extends to a strict symmetric monoidal functor.

For each target primitive,

\[
FH(b_g)=F(g)=b_g.
\]

Both functors preserve identities, structural symmetries, composition, and tensor. Hence \(FH\) is the identity on every target diagram.

Step 8 verifies \(HF(g_i)=g_i\) for every source generator. Structural induction on source terms then gives \(HF=\mathrm{id}_{\mathcal C}\). Therefore an accepted tuple provides the exact isomorphism requested.

In particular, no extra faithfulness test is missing: the two inverse equations already imply faithfulness and fullness.

### Completeness

If the source has the requested free realization, Lemma 3 produces a normalized isomorphism with target primitives indexed by a subset \(B\) of the source generators. Lemma 2 implies that their classes form a basis of \(V_{\mathcal C}\). The algorithm therefore enumerates this subset.

Section 4 proves that its coordinates are precisely the nonnegative integer counts of the normalized generator images. Section 5 consequently enumerates those images. Since they come from mutually inverse functors, they pass both Step 7 and Step 8. Every positive instance is accepted.

### Termination and recognition of failures

There are at most \(\binom nk\) candidate subsets. Each has finitely many diagrams for every generator, hence finitely many complete tuples. Each tuple requires finitely many graph-isomorphism checks and source-equality calls. The graph checks terminate, and the source-equality calls terminate by the input promise.

Thus every promised negative instance is rejected after a finite computation. The procedure is a decision algorithm, not merely a search for positive witnesses.

## 7. A uniform numerical bound on all forward images

The exact coordinates are enough for the algorithm. There is also a bound stated directly from the presentation's count matrix.

Set

\[
M=\max\bigl(\{1\}\cup\{|D_{ai}|:1\leq a\leq m,
                                      1\leq i\leq n\}\bigr).
\]

For every candidate quotient basis \(B\), the entries of

\[
-A_{J_B}^{-1}A_B
\]

are ratios of integer determinants. The denominator is the nonzero integer \(\det A_{J_B}\), with absolute value at least one. Every entry of a numerator matrix has absolute value at most \(M\). Expanding its \(r\times r\) determinant as a sum of \(r!\) signed products therefore gives

\[
|c_{ij}|\leq r!M^r.
\]

The selected-generator coordinates are zero or one and satisfy this bound as well. Consequently every retained candidate image satisfies

\[
\boxed{N_i\leq k\,r!M^r.}
\]

Use \(0!=1\) and \(M^0=1\). If \(k=0\), every image has zero vertices. If \(r=0\), all source generators are selected and their images have one vertex.

This bound is not needed as a stopping heuristic: it follows from the proof. Arity bounds are stronger than the preliminary bound in the request, because target primitive types are exactly those of selected source generators. Inverse translations have one source generator each.

### Finite reduction to source equality

All eligible subsets, all bounded graph assignments, and all Step 7 checks can be generated from the finite presentation without consulting the source-equality program. Let \(\mathcal A(P)\) be the resulting finite list of candidates that pass Step 7. Then

\[
\mathcal C\text{ has the requested free realization}
\iff
\bigvee_{(B,F,H)\in\mathcal A(P)}
\ \bigwedge_{i=1}^n
\bigl(HF(g_i)=_{\mathcal C}g_i\bigr).
\]

The disjunction is false if the list is empty. This explicitly identifies every remaining equality query and explains why the supplied decision program is sufficient to recognize all failures. No bound on that program's running time is assumed.

## 8. Separating cases and boundary cases

### 8.1 A fresh name for a composite passes

Start with a free signature \(B\), add a generator \(c:u\to v\), and impose \(c=t(B)\). The relation vector is

\[
e_c-\nu(t).
\]

The classes of the original generators form a quotient basis. The coordinates of \(c\) count exactly the primitive vertices in \(t\). The algorithm enumerates the assignment

\[
F(b)=b\quad(b\in B),\qquad F(c)=t(B),
\]

with \(H\) the inclusion of the original generators. The defining equation passes in the target, and the source round trip for \(c\) is exactly its defining equation. Thus the presentation is accepted.

For example, with unary generators \(a,b,c\) and \(c=b\circ a\), the matrix has row \((-1,-1,1)\). The basis \(\{a,b\}\) gives counts \((1,0)\), \((0,1)\), and \((1,1)\). The source equation selects the chain \(a\) followed by \(b\) as the image of \(c\).

### 8.2 The nonidentity unary idempotent fails

For \(e:X\to X\) with \(e\circ e=e\), the count row is \(2-1=1\). Hence \(k=0\), and the only target signature is empty. The only zero-vertex graph of type \(X\to X\) is \(\mathrm{id}_X\).

The relation itself passes under that assignment, but the inverse check asks

\[
e=_{\mathcal C}\mathrm{id}_X.
\]

This is false. Interpret \(X\) as \(\{0,1\}\) and \(e\) as the constant function with value zero. This interpretation satisfies \(e^2=e\) and distinguishes \(e\) from identity. The source-equality program must therefore reject that equality, and the algorithm returns **No**.

This example also shows why the rational count test alone is not sufficient.

### 8.3 Independent steps in opposite execution orders pass

For \(p:A\to B\) and \(q:C\to D\), the terms

\[
(\mathrm{id}_B\otimes q)\circ
(p\otimes\mathrm{id}_C)
\quad\text{and}\quad
(p\otimes\mathrm{id}_D)\circ
(\mathrm{id}_A\otimes q)
\]

give the same graph: a \(p\)-vertex and a \(q\)-vertex on independent wires. Their count difference is zero, and their translated graphs are isomorphic. The algorithm accepts the free presentation whether or not this redundant instance of interchange is listed among the equations.

### 8.4 Commuting unary generators fail, while commuting scalars pass

Take two unary generators \(a,b:X\to X\) and the equation \(b\circ a=a\circ b\). The count row is zero, so \(k=2\) and both supplied generators must be selected. Their images are their bare target primitives. The two translated sides are differently labelled directed chains and are not isomorphic. Step 7 rejects.

For two zero-port generators \(s,t:I\to I\), the same written commutation equation has a different outcome. Both sides give a graph with one \(s\)-vertex and one \(t\)-vertex and no wires, so Step 7 accepts. The scalar commutation is already a consequence of the symmetric monoidal structure; the algorithm adds no rewrite rule to obtain it.

### 8.5 Empty signatures and equations between structural permutations

When \(k=0\), the empty subset is the unique candidate. All source generator images are structural permutations, and Step 8 checks whether the generators equal those permutations in the source.

When the source itself has no generators, there are no inverse checks. Its listed equations must already be equalities of structural graphs. For example, an equation identifying the swap on \(X\otimes X\) with the identity is rejected in Step 7, despite its zero count vector.

Thus rationalization cannot conceal a collapse of structural permutations from the final verification.

## 9. The role of the equality-decider promise

The algorithm uses the supplied program only for the explicit finite family of parallel equalities in Step 8. It does not need to decide whether a presented monoid is commutative or free, solve equations with unknown diagrams, recognize atoms by an unbounded search, or verify that the supplied program is total. Totality and correctness are precisely the input promise.

For the unary specialization, Otto's 1986 paper states that recognizing whether a finitely presented monoid is free reduces to a restricted uniform word problem [2]. That published result is consistent with the distinction required here: a supplied uniform equality procedure is stronger input than the assertion that each individual presentation has some decidable word problem. The proof in this document handles the full typed, arbitrary-arity symmetric monoidal problem directly and does not depend on a monoid recognition theorem.

## 10. Resolution of the requested issues

| Issue in Q29 | Resolution |
|---|---|
| Decide existence rather than merely search for positive examples | Finite search with a terminating rejection branch, Sections 4–6 |
| Bound target primitive signatures | Exactly \(k=n-\operatorname{rank}D\) primitives, selected from the source signature |
| Bound their ordered arities | Each target primitive has exactly the type of its selected source generator |
| Bound all source-generator image sizes | Exact coordinates \(c_{ij}\); also \(N_i\leq k\,r!M^r\) |
| Bound inverse translations | Every target primitive maps to one selected source generator |
| Respect every source equation | Explicit finite target graph-isomorphism checks |
| Prove both composites are identities at all boundaries | Generator checks and preservation of the structural operations |
| Accept redundant composite names | Section 8.1 |
| Reject the nonidentity unary idempotent | Section 8.2 |
| Preserve interchange and scalar behavior | Sections 8.3–8.4 |
| Handle zero-port generators, empty signatures, and symmetry collapse | Sections 3, 5, and 8.5 |
| Preserve the promised equality decidability | The algorithm calls the supplied total program; no undecidability reduction is needed |

All mathematical issues posed in Q29 are resolved by the theorem and algorithm above.

## References

[1] Peter Selinger, *A survey of graphical languages for monoidal categories*, Theorem 3.12 and Section 3.5; arXiv:0908.3347. Published in *New Structures for Physics*, Lecture Notes in Physics 813 (2011), pp. 289–355. [arXiv record](https://arxiv.org/abs/0908.3347) · [full text](https://arxiv.org/html/0908.3347v1).

[2] F. Otto, *On deciding whether a monoid is a free monoid or is a group*, **Acta Informatica 23** (1986), 99–110. [DOI: 10.1007/BF00268077](https://link.springer.com/article/10.1007/BF00268077). The publisher's abstract states the reduction to a restricted uniform word problem; the full SMC argument above is self-contained.
