# Q17 — Exact convex permutation displays

## Result

**A connected simple graph admits the required convex realization if and only if it is a path.** The one-vertex graph is included as a path.

More precisely, let \(H\) have vertex set \([n]\), and put

\[
S_H=\{(ij):\{i,j\}\in E(H)\}.
\]

There is a convex polytope whose vertices are distinct points \(v_\sigma\), indexed by \(\sigma\in S_n\), with

\[
v_\sigma\sim v_\tau
\quad\Longleftrightarrow\quad
\tau=\sigma s\text{ for some }s\in S_H,
\]

and with every left multiplication \(\sigma\mapsto g\sigma\) induced by an affine automorphism, **if and only if**

\[
|E(H)|=n-1
\qquad\text{and}\qquad
\max_{i\in[n]}\deg_H(i)\le 2.
\tag{1}
\]

For a connected graph these conditions say exactly that \(H\) is a path. They give a criterion directly in terms of the allowed swaps, requiring only an edge count and degree counts.

Every admissible realization has affine dimension \(n-1\). For \(n\ge3\), after translation and an equivariant linear change of coordinates, it is

\[
\operatorname{conv}\{\sigma a:\sigma\in S_n\},
\qquad
a\in W:=\left\{x\in\mathbb R^n:\sum_i x_i=0\right\},
\tag{2}
\]

where the entries of \(a\) are pairwise distinct and their increasing order is an ordering of the positions along \(H\). Here, explicitly,

\[
(\sigma a)_\ell=a_{\sigma^{-1}(\ell)}.
\tag{3}
\]

The proof uses two precisely stated external results: Izmestiev's polytope matrix theorem [1, Theorem 2.4] and the second-eigenspace theorem of Belotserkovskiy–Chen [2, Theorem 2.4 and Corollary 2.5, version 2]. All remaining deductions are given below.

## 1. Incident edges span the affine directions

We will use the following elementary convex-geometric fact.

**Lemma 1.** If \(p\) is a vertex of a \(d\)-dimensional convex polytope \(P\), then

\[
\operatorname{cone}\{q-p:q\text{ is adjacent to }p\}
=\operatorname{cone}(P-p).
\tag{4}
\]

Consequently the incident edge directions span the \(d\)-dimensional direction space of \(\operatorname{aff}P\), and the degree of \(p\) is at least \(d\).

**Proof.** Choose a linear functional with its unique minimum over \(P\) at \(p\). Cut \(P\) by a level hyperplane sufficiently close to \(p\) that every other vertex is strictly above it. The vertices of the resulting section are exactly the intersections with the edges incident to \(p\). Every ray from \(p\) through a point of \(P\setminus\{p\}\) meets that section. Expressing its intersection as a convex combination of section vertices gives (4). Since \(P-p\) spans its affine direction space, the remaining assertions follow. ∎

## 2. The two external results

### 2.1. A matrix determined by the convex polytope

Let \(P\subset V\) be full dimensional, with \(\dim V=d\ge2\), and let \(0\in\operatorname{int}P\). Index its vertices as \(p_u\). For support parameters \(h=(h_u)\) near the all-ones vector, define

\[
Q(h)=\{y\in V:\langle p_u,y\rangle\le h_u\text{ for every }u\}.
\]

Thus \(Q(\mathbf1)=P^\circ\). Set

\[
M_{u,v}
=-\left.
\frac{\partial^2\operatorname{vol}_d Q(h)}{\partial h_u\partial h_v}
\right|_{h=\mathbf1}.
\tag{5}
\]

Izmestiev's theorem says that \(M\) is symmetric, its off-diagonal entries are negative exactly on edges and zero elsewhere, it has exactly one negative eigenvalue counted with multiplicity, and

\[
\ker M
=\{(\langle x,p_u\rangle)_u:x\in V\},
\qquad
\dim\ker M=d.
\tag{6}
\]

These assertions do not assume that \(P\) is simple. The sign in (5) is the **negative** Hessian. [1, Theorem 2.4 and its proof]

### 2.2. The first positive eigenspace for swaps

For positive edge weights \(c_{ij}\) on a connected graph \(H\), define the weighted interchange Laplacian on functions \(f:S_n\to\mathbb R\) by

\[
(Lf)(\sigma)
=\sum_{\{i,j\}\in E(H)}c_{ij}
\bigl(f(\sigma)-f(\sigma(ij))\bigr).
\tag{7}
\]

Belotserkovskiy–Chen prove that, for \(n\ge3\), its entire first positive eigenspace, under the commuting left \(S_n\)-action, is a direct sum of standard representations \(W\), except when the weighted graph is a four-cycle with all four weights equal. In that exceptional case the eigenspace has dimension \(8\). [2, Theorem 2.4 and Corollary 2.5]

The exceptional case will be excluded explicitly. We use the full eigenspace assertion, not merely equality of the interchange and graph spectral gaps.

For clarity about the two actions, the regular bimodule decomposes as \(\mathbb R[S_n]\cong\bigoplus_\mu U_\mu\otimes U_\mu^*\). Right multiplication in (7) acts on the second factor; left relabelling acts on the first. The exclusion of every nonstandard irreducible in [2, Theorem 2.4] therefore gives exactly the stated conclusion for the commuting left action.

## 3. The affine label action determines a weighted interchange Laplacian

Suppose an admissible polytope \(P\) exists. The cases \(n=1,2\) are a point and a segment, respectively, so assume \(n\ge3\).

Translate by the vertex barycenter

\[
b=\frac1{n!}\sum_{\sigma\in S_n}v_\sigma
\]

and let \(V=\operatorname{aff}(P-b)\). Write \(p_\sigma=v_\sigma-b\) and \(p=p_e\). The barycenter is fixed by every label permutation, so the given action becomes a linear action

\[
\rho:S_n\longrightarrow\operatorname{GL}(V),
\qquad
\rho(g)p_\sigma=p_{g\sigma}.
\tag{8}
\]

Even if one initially specifies the affine maps separately, their restrictions to \(\operatorname{aff}P\) form this action: affine maps that agree on every vertex agree on the affine span.

The point \(0\) is in the interior of \(P-b\) relative to \(V\). Indeed, a supporting functional taking its maximum at the average of all vertices must take that same value at every vertex, and hence be constant on the affine span. Also,

\[
\operatorname{span}\{\rho(\sigma)p:\sigma\in S_n\}=V.
\tag{9}
\]

Average an inner product over \(S_n\). The action is then orthogonal. Since a one-dimensional polytope has only two vertices, \(n!\ge6\) implies \(d:=\dim V\ge2\), and the theorem in §2.1 applies.

### 3.1. Equivariance of the matrix

Use the indexed vertices \(p_\sigma\) in (5). Define

\[
(g\cdot h)_\sigma=h_{g^{-1}\sigma}.
\]

Orthogonality and (8) give

\[
Q(g\cdot h)=\rho(g)Q(h).
\]

Therefore their volumes agree. Differentiating at \(h=\mathbf1\) shows

\[
M_{g\sigma,g\tau}=M_{\sigma,\tau}.
\tag{10}
\]

This establishes invariance for the matrix defined in (5) directly.

Set

\[
\alpha=M_{e,e},
\qquad
c_s=-M_{e,s}>0\quad(s\in S_H),
\qquad
C=\sum_{s\in S_H}c_s.
\]

All diagonal entries equal \(\alpha\), and the only nonzero off-diagonal entries in row \(\sigma\) are

\[
M_{\sigma,\sigma s}=-c_s\quad(s\in S_H).
\]

If \((R_sf)(\sigma)=f(\sigma s)\), then

\[
M=\alpha I-\sum_{s\in S_H}c_sR_s
=L-\lambda I,
\qquad
\lambda=C-\alpha,
\tag{11}
\]

where \(L=\sum_s c_s(I-R_s)\) is exactly the operator in (7).

### 3.2. The coordinate space is the full first positive eigenspace

For the usual inner product on \(\mathbb R^{S_n}\),

\[
\langle f,Lf\rangle
=\frac12\sum_{\sigma\in S_n}\sum_{s\in S_H}
c_s\bigl(f(\sigma)-f(\sigma s)\bigr)^2.
\tag{12}
\]

Thus \(L\) is positive semidefinite. The edge transpositions of a connected graph generate \(S_n\): along a path, consecutive conjugations of edge transpositions produce a transposition of its endpoints, and all transpositions generate \(S_n\). Consequently the Cayley graph is connected. Equation (12) then shows that the zero eigenspace consists exactly of the constant functions and is one dimensional.

The eigenvalues of \(M\) are the eigenvalues of \(L\) shifted by \(-\lambda\). By (6), \(M\) has a nonzero kernel and exactly one negative eigenvalue. It follows that

\[
\lambda=\lambda_2(L)>0,
\qquad
\ker M=E_{\lambda_2(L)}(L),
\tag{13}
\]

where \(\lambda_2(L)\) denotes the least positive eigenvalue. To see the first equality directly, the zero eigenvalue of \(L\) must shift to a negative eigenvalue of \(M\); the next distinct eigenvalue must shift to zero, since any smaller positive eigenvalue than \(\lambda\) would produce a second negative eigenvalue.

By (6), the map

\[
T:V\longrightarrow\mathbb R^{S_n},
\qquad
(Tx)(\sigma)=\langle x,p_\sigma\rangle
\tag{14}
\]

is an isomorphism onto the entire eigenspace in (13). It intertwines \(\rho\) with the left action \((g\cdot f)(\sigma)=f(g^{-1}\sigma)\), because

\[
(T\rho(g)x)(\sigma)
=\langle x,p_{g^{-1}\sigma}\rangle
=(g\cdot Tx)(\sigma).
\tag{15}
\]

Hence the affine direction space of the proposed realization is precisely this full eigenspace as an \(S_n\)-module.

## 4. Only one standard summand can occur

First exclude the exceptional weighted graph in §2.2. If \(H=C_4\) and all four \(c_s\) are equal, (13) and [2, Corollary 2.5] imply \(d=8\). But every vertex of the required Cayley graph has degree \(4\), so Lemma 1 gives \(d\le4\). This is a contradiction.

In every other case, §2.2 and (15) imply

\[
V\cong W^{\oplus r}
\quad\text{for some }r\ge1.
\tag{16}
\]

The following argument excludes \(r\ge2\).

Suppose there are at least two copies and identify the action as in (16), using the usual Euclidean inner product on each \(W\). Write the first two entries of the base vertex as

\[
p=(a,b,\ldots),\qquad a,b\in W.
\]

Because the orbit spans \(V\), its projection onto either copy cannot be zero. In particular, \(a\) and \(b\) are not both zero. Define

\[
\ell(y_1,y_2,\ldots)
=\langle b,y_1\rangle-\langle a,y_2\rangle.
\tag{17}
\]

This functional is nonzero: its value at \((b,-a,0,\ldots)\) is \(\|a\|^2+\|b\|^2>0\).

Every transposition acts on \(W\) by an orthogonal involution, so its matrix is self-adjoint. For any transposition \(s\),

\[
\ell(\rho(s)p)
=\langle b,sa\rangle-\langle a,sb\rangle=0,
\qquad
\ell(p)=0.
\tag{18}
\]

All neighbors of \(p\) are \(\rho(s)p\) for \(s\in S_H\). Thus (18) says that a nonzero linear functional annihilates every edge direction incident to \(p\). Lemma 1 says those directions span \(V\), a contradiction.

Therefore

\[
r=1,
\qquad V\cong W,
\qquad d=n-1.
\tag{19}
\]

This argument explains why increasing the dimension cannot furnish additional exact displays.

## 5. A single standard orbit forces a path

Use the equivariant linear isomorphism \(V\cong W\) from (19), and let \(a\in W\) be the image of \(p\). The polytope becomes

\[
P(a)=\operatorname{conv}\{\sigma a:\sigma\in S_n\}.
\tag{20}
\]

The entries of \(a\) must be pairwise distinct. If \(a_i=a_j\) with \(i\ne j\), then \((ij)a=a\), contradicting the required distinctness of the vertices indexed by \(e\) and \((ij)\).

Let

\[
a_{i_1}<a_{i_2}<\cdots<a_{i_n}.
\tag{21}
\]

We now determine all edges at \(a\), including the assertion that there are no others.

Put \(u_k=e_{i_k}-e_{i_{k+1}}\) for \(1\le k<n\). For any \(y=\sigma a-a\), define

\[
b_k=\sum_{r=1}^k y_{i_r}.
\]

The values \((\sigma a)_{i_1},\ldots,(\sigma a)_{i_k}\) are some \(k\) distinct entries of \(a\), whereas \(a_{i_1},\ldots,a_{i_k}\) are its \(k\) smallest entries. Hence \(b_k\ge0\). Since \(\sum_i y_i=0\), direct subtraction gives

\[
y=\sum_{k=1}^{n-1}b_ku_k.
\tag{22}
\]

Conversely,

\[
(i_k\ i_{k+1})a-a
=(a_{i_{k+1}}-a_{i_k})u_k,
\tag{23}
\]

with a strictly positive scalar. Equations (22)–(23) prove

\[
\operatorname{cone}(P(a)-a)
=\operatorname{cone}\{u_1,\ldots,u_{n-1}\}.
\tag{24}
\]

The vectors \(u_1,\ldots,u_{n-1}\) are linearly independent. For example, the \(i_1\)-coordinate of a linear relation first makes its first coefficient zero, and successive coordinates make all remaining coefficients zero. Thus the extreme rays of (24) are precisely \(\mathbb R_{\ge0}u_k\).

By the vertex-section argument of Lemma 1, extreme rays of the tangent cone correspond exactly to incident edges. The transposed points in (23) are vertices: every distinct vector in a permutation orbit has the same norm, and its inner product with itself strictly exceeds its inner product with every other orbit vector. Therefore the endpoint on each ray is exactly the indicated transposed vertex. We obtain

\[
N_{P(a)}(a)
=\{(i_k\ i_{k+1})a:1\le k<n\}.
\tag{25}
\]

Comparing (25) with the stipulated edge set, using the injectivity of \(\sigma\mapsto\sigma a\), gives

\[
E(H)=\{\{i_k,i_{k+1}\}:1\le k<n\}.
\tag{26}
\]

Thus \(H\) is a path. This proves necessity and the claimed description of all admissible realizations.

## 6. Explicit construction for every path

Let the named positions in path order be

\[
i_1-i_2-\cdots-i_n.
\]

For each state \(\sigma:[n]\to[n]\), interpreted as assigning label \(\sigma(i)\) to position \(i\), define

\[
\boxed{
v_\sigma
=\sum_{k=1}^n\left(k-\frac{n+1}{2}\right)e_{\sigma(i_k)},
\qquad
P_H=\operatorname{conv}\{v_\sigma:\sigma\in S_n\}.
}
\tag{27}
\]

These formulas verify every requirement:

1. **Exactly one vertex per state.** The \(n\) coefficients in (27) are distinct, so different states give different points. The points have equal norm; each is uniquely exposed by its own inner product functional, as above. The convex hull of a finite set has no additional vertices.
2. **Exactly the legal edges.** Formula (25) gives the incident edges at \(v_e\). Applying the coordinate permutation \(\sigma\) shows that the neighbors of \(v_\sigma\) are exactly
   \[
   v_{\sigma(i_k\ i_{k+1})},\qquad 1\le k<n.
   \]
   Right multiplication here exchanges the labels at the two named positions, as required.
3. **The prescribed label action.** Let \(\rho(g)e_\ell=e_{g(\ell)}\). Then
   \[
   \rho(g)v_\sigma=v_{g\sigma}.
   \]
   These are linear automorphisms of \(P_H\).
4. **Dimension.** All coordinate sums are zero. The \(n-1\) incident edge directions in (23) are linearly independent, so \(\dim P_H=n-1\).

For \(n=1\), (27) gives the point \(0\). For \(n=2\), it gives a segment. Thus the construction also covers the small cases.

More generally, any strictly increasing real numbers \(t_1<\cdots<t_n\), after subtracting their mean, may replace the centered integers in (27). The same proof gives the same exact swap graph.

## 7. The two controls and the graphicahedron precedent

**Path.** Construction (27) is the permutohedron with its coordinates indexed by labels and its coefficient order determined by the named positions along the path. It realizes right multiplication by adjacent-position swaps and left multiplication by arbitrary relabellings simultaneously.

**Triangle.** If \(H=K_3\), its three edge transpositions are all transpositions of \(S_3\). Every even permutation is adjacent to every odd permutation: the quotient of an even and an odd permutation is one of those three transpositions. The state graph is therefore \(K_{3,3}\). A realization would have dimension at most \(3\) by Lemma 1. Dimensions \(0\) and \(1\) have too few vertices, and a two-dimensional polytope has a cycle as its graph. In dimension \(3\), the boundary gives a planar embedding of the graph, whereas \(K_{3,3}\) is nonplanar. Indeed, Euler's formula and the fact that every face in a planar embedding of this simple bipartite graph would have length at least \(4\) give \(9\le2\cdot6-4=8\), a contradiction. This recovers the requested obstruction independently of the spectral proof. Standard convex-polytope graph facts are treated in [4, Chapters 3–4].

**Graphicahedra.** The graphicahedron construction supplies an abstract polytope with the specified Cayley graph; its abstract nature is explicit in [3]. It does not assert a convex realization for every graph. The necessity proof above starts with an actual convex polytope and uses its polar volume. Sufficiency is established by the concrete convex hull (27), with the action and all edges checked directly.

## References

1. Ivan Izmestiev, *The Colin de Verdière number and graphs of polytopes*, arXiv:0704.0349v3. Theorem 2.4 and its proof give the negative-Hessian construction, its spectral signature, and its exact coordinate-function kernel. [Versioned paper](https://arxiv.org/abs/0704.0349v3) · [PDF](https://arxiv.org/pdf/0704.0349v3).
2. Dennis Belotserkovskiy and Joe P. Chen, *Uniqueness of the second eigenspace of the interchange process*, arXiv:2511.03402v2, revised 24 July 2026. Theorem 2.4 and Corollary 2.5 give the standard-module conclusion and the uniform-four-cycle exception. [Versioned paper](https://arxiv.org/abs/2511.03402v2) · [PDF](https://arxiv.org/pdf/2511.03402v2).
3. Gabriela Araujo-Pardo, Maria Del Río-Francos, Mariana López-Dudet, Deborah Oliveros, and Egon Schulte, *The Graphicahedron*, arXiv:0910.3908v1. [Paper](https://arxiv.org/abs/0910.3908) · [PDF](https://arxiv.org/pdf/0910.3908).
4. Günter M. Ziegler, *Lectures on Polytopes*, Graduate Texts in Mathematics 152. [Publisher DOI](https://doi.org/10.1007/978-1-4613-8431-1).

## Resolution status

The graph criterion, necessity in every finite real dimension, sufficiency, explicit realization, exact label action, path control, triangle control, and distinction from abstract graphicahedra are all resolved above. The necessity proof uses the two external theorems stated in §2; it leaves no additional conjecture or graph family undecided.
