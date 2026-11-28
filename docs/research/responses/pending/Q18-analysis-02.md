# Q18-request-02 · Finite realization with unrestricted hidden wiring

**Status.** This pending response proves restrictions on possible synthesis procedures and two transformations of the full decision problem. The existence of a negative recognizer on the entire input class remains unresolved here. [Published request](../../open/Q18-request-02.md) · [Round 01 analysis](../incorporated/bundle-ccef628/Q18-analysis.md)

## What a terminal-only decomposition must preserve

Write the proper part of the response of a finite network as
\(-\sum_\lambda R_\lambda/(z+\lambda)\), with each \(R_\lambda\succeq0\).
This holds also with massless interior vertices. Eliminate those vertices first and mass-normalize the remaining Dirichlet matrix \(K\). For the terminal coupling matrix \(B\) the residue in this sign convention is \(B^\mathsf T P_\lambda B\), where \(P_\lambda\) is the orthogonal spectral projection of \(K\).

Suppose subnetworks have disjoint interiors and can meet only at the original terminals. Their responses add after extending each by zero outside its attachment set. Thus at any rate each summand's residue has range contained in the range of the total residue. Indeed a vector annihilated by the sum has zero quadratic form in every positive semidefinite summand, hence belongs to all their kernels. In particular, if the total residue is \(vv^\mathsf T\ne0\), at least one subnetwork carrying that pole attaches to **every** terminal in the support of \(v\). This test permits arbitrary diagonal response contributions at the ports.

For a single interior mass \(m>0\) joined by springs \(c_1,\ldots,c_k>0\) to \(k\) terminals, the response is
\[
 \operatorname{diag}(c)-\frac{cc^\mathsf T/m}{z+\sum_i c_i/m}.
\]
It is already a disk. Every parallel synthesis using only original terminals as interfaces needs a piece with all \(k\) ports. This excludes independent pair pieces even after allowing one-port corrections and independent diagonal leakage in the pairs. For a floating pair whose entire response is a scalar multiple of the two-terminal Laplacian, the constant drive gives an even quicker test. At any positive frequency the minimized energy is zero, so all spring differences vanish, every displacement is one, and every mass vanishes. The scalar is consequently constant. This last argument also appears in [round 01, §1](../incorporated/bundle-ccef628/Q18-analysis.md#1-energy-positivity-and-an-observable-total-mass).

## Changing the frequency origin preserves the exact disk decision

Let \(W\) pass the spectral and static checks of the request, including \(W(0)\mathbf1=0\). Let \(\lambda_*\) denote its smallest measured rate, or \(+\infty\) when there is no proper part. For any rational \(a>-\lambda_*\), define
\[
  (T_a W)(z)=W(z+a)-\operatorname{diag}(W(a)\mathbf1).
\]
Then \(T_a W\) has a disk witness if and only if \(W\) does. The construction in both directions keeps the graph, terminal order and sites with positive mass. In particular, all the static and dynamic necessary tests for disks may be applied after **any** such shift, including negative ones.

**Why the measured interval suffices.** For any physical witness eliminate the massless interior sites at fixed terminal and positive-site values. Each connected block of the remaining positive-site Dirichlet matrix has a nonzero nonnegative coupling to some terminal. Otherwise that block would be disconnected from all terminals in the reduced spring graph. The lowest eigenvector of each mass-normalized block can be chosen strictly positive by applying Perron–Frobenius to a sufficiently large scalar multiple of the identity minus that block. The coupling therefore sees its lowest eigenvalue. Positive semidefiniteness prevents cancellation of that residue by other blocks. This proves that the lowest physical finite Dirichlet rate equals the lowest measured one, including in the presence of faster invisible modes. Absence of measured rates forces absence of positive interior masses.

**Construction.** Write \(Q=L+aM\). Its interior block is positive definite. Indeed the massless principal block is a grounded spring matrix and its Schur complement is congruent to the mass-normalized Dirichlet stiffness plus \(aI\). This works when either block is empty. With \(h_T=\mathbf1\), solve \((Qh)_I=0\). The grounded interior block is a positive definite matrix with nonpositive off-diagonals. Its inverse is nonnegative and strictly positive within each connected block, by the same shifted-matrix series as in round 01, Appendix E. Every interior component has a spring to some terminal, so \(h>0\). Put \(H=\operatorname{diag}(h)\). Give spring \(ij\) stiffness \(h_i h_j k_{ij}\) and vertex \(i\) mass \(h_i^2 m_i\). The new Laplacian is
\[
  L'=HQH-\operatorname{diag}(H Qh).
\]
Its off-diagonals have exactly the stated weights and its row sums vanish. The correction vanishes on the interior, and its terminal entries are \(W(a)\mathbf1\). Taking the terminal Schur complement of \(L'+zHMH\) gives \(T_aW\), since \(H_T=I\). Equality is a rational identity even for the newly accessible negative evaluation points of the original response.

Conversely, the measured rates of \(T_aW\) are the original rates plus \(a\), with the same residues. The reverse shift \(-a\) therefore lies in the permitted interval for every possible witness of the transformed input. Direct substitution gives \(T_{-a}T_a W=W\) using \(W(0)\mathbf1=0\). In the affine case the transformation fixes the input, since its constant part has zero row sums and the slope is diagonal.

**A finite test over an interval.** For every real \(a>-\lambda_*\), the construction at zero frequency realizes \(W(a)-\operatorname{diag}(W(a)\mathbf1)\) by a static disk on exactly the original spring graph. For any two disjoint boundary lists forming a circular pair, its signed minor is strictly positive if the pair has a vertex-disjoint linkage in that graph, and zero otherwise. The diagonal correction does not affect the minor. Consequently each signed circular minor of \(W(a)\) is identically zero or strictly positive on this **whole** interval. A real-algebraic zero or wrong sign in the interval for a nonzero minor is a finite certificate. Checking all these finitely many univariate rational functions needs only real root isolation. The static linkage theorem supplies the claimed sign and strictness. [Curtis, Ingerman and Morrow, *Circular planar graphs and resistor networks*](https://sites.math.washington.edu/~curtis/cim.pdf)

The crossed-pair example in [round 01, Appendix K](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-k-dynamic-circular-minors-and-a-four-terminal-obstruction) also gives a single negative-frequency certificate. Double its two masses to put the measured rate at 1. Label the four ports cyclically. Use unit rim springs and two interior masses of size 2. Join the first mass by unit springs to ports 1 and 3 and the second to ports 2 and 4. This gives a scalar realization with crossing connections. After elimination, the mutual conductance on each rim pair is 1, on each opposite pair it is \(d(z)=1/[2(1+z)]\), and the row sums are \(z/(1+z)\). At any **fixed** \(z>0\) a disk gives exactly that matrix. Use a massless central vertex with four spokes of stiffness \(4d(z)\), rim springs of stiffness \(1-d(z)\), and mass \(1/(1+z)\) at every terminal. The four spokes supply mutual conductance \(d(z)\) on every pair. However, the circular minor with rows \((1,2)\) and columns \((4,3)\) is \(1-d(z)^2\). At \(z=-3/4\), above the first pole \(-1\), it equals \(-3\). This excludes every disk common to all samples. The positive-frequency checks alone see this minor strictly positive everywhere they test.

## Capping every physical rate by a prescribed change of input

Fix rational \(\tau>0\) and set \(V(z)=W(z/(1+\tau z))\). Exact disk synthesis for \(W\) is equivalent to synthesis for \(V\) in the following witness class. All positive masses are interior leaves, and each such leaf of mass \(m\) is joined to its massless parent by a spring of stiffness \(m/\tau\). The graph otherwise consists of unrestricted massless wiring. For the forward implication, move each mass, including a terminal mass, onto a new leaf in a free sector at its original vertex. Eliminating this leaf adds the scalar diagonal term
\[
  \frac{(m/\tau) mz}{m/\tau+mz}=m\frac{z}{1+\tau z}
\]
at its parent. For the converse, contract those leaves into their parents and sum their masses there. This preserves the disk. The response of the contracted graph agrees with \(W\) on \((0,1/\tau)\) by the forward identity, hence as a rational function.

Every graph in the specified class has all finite physical Dirichlet rates at most \(1/\tau\). Before eliminating massless vertices its spring block on the positive leaves is exactly \(M_+/\tau\). Static elimination subtracts a positive semidefinite matrix. There is also an input bound on the trace of the static Laplacian \(S\) on the terminals and positive leaves after massless elimination. Its terminal block is \(V(\infty)=W(1/\tau)\) by the limit of the positive-mass Schur formula. Each leaf diagonal is at most \(m/\tau\), and the uniform static drive gives total mass \(\mathbf1^\mathsf T W'(0)\mathbf1\), unchanged by the construction. Hence
\[
 \operatorname{tr}S\le\operatorname{tr}W(1/\tau)+\tau^{-1}\mathbf1^\mathsf TW'(0)\mathbf1.
\]
These bounds hold independently of the original physical rates. Neither controls the number of leaves or the number of contacts of one massless region.

**Why the leaf condition matters.** Take \(\tau=1/4\) and let \(V\) be the response of the unit-spring path between two massless terminals through three unit interior masses. Its clamped matrix is tridiagonal with diagonal 2 and off-diagonal \(-1\), so its largest rate is \(2+\sqrt2<4\). Set \(W(z)=V(z/(1-z/4))\), with the removable value at 4 filled in. The poles of \(W\) occur at \(-\lambda/(1-\lambda/4)<0\), so this is a rational input regular on the specified positive axis. For this path, \(-V_{12}(s)=1/\det(sI+K)\), hence \(W_{12}(4)=0\). In every connected scalar two-port network the off-diagonal response is strictly negative at each positive argument. A simple path between the ports is either a direct spring or traverses an interior component adjacent to both. In the latter case the positive inverse of that component's Dirichlet block contributes strictly to the mutual conductance. Thus \(W\) is impossible even though its transform has a disk with every physical rate below the prescribed ceiling.

## A pole bound on the treewidth of the incidence graph

In a given witness, contract each connected component of massless interior vertices to a single vertex, for this **topological calculation only**. Retain the positive interior vertices and terminals. Add one vertex outside the disk adjacent to all terminals. For \(s\) measured poles the resulting planar graph has radius at most \(2s+2\) and hence treewidth at most \(3(2s+2)\). In particular an all-positive interior has input-bounded physical treewidth.

To prove the radius bound, eliminate the massless interior sites electrically, and put \(b=B\mathbf1\ge0\) in mass-normalized coordinates. Every component of the positive-site graph contains a site in the support of \(b\). For a site at graph distance \(d\) from this support, \((K^j b)_i=0\) for \(j<d\) and \((K^d b)_i\ne0\). Indeed the terms at that first order are shortest paths and all have sign \((-1)^d\). The polynomial \(\prod_{j=1}^s(K-\lambda_j I)\) annihilates \(b\) by the spectral projection formula. All its powers applied to \(b\) are therefore spanned by the first \(s\), and \(d<s\). Every reduced spring on such a path, and the final coupling to a port, comes from a direct edge or a path through a single massless component. Each lifts to at most two edges in the topological contraction. A positive site is thus within \(2s+1\) of the exterior vertex. A contracted region touches a terminal or a positive site. If \(s=0\) there are only terminals and contracted regions. This proves the radius bound in all cases. The final inference is the planar radius–treewidth inequality. [Dvořák and Sereni, *On fractional fragility rates of graph classes*, planar radius bound](https://arxiv.org/abs/1907.12634)

The bound controls interfaces only in the contracted graph. One contracted region can have arbitrarily many contacts whose currents are coupled by its static response. Replacing it by a single electrical node would identify displacements and can change the response. Even in the all-positive case the bound allows a decomposition of unbounded length.

## A fixed rational input defeats compression by preserving displacement profiles

There is a single realizable rational two-port response with the following property. For every sufficiently large integer \(N\), it has a disk with \(N\) positive sites such that **every** realization using only positive-site displacement rows from this disk must use all \(N\) distinct rows and have at least \(N\) distinct physical Dirichlet rates. This allows arbitrary new edges, positive weights, repeated rows and massless wiring, even with crossings. The input itself has just five measured rates and a fixed finite witness. The quantifier over allowed rows is essential.

**The family.** On the path \(i=1,\ldots,N\) put \(w_i=i(N-i)/2\) on edge \((i,i+1)\), with \(w_0=w_N=0\). Write \(L_N\) for its Laplacian. On sampled polynomials of degree \(d<N\), it preserves degree and has leading multiplier \(d(d+1)/2\). In fact,
\[
 (L_N f)(i)=w_{i-1}(f(i)-f(i-1))+w_i(f(i)-f(i+1)).
\]
For \(f(i)=i^d\) the linear difference term contributes \(d\) to the leading coefficient because \(w_{i-1}-w_i=i-(N+1)/2\). The quadratic difference term contributes \(\binom d2\) because \(w_{i-1}+w_i\) has leading term \(-i^2\). Higher differences have lower degree. Self-adjointness now makes the orthonormal polynomial \(p_{d,N}\) of degree \(d\) an eigenfunction for that multiplier. Use the uniform probability measure on the sites and positive leading coefficients, so \(p_{0,N}=1\).

For \(1\le d\le4\) the values of \(p_{d,N}\) are bounded by a common constant independent of \(N\ge5\). Indeed use coordinate \(x=(i-1)/(N-1)\). The moment matrices through degree four tend to the invertible moment matrix for uniform measure on \([0,1]\). Gram–Schmidt with positive leading coefficient is continuous there. The polynomial coefficients therefore stay bounded, hence so do their values for \(0\le x\le1\). Fix a single positive rational \(\delta\) small enough that \(\delta\sum_{d=1}^4 |p_{d,N}(i)|<1/2\) for all these sites. Only this uniform strict inequality is needed.

Give each site mass \(1/N\), each path spring stiffness \(w_i/N\), and the two terminal springs at site \(i\) stiffnesses
\[
  k_{i,\pm}=\frac1N\left(\frac12\ \pm\ \delta\sum_{d=1}^4p_{d,N}(i)\right).
\]
A fan on each side of the path gives a disk with both terminals on the exterior face. Both terminals are massless. The mass-normalized Dirichlet matrix is \(I+L_N\). Orthogonality gives the same terminal response for every \(N\),
\[
  W(z)=\tfrac12 I_2-\frac{\mathbf1\mathbf1^\mathsf T}{4(z+1)}
     -\delta^2\sum_{d=1}^4\frac{vv^\mathsf T}{z+\lambda_d},
  \qquad v=(1,-1)^\mathsf T,\quad \lambda_d=1+d(d+1)/2 .
\]
In particular \(W\) is rational over the rationals even though the site coefficients may be algebraic. The uniform drive at site \(i\) is \(1/(z+1)\) and the difference drive is \(2\delta\sum_{d=1}^4 p_{d,N}(i)/(z+\lambda_d)\). These two functions specify its row. The linear polynomial at the first difference pole distinguishes all the labels.

**Why unrestricted rewiring cannot thin these rows.** Take any proposed realization using only these rows at its positive interior sites. Eliminate its massless interior sites. At a positive site of mass \(m\) and label \(i\), the uniform equation forces total spring coupling to the two terminals to equal \(m\). Indeed all interior rows under the uniform drive are identical, so the interior springs carry zero current for that drive. Write \(q_j\) for the total reduced spring stiffness from this site to sites of label \(j\), divided by \(m\). Taking the residues in the difference-drive force equation gives
\[
  \sum_j q_j\bigl(p_{d,N}(i)-p_{d,N}(j)\bigr)
    =(\lambda_d-1)p_{d,N}(i)\qquad(1\le d\le4).
\]
Thus the site generator agrees at \(i\) with \(L_N\) on all polynomials of degree at most four, constants included. Test the polynomial \(f_i(x)=(x-i)^4-(x-i)^2\) in the **integer** site coordinate. It vanishes at \(i-1,i,i+1\), is strictly positive at every other integer, and \((L_N f_i)(i)=0\). Nonnegativity of each \(q_j\) forces \(q_j=0\) when \(|j-i|\ge2\). The linear and quadratic centered polynomials then determine the remaining two rates individually, giving \(q_{i-1}=w_{i-1}\) and \(q_{i+1}=w_i\) whenever the indicated labels exist. Rates to copies of the same label have no effect.

Some positive site must exist because \(W\) has poles. Starting from any occupied label, the strictly positive required rates to adjacent labels force all labels \(1,\ldots,N\) to occur. Moreover the Dirichlet operator in displacement coordinates acts on functions constant on copies of a label exactly as \(I+L_N\). This embeds an \(N\)-dimensional invariant subspace with the \(N\) distinct eigenvalues \(1+d(d+1)/2\), \(0\le d<N\). Mass normalization is a similarity, so these are actual physical rates. This proves the claim. In particular the prior [bounded-rate theorem](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-bs-bounded-synthesis-from-the-number-of-distinct-physical-rates) cannot be made input-bounded by permitting arbitrary rewiring on the profiles of any supplied realization. A synthesis procedure can still choose different profiles, as the member at \(N=5\) does.

## The two controls

For the five-terminal input let \(G=I+3C/5+J/10\) in the notation of the request. Differentiating the Schur complement at zero gives \(W'(0)=H_0^\mathsf T M H_0\), where \(H_0\) is the static harmonic extension including the terminal identity rows. The maximum principle makes \(H_0\) entrywise nonnegative. For \(x\ge0\) define the quadratic form
\[
  x^\mathsf T (J-2C)x=(\textstyle\sum_i x_i)^2-4\sum_{ij\,\mathrm{cycle\ edge}}x_ix_j.
\]
It is nonnegative. Normalize the sum to one and maximize the edge sum. If two nonadjacent vertices have positive weight, move their combined weight to whichever has the larger neighbor sum. This preserves or increases the objective and decreases the support. A support clique has at most two members, so the maximum is at most \(1/4\). Consequently \(\langle J-2C,W'(0)\rangle\ge0\) for every physical disk. For this target \(W'(0)=G\), and the inner product is \(5-6+1/2=-1/2\). This is a finite rejection certificate.

For the two-terminal positive control I recomputed the rational Schur complement from the five masses and eight springs in [round 01, AH.1](../incorporated/bundle-ccef628/Q18-analysis.md#ah1-a-planar-pair-that-forces-an-invisible-faster-rate). The result has constant part \((257/4)I\), zero slope and precisely the three specified residues. Its physical rate 11 has zero residue. The frequency-origin equivalence uses positivity only at the *lowest* physical rate, and the capped-rate construction changes the input. Neither imposes an upper physical rate on this original disk.

**Exact cross-checks.** Symbolic Schur complements of that five-mass control also give the claimed transformed responses at origins \(a=-1/2\) and \(a=3\). In the capped-rate counterexample the inverse-substituted mutual conductance simplifies to \(-(z-4)^3/[4(z+4)(z^2+24z+16)]\). On the polynomial path family at orders 5, 7 and 13, exact Gram–Schmidt and the physical stiffness matrix give the five displayed residues for \(\delta=1/256\), and the centered quartic has zero generator value at each tested site.

## Remaining obligation

The two transformations are valid for every input passing the stated checks. Neither bounds the number of positive leaves or their massless interconnections. The profile example quantifies over every rewiring with specified displacement profiles. The decision question permits an entirely different set of profiles. A complete negative procedure must still handle arbitrary profiles and simultaneous exact disk realization, or a reduction must establish that such a procedure cannot exist.

## Response relayed by the owner

Received in the Q18-request-02 chat on 2026-11-28. The owner supplied the following text. Its assessment of the general endpoint agrees with the scope of the proofs above.

```text
\*\*I have not resolved the attachment.\*\* I did not obtain a complete negative recognizer, a computable witness-size bound, or a proof that no such recognizer exists.\
\
The remaining obstacle is exact finite realization with arbitrary hidden topology. After eliminating massless vertices, even the version allowing crossings requires an integer \\(N\\) and matrices satisfying\
\\[\
U^{\\mathsf T}U=I,\\qquad\
KU=U\\Lambda,\\qquad\
UC\\ge0,\
\\]\
where \\(K\\in\\mathbb R^{N\\times N}\\) is symmetric positive definite with nonpositive off-diagonal entries, and \\(\\Lambda,C\\) comes from the prescribed proper response. Fixed-\\(N\\) feasibility is algebraic. The unresolved step is controlling the unrestricted existential quantifier over \\(N\\), while also retaining a disk realization. [Referenced analysis, Appendix E]\(https\://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ccef628cd7ffc765e91372f846de16c9f3a73dbb/docs/research/responses/pending/Q18-analysis.md#appendix-e-compact-normalization-and-an-exact-finite-support-criterion\)\
\
The approaches checked here did not close that gap:\
\
\- \*\*Moment compression:\*\* preserving the finite Gram matrix does not preserve the symmetric force-balance equation at every retained vertex.\
\- \*\*Compactness:\*\* the all-degree equilibrium tests characterize the unrestricted scalar sample closure. Their completeness does not establish finite attainment or enforce the disk topology. [Appendix AY]\(https\://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ccef628cd7ffc765e91372f846de16c9f3a73dbb/docs/research/responses/pending/Q18-analysis.md#appendix-ay-a-finite-rejection-certificate-outside-the-scalar-sample-closure-with-no-size-budget\)\
\- \*\*Spectral and planar compression:\*\* the available bounds require additional hypotheses, such as a bound on distinct physical rates. I did not derive those hypotheses from \\(W\\). [Appendix BS]\(https\://github.com/AHartNtkn/DiagramaticMaximaliism/blob/ccef628cd7ffc765e91372f846de16c9f3a73dbb/docs/research/responses/pending/Q18-analysis.md#appendix-bs-bounded-synthesis-from-the-number-of-distinct-physical-rates\)\
\
I also checked a further proposed shortcut: reducing a static network over \\(\\mathbb R(z)\\) and realizing its rational edge weights separately. It fails because an allowed connected two-terminal network with response\
\\[\
y(z)\\begin{pmatrix}1&-1\\\\-1&1\\end{pmatrix}\
\\]\
must be massless. Equal terminal displacements give zero boundary energy; nonnegativity of every spring and mass energy term forces every displacement to equal that terminal value and every mass to vanish. Therefore \\(y\\) must be constant. The nonconstant pair weights produced by eliminating a massive star cannot be realized independently in this way.\
\
These are limitations of the examined arguments, \*\*not a proof of undecidability\*\*. I have no justified complete resolution to provide, and I am not claiming that the problem has been established as open in the literature.
```
