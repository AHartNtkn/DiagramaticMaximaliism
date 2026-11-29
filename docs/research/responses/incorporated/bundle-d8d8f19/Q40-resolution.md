# Q40 — Finite jointly faithful graphical quotients are undecidable

## Status and theorem

**Q40-request-01 is resolved negatively.** No algorithm decides the requested existence problem on all inputs satisfying the supplied equality-program promise.

The obstruction persists under the following simultaneous restrictions:

- There is one wire sort.
- There are exactly twenty-two unary process generators and twenty-two equations between unary words.
- The input includes an equality algorithm obtained uniformly from a finite terminating confluent string-rewriting system.
- Every positive instance has a jointly faithful family of **ten** onto acyclic views, each with exactly two unary target boxes.
- Every negative instance has **no** jointly faithful family from the four permitted media, even if infinitely many views were allowed.

For the ten views, both target boxes have named source preimages. Identities and symmetries have their built-in source preimages. The construction therefore establishes the actual existence endpoint, with arbitrary graphical vocabularies and all four media available. It does not merely establish undecidability of checking a supplied family.

The proof reduces the code problem in the product of two binary free monoids to Q40. The source equality algorithm is independent of whether the code problem has a positive or negative answer.

## 1. The external undecidability theorem

Write \(W=\{0,1\}^*\). Given thirteen distinct pairs

\[
K=\{(u_i,v_i):1\le i\le13\}\subseteq W\times W,
\]

let \(X=\{x_1,\ldots,x_{13}\}\) and extend

\[
h(x_i)=(u_i,v_i)
\]

to a monoid homomorphism

\[
h:X^*\longrightarrow W\times W.
\tag{1.1}
\]

It is undecidable whether \(h\) is injective. This is Cassaigne–Nicolas, Corollary 7.19, with \(k=13\); their §1.4.2 also gives the morphism-injectivity formulation [1].

Their definition of a code compares nonempty words in the generators. For maps to \(W\times W\), injectivity on nonempty words is equivalent to injectivity on all words. If a nonempty word \(U\) had image \((\epsilon,\epsilon)\), then \(U\) and \(UU\) would be distinct nonempty words with the same image. Thus passing from semigroups to monoids does not change this decision problem.

Either coordinate of a pair may be empty. The construction below permits this. Injectivity of \(h\) implies only the fact that is actually needed: no generator maps to \((\epsilon,\epsilon)\).

## 2. Construct a finitely presented source monoid

Use disjoint alphabets

\[
A=\{a_0,a_1\},\qquad B=\{b_0,b_1\},
\]

and read \(u_i\) over \(A\) and \(v_i\) over \(B\). Introduce distinct new symbols \(d,e,t\), and set

\[
L=A\cup\{d\},\qquad R=B\cup\{e\}.
\]

Define word homomorphisms

\[
\ell_A(a_j)=da_j,\qquad \ell_B(b_j)=eb_j,
\]

and put

\[
H_i=\ell_A(u_i)\ell_B(v_i).
\tag{2.1}
\]

Define

\[
M_h=
\left\langle L\sqcup R\sqcup X\sqcup\{t\}\ \middle|\
rz=zr\ (z\in L,r\in R),\quad
tx_i=H_i t\ (1\le i\le13)
\right\rangle.
\tag{2.2}
\]

The presentation has twenty generators. Its equations are the nine cross-commutations and the thirteen displayed transport equations.

### 2.1 A uniform terminating equality algorithm

Orient the equations as

\[
rz\longrightarrow zr\qquad(z\in L,r\in R),
\tag{2.3}
\]

\[
tx_i\longrightarrow H_i t.
\tag{2.4}
\]

For a word \(w\), let \(n_X(w)\) be its number of \(X\)-letters. Let \(\operatorname{inv}(w)\) count pairs of positions \(j<k\) such that the letter at \(j\) belongs to \(R\) and the letter at \(k\) belongs to \(L\). Positions occupied by other letters contribute no pairs.

Every rewrite strictly decreases

\[
\bigl(n_X(w),\operatorname{inv}(w)\bigr)
\]

in lexicographic order on \(\mathbb N^2\). Rule (2.4) decreases the first coordinate by one. Rule (2.3) preserves the first coordinate and decreases the second by one. The system therefore terminates, including when some \(H_i\) is empty.

Distinct left sides cannot overlap. Two patterns of type \(RL\) cannot overlap because \(L\cap R=\varnothing\); two patterns of type \(tX\) cannot overlap because \(t\notin X\); and the two types use disjoint alphabets. Rewrites at disjoint positions commute. Thus every pair of one-step reductions has a common descendant. Termination and induction on the rewrite relation give confluence: all reduction sequences from a word end at the same irreducible word.

The equality program repeatedly applies either rule until none applies, then compares the resulting words. This is an effective program for every input \(K\), with no test of injectivity and no unproved termination promise.

An irreducible word has two properties:

1. Each maximal consecutive word over \(L\sqcup R\) belongs to \(L^*R^*\).
2. No \(t\) is immediately followed by an \(X\)-letter.

In particular, distinct words in \(X^*\) are distinct elements of \(M_h\).

## 3. Negative code instances cannot be separated by free monoids

Suppose \(U,V\in X^*\) are distinct and \(h(U)=h(V)\). Repeated use of the transport equations gives

\[
tU=H(U)t,\qquad tV=H(V)t,
\tag{3.1}
\]

where \(H:X^*\to(L\sqcup R)^*\) is the word homomorphism defined by \(H(x_i)=H_i\). For \(U=x_{i_1}\cdots x_{i_n}\), normalization by the cross-commutations gives exactly

\[
\operatorname{NF}(H(U))=
\ell_A(u_{i_1}\cdots u_{i_n})
\ell_B(v_{i_1}\cdots v_{i_n}).
\tag{3.2}
\]

Consequently,

\[
U\ne V\quad\text{but}\quad tU=tV
\qquad\text{in }M_h.
\tag{3.3}
\]

For every homomorphism \(F:M_h\to C^*\), cancellation of the common prefix \(F(t)\) gives

\[
F(U)=F(V).
\tag{3.4}
\]

Cancellation is valid also when \(F(t)=\epsilon\). Thus the same unequal pair is identified by **every** map to every free monoid. No family of such maps can be jointly injective.

The positive direction requires more work. Two coordinate readings alone can confuse where consecutive source words were separated. Two additional readings recover those positions.

## 4. Four explicit free-monoid readings

In this section assume that \(h\) is injective.

The first reading has target alphabet \(\{a_0,a_1,T,U\}\), and the second has target alphabet \(\{b_0,b_1,T,V\}\). The symbols in different target alphabets are local to their respective targets. Define

\[
\rho_A(a_j)=Ua_jT,\qquad
\rho_B(b_j)=Vb_jT.
\tag{4.1}
\]

The other two targets each have alphabet \(\{P,Q\}\). Define all four homomorphisms on the source generators by this table:

| Source generator | \(Q_A\) | \(Q_B\) | \(\Theta_0\) | \(\Theta_1\) |
|---|---|---|---|---|
| \(a_j\) | \(a_j\) | \(\epsilon\) | \(PQ\) | \((PQ)^2\) |
| \(d\) | \(TU\) | \(\epsilon\) | \((PQ)^2\) | \((PQ)^4\) |
| \(b_j\) | \(\epsilon\) | \(b_j\) | \(PQ\) | \(PQ\) |
| \(e\) | \(\epsilon\) | \(TV\) | \((PQ)^2\) | \((PQ)^2\) |
| \(t\) | \(T\) | \(T\) | \(P\) | \(P\) |
| \(x_i\) | \(\rho_A(u_i)\) | \(\rho_B(v_i)\) | \((QP)^{3(|u_i|+|v_i|)}\) | \((QP)^{6|u_i|+3|v_i|}\) |

These assignments are computable for every input, including a negative input. Injectivity is used to prove joint faithfulness, not to define the maps.

### 4.1 Every defining equation is preserved

For \(Q_A\), every \(R\)-letter maps to \(\epsilon\), so the cross-commutations hold. Moreover, for every \(w\in A^*\),

\[
T\rho_A(w)=Q_A(\ell_A(w))T.
\tag{4.2}
\]

This proves preservation of every transport equation. The proof for \(Q_B\) is the same with \(A,d,U\) replaced by \(B,e,V\).

For \(\Theta_0,\Theta_1\), every base letter maps to a power of \(PQ\), so the cross-commutations hold. The identity

\[
P(QP)^n=(PQ)^nP\qquad(n\ge0)
\tag{4.3}
\]

proves the transport equations. In \(\Theta_0\), the exponent contributed by \(H_i\) is \(3|u_i|+3|v_i|\). In \(\Theta_1\), it is \(6|u_i|+3|v_i|\), exactly as in the table.

### 4.2 A uniquely decodable three-symbol calculus

Consider the auxiliary monoid

\[
D=\langle p,q,\tau\mid \tau q=p\tau\rangle.
\tag{4.4}
\]

The map

\[
p\mapsto PQ,\qquad q\mapsto QP,\qquad \tau\mapsto P
\tag{4.5}
\]

embeds \(D\) into \(\{P,Q\}^*\).

To prove this, orient \(\tau q\to p\tau\). The number of \(q\)'s decreases, and the left side has no overlap with itself. Therefore irreducible words, precisely the words without \(\tau q\), are unique.

Recover such an irreducible word from its image as follows:

- If the remaining image begins with \(Q\), its first two letters are \(QP\), and the next source symbol is \(q\).
- If it begins with \(PQ\), the next source symbol is \(p\). The alternative beginning \(\tau q\) is excluded by irreducibility.
- Otherwise it begins with \(P\), followed by \(P\) or by the end of the word, and the next source symbol is \(\tau\).

Remove the decoded prefix and repeat. This proves injectivity without cancelling or altering any source context.

### 4.3 The synchronization readings determine the source word boundaries

Decompose an irreducible source word into maximal nonempty words of these three types:

- A **base block** is a consecutive word over \(L\sqcup R\), necessarily in \(L^*R^*\).
- An **\(X\)-block** is a consecutive word over \(X\).
- A **\(t\)-run** is a positive power of \(t\).

Adjacent blocks have different types. A \(t\)-run is never followed by an \(X\)-block, by source irreducibility.

Each synchronization map sends a base block to a positive power of \(p\), an \(X\)-block to a positive power of \(q\), and a \(t\)-run to the same power of \(\tau\), using (4.5). Base-block exponents are positive by the table. The exponent of every \(x_i\) is positive because injectivity of \(h\) excludes \(u_i=v_i=\epsilon\).

The resulting word in \(p,q,\tau\) has no \(\tau q\). Therefore it is already irreducible in \(D\). By §4.2, equality of synchronization images determines the sequence of block types, the lengths of the \(t\)-runs, and the exponent of each other block.

Let \(Z\) be a base block or an \(X\)-block, and let \(a(Z),b(Z)\) be its exponents under \(\Theta_0,\Theta_1\). Directly from the table,

\[
a(Z)=|Q_A(Z)|+|Q_B(Z)|,
\qquad
b(Z)=2|Q_A(Z)|+|Q_B(Z)|.
\tag{4.6}
\]

For \(X\)-blocks, this uses \(|\rho_A(u)|=3|u|\) and \(|\rho_B(v)|=3|v|\). Hence

\[
|Q_A(Z)|=b(Z)-a(Z),\qquad
|Q_B(Z)|=2a(Z)-b(Z).
\tag{4.7}
\]

The two synchronization readings thus give the exact length of every block in each of the first two readings. Either length may be zero.

### 4.4 Joint injectivity

Suppose irreducible words \(w,w'\) agree under all four maps. Their synchronization images give the same ordered block types and the same reading lengths for corresponding blocks, by §4.3.

Cut the equal raw words \(Q_A(w)=Q_A(w')\) at these prescribed lengths. Do the same for \(Q_B(w)=Q_B(w')\). A length-zero segment is permitted. This gives equality of both readings separately for every pair of corresponding blocks. No decoding across a block boundary is used.

For a base block, the \(Q_A\) reading determines its \(L\)-word: \(d\mapsto TU\) and \(a_j\mapsto a_j\) form a uniquely decodable code, since \(T,U\) are distinct from the \(a_j\). The \(Q_B\) reading similarly determines the \(R\)-word. Since the block is in \(L^*R^*\), it is completely recovered.

For an \(X\)-block, each code \(a_j\mapsto Ua_jT\) and \(b_j\mapsto Vb_jT\) is injective. Equality of both readings therefore gives equality of its two \(h\)-coordinates. Injectivity of \(h\) recovers the \(X\)-word itself.

The \(t\)-runs were already recovered. Thus \(w=w'\).

We have proved

\[
h\text{ injective}
\quad\Longrightarrow\quad
(Q_A,Q_B,\Theta_0,\Theta_1)
\text{ jointly injective on }M_h.
\tag{4.8}
\]

Together with §3, this gives an exact dichotomy: in the positive case four specified free-monoid maps separate all elements; in the negative case every free-monoid map identifies one fixed unequal pair.

## 5. Turn the four readings into ten onto readings

The four maps need not individually be onto. The following finite construction supplies surjectivity without sacrificing the joint distinction of elements.

### 5.1 Adjoin two free source letters

Set

\[
N_h=M_h*\{c_0,c_1\}^*.
\tag{5.1}
\]

Equivalently, add two new generators \(c_0,c_1\) to presentation (2.2), with no additional equations. This gives exactly twenty-two generators and twenty-two equations. The rewriting rules (2.3)–(2.4) remain terminating and confluent. No rewrite crosses a \(c_0\) or \(c_1\).

Extend each reading \(F_j:M_h\to C_j^*\) to

\[
\widehat F_j:N_h\to(C_j\sqcup\{c_0,c_1\})^*
\]

by fixing the two new letters.

If the four \(F_j\) are jointly injective, so are the extensions. To see this, every element of \(N_h\) has the unique description

\[
m_0c_{i_1}m_1\cdots c_{i_n}m_n,
\qquad m_j\in M_h,\quad i_j\in\{0,1\}.
\tag{5.2}
\]

Identity values of \(m_j\) are allowed. Each extended reading displays the same exact sequence of new letters. The substrings before, between, and after them are the readings of the corresponding \(m_j\). Equality in every extended reading recovers each \(m_j\) by the joint injectivity already proved.

### 5.2 Explicit binary coordinate codes

For each extended reading alphabet, assign distinct binary vectors as follows:

| Extended \(Q_A\) alphabet | Vector |
|---|---|
| \(c_0\) | 000 |
| \(c_1\) | 111 |
| \(a_0\) | 001 |
| \(a_1\) | 010 |
| \(T\) | 011 |
| \(U\) | 100 |

For the extended \(Q_B\) alphabet, use the same table with \(a_0,a_1,U\) replaced by \(b_0,b_1,V\).

For each extended synchronization alphabet, use:

| Extended synchronization alphabet | Vector |
|---|---|
| \(c_0\) | 00 |
| \(c_1\) | 11 |
| \(P\) | 01 |
| \(Q\) | 10 |

Each vector position defines a homomorphism from that free monoid to \(\{0,1\}^*\): replace each letter by the single bit at that position. This is a coordinate construction; the vector is not concatenated into one target word.

The tuple of coordinate homomorphisms is injective. Every coordinate preserves word length, and the bit tuple at each position recovers the original letter by the displayed table.

Compose these coordinate homomorphisms with the extended readings. The result consists of

\[
3+3+2+2=10
\tag{5.3}
\]

homomorphisms

\[
F_1,\ldots,F_{10}:N_h\to\{0,1\}^*.
\tag{5.4}
\]

Each is onto, because in every one of them

\[
F_j(c_0)=0,\qquad F_j(c_1)=1.
\tag{5.5}
\]

The family is jointly injective whenever \(h\) is injective. Its signatures, translations, and primitive preimages are all explicitly computable from the code input.

If \(h\) is not injective, the unequal pair \(U,V\) from §3 remains unequal in \(N_h\), while \(tU=tV\) remains true. Every free-monoid map from \(N_h\) still identifies \(U,V\). The additional letters cannot repair the obstruction.

We have therefore proved

\[
\boxed{
h\text{ injective}
\iff
N_h\text{ has a finite jointly injective family of onto free-monoid maps}.
}
\tag{5.6}
\]

The positive family has ten members with binary targets. The negative statement quantifies over all target alphabets and all families.

## 6. Construct the promised process theory

Take one wire sort \(\mathsf w\). For each generator of \(N_h\), introduce a process \(\mathsf w\to\mathsf w\). Impose exactly the unary equations in (2.2); \(c_0,c_1\) remain free.

Let \(C_h\) be the resulting strict symmetric monoidal category. A unary word \(g_1\cdots g_k\) means traversal through \(g_1\), then \(g_2\), and so on. This convention fixes the relation between word concatenation and categorical composition.

### 6.1 All boundaries and equality

There are no arrows \(\mathsf w^n\to\mathsf w^m\) when \(n\ne m\). At equal boundaries, every arrow is determined by

\[
(\sigma; m_1,\ldots,m_n),
\qquad \sigma\in\mathfrak S_n,\quad m_i\in N_h,
\tag{6.1}
\]

where \(\sigma(i)\) is the output reached from input \(i\), and \(m_i\) is the word read along that directed path.

To verify exactness of (6.1), start with the free unary wiring calculus. Each diagram is a boundary permutation together with one generator word on each input-to-output path. Every defining equation changes the word on one path and leaves the permutation and all other path words unchanged. Conversely, applying monoid equations on individual paths implements every such pathwise equality. Thus two source arrows are equal exactly when their permutations and their \(N_h\)-labels agree.

The supplied equality program evaluates these data, applies the finite normalizer to each path word, and compares. This constructs a total source equality program uniformly from the input pairs. It does not query the code problem.

At the empty boundary, \(C_h(I,I)\) has only \(1_I\).

### 6.2 Exclude the other three media by surjectivity

An onto view must supply a source preimage for every arrow at its own boundary. The following structural target arrows have no source preimages:

| Permitted medium | Native target arrow | Why no source preimage exists |
|---|---|---|
| Free symmetric compact closed wiring | A cup \(I\to\mathsf w\otimes\mathsf w\) | The source preserves wire count. With one sort, every chosen duality involution is self-dual. |
| Cartesian tuples of terms | Deletion \(\mathsf w\to I\) | The source preserves wire count. |
| Typed hypergraphs | The canonical unit \(I\to\mathsf w\) | The source preserves wire count. Scalar relations on detached vertices do not remove this arrow. |

Therefore no view of any of these three kinds can be onto, regardless of its box signature or scalar presentation.

### 6.3 Every onto acyclic target has only unary boxes

Take an arbitrary onto acyclic view. Each bare target box must have a source preimage. Its input and output arities must therefore be equal.

A zero-input, zero-output target box is impossible: its only possible source preimage is \(1_I\), which a functor sends to the empty scalar diagram, not to a labelled box.

Every remaining box is balanced and has at least one input. Consider the image of a unary source generator. Topologically order its boxes. Before the first box there is one live wire. Each balanced box preserves the number of live wires. A box with two or more inputs can therefore never be used in such a diagram. Hence every image of a unary source generator uses only unary boxes.

Composition and tensor of these images cannot introduce a target box of larger arity. Surjectivity consequently excludes every such box from the target signature.

Thus every permissible onto view for \(C_h\), after the exclusions above, is an acyclic unary view. Its restriction to the one-wire endomorphisms is an onto homomorphism

\[
N_h\to B^*
\]

for some finite target alphabet \(B\).

### 6.4 The ten positive views are onto at every boundary

Use one acyclic target with two unary box labels \(0,1\) for each map (5.4). Map each source generator to its corresponding binary word of unary boxes. Fix the sort, identities, and symmetries.

The source equations hold because the underlying monoid homomorphisms preserve them. Each target primitive has the source preimage \(c_0\) or \(c_1\), by (5.5). Replacing all target boxes by these preimages and retaining the same permutations gives a source preimage for every target diagram at every boundary. Structural identities and symmetries are their own preimages.

Suppose two parallel source arrows agree in all ten targets. Each target preserves the boundary permutation, so the source permutations agree. At each input path, all ten word readings agree. Their joint injectivity gives equality of the source path labels. Equation (6.1) then gives equality of the source arrows.

This proves joint faithfulness on every hom-set, including the empty boundary.

## 7. The reduction and its consequences

The construction is effective and supplies all promised input data:

\[
K\longmapsto (\text{finite presentation of }C_h,
\text{total equality program for }C_h).
\]

Its correctness is

\[
\boxed{
K\text{ is a code}
\iff
C_h\text{ admits the finite jointly faithful family required by Q40}.
}
\tag{7.1}
\]

If \(K\) is a code, §5 constructs ten onto views and §6 proves their joint faithfulness on every boundary. If \(K\) is not a code, §3 gives a single unequal pair identified by every free-monoid map; §6 proves that every permissible onto graphical view has precisely that unary form. Thus no alternative vocabulary, additional view, different scalar presentation, or choice among the four media changes the negative answer.

A decision algorithm for Q40 would therefore decide the undecidable problem in §1. This proves the theorem.

### 7.1 A bound on the number of views does not remove this obstruction

The reduction does not use an unbounded number of successful views. It already separates instances with ten explicit binary unary views from instances with no jointly faithful family of any cardinality. Consequently the decision problem remains undecidable even with the added promise:

> Either ten onto binary unary acyclic views suffice, or no family from the full menu suffices.

This directly meets the finite-family requirement. No inference from separate pairwise witnesses to a finite family is made.

### 7.2 Positive instances cannot all be semidecided

Noninjectivity of \(h\) is semidecidable: enumerate distinct \(X\)-words and compare their two explicitly computed images. If injectivity were also semidecidable, dovetailing the two searches would decide it, contradicting §1.

Therefore no procedure can halt affirmatively on every positive promised Q40 input while never affirming a negative promised input. Such a procedure, applied to the uniform inputs \(C_h\), would semidecide injectivity of \(h\).

In particular, enumeration of signatures, translations, and preimages cannot be supplemented by a general terminating positive certificate check that is complete for all successful inputs.

## 8. The controls in the request

### 8.1 Two commuting unary steps

For

\[
M=\langle a,b\mid ab=ba\rangle\cong\mathbb N^2,
\]

use two unary views into \(\{x\}^*\):

\[
a\mapsto x,\ b\mapsto\epsilon,
\qquad
a\mapsto\epsilon,\ b\mapsto x.
\]

Both are onto. Their pair recovers each path's two nonnegative counts and preserves the boundary permutation. This gives the stated positive control.

No single view is an isomorphism. The nonacyclic media are excluded by wire count. An onto acyclic target is unary, by §6.3. An isomorphism would identify \(\mathbb N^2\) with a free monoid. A free monoid \(B^*\) is commutative only when \(|B|\le1\), while \(\mathbb N^2\) has two distinct indecomposable nonidentity elements, \((1,0)\) and \((0,1)\). Neither the trivial monoid nor \(\mathbb N\) has that property.

### 8.2 A nontrivial unary involution

For

\[
M=\langle a\mid a^2=1\rangle,
\]

every free-monoid image satisfies \(F(a)^2=\epsilon\). Word length gives \(2|F(a)|=0\), hence \(F(a)=\epsilon\). Since \(a\ne1\) in the source, no family is faithful. Wire count again excludes the other media. Source equality is decided by the parity of each path word.

### 8.3 Partially commuting unary steps

Let \(M(\Sigma,I)\) have generators \(\Sigma\), with \(ab=ba\) exactly for the independent pairs \((a,b)\in I\). Use the erasing projection to each singleton alphabet and to each two-letter alphabet \(\{a,b\}\) with distinct dependent letters. Each target is a free monoid, and each projection is onto.

To prove joint injectivity, index the letters of a word by \((a,j)\), where \(j\) is the index among letters labelled \(a\). Singleton projections determine the number of such indices. A dependent-pair projection determines the relative order of every index labelled \(a\) and every index labelled \(b\). Same-letter indices have their fixed increasing order. Take the transitive closure of these orders to obtain the word's dependence partial order.

Equal projections give the same labelled partial order. Two linear orders extending one finite partial order are related by adjacent exchanges of incomparable indices: move the first index of one order leftward through preceding incomparable indices in the other, then induct on the remaining indices. In this dependence order, incomparable indices have independent labels. Thus these exchanges are precisely the permitted commutations. The projections are jointly injective.

The three controls are therefore consistent with the undecidability theorem. They provide decidable or explicit families within the unrestricted problem.

## 9. Executable verification

The accompanying `Q40-verifier.py` implements the constructed presentations, a total normalizer, the four readings, the ten onto binary readings, and equality of the associated unary symmetric monoidal terms. Its checks cover preservation of every defining equation, the primitive preimages, positive examples including an erased coordinate, the synchronization decoder, a counterexample to using only the two first readings, and negative cancellation witnesses. The program uses zero-based names `x0`, `x1`, … for the letters written \(x_1,x_2,\ldots\) above, and names `r,s` for \(c_0,c_1\).

Run with Python 3.10 or later; only the standard library is required:

```sh
python3 Q40-verifier.py
```

The verified run returned:

```text
PASS: 85 source relations in 8 constructions; all ten translations respect them.
PASS: all ten views are onto: r maps to 0 and s maps to 1.
PASS: 6676 words of length <= 3 in 5 code cases; 5674 distinct normal forms; exact reconstruction.
PASS: 1250 seeded longer-word cases; reconstruction and independent rewrite orders agree.
PASS: 3 explicit noncancellation witnesses; ten readings identify each unequal pair.
PASS: the two-reading collision is separated by the shape readings.
PASS: 9 SMC equality, permutation, boundary, and typing checks.
These finite checks supplement the proof; they do not decide code injectivity.
```

For example, this command compares the two equal transported words in a negative instance:

```sh
python3 Q40-verifier.py --pairs '[["0","1"],["00","11"]]' --left 't x0 x0' --right 't x1'
```

Removing the initial `t` from both queried words makes source equality false. Their ten binary readings remain equal, as §3 requires.

The unbounded claims are proved in §§2–7. Finite executions verify the implementation and selected instances; they are not used to decide arbitrary input codes.

## Reference

1. Julien Cassaigne and François Nicolas, **On the decidability of semigroup freeness**, *RAIRO — Theoretical Informatics and Applications* **46** (2012), 355–399. DOI: [10.1051/ita/2012010](https://doi.org/10.1051/ita/2012010). [Publisher-hosted full text](https://www.numdam.org/article/ITA_2012__46_3_355_0.pdf). Definition 1.7 and §1.4.2 specify the code/injectivity problem; Theorem 7.18 and Corollary 7.19 establish the undecidability used here.

The cited theorem supplies only the undecidable input problem. The promise-preserving presentation, four-reading embedding, ten onto quotients, and exclusion of the other graphical media are proved in this document.
