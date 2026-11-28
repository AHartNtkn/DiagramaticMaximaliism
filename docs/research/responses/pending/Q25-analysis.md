# Q25 — partial results; the unrestricted closure decision remains unresolved

## Status

This document does **not** resolve Q25-request-01. It establishes neither a total algorithm deciding zero distance nor an undecidability reduction. In particular, its finite-sample reduction, fixed-size decision, and computability statements are not presented as a decision of the unrestricted problem.

The proved results are:

1. Every rational positive-band limit has a finite positive matrix-measure form. Zero-distance membership is independent of the nondegenerate positive band.
2. The target's constant grounding term can be removed without changing closure membership. Disconnected static limits reduce to noncrossing, independent terminal blocks. Singleton blocks have explicit finite synthesis.
3. For every specified vertex bound, closure is exactly finite synthesis with independently pinned interior vertices. This gives a total decision and refinement algorithm at that specified bound.
4. Targets whose proper residues are diagonal have a complete closure decision and explicit refinement construction.
5. The two controls in the request have, respectively, an explicit refinement rule and an explicit positive distance lower bound.
6. A precision-dependent size bound and even a computable distance do not, by themselves, decide zero distance. A fixed computably presented approximation family demonstrates this logical distinction.
7. The entire terminal slope can be extracted from a disk limit. Frequency shifts preserve normalized closure up to the first measured pole, including shifts past small physical rates of the approximants (§14).
8. The first residue factors into simultaneously drawable stars. This decides the one-pole class with rim-supported constant mutual couplings (§15).
9. A single common terminal direction, with arbitrary pole count and static coupling, reduces to finite static synthesis with one interior mark (§16).
10. Every one-pole target has a total closure decision, for arbitrary static couplings and residue rank. Sections 17–19 prove that its normalized connected blocks have finite exact disks whenever they belong to closure. The proof includes exact static attainment for marked limits with uncoupled interior marks.
11. Two-pole targets on at most three terminals admit a total decision (§20). The triangle-free interaction tests also survive closure, giving decisions at arbitrary terminal counts for the pole patterns in §21.

12. A separate bound covers arbitrary pole counts and static couplings when each terminal sees at most one pole (§22).

Sections 11 and 23 identify the surviving decision. It suffices to consider floating, statically connected targets with zero slope, at least two measured poles, and at least two terminal coupling directions. The request and its cited analyses are listed in §12.

## 1. Model and conventions

Let \(T=\{1,\ldots,n\}\) be the terminals in their specified cyclic order. Each physical graph is connected and embedded in a closed disk; its intersection with the disk boundary consists exactly of these terminals. For edge stiffnesses \(c_{vw}>0\) and vertex masses \(m_v\ge0\), define

\[
E_z(u)=\sum_{vw}c_{vw}(u_v-u_w)^2+z\sum_v m_vu_v^2.
\]

For prescribed terminal displacement \(x\),

\[
x^{\mathsf T}V(z)x=\min_{u_T=x}E_z(u).
\tag{1}
\]

All vertex displacements are scalar. The same stiffnesses and masses are used for every \(z\). Denote the uniform operator norm on a band \(J\) by \(\|\cdot\|_J\).

For disjoint ordered terminal lists \(P=(p_1,\ldots,p_k)\) and \(Q=(q_1,\ldots,q_k)\) with cyclic order \(p_1,\ldots,p_k,q_k,\ldots,q_1\), the signed circular minor of a matrix \(A\) means \((-1)^k\det A_{P,Q}\). This fixes the sign convention used below.

“Disk closure” below means the closure of the physical response functions in this norm. Disconnected graphs and pinned vertices are used only in explicitly stated intermediate constructions. The final approximants are connected physical disks.

## 2. Analytic form of every rational band limit

### Proposition 2.1

If a symmetric rational matrix \(W\), regular on a nondegenerate positive band, is in the disk closure, then

\[
W(z)=B+zD+\sum_{\ell=1}^{s}
       \frac{zR_\ell}{\lambda_\ell(z+\lambda_\ell)},
\tag{2}
\]

where the distinct rates \(\lambda_\ell\) are positive real algebraic numbers,

\[
B\succeq0,\qquad R_\ell\succeq0,\qquad
D\ \text{is diagonal and nonnegative}.
\tag{3}
\]

Zero residues are omitted. In particular, \(W\) is regular at zero, all its finite poles are simple and negative, and its polynomial part has degree at most one. Necessarily,

\[
B_{ij}\le0\quad(i\ne j),\qquad B\mathbf1\ge0.
\tag{4}
\]

The pole, residue, and matrix conditions in (2)–(4) are decidable from the rational input.

### Proof: compact positive matrix measures

First eliminate the massless interior vertices of a finite physical graph. Their spring Dirichlet matrix is positive definite, and its inverse is entrywise nonnegative. Elimination preserves nonpositive off-diagonal entries in the reduced spring matrix. Mass normalization on the remaining positive-mass interior vertices gives

\[
V(z)=A+zD-C^{\mathsf T}(K+zI)^{-1}C,
\]

with \(K\succ0\), \(C\ge0\) entrywise, and \(D\) diagonal and nonnegative. For each spectral projection \(P_\lambda\) of \(K\),

\[
R_\lambda=C^{\mathsf T}P_\lambda C\succeq0.
\]

Since \(V(0)\) is a static spring response,

\[
V(z)=V(0)+zD+
       \sum_\lambda\frac{zR_\lambda}{\lambda(z+\lambda)}.
\tag{5}
\]

Use the compact rate coordinate \(u=(1+\lambda)^{-1}\) and kernel

\[
k_z(u)=\frac{z}{1+(z-1)u},\qquad 0\le u\le1.
\]

Equation (5) is

\[
V(z)=\int_0^1k_z(u)\,d\nu(u),
\tag{6}
\]

for a positive semidefinite matrix measure. Its atoms are \(V(0)\) at \(u=1\), \(D\) at \(u=0\), and \(R_\lambda/[\lambda(1+\lambda)]\) at \(u=(1+\lambda)^{-1}\).

Suppose \(V_j\to W\) uniformly on the declared band. Choose a rational \(c\) strictly between its endpoints and temporarily replace \(z\) by \(cz\). This multiplies each physical mass by \(c\), preserves the graph class, and places \(1\) in the interior of the rescaled band. For the remainder of the moment argument, \(W,V_j\) denote these rescaled functions.

For the measures in (6),

\[
\operatorname{tr}\nu_j([0,1])=\operatorname{tr}V_j(1).
\]

These total masses are bounded. Positive matrix measures on a compact interval with bounded trace admit a weakly convergent subsequence. This follows, for example, by weak compactness for their finitely many scalar entries: positivity bounds the total variation of every off-diagonal entry by the diagonal masses. Write its limit as \(\nu\).

For every positive compact interval \(J\), the kernels \(k_z(u)\) and their derivatives with respect to \(z\) are uniformly bounded on \(J\times[0,1]\). Weak convergence, followed by a finite mesh in \(J\), therefore gives local uniform convergence

\[
V_j(z)\longrightarrow F(z):=\int_0^1 k_z(u)\,d\nu(u).
\tag{7}
\]

On the rescaled band, \(F=W\).

### Proof: rationality forces finite spectral support

For sufficiently small \(|t|\),

\[
\frac{F(1-t)}{1-t}
 =\int_0^1\frac{d\nu(u)}{1-tu}
 =\sum_{k\ge0}M_kt^k,\qquad
M_k=\int_0^1u^k\,d\nu(u).
\tag{8}
\]

The left side agrees near zero with the rational matrix \(W(1-t)/(1-t)\). Choose a nonzero polynomial \(q(t)\in\mathbb Q[t]\),

\[
q(t)=\sum_{j=0}^{d}q_jt^j,\qquad q_0\ne0,
\]

such that \(q(t)W(1-t)/(1-t)=P(t)\) is a polynomial matrix of degree at most \(h\). Comparing coefficients beyond that degree gives

\[
\sum_{j=0}^{d}q_jM_{k-j}=0
\quad(k>h,\ k\ge d).
\]

Put

\[
Q(u)=\sum_{j=0}^{d}q_j u^{d-j},
\qquad m_0=\max(0,h+1-d).
\]

Then

\[
\int u^mQ(u)\,d\nu(u)=0\quad(m\ge m_0).
\]

Taking the linear combination prescribed by the coefficients of \(Q\), and then taking traces, gives

\[
\int_0^1u^{m_0}Q(u)^2\,d\operatorname{tr}\nu(u)=0.
\tag{9}
\]

The integrand is nonnegative. Since \(Q\ne0\), the measure is supported on the finite set

\[
\{0\}\cup\{u\in[0,1]:Q(u)=0\}.
\]

A positive semidefinite matrix measure has no mass where its trace measure has none. Thus \(\nu\) is finitely supported. Equation (7) is consequently rational. Equality with \(W\) on a nonempty interval is a rational identity. Its endpoint atoms and interior atoms give (2), initially with \(D\succeq0\). Undoing the parameter rescaling preserves this form.

This argument bounds the target's spectral support. It does not bound physical vertices, masses, invisible eigenvalues, or the sizes of approximating graphs.

### Proof: scalar-network signs and diagonal slope

For a physical network, let \(H(z)x\) be the minimizing displacement vector in (1), including the terminal rows. The interior Dirichlet matrix is positive definite with nonpositive off-diagonal entries, so its inverse is nonnegative. It follows that

\[
H(z)\ge0,\qquad H(z)\mathbf1\le\mathbf1.
\]

The second inequality follows by comparing the uniform terminal drive with the constant displacement one; the mass term makes the latter a supersolution. Schur complementation and the terminal force equation give

\[
V_{ij}(z)\le0\quad(i\ne j),\qquad V(z)\mathbf1\ge0.
\tag{10}
\]

Differentiating the minimized quadratic form gives

\[
V'(z)=H(z)^{\mathsf T}MH(z).
\tag{11}
\]

Thus \(V'(z)\) is completely positive: it is a sum of matrices \(vv^{\mathsf T}\) with \(v\ge0\). In particular, every entry of \(V'(z)\) is nonnegative.

The derivative kernels in (6) are jointly continuous on \(J\times[0,1]\) for each positive compact interval \(J\). Weak convergence and a finite mesh in \(J\) therefore give uniform convergence of the derivatives. The completely positive cone in fixed matrix dimension is closed. To see closedness directly, normalize each nonnegative vector in a Gram sum to unit length, use conic Carathéodory to retain at most \(n(n+1)/2\) terms, and use the trace to bound the sum of their coefficients. Compactness then gives a Gram sum for a limit.

Therefore (10), entrywise \(W'(z)\ge0\), and complete positivity of \(W'(z)\) hold for the target. Since

\[
\lim_{z\to\infty}\frac{W(z)}z
 =\lim_{z\to\infty}W'(z)=D,
\]

the off-diagonal entries of \(D\) are both nonpositive and nonnegative. They vanish. Taking \(z\downarrow0\) in (10) proves (4).

Algebraic factorization, real root isolation, and matrix positive-semidefiniteness tests decide (2)–(4). Signs of rational entries for all \(z>0\) are also decidable by real quantifier elimination. For example, complete positivity of \(W'(z)\) for every \(z>0\) can be expressed using at most \(n(n+1)/2\) nonnegative Gram vectors and quantified over \(z\). These are necessary tests, not a sufficient characterization. ∎

## 3. Band independence and the finite-sample reduction

### Corollary 3.1

For a rational target regular on one nondegenerate positive band, membership in that band's disk closure implies regularity on the entire positive axis and membership in the closure on every positive compact band. Hence, whenever the distances are defined,

\[
d_{[a,b]}(W)=0
\iff
d_{[c,d]}(W)=0
\qquad(0<a<b,\ 0<c<d).
\tag{12}
\]

This concerns zero distance; it does not assert equality of the distances.

**Proof.** The subsequence in (7), together with the finite-support argument, converges to \(W\) uniformly on every positive compact interval. Apply the same implication with the two bands exchanged. ∎

The finite-sample estimate in Appendix Q of [R1] applies to every target of form (2), including \(B\mathbf1\ne0\). Here is the interpolation argument, specifying why grounding does not change it.

Choose \(m=2s+3\) distinct positive rational samples \(z_1,\ldots,z_m\), and put

\[
u_\ell=(1+\lambda_\ell)^{-1},\quad
p(u)=u(1-u)\prod_{\ell=1}^{s}(u-u_\ell)^2,\quad
q(u)=\prod_{j=1}^{m}[1+(z_j-1)u].
\]

The sample kernels span the \(m\)-dimensional space

\[
\{H(u)/q(u):\deg H\le m-1\}.
\]

Independence follows by inspecting their distinct poles; a sample at \(1\), if present, supplies the remaining constant kernel. In particular,

\[
w(u):=p(u)/q(u)=\sum_j c_jk_{z_j}(u)\ge0.
\]

For the target measure, \(\int w\,d\nu_*=0\): the factor \(u(1-u)\) deals with both endpoint atoms, regardless of their matrix weights.

If a physical response \(V\) has sample error at most \(\eta\), then

\[
0\preceq\int w\,d\nu,\qquad
\left\|\int w\,d\nu\right\|_{\rm op}
\le\eta\sum_j|c_j|.
\tag{13}
\]

For each \(z\) in a fixed positive compact interval \(J\), let \(H_z\) have degree at most \(m-2\), matching \(qk_z\) in value at \(0,1\) and in value and first derivative at every \(u_\ell\). These \(m-1\) Hermite conditions determine \(H_z\). Write

\[
H_z/q=\sum_j b_j(z)k_{z_j},\qquad
E_z=(qk_z-H_z)/p.
\]

Put \(d_z(u)=1+(z-1)u\). The Hermite conditions give the polynomial divisibility

\[
zq(u)-d_z(u)H_z(u)=p(u)R_z(u).
\]

Thus \(E_z=R_z/d_z\), which removes the apparent singularities at the interpolation nodes. Its remaining denominator is positive on \(J\times[0,1]\), so \(E_z\) is jointly continuous and uniformly bounded there. The difference between \(k_z\) and its sample interpolant is \(wE_z\). Positivity gives

\[
-\|E_z\|_\infty\int w\,d\nu
\preceq\int wE_z\,d\nu
\preceq\|E_z\|_\infty\int w\,d\nu.
\]

Combining this with (13) yields an effective constant \(C_J\) such that

\[
\boxed{\ \|V-W\|_J
\le C_J\max_j\|V(z_j)-W(z_j)\|_{\rm op}.\ }
\tag{14}
\]

The coefficients are algebraic or rational functions of \(z\) over algebraic numbers. Quantifier elimination finds an integer bound for them on the compact domain.

Thus simultaneous closure at these finitely many samples is equivalent to band closure. The remaining quantification is still over arbitrarily large disk graphs; (14) does not eliminate it.

## 4. Removing constant grounding

### Theorem 4.1

Suppose \(W\) satisfies the necessary form and signs above. Define

\[
g=W(0)\mathbf1\ge0,\qquad
\widetilde W(z)=W(z)-\operatorname{diag}(g).
\]

Then

\[
\boxed{\ W\text{ is in the disk closure}
\iff \widetilde W\text{ is in the disk closure}.\ }
\tag{15}
\]

The operation is subtraction of a specified diagonal matrix. It does not impose force balance on the original target.

### Forward implication

For any physical response \(V\) and \(t>0\), the function

\[
(T_tV)(z)=V(z+t)-\operatorname{diag}(V(t)\mathbf1)
\tag{16}
\]

is a physical disk response on the same graph. This is the positive-parameter case of the construction in [R2].

To verify it, set \(Q=L+tM\), prescribe \(h_T=\mathbf1\), and solve \((Qh)_I=0\). Inverse positivity and connectedness give \(h_v>0\). Set \(A_h=\operatorname{diag}(h)\), replace spring \(vw\) by stiffness \(h_vh_wc_{vw}\), and replace mass \(m_v\) by \(h_v^2m_v\). The new spring Laplacian is

\[
L'=A_hQA_h-\operatorname{diag}(A_hQh).
\]

Its row sums vanish and its off-diagonal entries are the negatives of the specified positive spring stiffnesses. The correction vanishes at interior vertices and equals \(V(t)\mathbf1\) at the terminals. Schur complementation of \(L'+zA_hMA_h\) proves (16).

If \(W\) belongs to the closure, Corollary 3.1 supplies approximants on every positive compact interval. For fixed \(t>0\), applying (16) shows that

\[
W(z+t)-\operatorname{diag}(W(t)\mathbf1)
\]

also belongs to the closure. As \(t\downarrow0\), these rational functions converge uniformly on the declared band to \(\widetilde W\). Closure is closed, proving the forward implication.

### Reverse implication and quantitative construction

At every terminal with \(g_i>0\), attach a private leaf by a spring of stiffness \(g_i\), with leaf mass \(g_iN\). Its response contribution is

\[
g_i\frac{Nz}{1+Nz}\,e_ie_i^{\mathsf T}.
\]

The sum of these contributions differs from \(\operatorname{diag}(g)\) by at most

\[
\frac{\max_i g_i}{1+Na}
\tag{17}
\]

on \([a,b]\). The leaves fit in separate sectors at their terminals and preserve connectedness. Add them to sufficiently accurate approximants for \(\widetilde W\), then increase \(N\). ∎

## 5. Reduction to statically connected terminal blocks

Let \(L=\widetilde W(0)\). It is a Laplacian: it is symmetric, has nonpositive off-diagonal entries, and satisfies \(L\mathbf1=0\).

If \(W\) is in the closure and \(L_{ij}=0\) for distinct terminals, then

\[
\widetilde W_{ij}(0)=0,\qquad
\widetilde W'_{ij}(z)\ge0,\qquad
\widetilde W_{ij}(z)\le0.
\]

It follows that

\[
L_{ij}=0\ \Longrightarrow\ \widetilde W_{ij}(z)\equiv0.
\tag{18}
\]

In particular, \(\widetilde W\) is block diagonal on the connected components of the support graph with edges \(ij\) whenever \(L_{ij}<0\).

### Extracting one block preserves closure

Let \(V_N\to\widetilde W\) uniformly on the declared band. Let \(I\) be one nonempty proper block and \(J\) the remaining terminal labels. Write a disk approximant as

\[
V_N=
\begin{pmatrix}
A_N&-F_N\\
-F_N^{\mathsf T}&B_N
\end{pmatrix},
\qquad F_N\ge0.
\]

Demote the labels in \(J\) to interior vertices, retaining their masses. Enlarge the disk boundary near the demoted labels, keeping the retained labels on the boundary. The old graph then meets the new boundary exactly at \(I\). It remains connected and planar with the inherited terminal order. Its response is

\[
S_N=A_N-F_NB_N^{-1}F_N^{\mathsf T}.
\]

The principal matrix \(B_N\) is positive definite: the response at positive \(z\) dominates the connected static response, whose proper principal matrices are positive definite. Also \(B_N^{-1}\ge0\). The response row-sum inequality gives

\[
B_N\mathbf1-F_N^{\mathsf T}\mathbf1\ge0,
\qquad
0\le B_N^{-1}F_N^{\mathsf T}\mathbf1\le\mathbf1.
\]

Hence the symmetric nonnegative matrix
\(C_N=F_NB_N^{-1}F_N^{\mathsf T}\) satisfies

\[
\|C_N\|_{\rm op}
\le\max_{i\in I}\sum_{j\in J}(F_N)_{ij}.
\tag{19}
\]

The right side tends uniformly to zero because the target cross block is zero. Thus \(S_N\to\widetilde W_{II}\), without requiring a lower bound on the eigenvalues of \(B_N\).

### The terminal partition is noncrossing

For each physical \(V(z)\), equation (16) evaluated at zero shows that

\[
V(z)-\operatorname{diag}(V(z)\mathbf1)
\]

is a static circular planar response. The signed circular minors are nonnegative by the static response theorem [S1]. They depend only on off-diagonal entries for disjoint terminal lists, so they pass to the limit and then to \(z=0\), giving the same inequalities for \(L\).

If two support components alternate around the boundary, draw their support edges as straight chords. Connected paths joining alternating pairs force an intersection between an edge of one component and an edge of the other. Choose those edges \(ab\) and \(cd\), with cyclic order \(a,c,b,d\). Cross-component entries vanish, whereas \(L_{ab}<0\) and \(L_{cd}<0\). The circular minor with rows \((a,c)\), columns \((d,b)\), is

\[
\det
\begin{pmatrix}
0&L_{ab}\\
L_{cd}&0
\end{pmatrix}
=-L_{ab}L_{cd}<0,
\]

a contradiction. The partition must therefore be noncrossing.

### Assembly and singleton synthesis

Conversely, a noncrossing partition permits independent block disks to be embedded in disjoint disk-shaped neighborhoods of the convex hulls of their terminal sets. Use a thin lens for a two-terminal block. Their union has exactly the block-diagonal response.

Connect all original terminals by a path along consecutive boundary arcs, within a sufficiently thin outer collar. If the total added stiffness is \(\delta\), its response norm is at most \(2\delta\), because a terminal spring of stiffness \(c\) contributes
\(c(e_i-e_j)(e_i-e_j)^{\mathsf T}\), of norm \(2c\). The final graph is connected and its additional error tends to zero with \(\delta\).

A singleton block has the scalar form

\[
w(z)=dz+\sum_\ell\frac{zr_\ell}{\lambda_\ell(z+\lambda_\ell)},
\qquad d,r_\ell\ge0.
\]

Give its terminal mass \(d\). For each nonzero \(r_\ell\), attach a private leaf with

\[
c_\ell=\frac{r_\ell}{\lambda_\ell},
\qquad m_\ell=\frac{r_\ell}{\lambda_\ell^2}.
\tag{20}
\]

The leaf contributes

\[
\frac{c_\ell m_\ell z}{c_\ell+m_\ell z}
=\frac{zr_\ell}{\lambda_\ell(z+\lambda_\ell)}.
\]

This is exact one-port synthesis. The weak rim path then connects these pieces to the other blocks.

### Exact scope of the reduction

The following preprocessing is effective:

- Reject failure of (2)–(4).
- Compute \(g\), \(\widetilde W\), and the support components of \(L\).
- Reject a nonzero rational cross-block entry or a crossing component partition.
- Synthesize every singleton block by (20).
- Retain the finitely many non-singleton blocks as the remaining closure questions.

If no non-singleton blocks remain, accept and use the singleton, grounding, and weak-rim constructions.

For each retained block,

\[
\widetilde W(0)\mathbf1=0,\qquad
\operatorname{rank}\widetilde W(0)=|I|-1.
\tag{21}
\]

Subject to the preprocessing checks, the original target is in the closure if and only if every retained block is in its inherited disk closure. Both directions were proved above. Consequently Q25 on its full input class is decidable if and only if it is decidable on rational targets of form (2) whose slope is nonnegative diagonal and whose static matrix is a Laplacian of rank \(n-1\), even on one fixed band such as \([1,2]\). This is a reduction to the remaining problem, not its decision.

## 6. Complete characterization with a specified vertex budget

Fix \(N\ge n\), and let \(d_N(W)\) be the distance when physical graphs are restricted to at most \(N\) vertices.

A pinned disk is a finite disk graph with positive finite spring stiffnesses, nonnegative finite masses at unpinned vertices, and specified interior vertices whose displacement is fixed at zero. The terminals are distinct and unpinned. Different pinned vertices remain different vertices of the graph; equality of their prescribed displacement is not a vertex identification. The graph may be disconnected.

### Theorem 6.1

\[
\boxed{\ d_N(W)=0
\iff
W\text{ is the exact response of a pinned disk on at most }N
\text{ vertices}.\ }
\tag{22}
\]

This holds for every rational input regular on the band, without any preliminary spectral or static hypotheses. Pinned vertices count toward \(N\).

### Necessity

Take a sequence of physical disks with at most \(N\) vertices converging to \(W\). Combine parallel springs and delete loops. There are finitely many labelled topologies and disk embeddings at this bound. Along a subsequence, fix one of them. Along another subsequence, every stiffness and mass converges in \([0,\infty]\).

For a fixed terminal vector \(x\), clamp all displacements to

\[
[\min(0,\min_i x_i),\ \max(0,\max_i x_i)].
\]

Clamping fixes terminal values and decreases every term of (1). Minimizers therefore lie in one compact set.

Infinite limiting stiffnesses impose \(u_v=u_w\); infinite limiting masses impose \(u_v=0\). Let \(E_\infty\) be the sum of the finite limiting terms subject to these constraints.

No infinite-spring connected set can meet two distinct terminals: prescribe different values there, take convergent minimizing displacement vectors, and obtain a contradiction to the imposed equalities. No such set meeting a terminal can also meet an infinite-mass vertex: prescribe terminal value one. Bounded response energies contradict the zero-displacement constraint.

The constrained feasible set is nonempty: give every class meeting a terminal its prescribed terminal value, and give every other class value zero. It is closed in the clamping interval, so its constrained minimum is attained.

For the lower limit of the minimized energies, a convergent subsequence of minimizers satisfies all the constraints; the finite terms converge and all other terms are nonnegative. Thus

\[
\liminf_j\min E_j\ge\min E_\infty.
\]

For the upper limit, test a constrained minimizer of \(E_\infty\) in every original energy. Every infinite-limit term is exactly zero on that vector, and all finite terms converge. Thus

\[
\limsup_j\min E_j\le\min E_\infty.
\]

The constrained minimum is therefore \(x^{\mathsf T}W(z)x\).

Contract a spanning tree in each infinite-spring connected set. Each meets at most one terminal, so the contractions preserve the disk and terminal order. A class meeting an infinite-mass vertex becomes a pinned vertex; otherwise its finite masses add. Delete zero-limit springs, loops, and components without terminals; combine finite parallel springs. Terminal-free components contribute zero minimized energy because all their displacements can be zero. The resulting pinned disk has at most \(N\) vertices and response \(W\).

### Sufficiency with quantitative error

Start with a pinned disk, discard terminal-free components, and let \(P\) be its pins. Temporarily prescribe the displacements on \(T\cup P\), put zero mass at the pins, and eliminate the other interior vertices. Write the response as

\[
S(z)=
\begin{pmatrix}
S_{TT}(z)&S_{TP}(z)\\
S_{PT}(z)&S_{PP}(z)
\end{pmatrix}.
\]

The pinned response is \(W=S_{TT}\). If \(P\) is empty, take \(K=0\) below and omit the mass replacement. Otherwise, replacing each pin by a mass \(t>0\) gives

\[
V_t(z)=S_{TT}
-S_{TP}(S_{PP}+ztI)^{-1}S_{PT}.
\]

Since \(S(z)\succeq0\),

\[
\|W-V_t\|_{[a,b]}\le\frac{K^2}{at},
\qquad
K=\max_{z\in[a,b]}\|S_{TP}(z)\|_{\rm op}.
\tag{23}
\]

Add a terminal rim path with every edge of stiffness \(\delta>0\). Every retained connected component meets a terminal, so this connects the graph. It adds \(\delta L_{\rm path}\) to the response, with norm at most \(4\delta\). Therefore

\[
\|W-V_{t,\delta}\|_{[a,b]}
\le\frac{K^2}{at}+4\delta.
\tag{24}
\]

No vertices were added. Let \(t\to\infty\) and \(\delta\downarrow0\). ∎

### Decision and refinements at the supplied bound

Enumerate all disk graphs with at most \(N\) vertices and all subsets of interior vertices to pin. Require each connected component to meet a terminal.

For a candidate, let \(U\) be its unpinned interior vertices and \(F=T\cup U\). Its free displacement matrix is

\[
Q(z)=L_{FF}+zM_F.
\]

The diagonal entries of \(L_{FF}\) retain the stiffness contributions of springs from free vertices to pins. The principal matrix \(Q_{UU}(z)\) is positive definite, since each free interior connected component is joined to a terminal or a pin. The response is

\[
Q_{TT}-Q_{TU}Q_{UU}^{-1}Q_{UT}.
\]

When \(U\) is empty, the response is \(Q_{TT}\); the empty determinant is one. Equate this rational matrix with \(W\), clear denominators, and equate polynomial coefficients. Together with positive stiffnesses and nonnegative masses, these are finitely many polynomial conditions. Real quantifier elimination decides them and yields algebraic values on acceptance.

For that accepted pinned witness, compute an algebraic upper bound \(K_0\ge K\). Given \(k\ge0\), choose positive rational \(t,\delta\) so that

\[
\frac{K_0^2}{at}<2^{-k-1},
\qquad
4\delta<2^{-k-1}.
\]

Equation (24) gives the requested strict error bound. Thus the entire decision-and-refinement requirement is satisfied when \(N\) is separately supplied.

Without that bound, (22) does not prove that every rational disk-closure target has any finite pinned witness.

## 7. A completely decided subclass: diagonal proper residues

Suppose every residue \(R_\ell\) in (2) is diagonal. Then the following are necessary and sufficient for disk closure:

1. Form (2) holds, with nonnegative diagonal \(D\) and nonnegative diagonal residues.
2. \(g=B\mathbf1\ge0\).
3. \(L=B-\operatorname{diag}(g)\) is a static circular planar response in the prescribed terminal order.

Condition 3 is finite: \(L\) must be symmetric, have zero row sums, and have all signed circular minors nonnegative. The static synthesis theorem [S1] makes these conditions sufficient as well as necessary.

For necessity, §4 gives a disk-closure target with static response \(L\); its circular minors pass to zero frequency as in §5.

For sufficiency, synthesize \(L\) as a possibly disconnected static disk, discard any terminal-free components, put mass \(D_{ii}\) at terminal \(i\), and add the private leaves (20) for every diagonal residue entry. These leaves realize all the proper terms exactly. Add the grounding branches of §4 and, if necessary, a weak terminal rim path. This yields connected physical disks converging to \(W\).

The static synthesis step is effective: enumerate finite circular planar graph topologies and solve their exact static response equations by real quantifier elimination. Condition 3 and [S1] guarantee that this search terminates.

All parameter choices are effective. In particular, allocate an error of less than \(2^{-k-1}\) to (17) and less than \(2^{-k-1}\) to the weak rim path. The remaining terms are exact. This supplies a total decider and a refinement algorithm for this subclass, including arbitrary pole count. It does not handle general non-diagonal residues.

## 8. The two mandatory controls

### 8.1 Accepted target \(W=L_2+P\)

Use the unit spring between the two terminals and a unit spring from terminal 1 to a private mass \(N\). Its response is

\[
V_N=L_2+\frac{Nz}{1+Nz}P.
\]

Therefore

\[
\|W-V_N\|_{[a,b]}=\frac1{1+Na}.
\]

For each \(k\ge0\), the rational choice

\[
N=\frac{2^k}{a}
\]

gives error \(1/(1+2^k)<2^{-k}\). This is a connected three-vertex disk using one parameter set over the entire band.

It has no exact finite floating realization. A finite floating response is regular at zero and has \(V(0)\mathbf1=0\). Rational equality on the band would extend to zero, whereas \(W(0)\mathbf1=e_1\).

Theorem 4.1 subtracts \(P\) and reduces this target to \(L_2\). Theorem 6.1 realizes its size-three closure by replacing the private mass with a pinned vertex.

### 8.2 Rejected five-terminal target: an explicit distance bound

Use the matrices from the request:

\[
G=I+\frac35C+\frac1{10}J,\qquad
S=J-2C,\qquad
W(z)=\frac{27}{10}I-\frac{G}{1+z}.
\]

The matrix \(S\) is copositive. Indeed, for \(x\ge0\) of sum one, set
\(f(x)=\sum_{\{i,j\}\in E(C_5)}x_ix_j\).
If two nonadjacent vertices have positive weights, move their combined weight to whichever has the larger neighbor sum. The objective is linear in this redistribution and cannot decrease. Repeating leaves a clique-supported vector. A clique of \(C_5\) has at most two vertices, so \(f(x)\le1/4\). Therefore

\[
x^{\mathsf T}Sx=1-4f(x)\ge0.
\]

Homogeneity covers every nonnegative \(x\).

By (11), for every physical disk,

\[
\langle S,V(b)-V(a)\rangle
=\int_a^b\langle S,H(z)^{\mathsf T}MH(z)\rangle\,dz
\ge0.
\tag{25}
\]

Exact calculation gives

\[
\langle S,G\rangle=-\frac12,\qquad
\langle S,W(b)-W(a)\rangle
=-\frac{b-a}{2(1+a)(1+b)}.
\tag{26}
\]

The eigenvalues of \(S\) are

\[
1,\quad 1-\sqrt5\ \text{(twice)},\quad
1+\sqrt5\ \text{(twice)},
\]

so its nuclear norm is \(\|S\|_*=1+4\sqrt5\). If
\(\|W-V\|_{[a,b]}\le\epsilon\), the trace duality inequality gives

\[
\frac{b-a}{2(1+a)(1+b)}
\le 2\epsilon\,\|S\|_*.
\]

Consequently,

\[
\boxed{
d(W)\ge
\frac{b-a}
 {4(1+a)(1+b)(1+4\sqrt5)}
>0.
}
\tag{27}
\]

This rejects the control using the two endpoints alone. The argument is valid even when crossings are allowed; planarity is not used in (25).

## 9. What enumeration and size bounds actually establish

Combine parallel springs and delete loops, neither of which changes the response. Effectively enumerate the resulting finite connected simple graphs with their combinatorial disk embeddings and prescribed terminal order, without repetition. Write this enumeration as \(G_0,G_1,\ldots\), and let \(\lvert G_j\rvert\) count vertices. There are finitely many candidates at every vertex bound. Let

\[
R(W,k,j)
\]

mean that \(G_j\) admits positive stiffnesses and nonnegative masses with band error strictly below \(2^{-k}\). The fixed-graph quantifier-elimination argument in the request decides this predicate. Thus

\[
d(W)=0\iff\forall k\ \exists j\ R(W,k,j).
\tag{28}
\]

This is a \(\Pi^0_2\) upper bound on the decision set, not a hardness or undecidability proof. The complement has the \(\Sigma^0_2\) description

\[
d(W)>0\iff\exists k\ \forall j\ \neg R(W,k,j).
\]

For a fixed connected graph, the response depends continuously on its parameters uniformly on the compact band. Every real witness for a strict inequality can therefore be perturbed to rational weights while preserving that inequality. Enumerating rational physical networks and computing their band errors by quantifier elimination proves that \(d(W)\) is upper semicomputable. Equivalently, \(d(W)<q\) is semidecidable for rational \(q>0\).

Upper semicomputability does not supply a semidecision of positive distance. Uniform computability of the real number \(d(W)\), if separately established, would supply such a semidecision, but would not, by itself, provide a decider for its zero set.

Suppose a total computable bound \(B(W,k)\) were sufficient for every precision on every zero-distance input. The finite predicate

\[
Q(W,k)=
\bigvee_{\lvert G_j\rvert\le B(W,k)}R(W,k,j)
\]

would then satisfy

\[
d(W)=0\iff\forall k\ Q(W,k).
\tag{29}
\]

This would make positive distance semidecidable and give a \(\Pi^0_1\) upper bound for zero distance. It would not provide a halting acceptance test.

### A counterexample to the general converse

This is a computability example, not a reduction to the physical network class.

For a machine index \(e\), let \(t_e\) be its halting time on a fixed empty input, with \(t_e=\infty\) for nonhalting. Put

\[
q(e,s)=2^{-\min(s,t_e)}.
\]

This rational number is computable by simulating only \(s\) steps. Its infimum is

\[
d_e=
\begin{cases}
2^{-t_e},&t_e<\infty,\\
0,&t_e=\infty.
\end{cases}
\]

For every \(N\),

\[
0\le q(e,N)-d_e\le2^{-N}.
\tag{30}
\]

Thus \(d_e\) is uniformly computable. Moreover,

\[
\exists s\ q(e,s)<2^{-k}
\iff t_e>k
\iff q(e,k+1)<2^{-k}.
\tag{31}
\]

So the total bound \(k+1\) suffices for every individually attainable precision. Nevertheless \(d_e=0\) is the nonhalting problem and is undecidable.

One fixed approximation family suffices:

\[
\mathcal A=\{(e,q(e,s)):e,s\in\mathbb N\}\subset\mathbb Q^2,
\qquad x_e=(e,0).
\]

Other integer vertical lines are at least distance one from \(x_e\), and the same-line values are at most one. Hence
\(\operatorname{dist}(x_e,\mathcal A)=d_e\).
Witnesses are indexed by pairs \((e,s)\); the candidate \((e,k+1)\) has a computable encoding-size bound for each input \(e\) and precision \(k\).

The distance to \(\overline{\mathcal A}\) is computable even for arbitrary rational points: a known member \((0,1)\) gives a finite distance bound, leaving finitely many potentially closer vertical lines. On each line, the prefix through \(s=N\) is within Hausdorff distance \(2^{-N}\) of that line's full closed set. If the machine has halted by step \(N\), the remaining values repeat; otherwise they are all between zero and \(2^{-N}\). Finite minima therefore approximate the distance effectively.

The undecidability used here is the halting theorem [S4]. Equations (30)–(31) prove the claimed distinction between computing a distance and deciding that it vanishes.

## 10. Why the cited results do not complete Q25

The static characterization [S1] settles the static matrix \(L\), but it does not enforce one spring-and-mass parameter set for an entire band. The rejected control in §8.2 explicitly demonstrates the additional frequency constraints.

Spectral subspace sparsification [S2] concerns the pseudoinverse quadratic form of a specified graph Laplacian on a specified demand subspace. Applying it after marking all retained masses makes that subspace depend on the retained mass count. A synchronized sparsification theorem for all band arguments, with a bound derived only from the target, would require a separate proof. A precision-dependent approximation bound alone would still leave (29).

The planar elastodynamic synthesis theorem [S3] permits vector displacements and directional springs. It does not give scalar disk synthesis for the class in Q25.

The round-02 analysis [R2] proves disk obstructions surviving limits, spherical two-terminal approximation, and an exact criterion for specified covering strips. The unrestricted target in Q25 supplies no strip template or common-row restriction. Its irrational-rotation example gives unrestricted scalar approximation without finite scalar attainment, but that example lies outside the disk closure. It therefore proves neither disk nonattainment nor undecidability for this question.

The investigated undecidability approaches also stop short of a reduction. A tiling construction would have to force tile labels, directional neighbors, grid incidences, and consistency in every sufficiently accurate disk, while preventing invalid constraints from receiving vanishing mass or stiffness. The available response identities specify weighted sums of displacement differences; no proof here turns them into those discrete constraints. Results about arbitrary words in several matrices likewise do not apply directly to moments \(C^{\mathsf T}K^jC\) of one symmetric operator.

## 11. Exact remaining obligation

Combining §§2–5 with §§14–22 reduces the remaining problem to the following inputs.

> Given a rational matrix of form (2), with zero slope, a static Laplacian of rank \(n-1\), at least two distinct rates, and proper coefficients whose sum has rank at least two, determine whether its values at \(2s+3\) positive rational samples belong to the simultaneous closure of responses of connected scalar disk networks of arbitrary finite size.

No theorem above decides that closure.

For example, Theorem 6.1 would yield a total algorithm if supplemented by a total computable bound \(N(W)\) such that every zero-distance input satisfies \(d_{N(W)}(W)=0\). Neither such a bound nor finite pinned attainment for every rational closure target has been proved here.

On the floating, statically connected class in this section, a finite pinned witness would in fact give an ordinary exact physical disk. At zero frequency, the uniform terminal drive has energy \(\mathbf1^{\mathsf T}W(0)\mathbf1=0\). Every spring difference must therefore vanish. A terminal-bearing connected component cannot meet a zero pin, since its terminal value is one. After discarding terminal-free components there are no pins; static rank \(n-1\) forces a single connected component. Thus using a vertex bound independent of precision would also require a finite-attainment result for this normalized class.

A different finite characterization could also settle the problem. Alternatively, an undecidability proof must give a computable reduction with soundness against **all** allowed approximants and a strictly positive distance for every rejected source instance. No such reduction has been established here.

Thus the central yes-or-no decision requested in Q25 remains unresolved in this response. The results in this document must not be used to label Q25 solved.

## 12. Sources

- [R0] [Q25-request-01, published request](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/5be0075/docs/research/open/Q25-request-01.md).
- [R1] [Q18 round-01 analysis, pinned revision ccef628](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ccef628cd7ffc765e91372f846de16c9f3a73dbb/docs/research/responses/pending/Q18-analysis.md), especially Appendices Q, AY, AZ, BF.1, and BI.
- [R2] [Q18 round-02 analysis, pinned revision 809b60c](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/809b60c541d59f85097194ef0fc804a68f8ca3d9/docs/research/responses/pending/Q18-analysis-02.md), especially the frequency-origin construction, the disk-limit inequality, and the irrational-rotation example.
- [S1] E. B. Curtis, D. Ingerman, J. A. Morrow, [Circular planar graphs and resistor networks](https://sites.math.washington.edu/~curtis/cim.pdf), Linear Algebra and its Applications 283 (1998), 115–150, especially Definition 1.1 and Theorem 3.
- [S2] Huan Li, Aaron Schild, [Spectral Subspace Sparsification](https://arxiv.org/abs/1810.03224), 2018.
- [S3] Fernando Guevara Vasquez, Graeme W. Milton, Daniel Onofrei, [Complete characterization and synthesis of the response function of elastodynamic networks](https://arxiv.org/abs/0911.1501), Journal of Elasticity 102 (2011), 31–54.
- [S4] A. M. Turing, [On computable numbers, with an application to the Entscheidungsproblem](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf), Proceedings of the London Mathematical Society, series 2, 42 (1936–1937), 230–265. The halting reduction in §9 uses the equivalent modern halting formulation.

The proofs above derive the analytic normalization, grounding equivalence, block reduction, and pinned compactification explicitly. Source [R1] supplies the finite-sample interpolation method reproduced in §3; [R2] supplies the physical frequency-shift construction verified in §4. No claim is made here that the remaining decision problem has been proved open in the published literature.

## 13. Runnable identity checks

The following complete Python program was executed with SymPy. It checks the two request controls, the response identities, the Taylor defect of the negative shift, the six-terminal separation, selective grounding, the random static edge update, and restoration of two interior masses at isolated profiles.

```python
"""Exact algebra checks accompanying Q25-analysis.md.

Run with Python 3 and SymPy. These checks verify the displayed finite identities,
not the unresolved decision problem or all of the analytic proofs.
"""

import sympy as sp


def assert_zero_matrix(matrix, label):
    reduced = matrix.applyfunc(sp.factor)
    assert reduced == sp.zeros(*matrix.shape), (label, reduced)


def laplacian(vertex_count, edges):
    result = sp.zeros(vertex_count)
    for left, right, weight in edges:
        result[left, left] += weight
        result[right, right] += weight
        result[left, right] -= weight
        result[right, left] -= weight
    return result


def response(stiffness, masses, terminal_count, parameter):
    pencil = stiffness + parameter * sp.diag(*masses)
    if terminal_count == pencil.rows:
        return pencil
    tt = pencil[:terminal_count, :terminal_count]
    ti = pencil[:terminal_count, terminal_count:]
    ii = pencil[terminal_count:, terminal_count:]
    return (tt - ti * ii.inv() * ti.T).applyfunc(sp.factor)


def check_acceptance_control():
    z, mass = sp.symbols("z mass", positive=True)
    stiffness = laplacian(3, [(0, 1, 1), (0, 2, 1)])
    actual = response(stiffness, [0, 0, mass], 2, z)
    rim = sp.Matrix([[1, -1], [-1, 1]])
    port = sp.diag(1, 0)
    expected = rim + mass * z / (1 + mass * z) * port
    assert_zero_matrix(actual - expected, "accepted response")
    assert_zero_matrix(
        rim + port - actual - port / (1 + mass * z),
        "accepted error",
    )


def check_rejection_control():
    z, a, b, x = sp.symbols("z a b x")
    cycle = sp.zeros(5)
    for i in range(5):
        cycle[i, (i - 1) % 5] = 1
        cycle[i, (i + 1) % 5] = 1
    ones = sp.ones(5)
    gram = sp.eye(5) + sp.Rational(3, 5) * cycle + ones / 10
    separator = ones - 2 * cycle
    target = sp.Rational(27, 10) * sp.eye(5) - gram / (1 + z)
    assert sp.trace(separator * gram) == -sp.Rational(1, 2)
    pairing = sp.trace(
        separator * (target.subs(z, b) - target.subs(z, a))
    )
    assert sp.factor(
        pairing + (b - a) / (2 * (1 + a) * (1 + b))
    ) == 0
    characteristic = separator.charpoly(x).as_expr()
    assert sp.expand(
        characteristic - (x - 1) * (x**2 - 2*x - 4)**2
    ) == 0
    assert separator.eigenvals() == {
        sp.Integer(1): 1,
        1 - sp.sqrt(5): 2,
        1 + sp.sqrt(5): 2,
    }
    assert sp.simplify(
        sum(abs(value) * multiplicity
            for value, multiplicity in separator.eigenvals().items())
        - (1 + 4 * sp.sqrt(5))
    ) == 0


def example_graph():
    edges = [
        (0, 1, sp.Rational(2, 3)),
        (1, 2, sp.Rational(3, 5)),
        (2, 0, sp.Rational(4, 7)),
        (0, 4, sp.Rational(5, 4)),
        (4, 3, sp.Rational(7, 6)),
        (1, 3, sp.Rational(8, 5)),
        (2, 3, sp.Rational(9, 7)),
    ]
    masses = [sp.Rational(1, 7), 0, sp.Rational(2, 5),
              sp.Rational(3, 2), 0]
    return edges, masses


def check_shift_identity():
    z = sp.symbols("z", positive=True)
    shift = sp.Rational(2, 3)
    edges, masses = example_graph()
    stiffness = laplacian(5, edges)
    pencil = stiffness + shift * sp.diag(*masses)
    interior_h = -pencil[3:, 3:].inv() * pencil[3:, :3] * sp.ones(3, 1)
    h = sp.ones(3, 1).col_join(interior_h)
    assert all(value > 0 for value in h)
    shifted_edges = [
        (left, right, weight * h[left] * h[right])
        for left, right, weight in edges
    ]
    shifted_masses = [masses[i] * h[i]**2 for i in range(5)]
    shifted_stiffness = laplacian(5, shifted_edges)
    actual = response(shifted_stiffness, shifted_masses, 3, z)
    original = response(stiffness, masses, 3, z)
    diagonal = sp.diag(*(original.subs(z, shift) * sp.ones(3, 1)))
    expected = original.subs(z, z + shift) - diagonal
    assert_zero_matrix(actual - expected, "frequency shift")


def check_energy_derivative():
    z = sp.symbols("z", positive=True)
    edges, masses = example_graph()
    stiffness = laplacian(5, edges)
    mass_matrix = sp.diag(*masses)
    pencil = stiffness + z * mass_matrix
    harmonic = sp.eye(3).col_join(
        -pencil[3:, 3:].inv() * pencil[3:, :3]
    )
    actual = response(stiffness, masses, 3, z).diff(z)
    expected = harmonic.T * mass_matrix * harmonic
    assert_zero_matrix(actual - expected, "energy derivative")


def check_leaf_synthesis():
    z, residue, rate = sp.symbols("z residue rate", positive=True)
    stiffness = residue / rate
    mass = residue / rate**2
    actual = stiffness * mass * z / (stiffness + mass * z)
    expected = z * residue / (rate * (z + rate))
    assert sp.factor(actual - expected) == 0


def check_finite_sample_identity():
    u = sp.symbols("u")

    def kernel(z):
        return z / (1 + (z - 1) * u)

    samples = [sp.Integer(j) for j in range(1, 6)]
    q = sp.prod(1 + (j - 1) * u for j in samples)
    p = u * (1 - u) * (u - sp.Rational(1, 3))**2
    c = [
        -sp.Rational(1, 24),
        sp.Rational(8, 27),
        -sp.Rational(25, 36),
        sp.Rational(2, 3),
        -sp.Rational(49, 216),
    ]
    b = [
        sp.Integer(0),
        -sp.Rational(1, 4),
        sp.Rational(25, 16),
        -sp.Rational(27, 8),
        sp.Rational(49, 16),
    ]
    witness = sum(coefficient * kernel(sample)
                  for coefficient, sample in zip(c, samples))
    interpolant = sum(coefficient * kernel(sample)
                      for coefficient, sample in zip(b, samples))
    remainder = -sp.Rational(27, 8) / (1 + 5 * u)
    assert sp.factor(witness - p / q) == 0
    assert sp.factor(kernel(6) - interpolant - witness * remainder) == 0


def check_shift_defect():
    z = sp.symbols("z")
    edges, masses = example_graph()
    stiffness = laplacian(5, edges)
    mass = sp.diag(*masses)
    one = sp.ones(3, 1)
    interior_one = sp.ones(2, 1)
    operator = stiffness[3:, 3:].inv() * mass[3:, 3:]
    alpha = sp.Rational(5, 4)
    degree = 3
    h = sum(((alpha * operator)**j * interior_one for j in range(degree + 1)),
            sp.zeros(2, 1))
    defect = (stiffness - alpha * mass) * one.col_join(h)
    assert_zero_matrix(defect[3:, :] + alpha * mass[3:, 3:]
                       * (alpha * operator)**degree * interior_one,
                       "interior truncation error")
    force = response(stiffness, masses, 3, z) * one
    taylor = force.applyfunc(lambda f: f.series(z, 0, degree + 1)
                             .removeO().subs(z, -alpha))
    assert_zero_matrix(defect[:3, :] - taylor, "terminal Taylor polynomial")
    coefficient = sum(force).series(z, 0, degree + 2).coeff(z, degree + 1)
    assert sum(abs(x) for x in defect[3:, :]) == alpha**(degree + 1) * abs(coefficient)


def check_six_port_obstruction():
    z = sp.symbols("z", positive=True)
    edges = [(u, 6 + u // 3, 1) for u in range(6)] + [(6, 7, 1)]
    tree = response(laplacian(8, edges), [0]*8, 6, z)
    r = -tree + 2 * sp.diag(*tree.diagonal())
    assert r[0, 2] * r[3, 5] == sp.Rational(16, 225)
    assert r[0, 3] * r[2, 5] == sp.Rational(1, 225)
    one = sp.ones(6, 1)
    target = sp.diag(*(r * one)) - r / (1 + z)
    masses = r * one / (1 + z)
    disk = response(laplacian(8, edges) / (1 + z), list(masses) + [0, 0], 6, z)
    assert_zero_matrix(disk - target, "fixed-argument disk")


def check_selective_grounding():
    z, s = sp.symbols("z s", positive=True)
    # A full-support center and a second site on the first rim pair.
    leads = sp.Matrix([[1, 2, 3], [2, 1, 0]])
    totals = leads * sp.ones(3, 1)
    masses = totals / 2  # common rate 2
    constant = sp.diag(*(leads.T * sp.ones(2, 1)))
    shunted = constant - leads.T * sp.diag(
        1 / (totals[0] + z * masses[0]), 1 / (totals[1] + s * masses[1])) * leads
    core = (shunted - sp.diag(*(shunted.subs(z, 0) * sp.ones(3, 1)))).applyfunc(
        lambda f: sp.limit(f, s, sp.oo))
    rim = sp.diag(*list(leads[1, :])) - leads[1, :].T * leads[1, :] / (totals[1] + z*masses[1])
    original = constant - leads.T * sp.diag(*(1 / (v * (2 + z)) for v in masses)) * leads
    assert_zero_matrix(core + rim - original, "selective grounding and rim restoration")
    # A rank-one scalar load with two distinct rates.
    f = z / (2 + z) + 2*z / (5 + z)
    load = sp.factor(3*f / (3-f))
    assert sp.factor(3*load / (3+load) - f) == 0


def check_random_static_update():
    edges, _ = example_graph()
    n = 5
    zero = [0] * n
    old = laplacian(n, edges)
    old_response = response(old, zero, 3, 0)
    green = old[3:, 3:].inv()
    harmonic = sp.eye(3).col_join(-green * old[3:, :3])
    for i, j, w in edges:
        incidence = sp.eye(n)[:, i] - sp.eye(n)[:, j]
        free = incidence[3:, :]
        leverage = (w * free.T * green * free)[0]
        drop = incidence.T * harmonic
        energy = w * drop.T * drop
        if leverage <= sp.Rational(1, 2):
            changes = [-1 / (1 - leverage), 1 / (1 + leverage)]
            ratios = [-1, 1]
        else:
            changes = [1 / leverage, -1 / (2 - leverage)]
            ratios = [sp.oo, -sp.Rational(1, 2)]
        chance = changes[1] / (changes[1] - changes[0])
        assert chance >= sp.Rational(1, 4)
        assert chance * changes[0] + (1 - chance) * changes[1] == 0
        for u, multiplier in zip(ratios, changes):
            factor = sp.Symbol("u", positive=True) if u == sp.oo else u
            altered = response(old + factor*w*incidence*incidence.T, zero, 3, 0)
            if u == sp.oo:
                altered = altered.applyfunc(lambda entry: sp.limit(entry, factor, sp.oo))
            assert_zero_matrix(altered - old_response - multiplier * energy, "edge update")


def check_marked_green_and_restoration():
    # Two positive centers on the triangles 123 and 134, sharing a diagonal.
    profiles = sp.Matrix([[1, 1, 1, 0], [1, 0, 1, 1]]) / 3
    masses = sp.diag(2, 5)
    rate = sp.Integer(3)
    leads = rate * masses * profiles
    marked = sp.diag(*list(leads.T * sp.ones(2, 1))).row_join(-leads.T)
    marked = marked.col_join((-leads).row_join(rate*masses))
    z = sp.symbols("z", positive=True)
    actual = response(marked, [0, 0, 0, 0, 2, 5], 4, z)
    static = actual.subs(z, 0)
    residue = rate**2 * profiles.T * masses * profiles
    assert_zero_matrix(actual-static-z*residue/(rate*(rate+z)), "isolated profiles")
    assert static[1, 3] == 0 and static[0, 2] < 0
    green = marked[4:, 4:].inv()
    h = -green * marked[4:, :4]
    assert_zero_matrix(h - profiles, "marked harmonic rows")
    assert_zero_matrix(green - (rate*masses).inv(), "isolated Green diagonals")


def check_two_rate_profile_limits():
    t = sp.symbols("t", positive=True)
    slow = t**2
    fast = slow + 3
    rates = sp.diag(slow, fast)
    # Eigenbasis of the clamped pencil, with two terminal columns.
    columns = sp.Matrix([[2, 1], [1, -1]])
    j = 1/t
    x = (j-t)*(rates+j*sp.eye(2)).inv()*columns
    p = t*(rates+t*sp.eye(2)).inv()
    for k in range(5):
        actual = (x.T * p**k * x).applyfunc(lambda value: sp.limit(value, t, 0))
        expected = columns.T*columns if k == 0 else columns[0, :].T*columns[0, :]
        assert_zero_matrix(actual - expected, "two-rate profile filter")
    z = sp.symbols("z", positive=True)
    constant = sp.diag(8, 5)
    target = constant - columns.T*(sp.diag(1, 4)+z*sp.eye(2)).inv()*columns
    shifted = t*(target.subs(z, t+t*z) - sp.diag(*(target.subs(z, t)*sp.ones(2, 1))))
    leading = columns.T*columns
    expected = sp.diag(*(leading*sp.ones(2, 1))) - leading/(1+z)
    assert_zero_matrix(shifted.applyfunc(lambda value: sp.limit(value, t, sp.oo))-expected,
                       "high-frequency pole coalescence")


def main():
    checks = [
        check_acceptance_control,
        check_rejection_control,
        check_shift_identity,
        check_energy_derivative,
        check_leaf_synthesis,
        check_finite_sample_identity,
        check_shift_defect,
        check_six_port_obstruction,
        check_selective_grounding,
        check_random_static_update,
        check_marked_green_and_restoration,
        check_two_rate_profile_limits,
    ]
    for check in checks:
        check()
        print(check.__name__ + ": passed")
    print(str(len(checks)) + " exact algebra checks passed.")


if __name__ == "__main__":
    main()
```

## 14. Two normalizations for disks of unbounded size

Both results use convergence of fixed-order derivatives at each positive argument. This follows from (6)–(9) by differentiating the continuous kernels on compact positive intervals. The limiting measure is unique because (8) determines every moment on a compact interval.

### Removing the entire slope

For any target of form (2), disk closure of $W$ is equivalent to disk closure of $W-zD$. Adding mass $D_{ii}$ to each terminal proves one implication. For the other, fix $s>b$ and a physical trial $V$. Use all rows of its extension $H$, including those of the terminals. At vertex $v$, replace the mass $m_v$ by
\[
       m_v\big(1-\textstyle\sum_i H_{vi}(s)\big).
\]
This is nonnegative. Write $U$ for the new response and $J$ for the new extension. Inverse positivity gives $J(z)\ge H(z)\ge H(s)$ entrywise for $0<z\le s$, by comparison of the respective Dirichlet equations. Both extensions have row sums at most one.

Set $d_i(s)=\sum_v m_v H_{vi}(s)$. Summing all vertex forces under drive $e_i$ gives $d_i(s)=(V(s)\mathbf1)_i/s$. For any unit drive $x$, evaluate the old bilinear energy on the two extensions of $x$. Interior equilibrium for the first extension gives $x^{\mathsf T}V(z)x$. The same argument with the new bilinear energy and the second extension gives $x^{\mathsf T}U(z)x$. Their difference is
\[
 z\sum_{v,i} m_v H_{vi}(s)(H_v(z)x)(J_v(z)x).
\]
Each factor in parentheses has absolute value at most one and is within $2(1-H_{vi}(s))$ of $x_i$, by its row-sum bound. Using (11) therefore gives the graph-independent estimate
\[
 \|V-U-z\operatorname{diag}(d(s))\|_{[a,b]}
 \le 4b\left(\mathbf1^{\mathsf T}V(s)\mathbf1/s-\operatorname{tr} V'(s)\right).
\]
Along approximants to $W$, take the graph limit first at fixed $s$. As $s\to\infty$, $W(s)\mathbf1/s\to D\mathbf1$ and $W'(s)\to D$. The upper bound tends to zero. Together with §§4–5 it suffices to decide floating, statically connected targets with zero slope.

### Shifting up to the first measured pole

Write $T_tW(z)=W(z+t)-\operatorname{diag}(W(t)\mathbf1)$. Let $\lambda_*$ be the smallest measured rate, with value $+\infty$ in the affine case. If $W$ is in disk closure, then $T_tW$ is in disk closure for **every** $t>-\lambda_*$. For floating targets this is an equivalence, by the inverse shift and the composition identity $T_uT_tW=T_{u+t}W$. In particular, static circular minors and derivative Gram tests of the shifted response apply below zero as far as the first measured pole.

It remains to prove the assertion for $t<0$. Choose $c>0$ and put $\alpha=c-t$. From physical approximants $V_j$, construct $F_j=T_c V_j$ by (16). Every Taylor coefficient of $F_j$ at zero converges to the corresponding coefficient of $F=T_cW$. The Taylor series of $F$ converges at $-\alpha$, since $\alpha<c+\lambda_*$.

Use $L,M$ for the elements of a graph realizing $F_j$, $G=L_{II}^{-1}$ for its static interior Green matrix and $U=GM_I$. Empty interior blocks contribute zero. For an integer $l\ge1$ prescribe $h_T=\mathbf1$ and set
\[
 h_I=\sum_{r=0}^{l}(\alpha U)^r\mathbf1,\qquad q=(L-\alpha M)h .
\]
All entries of $h$ are at least one. Using $L_{IT}\mathbf1=-L_{II}\mathbf1$ yields $q_I=-\alpha M_I(\alpha U)^l\mathbf1\le0$.
Moreover $q_T$ is exactly the degree-$l$ Taylor polynomial of $F_j(w)\mathbf1$ evaluated at $w=-\alpha$. Indeed the interior uniform-drive extension near zero is $(I+wU)^{-1}\mathbf1$, and the terminal force includes the direct term $wM_T\mathbf1$. The same expansion and the sum of all forces give
\[
 \|q_I\|_1=\alpha^{l+1}
 \left|[w^{l+1}]\mathbf1^{\mathsf T}F_j(w)\mathbf1\right|.
\]

Use the positive springs $h_vh_wc_{vw}$ and the masses $h_v^2m_v$ on the same disk. Its pencil equals
\[
 \operatorname{diag}(h)(L+(z-\alpha)M)\operatorname{diag}(h)
                  -\operatorname{diag}(h_v q_v).
\]
For $z>\alpha$, after accounting for the terminal correction $-\operatorname{diag}(q_T)$, the remaining change in minimized energy is nonnegative and at most $\|q_I\|_1$ on unit drives. For the upper bound test the original minimizing displacement at $z-\alpha$ divided pointwise by $h$. Its entries before division have absolute value at most one, and the added interior energy is at most $\sum_{v\in I}|q_v|/h_v$.

Take any compact band strictly above $\alpha$. At fixed $l$ pass to the limit in the error bounds using the Taylor coefficients of $F$. Then send $l\to\infty$. The terminal polynomial converges to $F(-\alpha)\mathbf1$ and the interior bound tends to zero by absolute convergence. The resulting physical responses approximate $T_{-\alpha}F=T_tW$ on that band. Corollary 3.1 transfers closure to every compact positive band. The kernel and compactness arguments used here apply to real coefficients as well. Only the algorithms need effective input coefficients.

## 15. A planar factorization forced at the first pole

Let $R$ be the coefficient of $-1/(z+\lambda)$ at the smallest measured rate $\lambda$. For every target in disk closure there are nonzero nonnegative columns $b_1,\ldots,b_k$ with
\[
 R=\sum_{j=1}^k b_j b_j^{\mathsf T},\qquad k\le n(n+1)/2,                 \tag{32}
\]
for which the following bipartite graph embeds in the disk. Place the $n$ original terminals on its rim, put one new interior vertex for each $j$, and join $j$ to precisely the terminals where $b_j$ is positive. All stars must have this **one simultaneous embedding**. The claim permits arbitrary multiplicity of the slow pole, faster poles, static coupling and slope.

### Isolating the slow coefficient

By §14, $T_{-\lambda+\epsilon}W$ lies in closure for every $\epsilon>0$. Multiplying a response by $\epsilon$ scales every spring and mass by $\epsilon$, and evaluating at $\epsilon z$ scales every mass by a further $\epsilon$. Thus
\[
 \epsilon (T_{-\lambda+\epsilon}W)(\epsilon z)
 \longrightarrow W_*(z)=\operatorname{diag}(R\mathbf1)-R/(1+z)
\]
locally uniformly for $z>0$. This follows by expanding the simple pole. All other terms are regular at $-\lambda$. Consequently $W_*$ belongs to disk closure.

### The limiting distribution of terminal displacements

Take physical approximants to $W_*$. Use $K,C$ as in (5) on their positive-mass interior vertices, set $P=(K+I)^{-1}$ and $X=PC$. The terminal slopes tend to zero, since they are positive endpoint atoms of the measures (6) and the limiting measure has no mass at the slope endpoint. Put $g=1/2$. Then
\[
 X^{\mathsf T}X\longrightarrow g^2 R,\qquad
                  \|PX-gX\|_{\rm F}\longrightarrow0.                    \tag{33}
\]
Indeed the first Gram integral has spectral multiplier $\theta/(1+\theta)$ against the interior measure of (6), where $\theta$ is the physical rate. For the squared norm of the error use the trace of the same integral with the extra factor $((1+\theta)^{-1}-g)^2$. These multipliers are continuous on the compactified rate interval. Both vanish at $\theta=0$, the slope endpoint contribution tends to zero, and the only interior target atom is at $\theta=1$ with weight $R/2$.

The column $a=X\mathbf1$ is strictly positive on the retained sites by inverse positivity and connection to the terminals. Set $p_i=X_{i:}^{\mathsf T}/a_i$ in the probability simplex. Along a subsequence the measures $\sum_i a_i^2\delta_{p_i}$ converge weakly to a finite measure $\mu$, with $\int pp^{\mathsf T}\,d\mu=g^2R$. The Green matrix $P$ is entrywise nonnegative. It couples distinct limiting profiles with vanishing total weight, in the following precise sense:
\[
 \sum_{i,j} P_{ij} a_i a_j\|p_i-p_j\|^2
 = 2\sum_i a_i(Pa)_i\|p_i\|^2-2\operatorname{tr}(X^{\mathsf T}PX)
 \longrightarrow0.                                                       \tag{34}
\]
In fact (33) allows $Pa$ and $PX$ on the right to be replaced by $ga$ and $gX$, with error tending to zero by Cauchy–Schwarz and bounded Gram trace. The resulting terms cancel.

### Drawing any finite selection of profiles

Choose distinct points $p^{(1)},\ldots,p^{(k)}$ in the support of $\mu$. Choose small open balls about them in the simplex with pairwise positive separation. On each ball every coordinate positive at its center is bounded below by a fixed $\eta>0$ common to the finite selection. The sum of $a_i^2$ on each ball has positive lower limit. Independently choose a site from each ball, with probabilities proportional to $a_i^2$. Consider the edges from these sites to the positive coordinates of their respective centers.

The marked-path inequality (X.1) in [R1, Appendix X.1] bounds the number of edges one must omit to embed this incidence graph by a sum over independently ended edge pairs. For a pair joining selected sites $i,j$ to distinct terminals $u,v$, respectively, its summand is at most
\[
             \frac{(-V_{uv}(1))P_{ij}}{X_{iu}X_{jv}}.                    \tag{35}
\]
Here $V$ is the trial response. To see the normalization, work in the original disk at $z=1$, realizing each nonzero mass as a spring to a separate zero-displacement marked leaf. Attach a further marked probe leaf at each selected site by a spring of stiffness $\delta$. Test (X.1) on the probe-to-terminal edges, allowing all other leaf marks to be isolated in the tested graph. The terminal-to-probe conductance divided by $\delta$ tends to $H_{iu}(1)$ and the probe-to-probe conductance divided by $\delta^2$ tends to the original interior Green entry $G_{ij}(1)$. This follows by adding $\delta$ to the selected diagonal entries before inversion. The terminal cross conductance tends to $-V_{uv}(1)$. At positive sites $P_{ij}=\sqrt{m_i m_j}G_{ij}(1)$ and $X_{iu}=\sqrt{m_i}H_{iu}(1)$, which gives (35). The same argument permits massless wiring anywhere in the original disk. Inequality (X.1) uses disjoint paths for independent edges and preserves the prescribed rim order.

The terminal conductances in (35) are uniformly bounded, and $X_{iu}X_{jv}\ge\eta^2 a_i a_j$. Taking the expectation over the two distinct balls bounds the expected summand by a constant times their sum of $P_{ij}a_i a_j$. This tends to zero by (34) and the separation of the balls. The finite sum over pairs tends to zero. The number of necessary edge omissions is an integer depending only on the centers' supports and rim order, so it is zero. This proves simultaneous embeddability of every finite selection. Finally the compact set of matrices $pp^{\mathsf T}$ on the support contains a finite conic representation of its integral, by convex Carathéodory and conic thinning. Combine repeated points and absorb the positive coefficients and $g^{-1}$ into the vectors to obtain (32).

### A total decision when only rim springs occur in the constant off-diagonal part

Consider any one-pole target $W=A+zD-R/(z+\lambda)$ whose off-diagonals of $A$ vanish except possibly on cyclically adjacent pairs. This condition is on the **input**. Every physical disk remains available for approximation. Decide (2)–(4), require $A_{uv}\le0$ off diagonal by (10) at infinity, and test (32). These conditions are necessary and sufficient on this class.

For sufficiency put $s_j=\mathbf1^{\mathsf T}b_j$. Give site $j$ mass $s_j^2/\lambda^2$ and each incident spring to $u$ stiffness $s_j(b_j)_u/\lambda$. These stars have the correct rate, their proper coefficients sum to $R$, and their constant contribution is $\operatorname{diag}(R\mathbf1/\lambda)$. Add the rim springs of stiffness $-A_{uv}$ on distinct adjacent pairs with negative entries, and the terminal masses $D_{uu}$. The remaining discrepancy is exactly the diagonal with entries $(W(0)\mathbf1)_u$. Equations (17) and (24) supply the grounding branches and weak rim connections for any requested precision. For the test, enumerate up to $n(n+1)/2$ supports, filter by disk embeddability, and solve the polynomial equalities and strict positivity conditions for their entries. All witnesses can be chosen real algebraic. This covers arbitrary residue rank, including dense residues.

For example, take six terminals and let $R_{uv}$ for $u\ne v$ be $4/15$ within each of $\{1,2,3\}$ and $\{4,5,6\}$, and $1/15$ across the two triples. Choose $R_{uu}=\sum_{v\ne u}R_{uv}$. The target $W_*=\operatorname{diag}(R\mathbf1)-R/(1+z)$ has an unrestricted scalar realization by one star for each pair since $R=\sum_{u<v}R_{uv}(e_u+e_v)(e_u+e_v)^{\mathsf T}$. At each positive argument it also admits a disk. Its mutual conductances are obtained from a static tree with one hub for each triple, unit terminal spokes and a unit hub-to-hub edge, by scaling all stiffnesses by $1/(1+z)$. The two-hub Dirichlet matrix has inverse $\frac1{15}\left(\begin{smallmatrix}4&1\\1&4\end{smallmatrix}\right)$. Supply the target row sums by placing masses at the terminals with values $(R\mathbf1)_u/(1+z)$.

Nevertheless (32) fails. Each polygon diagonal has a supplying star because all pair entries are positive. Alternating diagonals must use the same supplier for every choice of their suppliers, since disjoint stars give disjoint paths between alternating ends. The crossing graph of hexagon diagonals is connected. The six short diagonals, each joining the two neighbors of one vertex, cross their successors, and each long diagonal crosses a short diagonal. Thus one star supplies all diagonals exclusively and $R_{13}R_{46}=R_{14}R_{36}$ would be necessary. The two sides here are $16/225$ and $1/225$. The same obstruction survives adding arbitrary terms regular at the first pole that preserve its status as the smallest measured rate. This conclusion uses closure over unrestricted disk sizes.

## 16. One terminal direction at arbitrarily many poles

Suppose the sum of the proper coefficients has rank one. There is a total closure decision on this class, with arbitrary static feedthrough and terminal count. On the floating, zero-slope, statically connected class, acceptance gives an **exact** finite disk. The proof reduces disk approximation to a static problem with one interior mark. The common-direction reduction for exact networks in [R1, Appendix J] alone does not give this necessity for sequences.

Use §§4–5 and 14 to reduce to the floating, connected, zero-slope case. Positive semidefiniteness makes all nonzero residues proportional. By (32) their common direction admits a nonnegative representative $p$ with $\mathbf1^{\mathsf T}p=1$, or the target is rejected. A direction supported at one port is covered by §7. Write the target as $L+f(z)pp^{\mathsf T}$, where $L$ is its static Laplacian and $f(0)=0$. In particular $f$ is a positive sum of terms $z/(\lambda(z+\lambda))$. Fix a positive rational $t$, set $F=T_tW=L_0+f_0(z)pp^{\mathsf T}$, with $L_0=F(0)$ and $f_0(z)=f(t+z)-f(t)$, and put $d=f_0(\infty)>0$. The test asks whether the static matrix on the terminals and one interior mark
\[
 S=\begin{pmatrix}
     L_0+dpp^{\mathsf T}&-dp\\
     -dp^{\mathsf T}&d
   \end{pmatrix}                                                        \tag{36}
\]
is a disk response with that mark retained. Components may initially be disconnected, with every component meeting a mark. The test includes the prescribed cyclic order.

**Sufficiency.** At the interior mark attach a one-port load with response
\[
                   q(z)=\frac{d f_0(z)}{d-f_0(z)} .
\]
To verify its synthesis, $h=d-f_0$ is a positive sum of simple fractions $r_j/(z+\theta_j)$ with $r_j>0$ and $\theta_j>0$. Its derivative is strictly negative on each real pole-free interval. There is exactly one zero between successive poles by the endpoint signs, accounting for all zeros by the degree. Thus $q=d^2/h-d$ has only simple negative poles with negative residues, nonnegative linear slope at infinity, and $q(0)=0$. This is exactly the scalar leaf construction (20) with optional mass at the mark. Eliminating the mark gives $F$ because $dq/(d+q)=f_0$. For a connected exact network the inverse shift $T_{-t}$ is physical by [R2, “Changing the frequency origin”]. Indeed every interior component's lowest physical rate is visible by inverse positivity and the Perron eigenvector, so the shifted pencil remains positive definite on the interior and its uniform-drive extension is positive. The same argument applies separately to each terminal-bearing component. Every component here meets an original terminal since the mark has nonzero coupling $dp$. The recovered response is $W$ and its static rank forces connectedness. The synthesis for the original input restores its grounding, slope and blocks as in §§4–5 and 14.

**Necessity for two terminals.** For $n=2$, the off-diagonal of the upper block in (36) is nonpositive since it is the high-frequency off-diagonal of $F$. Its row sums are $dp$. A direct terminal spring for that off-diagonal and the two leads $dp_i$ to the mark realize (36). This also works for three terminals with all three direct pairs on the rim.

**Concentrating the mass for $n\ge3$.** Start from physical approximants $V_j$ to $W$ and form $F_j=T_tV_j$ as in (16). They converge including all derivatives at zero, by §14. Let $m_v$ be their vertex masses and $p_v$ their static harmonic rows, considered as probability columns. They include the terminal rows. By (11),
\[
 \sum_v m_v p_v p_v^{\mathsf T}=F_j'(0)\longrightarrow f_0'(0)pp^{\mathsf T}.
\]
Multiplying by $\mathbf1$ gives the first moments, and by $\mathbf1$ on both sides gives the total mass. In particular $\sum_v m_v\|p_v-p\|^2\to0$ while $\sum_v m_v\to f_0'(0)>0$.

We use a straight-line drawing to connect sites with nearby harmonic rows. Fix a strictly convex regular $n$-gon with terminal positions $b_i$ and let $\pi(u)=\sum_i u_i b_i$. For two distinct static harmonic rows $u,v$ in a disk the signed vector $u-v$ has at most two cyclic sign changes. To see this, the difference is the boundary exit current from a positive unit injection and a negative unit injection with all terminals grounded (up to the overall sign). Each positive potential component must contain the positive source, by the maximum principle, and the same holds for negative components. Positive and negative terminal currents have respective paths to these components of the appropriate signs, which cannot connect alternating boundary pairs disjointly. The conclusion with a terminal row follows directly from its single-coordinate support. For any nonzero sum-zero vector with at most two cyclic sign changes, the convex hulls of the positive and negative polygon vertices are disjoint, by a chord separating the two boundary arcs. Thus $\pi(u-v)\ne0$. Compactness on the unit sphere of the closed set of these differences gives a constant $C_n$ with
\[
                       \|u-v\|\le C_n |\pi(u)-\pi(v)| .                 \tag{37}
\]

For each finite graph we may triangulate its disk before taking its harmonic drawing. Subdivide edges if necessary using massless series vertices and retain the original terminal cycle as the outer polygon by adding its missing arcs. Here one may first add a cycle in the outer collar and subdivide parallel interior edges to make the complex simple. Extend the embedded graph to a simplicial triangulation with just the terminals on the boundary, using extra interior vertices as needed. Use arbitrarily small positive stiffness on new edges and zero new masses. For each graph choose them small enough that the response on growing compact positive intervals, the static response and the original static harmonic rows change by $o(1)$ along the sequence. This follows by eliminating the added massless vertices first with original vertices marked. The extra form tends to zero by testing bounded extensions, and the original finite interior Dirichlet block is invertible. Subdividing original edges in series preserves all original data. Thus the preceding concentration still holds. The weighted harmonic positions $\pi(p_v)$ give a straight-line embedding of this triangulated disk by the convex boundary embedding theorem. [Tutte embedding theorem for disk triangulations, §2](https://doi.org/10.1007/s00454-021-00359-4)

Choose radii $\rho_j\downarrow0$ slowly enough that the mass outside the Euclidean ball about $\pi(p)$ of radius $\rho_j$ is $o(1)$. This follows from the second-moment bound. The ball avoids every terminal because $p$ has at least two positive coordinates and each polygon vertex is extreme. Use a convex polygonal neighborhood contained in the ball of radius $2\rho_j$ and containing the smaller ball. Its intersection with the drawing polygon can be taken in general position relative to edges. Every point at which we split a spring is a massless series vertex with the linearly interpolated static row, by dividing resistance in proportion to segment length. Some positive-mass vertex lies in the smaller ball for large $j$, and one can choose one there with row tending to $p$ by concentration. By (37), every vertex inside the neighborhood, including inserted intersection vertices, has row $p+o(1)$ uniformly.

Identify the portion of the drawing in the neighborhood to a single interior mark. In graph terms, split the springs at the polygon intersections, join the occupied segments and isolated vertices inside by arcs in the faces, and contract the resulting connected set. Such arcs exist by taking the boundaries of the subdivided cells of the neighborhood and adding arcs inside any face as needed. Extra arc endpoints on springs can be inserted as series vertices. All lie inside the same convex neighborhood. The new arcs only impose equality on the selected displacements. If the neighborhood reaches an outer edge, it meets an interval containing no terminal. The embedding after contraction can put the mark just inside that boundary interval, by enlarging the disk locally. The only original vertices outside that are affected by this operation are incident to split springs. For the next steps keep only the static springs and mark.

**What the contraction preserves.** Let $L_j$ denote the original static response after the triangulation. Let $L'_j$ denote the response with the mark free, $p'_j$ its static harmonic row and $c_j>0$ its conductance to the grounded terminals. The full energy with its value fixed to $y$ is
\[
                   x^{\mathsf T}L'_j x+c_j(y-p_j^{\prime\mathsf T}x)^2. \tag{38}
\]
At $y=p^{\mathsf T}x$ this tends to $x^{\mathsf T}L_0x$ for every fixed drive $x$ with $p^{\mathsf T}x$ distinct from each $x_i$. In fact $L'_j\succeq L_j$ by minimization with additional constraints. For the upper bound take the old static harmonic potential. Every value to be identified lies within $\epsilon_j=o(1)$ of $p^{\mathsf T}x$ by (37). Apply a scalar piecewise linear function that fixes each terminal value, collapses this interval to its center, and interpolates back to the identity at the neighboring terminal values. Its Lipschitz constant is $1+o(1)$ because the terminal values in this fixed drive have positive distance from the center. Its energy is at most $(1+o(1))^2x^{\mathsf T}L_jx$. This supplies a feasible test vector even on the added equality arcs. Such drives form an open dense set. Finitely many of their outer products span the symmetric matrices. The sandwich and (38) give $L'_j\to L_0$ and $c_j(y-p_j^{\prime\mathsf T}x)^2\to0$ at each of these drives.

Moreover $\liminf c_j\ge d$. Prescribe uniform terminal values one and ground the contracted mark. The static minimizer takes values in $[0,1]$ and has energy $c_j$ by (38). Use it on the original triangulated network at any fixed $s>0$. Its mass energy is bounded by $s$ times the mass outside the contracted set, hence is $o(1)$. Thus $\liminf c_j\ge\mathbf1^{\mathsf T}F(s)\mathbf1=f_0(s)$. Send $s\to\infty$. This lower bound also gives $p'_j\to p$ from (38) on a spanning set of drives.

If $c_j>d$, add a massless marked leaf at the contracted vertex and make the old mark free. A spring of stiffness $dc_j/(c_j-d)$ makes the new marked conductance $d$ by series addition. This preserves its harmonic row and the free response. Otherwise keep the mark. The resulting marked conductances converge to $d$, so their full static matrices converge to (36) by (38).

**Bound and decision.** A static disk with $n$ rim terminals and one retained interior mark admits a response-preserving reduction with at most $n(n-1)+1$ springs, by the medial strand bound of Alexandr, Burks, Chepuri and Commins as counted in [R1, Appendix C.5]. The moves have positive weights. [Theorem 4](https://arxiv.org/abs/1812.01517) Apply this before taking the limit. On bounded graphs the static energy compactification of §6 now applies with the interior mark treated as a prescribed variable. Finite entries of (36) preclude contraction between two distinct prescribed vertices. An edge contraction running to the rim meets at most one rim label, and the class of the interior mark misses every such label. The result is a finite static realization of (36) with the same marking. One can bound the vertex count by $n+1+2(n(n-1)+1)$, including isolated marks. Enumerate the finitely many marked disk topologies at this bound and solve their static equations by real quantifier elimination. This proves necessity, termination, and the asserted synthesis.

## 17. One pole with all static terminal pairs coupled

There is also a total decision for every one-pole input for which the static mutual conductance $-W_{uv}(0)$ is strictly positive on **every** distinct pair. The constant feedthrough may include non-rim couplings, and the residue may have full rank. After removal of grounding and slope, every accepted target on this class has an exact disk. We prove this by separating the contributions supported on rim pairs from a single possible interior profile.

Shift the normalized target by a fixed $t>0$ as in §16. Write $F=T_tW=L+zR/(\lambda(z+\lambda))$ with $\lambda$ the shifted rate. Choose $t$ small enough that $-L_{uv}>0$ for all $u\ne v$ (continuity at zero). Write $F_j=T_tV_j$ for its approximants, constructed from physical approximants to the normalized target. Their terminal masses tend to zero by the zero-slope endpoint argument of §15 and can be set to zero. In each shifted graph put $G=L_{II,j}^{-1}$, let $H$ be the static interior harmonic extension, $M$ the interior mass diagonal, $P=M^{1/2}GM^{1/2}$, $X=M^{1/2}H$, and $a=X\mathbf1$. Here $P$ includes zero rows for massless sites. The positive eigenvalues of $P$ are at most $1/t$ by the physical frequency shift. The static rows $p_i=H_{i:}^{\mathsf T}$ are probability vectors and $a_i=\sqrt{m_i}$. Direct elimination gives
\[
 F_j(z)=F_j(0)+z X^{\mathsf T}(I+zP)^{-1}X.
\]
Thus $X^{\mathsf T}P^h X\to g^{h+2}R$ for $h=0,1,2$, where $g=1/\lambda$, by convergence of the Taylor coefficients at zero. In particular $\|(P-gI)X\|_{\rm F}\to0$. The site measures $\sum_i m_i\delta_{p_i}$ have a weak limit $\mu$ along a subsequence with $\int pp^{\mathsf T}\,d\mu=g^2R$. The proofs of (34)–(35) apply to these rows at zero using the static $G,H$ above. They give simultaneous disk embeddability of the stars for any finite subset of $\operatorname{supp}\mu$.

**Which profiles can occur.** Suppose $p\in\operatorname{supp}\mu$ sees terminals $a,b$, meaning $p_a,p_b>0$. Suppose $u,v$ alternate with $a,b$ on the rim and $p_u=0$. Take positive-mass sites with rows tending to $p$ and attach a weak probe as in (35). Test the three edges from the probe to $a,b$ and from $u$ to $v$. This graph requires an omission. The switched path product in (X.1) for the edge to $a$ and the edge $uv$ tends, as the probe stiffness goes to zero, to
\[
                 \frac{H_{iu}(-F_{j,av}(0))}
                      {H_{ia}(-F_{j,uv}(0))}.
\]
The same bound holds with $b$ in place of $a$. Both tend to zero by the choice of site and $-L_{uv}>0$. This contradiction also applies with $u,v$ exchanged. Thus a support of size two is a rim pair. If a proper support contains at least three vertices, take a missing vertex $u$ in a boundary gap between consecutive support vertices $a,b$. Any other support vertex $v$ then alternates with $u$ across $ab$, again impossible. Two distinct full-support profiles would have simultaneously embeddable stars to the same three terminals. Adding an exterior vertex adjacent to those terminals would give a planar $K_{3,3}$. Thus the support consists of singleton and rim-pair profiles and at most one full-support point. We may assume $n\ge3$, since §15 decides the two-terminal one-pole case.

**Separating the masses.** If there is a full-support point, let $B$ be a small open ball containing it whose closure misses all singleton and rim-pair profiles. Take $B$ empty if there is no such point. Let $J$ be the diagonal indicator on sites outside $B$. We claim
\[
                        \|(P-gI)JX\|_{\rm F}\longrightarrow0.            \tag{39}
\]
For $A=P$ and $A=P^2$, the proof of (34) gives $\sum_{i,j} A_{ij}a_i a_j\|p_i-p_j\|^2\to0$ using (33) in its present form and the bound on $\|P\|$. Both matrices are entrywise nonnegative. For a Lipschitz function $u$ on the simplex put $v_i=a_i u(p_i)$. Expanding $\sum A_{ij}a_i a_j(u(p_i)-u(p_j))^2$ gives $v^{\mathsf T}Av-g^h\|v\|^2\to0$ for $A=P^h$, $h=1,2$, since $P^h a-g^h a\to0$ in norm. Combining these two identities gives $\|(P-gI)v\|\to0$. On the support of $\mu$, the function $\mathbf1_{B^c}(p)p_u$ agrees with a Lipschitz function, obtained by interpolating across a small annulus disjoint from the support. The $\sum m_i$ measure of that closed annulus tends to zero. The operator bound allows this approximation in the last norm, proving (39) one column at a time. The corresponding claim for $(I-J)X$ follows by subtraction.

Set
\[
 R_s=\lambda^2\int_{B^c} pp^{\mathsf T}\,d\mu,\qquad R_b=R-R_s .
\]
The subscript $s$ denotes the contribution on singletons and rim pairs. $R_b$ has rank at most one. On each trial replace masses outside $B$ by static diagonal springs to zero of stiffness $s m_i$ for a fixed $s>0$, and retain the ordinary masses inside. Temporarily denote the response by $U_j(z)$. With $Q=sJ+z(I-J)$ the static Schur formula gives
\[
 U_j(z)=F_j(0)+
 X^{\mathsf T}Q^{1/2}(I+Q^{1/2}PQ^{1/2})^{-1}Q^{1/2}X .
\]
By (39) the inverse acting on the displayed columns can be replaced in the limit by $(I+gQ)^{-1}$. Indeed substituting $(I+gQ)^{-1}Q^{1/2}X$ into the linear system leaves a residual tending to zero, as it involves bounded scalar multiples of $(P-gI)JX$ and $(P-gI)(I-J)X$. The inverse has norm at most one. The estimate is uniform on bounded nonnegative $z$ intervals. Consequently
\[
 U_j(z)\longrightarrow L+\frac{sR_s}{\lambda(\lambda+s)}
                             +\frac{zR_b}{\lambda(\lambda+z)} .
\]
Physical disks realize $U_j(z)-\operatorname{diag}(U_j(0)\mathbf1)$: solve the static problem with the added shunts and uniform terminal values, then use its positive extension $h$ to rescale the springs and the retained masses as in (16). The interior correction vanishes and the terminal correction is exactly the stated diagonal. Sending $s\to\infty$ now puts the following core in disk closure:
\[
 L+\frac{R_s-\operatorname{diag}(R_s\mathbf1)}{\lambda}
          +\frac{zR_b}{\lambda(\lambda+z)}.
\]
It is floating. Sections 5 and 16 give an exact, possibly disconnected realization of the core: use independent noncrossing static blocks or blocks with a single proper direction. Although these intermediate coefficients can be real, the existence proof in §16, including the finite static compactification, applies verbatim over the reals.

The matrix $R_s$ is a finite sum of nonnegative rank-one factors on singleton or rim-pair supports by conic Carathéodory on their compact union. The stars of §15 for these factors fit in an outer collar of the core, using successive parallel paths at a shared rim pair. Their total response is $\operatorname{diag}(R_s\mathbf1)/\lambda-R_s/(\lambda+z)$. Adding it restores $F$ exactly. Every retained component meets a terminal, and its static rank makes the union connected. The exact inverse shift from §16 restores $W$ after normalization.

For a terminating algorithm apply the one-pole finite exact synthesis bound of [R1, Appendix C] to the normalized target, at most $1+n^2(n(n-1)+1)$ vertices. The preceding argument proves that closure implies success of that finite search on the declared class. Restore grounding and slope for each requested refinement. In particular the requirement of positive static mutual conductance here is on the zero-frequency **target** after analytic continuation. It does not constrain the sizes, graphs or parameters of the trial disks.

## 18. Preserving zero entries in a static marked limit

Consider static disk networks with a fixed set of marked vertices, including the ordered rim terminals and any finite number of prescribed interior marks. Let $S$ be a finite matrix in their response closure. For every $\epsilon>0$ there is a marked disk with response within $\epsilon$ of $S$ for which **all the zero off-diagonals of $S$ vanish exactly**. The approximating network may have multiple components. If the off-diagonal block between distinct interior marks of $S$ vanishes, there is a finite marked disk with response **exactly** $S$.

Here the marked data can be real. The proof of the first assertion requires a joint guarantee on the tiny mutual conductances and the absolute error on the full matrix. A relative quadratic-form estimate alone can change a tiny off-diagonal by an amount comparable to the error on the full matrix. The following edge updates are related to the minor sparsification of Li and Schild [S2].

**A bounded-size random network.** Let $S_0$ be a trial's response and suppose $\operatorname{tr}S_0\le B$ for a fixed $B>0$. Omit components without a mark. At the current graph, with response $Y$, the contribution of an edge of stiffness $w$ to the minimized static quadratic form is $T=wdd^{\mathsf T}$, where $d^{\mathsf T}x$ is its voltage drop in the harmonic extension of marked values $x$. Thus $\sum_e T_e=Y$. Let $b$ be its oriented incidence vector, $I$ the unmarked vertices and $\ell=w b_I^{\mathsf T}L_{II}^{-1}b_I\in[0,1]$. The upper bound follows from $L_{II}\succeq w b_I b_I^{\mathsf T}$. Changing $w$ to $w(1+u)$ changes $Y$ by
\[
                            \frac{u}{1+u\ell}\,T.                         \tag{40}
\]
Indeed allowing a correction $v$ to the old minimizing interior displacement adds $v^{\mathsf T}L_{II}v+uw(d^{\mathsf T}x+b_I^{\mathsf T}v)^2$ to the old energy. Minimizing this expression proves (40), including by limit for contraction when $\ell>0$.

With $m$ edges choose an edge of minimum $\operatorname{tr}T\le\operatorname{tr}Y/m$. For $\ell\le1/2$ choose between deletion and doubling the stiffness. The two multipliers in (40) are $-1/(1-\ell)$ and $1/(1+\ell)$. For $\ell>1/2$ choose between contraction and halving the stiffness, giving multipliers $1/\ell$ and $-1/(2-\ell)$. In both cases choose probabilities to give multiplier of mean zero. All absolute multipliers are at most two and the probability of reducing the edge count is at least $1/4$. A deletion pivot has $1-\ell>0$. A contraction cannot identify two marked vertices since their edge has $b_I=0$. Contractions toward a rim terminal can be performed locally in the disk. Loops can be discarded and parallel springs combined.

Stop when $m\le N$ or $\operatorname{tr}Y>2B$. The matrix process is a martingale. Before stopping each step has squared Frobenius change at most $16B^2/m^2$. The expected number of steps spent at any $m>N$ is at most four, since each step there leaves that count with conditional probability at least $1/4$. The stopping time is finite almost surely, as the initial graph is finite. Orthogonality of martingale increments, first for deterministic truncations and then by passage to the limit, gives for the stopped value $Y_{\rm end}$
\[
 \mathbb E\|Y_{\rm end}-S_0\|_{\rm F}^2
          \le64 B^2\sum_{m>N}m^{-2}\le64 B^2/N,\qquad
                   \mathbb E Y_{\rm end}=S_0 .                            \tag{41}
\]
The truncated variables are uniformly bounded since the last increment is bounded and the trace before stopping is at most $2B$. This also justifies passage of the means.

**Exact zeros at prescribed accuracy.** Apply (41) to a sequence $S_j\to S$ with bounded traces. Take $N$ large enough that with probability at least $3/4$ the response error from $S_j$ is less than $\min(\epsilon/3,B/(2\sqrt h))$, where $h$ counts the marks. On that event the trace stop could not have fired, so the result has at most $N$ edges. For the finite list of missing pairs let $v_j$ be the sum of their mutual conductances in $S_j$. All corresponding stopped conductances are nonnegative and their expected sum is $v_j$ by (41). With probability tending to one this sum is at most $\sqrt{v_j}$, including almost surely zero if $v_j=0$. Pick one graph satisfying both conditions along the tail. At fixed $\epsilon$ their sizes are uniformly bounded. Extract a limit of their static marked matrices and apply the bounded-graph compactification of §16, now keeping every mark distinct. Finiteness of the limiting matrix rules out contractions between marked vertices. This gives an actual marked disk with the required zeros and with error below $\epsilon$.

**Finite attainment with uncoupled interior marks.** In any one of the last disks, a connected component left after all marks are removed has strictly positive effective mutual conductance between each two distinct marks it touches. This follows from the strictly positive interior Dirichlet inverse on that component. Hence it touches at most one interior mark under the stated zero pattern. Separate these components with their contacts, and count direct marked springs as additional pieces. Every piece has all its terminal contacts on the rim and at most one further mark. It can be replaced with uniformly bounded size by the circular planar or single-interior-mark static theorem of §16. To preserve placement, use a thin tree neighborhood inside the piece joining all its rim contacts, with the possible interior mark reached inside the neighborhood. The connected unmarked component supplies such a tree with one incident edge per contact. The neighborhood has the inherited rim order and fits the old sectors, so these replacements coexist. An interior mark shared with other pieces may be left at the boundary of this neighborhood: in that case it is cofacial with the rim contacts in the stand-alone piece if the rest connects it to a rim contact without using the piece. Cut to the rim along that rest path to apply ordinary circular synthesis in the inherited order. If there is no such rest path, all other attachments there are one-vertex attachments and may be placed back in a sector after the one-mark replacement. This is the placement argument of [R1, Appendix AX]. Pieces with at most one contact contribute zero.

The full marked matrix is the sum of the piece matrices. Conic Carathéodory preserves that sum with at most $\binom h2$ original pieces and positive rescalings, using the off-diagonals as coordinates. Keeping a subset preserves the simultaneous embedding. Thus there is a size bound depending on $h$ alone after imposing the zeros. Apply static compactification again as $\epsilon\downarrow0$. The result realizes $S$ exactly.

## 19. Complete decision for one measured pole

For arbitrary terminal count, residue rank, static matrix and positive band, closure for a single measured pole is decidable. After normalization by §§4–5 and 14, every statically connected accepted block has an exact disk. The search bound is the one-pole exact bound at the end of §17. Together with §7 this decides every input with at most one measured pole.

**Separation of profiles.** Use the shifted trials of §17, with $t>0$ and shifted rate $\lambda$. Positivity of every static mutual conductance is no longer assumed. Simultaneous star embeddability still holds on the support of $\mu$. Call the support points with at least three positive coordinates $p_1,\ldots,p_k$. They are finite: two distinct points cannot both see the same triple, by the $K_{3,3}$ argument. Their coordinate supports are pairwise incomparable by inclusion. Each is isolated from the other points of $\operatorname{supp}\mu$, because the rest lie on the closed union of the simplex edges. Write $m_r=\mu(\{p_r\})>0$ and
\[
 R_b=\lambda^2\sum_r m_r p_rp_r^{\mathsf T},\qquad R_s=R-R_b.
\]
For $n=2$ use §15. Take disjoint balls $B_r$ about these points, separated from the singleton and pair profiles. The proof of (39) works for each ball's indicator $J_r$ and for the complementary indicator $J_s$. Hence the selective grounding calculation works with any bounded nonnegative scalar load chosen separately on each class. More explicitly, when the loads are $q_\ell$, its limiting response is $L+\sum_\ell q_\ell X_\ell^{\mathsf T}X_\ell/(1+q_\ell/\lambda)$, where $X_\ell^{\mathsf T}X_\ell$ denotes $\int_\ell pp^{\mathsf T}d\mu$. Only this integral is required. Take the $s$-class load constant $s$, and take the loads on the balls to be mass terms. Perform the static ground-state correction of §17. Let $s$ tend to infinity along a diagonal sequence of trials. This yields physical approximants to the core
\[
 L_c+\frac{zR_b}{\lambda(\lambda+z)},\qquad
 L_c=L+\frac{R_s-\operatorname{diag}(R_s\mathbf1)}{\lambda}.
\]

We need two properties of these particular approximants. First, the mass in class $r$ converges to $m_r$ and concentrates at static harmonic row $p_r$. Indeed with $Q=sJ_s$ the loaded static extension in mass-normalized coordinates is $(I+PQ)^{-1}X$. At fixed $s$ it differs in Frobenius norm from $(I+gQ)^{-1}X$ by $o(1)$ by (39). Here $(I+PQ)^{-1}=I-PQ^{1/2}(I+Q^{1/2}PQ^{1/2})^{-1}Q^{1/2}$ is bounded at fixed $s$, since $\|P\|\le1/t$. On each $B_r$ the latter extension equals $X$. The physical ground-state correction multiplies each mass by $h_i^2$ and divides the loaded row by $h_i$, where $h_i$ is its loaded row sum before mass normalization. Thus the mass-normalized rows and their sums on each ball converge in the indicated norm to their original values, which proves the concentration assertion. Second, if all masses except class $r$ are set to zero, the responses converge to $L_c+z\lambda m_r p_rp_r^{\mathsf T}/(\lambda+z)$ by the same selective-load calculation. The static ground-state correction is common to all these trials because it uses the zero-frequency extension. Both properties and convergence on compact positive bands hold along a single diagonal sequence, by imposing finitely many bounds at each step. If $k=0$, the core is static and already has finite synthesis.

**Putting one mark at each isolated profile.** Apply the harmonic triangulation and neighborhood contraction of §16 simultaneously at $\pi(p_r)$. These positions are distinct by (37) applied to trial sites converging to the selected profiles. They are strictly inside the polygon because each profile sees at least three vertices. Perturb each finite graph in the triangulation step sufficiently little to preserve the two properties just proved, including the trials using one class alone. Choose independently shrinking, pairwise disjoint convex neighborhoods capturing all but $o(1)$ of the corresponding mass. Their harmonic rows are uniformly $p_r+o(1)$ in neighborhood $r$ by (37). Denote by $L'$ the free static response after contraction, by $p'_r$ its harmonic rows at the marks, and by $G'$ the Green matrix restricted to these marks with the original terminals grounded. It is positive definite, since the contracted trial graph is connected.

For a fixed generic drive $x$, flatten the old static potential near each $p_r^{\mathsf T}x$ as in §16. These real numbers can be taken distinct from each other and every $x_i$, since the profiles are distinct and are not terminal vertices. One piecewise linear scalar function fixes all $x_i$, has the required constant values on the disjoint shrinking intervals and has Lipschitz constant $1+o(1)$. Consequently, $L'\to L_c$. The excess energy when all marks are held to $p_r^{\mathsf T}x$ tends to zero. Holding just mark $r$ there costs $(p_r^{\mathsf T}x-p_r^{\prime\mathsf T}x)^2/G'_{rr}$ above the free energy, so this quantity also tends to zero.

For uniform terminal values one and mark $r$ pinned at zero with the others free, the contracted static energy is $1/G'_{rr}$. Test this minimizer back on the trial that retains only the class-$r$ masses, whose mass outside the pinned neighborhood is $o(1)$. At any fixed $z>0$ this gives
\[
 \liminf 1/G'_{rr}\ \ge\ z\lambda m_r/(\lambda+z).
\]
Thus $\limsup G'_{rr}\le1/(\lambda m_r)$, and $p'_r\to p_r$ by the excess-energy estimate on generic spanning drives.

For two different marks the harmonic transfer satisfies
\[
          (p'_r)_i\ \ge\ (G'_{ru}/G'_{uu})(p'_u)_i
                    \qquad\text{for every terminal }i.
\]
Indeed the fraction is the value at $r$ for a unit voltage at $u$ with the terminals grounded. Grounding $u$ in the original drive to terminal $i$ leaves a nonnegative extension, giving the inequality by superposition. Choose $i$ in the support of $p_u$ and outside the support of $p_r$. The diagonal bound and convergence of the rows show $G'_{ru}\to0$.

At each mark add a marked leaf in series, making the old mark free, if the resistance $\max(0,1/(\lambda m_r)-G'_{rr})$ is positive. This adds precisely that number to its Green diagonal and leaves the other Green entries, the free static response and the harmonic rows unchanged. Indeed for prescribed currents from the new leaves all those currents reach their original attachment vertices, with only the additional voltage drops on the respective leads. The new Green matrix converges to $\operatorname{diag}(1/(\lambda m_r))$. With $H'$ the matrix of the marked rows, the full marked quadratic form is
\[
                x^{\mathsf T}L'x+(y-H'x)^{\mathsf T}(G')^{-1}(y-H'x)
\]
using the updated Green matrix. It converges to a finite static marked matrix whose interior block is diagonal with entries $\lambda m_r$. Section 18 realizes that limit exactly. Put mass $m_r$ at its mark $r$. Minimization in $y$ adds $\sum_r z\lambda m_r(p_r^{\mathsf T}x)^2/(\lambda+z)$ to the free form $x^{\mathsf T}L_c x$. This is the exact core.

**Restoring the pair contributions without crossing the core.** Factor $R_s$ by conic Carathéodory using actual singleton and pair profiles in the compact support outside the balls. A selected two-terminal support $a,b$ supplies a chord. No two such chords with distinct endpoints alternate, by simultaneous star embeddability. Also, for any $u,v$ alternating with $a,b$, the original shifted static entry $L_{uv}$ is zero. Otherwise the single-probe argument of §17 applies with a selected profile supported on $a,b$, which has zero $u$-coordinate. By (18), the shifted response has identically zero $uv$ entry. In particular $R_{uv}=0$; the two factors $R_s,R_b$ are both entrywise nonnegative, so their $uv$ entries vanish as well. It follows that $(L_c)_{uv}=0$.

Take the finite core and separate its direct terminal springs and its components after all terminals are removed, retaining their incident leads. The attachment set of any such component forms a clique of strictly positive static mutual conductances, by the positive Dirichlet inverse. Hence none of these attachment sets has a pair crossing a selected chord. Cut the terminal polygon by the selected chords. Each core piece has its attachments in one closed polygonal cell: the convex hull of its attachments cannot cross any cut, and a hull lying along a cut can be assigned to either incident cell. A singleton at a cut endpoint may likewise be assigned to an incident cell. For each cell take the union of its assigned pieces as a subgraph of the original core disk. Its induced orders agree with those of the cell. It can be drawn in a disk occupying that cell with the same attachment order, avoiding the other cell vertices except at attachments. Direct edges and pieces with two attachments on a cut are included in the same construction. Embed the extra two-port stars along the cuts, for example in narrow collars reserved on one side of the cell boundaries, and the singleton stars in terminal sectors. This gives a simultaneous disk embedding.

These added stars have response $\operatorname{diag}(R_s\mathbf1)/\lambda-R_s/(\lambda+z)$, restoring $F$. If its static response has more than one component, the exact inverse shift is made component by component as in §16. The recovered target has connected static support in the normalized block, so after omission of terminal-free pieces the recovered disk is connected. This proves that finite exact enumeration at the one-pole bound is a total closure decision after normalization. It covers the two controls of the request as special cases of the affine and one-pole decisions.

## 20. Separating slow and fast contributions at two poles

Let $R_1,R_2$ be the positive semidefinite proper coefficients at $0<\alpha<\beta$. Normalize to zero slope and floating connected static response. For at most three terminals disk closure is equivalent to **exact** disk synthesis. Appendix D of [R1] gives the finite test for two terminals (at most six vertices), and Appendix AD.2 gives it for three (at most 24). No bound on the physical rates or sizes of the approaching disks is assumed. The separation argument below also gives finite arbitrary-wiring attainment for the proper coefficients of any two-pole disk limit.

For two terminals, (32) gives $(R_1)_{12}\ge0$, and $z^2 W'_{12}(z)\ge0$ gives $(R_1+R_2)_{12}\ge0$ on passage to infinity. The remaining conditions of [R1, D.1] are exactly the spectral, static and slope conditions already obtained and $A_{12}\le0$ at infinity. This settles that case.

**Using the gap between the two rates.** Work now with arbitrary $n$. For $\epsilon\downarrow0$ shift the target by $-\alpha+\epsilon^2$ using §14. Its new rates are $\epsilon^2$ and $\beta-\alpha+\epsilon^2$, with proper coefficients unchanged. At fixed $\epsilon$ take approximants to this shifted target, write $K,C$ for the normalized physical matrices, and put $J=1/\epsilon$ for $\epsilon<1$. Select the nonnegative matrices
\[
 X=(J-\epsilon)(K+JI)^{-1}C,\qquad
 P=\epsilon(K+\epsilon I)^{-1},\qquad Y=PX .
\]
The entries of $P$ are nonnegative and $\|P\|\le1$. The identity
\[
 Y=\epsilon\big[(K+\epsilon I)^{-1}-(K+JI)^{-1}\big]C
\]
bounds $Y$ entrywise above by $\epsilon$ times the mass-normalized harmonic extension at $\epsilon$. As the graph limit is taken first at each $\epsilon$, followed by $\epsilon\downarrow0$, the following limits hold:
\[
 X^{\mathsf T}X\to R_1+R_2,\qquad
 X^{\mathsf T}P^jX\to R_1\quad (1\le j\le4).                            \tag{42}
\]
Indeed integrate $\theta(1+\theta)(J-\epsilon)^2/(\theta+J)^2$ times $(\epsilon/(\theta+\epsilon))^j$ against the proper measure of (6). At fixed $\epsilon$ the multipliers extend continuously at both endpoints, vanish at rate zero, and the limiting slope endpoint has zero weight. At the two target rates the $X$ filter tends to one, whereas the $P$ filter tends respectively to one and zero. Take a diagonal sequence realizing (42), with $\epsilon\,|V_{uv}(\epsilon)|$ uniformly bounded for $u\ne v$: the corresponding shifted target off-diagonals are $O(1/\epsilon)$ at $\epsilon$. The frequency shifts may change the diagonal static terms substantially without affecting this bound.

**Profiles seen by the slow coefficient.** Write $a=Y\mathbf1$, $p_i=Y_{i:}^{\mathsf T}/a_i$. Every positive site has $a_i>0$ by inverse positivity. By (42), $PY-Y\to0$ in Frobenius norm, as does $P^2Y-Y$ by contraction. The proof of (34) therefore gives vanishing weighted squared profile differences for both $P$ and $P^2$, with site weights $a_i$. The supports of any finite set of distinct profiles in the limiting measure $\sum a_i^2\delta_{p_i}$ admit simultaneously embedded stars. Indeed use the weak probe construction at frequency $\epsilon$. Bound its switched path product by
\[
     \frac{(-V_{uv}(\epsilon))\,\epsilon\,P_{ij}}{Y_{iu}Y_{jv}},
\]
using the upper bound on $Y$ and the definition of $P$. The terminal factor is uniformly bounded, so the random selection in (35) applies unchanged. In particular at most one slow profile contains any fixed triple of terminals.

**Which faster columns can accompany a slow profile.** Put $\sigma_i=\sum_t(X_{it}+Y_{it})$ and record the nonnegative columns $\xi_i=X_{i:}^{\mathsf T}/\sigma_i$ and $y_i=Y_{i:}^{\mathsf T}/\sigma_i$. The measures with weights $\sigma_i^2$ on the compact simplex of $(\xi,y)$ have bounded total mass by (42). Pass to a weak limit $\nu$. Write $v=\mathbf1^{\mathsf T}y$ and $p=y/v$ where $v>0$. The marginal of $v^2\,d\nu$ under $p$ is the slow profile measure just used, since $v^2\phi(y/v)$ extends continuously by zero at $v=0$ for continuous $\phi$.

For every Lipschitz scalar $\phi$ on the profile simplex, the proof of (39) applied to $P,P^2$ now gives $\|(I-P)(a_i\phi(p_i))_i\|\to0$. Since $Y=PX$ and $\|X\|_{\rm F}$ stays bounded, taking inner products with columns of $X$ yields
\[
             \int_{v>0} v\,\phi(p)\,(\xi-y)\,d\nu=0 .                    \tag{43}
\]
The integrand extends continuously by zero at $v=0$. Lipschitz tests determine finite measures on the simplex, so (43) also holds for every bounded Borel $\phi$. In particular $\xi_t=0$ almost everywhere on $\{v>0,\ p_t=0\}$, by testing its coordinate with the indicator of $\{p_t=0\}$. For any Borel group $E$ of slow profiles define
\[
 P_E=\int_{v>0,\ p\in E} yy^{\mathsf T}\,d\nu,\qquad
 S_E=\int_{v>0,\ p\in E}\xi\xi^{\mathsf T}\,d\nu .
\]
Then $S_E-P_E=\int_{v>0,\ p\in E}(\xi-y)(\xi-y)^{\mathsf T}d\nu\succeq0$, by (43) with $\phi(p)=p_u\mathbf1_E(p)$. Both $P_E$ and $S_E$ are entrywise nonnegative. Also $\int yy^{\mathsf T}d\nu=R_1$ and $\int \xi\xi^{\mathsf T}d\nu=R_1+R_2$ by (42). The part $S_d$ of the latter integral on $v=0$ is completely positive and has zero slow coefficient.

**Three-terminal assembly.** Group profiles with two positive coordinates by their terminal pair, allocating singleton profiles to any incident pair. By (43) each group's two coefficient matrices $P_E$ and $Q_E=S_E-P_E$ are positive semidefinite and supported on that pair, and $P_E,P_E+Q_E$ are entrywise nonnegative. If there is a full-support slow point, its contribution has $P_*=bb^{\mathsf T}$ with $b>0$ because that point is unique and isolated from the pair supports. Allocate all of $S_d$ to its faster coefficient, giving $Q_*\succeq0$ and $P_*+Q_*\ge0$ entrywise. If there is no such slow point, factor $S_d$ by the nonnegative triangular factorization for three terminals in [R1, D.3]. This gives at most one full-support fast-only star and remaining factors on singletons or pairs. These are exactly the feasibility alternatives in [R1, AD.2]. That construction uses a disk for the full-support part, puts the other parts along the three sides, and supplies the prescribed constant mutual conductances with rim springs. It proves finite exact attainment and therefore the claimed decision. Neither a separate fit at each pole nor a separate drawing of each Gram factor was assumed.

For general $n$, (43) also gives a finite moment witness if crossings are allowed. On each $v>0$ level of $p$ take the conditional law under $v^2d\nu$ of $x=\xi/v$. Identity (43) gives its conditional mean $p$, with conditional second moment $T$ finite almost everywhere. The pair $(p,T)$ is an expectation of $(x,xx^{\mathsf T})$ for nonnegative $x$, hence has a finite moment representation. For clarity, the expectation of an integrable random vector in finite dimension belongs to the convex hull of its values on a full-measure set: it lies in the closed convex hull by separation, and if on a relative boundary, a supporting hyperplane contains the random vector almost surely. Reduce dimension until the mean is in the relative interior, which is contained in the convex hull, and apply Carathéodory. Apply the same argument to the integrable pair $(pp^{\mathsf T},T)$ under the normalized profile marginal. Conditional laws exist on these Euclidean Borel spaces, and the normalization's total mass is restored in the conic coefficients. This selects finitely many slow blocks with the required first and second moments in each. The construction [R1, L.1] with $K'=\beta I-(\beta-\alpha)uu^{\mathsf T}$ realizes each block from those moments. Completely positive factors of $S_d$ give fast-only stars. Direct terminal springs and masses restore the specified polynomial part by the row-sum identity. This last unrestricted-wiring deduction does not ensure that the blocks can be embedded together for general $n$.

## 21. Terminal pairs with sparse proper interactions at any pole count

Write the normalized target as $A-\sum_\ell R_\ell/(z+\lambda_\ell)$. Its proper interaction graph has an edge $uv$ if some $(R_\ell)_{uv}\ne0$ for $u\ne v$. If this graph is triangle-free, all three exact-network necessity tests in [R1, Appendix S] hold for **every disk limit**, even with unbounded trial spectra.

1. Distinct edges do not alternate in the terminal order.
2. The Laplacian with off-diagonals $A_{uv}$ is circular planar. A pair with $A_{uv}<0$ cannot alternate with a proper edge.
3. For every $\ell$, the matrix with diagonal $(R_\ell)_{uu}$ and off-diagonals $-|(R_\ell)_{uv}|$ is positive semidefinite.

**Common positive profile bounds for every residue.** Use the physical shifts $F_j=T_tV_j$, $t>0$, and the matrices $P,X$ of §17. In this paragraph the shifted rates need not coincide. Choose $0<\delta<t$ and set
\[
 Z=(I-\delta P)^{-1}X,\quad a=Z\mathbf1,\quad
                  P_-=(I-\delta P)^{-1}P.
\]
These matrices are nonnegative, from the convergent Neumann series and $\|P\|\le1/t$. Work on positive sites, omitting zero mass rows. The matrix $Z$ gives the mass-normalized extension at shifted argument $-\delta$, $P_-$ the corresponding mass-normalized Green matrix. Both can also be read in the physical disk shifted back by $\delta$ using the positive uniform extension as in §14. Indeed its new mass root acquires the factor $h_i$ that cancels the division of each extension row by $h_i$, and the congruence factors similarly cancel in its normalized Green matrix. In particular the probe tests at this argument are physical. The terminal off-diagonals there converge to those of $W(t-\delta)$.

Let $g_\ell=(t+\lambda_\ell)^{-1}$ and for each $\ell$ take its Lagrange polynomial $l_\ell$ on the distinct nodes $g_q$, with $l_\ell(g_q)=\mathbf1_{\ell=q}$. Put $U_\ell=l_\ell(P)X$. Expanding the transfer at zero as in §17 gives $X^{\mathsf T}P^hX\to\sum_\ell g_\ell^{h+2}R_\ell$ for every integer $h\ge0$. Terminal masses vanish in the limit after slope removal. In particular $U_\ell^{\mathsf T}U_\ell\to g_\ell^2R_\ell$. Positivity of the Neumann series gives $P^hX\le\delta^{-h}Z$ entrywise, so $|(U_\ell)_{iu}|\le c_\ell Z_{iu}$ for finite graph-independent constants.

Give each site weight $a_i^2$ and record its probability column $p_i=Z_{i:}^{\mathsf T}/a_i$ and all bounded columns $(U_\ell)_{i:}^{\mathsf T}/a_i$. Total weight stays bounded by the derivative Gram at $t-\delta$. Pass to a weak limit on this compact coordinate space. Each recorded column is supported within the support of $p$. The Gram of $p$ is $W'(t-\delta)$ and the Grams of the other columns give $g_\ell^2R_\ell$. If a pair is missing from the proper graph, its derivative vanishes identically, so no support point sees both its endpoints. Conversely if no support point sees two given terminals, the other Gram identities force every residue to vanish there. Thus the proper graph is exactly the union of the cliques on these supports. Under triangle-freeness, each residue splits into positive semidefinite blocks supported on individual pairs or singletons, by integration over the finitely many supports. Group each pair before replacing the off-diagonal of its two-by-two block by minus its absolute value. This preserves positive semidefiniteness and proves test 3.

**Geometry of the pairs.** Each proper edge has a support point seeing both endpoints. For distinct edges choose one point for each. Their supports have a missing pair between them, since their union is not a clique. More precisely choose $u$ in the first support and $v$ in the second with no proper edge $uv$. Small neighborhoods of the selected points have their corresponding coordinates bounded below, and have total weight with positive lower limit. The sum of $(P_-)_{ij}a_i a_j$ between the two neighborhoods tends to zero: it is bounded above by a fixed multiple of $Z_{:u}^{\mathsf T}P_- Z_{:v}$, which tends to $-W''_{uv}(t-\delta)/2=0$ by the differentiated Schur formula. Now (35) at this shifted argument gives simultaneous star embeddability for the chosen profiles by the same sampling proof. Each pair star contains a path between its ends, giving test 1. If a static pair $u,v$ with $A_{uv}<0$ alternates with a dynamic edge $a,b$, we have $W_{uv}(t-\delta)\le A_{uv}<0$ by monotonicity and the limit at infinity. The single-probe argument of §17 then excludes a profile supported exactly on $a,b$. The circular minors for $A$ itself follow by taking $z\to\infty$ in the static minors of $W(z)$ with its diagonal row sums subtracted. This proves test 2.

**Decision consequence.** Use the sufficient constructions of [R1, Appendix S] whenever, on each edge separately, the cross coefficients in increasing rate order either have all prefix sums nonnegative or give a positive constant numerator over the product of their nonzero-coefficient pole factors. The three tests and the basic normalized conditions then decide closure, with finite exact synthesis on acceptance. This also decides all triangle-free inputs where every edge changes cross-coefficient sign at most once after zeros are omitted, in particular all triangle-free two-pole inputs. For this last statement a disk limit must have nonnegative first nonzero cross coefficient and nonnegative sum on each edge. Indeed $C^{\mathsf T}e^{-uK}C$ is entrywise nonnegative for each positive time $u$. Its limiting entries equal those of $\sum_\ell e^{-u\lambda_\ell}R_\ell$ by (6), since $\theta(1+\theta)e^{-u\theta}$ vanishes at both rate endpoints. Sending $u\to\infty$ after rescaling by the first contributing exponential, and separately $u\downarrow0$, gives the two signs. Together they force the prefix sums in the one-change case. Normalization and refinement for the original target follow §§4–5 and 14.

## 22. Arbitrarily many rates when each terminal sees at most one

There is a total disk-closure decision on the following input class, with arbitrary static couplings and any multiplicities. For each terminal $u$, at most one proper coefficient satisfies $(R_\ell)_{uu}>0$. Different terminals may see different rates. Positive semidefiniteness makes this a partition of the active columns into disjoint sets $T_\ell$, and each $R_\ell$ is supported on $T_\ell\times T_\ell$. Static springs can still connect these sets. The normalized connected target is in closure if and only if it has an exact disk with at most
\[
 h+2\binom h2(1+h^2)+s\,n(n+1)/2,\qquad
                     h=n+\binom n3,                                    \tag{44}
\]
vertices. The count includes massless wiring.

Use the positive frequency shift and matrices $P,X$ of §17 and put $g_\ell=(t+\lambda_\ell)^{-1}$ for the original rate $\lambda_\ell$. Let $X_\ell$ be $X$ with all columns outside $T_\ell$ set to zero, and $a_\ell=X_\ell\mathbf1$. The Taylor-coefficient identities in §21 imply
\[
 \|(P-g_\ell I)X_\ell\|_{\rm F}\to0,\quad
 X_\ell^{\mathsf T}X_\ell\to g_\ell^2R_\ell,\quad
 a_\ell^{\mathsf T}a_d,\ a_\ell^{\mathsf T}P a_d\to0\quad(\ell\ne d).
\]
Columns at inactive terminals tend to zero in norm. Nonnegativity shows that the total squared mass-root weight $a_i^2=(X\mathbf1)_i^2$ concentrates on sites dominated by a single group. More precisely, assign a site to a group maximizing $(a_\ell)_i$. On sites assigned elsewhere, $(a_\ell)_i^2\le\sum_{d\ne\ell}(a_\ell)_i(a_d)_i$. On sites assigned to $\ell$, $a_i-(a_\ell)_i$ tends to zero in summed squared norm by the same estimate for the other groups and the inactive-column bound. Thus one may use either the group weights and profiles $(a_\ell)_i^2,(X_\ell)_{i:}^{\mathsf T}/(a_\ell)_i$ or the actual weights and static profiles on its assigned sites when taking weak limits of bounded continuous statistics. For example the weighted squared difference of the profiles tends to zero there, by multiplying through by $a_i$ and using the group bounds.

Within each group (34) and (39) apply with $P,X_\ell,g_\ell$. Between different groups the total coupling weight tends to zero by $a_\ell^{\mathsf T}P a_d\to0$. The weak-probe test with (35) at the static argument of the shifted graph therefore gives simultaneous stars for finite selections from the union of the limiting supports. In the sampling proof one can use the group weights directly since $X$ dominates $X_\ell$ entrywise. Profiles with three or more positive coordinates are again isolated atoms, with at most $\binom n3$ of them in total.

Here are the changes to the construction of §19. Split the group-$\ell$ site measure into the isolated atoms and the remaining singleton and pair profiles. For any one such separated class, the columns $X$ restricted to its assigned sites satisfy (39) with $g_\ell$. Indeed within the group replace the indicator by a Lipschitz cutoff as in §17, then use the summed squared error on the other groups just proved and the uniform bound on $\|P\|$. This permits distinct fixed loads on all the classes in the selective grounding formula. Freeze all singleton and pair classes at load $s_0$ and send $s_0$ to infinity after the trial limit. A class of profile Gram $B=\int pp^{\mathsf T}d\mu_\ell$ contributes $B/g_\ell$ before the static diagonal correction. An isolated atom of mass $m_r$ contributes $z m_r p_rp_r^{\mathsf T}/(1+g_\ell z)$ when its mass is active. The two concentration properties in §19 follow with these constants, including the trials with only one isolated class active. The static row after the ground-state transform is recovered by the same mass-root cancellation.

Contract shrinking neighborhoods about the isolated profiles. For an atom from group $\ell$, the single-class trial now gives $\limsup G'_{rr}\le g_\ell/m_r$ by sending $z\to\infty$ in $z m_r/(1+g_\ell z)$. Distinct isolated supports remain incomparable, so the off-diagonal Green entries tend to zero as in §19. Series leaves bring their limiting diagonals to $g_\ell/m_r$ and §18 realizes the static marked limit. Restoring mass $m_r$ at each mark gives the exact core. Each discarded group-$\ell$ portion has coefficient $B/g_\ell^2$ and its factor stars use rate $1/g_\ell$ in the shifted graph. Their chords have simultaneous embeddings. For a pair-only profile the single-probe static test still forces zero static mutual conductance on any alternating pair. Equation (18) and nonnegativity of every group Gram show that the core also has zero static mutual conductance on those pairs. The polygonal cell construction of §19 restores all the stars. Inverting the shift then gives the normalized target exactly.

There are at most $h$ marks for §18, at most $\binom h2$ static pieces after thinning and at most $1+h^2$ springs per piece by its zero- or one-interior-mark reduction. Each spring introduces at most two vertices beyond the marks. Conic thinning uses at most $n(n+1)/2$ further stars per rate. This proves (44) and makes simple finite exact graph enumeration sufficient. Sections 4–5 and 14 handle the original slope, grounding, and disconnected static limit. Even if all rate groups have nonzero coupling through the same static massless region, the proof uses the actual disk and its Green matrix to impose simultaneous placement.

## 23. What the static reduction leaves open

For an additional necessary test on multirate inputs with diagonal $A$, let $S_0=\sum_\ell R_\ell$ after the slope has been removed. The high-frequency analogue of §15 gives
\[
    t(T_tW)(tz)\ \longrightarrow\
            \operatorname{diag}(S_0\mathbf1)-S_0/(1+z)
                 \qquad(t\to\infty).
\]
To check this, substitute each proper fraction in $T_tW$ and use $A=\operatorname{diag}(A\mathbf1)$. The convergence is uniform on each compact positive band. All the trials on the left belong to closure by physical scaling and (16), so $S_0$ must also admit the simultaneous star factorization (32). Unlike the slow residue, this test sums the coefficients of *all* measured rates.

The random update of §18 is specific to a static marked matrix. Take a single unit spring from a terminal to a hidden unit mass, optionally adding a direct rim spring to another terminal. At positive parameter $z$ the edge leverage for its stiffness update is $\ell(z)=1/(1+z)$. For deletion versus doubling, equation (40) requires deletion probability $(1-\ell(z))/2$ to preserve the expected response. The probabilities at $z=1$ and $z=2$ are $1/4$ and $1/3$. A single deletion-or-doubling choice cannot be unbiased at both samples. Section 19 uses (41) only after its reduction to finitely many static marks.

The unrestricted obligation is still to decide simultaneous disk closure when several rates occur at the same terminal and drive more than one terminal direction. Already for four or more terminals the two-rate argument provides local moment blocks whose arbitrary-wiring assembly need not fit in a disk. For three or more rates, a single group of sites can carry several interacting faster modes. The scalar action of the Green operator on that group's measured columns, used in (39), then need not hold. Neither the necessary profile tests nor the bounded-size results above supply a general positive witness criterion or an uncomputability reduction.
