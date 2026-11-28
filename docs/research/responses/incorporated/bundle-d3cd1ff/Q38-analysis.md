# Q38 — Decidability and effective recovery of the junction language

## Status

**Q38 is decidable under the promised source equality algorithm.** There is a terminating algorithm that decides whether the presented strict symmetric monoidal category is isomorphic, fixing wire sorts, to one of the allowed hypergraph categories. On success it returns a finite typed box signature, a finite scalar presentation, diagrams for every source generator, and source terms for every target box and every canonical Frobenius generator. These translations induce inverse symmetric monoidal functors.

The first part of the proof is the following reduction.

> **Finite candidate theorem.** From the finite symmetric monoidal presentation alone, one can compute a finite list of explicitly presented allowed targets and explicit symmetric monoidal functors from the source to those targets. The source satisfies Q38 if and only if at least one functor in this list is an isomorphism. For each fixed assignment of stripped generator graphs, at most one scalar completion need be retained: all successful scalar completions differ by a target automorphism.

Sections 2–7 prove this reduction. Section 8 proves that full generation by finitely many explicit diagrams is decidable for every allowed scalar monoid, including infinite and noncancellative monoids. Its main ingredients are a Petri-net test for connected generation without closing vertices, and an effective scalar-cone computation for the unit group. The supplied source equality algorithm then decides each surjective candidate by finite inverse checks. Section 12 assembles the complete recognition algorithm and proves termination.

Section 9 gives a negative instance with a total equality algorithm, rejected by the cone test despite having every stripped diagram available. Section 10 proves that membership of one specified diagram in an arbitrary generated subcategory is undecidable; this differs from full generation and does not contradict the recognition theorem. The strict scalar convention is also decidable, as a separate restriction of the algorithm.

## 1. Definitions and algorithmic background

Let \(P\) be the source presentation, let \(C_P\) be its strict symmetric monoidal category, and let \(G=\{g_1,\ldots,g_m\}\) be its process generators. Its words of wire sorts belong to \(S^*\).

For a term \(w\), write \(c(w)\in\mathbb N^G\) for its generator-count vector. Identities and permutations contribute zero; tensor and composition add vectors. Write

\[
\Delta(w)=\#_S\operatorname{cod}(w)-\#_S\operatorname{dom}(w)\in\mathbb Z^S.
\]

For a finite typed hyperedge signature \(B\) and an additive congruence \(R\) on \(\mathbb N^S\), denote the allowed target by \(H_{B,R}\). Put

\[
M_R=\mathbb N^S/R.
\]

The element \(d_s\in M_R\) denotes one detached vertex of sort \(s\). A diagram has a unique pair of data: its hypergraph after deleting detached vertices, up to the required isomorphism, and its detached-vertex vector modulo \(R\). A labelled hyperedge with no ports remains in the first datum.

The constructed translations preserve tensor words strictly. Allowing strong symmetric monoidal functors in the endpoint does not change existence: since the object words form the free monoid on \(S\), the iterated tensor comparison maps give coherent isomorphisms \(\kappa_w:w\to F(w)\), with \(\kappa_s\) the identity on each generating sort. Conjugating arrow images by \(F'(f)=\kappa_{\operatorname{cod}f}^{-1}F(f)\kappa_{\operatorname{dom}f}\) makes the functor strict and identity on object words. Full faithfulness is preserved, so an isomorphism or equivalence fixing the sorts gives the strict isomorphism tested below.

The finite candidate reduction uses the following external algorithmic fact:

> Given a finite presentation of a commutative monoid, equality of exponent vectors has an effectively computable Presburger definition.

This is Taiclin's theorem, stated explicitly as Theorem 6 in Bojańczyk–Hoffman [2]. Consequently, first-order statements about such a monoid, with elements quantified through exponent vectors, are decidable whenever the displayed expressions use only fixed integer coefficients. This includes cancellativity, invertibility of a specified element, and the finite product test in Section 5. It does not authorize multiplication of two quantified integers.

The usual special commutative Frobenius presentation of hypergraph diagrams is the presentation used in the request; [1] supplies the surrounding hypergraph-category framework. The generation algorithm also uses decidability of ordinary Petri-net reachability [4] and effective Parikh's theorem [6]. The separate membership result uses undecidability of two-counter-machine halting [5, Theorem 6].

## 2. The universal additive monoid

Define

\[
A(P)=\mathbb N^G/\langle c(\ell)=c(r):\ell=r\text{ is a defining equation of }P\rangle.
\tag{2.1}
\]

This is intrinsic to the presented symmetric monoidal category. More explicitly, it is universal among assignments of elements of a commutative monoid to arrows that send identities and symmetries to zero and send both composition and tensor to addition. The presentation in (2.1) has this universal property because those operations build every source term.

Boundary flow induces a known homomorphism

\[
\Delta:A(P)\longrightarrow\mathbb Z^S.
\tag{2.2}
\]

### 2.1. Its value on every allowed target

For every \(H_{B,R}\),

\[
A(H_{B,R})\cong\mathbb Z^S\times\mathbb N^B,
\tag{2.3}
\]

where the first coordinate is boundary flow and the second is the vector of labelled-edge counts.

To prove this, first use the canonical Frobenius generators. For each sort, the unit, counit, and special equations imply

\[
[\mu]+[\eta]=0,\qquad
[\delta]+[\epsilon]=0,\qquad
[\mu]+[\delta]=0.
\]

Thus \([\eta]\) is a unit of the additive monoid and

\[
[\delta]=[\eta],\qquad [\mu]=[\epsilon]=-[\eta].
\tag{2.4}
\]

The remaining Frobenius equations give no additional additive relations. The detached vertex \(\epsilon\eta\) has grade zero, so every equation in \(R\) gives \(0=0\). Every process label contributes one independent nonnegative generator. Replacing its grade by its grade minus its boundary flow gives the product coordinates in (2.3).

In particular, no scalar relation can absorb a labelled zero-port hyperedge into the dimension coordinates.

### 2.2. Effective recognition of (2.3), with the specified boundary map

The following is a finite algorithm.

1. Compute a Presburger equality formula for \(A(P)\). Test cancellativity by
   \[
   \forall x,y,z\quad x+z=y+z\Longrightarrow x=y.
   \]
   Reject if it fails.
2. Compute its group completion \(K\) by Smith normal form on the count-difference matrix. Reject if \(K\) has torsion. Cancellativity identifies \(A(P)\) with its image in the free abelian group \(K\).
3. For every supplied monoid generator, decide whether it is a unit, using \(\exists v\;(g_i+v=0)\). The unit group \(V\) is generated as a group by precisely these generators: if a sum is invertible, each summand is invertible.
4. Use integer linear algebra to test whether
   \[
   \Delta|_V:V\longrightarrow\mathbb Z^S
   \]
   is an isomorphism. Reject if it is not. Let \(j\) be its inverse.
5. Project the supplied generators to
   \[
   q_i=[g_i]-j(\Delta(g_i))\in\ker\Delta.
   \]
   Subtracting a unit remains an operation within \(A(P)\). These vectors generate a pointed affine monoid \(Q\), and
   \[
   A(P)\cong V\times Q.
   \]
6. Determine the atoms of \(Q\). Every atom is one of the distinct nonzero \(q_i\). For each such vector, integer linear feasibility decides whether it is a sum of at least two nonzero supplied vectors. The vectors that are not such sums are the atoms.
7. Test whether those atom vectors are linearly independent over \(\mathbb Z\). If they are not, reject. If they are, \(Q\) is free on them, giving \(Q\cong\mathbb N^B\).

For completeness, the pointedness and atom assertions used here have elementary proofs. If the rational cone generated by the \(q_i\) had nonzero lineality, clearing denominators would produce a nonzero element of \(Q\) with its additive inverse in \(Q\), contradicting the removal of all units. A rational linear functional strictly positive on the nonzero generating vectors therefore exists. It proves termination of successive decompositions into nonzero summands. Thus the atoms generate \(Q\). A linear dependence among atoms has coefficients of both signs, by positivity of the functional, and gives a nontrivial relation between two sums of atoms. Conversely, independence makes all sums unique.

On success, the algorithm computes

\[
[g_i]=(\Delta_i,n_i),\qquad n_i\in\mathbb N^B.
\tag{2.5}
\]

In any successful Q38 isomorphism, \(n_i\) is exactly the labelled-edge count vector of the image of \(g_i\), up to a permutation of the names in \(B\).

## 3. A finite bound on all stripped graphs

### 3.1. Port bounds for each target label

Fix a target label \(b\). Its inverse image under an isomorphism has additive nonunit grade \(e_b\). Therefore its source expression uses exactly one generator \(g_i\) with \(n_i=e_b\), and every other generator it uses has grade zero in \(\mathbb N^B\).

The sole \(b\)-edge of the resulting graph comes from that image of \(g_i\). In the bare target \(b\)-diagram, different ports of the edge are incident to different vertices, and each is incident to an external boundary position. Gluing can identify vertices; it cannot separate vertices already identified. It also cannot make a vertex of the image of \(g_i\) externally accessible if that vertex is incident to none of \(g_i\)'s boundary positions.

Consequently, the port vertices of this \(b\)-edge in the image of \(g_i\) are already pairwise distinct, and each meets a boundary position of \(g_i\). Hence

\[
\#\operatorname{ports}(b)\le
\#\operatorname{dom}(g_i)+\#\operatorname{cod}(g_i).
\tag{3.1}
\]

The same inequality holds separately for each sort, counting all input and output positions together. It gives a computable bound by taking maxima over the finitely many \(g_i\) with \(n_i=e_b\).

Both the input/output allocation of the target ports and their orders are included in the finite search. No preservation of an unknown target edge's orientation is assumed.

### 3.2. Enumeration of stripped images

Choose a target signature within these bounds. For \(g_i\), make a finite set consisting of:

- its external input and output positions;
- all port positions of exactly \(n_i(b)\) edges of label \(b\), for each \(b\).

A stripped image is exactly a sort-preserving partition of this finite set. Its partition classes are the vertices. A vertex without any such position would be detached and has already been removed. Zero-port labelled edges still have their prescribed records, although they add no positions to this partition.

There are finitely many partitions. Thus there are finitely many possible families

\[
D_i=\text{stripped image of }g_i.
\tag{3.2}
\]

Evaluate both sides of every source equation using a chosen family. Reject the family if the resulting stripped graphs are not isomorphic with all labels, slots, boundaries, and sorts respected.

This completes the finite combinatorial part of the search. Detached scalar vectors have not been bounded or guessed.

## 4. The universal scalar monoid for a stripped assignment

Fix a family \(D_i\) that passed Section 3. For a source term \(w\), evaluate the \(D_i\) by actual pushouts. Let \(a(w)\in\mathbb N^S\) count the vertices that become detached. These counts are computed before imposing a scalar quotient.

Form the finitely presented commutative monoid

\[
T_D=
\left\langle
d_s\ (s\in S),\ t_i\ (1\le i\le m)
\ \middle|\
a(\ell)+\sum_i c_i(\ell)t_i
=
a(r)+\sum_i c_i(r)t_i
\quad(\ell=r\text{ in }P)
\right\rangle.
\tag{4.1}
\]

The symbol \(t_i\) records the unknown scalar coefficient attached to \(D_i\). Define

\[
\pi:T_D\longrightarrow U:=\mathbb Z^S\times\mathbb N^B,
\qquad
\pi(d_s)=0,\quad\pi(t_i)=(\Delta_i,n_i).
\tag{4.2}
\]

Let \(Q_D\) be the submonoid generated by the distinguished \(d_s\). Thus

\[
Q_D=\mathbb N^S/R_D,
\qquad
uR_Dv\iff \sum_su_sd_s=\sum_sv_sd_s\text{ in }T_D.
\tag{4.3}
\]

Restricting the effective Presburger equality formula for \(T_D\) gives a formula for \(R_D\).

A finite presentation of \(R_D\) can be recovered effectively. Enumerate finite lists of true pairs in \(R_D\); compute the Presburger formula for the congruence generated by each list; and test equality with \(R_D\). This terminates because every congruence on \(\mathbb N^S\) is finitely generated. Here is a proof of the required finiteness.

Choose degree-lexicographic order, a computable translation-invariant well-order on \(\mathbb N^S\). The set

\[
L=\{u:\exists v<u\text{ with }uR_Dv\}
\]

is upward closed under coordinatewise addition. Dickson's lemma gives finitely many minimal \(u_1,\ldots,u_k\). Choose \(v_j<u_j\) with \(u_jR_Dv_j\). The additive rewriting rules \(u_j\to v_j\) terminate. Distinct irreducible vectors cannot be congruent: their larger member would belong to \(L\) and be reducible. Thus these pairs generate \(R_D\).

At this stage \(R_D\) is a candidate scalar congruence. It has not yet been identified with equality between dimension terms in the source, since those source terms have not yet been recovered.

## 5. A decidable scalar product test

Test whether there is an isomorphism

\[
\theta:Q_D\times U\overset{\cong}{\longrightarrow}T_D
\tag{5.1}
\]

that restricts to the given inclusion on \(Q_D\) and satisfies \(\pi\theta(q,u)=u\).

This condition is decidable by one finite Presburger sentence. Quantify elements \(\alpha_s^+,\alpha_s^-,\beta_b\in T_D\), and nonnegative integers \(x_{is}\). Require:

\[
\alpha_s^++\alpha_s^-=0,
\quad
\pi(\alpha_s^\pm)=(\pm e_s,0);
\tag{5.2}
\]

\[
\pi(\beta_b)=(0,e_b);
\tag{5.3}
\]

\[
\forall v,w\in T_D\quad
\beta_b+v=\beta_b+w\Longrightarrow v=w;
\tag{5.4}
\]

and, for each \(i\),

\[
t_i=
\sum_s x_{is}d_s+
\sum_s\Delta_{is}^{+}\alpha_s^++
\sum_s\Delta_{is}^{-}\alpha_s^-+
\sum_b n_i(b)\beta_b.
\tag{5.5}
\]

The coefficients \(\Delta_{is}^{\pm}\) and \(n_i(b)\) are fixed integers. Elements of \(T_D\) are quantified by exponent vectors. Thus every expression is Presburger-definable; in particular, no product of two unknown integers occurs.

Equations (5.2)–(5.5) give

\[
\theta(q,z,n)=q+\sum_sz_s\alpha_s+\sum_bn_b\beta_b,
\]

using \(\alpha_s^-\) for negative coefficients. Equation (5.5) proves surjectivity. If two values of \(\theta\) are equal, applying \(\pi\) gives equal \(z,n\). Cancel the common units \(\alpha_s\) and the common cancellative elements \(\beta_b\). The remaining equality is exactly equality in \(Q_D\). This proves injectivity.

Conversely, an isomorphism in (5.1) supplies elements satisfying all these conditions. No cancellativity assumption on \(Q_D\) was made.

If the test succeeds, extract witnesses by enumerating exponent vectors and nonnegative integers and checking (5.2)–(5.5); the universal cancellativity clauses remain decidable by the same Presburger equality formula. Let \(\rho:T_D\to Q_D\) be the corresponding projection. Define a functor

\[
F_D:C_P\longrightarrow H_{B,R_D}
\tag{5.6}
\]

by sending \(g_i\) to \(D_i\) with \(x_{is}\) detached vertices of sort \(s\). The relations (4.1), after applying \(\rho\), prove that this assignment respects every source equation as an equality of pure scalar coefficients. Its stripped graphs already agree. Thus \(F_D\) is well-defined.

## 6. Why every actual isomorphism passes the scalar test

Suppose \(F:C_P\cong H_{B,R}\) has the chosen stripped images \(D_i\), and write the actual detached coefficient of \(F(g_i)\) as \(q_i\in M_R\).

There is a homomorphism

\[
E:T_D\longrightarrow M_R\times U,
\quad d_s\mapsto(d_s,0),\quad
t_i\mapsto(q_i,(\Delta_i,n_i)).
\tag{6.1}
\]

To construct its inverse, evaluate source terms in the universal decorated diagram category whose scalar monoid is \(T_D\), whose dimension of sort \(s\) is \(d_s\), and whose image of \(g_i\) is \(D_i\) with coefficient \(t_i\). Construction (4.1) makes this a functor from \(C_P\).

Take the source inverse images under \(F\) of the canonical Frobenius maps. Their universal evaluations have the canonical stripped graphs. The unit, counit, and special equations force their coefficients to be

\[
\eta_s:\alpha_s,\qquad
\delta_s:\alpha_s,\qquad
\mu_s:-\alpha_s,\qquad
\epsilon_s:-\alpha_s,
\tag{6.2}
\]

with \(\alpha_s\) a unit. Their loop therefore evaluates to precisely \(d_s\). It follows that the relations among the distinguished \(d_s\) in \(T_D\) are exactly \(R\): one inclusion follows from (6.1); the other follows by evaluating inverse images of the equal pure dimension scalars in the source. Hence \(Q_D\cong M_R\), fixing the dimension generators.

Let \(v_b\in T_D\) be the coefficient of the universal evaluation of the inverse image of the bare target edge \(b\). Put

\[
\beta_b=v_b-\Delta(b)\cdot\alpha.
\]

The subtraction is legitimate because the \(\alpha_s\) are units. A graph expression for \(F(g_i)\), evaluated under the inverse translation, gives

\[
t_i=q_i+\Delta_i\cdot\alpha+\sum_b n_i(b)\beta_b.
\tag{6.3}
\]

Here the stripped graph admits a Frobenius/box expression producing precisely that graph and no detached vertices: construct each vertex from its incident ports and boundary positions, and use a closed spider only for vertices with neither. No such vertex belongs to a stripped graph. Structural boundary flow is total boundary flow minus the flow contributed by labelled edges; detached vertices contribute only their dimension coefficients. Moreover,

\[
E(\alpha_s)=(0,e_s,0),\qquad E(\beta_b)=(0,0,e_b).
\]

Equation (6.3) makes the resulting map \(Q_D\times U\to T_D\) surjective, and (6.1) is its left inverse. They are therefore inverse isomorphisms. This proves necessity of the product test.

## 7. Why only one scalar splitting is needed

Let \(\theta,\theta'\) be two isomorphisms of the form (5.1). Their difference is an automorphism of \(Q_D\times U\) fixing \(Q_D\) and preserving the \(U\)-coordinate. It has the form

\[
(q,u)\longmapsto(q+\chi(u),u),
\tag{7.1}
\]

where \(\chi:U\to Q_D^\times\) takes values in the unit group. This is immediate on the \(\mathbb Z^S\)-generators. For a generator of \(\mathbb N^B\), apply the inverse automorphism to \((0,e_b)\); its first coordinate supplies an additive inverse of \(\chi(e_b)\).

Multiplying each target diagram by the unit scalar prescribed by \(\chi\) of its boundary-flow and edge-count grade defines a target automorphism. Tensor and composition add these grades, and detached dimension scalars have grade zero. Its inverse uses \(-\chi\).

The functors obtained from the two splittings therefore differ by a target automorphism. One is an isomorphism exactly when the other is.

Combining Sections 2–7 proves the finite candidate theorem stated at the beginning.

## 8. Deciding generation by explicit diagrams

### 8.1. Injectivity and the surjective case

For an explicit candidate \(F_D\), failure of injectivity is recognizable using the supplied source decider: enumerate parallel source terms \(u,v\), and look for

\[
F_D(u)=F_D(v),\qquad u\ne v\text{ in }C_P.
\]

If \(F_D\) is surjective, its isomorphism status is decidable with that source decider. Enumerate source terms until preimages of all target boxes and Frobenius generators have been found. Check the target's finitely many defining equations, including the recovered finite scalar presentation, on those preimages. Then check the source-generator round trips. If all checks pass, the resulting functor is the inverse. If any check fails, \(F_D\) is not an isomorphism: an isomorphism has unique preimages, and those preimages satisfy every required equation.

### 8.2. Stripped surjectivity is decidable

Compose the candidate with the quotient that identifies every detached vertex with the scalar identity. Write \(\overline H_B\) for this stripped target. The following procedure decides whether the composite functor is surjective.

First retain only source generators with edge-count vector zero. A term with a structural target diagram cannot use any other generator, because labelled edges are never deleted.

Build an ordinary Petri net with one place per wire sort. Each retained generator gives a transition consuming its input-sort multiplicities and producing its output-sort multiplicities. A firing sequence from marking \(u\) to marking \(v\) is exactly a well-typed term between boundary words with those multiplicities: identities carry unused wires, and symmetries arrange the selected inputs and resulting outputs. Conversely, a term can be scheduled as such a sequence. Source equations do not change which terms exist.

For every sort \(s\), decide the two reachability questions

\[
0\leadsto e_s,\qquad e_s\leadsto0.
\tag{8.1}
\]

These tests terminate by ordinary Petri-net reachability [4]. A stripped diagram with just one external boundary position has exactly its singleton boundary vertex, so these reachability witnesses give the canonical stripped \(\eta_s\) and \(\epsilon_s\). Reject if any test fails.

Now consider each vertex of each retained generator. Let \(p\) and \(q\) be its input and output incidences. Using the available singleton units and counits, fill all unrelated inputs and delete all unrelated outputs. The unwanted vertices become detached and vanish in \(\overline H_B\). The selected vertex can also have any subset of its input and output incidences pruned in this way.

For every sort require the following three finite conditions:

\[
\exists\text{ vertex with }p\ge2,
\quad
\exists\text{ vertex with }q\ge2,
\quad
\exists\text{ vertex with }p+q\ge3.
\tag{8.2}
\]

The first produces a cap, the second a cup, and the third a trivalent vertex. The canonical cup and cap satisfy the snake equations in the stripped target. Bend the trivalent vertex's legs with them to produce both multiplication and comultiplication. Thus (8.1)–(8.2) suffice to generate every structural map.

They are also necessary. If every vertex has at most one input incidence, two distinct initial-input vertices can never become equal: a generator has no vertex that joins them. The dual argument applies when every vertex has at most one output incidence. Finally, if every vertex has total incidence at most two, gluing preserves that bound on each resulting external vertex. Gluing two different classes lowers their summed external incidence by two; gluing two positions already in one class lowers its incidence by two. No trivalent structural map can then be generated.

For each label \(b\), finally require a source generator of grade \(e_b\) whose sole \(b\)-edge has pairwise distinct port vertices, each incident to the generator's external boundary. Necessity was proved in Section 3. With all structural maps available, it is sufficient: select one accessible position per port, prune unrelated positions, and bend and reorder the selected positions to obtain the bare \(b\)-diagram. For a zero-port label the port condition is vacuous.

This proves a terminating stripped-surjectivity test, including all wire sorts and all labelled boxes.

### 8.3. Finite scalar groups give a terminating candidate test

**Proposition.** If the scalar monoid \(M_R\) of a candidate is a finite group, then stripped surjectivity implies actual surjectivity.

For a fixed sort choose image arrows with canonical stripped unit, multiplication, comultiplication, and counit. Write their scalar coefficients as \(e,m,d,f\), respectively. The unit-shaped composite, special composite, and counit-shaped composite give identity-partition endomorphisms with coefficients

\[
a=m+e,\qquad b=m+d,\qquad c=d+f.
\]

Each coefficient belongs to the finite group \(M_R\). If its order is \(N\), the \((N-1)\)-fold composite of that identity-partition endomorphism has the negative coefficient. Thus the image supplies identity-partition endomorphisms with coefficients \(-a,-b,-c\).

Postcompose the chosen unit by the \(-a\) endomorphism; precompose the chosen comultiplication by the \(-b\) endomorphism; and precompose the counit by the endomorphism with coefficient \(b-c\). Their coefficients become

\[
\eta:-m,\qquad \delta:-m,\qquad \epsilon:m,
\]

while multiplication retains coefficient \(m\). These four maps satisfy every SCFA equation. Their closed loop has precisely coefficient \(d_s\), because the unit and counit coefficients cancel. Repeat for each sort. The image therefore has every pure scalar in \(M_R\), since the \(d_s\) generate it. For any stripped preimage, tensor the inverse of its coefficient to obtain the same diagram with coefficient zero. This gives all bare boxes and canonical structural maps, hence surjectivity. ∎

Whether a finitely presented commutative monoid is a finite group is decidable: test invertibility of its supplied generators and use Smith normal form on the resulting abelian group presentation. For such a candidate, first run the stripped-surjectivity test. Reject if it fails. If it passes, surjectivity is proved, so the inverse checks in Section 8.1 terminate and decide isomorphism. If all candidates in the finite list have finite-group scalar monoids, this completes Q38 for that input.

### 8.4. General scalar groups reduce fullness to the pure scalar image

Suppose \(M_R=K\) is any finitely generated abelian group and stripped surjectivity holds. Let \(L\subseteq K\) be the coefficients of source scalar terms whose images have no labelled edges. Then

\[
F_D\text{ is surjective}\quad\Longleftrightarrow\quad L=K.
\tag{8.3}
\]

Necessity is immediate. For sufficiency, take a stripped preimage of a desired diagram and tensor a scalar from \(L\) that corrects its coefficient to the desired value.

In fact the subgroup generated by \(L\) is already \(K\). For each sort choose the four stripped structural lifts above. Write \(\ell_s=d_s+e+f\in L\) for the scalar obtained by closing the chosen unit with the chosen counit. Closing the identity-partition endomorphisms with coefficients \(a,b,c\) gives \(\ell_s+a,\ell_s+b,\ell_s+c\in L\). Hence \(a,b,c\) belong to the subgroup generated by \(L\), and

\[
d_s=\ell_s-a-c+b
\]

belongs to that subgroup too. The distinguished dimensions generate \(K\), proving the assertion. Thus the group case reduces to whether this scalar submonoid already has the inverses supplied by its group completion. Section 8.7 decides that condition.

For a general scalar monoid, every recovered SCFA map must have a unit coefficient. In any expression for such a map, every generator coefficient used and every dimension created as a detached vertex must itself be a unit: a sum can be invertible only if every summand is invertible. This is another effective necessary filter. It does not decide exact generation.

### 8.5. A connected-spider reachability lemma

Consider finitely many one-sort partition diagrams, each with scalar coefficient zero. Require that every equivalence class formed from old live vertices remains incident to a live wire after each step. We will decide whether they generate a connected spider with prescribed positive output arity and prescribed input arity under this no-loss condition.

At an intermediate boundary, let \(n\) be the number of live wires and \(c\) the number of their distinct vertices. Each live vertex has a positive wire multiplicity. For one generator let:

- \(m,o\) be its input and output arities;
- \(k\) be the number of its vertices incident to an input;
- \(r\) be the number of those \(k\) vertices also incident to an output;
- \(f\) be the number of its output-only vertices.

When \(m>0\), put \(q=\max(1,c+k-m)\). There is an input allocation giving exactly \(q\) equivalence classes of old vertices and leaving every such class live if and only if

\[
n\ge m,\qquad q\le n-m+r.
\tag{8.4}
\]

This assertion holds for every distribution of the \(n\) wires among the \(c\) old vertices.

**Proof of (8.4).** An allocation is a bipartite multigraph. Its left vertices are the old vertices, with degree at most their live-wire multiplicities. Its right vertices are the \(k\) input-incident generator vertices, with prescribed positive degrees summing to \(m\). An unconsumed old wire is a root, as is each of the \(r\) output-bearing right vertices. Count roots with multiplicity. There are \(n-m+r\) roots; an old equivalence class stays live exactly when its graph-theoretic connected class has a root.

Any such bipartite graph has at least \(q\) connected classes. The bound is attainable. Start with any allocation. If its class count exceeds \(q\), one class has a cycle. Choose a nonbridge edge in that class. If another class has an edge, exchange the left endpoints of the two edges; this joins the two classes and preserves every degree. If the other class is an isolated old vertex, redirect the nonbridge edge's left endpoint to it; the unused capacity of that vertex makes the redirection valid. Repeat to reach \(q\) classes.

If \(q=1\), liveness is exactly the condition that there is at least one root. If \(q>1\), the graph obtained is a forest. Suppose it has a rootless tree. Since the root count is at least the tree count, another tree has at least two roots. If the latter has an unused wire at an old vertex \(v\), redirect to \(v\) the left endpoint of an edge in the rootless tree. The part left behind gains an unused-wire root at the former endpoint; the part joined to the rooted tree retains another root. Otherwise the rooted tree has at least two marked right vertices. Cut an edge on a path between two of those marks and an edge in the rootless tree, then cross-exchange left endpoints. Both resulting trees are rooted. These operations preserve capacities and class count and reduce the number of rootless trees. This proves sufficiency. The class lower bound and root count prove necessity. ∎

Now use an ordinary Petri net with places \(n,c,z\), where \(z=n-c\). For a generator with \(m>0\), include one transition for every integer \(h\) with \(0\le h\le m-k\):

| Place | Tokens consumed | Tokens produced |
| --- | ---: | ---: |
| \(n\) | \(m\) | \(o\) |
| \(c\) | \(h+1\) | \(f+1\) |
| \(z\) | \(m-r-h\) | \(o-r-f\) |

All table entries are nonnegative. The invariant \(z=n-c\) is preserved. For \(m=0\), use a transition adding \((o,f,o-f)\).

Every actual term prefix satisfying the no-loss condition gives a Petri firing sequence: choose \(h\) equal to the actual number of mergers of distinct old vertices. It satisfies \(h\le m-k\), \(c-h\ge1\), and \(c-h\le n-m+r\), exactly the displayed guards.

Conversely, an abstract firing sequence can be realized while keeping the actual live-vertex count at most the abstract \(c\). Suppose this relation holds before a firing with parameter \(h\). Applying (8.4) to the actual multiplicities gives

\[
q_{\mathrm{actual}}
=\max(1,c_{\mathrm{actual}}-m+k)
\le c_{\mathrm{abstract}}-h
\le n-m+r.
\]

Thus there is a real allocation with no vertex lost and with new live-vertex count at most the abstract count. A nullary generator preserves the inequality as well. Start with the actual boundary vertices distinct. If the abstract final marking has \(c=1\) and positive \(n\), the real final partition is forced to have exactly one vertex.

It follows that the following ordinary Petri reachability questions decide the indicated canonical maps:

| Map | Initial \((n,c,z)\) | Final \((n,c,z)\) |
| --- | --- | --- |
| \(\eta\) | \((0,0,0)\) | \((1,1,0)\) |
| \(\mu\) | \((2,2,0)\) | \((1,1,0)\) |
| \(\delta\) | \((1,1,0)\) | \((2,1,1)\) |

For \(\epsilon\), apply the \(\eta\) test to the diagrams with input and output interchanged. Any true connected-spider expression with a positive output must keep all its initial vertices live until they join the final vertex: a vertex that loses its last live wire can never reconnect to a later output. Thus the no-loss condition is necessary even for vertices incident to the original input boundary. The equivalence is exact, rather than a sufficient approximation.

Witness extraction is effective. Recover a finite Petri firing sequence; at each step enumerate the finitely many assignments of its input positions to the current live wires until finding the maximal-merger, no-loss assignment guaranteed by (8.4). The resulting compositions and permutations are the required source term.

The abstract count is not an exact scalar-cost model. For example, a singleton-consuming map can close a vertex from multiplicities \((1,3)\), but cannot do so from \((2,2)\), even though both states have \(n=4,c=2\). The proof above uses only the final connectedness requirement and forbids all such closures.

### 8.6. Full generation is decidable when the unit group is finite

**Theorem.** Given finitely many explicit diagrams in an allowed target with scalar monoid \(M\), generation of the entire target is decidable if \(M^\times\), the unit group of \(M\), is finite.

Let

\[
J=\{s\in S:d_s\in M^\times\}.
\]

The dimensions \(d_s\) for \(s\in J\) generate every unit in \(M\): express a unit as a sum of dimension generators; every summand of an invertible sum is invertible. Membership in \(J\) and invertibility of each supplied diagram coefficient are decidable by the commutative-monoid equality procedure.

**Step 1: recover the structural maps on \(J\).** Retain only zero-edge generators whose scalar coefficients are units and whose boundary sorts belong to \(J\). Apply the stripped structural-generation test of Section 8.2 to these generators on the sorts \(J\). These restrictions are necessary for any unit-sort structural map. Such a map has a unit coefficient, so its expression can use only unit-coefficient generators and can detach only unit dimensions. A vertex of a sort outside \(J\) has no possible incidence to its final boundary and would eventually become detached; it therefore cannot appear at all.

If the stripped test fails, reject. Otherwise all four structural cores on each sort in \(J\) are generated with unit coefficients. Apply the finite-order correction of Section 8.3 within the finite group \(M^\times\). This produces exact SCFAs on \(J\), and hence every pure unit scalar and its inverse. Correct their structural coefficients to zero. When \(J\) is empty, this step is vacuous and the unit group is trivial.

**Step 2: recover each remaining sort.** Fix \(s\notin J\). Retain the zero-edge, unit-coefficient generators whose boundary sorts outside \(J\) are all \(s\). No other generator can participate in a unit-coefficient structural map on \(s\): another nonunit sort would have to become detached.

Fill and delete the \(J\)-sorted boundary positions using Step 1, and correct all resulting unit coefficients with available pure unit scalars. This gives an explicit finite family of one-sort partitions on \(s\), each with coefficient zero. The only newly forbidden scalars are detached \(s\)-vertices. Apply the three Petri tests in Section 8.5 and the reversed test for the counit. They decide existence of the four canonical structural maps on \(s\).

These tests are necessary as well as sufficient. Any true structural expression uses only the retained generators. Removing its unit-sort wiring leaves an expression in the pruned one-sort diagrams. Every detached \(s\)-vertex would contribute a nonunit to a sum whose final coefficient is a unit, which is impossible. The connected-spider lemma therefore applies. If any test fails, reject. Otherwise recover the exact structural maps on all remaining sorts.

**Step 3: recover the boxes.** For each label \(b\), require a source generator satisfying all of the following:

1. Its edge-count vector is \(e_b\).
2. Its scalar coefficient is a unit.
3. Its \(b\)-port vertices are pairwise distinct and each meets the generator's external boundary.
4. Every sort outside \(J\) that occurs at a vertex of this stripped generator graph occurs at a port of \(b\).

These conditions are necessary. A bare-box preimage uses exactly one grade-\(e_b\) generator, its scalar summands must be units, and gluing cannot separate or expose inaccessible ports. A nonunit-dimension vertex of a sort absent from the bare box would have to become detached.

They are sufficient now that all structural maps are available. Expose and orient the edge ports. Merge every unwanted nonunit-dimension vertex into one selected port vertex of the same sort; that port exists by condition 4. These unwanted vertices meet the generator boundary, since the only labelled edge is \(b\). Delete the unwanted unit-dimension vertices. The remaining coefficient is a unit and can be cancelled by an available pure scalar. This yields the bare \(b\)-diagram. The criterion also handles zero-port boxes: in that case every unwanted vertex must have unit dimension.

Passing all three steps gives all target generators, hence full generation. Every rejection was necessary. The procedure terminates by finite incidence checks, commutative-monoid calculations, and ordinary Petri-net reachability. ∎

The finiteness hypothesis is itself decidable. Restrict the dimension congruence to \(\mathbb N^J\), recover a finite presentation as in Section 4, and use Smith normal form to compute the resulting finitely generated abelian group.

Apply this theorem to each candidate from Sections 2–7. When its unit group is finite, reject a nonsurjective candidate; for a surjective candidate, the inverse checks of Section 8.1 terminate. Consequently every candidate with finite unit group has a terminating isomorphism test.

**Strict-convention corollary.** Recognition specifically with \(R=\varnothing\) is decidable. In the finite list retain only candidates whose recovered dimension congruence is equality on \(\mathbb N^S\); this is a decidable comparison of Presburger formulas. Every retained scalar monoid is \(\mathbb N^S\), with trivial unit group. The preceding algorithm decides every candidate and returns inverse translations on success. Necessity of the scalar construction proves that no strict target was discarded. This also distinguishes strict recognition from the general Q38 endpoint.

### 8.7. Infinite scalar groups: an effective cone computation

**Theorem.** Full generation by finitely many scalar-weighted partition diagrams is decidable when the scalar monoid \(K\) is a finitely generated abelian group generated by the distinguished dimensions. The group may be infinite.

First apply the stripped-generation test of Section 8.2. If it fails, reject. Otherwise fix generated lifts of the singleton unit and counit on each sort; their coefficients need not be zero. Let \(L\subseteq K\) be the pure scalar image. Section 8.4 proves

\[
\langle L\rangle_{\mathrm{group}}=K,
\qquad
\text{full generation}\iff L=K\iff L\text{ is a subgroup}.
\tag{8.5}
\]

Compute \(K\cong\mathbb Z^r\oplus T\) by Smith normal form, with \(T\) finite, and let \(p:K\to\mathbb Z^r\) be the free-part projection. We will compute the closed real cone

\[
\mathcal C_L=\overline{\operatorname{cone}_{\mathbb R_{\ge0}}p(L)}.
\tag{8.6}
\]

#### 8.7.1. Local diagrams for a single final vertex

For each supplied generator \(g\), regard every vertex \(v\) of its stripped partition as a distinct role \(a=(g,v)\). A role has a sort, an input arity \(m_a\), and an output arity \(o_a\). Its total arity is positive. Detached vertices are already recorded in the supplied scalar coefficient \(q_g\), so they are not roles.

A scalar expression gives, for each of its final detached vertices, a finite directed acyclic multigraph of roles of one sort. A node records one use of a role. Each directed edge joins a specific output position of one node to an input position of another. Every input and output is matched. The underlying undirected graph is connected, because its nodes contribute to one final vertex. We call this a local diagram. At this stage we temporarily ignore the requirement that all roles of one generator application be performed together.

Fix a sort \(s\). The count vectors of all finite closed directed acyclic role graphs, without a connectedness requirement, are effectively semilinear. Indeed, use a one-place Petri net with transition \(m_a\to o_a\) for each role of sort \(s\). A firing word from zero tokens back to zero records a closed directed acyclic graph: match consumed tokens to earlier produced output positions. Conversely, topologically order any such graph to obtain a firing word. This firing language is context-free. A pushdown automaton stores the token count in a one-symbol stack; private intermediate states pop \(m_a\) markers and push \(o_a\) markers atomically for each role symbol. It accepts exactly when the stack returns to its bottom marker. Effective Parikh's theorem therefore computes the count set [6].

For a count vector \(x\), put

\[
V(x)=\sum_a x_a,
\qquad
E(x)=\sum_a m_a x_a=\sum_a o_a x_a.
\]

Among those realizable closed graphs, a connected one exists exactly when

\[
V(x)>0,\qquad E(x)\ge V(x)-1.
\tag{8.7}
\]

Necessity is the edge-count bound for a connected undirected graph. For sufficiency, start with any closed directed acyclic realization. If it has more than one undirected connected class and satisfies (8.7), some class has an undirected cycle. Choose a nonbridge edge \(a\to b\) in that class and any edge \(c\to d\) in another class. Replace them by \(a\to d\) and \(c\to b\), using the same output and input positions. The two classes become connected: removing the first edge does not disconnect its class, and the two new edges attach both sides of the second edge to that class. Every class has an edge because every role has positive total arity.

No directed cycle is introduced. Any new directed cycle would have to cross between the two formerly separate classes and hence use both new edges. It would require a directed path \(b\leadsto a\) or \(d\leadsto c\) in an original class, which contradicts its original acyclicity and the original edges \(a\to b,c\to d\). Repeat until the graph is connected.

Intersecting the effective semilinear count set with (8.7) is effective. Thus the local connected-diagram count set \(X_s\) is effectively semilinear.

#### 8.7.2. Forgetting simultaneity gives a semilinear feasible set

Tag each vector in \(X_s\) with an additional coordinate \(C_s=1\). Take its additive closure to describe finite multisets of local diagrams and their number \(C_s\). This closure is effectively semilinear. Explicitly, if a semilinear set is a union of linear sets

\[
a_i+\sum_j\mathbb N b_{ij},
\]

its additive closure is the union, over subsets \(I\) of the finite index set, of

\[
\sum_{i\in I}a_i
+\sum_{i\in I}\mathbb N a_i
+\sum_{i\in I,j}\mathbb N b_{ij},
\]

including \(0\) for the empty subset. Every used linear set contributes at least one base; its periods can all be assigned to that first summand.

Take the product over the sorts and introduce a nonnegative count \(N_g\) for each supplied generator. Impose the linear equations

\[
x_{(g,v)}=N_g
\quad\text{for every vertex role }(g,v).
\tag{8.8}
\]

These equations require all roles of a generator to be used equally many times. They do not require the role events to have a common topological schedule. For a generator with no vertex roles, \(N_g\) is unrestricted; such a generator is a pure scalar.

The resulting feasible set of \((N,C)\) is effectively semilinear, by effective Presburger intersection and projection. Map it to \(\mathbb Z^r\) by

\[
w(N,C)=p\left(\sum_g N_gq_g+\sum_s C_sd_s\right).
\tag{8.9}
\]

Let \(W\) be its effectively semilinear image. Every actual scalar expression gives feasible data, so \(p(L)\subseteq W\). The converse need not hold: generator simultaneity was dropped. The next argument proves precisely the converse needed for cones.

#### 8.7.3. Periodic assembly restores simultaneity at bounded cost

Fix any feasible data and choose finitely many local diagrams realizing them. For each generator \(g\), its roles each appear \(N_g\) times. Partition their nodes into \(N_g\) event prototypes, each using exactly one node of every role of \(g\). A generator with no roles contributes \(N_g\) empty prototypes. This grouping may prevent a common finite acyclic schedule.

For each local diagram assign integer heights \(H_v\) to its nodes, strictly increasing along every directed edge. Take copies of every local diagram indexed by \(k\in\mathbb Z\). Place node \(v\) in copy \(k\) at its event prototype in period

\[
i=k+H_v.
\tag{8.10}
\]

An event prototype in period \(i\) receives its role node \(v\) from copy \(i-H_v\). Thus every event has exactly the roles of one actual generator application. Different roles of one generator are distinct vertices; performing them in one event does not identify them. The intended local-diagram copies therefore remain distinct semantic vertices.

An edge \(v\to w\) in copy \(k\) runs from period \(k+H_v\) to period \(k+H_w\), and hence advances strictly in period. This gives an acyclic periodic assembly of actual generator events.

Retain every event in periods \(1,\ldots,T\). Only a bounded number of wires cross either cut, independently of \(T\): there are finitely many edge prototypes, and each has a fixed height difference. Supply each missing input by the chosen generated singleton unit lift and terminate each unmatched output by the chosen counit lift. The result is a genuine closed source expression.

For all sufficiently large \(T\), it has exactly \(T N_g\) uncapped applications of generator \(g\). All but a bounded number of the local-diagram copies survive intact. Copies meeting the left cut have a fixed finite set of shapes, and those meeting the right cut have their translates. Consequently the final vertex count of each sort is \(T C_s\) plus a constant. The scalar coefficients introduced by the finitely many caps are also constant. For some fixed \(c\in\mathbb Z^r\), the resulting free scalar value is therefore

\[
p(\ell_T)=T\,w(N,C)+c,
\qquad \ell_T\in L,
\tag{8.11}
\]

for all sufficiently large integers \(T\). Divide by \(T\) and pass to the limit. Every \(w\in W\) belongs to \(\mathcal C_L\). Together with \(p(L)\subseteq W\), this proves

\[
\mathcal C_L=\overline{\operatorname{cone}_{\mathbb R_{\ge0}}W}.
\tag{8.12}
\]

#### 8.7.4. Decide whether the scalar image is a group

For an explicit semilinear set

\[
W=\bigcup_i\left(a_i+\sum_j\mathbb N b_{ij}\right),
\]

the closed cone in (8.12) is the rational polyhedral cone generated by all the bases \(a_i\) and periods \(b_{ij}\). Each base belongs to \(W\); each period is a limit of \((a_i+n b_{ij})/n\). Conversely, every vector of \(W\) is a nonnegative combination of those finite generators. Thus \(\mathcal C_L\) is effectively computable.

Now

\[
L=K\quad\Longleftrightarrow\quad\mathcal C_L=\mathbb R^r.
\tag{8.13}
\]

The forward implication is immediate. For the reverse, a convex cone whose closure is all of a finite-dimensional real vector space is itself the whole vector space. To see this, approximate the vertices of a simplex having the origin in its interior by points in the cone. A sufficiently close finite set still has the origin in its convex interior and conically generates the whole space. Hence \(\operatorname{cone}p(L)=\mathbb R^r\).

Fix \(\ell\in L\). Express \(-p(\ell)\) as a nonnegative real combination of finitely many vectors \(p(\ell_j)\), \(\ell_j\in L\). The corresponding rational linear feasibility problem has a rational solution. Clearing denominators gives an integer \(N>0\) and \(v\in L\) with \(p(v)=-N p(\ell)\). The element \(v+N\ell\) is torsion. Multiplying by its finite order \(k\) gives \(-kN\ell=kv\in L\), and therefore

\[
-\ell=(kN-1)\ell+kv\in L.
\]

Thus \(L\) is a subgroup. Equation (8.5) gives \(L=K\). This argument includes \(r=0\), where the group is finite.

To test (8.13), solve finitely many rational linear feasibility problems asking whether each of \(\pm e_1,\ldots,\pm e_r\) belongs to the computed cone. This terminates. It decides full generation by (8.5), proving the theorem. Once it answers yes, enumeration of terms finds exact preimages of all canonical structural generators; the proof establishes that the enumeration terminates.

### 8.8. Full generation is decidable for every allowed scalar monoid

**Theorem.** Given finitely many explicit diagrams in any allowed target \(H_{B,R}\), it is decidable whether they generate the entire target.

Use the algorithm of Section 8.6 with one change. In Step 1, the unit group \(M^\times\) need not be finite. The retained zero-edge, unit-coefficient diagrams have boundary sorts in \(J\), and their scalar group is \(M^\times\), generated by \(d_j\) for \(j\in J\). Compute a finite group presentation by restricting the dimension congruence to \(\mathbb N^J\), as in Section 4. Apply the stripped test and the cone algorithm of Section 8.7 to this restricted family.

If the group-generation test fails, reject; the necessity argument in Step 1 still applies. If it succeeds, exact SCFAs on \(J\) and all pure unit scalars are generated. Find their finite expressions by enumeration. Steps 2 and 3 of Section 8.6 now apply verbatim: the no-loss Petri construction decides each nonunit sort, and the finite port criterion decides each bare box. Their proofs use availability of all pure units, not finiteness of the unit group. Every rejection is necessary and every acceptance supplies all target generators. This proves the theorem.

Combining this theorem with the finite candidate reduction and the supplied source equality algorithm completes Q38. Section 12 states the full recognition algorithm and its termination argument.

## 9. A faithful proper example with all target scalars invertible

### 9.1. Finite presentation

Use two sorts \(s,t\). On \(t\), take a full special commutative Frobenius structure, and abbreviate

\[
z=\epsilon_t\eta_t:I\to I.
\]

On \(s\), supply \(\mu_s,\delta_s,\epsilon_s\), with associativity, commutativity, coassociativity, cocommutativity, the counit equations, the Frobenius equations, and specialness. Supply no unit on \(s\). Add \(a:I\to s\), with

\[
\mu_s(a\otimes\operatorname{id}_s)=z\otimes\operatorname{id}_s,
\qquad
\epsilon_sa=\operatorname{id}_I.
\tag{9.1}
\]

Commutativity supplies the version of the first equation with \(a\) on the other input.

### 9.2. Explicit graph interpretation

Let the target have no process labels and scalar monoid

\[
M=\langle d_s,d_t\mid d_s+d_t=0\rangle\cong\mathbb Z,
\qquad d_t=1,\quad d_s=-1.
\tag{9.2}
\]

Send the supplied Frobenius maps to the canonical maps and set

\[
F(a)=d_t\cdot\eta_s.
\]

Then the first relation in (9.1) has coefficient \(d_t\) on both sides. The second has coefficient \(d_t+d_s=0\). Thus this is a well-defined functor.

### 9.3. Normal forms and the source equality algorithm

For a typed partition \(P\) of an arrow's external boundary positions, let \(r(P)\) be the number of \(s\)-blocks that meet output positions and meet no input position.

Every source arrow has a normal form consisting of:

1. its typed boundary partition \(P\);
2. a nonnegative integer \(h\);
3. one retained \(a\) at each of the \(r(P)\) input-free \(s\)-blocks.

Its graph image has detached scalar coefficient

\[
h+r(P)\in\mathbb Z.
\tag{9.3}
\]

Here is a reduction proof. Move state generators \(a\) to the input side of the term, retaining their incident wires. The remaining \(s\)-network uses only multiplication, comultiplication, and counit. Every connected vertex has at least one original input or one wire supplied by an \(a\). The rooted spider reduction uses associativity, commutativity, their duals, Frobenius, specialness, and the counit equations; it needs no unit when an input is available. Its normal form at a vertex with \(m\ge1\) inputs and \(n\ge0\) outputs is the iterated multiplication followed by iterated comultiplication, or by the counit when \(n=0\).

For an explicit induction, process the remaining gates in a topological order. Maintain one such spider for each current equivalence class of live wires, and set aside a completed spider when its last output is deleted. A comultiplication increments its live-output arity by coassociativity; a counit decrements it by the counit equations. A multiplication on two different classes joins their spiders by Frobenius and associativity. A multiplication on two outputs of the same class removes a comultiplication–multiplication pair by specialness. Symmetries select the relevant outputs. This proves the reduction using only the stated nonunital equations.

Now consider a connected \(s\)-vertex with \(m\) original input positions, \(n\) output positions, and \(k\) attached \(a\)'s.

- If \(m\ge1\), remove all \(a\)'s using the first relation in (9.1), obtaining \(z^k\).
- If \(m=0,n>0\), then \(k\ge1\). Retain one \(a\) and remove the rest, obtaining \(z^{k-1}\).
- If \(m=n=0\), then \(k\ge1\). Remove all but one \(a\), and apply \(\epsilon_sa=1\). This obtains \(z^{k-1}\).

The \(t\)-network reduces by the full spider equations, with each detached \(t\)-vertex contributing \(z\). All resulting powers of \(z\) are nonnegative. This gives the asserted normal form.

Conversely, every pair \((P,h)\) is realized by the stated spiders, one \(a\) for each input-free \(s\)-block, and \(z^h\). Distinct normal forms have distinct graph images: the partition is preserved, and for a fixed partition, (9.3) determines \(h\) uniquely in \(\mathbb Z\). Thus the interpretation is faithful and the normal forms are unique.

A total source equality algorithm is therefore explicit: evaluate the two finite terms by finite pushouts, normalize their boundary partitions, compute the integer coefficient with weights \(d_s=-1,d_t=1\), and compare these data. The preceding normal-form proof establishes both soundness and completeness of that algorithm for the finite presentation (9.1).

### 9.4. Every finite reduction test passes for this graph assignment

The \(t\)-structure gives its usual free \(\mathbb Z\)-grade, and \([z]=0\). On \(s\),

\[
[\delta_s]=-[\mu_s],\qquad
[\epsilon_s]=[\mu_s],\qquad
[a]=-[\mu_s].
\]

Thus \(A(P)\cong\mathbb Z^2\), with the required boundary-flow map and no process-label atoms.

For the universal scalar monoid, the first relation of (9.1) gives

\[
t_{\mu_s}+t_a=d_t.
\]

Specialness and the counit equations give

\[
t_{\epsilon_s}=t_{\mu_s}=-t_{\delta_s}.
\]

The second relation of (9.1) gives

\[
d_s+t_{\epsilon_s}+t_a=0,
\]

hence precisely \(d_s+d_t=0\). Therefore

\[
T_D\cong M\times\mathbb Z^2.
\]

Every stripped typed partition is generated, since the stripped image of \(a\) is the canonical singleton \(\eta_s\). Every scalar coefficient in this candidate target is a unit, by (9.2). The functor is faithful, as proved above.

### 9.5. Nevertheless the source is a negative Q38 instance

Any special commutative Frobenius structure on one wire sort in an allowed target must have canonical stripped maps, with coefficients

\[
\eta:u,\qquad\delta:u,\qquad\mu:-u,\qquad\epsilon:-u
\tag{9.4}
\]

for a scalar unit \(u\).

To verify this assertion without assuming cancellation of scalar coefficients, count labelled edges in the unit, counit, and special equations. Nonnegative edge counts force all four maps to have no labelled edges. The two unit equations force the three positions of multiplication into one partition class: an input position cannot acquire a connection to the output by attaching a nullary unit to the other input unless that connection was already present. The counit equations give the dual statement. A singleton unit or counit has its unique boundary vertex. The scalar equations then give (9.4), with actual additive inverses supplied by the equations themselves.

Apply this observation to a hypothetical source Frobenius structure on \(s\), using its faithful graph interpretation above. An arrow \(I\to s\) has coefficient \(h+1\ge1\), by (9.3). An arrow \(s\otimes s\to s\) with canonical multiplication partition has coefficient \(h\ge0\). Their coefficients cannot sum to zero in \(\mathbb Z\), as the unit law requires.

Therefore the source has no special commutative Frobenius structure on \(s\). An isomorphism to any allowed target would transport its canonical structure back to such a source structure. No such isomorphism exists.

This proves that full generation cannot be inferred from target scalar invertibility, faithfulness, correct universal grading, the scalar product decomposition, or completeness after stripping detached vertices. The cone algorithm does distinguish the example: at the empty boundary, (9.3) gives exactly the pure scalar image \(L=\mathbb N\subset\mathbb Z\). Its closed cone is \(\mathbb R_{\ge0}\), not \(\mathbb R\), so Section 8.7 rejects it.

## 10. Exact diagram membership is undecidable

**Theorem.** There is no algorithm that, given a finite set of explicit diagrams in an allowed target and another explicit diagram, decides whether the latter belongs to the generated symmetric monoidal subcategory. This remains true with no labelled boxes and with scalar group \(\mathbb Z^2\).

Reduce from halting of a two-counter machine [5, Theorem 6]. Use instructions that increment a counter and jump, or test a counter for zero and otherwise decrement it, with specified successor states. A fixed initial counter value can be installed by finitely many initial increments. Append cleanup loops that decrement each counter to zero before entering the final halt state. Thus it suffices to use initial and final counter values zero.

Choose counter sorts \(s,t\), auxiliary sorts \(u,v\), one control sort \(q_i\) for each machine state, and a halt-flag sort \(h\). Impose the finite scalar presentation

\[
d_s+d_u=0,\qquad d_t+d_v=0,\qquad d_{q_i}=0\ (\text{all }i),\qquad d_h=0.
\tag{10.1}
\]

This scalar monoid is \(\mathbb Z^2\), with \(d_s,d_t\) its basis and \(d_u,d_v\) their negatives. No generator below has a wire of sort \(u\) or \(v\). In particular, no independent pure scalar correction is supplied.

Represent counter value \(k\) operationally by one live vertex of its counter sort incident to \(k+1\) wires. Use the following finite diagram generators:

- A start generator \(I\to q_0\otimes s\otimes t\), with three separate boundary vertices and scalar coefficient \(-d_s-d_t\), represented by one detached \(u\)-vertex and one detached \(v\)-vertex.
- For an increment of counter \(s\), a generator \(q_i\otimes s\to q_j\otimes s^2\). Its three counter positions are incident to one vertex. Its input control position and output control position have separate vertices. The scalar coefficient is zero. Use the analogous generator for \(t\).
- For the nonzero branch that decrements \(s\), a generator \(q_i\otimes s^2\to q_j\otimes s\), again with all three counter positions incident to one vertex and coefficient zero.
- For the zero branch on \(s\), a generator \(q_i\otimes s\to q_k\otimes s\) whose input counter vertex and output counter vertex are distinct. Give it coefficient \(-d_s\), represented by one detached \(u\)-vertex. The \(t\)-version uses \(-d_t\).
- A halt generator \(q_H\otimes s\otimes t\to h\), with all four positions at separate vertices and coefficient zero.

Unchanged counter wires pass through identities. No generator consumes an \(h\)-wire. The queried diagram is the canonical singleton \(\eta_h:I\to h\) with scalar coefficient zero.

Every term \(I\to h\) uses exactly one start and exactly one halt. Indeed, each ordinary transition consumes one control wire and produces one; start creates one; halt consumes one and creates one \(h\)-wire; and no operation consumes \(h\). Every control wire lies on a single causal control chain. The target has one flag and no residual control boundary, so conservation forces one start and one halt.

For a counter sort, let \(B\) count newly introduced counter vertices, let \(D\) count counter vertices that eventually become detached, and let \(J\) count identifications of previously distinct live counter vertices. A new counter vertex is introduced only by the start or a zero-branch generator. The only possible identification is at a decrement generator. All counter wires disappear from the final boundary. Tracking the live-vertex count therefore gives

\[
D=B-J.
\tag{10.2}
\]

Every birth was assigned coefficient \(-d_s\), and every final detached counter vertex contributes \(d_s\). Hence the counter coordinate of the whole scalar coefficient is

\[
D-B=-J.
\tag{10.3}
\]

The two integer coordinates are independent. Equality to the requested zero-coefficient diagram forces \(J_s=J_t=0\): no decrement may identify two previously distinct counter vertices.

Under that condition, increment preserves the number of live counter vertices. Decrement uses two wires of one vertex and leaves one, so it also preserves the number. A zero branch applied to a singleton vertex deletes that vertex and introduces a fresh singleton, preserving the number. A zero branch applied to a vertex with more than one live wire leaves the old vertex live and introduces a new one, increasing the number by one.

Each counter starts with one live vertex. After the start, only the unique halt can decrease its live-vertex count, and the halt deletes only one wire, eliminating at most one vertex. The final boundary has no counter wires. Consequently no false zero test can have occurred. There was one live vertex per counter throughout the control computation, and its wire multiplicity minus one follows the specified machine counter exactly. The term therefore determines a valid halting run.

Conversely, a valid halting run, including the appended cleanup loops, gives a term with no mergers and exactly one final \(h\)-vertex. Equations (10.2)–(10.3) give scalar coefficient zero. The queried diagram is generated exactly when the machine halts. This proves the theorem. ∎

This does **not** contradict the Q38 decision procedure. The membership construction does not provide either of the following reductions:

1. The construction supplies a finite generating set of an explicitly interpreted diagram subcategory. It does not supply a finite presentation of that image. Equality of its diagrams is computable, but a uniformly computed finite kernel presentation has not been constructed.
2. Membership of one diagram is different from generation of the entire target. No reduction from the membership theorem to Q38 recognition has been proved.

The free symmetric monoidal presentation on these generators has a decidable word problem, but its graph interpretation is not thereby faithful. Using that free presentation as the source would not establish the required reduction. Nor does adding operations guarded by an \(h\)-wire repair the argument: an erroneous halt state with a nonzero unit coefficient could unlock scalar inverses that subsequently cancel its error.

Thus arbitrary exact membership cannot be used as a general subroutine. Section 8 instead decides full generation directly, without deciding membership in every proper generated subcategory. After full generation has been established, enumeration of the finitely many required generator preimages is guaranteed to terminate.

## 11. Controls from the request

The affirmative controls have explicit witnesses.

- The ordinary one-sort Frobenius presentation with \(d=1_I\) is \(H_{\varnothing,R}\) for \(R=\langle 1=0\rangle\) on \(\mathbb N\). Use the named structural maps in both translations.
- If the presentation adds a name for a composite, map that name to the composite graph and use its defining equation for the source round trip.
- The parity control is \(R=\langle2=0\rangle\). Its two scalar classes are separated by reduction modulo two; stripped incidence is unaffected.
- Bare permutation wiring on a nonempty set of sorts fails the additive test: its universal additive monoid is zero, so its unit group cannot map isomorphically onto \(\mathbb Z^S\). It also has no arrow \(I\to s\), while every allowed target has its canonical unit.
- Labelled zero-port boxes retain their nonnegative edge-count coordinates throughout the construction.

For an explicit illustration of the prohibition on cancelling process contexts, take a one-sort Frobenius presentation, a zero-port label \(b\), and the additional equation \(b\otimes d=b\). Boundary partitions and the number of \(b\)-edges remain exact. When at least one \(b\) is present, detached counts are ignored; when no \(b\) is present, they remain exact. This supplies a direct equality algorithm. The equation does not imply \(d=1_I\). In the scalar construction it gives \(t_b+d=t_b\); the required \(\beta_b\) cannot be cancellative unless the corresponding pure scalar equality already holds. Thus the product test preserves the distinction demanded by Q38.

## 12. Complete recognition algorithm, correctness, and output

Let the input be the finite typed presentation \(P\), together with the promised total equality program for \(C_P\).

**Phase A: compute the finite candidate list.**

1. Compute \(A(P)\) and decide whether it has the required form \(\mathbb Z^S\times\mathbb N^B\) over the specified boundary-flow map, using Section 2. Reject if it does not.
2. Compute the edge-count vectors \(n_i\). Enumerate the finitely many typed signatures allowed by the port bounds of Section 3, and the finitely many stripped generator assignments for each signature.
3. For each assignment, compare the stripped images of the defining source equations. Discard any failure.
4. Form \(T_D\), compute the restricted dimension congruence \(R_D\) with a finite presentation, and decide the product-splitting condition of Section 5. Discard any failure.
5. For each successful splitting, retain the explicit functor \(F_D:C_P\to H_{B,R_D}\). One splitting per stripped assignment suffices by Section 7.

This phase terminates and produces a finite list. Sections 2–7 prove that an allowed isomorphism exists if and only if at least one retained functor is an isomorphism.

**Phase B: decide each candidate.**

6. Apply the full-generation algorithm of Section 8.8 to the finite list of diagrams \(F_D(g_i)\). Discard the candidate if they do not generate the entire target.
7. For a surjective candidate, enumerate well-typed source terms and evaluate their target images until a preimage has been found for every bare target box and every canonical \(\eta_s,\mu_s,\delta_s,\epsilon_s\). Surjectivity proves that all of these finite searches terminate.
8. Substitute these preimages into the target's finitely many SCFA equations and the finite pure-scalar equations \(R_D\). Use the supplied source equality program to check all equations. Scalar relations are checked as equalities of arrows \(I\to I\), without cancellation of any process context.
9. Express each diagram \(F_D(g_i)\) using the canonical target generators, apply the proposed inverse substitution, and use the source equality program to check that the result equals \(g_i\).
10. Accept the first candidate passing these checks. If every candidate is discarded or fails a check, reject.

**Termination.** Phase A uses finite enumeration, effective Presburger arithmetic, integer linear algebra, and an enumeration whose stopping condition is guaranteed by finite generation of congruences on \(\mathbb N^S\). Phase B's full-generation tests use finitely many ordinary Petri-net reachability tests, effective context-free Parikh constructions, Presburger operations, and rational polyhedral cone tests. The only unbounded term searches are performed after surjectivity has been proved, so they terminate. Every source equality query terminates by the input promise. The candidate list is finite. Hence the whole algorithm terminates on every promised input.

**Soundness.** A passing inverse substitution respects every defining target relation by step 8, so it defines a symmetric monoidal functor \(G:H_{B,R_D}\to C_P\). Step 7 gives \(F_DG=\operatorname{id}\) on target generators and therefore on all arrows. Step 9 gives \(GF_D=\operatorname{id}\) on source generators and therefore on all arrows. Both functors fix the wire sorts and the built-in symmetries. Thus acceptance gives precisely the isomorphism required by Q38.

**Completeness.** If any allowed isomorphism exists, Sections 2–7 retain a candidate differing from it only by a target scalar-twist automorphism. That candidate is an isomorphism and therefore passes the full-generation test. Its generator preimages are unique as source arrows. They satisfy every target equation and source round trip, so steps 8–9 pass. The algorithm accepts.

**Returned data.** On acceptance return the retained finite typed signature \(B\), the computed finite list generating \(R_D\), the explicit diagrams \(F_D(g_i)\), and the enumerated preimage terms for every box and every canonical Frobenius map. The preceding soundness proof verifies the two translations as inverse functors. No scalar convention was assumed in advance.

This proves the requested endpoint. The equality-program promise is used specifically in the finite inverse checks, not as an oracle for a hidden membership problem. Generic undecidability claims about presented algebraic structures would not replace that analysis; for comparison, supplied word-problem algorithms also change the free-group recognition problem [3, Corollary 4.3].

## 13. Executable verification of the counterexample

The accompanying `Q38-counterexample-check.py` implements exact diagram evaluation and the equality algorithm proved in Section 9. Run it with Python 3:

```sh
python3 Q38-counterexample-check.py
```

The verified output is:

```text
PASS: 22 defining equations
PASS: identity laws on 161 normal forms
PASS: 3000 composition, associativity, and nonnegative-exponent checks
These finite checks supplement, and do not replace, the proof in Section 9.
```

The program supplies a complete evaluator for well-typed finite terms in the counterexample presentation. The general recognition algorithm is specified and proved terminating in Section 12; this accompanying program verifies the concrete example rather than implementing the Petri-net and effective-Parikh decision procedures.

## References

1. Brendan Fong and David I. Spivak, *Hypergraph Categories*, 2019 version. [arXiv:1806.08304](https://arxiv.org/abs/1806.08304).
2. Mikołaj Bojańczyk and Piotr Hoffman, *Reachability in Unions of Commutative Rewriting Systems Is Decidable*, STACS 2007, pp. 622–633, Theorem 6; citing M. A. Taiclin, *Algorithmic problems for commutative semigroups*, Soviet Mathematics Doklady 9(1), 1968, pp. 201–204. [Author PDF](https://www.mimuw.edu.pl/~bojan/upload/confstacsBojanczykH07.pdf).
3. Daniel Groves and Henry Wilton, *Enumerating limit groups*, Groups, Geometry, and Dynamics 3, 2009, pp. 389–399, Corollary 4.3. [arXiv:0704.0989](https://arxiv.org/abs/0704.0989).
4. Ernst W. Mayr, *An Algorithm for the General Petri Net Reachability Problem*, SIAM Journal on Computing 13(3), 1984, pp. 441–460. [DOI:10.1137/0213029](https://doi.org/10.1137/0213029).
5. Andrej Dudenhefner, *Certified Decision Procedures for Two-Counter Machines*, FSCD 2022, LIPIcs 228, article 16, Theorem 6. [DOI:10.4230/LIPIcs.FSCD.2022.16](https://doi.org/10.4230/LIPIcs.FSCD.2022.16).
6. Javier Esparza, Pierre Ganty, Stefan Kiefer, and Michael Luttenberger, *Parikh's Theorem: A simple and direct automaton construction*, Information Processing Letters 111(12), 2011, pp. 614–619. [arXiv:1006.3825](https://arxiv.org/abs/1006.3825); [author PDF](https://archive.model.in.tum.de/um/bibdb/esparza/IPL11.pdf).

The references supply the stated background framework and external algorithmic theorems. The finite candidate reduction, generation algorithms, cone argument, counterexample, and recognition proof are given above; the references are not cited as having solved Q38.
