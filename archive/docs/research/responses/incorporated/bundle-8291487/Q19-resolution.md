# Q19 — Jointly faithful partial convex permutation displays

## 1. Classification

Let \(H=([n],E)\) be a finite connected simple graph. An **ordered partition** is a sequence

\[
\mathcal B=(B_1,\ldots,B_r)
\]

of nonempty, pairwise disjoint sets with union \([n]\). Associate to it the spanning graph

\[
Q_{\mathcal B}
=\bigcup_{j=1}^{r-1}K_{B_j,B_{j+1}}.
\tag{1}
\]

Thus two positions are adjacent in \(Q_{\mathcal B}\) exactly when their block indices differ by one. There are no edges within a block or between nonconsecutive blocks. The one-block partition gives the empty graph.

Call \(\mathcal B\) **admissible for \(H\)** when \(Q_{\mathcal B}\subseteq H\), and let \(\mathcal A(H)\) be the set of all these ordered partitions.

**Theorem.** The synchronized convex views in the request exist if and only if both conditions below hold:

1. **Edge coverage:** every edge of \(H\) joins consecutive blocks in at least one partition in \(\mathcal A(H)\).
2. **Position separation:** for every distinct positions \(u,v\), at least one partition in \(\mathcal A(H)\) assigns them to different blocks.

Equivalently,

\[
\boxed{
\bigcup_{\mathcal B\in\mathcal A(H)}E(Q_{\mathcal B})=E(H),
\qquad
\bigcap_{\mathcal B\in\mathcal A(H)}
\{(u,v):u,v\text{ belong to the same block of }\mathcal B\}
=\{(u,u):u\in[n]\}.
}
\tag{2}
\]

This is a graph criterion: it quantifies only over ordered partitions of the named positions and tests specified adjacencies. It has no geometric feasibility variable. Its group formulation uses only the explicit Young subgroups

\[
K_{\mathcal B}=\prod_{j=1}^{r}S_{B_j}
\quad\text{and executable sets}\quad
T_{\mathcal B}=\{(uv):\{u,v\}\in E(Q_{\mathcal B})\}.
\tag{3}
\]

Consequently, **whenever any admissible family exists, an admissible family of coordinate-permutation orbit polytopes exists**. This assertion concerns the existence of a family. Individual admissible views can have stabilizers that are not Young subgroups; explicit examples appear in Appendix A.6.

For \(n\ge2\), at most \(|E(H)|+n-1\) views are needed. Every nonconstant constructed view has dimension \(n-1\). For \(n=1\), one point suffices.

The necessity proof below is computer assisted only in fixed, explicitly bounded cases. The graph criterion itself applies uniformly to all \(n\). The accompanying verification package supplies the finite enumerations and two rational matrix certificates; it leaves no convex-realization question undecided.

## 2. Explicit construction and verification of all three requirements

For an admissible ordered partition \(\mathcal B\), set

\[
a_i=j\quad(i\in B_j),
\qquad
P_{\mathcal B}=\operatorname{conv}\{\sigma a:\sigma\in S_n\},
\qquad
\pi_{\mathcal B}(\sigma)=\sigma a.
\tag{4}
\]

The coordinate convention is

\[
(\sigma a)_\ell=a_{\sigma^{-1}(\ell)}.
\tag{5}
\]

Coordinates are indexed by labels, and the entry at label \(\sigma(i)\) is the level assigned to position \(i\). Relabelling by \(g\) permutes coordinates and gives \(g\pi(\sigma)=\pi(g\sigma)\). Subtracting the mean of the entries places the polytope in the usual standard space \(\sum x_i=0\) without changing any edge or stabilizer.

Every distinct orbit vector is a vertex. All have the same Euclidean norm, and the functional \(x\mapsto\langle v,x\rangle\) uniquely maximizes at an orbit vector \(v\), by the strict equality case of Cauchy–Schwarz.

### 2.1 Exactly the permitted gestures

The edges at \(a\) are exactly

\[
a\longleftrightarrow(uv)a,
\qquad u\in B_j,\ v\in B_{j+1}.
\tag{6}
\]

Here is a proof that also excludes additional edges. Maximizing \(c\cdot\sigma a\) assigns increasing values of \(a\) to increasing coefficients of \(c\): exchanging a wrongly ordered pair strictly increases the value. Within a tie block of coefficients, the assigned multiset of values can be permuted freely. If that multiset is nonconstant and the tie block has \(q\) positions, its permutation polytope has dimension \(q-1\): exchanging two unequal values gives coordinate differences, and these span the sum-zero subspace on those positions. The maximizing face is a Cartesian product over coefficient tie blocks.

A one-dimensional maximizing face therefore has exactly one nonconstant coefficient tie block, of size two. Its two unequal values must be consecutive distinct levels. Otherwise every position assigned an intermediate value must have the same tied coefficient, giving a tie block of size at least three. Conversely, for any chosen positions in consecutive levels, order coefficients strictly except for a tie on those two positions, placing them at the boundary between the two levels. Exactly the two vectors in (6) maximize. This proves (6).

An unequal-value swap changes exactly its two coordinate entries. Thus no other transposition has the same nonstationary image. Since \(Q_{\mathcal B}\subseteq H\), every edge gesture has exactly one legal transposition. This remains true at every state by equivariance. A within-block swap is stationary. A swap between nonconsecutive levels leads across a nonedge, which the request explicitly permits when recomputing other views.

### 2.2 Joint faithfulness

The stabilizer of \(a\) is exactly \(K_{\mathcal B}\) in (3). For a family of partitions, states \(\sigma,\tau\) have the same tuple precisely when \(\tau^{-1}\sigma\) belongs to the intersection of these stabilizers.

That intersection is trivial exactly when the partitions separate every pair of positions. If \(u,v\) remain in the same block of every partition, \((uv)\) belongs to every stabilizer. Conversely, if \(g\) preserves every block of every partition, then \(i\) and \(g(i)\) belong to the same block in every partition; separation forces \(g(i)=i\) for each \(i\).

Condition (2) therefore proves joint faithfulness. Its edge-coverage part, together with (6), proves that every legal swap executes in at least one view. This verifies all three requirements.

To obtain the stated view bound, choose one witness partition for each edge. If their common block equivalence is not yet equality, add a partition separating two positions still equivalent. Each addition strictly increases the number of equivalence classes, so at most \(n-1\) additions suffice.

## 3. Controls, positive constructions, and negative examples

### 3.1 Injective views

A coordinate view is injective exactly when every block is a singleton. Its executable graph (1) is then a Hamiltonian path. The single-display theorem gives the same conclusion for arbitrary injective views; it also follows from Appendix A.8 with trivial stabilizer and the edge calculation above. Hence requiring every view to be injective gives exactly the stated control:

\[
H\text{ is a union of Hamiltonian paths.}
\]

### 3.2 Complete graph and the position simplices

For \(H=K_n\), take \(\mathcal B_i=(\{i\},[n]\setminus\{i\})\), omitting the empty block when \(n=1\). After an affine rescaling, (4) is the simplex view

\[
\pi_i(\sigma)=e_{\sigma(i)}.
\]

Its executable graph is the star centered at \(i\). From state \(\sigma\), the simplex edge to label \(b\ne\sigma(i)\) corresponds to the unique swap \((i,\sigma^{-1}(b))\). The tuple records the label at every position.

### 3.3 The four-position star, and every larger star

Let \(c\) be the center and \(L\) its leaves. For each \(i\in L\), use

\[
\mathcal B_i=(\{i\},\{c\},L\setminus\{i\}),
\tag{7}
\]

again omitting an empty endpoint block. Formula (1) gives exactly the star edges. With three nonempty blocks, use levels \(-1,0,+1\) instead of \(1,2,3\). These are exactly the benchmark polytopes. The \(-1\) coordinate identifies \(\sigma(i)\), so the leaf views determine every leaf label and then the center label. In particular, \(K_{1,3}\) satisfies the criterion despite having no Hamiltonian path.

### 3.4 A broader positive class

Suppose \([n]=A\sqcup B\), both nonempty, and every edge between \(A\) and \(B\) belongs to \(H\). The two-block partition \((A,B)\) executes all such edges. Partitions

\[
(\{a\},B,A\setminus\{a\})\quad(a\in A),
\qquad
(\{b\},A,B\setminus\{b\})\quad(b\in B)
\]

separate all positions; omit empty endpoint blocks. For an additional edge \(uv\) within \(A\), use

\[
(A\setminus\{u,v\},B,\{u\},\{v\}),
\]

omitting an empty first block. It executes \(uv\) and uses only other legal cross edges. Use the analogous partition for an edge within \(B\). Thus every graph with such a complete bipartite spanning subgraph is positive. A universal vertex is the case \(|A|=1\).

### 3.5 Trees: exactly paths and stars

If \(H\) is a tree and a nonconstant partition is admissible, \(Q_{\mathcal B}\) is connected and spanning, so it must equal \(H\). An internal block with two vertices creates a four-cycle using those vertices and one vertex from each adjacent block. Two adjacent blocks of size at least two also create a four-cycle. Consequently, except for a star, every such partition has singleton internal blocks and may have larger blocks only at the two ends. The resulting tree is a path whose first and last internal vertices may each have several pendant leaves.

If such a tree is neither a path nor a star, at least one of these leaf sets has size at least two. In every partition realizing the same nonstar tree, leaves with that parent must belong to the same endpoint block. Indeed, a leaf must be in an endpoint block adjacent to a singleton parent block; placing two leaves with the same parent at opposite ends would force exactly three blocks and a star. Thus these leaves can never be separated. Trees with no such partition fail edge coverage. Together with (7), this proves

\[
\boxed{\text{A tree admits the required family exactly when it is a path or a star.}}
\tag{8}
\]

The five-position tree with edges \(ca,cb,cx,xy\) is a concrete negative example. The ordered partition \((\{a,b\},\{c\},\{x\},\{y\})\) covers all edges, but every admissible nonconstant partition identifies \(a\) and \(b\).

Edge coverage is a separate restriction. Take the seven-position path \(0-1-2-3-4-5-6\) and add edge \(15\). Every \(Q_{\mathcal B}\) is bipartite. Since the only cycle in \(H\) has length five, a nonconstant admissible \(Q_{\mathcal B}\) must be a spanning tree obtained by deleting one cycle edge. If the deleted edge is \(12\) or \(23\), vertex 5 has degree three and only one leaf neighbor. If the deleted edge is \(34\) or \(45\), vertex 1 has that property. A tree of the form \(Q_{\mathcal B}\) cannot have such a vertex, by the preceding paragraph. Deleting \(15\) gives the original path. Thus the only nonconstant admissible partitions are that singleton path order and its reverse. They separate all positions but never execute \(15\). Adding an edge can therefore turn a positive graph into a negative graph.

## 4. Necessity: reduction from arbitrary orbit polytopes

We prove the contrapositive: assume the ordered-partition criterion fails. We must exclude every possible family, allowing arbitrary real dimensions and stabilizers.

Translate the barycenter of each view to zero and average an inner product over \(S_n\). A nonconstant view has the form \(P=\operatorname{conv}(S_np)\) in its affine direction representation \(V\). Let

\[
K=\operatorname{Stab}(p),\qquad
T=\{s\in S_H:p\sim sp\},\qquad
d=\dim V,\quad q=|T|.
\]

Uniqueness identifies its neighbors with the distinct vectors \(sp\), \(s\in T\). Appendix A proves the following facts without restrictions on \(K\):

* The incident edge directions generate the tangent cone, so \(d\le q\le |E(H)|\).
* Polytope-graph connectivity gives \(S_n=\langle T\rangle K\). If \(K\) is intransitive on positions, the graph of \(T\) is connected.
* No irreducible summand can occur twice. For two isomorphic summands with base projections \(a,b\), the nonzero functional \(\langle b,x\rangle-\langle a,y\rangle\) annihilates every transposition edge direction, a contradiction.
* A sign summand forces a segment. For connected \(H\) and \(n\ge3\), all legal transpositions then reach the same neighbor, violating uniqueness.
* The standard and signed-standard summands cannot coexist. A sole signed-standard direction representation is impossible for \(n\ge5\).
* If an edge-flipping involution has negative eigenspace dimension \(r\), the vertex degree is at least \(2r-1\).

There is no trivial summand: the orbit spans \(V\) and its barycenter is zero.

The standard representation produces precisely (4), with equality blocks ordered by their coordinate values. Therefore, if all nonconstant views of a proposed family are standard, joint faithfulness and edge coverage imply (2), contradicting our assumption.

## 5. All graphs on at least nine positions

Two elementary bounds meet at the same threshold:

\[
b(n)=\frac{n(n-3)}2.
\]

**Graph bound.** For \(n\ge9\), every connected graph with at least \(b(n)\) edges is a union of Hamiltonian paths. Appendix B proves this using the Hamiltonian closure argument. When the minimum degree is at least two, the closure must be complete. A pendant vertex reduces the problem to a graph missing at most two edges, where a prescribed-edge contraction constructs the required path.

**Representation bound.** For \(n\ge9\), every irreducible real \(S_n\)-representation other than the trivial, sign, standard, and signed-standard representations has dimension at least \(b(n)\). Appendix C proves the bound by the branching rule, with the cases \(n=9,10\) checked exactly by the hook-length formula. The accompanying code also verifies the relevant character tables. No asymptotic approximation is used.

Since \(H\) fails (2), the graph bound gives \(|E(H)|<b(n)\). The valency bound then excludes every irreducible beyond the four listed ones. The general lemmas exclude the trivial and sign directions, repeated summands, simultaneous standard and signed-standard summands, and signed-standard alone. Every nonconstant view must therefore be standard. This proves necessity for every \(n\ge9\).

## 6. The remaining finite sizes

For \(n\le4\), every connected graph is positive. At \(n=4\), a vertex of degree three is universal; otherwise a connected graph is a path or a cycle. The constructions in Section 3 apply. The smaller cases follow directly.

For five through eight positions, `verify_all_labelled_graphs.cpp` evaluates (2) on every labelled graph. Its exact results, together with `verify_small_representations.py`, are:

| \(n\) | Largest edge count of a connected graph failing (2) | Smallest irreducible dimension beyond trivial, sign, standard, signed standard |
|---:|---:|---:|
| 5 | 4 | 5 |
| 6 | 7 | 5: two outer-automorphism exceptions; the next dimension is 9 |
| 7 | 11 | 14 |
| 8 | 16 | 14: shapes \((4,4)\) and \((2,2,2,2)\); the next dimension is 20 |

The graph check visits all \(2^{\binom n2}\) labelled graphs. It enumerates every ordered partition, records its consecutive-block edge set and its separated pairs, and takes subset unions. The algorithm and its correctness are described in Appendix D. The table therefore does not depend on an external graph catalogue.

For \(n=5,7\), the preceding dimension argument already forces every view to be standard.

### 6.1 Six positions

The two extra five-dimensional representations are the standard and signed-standard representations precomposed with an outer automorphism of \(S_6\). An outer automorphism sends transpositions to fixed-point-free involutions of type \((2,2,2)\), and it preserves parity. This identification is recorded in [3, Section 2.1] and independently checked by the character calculations in the package.

Appendix A.5 proves:

* An outer-standard view has two coordinate levels with odd multiplicities. The possibilities are \((1,5)\), a simplex of degree five, and \((3,3)\), a hypersimplex of degree nine.
* An outer-signed-standard view is impossible. The proof separately treats repeated coordinates, distinct asymmetric coordinates, and distinct symmetric coordinates.

Degree nine exceeds the seven-edge bound. In the simplex case every legal transposition moves to a neighbor, so uniqueness forces exactly five legal edges. The graph is then a tree, and its five edges must select one member from each of the five perfect matchings in a one-factorization of \(K_6\).

There are six such factorizations. The exact checks construct them, verify their transitive \(S_6\)-action, and test every negative six-position tree. Only the tree with three arms of lengths \(2,2,1\) admits any outer-simplex view, and it admits exactly one stabilizer of this type. That stabilizer has order \(6!/6=120\).

This tree has no nonconstant standard view: its degree-three vertex has only one leaf neighbor, so it is not a tree of the form \(Q_{\mathcal B}\) classified in Section 3.5. Thus every nonconstant view available for this tree has the same order-120 stabilizer. Their intersection is nontrivial. No jointly faithful family exists. All other graphs failing (2) have only standard views and were already excluded.

### 6.2 Eight positions

Only the two fourteen-dimensional exceptions remain. A transposition has trace \(-4\) on shape \((2,2,2,2)\), so its negative eigenspace has dimension nine. The edge-flip bound requires degree at least seventeen, exceeding \(|E(H)|\le16\). This excludes that representation.

For shape \((4,4)\), dimension requires at least fourteen executable swaps. The graph enumeration proves that every graph still under consideration has exactly two leaves. There are seventeen isomorphism classes, with labelled counts 96,600, 13,440, and 840 at edge counts fourteen, fifteen, and sixteen.

Appendix D gives the complete remaining reduction:

1. A transitive stabilizer can have at most thirteen executable neighbors when the legal graph has a leaf. The exact transposition-coset bound is checked on all fifty transitive permutation groups of degree eight.
2. For an intransitive stabilizer, the executable graph is connected. The two leaves are either individually fixed or constitute one two-element orbit. With a common parent the stabilizer is a subgroup of \(S_2\times S_5\); with distinct parents it is a subgroup of the diagonal leaf-and-parent swap times \(S_4\).
3. Exact enumeration of the 535 and 98 subgroups of these two fixed groups, followed by necessary character, coset, and stabilizer tests, leaves only ten subgroup instances and twenty-one executable-set instances. Every one is explicitly relabelled to
   \[
   K_D=\langle(34)(56)\rangle
   \quad\text{or}\quad
   K_T=\langle(01)(34)(56)\rangle
   \]
   on positions numbered \(0,\ldots,7\).
4. The two rational matrix certificates in Appendix E exclude these last stabilizers for every permitted choice of positive edge weights.

The last step uses the invariant negative Hessian of the polar volume. Izmestiev's theorem makes the direction representation the **entire** first positive eigenspace of a weighted Laplacian on \(S_8/K\). The certificates show that a standard \(K\)-fixed vector has a Rayleigh quotient no greater than the fourteen-dimensional coordinate eigenvalue. Its matrix coefficients give a seven-dimensional standard eigensubmodule on the same vertex set. A smaller eigenvalue contradicts minimality; equality contradicts the assertion that the full eigenspace is the fourteen-dimensional nonstandard module. Appendix E verifies the equality case as well as the strict case. [1]

Young stabilizers in the finite reduction are excluded by Appendix A.8: add a sufficiently large positive sum of the within-block transposition Laplacians. Its kernel is precisely the right-\(K\)-invariant function space, so the quotient's entire first eigenspace becomes the entire first eigenspace on the regular representation. The interchange-process eigenspace theorem then forces the ordinary standard representation. [2]

This exhausts all possibilities at \(n=8\). Every nonconstant view on a graph failing (2) is standard, except for the already excluded six-position family case. Necessity is proved, and the construction in Section 2 proves sufficiency.

## 7. Reproducing the finite proof

The companion archive `Q19-verification.zip` includes this complete resolution and all verification sources and certificates. Run `python run_verification.py` from the extracted directory. It requires Python with SymPy, a C++20 compiler, and GAP with the TransGrp package. The graph enumeration's largest array is exactly 2 GiB; the other checks are much smaller. The runner stops on any failed command or missing final verification marker and records its outputs in `verification-output/`.

The verification is divided by mathematical claim:

| File | Claim checked |
|---|---|
| `verify_small_representations.py` | Hook dimensions, exact character tables, branching, and the small representation exceptions |
| `verify_s6_factorizations.py` | The six one-factorizations, their outer permutation action, and distinct stabilizers |
| `verify_all_labelled_graphs.cpp` | Criterion (2) on every labelled graph for \(5\le n\le8\), including the six-position exceptional-tree test |
| `verify_transitive8_leaf_bound.g` | The thirteen-neighbor bound for every transitive degree-eight stabilizer |
| `filter_n8_intransitive.py` | Complete enumeration and necessary filters in the two intransitive ambient groups |
| `verify_n8_finite_cases.py` | Completeness of the seventeen graph representatives and explicit relabelling of every residual case |
| `verify_n8_frame_certificates.py` | Both rational operator certificates, using exact rank and positive principal determinants |

The exact certificate matrices have the following positive-semidefinite ranks, listed as covariance matrix, Gram slack, and energy slacks:

| Certificate | Ranks |
|---|---|
| Double transposition | 13, 7, 3, 3, 5, 5, 4, 4, 4, 4 |
| Triple transposition | 13, 6, 5, 5, 5, 3, 3, 4, 4 |

All these checks passed. The final verification uses integer and rational arithmetic. Numerical optimization was used to discover the two certificates; no numerical optimization result is a premise of the proof.

## References

1. Ivan Izmestiev, *The Colin de Verdière number and graphs of polytopes*, arXiv:0704.0349v3, Theorem 2.4 and its proof. [Versioned paper](https://arxiv.org/html/0704.0349v3).
2. Dennis Belotserkovskiy and Joe P. Chen, *Uniqueness of the second eigenspace of the interchange process*, arXiv:2511.03402v2, Theorem 2.4 and Corollary 2.5. Its Proposition 2.1 and branching discussion also state the symmetric-group representation conventions used here. [Versioned paper](https://arxiv.org/html/2511.03402v2).
3. Mark Wildon, *Labelling the character tables of symmetric and alternating groups*, Section 2.1, for the action of the outer automorphism of \(S_6\). [Author's paper](https://www.ma.rhul.ac.uk/~uvah099/Maths/labels.pdf).
4. GAP, *Reference Manual*, Group Libraries and the TransGrp package documentation. The fifty transitive groups of degree eight are used only in the fixed finite check in Appendix D. [Official documentation](https://docs.gap-system.org/doc/ref/chap50_mj.html).
5. The request's prior single-display resolution, used as a control; its needed rigidity conclusion is also derived in Appendix A.8. [Q17 resolution](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/3d54105519f5aef350a2e049bfa0ba083cbcd1a7/docs/research/responses/pending/Q17-resolution.md).

---

# Appendix A. General convex and representation lemmas

## A.1. Setup and elementary reductions

Let `G = S_n`, let `P = conv(G p)` be translated by its vertex barycenter, and take its affine direction space `V` with a `G`-invariant inner product. Thus `0` lies in the interior of `P` relative to `V`, `G p` is exactly the vertex set, and its linear span is `V`. Write

\[
K=\{g:g p=p\},\qquad
T=\{s\in S_H:p\sim s p\}.
\]

The gesture condition says that the neighbors of `p` are exactly the distinct points `s p`, `s in T`, and each such neighbor has exactly one preimage in the full legal set `S_H`. In particular the valency is `m=|T|`, and `dim V <= m`.

The tangent cone at a vertex is generated by its incident edge directions:

\[
\operatorname{cone}(P-p)=\operatorname{cone}\{s p-p:s\in T\}.
\tag{1}
\]

There is no trivial irreducible summand in `V`: the projection of `p` to such a summand is its group average, which is zero, whereas the orbit of `p` spans `V`. A view of dimension zero is a point and has `K=G`; assertions below about nontrivial views exclude that case.

### Lemma A.1.1. Connectivity gives `G = <T> K`.

Every path from `p` in the polytope graph can be lifted step by step to a word in `T`: after reaching `g p`, its neighbors are `g s p`, `s in T`. The graph is connected. Hence every orbit point is `h p` for some `h in <T>`, and `G=<T>K`.

### Lemma A.1.2. Intransitive `K` forces the position graph of `T` to be connected.

Let `A` be a nonempty proper orbit of `K` on `[n]`, and let `a` be its indicator vector. Since `K` fixes `a`, Lemma A.1.1 gives

\[
S_n a=\langle T\rangle a.
\]

If the position graph of `T` had a proper connected component `C`, the right side would preserve the sum of coordinates on `C`. The left side consists of all indicator vectors of subsets of size `|A|`, and that sum is not constant for a nonempty proper `C`. Contradiction.

The same proof works whenever the coordinate representation has a nonzero standard projection `a`: `K` fixes `a`, and a proper `T`-component would force the sum over that component to be constant on all permutations of `a`. Swapping two coordinates, one in that component and one outside, would force all coordinates of `a` to agree. Their sum is zero, so `a=0`, a contradiction.

### Lemma A.1.3. No irreducible representation can appear twice.

It suffices to treat two isomorphic orthogonal summands `U`. Write the projection of `p` on them as `(a,b)` and define

\[
\ell(x,y)=\langle b,x\rangle-\langle a,y\rangle.
\]

The two vectors cannot both be zero because the orbit of `p` spans `V`, so `ell` is a nonzero functional on those summands. Every transposition has a self-adjoint orthogonal matrix. Consequently

\[
\ell(p)=0,
\qquad
\ell(s p)=\langle b,s a\rangle-\langle a,s b\rangle=0
\]

for every transposition `s`. Thus `ell` annihilates every incident edge direction, contrary to (1) and the full affine span. All real irreducible representations of `S_n` admit the orthogonal realization used here.

### Lemma A.1.4. A sign summand forces a segment.

Suppose the projection of `p` to a sign summand is `c != 0`. Every transposition-neighbor has sign coordinate `-c`. Therefore the sign coordinate of any nonzero positive combination of incident edge directions is `-2c` times a positive number. For any even `g`, the displacement `g p-p` has sign coordinate zero. By (1), it must be zero. Hence `A_n` fixes `p`, and the orbit has at most two points.

For connected `H` with `n>=3`, a nontrivial segment is inadmissible: all at least two legal transpositions lead to its unique other endpoint, violating uniqueness. Thus admissible nontrivial views for `n>=3` have no sign summand, even when other summands were initially permitted.

## A.2. Standard and sign-standard cannot coexist

This argument does not require the polar-Hessian theorem.

### Lemma A.2.1. Positive equilibrium weights exist.

Since `0` lies in the interior of `P`, `-p` lies in the interior of the full-dimensional tangent cone at `p`. An interior vector of a finitely generated full-dimensional cone is a positive linear combination of every extreme-ray generator: subtract a sufficiently small positive multiple of their sum, then express the remainder in the cone. Hence there are `c_s>0` such that

\[
\sum_{s\in T}c_s(I-\rho(s))p=p.
\tag{2}
\]

One may replace the right side by `lambda p`, with `lambda>0`, by scaling the weights.

### Lemma A.2.2. For `n>=4`, standard and sign-standard summands cannot both occur in an admissible coordinate representation.

Let their projections of `p` be `a,b` in

\[
W=\{x\in\mathbb R^n:\sum_i x_i=0\},
\]

both nonzero. Put

\[
C=\sum_{s\in T}c_s,
\qquad L=\sum_{s\in T}c_s(I-P_s),
\]

where `P_s` denotes ordinary coordinate permutation. Projecting (2), with right side `lambda p`, gives

\[
La=\lambda a,\qquad Lb=(2C-\lambda)b.
\tag{3}
\]

If `a` and `b` were orthogonal, the nonzero functional

\[
\ell(x,y)=\langle b,x\rangle+\langle a,y\rangle
\]

would vanish at `p` and all its transposition-neighbors, since the action on these two summands is `(P_s,-P_s)`. This contradicts (1). Thus `<a,b> != 0`. Self-adjointness in (3) now forces `lambda=C`.

The graph of `T` is connected by Lemma A.1.2's standard-projection variant. Thus the ordinary weighted graph Laplacian `L` has precisely `n-1` positive eigenvalues and has trace `2C`. If `a,b` were linearly independent, `C` would be an eigenvalue with multiplicity at least two. Those two eigenvalues already exhaust the trace, contradicting the existence of at least three positive eigenvalues for `n>=4`. Therefore `b=ka`, `k!=0`.

Project the entire polytope to these two summands and rescale the second one. Its even vertices lie in

\[
D_+=\{(x,x):x\in W\},
\]

and its odd vertices lie in the complementary subspace

\[
D_-=\{(x,-x):x\in W\}.
\]

Each parity orbit spans its subspace and has barycenter zero: `A_n` acts irreducibly on `W` for `n>=4`. For an elementary proof, its action on ordered distinct pairs of positions is transitive, so every commuting matrix on the coordinate permutation representation has one constant diagonal entry and one constant off-diagonal entry. An invariant subspace of `W` would have a commuting orthogonal projection; on `W` such a matrix is scalar, so that projection is either zero or identity. The projected polytope is therefore the free sum of the two parity-orbit polytopes. An edge of the even factor remains an exposed edge of this free sum: use an exposing functional on `D_+` and extend it by zero on `D_-`; its maximum is positive because zero is interior to the even factor.

The inverse image of this exposed edge is an exposed face of the original `P`, of positive dimension, all of whose vertices are even. Parity is well defined on the vertices, since an odd stabilizer element would have to fix both `a` and `-a`. Every edge of that positive-dimensional face joins even vertices, whereas every permitted transposition joins opposite parities. Contradiction.

For `n=3`, standard and sign-standard are isomorphic, so Lemma A.1.3 already excludes their coexistence.

## A.3. A single sign-standard summand is impossible for `n>=5`

### Lemma A.3.1.

Let `V=W` with `rho(g)=sgn(g)P_g`, and suppose every edge at `p` is a transposition edge. If `n>=5`, no nontrivial such orbit polytope exists.

Take an incident edge `[p,rho(s)p]`, `s=(ij)`, and average an exposing functional over the involution `rho(s)`. The averaged functional still exposes exactly this edge and belongs to

\[
\operatorname{Fix}(-P_s)=\mathbb R(e_i-e_j).
\]

Every even permutation supported on the other `n-2` coordinates fixes this functional, so it preserves the exposed edge. Every 3-cycle among those coordinates has odd order, and therefore fixes each of the two endpoints. Such 3-cycles generate `A_(n-2)`, which is transitive on those coordinates for `n>=5`. Consequently all coordinates of `p` outside `{i,j}` are equal.

If this holds for two distinct pairs `{i,j}` and `{k,l}`, their complements intersect because `n>=5`, so the two common values agree. All exceptional coordinates must lie in the intersection of the two pairs, which has at most one element. There are at least `n-1>=4` incident edges, by dimension, so `p` has exactly one exceptional coordinate.

Its signed orbit is `+/-` the vertices of a centered regular simplex. For `n>=5`, two distinct vertices of the positive simplex form an edge of the centrally symmetric hull. To expose the edge between the simplex vertices with distinguished coordinates `i,j`, use a coefficient vector with entries `1` at `i,j` and `-2/(n-2)` elsewhere. Its sum is zero, and `2/(n-2)<1`, so exactly those two positive simplex vertices maximize it. This is an edge between equal-parity orbit points, while a signed transposition sends a positive simplex vertex to a negative one. Contradiction.

## A.4. General valency bound for an involution that flips an edge

### Lemma A.4.1.

Suppose an involution `s` preserves a full-dimensional polytope `P`, exchanges the endpoints of an edge, and has a `(-1)`-eigenspace of dimension `r` on the affine direction space. If the valency of either endpoint is `m`, then

\[
\boxed{m\ge 2r-1.}
\]

**Proof.** At the midpoint of the edge, quotient the tangent cone by its lineality space, the one-dimensional edge direction. The midpoint is fixed by `s`. The resulting cone is pointed and full-dimensional in a vector space on which the `(-1)`-eigenspace has dimension `r-1`.

Its extreme rays correspond to the two-dimensional faces of `P` incident to the edge. Normalize ray generators in an `s`-invariant norm. They span the quotient space and are permuted by `s`. The permutation representation on these generators maps equivariantly onto that space, so it must have at least `r-1` independent negative eigenvectors. Each two-cycle of the ray permutation contributes exactly one such vector. Therefore there are at least `2r-2` rays.

Every two-dimensional face through the given edge determines a different other edge at either endpoint. Distinct two-faces cannot determine the same other edge, because the intersection of two faces is a face. Hence there are at most `m-1` rays. Combining the bounds proves the result. QED.

For the 14-dimensional `S_8` irreducible of shape `(2,2,2,2)`, a transposition has character `-4`, hence negative eigenspace dimension `(14+4)/2=9`; any admissible view in this representation therefore has valency at least 17. For shape `(4,4)`, the character is `4`, and the same bound gives 9. These character values also follow from the usual transposition character formula: the sum of the Young-diagram contents for `(4,4)` is `8`, so its character is `14*8/binom(8,2)=4`; conjugating the partition tensors with sign and negates this value.

## A.5. The exceptional five-dimensional representations of `S_6`

Fix an outer automorphism `alpha` of `S_6`. It maps transpositions to fixed-point-free involutions of cycle type `(2,2,2)`, here called perfect-matching involutions. It preserves parity. The two exceptional five-dimensional irreducibles are the standard and sign-standard representations precomposed with `alpha`.

### Ordinary coordinate orbit edges

For a nonconstant vector `a`, the edges at `a` of `conv(S_n a)` are precisely the swaps of two positions whose entries lie in consecutive distinct value levels.

To verify this, maximize a coefficient vector `ell` on the coordinate orbit. The rearrangement inequality forces the entries of `a` to be assigned in nondecreasing order to positions ordered by their coefficients. The only freedom is permutation within equal-coefficient blocks. The exposed face is consequently the Cartesian product, on disjoint coordinate sets, of the permutation-orbit polytopes assigned to those blocks. A block of `k` positions with a nonconstant assigned multiset has affine dimension `k-1`: its orbit differences span every coordinate difference `e_i-e_j`, since the orbit permits any chosen unequal entries to occupy any two chosen positions. A one-dimensional exposed face therefore has exactly one nonconstant coefficient block, that block has two positions, and all other blocks contribute a point. Its two assigned values are consecutive distinct value levels in the full sorted multiset. Conversely, given any two positions at consecutive distinct levels, order all other coefficients strictly and tie precisely those two positions at the boundary of their levels. Rearrangement then gives exactly the two desired maximizing orbit points. This proves both directions.

### Lemma A.5.1. Classification for outer-standard coordinates.

Let `rho(g)=P_(alpha(g))` on `W`, and `P=conv(S_6 a)`, where the displayed ordinary orbit notation is justified by surjectivity of `alpha`. An admissible nontrivial view has exactly two coordinate levels of odd multiplicities. Thus the multiplicities are `(1,5)` or `(3,3)`.

**Proof.** Ordinary multipermutahedron edges at `a` exchange two coordinates at consecutive distinct value levels. Let one such edge be `a -> t a`, `t=(ij)`, with `a_i != a_j`. It must equal `a -> M a` for a perfect-matching involution `M`.

The involution `M` must pair `i` directly with `j`. Otherwise let `M(i)=k` outside `{i,j}`. The changed coordinate `i` requires `a_k=a_j`, while the unchanged coordinate `k` requires `a_k=a_i`, a contradiction. The remaining four coordinates must therefore be matched within equal-value blocks. Consequently the two blocks incident to this edge have odd cardinalities, and all other level blocks have even cardinalities.

If there were three or more levels, applying this parity requirement to the first two adjacent pairs of levels would make the third block both even and odd. Thus there are exactly two levels, and both sizes are odd. QED.

For multiplicities `(1,5)`, the polytope is a six-vertex simplex. Every perfect-matching involution moves the distinguished coordinate, so every original legal transposition moves to a neighboring vertex. There are five neighbors, and uniqueness forces `|S_H|=5` with exactly one legal transposition in each of the five target classes. Each class has three transpositions.

Those three transpositions form a perfect matching on the original six positions. Indeed, their images under `alpha` share the pair incident to the distinguished coordinate. The product of two distinct such matching involutions has cycle type `(2,2)`; this class is preserved by `alpha`, since it is the unique nontrivial even involution class in `S_6`. The original transpositions therefore have disjoint supports. The five classes form a one-factorization of `K_6`. This is the precise rainbow-transversal condition for an outer-simplex view.

For multiplicities `(3,3)`, the multipermutahedron is the hypersimplex with nine neighbors. Each ordinary swap between the two blocks has exactly one perfect-matching realization: pair the swapped positions together, and pair the two remaining positions within each block. Hence all nine corresponding original transpositions must be legal, and any admissible view of this type has valency 9. It is irrelevant whenever `|E(H)|<=7`.

### Lemma A.5.2. A same-orbit edge in a symmetric hull of permutahedra.

Let `n>=5`, let `a` be a nonconstant centered vector whose multiset of entries differs from the multiset of `-a`, and set

\[
P=\operatorname{conv}(S_n a\ \cup\ S_n(-a)).
\]

Then `P` has an edge with both endpoints in `S_n a`.

**Proof.** Sort `a_1<=...<=a_n`, put `b=-reverse(a)`, and set

\[
D=a-b=a+\operatorname{reverse}(a),\qquad
\delta_j=-\sum_{i=1}^jD_i\quad(1\le j<n).
\]

Then `delta_(n-j)=-delta_j`. At least one `delta_j` is positive, since otherwise all are zero and `a=b`.

Let `f_j` be the centered coefficient vector with a unit jump after position `j`. For a strict value gap `a_k<a_(k+1)`, coefficient vectors of the form

\[
\ell=\sum_{j\ne k}t_jf_j,\qquad t_j>0,
\]

are strictly increasing except for their sole tie at `k,k+1`. They expose exactly the two ordinary orbit vertices `a` and `(k k+1)a` in `conv(S_n a)`. Moreover

\[
\ell\cdot(a-b)=\sum_{j\ne k}t_j\delta_j.
\]

If some `delta_j>0` with `j!=k`, choose its coefficient large enough to make this expression positive. Then the opposite orbit has strictly smaller maximum, so the same segment is an edge of `P`.

If `a` has at least two strict gaps, choose a gap `k` different from any chosen positive `delta` index. If it has just one gap `p`, scale its entries to `-(n-p)` repeated `p` times and `p` repeated `n-p` times. The nonsymmetry assumption excludes `p=n/2`. If `p<n/2`, direct summation gives `delta_j>0` for every `j<n/2`. If `p>n/2`, it gives `delta_j>0` for every `j>n/2`. There are at least two such indices for `n>=5`, so one differs from `p`. This covers every case. QED.

### Lemma A.5.3. Outer-sign-standard coordinates admit no nontrivial view for `n=6`.

Let `rho(g)=sgn(g)P_(alpha(g))`. In ordinary coordinate notation a legal transposition acts as `-P_M`, where `M` is a perfect-matching involution.

**Case 1: `a` has a repeated coordinate.** An odd ordinary coordinate permutation fixes `a`, so the signed orbit is the full union `S_6 a union S_6(-a)`.

If the two multisets differ, Lemma A.5.2 supplies an edge within `S_6 a`. Every `-P_M` sends that orbit to the other orbit, so this edge is not executable.

If the multisets agree, the polytope is the ordinary multipermutahedron `conv(S_6 a)`. Take any of its adjacent-level swap edges `a -> t a`, `t=(ij)`, `a_i!=a_j`. It cannot equal `a -> -M a`. If `M` pairs `i,j`, comparison at these two positions forces `a_i=a_j=0`. Otherwise put `M(i)=k` outside `{i,j}`. The changed coordinate `i` gives `a_k=-a_j`; the unchanged coordinate `k` gives `a_k=-a_i`. Both alternatives contradict `a_i!=a_j`.

**Case 2: all coordinates of `a` are distinct and the multiset is not symmetric.** The signed orbit stabilizer is trivial. Lemma A.8.2 below, whose proof does not use the present lemma, therefore says that its coordinate representation is standard. This is the injective-case coordinate conclusion of Q17. The outer-sign-standard representation is not standard: its trace at a transposition is 1, whereas the standard trace is 3. Contradiction.

**Case 3: all coordinates are distinct and the multiset is symmetric.** After sorting, the unique permutation sending `a` to `-a` is

\[
w_0=(1\ 6)(2\ 5)(3\ 4),
\]

which is odd. Thus the signed orbit is exactly `A_6 a`. Expose a face by coefficients strictly increasing except for a tie on three consecutive coordinate positions. The maximizing full permutation orbit on those positions has six points, of which exactly the three even permutations lie in `A_6 a`. They are distinct equal-norm points and form a nondegenerate triangle. Thus this face has an edge `a -> r a`, with `r` a 3-cycle supported on those positions.

If this were executable, `-M a=r a`. Because all coordinates are distinct and `-a=w_0 a`, this forces `M=r w_0`. For `r w_0` to be an involution, one needs `w_0 r w_0=r^(-1)`. In particular `w_0` must preserve the three-point support of `r`. A fixed-point-free involution cannot preserve a set of odd cardinality. Contradiction.

All cases are excluded. QED.

## A.6. Individual non-Young stabilizers do exist

These examples prevent strengthening the family criterion to an incorrect statement about every individual view.

1. On `W` for `n=4`, with signed-standard action and `p=(1,-1,1,-1)`, the orbit polytope is an octahedron. Its stabilizer is cyclic of order four, generated by `(1234)`. Its four incident edges are exactly the swaps of a position with value `+1` and a position with value `-1`, giving the four-cycle graph on positions. The two same-value transpositions send `p` to its antipode, a nonneighbor.

2. With signed-standard action and `p=(3,-1,-1,-1)`, the orbit is the cube `conv(plus/minus tetrahedron)`. Its stabilizer is `A_3` on the last three positions. The three incident edges are the star swaps `(12),(13),(14)`; transpositions among the last three positions lead to the antipode.

3. The `S_4` action on the three perfect matchings has a triangular orbit polytope and a stabilizer of order eight. For a star with center 1 and base matching `12|34`, `(12)` is stationary while `(13),(14)` reach the two distinct neighbors. Thus the executable set of an individual nontrivial view can be disconnected on positions.

## A.8. The spectral argument for a Young stabilizer

This section separates three statements that must not be conflated: the polytope coordinate space is the full first positive eigenspace on the coset-function subspace; an arbitrary coset subspace can have a larger gap than the full regular action; a Young stabilizer permits an additional positive transposition operator that removes that mismatch.

### External input A: the invariant polytope matrix

Let `P` have dimension `d>=2`, with the origin in its interior, and vertices `p_x` indexed by its actual vertex set `X`. For support parameters `h`, put

\[
Q(h)=\{y:\langle p_x,y\rangle\le h_x\text{ for every }x\in X\},
\qquad
M_{x,y}=-\left.\frac{\partial^2\operatorname{vol}_d Q(h)}
 {\partial h_x\partial h_y}\right|_{h=\mathbf1}.
\]

Izmestiev's theorem says that `M` is real symmetric, its off-diagonal entries are strictly negative on edges and zero on nonedges, it has exactly one negative eigenvalue counted with multiplicity, and

\[
\ker M=\{(\langle v,p_x\rangle)_{x\in X}:v\in V\}.
\tag{8.1}
\]

This is the negative polar-volume Hessian, and its kernel is exactly the displayed space, not merely a space including it. If the label action is orthogonal, then `Q(g h)=rho(g) Q(h)` and volume is invariant. Differentiation gives `M_{gx,gy}=M_{x,y}`. Thus the matrix supplied by the theorem is invariant under the given action; there is no averaging step that might alter its kernel or signature.

Source: Ivan Izmestiev, *The Colin de Verdière number and graphs of polytopes*, [arXiv:0704.0349v3](https://arxiv.org/abs/0704.0349v3), Theorem 2.4 and its proof.

### External input B: the full interchange first eigenspace

For a connected graph on `[n]`, with positive weights on its edges, let

\[
(\mathcal L f)(g)=\sum_s w_s\bigl(f(g)-f(gs)\bigr)
\quad(f:S_n\to\mathbb R).
\]

For `n>=3`, its entire first positive eigenspace is a direct sum of copies of the standard representation for the commuting left `S_n` action, except for the four-cycle with all four weights equal. In that exception the eigenspace has dimension eight. The conclusion concerns the entire eigenspace, not just equality of the interchange spectral gap and the position-graph spectral gap.

Source: Dennis Belotserkovskiy and Joe P. Chen, *Uniqueness of the second eigenspace of the interchange process*, [arXiv:2511.03402v2](https://arxiv.org/abs/2511.03402v2), Theorem 2.4 and Corollary 2.5.

### Lemma A.8.1. The quotient coordinate space is the entire first positive eigenspace.

Let `X=G/K`, where `gK` denotes a left coset, and identify it with the vertex `rho(g)p`. Use the right-translation convention

\[
(R_s f)(g)=f(gs),
\]

and the commuting left action

\[
(h\cdot f)(g)=f(h^{-1}g).
\]

Let

\[
\mathcal U_K=\{f:G\to\mathbb R:f(gk)=f(g)
                   \text{ for all }g\in G,k\in K\}.
\]

This is the space of functions on the left cosets, embedded in functions on `G`. The embedding changes the ordinary inner product by the single positive factor `|K|` and hence preserves self-adjointness and eigenvalue multiplicities.

Let `M` be the matrix from external input A, now indexed by `X`. Transitivity gives a common diagonal entry `alpha`. For each unique legal edge label `s in T`, put

\[
c_s=-M_{K,sK}>0,
\quad C=\sum_{s\in T}c_s,
\quad \lambda=C-\alpha,
\quad L_T=\sum_{s\in T}c_s(I-R_s).
\tag{8.2}
\]

Although an individual `R_s` need not preserve `mathcal U_K`, their weighted sum does. Indeed, for `k in K`, left multiplication by `k` permutes the neighbors of `K`. Since `T` lists each such neighbor once, there is a permutation `s -> r_s` of `T` satisfying

\[
ksK=r_sK,
\qquad c_s=c_{r_s}.
\]

The second equality follows from `M`-invariance. Thus for `f in mathcal U_K`,

\[
\begin{aligned}
(L_Tf)(gk)
 &=\sum_{s\in T}c_s\bigl(f(g)-f(gks)\bigr)\\
 &=\sum_{s\in T}c_s\bigl(f(g)-f(gr_s)\bigr)
  =(L_Tf)(g).
\end{aligned}
\tag{8.3}
\]

This proof is valid for arbitrary stabilizers `K`. It proves invariance of `mathcal U_K`; it does not assert that `L_T` commutes with every `R_k` on the full regular space.

Each `s` is an involution, so `L_T` is self-adjoint and positive semidefinite on the full regular space. Equation (8.3) and self-adjointness imply that both `mathcal U_K` and its orthogonal complement are invariant under `L_T`. On the coset-function subspace, the off-diagonal coefficients and diagonal sums give exactly

\[
M=L_T|_{\mathcal U_K}-\lambda I.
\tag{8.4}
\]

The weighted graph on `X` is the connected graph of `P`. Its Laplacian `L_T|_{mathcal U_K}` therefore has a one-dimensional zero eigenspace, consisting of constants. Since `M` has one negative eigenvalue and a nonzero kernel, (8.4) gives

\[
\lambda>0,
\qquad
\lambda=\min\bigl(\operatorname{spec}(L_T|_{\mathcal U_K})
                         \setminus\{0\}\bigr),
\qquad
\ker M=E_\lambda(L_T|_{\mathcal U_K}).
\tag{8.5}
\]

For completeness, if `lambda<=0`, the right side of (8.4) would be positive semidefinite, contradicting the negative eigenvalue. Constants account for one negative eigenvalue when `lambda>0`; an eigenvalue strictly between zero and `lambda` would account for another. The nonzero kernel supplies an eigenvalue equal to `lambda`. This proves all assertions of (8.5), including equality with the full eigenspace.

Finally the coordinate map

\[
\Phi:V\longrightarrow\mathcal U_K,
\qquad (\Phi v)(g)=\langle v,\rho(g)p\rangle
\]

is injective because the orbit spans `V`, and (8.1) identifies its image with the entire eigenspace in (8.5). Orthogonality gives

\[
\Phi(\rho(h)v)(g)
=\langle v,\rho(h^{-1}g)p\rangle
=(h\cdot\Phi v)(g).
\]

Therefore the coordinate representation is exactly this eigenspace as a left `G` module. No right-action multiplicity has been substituted for a left-action multiplicity. Equivalently, in the regular bimodule decomposition `R[G]=direct_sum U_mu tensor U_mu^*`, left `G` acts on the first factor, right translation acts on the second, and right `K` invariance restricts the second factor to `(U_mu^*)^K`. QED.

### Lemma A.8.2. Every nontrivial admissible view with a Young stabilizer is standard.

Assume `n>=3` and

\[
K=S_{B_1}\times\cdots\times S_{B_r},
\]

where the nonempty `B_i` partition `[n]`. Thus `K` is exactly the subgroup generated by all transpositions within the blocks. Put

\[
J=\{(ij):i,j\in B_a\text{ for some }a\},
\qquad
L_K=\sum_{t\in J}(I-R_t).
\tag{8.6}
\]

The operator `L_K` is positive semidefinite and its kernel is exactly `mathcal U_K`. To see this directly, its quadratic form is a sum of nonnegative terms proportional to `(f(g)-f(gt))^2`. Vanishing means invariance under every right translation `t in J`, equivalently under the group `K` generated by them.

First suppose `K` is nontrivial and proper. On `mathcal U_K^perp`, let `delta>0` be the least eigenvalue of `L_K`. Both subspaces are invariant under `L_K` and, by Lemma A.8.1, under `L_T`. Choose a positive real number `R` such that

\[
R\delta>\lambda
\quad\hbox{and}\quad
R>\max_{s\in T}c_s.
\]

Then

\[
\widetilde L=L_T+R L_K
\tag{8.7}
\]

agrees with `L_T` on `mathcal U_K`, while on its orthogonal complement its quadratic form is at least `R delta` times the squared norm. Consequently its entire first positive eigenspace is precisely

\[
E_\lambda(\widetilde L)
=E_\lambda(L_T|_{\mathcal U_K})
=\Phi(V).
\tag{8.8}
\]

This comparison requires neither simultaneous diagonalization nor commutation of `L_T` with `L_K`.

The positive transposition weights in (8.7) are `c_s` on `T` and `R` on `J`; these two sets are disjoint because a neighbor label cannot fix `p`. Their position graph is connected. Indeed, Lemma A.1.1 gives `G=<T>K`, and `K=<J>`, so `<T union J>=G`; a set of transpositions generates `S_n` exactly when its position graph is connected. The uniform-four-cycle exception in external input B cannot occur: both `T` and `J` are nonempty and their weights differ by the choice of `R`.

External input B and (8.8) now say that `V` is a direct sum of standard representations. Lemma A.1.3 excludes two copies, so it is exactly one copy.

If `K` is trivial, `mathcal U_K` is the full regular space, and Lemma A.8.1 applies directly to `L_T`. The same conclusion follows from external input B unless its weighted graph is the uniform four-cycle. In that case the coordinate dimension would be eight, whereas `|T|=4` and the vertex valency bounds the dimension by four. This contradiction excludes the exception. If `K=G`, the view is a point, which was excluded in the statement. A nontrivial one-dimensional view for connected `H` and `n>=3` is already excluded by Lemma A.1.4, so input A applies to every case considered here. QED.

### Corollary A.8.3. Young stabilizers give precisely the usual ordered-partition views.

After an equivariant linear identification with the standard space, write the base vector as `a`. Its distinct values impose an ordering on their equality blocks, say `B_1,...,B_r`. Its stabilizer is exactly the product of the symmetric groups on those blocks. The ordinary coordinate orbit-edge fact proved in Section A.5 says that its executable transpositions are precisely

\[
Q_B=\bigcup_{i=1}^{r-1}
\{(uv):u\in B_i,\ v\in B_{i+1}\}.
\]

Different such transpositions give different neighbor vectors. Thus this view is admissible exactly when every edge in `Q_B` is legal. Transpositions within a block are stationary, and transpositions between nonconsecutive blocks lead to nonneighbors. This is a classification of Young-stabilizer views. Section A.6 explains why it is not a classification of all individual views.

### Scope of the spectral extension

For an arbitrary `K`, Lemma A.8.1 remains valid, but the first positive eigenvalue on `mathcal U_K` need not equal the first positive eigenvalue on all functions on `G`. The Young hypothesis in Lemma A.8.2 supplies a positive transposition operator with kernel exactly `mathcal U_K`. Without that hypothesis, simply applying external input B to `L_T` would be invalid.

For example, take the ordinary simplex base vector with one distinguished coordinate and let `T` be the star of transpositions centered on that coordinate, all with weight one. On the quotient by the stabilizer `S_(n-1)`, the nonzero eigenvalue is `n`; on the position-graph Laplacian, and hence on the full interchange process, the gap is `1` for `n>=3`. The large-`R` operator in Lemma A.8.2 is what removes that mismatch.

---

# Appendix B. The graph density bound

## Statement

Let \(H\) be a connected simple graph on \(n\ge9\) vertices. If

\[
|E\(H\)|\ge \frac{n(n-3)}2,
\]

then every edge of \(H\) belongs to a Hamiltonian path.

The proof below uses only an elementary edge-addition argument. In particular, it does not require a Hamiltonicity theorem as an external input.

## An edge-addition lemma

Let \(G\) be a graph on \(q\ge3\) vertices, and let \(u,v\) be nonadjacent vertices satisfying

\[
d_G(u)+d_G(v)\ge q.
\]

Then \(G\) has a Hamiltonian cycle if and only if \(G+uv\) has one.

Only the reverse implication needs proof. If a Hamiltonian cycle in \(G+uv\) uses the new edge, deleting that edge gives a Hamiltonian path in \(G\), which we write as

\[
u=x_1,x_2,\ldots,x_q=v.
\]

Within the index set \(\{1,\ldots,q-1\}\), define

\[
A=\{i:ux_{i+1}\in E\(G\)\},\qquad
B=\{i:vx_i\in E\(G\)\}.
\]

These sets have sizes \(d_G(u)\) and \(d_G(v)\), respectively. Their sizes sum to at least \(q\), so they intersect. For \(i\in A\cap B\), the sequence

\[
x_1,x_2,\ldots,x_i,x_q,x_{q-1},\ldots,x_{i+1},x_1
\]

is a Hamiltonian cycle in \(G\). This proves the lemma.

Starting with a graph on \(q\) vertices, repeatedly add a nonedge whose endpoints have degree sum at least \(q\), stopping when no such nonedge remains. Call the resulting graph a *closure* for this proof. The edge-addition lemma shows that the original graph is Hamiltonian if its closure is complete; the order of the additions does not matter for this implication.

One immediate consequence will also be useful: a graph on \(q\ge6\) vertices with at most two missing edges is Hamiltonian. Every vertex has degree at least \(q-3\), so every nonedge has endpoint degree sum at least \(2q-6\ge q\). Its closure is therefore complete.

## Case 1: every vertex of \(H\) has degree at least two

Form a closure \(C\) of \(H\), and put \(R=\overline C\). The density hypothesis gives

\[
|E(R)|\le \binom n2-|E\(H\)|\le n.
\]

Suppose that \(R\) has an edge. Because the closure process has stopped, every edge \(xy\) of \(R\) satisfies

\[
d_R(x)+d_R(y)
=2(n-1)-d_C(x)-d_C(y)
\ge n-1.
\tag{1}
\]

Write \(D=\Delta(R)\). Since \(C\) has minimum degree at least two,

\[
\left\lceil\frac{n-1}{2}\right\rceil\le D\le n-3.
\tag{2}
\]

The lower bound follows from (1), applied to any edge of \(R\). Choose a vertex \(x\) of degree \(D\). Each of its \(D\) neighbors has degree at least \(n-1-D\), again by (1). Consequently,

\[
2n\ge 2|E(R)|=\sum_z d_R(z)
\ge D+D(n-1-D)=D(n-D).
\tag{3}
\]

For \(n\ge10\), (2) implies \(3\le D\le n-3\), and hence

\[
D(n-D)\ge3(n-3)>2n,
\]

contradicting (3).

For \(n=9\), (2) gives \(4\le D\le6\). The values \(D=4,5\) both give \(D(9-D)=20>18\), so \(D=6\). Equality must then hold throughout (3). The six neighbors of \(x\) all have degree exactly two, and the other two vertices have degree zero. Each neighbor of \(x\) therefore has exactly one neighbor among the other five neighbors of \(x\). Those six vertices induce a perfect matching. Each matching edge has endpoint degree sum four, contradicting the lower bound eight in (1).

Thus \(R\) is empty in every case. The closure \(C\) is complete, and the edge-addition lemma proves that \(H\) has a Hamiltonian cycle.

It remains to pass from a Hamiltonian cycle to a Hamiltonian path through an arbitrary prescribed edge \(e=uv\). If \(e\) is a cycle edge, delete any other edge of the cycle. Otherwise label the cycle cyclically as

\[
v_0=u,v_1,\ldots,v_k=v,\ldots,v_{n-1},v_0,
\qquad 2\le k\le n-2.
\]

Then

\[
v_1,v_2,\ldots,v_k,v_0,v_{n-1},v_{n-2},\ldots,v_{k+1}
\]

is a Hamiltonian path through the chord \(v_kv_0=e\).

## Case 2: \(H\) has a leaf

Since \(H\) is connected, its minimum degree is at least one. It remains to consider a vertex \(\ell\) of degree one, with unique neighbor \(c\). Delete \(\ell\), and write \(G=H-\ell\) and \(N=n-1\ge8\). Then

\[
|E\(G\)|=|E\(H\)|-1
\ge \frac{n(n-3)}2-1
=\binom N2-2.
\tag{4}
\]

Thus \(G\) has at most two missing edges. Fix an edge \(e\) of \(H\).

If \(e=\ell c\), take a Hamiltonian cycle in \(G\), delete a cycle edge incident to \(c\), and orient the resulting Hamiltonian path to start at \(c\). Prepending \(\ell\) gives the required path in \(H\).

If \(e=cd\) for \(d\ne\ell\), the graph \(G-c\) has \(N-1\ge7\) vertices and at most two missing edges. It has a Hamiltonian cycle. Delete a cycle edge incident to \(d\), orient the resulting path to start at \(d\), and prepend \(\ell,c\). The resulting Hamiltonian path in \(H\) uses \(cd\).

Finally, suppose \(e=uv\) with \(c\notin\{u,v\}\). Replace \(u,v\) in \(G\) by a new vertex \(z\). Retain all edges between the other vertices, and join \(z\) to a vertex \(w\) exactly when **both** \(uw\) and \(vw\) are edges of \(G\). This defines a graph \(G'\) on \(N-1\ge7\) vertices.

The graph \(G'\) has at most two missing edges. Indeed, a missing edge \(zw\) requires at least one missing edge among \(uw,vw\) in \(G\); missing edges not incident to \(z\) are unchanged. Distinct missing edges of \(G'\) correspond to disjoint nonempty sets of missing edges of \(G\). By (4), there are at most two of them.

Take a Hamiltonian cycle in \(G'\), delete a cycle edge incident to \(c\), and orient the resulting Hamiltonian path to start at \(c\). Replace the vertex \(z\) along that path by \(u,v\), in either order. Every vertex adjacent to \(z\) on the path was a common neighbor of \(u,v\), so this expansion gives a Hamiltonian path in \(G\) starting at \(c\) and using the edge \(uv\). Prepend \(\ell\) to obtain the required Hamiltonian path in \(H\).

The two cases exhaust all connected graphs under the stated hypotheses. Therefore every edge of \(H\) belongs to a Hamiltonian path. \(\square\)

## Scope of the bound

The argument above proves the statement for every \(n\ge9\). It should not be used without a separate check for smaller \(n\). For example, the graph obtained from \(K_{1,4}\) by adding one edge between leaves has five edges, meeting \(n(n-3)/2\) for \(n=5\), but it has three vertices of degree one and therefore no Hamiltonian path.

---

# Appendix C. The irreducible degree bound

## Statement

For \(n\ge9\), let \(\lambda\) be a partition of \(n\) other than

\[
(n),\qquad (1^n),\qquad(n-1,1),\qquad(2,1^{n-2}).
\]

Then the dimension \(f^\lambda\) of the irreducible representation indexed by \(\lambda\) satisfies

\[
f^\lambda\ge \frac{n(n-3)}2.
\tag{1}
\]

The four excluded partitions index the trivial, sign, standard, and signed standard representations. Their dimensions are \(1,1,n-1,n-1\), respectively.

The proof uses the ordinary branching rule and two finite hook-length computations, supplied by the complete standard-library program `verify_small_representations.py` in this directory. No classification theorem for small representation degrees is needed.

## Exact base computations

The hook formula is

\[
f^\lambda=\frac{n!}{\prod_{(i,j)\in\lambda}(\lambda_i-j+\lambda'_j-i+1)}.
\]

The program enumerates every partition of each integer up to ten, evaluates this formula using integers, and asserts (1) for \(n=9,10\). There are 30 partitions of nine and 42 partitions of ten. The exact minima after excluding the four listed partitions are respectively

\[
27=\frac{9(9-3)}2,
\qquad
35=\frac{10(10-3)}2.
\]

These minima occur at \((7,2)\), \((8,2)\), and their conjugate partitions. The same program independently calculates the complete character tables by Murnaghan–Nakayama, checks the identity values against the hook dimensions, checks character orthogonality, and checks branching on every conjugacy class. Run it with

```bash
python verify_small_representations.py
```

## Induction

Use strong induction, with the verified cases \(n=9,10\) as bases. Let \(n\ge11\), and suppose the assertion holds for all smaller integers at least nine. The branching rule gives

\[
f^\lambda=\sum_{\mu\nearrow\lambda}f^\mu,
\tag{2}
\]

where the sum ranges over the distinct partitions obtained by deleting a removable corner of \(\lambda\).

### Nonrectangular partitions

Suppose \(\lambda\) is not a rectangle. It has at least two removable corners, so (2) has at least two summands.

None of the resulting partitions can be \((n-1)\) or \((1^{n-1})\): adding one cell to either of these yields only one of the four excluded partitions at size \(n\).

At least one resulting partition is also different from \((n-2,1)\) and \((2,1^{n-3})\). To prove this, suppose some resulting partition is \((n-2,1)\), transposing all partitions if necessary. The possible partitions obtained by adding one cell to it are

\[
(n-1,1),\qquad(n-2,2),\qquad(n-2,1,1).
\]

The first is excluded. In either of the other two cases, deleting a cell from the first row produces respectively \((n-3,2)\) or \((n-3,1,1)\); for \(n\ge11\), neither is among the four excluded partitions of size \(n-1\). If no resulting partition was standard or signed standard to begin with, the claim already holds.

Choose a summand in (2) indexed by such a partition. By induction it is at least \((n-1)(n-4)/2\). A second summand is at least \(n-2\): it is neither trivial nor sign, so it is either standard or signed standard of dimension \(n-2\), or induction gives a larger lower bound. Hence

\[
f^\lambda\ge \frac{(n-1)(n-4)}2+(n-2)
=\frac{n(n-3)}2.
\]

### Rectangular partitions

Suppose \(\lambda=(a^b)\), where \(a,b\ge2\) and \(ab=n\). The exclusions rule out rectangles with just one row or column. There is exactly one removable corner, giving

\[
\mu=(a^{b-1},a-1).
\]

This partition has exactly two removable corners. Branching twice therefore gives

\[
f^\lambda=f^{\nu_1}+f^{\nu_2},
\qquad
\nu_1=(a^{b-2},a-1,a-1),
\qquad
\nu_2=(a^{b-1},a-2),
\tag{3}
\]

with a zero final part omitted.

Both partitions in (3) have size \(n-2\ge9\), and both have a \(2\times2\) square in their Young diagrams. For \(\nu_1\), this follows from \(a\ge3\), or, when \(a=2\), from \(b\ge6\). For \(\nu_2\), it follows from \(b\ge3\), or, when \(b=2\), from \(a\ge6\). In the \(b\ge3\) case, its first two rows both have length \(a\ge2\). Thus neither partition is one of the four excluded hook shapes.

Apply induction at size \(n-2\) to both summands:

\[
f^\lambda\ge (n-2)(n-5).
\]

For \(n\ge11\),

\[
(n-2)(n-5)-\frac{n(n-3)}2
=\frac{n(n-11)+20}{2}>0.
\]

This proves (1) for rectangles as well, and completes the induction. \(\square\)

---

# Appendix D. Complete finite reduction in degree eight

This appendix excludes the fourteen-dimensional Specht module
\(V=S^{(4,4)}\) on the connected eight-position graphs that fail the
ordered-partition criterion. Its tests use finite permutations, integer
characters, and rational matrix inequalities. No convex-realization test,
floating-point decision, optimization solver, or graph catalogue is needed
to verify the conclusion.

The surrounding proof has already reduced the unrestricted problem to this
exception. In particular, the signed fourteen-dimensional module and a
nonzero sign summand have been excluded. The transitive-stabilizer lemma
also gives the following fact: on eight positions, if the legal graph has
a leaf and its vertex stabilizer is transitive on positions, the number
of executable neighbors is at most thirteen. We therefore treat
intransitive stabilizers below.

## 1. Exhaustive graph reduction

For an ordered partition \(\mathcal B=(B_1,\ldots,B_r)\), put

\[
Q_{\mathcal B}=\bigcup_{i=1}^{r-1}K_{B_i,B_{i+1}}.
\]

The standard-view criterion requires that the spanning graphs
\(Q_{\mathcal B}\subseteq H\) cover every edge of \(H\), and that their
partitions separate every pair of positions. This is a finite graph
predicate with no geometric variables.

`verify_all_labelled_graphs.cpp` enumerates every ordered partition and
every labeled graph on five through eight positions. For each graph it
computes the unions of executable-edge masks and separated-pair masks over
all admissible partitions. It uses a subset-OR transform: initially the
entry at a mask \(Q\) records the contributions from partitions having
\(Q_{\mathcal B}=Q\); after the transform the entry at \(H\) is the OR
over all \(Q\subseteq H\). Thus this enumeration implements exactly the
criterion stated above.

At eight positions it checks all \(2^{28}=268435456\) labeled graphs and
all 545835 ordered partitions. The connected graphs failing the criterion
and having at least fourteen edges have the following counts:

| Edges | Labeled negative graphs |
|---:|---:|
| 14 | 96600 |
| 15 | 13440 |
| 16 | 840 |
| 17 through 28 | 0 |

Every graph in these three nonempty rows has exactly two leaves. There is
no reliance on an external list of isomorphism classes for these facts.

The seventeen representatives stored in
`graph_standard_scan8_results.json` are an additional, smaller certificate.
`verify_n8_finite_cases.py` independently performs all of the following:

1. It checks that each stored edge set is connected, has two leaves and no
   universal vertex, and agrees with its graph6 identifier.
2. It enumerates ordered partitions and checks that every representative
   fails the standard-view criterion.
3. It applies all 40320 position permutations to each representative and
   checks that the resulting seventeen labeled orbits are disjoint.
4. It checks that their union has exactly the three labeled counts above.

Together with the full labeled enumeration, these checks prove that the
representatives are exhaustive, irrespective of how they were first
obtained. Their orbit sizes are:

| graph6 identifier | Edges | Labeled orbit size |
|---|---:|---:|
| `G?bM\{` | 14 | 5040 |
| `G?bM^k` | 14 | 10080 |
| `G?bM^w` | 14 | 10080 |
| `G?o}][` | 14 | 1680 |
| `G?qm[{` | 14 | 10080 |
| `G?qu][` | 14 | 10080 |
| `G?rE^s` | 14 | 10080 |
| `G?rE^w` | 14 | 2520 |
| `G?rM\{` | 15 | 3360 |
| `G?rM^w` | 15 | 5040 |
| `G?rNUs` | 14 | 10080 |
| `G?rNe[` | 14 | 5040 |
| `GCRemk` | 14 | 20160 |
| `GCY[{{` | 15 | 1680 |
| `GCdc{{` | 14 | 1680 |
| `GCe[~w` | 16 | 840 |
| `GCrM\[` | 15 | 3360 |

The remaining arguments concern one of these graphs \(H\), a putative
orbit polytope with direction module \(V\), its base vertex \(p\), and
its exact stabilizer \(K=\operatorname{Stab}_{S_8}(p)\).

## 2. Executable transpositions and connectedness

Let \(T\subseteq E(H)\) be the transpositions that execute edges at
\(p\). The unique-gesture condition identifies the neighbors with the
distinct cosets \(tK\), for \(t\in T\). If \(q=|T|\), then

\[
14\le q\le |E(H)|\le16,
\]

because every vertex of a fourteen-dimensional polytope has at least
fourteen incident edges.

Write \(L=\langle T\rangle\). Paths in the polytope graph starting at
\(p\) reach exactly the cosets \(lK\), \(l\in L\). Connectedness
therefore gives the set factorization

\[
S_8=LK.\tag{1}
\]

The subgroup \(L\) is the product of the symmetric groups on the
connected components of the graph with edge set \(T\). If \(K\) is
intransitive, choose a nonempty proper \(K\)-orbit \(A\) on positions.
Equation (1) implies that the \(L\)-orbit of \(A\) includes every subset
of size \(|A|\): for \(g=lk\), one has \(gA=lA\). An intransitive
product of symmetric groups cannot have this property, since it preserves
the intersection size with each of its position orbits. Hence \(T\) is
connected whenever \(K\) is intransitive.

## 2a. Transitive stabilizers

Let \(K\le S_8\) be transitive on the eight positions, and suppose a legal graph has a leaf \(\ell\). Partition the transpositions outside \(K\) by the equivalence

\[
s\equiv_K t\quad\Longleftrightarrow\quad sK=tK
\quad\Longleftrightarrow\quad st\in K.
\]

These classes are exactly the nonstationary vertex cosets that any transposition can reach from \(K\). Conjugation by \(K\) permutes them. The neighbors of \(K\) in an admissible view must be a union of whole conjugation orbits of classes.

Call a class **forced at \(\ell\)** when every transposition in it moves \(\ell\). Selecting such a class as a neighbor requires a legal transposition incident to \(\ell\). Distinct classes require distinct transpositions, so the leaf condition allows at most one selected forced class in total.

For each conjugation orbit \(O\) of classes, let \(f(O)\) be the number of its forced classes. Any admissible degree therefore satisfies the explicit upper bound

\[
q\le B(K,\ell)
:=\sum_{O:f(O)=0}|O|
+\max\bigl(\{0\}\cup\{|O|:f(O)=1\}\bigr).
\tag{1}
\]

Orbits with at least two forced classes cannot be selected. All orbits with zero forced classes can be included in this upper bound, and at most one orbit with one forced class can be included. These choices may still fail other legal-edge constraints; that only makes (1) a larger upper bound and does not weaken the exclusion.

The complete GAP program `verify_transitive8_leaf_bound.g` constructs all transposition classes and their conjugation orbits for each of the fifty transitive permutation groups of degree eight. It uses exact permutation multiplication and finite set operations. For every group it checks \(B(K,\ell)<14\). The maximum is

\[
\max_K B(K,\ell)=13,
\]

attained at `TransitiveGroup(8,39)`. The script asserts that the catalogue has fifty entries and terminates with a verification marker only after all fifty bounds pass.

This calculation suffices for every named-position embedding of a transitive subgroup. The catalogue lists conjugacy classes of transitive permutation groups. Within a transitive group, all choices of \(\ell\) give the same value of (1), because conjugation by an element sending one position to another bijects both the classes and their forced status. Conjugating the group itself just renames positions. Thus fixing position 1 in the GAP program loses no case.

Consequently no fourteen-dimensional orbit polytope with a transitive stabilizer is admissible for any of the two-leaf graphs in the eight-position reduction: a polytope vertex in dimension fourteen needs at least fourteen incident edges, while (1) permits at most thirteen.

The only catalogue used in this calculation is the complete degree-eight transitive-group list supplied by GAP's TransGrp package. See the [official group-library documentation](https://docs.gap-system.org/doc/ref/chap50_mj.html). The remaining subgroup checks in the proof enumerate their subgroups directly and do not use a group catalogue.

## 3. Two leaves force the small ambient stabilizers

If a transposition \(s\) exchanges positions in two different
\(K\)-orbits, its coset \(sK\) has no other transposition representative.
Indeed, for another transposition \(t\ne s\), the product \(st\) either
is a three-cycle crossing the two orbits or still sends a position across
them. It cannot lie in \(K\), which preserves each orbit separately.

The stabilizer permutes the neighbors of \(p\) by conjugating their
transposition cosets. Therefore the executable transpositions crossing
distinct \(K\)-orbits form a \(K\)-invariant graph.

Let a leaf \(x\) lie in a \(K\)-orbit \(A\). Its unique legal edge must
be executed, because \(T\) is connected. Its neighbor cannot lie in
\(A\): otherwise \(x\) has no executable edge crossing \(A\), so
\(K\)-transitivity on \(A\) would give no executable edge crossing
\(A\) anywhere. Thus every member of \(A\) has exactly one executable
cross-orbit neighbor. These neighbors lie in one orbit \(B\), and the
neighbor map \(A\to B\) is a \(K\)-equivariant surjection. Each member
of \(B\) consequently has \(|A|/|B|\) such neighbors from \(A\).

### 3.1 The two leaves lie in one orbit

Suppose the two leaves lie in \(A\), where \(|A|=a\). There are exactly
\(a\) executable edges crossing \(A\). Executable edges within \(A\)
avoid both leaves, so there are at most \(\binom{a-2}{2}\) of them. The
remaining positions support at most \(\binom{8-a}{2}\) edges. Thus

\[
q\le a+\binom{a-2}{2}+\binom{8-a}{2}.\tag{2}
\]

For \(a=3,4,5,6\), the bounds are respectively 13, 11, 11, 13. They
contradict \(q\ge14\). If \(a=7\), the unique position outside \(A\)
is adjacent to every member of \(A\), giving a universal vertex, which
none of the seventeen graphs has. Since \(K\) is intransitive, \(a=8\)
does not arise. The only remaining possibility is \(a=2\): the two
leaves themselves form one orbit.

### 3.2 The two leaves lie in distinct orbits

Let their orbits be \(A,B\), of sizes \(a,b\). If the parent of one
leaf lies in the other leaf orbit, the equivariant neighbor maps force
\(a=b\), and the executable cross edges form a perfect matching between
\(A\) and \(B\). Every position in these orbits has already used its
one cross-orbit edge. Connectedness of \(T\) therefore forces
\(A\cup B=[8]\), so \(a=b=4\). There are at most

\[
4+\binom32+\binom32=10
\]

executable edges, a contradiction.

Otherwise both parent orbits lie outside \(A\cup B\). Put
\(r=8-a-b\ge1\). Counting the \(a+b\) cross edges and the internal
edges avoiding the respective leaves gives

\[
q\le a+b+\binom{a-1}{2}+\binom{b-1}{2}+\binom r2.\tag{3}
\]

For positive integers \(a,b,r\) with \(a+b+r=8\), this can reach
fourteen only when \((a,b)=(1,1),(1,6),(6,1)\). In either latter case
the single remaining position is the parent of both leaf orbits and is
universal. Hence \(a=b=1\): both leaves are fixed individually by \(K\).

### 3.3 The ambient groups

We have proved that the leaves are either individually fixed or are one
two-element orbit.

For two leaves with a common parent, number them 0 and 1 and their parent
2. Equivariance of the neighbor map forces the parent to be fixed. Thus

\[
K\le S_{\{0,1\}}\times S_{\{3,4,5,6,7\}},\tag{4}
\]

an explicitly specified group of order 240.

For two leaves with distinct parents, number the leaves 0 and 1 and their
parents 2 and 3 in the corresponding order. If the leaves are swapped,
their parents must be swapped by the same group element; if the leaves
are fixed, their parents are fixed. Therefore

\[
K\le\langle(01)(23)\rangle\times S_{\{4,5,6,7\}},\tag{5}
\]

an explicitly specified group of order 48.

## 4. Complete subgroup enumeration in the fixed ambient groups

`filter_n8_intransitive.py` constructs the permutations in (4) and (5)
and their multiplication tables. It starts with the identity subgroup
and repeatedly adjoins one element and computes the resulting subgroup.
For a current subgroup \(J\), it suffices to consider one representative
of each right coset \(Jg\), since
\(\langle J,hg\rangle=\langle J,g\rangle\) for \(h\in J\).

The closure computation repeatedly right-multiplies known elements by
the recorded generators. In a finite group the resulting positive-word
semigroup is the generated subgroup. Every subgroup admits a finite
generator sequence, so this traversal reaches every subgroup. Exact
element bitsets remove duplicates. The resulting numbers of subgroups
are 535 and 98, respectively.

This enumeration occurs only in the proof of a fixed eight-position
exception. It is not part of the graph criterion applied to arbitrary
inputs.

## 5. Exact necessary filters

Every filter below is a necessary condition. Thus allowing extra candidates
at any stage is harmless; rejecting a candidate always has the indicated
mathematical reason.

### 5.1 Fixed vectors

For \(g\in S_8\), let \(f_j(g)\) be the number of \(j\)-element
subsets fixed setwise by \(g\). The character of \(V\) is

\[
\chi(g)=f_4(g)-f_3(g).\tag{6}
\]

The code computes \(f_j(g)\) as the coefficient of \(x^j\) in
\(\prod_C(1+x^{|C|})\), where \(C\) runs through the disjoint cycles
of \(g\). The fixed-space dimension is the integer

\[
d_K=\dim V^K=\frac1{|K|}\sum_{k\in K}\chi(k).\tag{7}
\]

A candidate with \(d_K=0\) cannot stabilize a nonzero orbit vertex.

### 5.2 Usable neighbor orbits

For transpositions \(s,t\),

\[
sK=tK\quad\Longleftrightarrow\quad st\in K.\tag{8}
\]

The code partitions all 28 transpositions by (8). The class of
transpositions in \(K\), if nonempty, represents the stationary vertex
and cannot be a neighbor. Conjugation by \(K\) permutes the other classes.

A whole conjugation orbit of classes is usable precisely when every class
in that orbit has exactly one representative in \(E(H)\). If it has none,
the vertex would lack a legal gesture; if it has two or more, uniqueness
would fail. Since the stabilizer preserves adjacency, an actual neighbor
set is a union of usable orbits.

The union of all usable orbits gives an upper bound \(q_{\max}\). A
candidate with \(q_{\max}<14\) is excluded. Since
\(q_{\max}\le16\), every actual neighbor set of size at least fourteen
is obtained by omitting at most two classes. The code explicitly enumerates
all these possibilities: omit no orbit, one orbit of size at most two,
or two singleton orbits.

For each resulting executable set \(T\), the code also checks (1) exactly.
If the connected-component sizes of \(T\) are \(n_i\), then
\(|L|=\prod_i n_i!\). Direct enumeration gives \(|L\cap K|\), and
the required equality is

\[
|L|\,|K|=8!\,|L\cap K|.\tag{9}
\]

### 5.3 Young stabilizers

The subgroup generated by the transpositions in \(K\) is a Young
subgroup, whose order is the product of the factorials of its position
orbit sizes. It equals \(K\) exactly when these two subgroup orders
agree. Such candidates are excluded by the Young-stabilizer lemma in Appendix A.8.

For completeness, its spectral argument is as follows. The invariant
Izmestiev matrix of the view is \(L_T-\lambda I\) on functions on
\(S_8/K\), where its full first positive eigenspace is the coordinate
module. Pull back to right-\(K\)-invariant functions on \(S_8\).
If \(K\) is generated by its internal block transpositions, the sum
\(L_K\) of their transposition Laplacians has precisely that subspace
as kernel. Both it and \(L_T\) preserve the subspace and its orthogonal
complement. For sufficiently large \(R\), the first positive eigenspace
of \(L_T+RL_K\) is therefore the same coordinate module. Its support
generates \(S_8\), by (1), so the full interchange-process second-eigenspace
theorem puts that eigenspace in the ordinary standard representation.
It cannot be \(S^{(4,4)}\).

### 5.4 Exact stabilizer closure

Let \(\Pi_K=|K|^{-1}\sum_{k\in K}\rho(k)\), the orthogonal projection
onto \(V^K\). For any \(g\in S_8\),

\[
\operatorname{tr}(\rho(g)\Pi_K)
=\frac1{|K|}\sum_{k\in K}\chi(gk)\le d_K.\tag{10}
\]

Equality holds if and only if \(g\) fixes every vector in \(V^K\).
To see this, take an orthonormal basis \(e_i\) of \(V^K\). Each term
\(\langle\rho(g)e_i,e_i\rangle\) is at most one; equality of their sum
forces every term to equal one and hence \(\rho(g)e_i=e_i\).

Thus equality in (10) for any \(g\notin K\) proves that \(K\) cannot
be the exact stabilizer of any vector in its fixed space. The code first
tests transpositions and then, for the few surviving candidates, all 40320
permutations. These tests use only sums of integer characters.

### 5.5 The representation on incident edges

For a chosen neighbor set \(\mathcal N\), the map

\[
\mathbb R^{\mathcal N}\longrightarrow V,
\qquad e_{tK}\longmapsto p-\rho(t)p
\]

is \(K\)-equivariant and surjective. Surjectivity holds because the
incident edge directions span the affine direction space of a polytope.
Its kernel has dimension \(q-14\in\{0,1,2\}\), and its character is

\[
\psi(k)=\#\{C\in\mathcal N:kC=C\}-\chi(k).\tag{11}
\]

The code checks the following necessary character conditions for every
\(k\in K\), where \(o\) is its order.

- In dimension zero, the trace is zero.
- In dimension one, it is 1, or it is -1 when \(2\mid o\).
- In dimension two, it is 2; the additional values 0 and -2 require
  \(2\mid o\), -1 requires \(3\mid o\), and 1 requires \(6\mid o\).

These are exhaustive for an integer trace of a real orthogonal matrix in
dimensions at most two: the eigenvalues are real signs or a conjugate
pair of roots of unity. The code also checks that
\(|K|^{-1}\sum_k\psi(k)\) is a nonnegative integer, the dimension of
the kernel's fixed space. It does not assume that these necessary tests
alone characterize every representation.

## 6. Reproducible residual groups

After all the filters, fourteen of the seventeen graphs have no candidates.
The remaining counts of subgroup candidates are:

| graph6 identifier | Edges | Remaining subgroups |
|---|---:|---:|
| `G?rE^w` | 14 | 2 |
| `G?rM^w` | 15 | 2 |
| `GCe[~w` | 16 | 6 |

There are 21 remaining executable-neighbor configurations across these ten
subgroups. Their exact permutations, executable sets, and original position
numberings are recorded in `filter_n8_intransitive_results.json`.

The program `verify_n8_finite_cases.py` checks an explicit relabeling of
every configuration into the following two stabilizers:

\[
K_D=\langle(34)(56)\rangle,
\qquad
K_T=\langle(01)(34)(56)\rangle.\tag{12}
\]

Every relabeled executable set includes

\[
T_0=\{02,12,23,24,25,26,35,36,37,45,46,47,57,67\}\tag{13}
\]

and differs from \(T_0\) only by including either or both of \(34,56\).
Every relabeled legal graph has the same form. Here \(ij\) denotes the
transposition \((i\ j)\).

The relabeling search fixes positions 0, 1, 2, and 7 and checks the 24
permutations of 3, 4, 5, and 6. It tests both conjugation of the stabilizer
generator and equality of the edge sets; it does not merely compare group
orders or degree sequences. The output
`n8_finite_case_verification.json` records a full original-position-to-
certificate-position permutation for each of the 21 configurations.

The four-cycle stabilizers that pass the local character tests are removed
by the full fixed-space closure test. For example,
\(K=\langle(01)(3546)\rangle\) has \(\dim V^K=4\), but
\((27)(56)\notin K\) fixes its whole fixed space. Thus no such cyclic
group is an exact vertex stabilizer.

---

# Appendix E. Exact operator certificates and their spectral consequence

This note audits the rational operator-frame certificates, their eigenvalue
consequence, and the application to the quotient Izmestiev matrix. The proof
does not assume that a fixed-space basis is orthonormal and does not identify
a single copy of an irreducible representation with its whole isotypic part.

## 1. The two stabilizers and the permitted weights

Number positions from 0 to 7 and put

\[
K_D=\langle(34)(56)\rangle,
\qquad
K_T=\langle(01)(34)(56)\rangle.
\]

The base set of transpositions is the following fourteen-edge graph:

\[
\begin{split}
T_0=\{&02,12,23,24,25,26,35,36,37,45,46,47,57,67\}.
\end{split}
\]

Here, for example, `02` denotes the transposition `(0 2)`. The two optional
transpositions are `(34)` and `(56)`. The remaining cases from the finite
group filter use subsets of this set, up to relabeling.

For \(K_D\), the conjugation orbits on \(T_0\) are

\[
\{02\},\ \{12\},\ \{23,24\},\ \{25,26\},\
\{35,46\},\ \{36,45\},\ \{37,47\},\ \{57,67\}.
\]

For \(K_T\), merge the first two singleton orbits into \(\{02,12\}\).
Each optional transposition commutes with either stabilizer generator.
Consequently a weighted sum with a common nonnegative weight on each
listed orbit, and arbitrary nonnegative optional weights, commutes with
\(K_D\) or \(K_T\). Zero weights are allowed and account for omitted
executable orbits.

These are exactly the weight symmetries needed in the residual cases. For
either stabilizer, every base-edge transposition represents a different
vertex coset. For \(K_D\), the only equality \(sK_D=tK_D\) with
distinct transpositions is the pair \(s=(34),t=(56)\): their product
must be the generator \((34)(56)\), whose two disjoint transposition
factors are uniquely determined. For \(K_T\), all transposition cosets
are distinct, since a product of two transpositions is even and the
nonidentity element of \(K_T\) is odd. Thus the stabilizer's action on
base-edge neighbors is its actual conjugation action on their unique
transposition labels. Invariance of the polar Hessian makes the weights
constant on precisely the listed conjugation orbits. For
\(K_D\), `(34)` and `(56)` represent the same vertex coset, so an actual
admissible view cannot execute both when both are legal. Allowing both
weights in the comparison only enlarges the class of operators covered
by the certificate.

## 2. Coordinate spaces and matrices

Let \(U=\{y\in\mathbb R^8:\sum_i y_i=0\}\) be the ordinary standard
representation. Let \(V\) be the Specht module \(S^{(4,4)}\), realized as
the kernel of the inclusion map

\[
D:\mathbb R^{\binom{[8]}4}\longrightarrow
  \mathbb R^{\binom{[8]}3},
\qquad
(Dz)_B=\sum_{A\supset B,\ |A|=4}z_A.
\]

Both spaces use their induced Euclidean inner products and the natural
permutation action. The action convention is
\((\rho(g)z)_A=z_{g^{-1}A}\), and similarly on ordinary coordinates.

For either \(K\), let the columns of \(X\) be a basis of \(V^K\), and
the columns of \(Y\) a basis of \(U^K\). Their dimensions are

| Stabilizer | \(\dim V^K\) | \(\dim U^K\) |
|---|---:|---:|
| \(K_D\) | 8 | 5 |
| \(K_T\) | 7 | 4 |

Write \(G_X=X^TX\) and \(G_Y=Y^TY\). They are positive definite; the
bases need not be orthonormal. For each listed orbit \(O_i\), define

\[
H_i=X^T\sum_{t\in O_i}(I-\rho_V(t))X,
\qquad
J_i=Y^T\sum_{t\in O_i}(I-\rho_U(t))Y.
\]

The action of a transposition is an orthogonal involution, so each
\(I-\rho(t)\), and hence each \(H_i,J_i\), is positive semidefinite.
For nonnegative orbit weights \(c_i\), the restricted Rayleigh quotients
are

\[
R_V(x)=\frac{x^T(\sum_i c_iH_i)x}{x^TG_Xx},
\qquad
R_U(y)=\frac{y^T(\sum_i c_iJ_i)y}{y^TG_Yy}.
\]

This use of the Gram matrices is essential: ordinary eigenvalues of the
coordinate matrices \(H_i\) would not be the required eigenvalues unless
the bases were orthonormal.

## 3. What the exact certificates establish

Each certificate supplies thirteen rational maps
\(A_a:\mathbb R^{\dim V^K}\to\mathbb R^{\dim U^K}\) and a symmetric
rational positive semidefinite matrix \(W\in\mathbb R^{13\times13}\).
For a symmetric target form \(Q\), define

\[
\Psi_W(Q)=\sum_{a,b=1}^{13}W_{ab}A_a^TQA_b.
\]

The verified matrix inequalities are

\[
\Psi_W(G_Y)-G_X\succeq0,
\qquad
H_i-\Psi_W(J_i)\succeq0\quad\text{for every listed orbit }i.
\tag{1}
\]

The files are `n8_frame_double_exact.json` and
`n8_frame_triple_exact.json`. The standalone
`verify_n8_frame_certificates.py` reconstructs the inclusion matrix,
involution actions, fixed spaces, Gram matrices, and all Laplacian forms
using rational arithmetic. It checks basis completeness, symmetry, and
positive semidefiniteness. Its PSD verification uses a positive definite
principal submatrix of full rank and a zero Schur complement, independently
of the Schur-pivot checks produced during extraction. The numerical
optimization and rational reconstruction are discovery steps; validity
depends only on these exact checks.

For the triple certificate the exact PSD ranks, in order
\(W\), Gram slack, then the seven energy slacks, are

\[
13,6,5,5,5,3,3,4,4.
\]

There is no action-orientation issue in the executable verifier. It forms
the row permutation indexed by \(p\). Every permutation used in the
matrix calculations is either a transposition or the order-two generator
of \(K\), so \(p=p^{-1}\); those matrices agree exactly with the action
convention above. No nonsymmetric group product is used as though it were
an involution.

## 4. The Rayleigh-quotient implication

Factor \(W\) over the real numbers as
\(W=\sum_\ell w_\ell w_\ell^T\), and set
\(B_\ell=\sum_a(w_\ell)_aA_a\). The factorization is used only in the
proof; the certificate verifier does not need to compute it. Equation (1)
becomes

\[
\sum_\ell\|B_\ell x\|_{G_Y}^2\ge\|x\|_{G_X}^2,
\qquad
\sum_\ell (B_\ell x)^TJ_i(B_\ell x)\le x^TH_ix.
\tag{2}
\]

Fix nonnegative weights \(c_i\), choose nonzero \(x\), and put
\(r=R_V(x)\ge0\). Multiplying the energy inequalities by \(c_i\) and
summing gives

\[
\sum_\ell (B_\ell x)^T\Bigl(\sum_i c_iJ_i\Bigr)(B_\ell x)
\le r\|x\|_{G_X}^2
\le r\sum_\ell\|B_\ell x\|_{G_Y}^2.
\]

The first inequality in (2) ensures that at least one \(B_\ell x\) is
nonzero. The displayed inequality therefore implies that at least one
nonzero image has \(R_U(B_\ell x)\le r\). Taking the minimum over \(x\)
proves

\[
\lambda_{\min}\bigl(L_U|_{U^K}\bigr)
\le
\lambda_{\min}\bigl(L_V|_{V^K}\bigr).
\tag{3}
\]

The same conclusion applies directly to the Rayleigh quotient of any
specified nonzero \(K\)-fixed source vector, without first minimizing it.

The optional transpositions `(34)` and `(56)` fix every vector in
\(U^K\), because a vector fixed by either stabilizer generator has equal
coordinates at 3 and 4, and at 5 and 6. Their standard energy is zero;
their source energy is positive semidefinite. Adding arbitrary
nonnegative optional weights therefore preserves (2) and (3).

## 5. Why this excludes a fourteen-dimensional orbit view

Suppose an admissible orbit polytope has affine direction module exactly
\(V=S^{(4,4)}\), with vertex stabilizer one of the two residual groups.
Translate its vertex barycenter to zero and average an inner product over
\(S_8\). Its vertices are \(p_{gK}=\rho_V(g)p\), with \(p\ne0\) and
\(p\in V^K\).

The invariant Izmestiev matrix has negative off-diagonal entries exactly
on polytope edges, exactly one negative eigenvalue, and kernel exactly
the coordinate-function space

\[
\mathcal C_V
=\{gK\mapsto\langle x,\rho_V(g)p\rangle:x\in V\}.
\]

Its kernel has dimension fourteen. Transitivity makes its diagonal
constant and its edge weights invariant under the vertex stabilizer, so
it has the form

\[
M=L-\lambda I,
\quad
(Lf)(gK)=\sum_{t\in T}c_t\bigl(f(gK)-f(gtK)\bigr),
\]

where the neighbor representatives \(T\) and positive weights \(c_t\)
have the orbit symmetries from Section 1. The polytope edge graph is
connected, hence \(\ker L\) consists exactly of constants. The signature
of \(M\) consequently implies

\[
\lambda>0,
\qquad
\lambda=\lambda_1^+(L),
\qquad
E_\lambda(L)=\mathcal C_V.
\tag{4}
\]

In particular, evaluating the coordinate equation at the base vertex
gives

\[
\sum_{t\in T}c_t(I-\rho_V(t))p=\lambda p.
\tag{5}
\]

Apply the frame inequality to the coordinates of \(p\). It gives a
standard \(K\)-fixed eigenvector \(y\ne0\) with eigenvalue
\(\mu\le\lambda\). More explicitly, the weighted standard operator
commutes with \(K\), so it preserves \(U^K\); minimizing its Rayleigh
quotient there produces such an eigenvector.

For every \(u\in U\), define a function on the same vertex set by

\[
F_u(gK)=\langle u,\rho_U(g)y\rangle.
\]

It is well-defined because \(y\) is \(K\)-fixed, and direct substitution
shows \(LF_u=\mu F_u\). Since \(U\) is irreducible and \(y\ne0\), the
map \(u\mapsto F_u\) is injective: the orbit of \(y\) spans \(U\).
Thus these functions form a seven-dimensional standard submodule of the
\(\mu\)-eigenspace. They have mean zero, because the standard
representation has no fixed vector.

If \(\mu=0\), these nonconstant functions contradict connectedness of
the quotient graph. If \(0<\mu<\lambda\), they contradict the first
positive eigenvalue assertion in (4). If \(\mu=\lambda\), they are
disjoint from \(\mathcal C_V\), since the standard representation and
\(S^{(4,4)}\) are nonisomorphic irreducibles. The \(\lambda\)-eigenspace
would then have dimension at least \(7+14=21\), contradicting (4).

All cases are impossible. This argument explicitly uses the entire
Izmestiev nullspace, so equality of the two eigenvalues is excluded as
well as strict inequality. Additional multiplicities in either
irreducible isotypic part cannot invalidate the argument: only one
nonzero standard matrix-coefficient copy is needed for the contradiction.

## Source for the polytope-matrix theorem

Ivan Izmestiev, *The Colin de Verdière number and graphs of polytopes*,
Theorem 2.4 and its proof, arXiv:0704.0349v3:
https://arxiv.org/abs/0704.0349v3 . The invariant Hessian construction and
the exact coordinate-function kernel are also recorded in the supplied
Q17 reference, Sections 2.1 and 3.

---

# Appendix F. The six exceptional simplex stabilizers

A one-factorization of \(K_6\) is a partition of its fifteen edges into five perfect matchings. The complete standard-library program `verify_s6_factorizations.py` enumerates all perfect matchings and then all partitions of this prescribed form. It verifies exactly that there are fifteen perfect matchings and six one-factorizations.

Let \(\mathcal F\) be the set of these six factorizations. Relabeling the vertices of \(K_6\) defines a homomorphism

\[
\Phi:S_6\longrightarrow \operatorname{Sym}(\mathcal F).
\]

The program constructs \(\Phi(g)\) for every one of the 720 permutations \(g\). It verifies that the 720 resulting permutations of \(\mathcal F\) are distinct. Consequently \(\Phi\) is an isomorphism onto the full symmetric group on \(\mathcal F\). In particular, \(\mathcal F\) is one orbit, and each stabilizer

\[
K_F=\{g\in S_6:gF=F\},\qquad F\in\mathcal F,
\]

has order \(720/6=120\).

The program also verifies that every transposition of the original six labels acts on \(\mathcal F\) as a product of three disjoint transpositions. After labeling \(\mathcal F\) by six new labels, \(\Phi\) is therefore an outer automorphism: an inner automorphism preserves cycle type and sends a transposition to a transposition.

For each \(F\), the common fixed-point set of \(K_F\) acting on \(\mathcal F\) is exactly \(\{F\}\). This follows directly from surjectivity of \(\Phi\): \(\Phi(K_F)\) is the full symmetric group on the other five factorizations. It is also checked explicitly by the program. Thus the six subgroups \(K_F\) are distinct, and each determines its factorization uniquely.

## Relation to the outer standard simplex

In \(\mathbb R^{\mathcal F}\), set

\[
u_F=e_F-\frac16\sum_{F'\in\mathcal F}e_{F'}.
\]

The six vectors \(u_F\) are the vertices of a simplex in the five-dimensional subspace where the coordinates sum to zero. The relabeling action is

\[
g\,u_F=u_{gF}.
\]

It is the standard action on six coordinates pulled back along \(\Phi\), namely the outer standard action of the original \(S_6\). Since the six vectors are distinct,

\[
\operatorname{Stab}_{S_6}(u_F)=K_F.
\]

This five-dimensional module is irreducible because \(\Phi\) is onto and the standard module for the full symmetric group on six coordinates is irreducible. An original transposition fixes no coordinate index in \(\mathcal F\), so its trace on this module is \(-1\). The exact \(S_6\) character table calculated by `verify_small_representations.py` identifies the unique five-dimensional irreducible with this trace as the partition \((2,2,2)\). Consequently every model of that irreducible module is equivariantly isomorphic to this factorization model; no classification of all automorphisms of \(S_6\) is required for this identification.

Accordingly, the six possible vertex stabilizers in this outer standard simplex correspond bijectively to the six one-factorizations of \(K_6\). Scaling the simplex, negating it, changing its linear coordinates equivariantly, or choosing a different order of its six coordinates does not change this collection of stabilizers. The uniqueness assertion here concerns this outer standard simplex action; it does not assert that all index-six subgroups of \(S_6\) are factorization stabilizers.

Run the complete verification with

```bash
python verify_s6_factorizations.py
```


## Gesture classes equal the factorization

Appendix A.5 shows that the five transposition classes reaching the five
other vertices form a one-factorization of the original position graph
\(K_6\). The base stabilizer \(K_F\) preserves that factorization:
conjugation permutes the five neighbor classes. But \(K_F\) fixes exactly
one factorization under the action above, namely \(F\). Consequently the
five gesture classes are precisely the five perfect matchings of \(F\).
The program checks this equality directly for all six base vertices.
Thus counting rainbow one-factorizations counts the actual admissible
outer-simplex stabilizers, with no unidentified multiplicity.
