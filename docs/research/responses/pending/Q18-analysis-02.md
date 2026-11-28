# Q18-request-02 · Finite realization with unrestricted hidden wiring

**Status.** This pending response proves a measured gap above the first physical rate for disks with three terminals in a rank-one first residue. It also gives finite disk rejection tests, two transformations of the full decision problem, and a rational counterexample to finite attainment in the unrestricted scalar sample closure. The existence of a negative recognizer on the entire input class remains unresolved here. [Published request](../../open/Q18-request-02.md) · [Round 01 analysis](../incorporated/bundle-ccef628/Q18-analysis.md)

## What a terminal-only decomposition must preserve

Write the proper part of the response of a finite network as
$-\sum_\lambda R_\lambda/(z+\lambda)$, with each $R_\lambda\succeq0$.
This holds also with massless interior vertices. Eliminate those vertices first and mass-normalize the remaining Dirichlet matrix $K$. For the terminal coupling matrix $B$ the residue in this sign convention is $B^\mathsf T P_\lambda B$, where $P_\lambda$ is the orthogonal spectral projection of $K$.

Suppose subnetworks have disjoint interiors and can meet only at the original terminals. Their responses add after extending each by zero outside its attachment set. Thus at any rate each summand's residue has range contained in the range of the total residue. Indeed a vector annihilated by the sum has zero quadratic form in every positive semidefinite summand, hence belongs to all their kernels. In particular, if the total residue is $vv^\mathsf T\ne0$, at least one subnetwork carrying that pole attaches to **every** terminal in the support of $v$. This test permits arbitrary diagonal response contributions at the ports.

For a single interior mass $m>0$ joined by springs $c_1,\ldots,c_k>0$ to $k$ terminals, the response is
$$
 \operatorname{diag}(c)-\frac{cc^\mathsf T/m}{z+\sum_i c_i/m}.
$$
It is already a disk. Every parallel synthesis using only original terminals as interfaces needs a piece with all $k$ ports. This excludes independent pair pieces even after allowing one-port corrections and independent diagonal leakage in the pairs. For a floating pair whose entire response is a scalar multiple of the two-terminal Laplacian, the constant drive gives an even quicker test. At any positive frequency the minimized energy is zero, so all spring differences vanish, every displacement is one, and every mass vanishes. The scalar is consequently constant. This last argument also appears in [round 01, §1](../incorporated/bundle-ccef628/Q18-analysis.md#1-energy-positivity-and-an-observable-total-mass).

## Changing the frequency origin preserves the exact disk decision

Let $W$ pass the spectral and static checks of the request, including $W(0)\mathbf1=0$. Let $\lambda_*$ denote its smallest measured rate, or $+\infty$ when there is no proper part. For any rational $a>-\lambda_*$, define
$$
  (T_a W)(z)=W(z+a)-\operatorname{diag}(W(a)\mathbf1).
$$
Then $T_a W$ has a disk witness if and only if $W$ does. The construction in both directions keeps the graph, terminal order and sites with positive mass. In particular, all the static and dynamic necessary tests for disks may be applied after **any** such shift, including negative ones.

**Why the measured interval suffices.** For any physical witness eliminate the massless interior sites at fixed terminal and positive-site values. Each connected block of the remaining positive-site Dirichlet matrix has a nonzero nonnegative coupling to some terminal. Otherwise that block would be disconnected from all terminals in the reduced spring graph. The lowest eigenvector of each mass-normalized block can be chosen strictly positive by applying Perron–Frobenius to a sufficiently large scalar multiple of the identity minus that block. The coupling therefore sees its lowest eigenvalue. Positive semidefiniteness prevents cancellation of that residue by other blocks. This proves that the lowest physical finite Dirichlet rate equals the lowest measured one, including in the presence of faster invisible modes. Absence of measured rates forces absence of positive interior masses.

**Construction.** Write $Q=L+aM$. Its interior block is positive definite. Indeed the massless principal block is a grounded spring matrix and its Schur complement is congruent to the mass-normalized Dirichlet stiffness plus $aI$. This works when either block is empty. With $h_T=\mathbf1$, solve $(Qh)_I=0$. The grounded interior block is a positive definite matrix with nonpositive off-diagonals. Its inverse is nonnegative and strictly positive within each connected block, by the same shifted-matrix series as in round 01, Appendix E. Every interior component has a spring to some terminal, so $h>0$. Put $H=\operatorname{diag}(h)$. Give spring $ij$ stiffness $h_i h_j k_{ij}$ and vertex $i$ mass $h_i^2 m_i$. The new Laplacian is
$$
  L'=HQH-\operatorname{diag}(H Qh).
$$
Its off-diagonals have exactly the stated weights and its row sums vanish. The correction vanishes on the interior, and its terminal entries are $W(a)\mathbf1$. Taking the terminal Schur complement of $L'+zHMH$ gives $T_aW$, since $H_T=I$. Equality is a rational identity even for the newly accessible negative evaluation points of the original response.

Conversely, the measured rates of $T_aW$ are the original rates plus $a$, with the same residues. The reverse shift $-a$ therefore lies in the permitted interval for every possible witness of the transformed input. Direct substitution gives $T_{-a}T_a W=W$ using $W(0)\mathbf1=0$. In the affine case the transformation fixes the input, since its constant part has zero row sums and the slope is diagonal.

**A finite test over an interval.** For every real $a>-\lambda_*$, the construction at zero frequency realizes $W(a)-\operatorname{diag}(W(a)\mathbf1)$ by a static disk on exactly the original spring graph. For any two disjoint boundary lists forming a circular pair, its signed minor is strictly positive if the pair has a vertex-disjoint linkage in that graph, and zero otherwise. The diagonal correction does not affect the minor. Consequently each signed circular minor of $W(a)$ is identically zero or strictly positive on this **whole** interval. A real-algebraic zero or wrong sign in the interval for a nonzero minor is a finite certificate. Checking all these finitely many univariate rational functions needs only real root isolation. The static linkage theorem supplies the claimed sign and strictness. [Curtis, Ingerman and Morrow, *Circular planar graphs and resistor networks*](https://sites.math.washington.edu/~curtis/cim.pdf)

The crossed-pair example in [round 01, Appendix K](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-k-dynamic-circular-minors-and-a-four-terminal-obstruction) also gives a single negative-frequency certificate. Double its two masses to put the measured rate at 1. Label the four ports cyclically. Use unit rim springs and two interior masses of size 2. Join the first mass by unit springs to ports 1 and 3 and the second to ports 2 and 4. This gives a scalar realization with crossing connections. After elimination, the mutual conductance on each rim pair is 1, on each opposite pair it is $d(z)=1/[2(1+z)]$, and the row sums are $z/(1+z)$. At any **fixed** $z>0$ a disk gives exactly that matrix. Use a massless central vertex with four spokes of stiffness $4d(z)$, rim springs of stiffness $1-d(z)$, and mass $1/(1+z)$ at every terminal. The four spokes supply mutual conductance $d(z)$ on every pair. However, the circular minor with rows $(1,2)$ and columns $(4,3)$ is $1-d(z)^2$. At $z=-3/4$, above the first pole $-1$, it equals $-3$. This excludes every disk common to all samples. The positive-frequency checks alone see this minor strictly positive everywhere they test.

## Capping every physical rate by a prescribed change of input

Fix rational $\tau>0$ and set $V(z)=W(z/(1+\tau z))$. Exact disk synthesis for $W$ is equivalent to synthesis for $V$ in the following witness class. All positive masses are interior leaves, and each such leaf of mass $m$ is joined to its massless parent by a spring of stiffness $m/\tau$. The graph otherwise consists of unrestricted massless wiring. For the forward implication, move each mass, including a terminal mass, onto a new leaf in a free sector at its original vertex. Eliminating this leaf adds the scalar diagonal term
$$
  \frac{(m/\tau) mz}{m/\tau+mz}=m\frac{z}{1+\tau z}
$$
at its parent. For the converse, contract those leaves into their parents and sum their masses there. This preserves the disk. The response of the contracted graph agrees with $W$ on $(0,1/\tau)$ by the forward identity, hence as a rational function.

Every graph in the specified class has all finite physical Dirichlet rates at most $1/\tau$. Before eliminating massless vertices its spring block on the positive leaves is exactly $M_+/\tau$. Static elimination subtracts a positive semidefinite matrix. There is also an input bound on the trace of the static Laplacian $S$ on the terminals and positive leaves after massless elimination. Its terminal block is $V(\infty)=W(1/\tau)$ by the limit of the positive-mass Schur formula. Each leaf diagonal is at most $m/\tau$, and the uniform static drive gives total mass $\mathbf1^\mathsf T W'(0)\mathbf1$, unchanged by the construction. Hence
$$
 \operatorname{tr}S\le\operatorname{tr}W(1/\tau)+\tau^{-1}\mathbf1^\mathsf TW'(0)\mathbf1.
$$
These bounds hold independently of the original physical rates. Neither controls the number of leaves or the number of contacts of one massless region.

**Why the leaf condition matters.** Take $\tau=1/4$ and let $V$ be the response of the unit-spring path between two massless terminals through three unit interior masses. Its clamped matrix is tridiagonal with diagonal 2 and off-diagonal $-1$, so its largest rate is $2+\sqrt2<4$. Set $W(z)=V(z/(1-z/4))$, with the removable value at 4 filled in. The poles of $W$ occur at $-\lambda/(1-\lambda/4)<0$, so this is a rational input regular on the specified positive axis. For this path, $-V_{12}(s)=1/\det(sI+K)$, hence $W_{12}(4)=0$. In every connected scalar two-port network the off-diagonal response is strictly negative at each positive argument. A simple path between the ports is either a direct spring or traverses an interior component adjacent to both. In the latter case the positive inverse of that component's Dirichlet block contributes strictly to the mutual conductance. Thus $W$ is impossible even though its transform has a disk with every physical rate below the prescribed ceiling.

## A pole bound on the treewidth of the incidence graph

In a given witness, contract each connected component of massless interior vertices to a single vertex, for this **topological calculation only**. Retain the positive interior vertices and terminals. Add one vertex outside the disk adjacent to all terminals. For $s$ measured poles the resulting planar graph has radius at most $2s+2$ and hence treewidth at most $3(2s+2)$. In particular an all-positive interior has input-bounded physical treewidth.

To prove the radius bound, eliminate the massless interior sites electrically, and put $b=B\mathbf1\ge0$ in mass-normalized coordinates. Every component of the positive-site graph contains a site in the support of $b$. For a site at graph distance $d$ from this support, $(K^j b)_i=0$ for $j<d$ and $(K^d b)_i\ne0$. Indeed the terms at that first order are shortest paths and all have sign $(-1)^d$. The polynomial $\prod_{j=1}^s(K-\lambda_j I)$ annihilates $b$ by the spectral projection formula. All its powers applied to $b$ are therefore spanned by the first $s$, and $d<s$. Every reduced spring on such a path, and the final coupling to a port, comes from a direct edge or a path through a single massless component. Each lifts to at most two edges in the topological contraction. A positive site is thus within $2s+1$ of the exterior vertex. A contracted region touches a terminal or a positive site. If $s=0$ there are only terminals and contracted regions. This proves the radius bound in all cases. The final inference is the planar radius–treewidth inequality. [Dvořák and Sereni, *On fractional fragility rates of graph classes*, planar radius bound](https://arxiv.org/abs/1907.12634)

The bound controls interfaces only in the contracted graph. One contracted region can have arbitrarily many contacts whose currents are coupled by its static response. Replacing it by a single electrical node would identify displacements and can change the response. Even in the all-positive case the bound allows a decomposition of unbounded length.

## A fixed rational input defeats compression by preserving displacement profiles

There is a single realizable rational two-port response with the following property. For every sufficiently large integer $N$, it has a disk with $N$ positive sites such that **every** realization using only positive-site displacement rows from this disk must use all $N$ distinct rows and have at least $N$ distinct physical Dirichlet rates. This allows arbitrary new edges, positive weights, repeated rows and massless wiring, even with crossings. The input itself has just five measured rates and a fixed finite witness. The quantifier over allowed rows is essential.

**The family.** On the path $i=1,\ldots,N$ put $w_i=i(N-i)/2$ on edge $(i,i+1)$, with $w_0=w_N=0$. Write $L_N$ for its Laplacian. On sampled polynomials of degree $d<N$, it preserves degree and has leading multiplier $d(d+1)/2$. In fact,
$$
 (L_N f)(i)=w_{i-1}(f(i)-f(i-1))+w_i(f(i)-f(i+1)).
$$
For $f(i)=i^d$ the linear difference term contributes $d$ to the leading coefficient because $w_{i-1}-w_i=i-(N+1)/2$. The quadratic difference term contributes $\binom d2$ because $w_{i-1}+w_i$ has leading term $-i^2$. Higher differences have lower degree. Self-adjointness now makes the orthonormal polynomial $p_{d,N}$ of degree $d$ an eigenfunction for that multiplier. Use the uniform probability measure on the sites and positive leading coefficients, so $p_{0,N}=1$.

For $1\le d\le4$ the values of $p_{d,N}$ are bounded by a common constant independent of $N\ge5$. Indeed use coordinate $x=(i-1)/(N-1)$. The moment matrices through degree four tend to the invertible moment matrix for uniform measure on $[0,1]$. Gram–Schmidt with positive leading coefficient is continuous there. The polynomial coefficients therefore stay bounded, hence so do their values for $0\le x\le1$. Fix a single positive rational $\delta$ small enough that $\delta\sum_{d=1}^4 |p_{d,N}(i)|<1/2$ for all these sites. Only this uniform strict inequality is needed.

Give each site mass $1/N$, each path spring stiffness $w_i/N$, and the two terminal springs at site $i$ stiffnesses
$$
  k_{i,\pm}=\frac1N\left(\frac12\ \pm\ \delta\sum_{d=1}^4p_{d,N}(i)\right).
$$
A fan on each side of the path gives a disk with both terminals on the exterior face. Both terminals are massless. The mass-normalized Dirichlet matrix is $I+L_N$. Orthogonality gives the same terminal response for every $N$,
$$
  W(z)=\tfrac12 I_2-\frac{\mathbf1\mathbf1^\mathsf T}{4(z+1)}
     -\delta^2\sum_{d=1}^4\frac{vv^\mathsf T}{z+\lambda_d},
  \qquad v=(1,-1)^\mathsf T,\quad \lambda_d=1+d(d+1)/2 .
$$
In particular $W$ is rational over the rationals even though the site coefficients may be algebraic. The uniform drive at site $i$ is $1/(z+1)$ and the difference drive is $2\delta\sum_{d=1}^4 p_{d,N}(i)/(z+\lambda_d)$. These two functions specify its row. The linear polynomial at the first difference pole distinguishes all the labels.

**Why unrestricted rewiring cannot thin these rows.** Take any proposed realization using only these rows at its positive interior sites. Eliminate its massless interior sites. At a positive site of mass $m$ and label $i$, the uniform equation forces total spring coupling to the two terminals to equal $m$. Indeed all interior rows under the uniform drive are identical, so the interior springs carry zero current for that drive. Write $q_j$ for the total reduced spring stiffness from this site to sites of label $j$, divided by $m$. Taking the residues in the difference-drive force equation gives
$$
  \sum_j q_j\bigl(p_{d,N}(i)-p_{d,N}(j)\bigr)
    =(\lambda_d-1)p_{d,N}(i)\qquad(1\le d\le4).
$$
Thus the site generator agrees at $i$ with $L_N$ on all polynomials of degree at most four, constants included. Test the polynomial $f_i(x)=(x-i)^4-(x-i)^2$ in the **integer** site coordinate. It vanishes at $i-1,i,i+1$, is strictly positive at every other integer, and $(L_N f_i)(i)=0$. Nonnegativity of each $q_j$ forces $q_j=0$ when $|j-i|\ge2$. The linear and quadratic centered polynomials then determine the remaining two rates individually, giving $q_{i-1}=w_{i-1}$ and $q_{i+1}=w_i$ whenever the indicated labels exist. Rates to copies of the same label have no effect.

Some positive site must exist because $W$ has poles. Starting from any occupied label, the strictly positive required rates to adjacent labels force all labels $1,\ldots,N$ to occur. Moreover the Dirichlet operator in displacement coordinates acts on functions constant on copies of a label exactly as $I+L_N$. This embeds an $N$-dimensional invariant subspace with the $N$ distinct eigenvalues $1+d(d+1)/2$, $0\le d<N$. Mass normalization is a similarity, so these are actual physical rates. This proves the claim. In particular the prior [bounded-rate theorem](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-bs-bounded-synthesis-from-the-number-of-distinct-physical-rates) cannot be made input-bounded by permitting arbitrary rewiring on the profiles of any supplied realization. A synthesis procedure can still choose different profiles, as the member at $N=5$ does.

## A disk rejection certificate from two hidden sites and three ports

Eliminate the massless interior sites, retaining the terminals and all positive interior sites. Say a site *sees* a terminal if their resulting spring stiffness is positive. If two distinct positive sites see the same three distinct terminals in a disk, **some connected component of the massless interior touches both sites**. In particular the reduced spring stiffness between the two sites is strictly positive. This holds for arbitrary terminal-to-terminal springs and even if there was already a direct spring between the sites.

Indeed, two marks have positive reduced mutual stiffness precisely when there was a direct spring or a path through the interior of one massless component. This follows by strict positivity of the component's inverse Dirichlet matrix. If no massless component touches both selected sites, group each site with all its adjacent massless components. The two groups are disjoint connected branch sets, and each is adjacent in the original graph to each of the three terminals. Outside the disk one more vertex can be joined to all three terminals without crossings. Contracting the two groups would now give a planar graph containing $K_{3,3}$, a contradiction. The third branch set on the site side is the exterior vertex, so two sites suffice.

Here is an effective way to use this certificate even when the sites' locations and labels have not been supplied. In the normalized minimal coordinates of [round 01, Appendix E](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-e-compact-normalization-and-an-exact-finite-support-criterion), start with any certified semialgebraic set, given over the real algebraic numbers, $Y$ containing every positive-site row, for example the compact polytope in E.8. For a candidate row $y$ put
$$
  b(y)=\Lambda y-(y^\mathsf TC\mathbf1)y,\qquad
  U_y=\{t:y^\mathsf TC_t>0\}.
$$
For distinct $y,w$, allow an edge at the $y$ end only if, for some $a>0$,
$$
 b(y)-a(y-w)\in\operatorname{cone}\{y-v:v\in Y\}.
$$
This is necessary by the site equation E.12 after division by the site mass. It is decidable by conic Carathéodory and real quantifier elimination, also when the cone is not closed. Use the cone itself. Require the same test at the other end.

Search for $k\le r(r+1)/2$ distinct rows $y_i\in Y$ and weights $m_i>0$ with $\sum m_i y_i y_i^\mathsf T=I_r$, such that every pair with $|U_{y_i}\cap U_{y_j}|\ge3$ passes both edge tests. A failed search rejects the original input. Any disk gives such a list by thinning the Gram sum to actual rows and combining repeats. Test the force cones against the full $Y$: sites elsewhere in the disk may supply the remaining forces. Further obligatory rows inferred from the same local equations may also be tested, as in the family below.

There is also a size bound on the part of the wiring responsible for sites seeing many terminals. Set $b=\operatorname{rank}(C)=\operatorname{rank}(C^\mathsf TC)$. In every disk, all positive sites seeing at least three terminals can be covered by at most
$$
                       10\binom{b+2}{3}
$$
objects, each either a single positive site or the set of all positive sites touching one connected massless interior component. There is no bound here on the size or response complexity of a covering component.

To see this, form all cubic functions $(y^\mathsf TC_i)(y^\mathsf TC_j)(y^\mathsf TC_k)$ for distinct terminals. Choose a basis from these functions by linear algebra. They depend on only $b$ independent linear coordinates, so the basis has at most $\binom{b+2}{3}$ elements and can be selected from the measured data. At a row seeing any triple, at least one basis cubic is nonzero. Thus it suffices to cover the sites seeing one specified terminal triple.

For such a nonempty set of sites $S$, form the planar bipartite graph on $S$ and the contracted massless components touching $S$, retaining their incidences. Every two distinct sites in $S$ have a common component neighbor by the two-site argument. The graph has radius at most three, since from one site every other site is within two steps and every component is a neighbor of some site. A singleton works as well. By the planar radius bound used above, there is a tree decomposition with bags of size at most ten. For each site's closed star, the bags meeting that star form a connected subtree: adjacent vertices occur together in a bag and each vertex's bags are connected. The subtrees for distinct stars intersect because the stars share a component neighbor. Finite pairwise-intersecting subtrees of a tree share a vertex (root the tree and take the deepest of their top vertices). Its bag meets every star, so the bag's sites and component vertices give the asserted cover. In particular, in a disk with no massless interior sites, each basis triple can be seen by at most one site, improving the bound there to $\binom{b+2}{3}$ individual sites.

### A quantitative bound using the measured feedthrough

The constant term $A$ controls how much internal spring energy the shared triple requires. Set $g_t(y)=y^{\mathsf T}C_t$, $\rho=\sum_t g_t$, and for a terminal triple $T$ put
$$
 h_T(y)=\min_{t\in T}g_t(y),\qquad D_T=2\sum_{p<q\in T}(-A_{pq}).
$$
For any two positive sites $i\ne j$ of a disk, of masses $m_i,m_j$ and reduced mutual spring $c_{ij}$,
$$
               D_T c_{ij}\ \ge\ m_i m_j h_T(y_i)h_T(y_j).                 \tag{1}
$$
If both factors on the right are positive, apply the independent-path inequality [round 01, Appendix X.1](../incorporated/bundle-ccef628/Q18-analysis.md#x1-a-quantitative-obstruction-even-when-the-marked-support-is-complete) to the six edges from these two sites to $T$. This $K_{2,3}$ requires at least one omission with the three terminals on the boundary, by the exterior-vertex argument above. Its six independent edge pairs have the form $ip,jq$, $p\ne q$. In the sum in X.1, use the alternate product $c_{ij}(-A_{pq})$, and bound the denominator below by $m_i m_j h_T(y_i)h_T(y_j)$. Summing gives (1), including the impossibility of two such sites for $D_T=0$. All other positive sites are retained as marks in X.1.

This gives a finite test without access to the sites. Use angle brackets for integration against an unknown positive site measure on $Y$ and seek the Gram identity $\langle yy^{\mathsf T}\rangle=I_r$ together with
$$
  \langle h_T\rangle\langle h_T yy^{\mathsf T}\rangle
       -\langle h_T y\rangle\langle h_T y\rangle^{\mathsf T}
  \ \preceq\ D_T\big(\Lambda-\langle\rho yy^{\mathsf T}\rangle\big)       \tag{2}
$$
for every triple. For an actual disk, multiply (1) by $(\ell^{\mathsf T}(y_i-y_j))^2$ and sum over $i<j$. The right-hand sum is the weighted variance on the left of (2) tested against $\ell$. The physical energy $\sum_{i<j} c_{ij}(\ell^{\mathsf T}(y_i-y_j))^2$ is $\ell^{\mathsf T}(\Lambda-\langle\rho yy^{\mathsf T}\rangle)\ell$ by E.11–12. The inequality uses only finitely many integrals of semialgebraic functions. If those integrals come from any finite disk, conic Carathéodory preserves them with at most as many atoms as there are scalar integral coordinates across all the tests. Searching such atomic measures by real quantifier elimination is therefore a sound rejection test. The atoms preserve the test statistics. A feasible measure need not give a disk.

**A five-port check with positive coupling between the hidden sites.** In cyclic order use three common ports followed by two private ones. Take two unit masses with mutual spring $e=1/200$. Each mass has a unit spring to each common port and to its own private port. In normalized coordinates the five coupling columns are three copies of $(1,1)^{\mathsf T}$ followed by the two unit vectors. The clamped matrix is $\Lambda=4I+eL_2$, where $L_2$ is the unit two-vertex Laplacian. Add to the terminal feedthrough 20 times the static response of the five-rim wheel with unit spokes and unit rim edges. This defines a rational response with an exact arbitrary-wiring realization. The wheel may equivalently be supplied by direct terminal springs with its effective conductances.

In any candidate, the private columns enforce $y_1,y_2\ge0$, and $(\Lambda^{-1}C\mathbf1)^{\mathsf T}y=y_1+y_2=1$. The zero off-diagonal Gram moment therefore puts every atom at a unit vector and the two masses of the measure are each one. For the common triple $h_T=1$ at both atoms and $\rho=4$. On $\ell=(1,-1)^{\mathsf T}$ inequality (2) requires $4\le 4eD_T$. The wheel's effective pair stiffnesses are $6/5$ on adjacent pairs and $1/5$ otherwise, hence $D_T=2\cdot20\cdot13/5=104$. This violates (2) even though the hidden pair is joined by a positive spring.

At each fixed $z>0$ the same target has a disk. Its off-diagonal mutual conductances are 20 times the wheel's plus the entries of $C^{\mathsf T}(zI+\Lambda)^{-1}C$, all between zero and $1/2$. Every order-two signed circular wheel minor is at least $1/5$: in the forward cyclic order of any four selected ports, at least one pair in either noncrossing matching is a rim edge and neither crossing pair is. Multiplying by 20 gives a leading determinant at least 80. The absolute sum of the perturbations of the two products is at most $4\cdot24\cdot(1/2)+2(1/2)^2<80$. Single pair conductances are positive, and no larger disjoint minors occur with five ports. The target after subtracting its diagonal row sums is therefore a connected static disk response by the circular planar synthesis theorem. The row sums are $z C^{\mathsf T}\mathbf1/(z+4)$; placing their values divided by $z$ as masses on the respective boundary ports completes the fixed-frequency realization. Thus the quantitative test rejects a two-mode input even after a static disk contribution makes all of its positive-frequency circular minors strictly positive.

### A Green function bound at every interior pair

Write $G(a)=(L_{II}+aM_I)^{-1}$, $H(a)=-G(a)L_{IT}$ for the original disk, including its massless sites. For every terminal triple $T$, any two interior vertices $i,j$ (even $i=j$), and every real $a>-\lambda_*$, one has
$$
 \left(2\sum_{p<q\in T}-W_{pq}(a)\right)G_{ij}(a)
   \ \ge\ \min_{p\in T}H_{ip}(a)\ \min_{q\in T}H_{jq}(a).                \tag{3}
$$
This relates a force applied at an arbitrary interior site to the displacements created there by measured terminal drives. It also applies when the two sites have no direct reduced spring.

To prove it, use the frequency-origin construction above at $a$ and take the static network it produces. Write $h=H(a)\mathbf1$ on the interior. The new static interior Green entry is $G_{ij}(a)/(h_i h_j)$ and its harmonic transfer at $i$ is $H_{ip}(a)/h_i$. Its static off-diagonal terminal entries are $W_{pq}(a)$. Attach two distinct marked leaves by springs of stiffness $u>0$ at $i$ and $j$, choosing two sectors or two arcs in one free sector if the sites coincide. Reduce the static network to the original terminals and these two leaves. Its leaf-to-leaf stiffness divided by $u^2$ tends to the new static Green entry as $u\downarrow0$. Its stiffness from the first leaf to terminal $p$, divided by $u$, tends to the new harmonic transfer at $i$, and likewise for the second leaf. Indeed the interior inverse in these Schur formulas differs from the new static inverse only by adding $u(e_i e_i^{\mathsf T}+e_j e_j^{\mathsf T})$ to its matrix before inversion. The terminal off-diagonals converge to their original shifted values. Apply the six-edge inequality (1) in stiffness form to the two leaves, divide by $u^2$ and pass to the limit. The factors $h_i h_j$ cancel. The leaves can be designated positive-mass sites for (1) since only their marked static block enters that inequality.

**A measured gap above the first rate, including invisible modes.** Suppose the smallest measured rate $\lambda$ has a rank-one residue $p p^{\mathsf T}$ with $p\ge0$ and at least three positive entries. There is an effectively computable $\eta>0$ such that in **every disk** the physical eigenspace at $\lambda$ has dimension one and there are no physical rates in $(\lambda,\lambda+\eta)$. The terminal killing rates per site may vary. This gives a lower spectral gap; Appendix BS uses a count of the entire spectrum.

Use the physical mass-normalized $K,B$ after eliminating massless sites. Fix a triple $T$ with $b=\min_{t\in T}p_t>0$. Write $s$ for the number of measured rates and choose real algebraic $\beta_l$, $0\le l<s$, by
$$
 \sum_{l=0}^{s-1}\frac{\beta_l}{l+\lambda_j}=\mathbf1_{j=1}.
$$
The Cauchy matrix is invertible. Equivalently take partial fractions of the rational function with denominator $\prod_{l=0}^{s-1}(x+l)$ and numerator a multiple of $\prod_{j>1}(x-\lambda_j)$, normalized to equal one at $\lambda$. Set $B_*=\sum_l|\beta_l|$. Since all unmeasured spectral projections annihilate $B$, this filter gives $P_\lambda B_t=\sum_l\beta_l(K+lI)^{-1} B_t$. The left side is $u p_t$ for a unit vector $u\ge0$: on every physical component contributing to the globally lowest eigenvalue the projection is onto a positive Perron vector, and the Gram of these projected columns is $pp^{\mathsf T}$. The resolvents applied to $B_t$ are nonnegative and componentwise decreasing on $l\ge0$, by positivity of the inverse and its negative squared derivative. Therefore
$$
                 (K^{-1}B_t)_i\ \ge\ u_i p_t/B_* .
$$
This lower bound is uniform over physical dimensions and invisible spectra.

For $D=2\sum_{p'<q'\in T}(-W_{p'q'}(0))$, inequality (3) at zero gives
$$
                 D(K^{-1})_{ij}\ \ge\ b^2u_i u_j/B_*^2 .
$$
Indeed, on the positive sites $\sqrt{m_i}H_{it}(0)=(K^{-1}B_t)_i$ and $\sqrt{m_i m_j}G_{ij}(0)=(K^{-1})_{ij}$. Nonpositive $D$ already excludes a witness. On the support of $u$ the matrix $P_{ij}=\lambda(K^{-1})_{ij}u_j/u_i$ is reversible and stochastic with probability weights $u_j^2$. The support is a union of whole components; every physical component with lowest rate $\lambda$ belongs to it, since its positive lowest mode is seen by a nonnegative coupling column. Put $d=\min\{1/2,\lambda b^2/(D B_*^2)\}$. Then $P_{ij}\ge d u_j^2$. Subtracting $d$ times averaging with these weights and dividing by $1-d$ leaves a reversible stochastic matrix. On mean-zero functions the largest eigenvalue of $P$ is at most $1-d$. Hence $\lambda$ is simple on this support, and the other physical rates there are at least $\lambda/(1-d)$. In every remaining component the lowest physical rate is measured and strictly larger than $\lambda$. Taking the smaller of $\lambda/(1-d)$ and the next distinct measured rate (infinity if absent) gives the required threshold $\lambda+\eta$.

For example join each of three terminals to a massless hub by a unit spring and join each interior mass $m_i>0$ to the same hub by a spring of stiffness $m_i$, with $\sum m_i=1$. This embeds in a disk at every mass count. After eliminating the hub the physical operator is $I-\mathbf1 m^{\mathsf T}/4$ in displacement coordinates. Only the simple rate $3/4$ is measured, and the remaining physical directions have rate 1. Here $b=1/4$, $B_*=3/4$ and $D=2$. The theorem gives the uniform lower bound $18/23$ on those invisible rates. With just two terminals, parallel identical branches can instead have a single measured rank-one pole at $\lambda$ of arbitrary physical multiplicity: couple each interior mass $m_i$ equally to both ports with total stiffness $\lambda m_i$, with no inter-mass springs.

## Five measured modes can force arbitrarily many physical rates with arbitrary wiring

Fix $N\ge5$. There is an effectively specified rational full response, with the same five simple measured rates $1,2,4,7,11$ for every $N$, for which the **minimum** number of distinct physical rates among all scalar realizations allowing crossings is exactly $N$. Here the measured data force the displacement profiles in *every* such realization. All these inputs are rejected for disks by the two-site certificate above. Hence bounding hidden rates by the measured poles and their ranks in the unrestricted scalar problem cannot serve as a preliminary general reduction to Q18. The number of terminals grows with the family. Bounds using the terminal count or the full rational input remain possible, as do bounds specific to disk-realizable inputs.

**Constructing the measured input.** On $i=1,\ldots,N$ use the path operator $L_N$ and weights $w_i=i(N-i)/2$ from the preceding path construction. Let $p(i)=(i,i^2,i^3,i^4)$ and let $P_N$ be the convex hull of these points in $\mathbb R^4$. It has full dimension by the Vandermonde determinant. Compute rational affine facet functions $\ell_t$ for $P_N=\{y:\ell_t(y)\ge0\ \forall t\}$, one per facet. This only requires enumerating affinely independent quadruples and testing the two sides of their hyperplanes on the finite list. Choose a rational $\epsilon>0$ with $\epsilon\sum_t\ell_t(p(i))<1$ at every vertex. Use as terminal functions the affine functions $g_t=\epsilon\ell_t$ and three further copies of
$$
 g_*=(1-\textstyle\sum_t g_t)/3.
$$
Their sum is 1, and $g_*>0$ on the entire polytope. They span the affine functions on $\mathbb R^4$: boundedness forces the facet normals to span the four linear directions, and the constant function is in the span.

Use a mass of $1/N$ at every path vertex, springs $w_i/N$ on the path, and a spring of stiffness $g_t(p(i))/N$ to terminal $t$ whenever this value is positive. Use zero terminal masses. With $G_{it}=g_t(p(i))$, the response is the rational matrix
$$
 W_N(z)=\operatorname{diag}(G^\mathsf T\mathbf1/N)
       -G^\mathsf T[(z+1)I+L_N]^{-1}G/N .
$$
Each terminal has some positive coupling and the path is connected. The columns of $G$ span precisely the sampled polynomials of degree at most four. This invariant space has the five simple eigenvalues above for $I+L_N$. The other $N-5$ path rates have zero residues.

**Why every realization uses all labels.** Give polynomials of degree at most four the inner product of the uniform measure on $1,\ldots,N$, and denote this five-dimensional space by $V$. Use any candidate realization after its massless elimination, with normalized stiffness $K$ and coupling $B$. Equality of the proper responses gives an isometry $J:V\to\mathbb R^{\#\mathrm{sites}}$ intertwining $I+L_N$ with $K$, and $J[g_t\circ p]=B_{:t}$. To verify this, match inner products of all vectors $(I+L_N)^j(g_t\circ p)$ against the corresponding $K^jB_{:t}$ by the expansion at infinity. These span $V$ already at $j=0$. In particular $J1=B\mathbf1$ is an eigenvector at 1. The physical row sums give $K\sqrt m=B\mathbf1$, so $J1=\sqrt m$, with a strictly positive entry at every retained site.

At site $v$ define $X_{v,d}=(J[x^d])_v/\sqrt{m_v}$ for $1\le d\le4$. Its reduced terminal stiffness divided by mass is $g_t(X_v)$, by affinity and the normalization of $J1$. Hence every $X_v$ lies in $P_N$. On this polytope $X_2-X_1^2\ge0$, since for any convex combination of the vertices the difference is the variance of its integer label. Equality occurs only at a vertex. Isometry gives
$$
 \sum_v m_vX_{v,2}=\langle 1,x^2\rangle_V
   =\langle x,x\rangle_V=\sum_v m_vX_{v,1}^2 .
$$
Thus every site is at one of the specified vertices, without assuming anything about the profiles before synthesis.

At a site labelled $i$, total terminal stiffness divided by mass is 1. The intertwining identity now makes the interior jump rates act exactly as $L_N$ on every polynomial of degree at most four at $i$. Testing $(x-i)^4-(x-i)^2$, $x-i$, and $(x-i)^2$ gives zero rates to nonadjacent labels and the required positive rates to each existing adjacent label, by the quartic argument above. Therefore every label occurs. The label-constant subspace carries $I+L_N$, which forces every one of its $N$ distinct eigenvalues in the candidate. The constructing path attains the bound.

In particular choose one site labelled 1 and one labelled 3. The forced jump rule forbids a spring between them after massless elimination. Yet both must see all three $g_*$ terminals. This proves disk impossibility in any circular order. The proof uses only the proper part for the forced labels, so changing the terminal feedthrough cannot repair this obstruction. The finite Gram and force-cone test also rejects: tightening $Y$ by the Gram condition as in Appendix AM leaves only vertex labels by the variance identity. A Gram factor of rank five needs at least five distinct rows, while any collection all of whose distinct labels differ by at most one contains at most two. The quartic rules out an edge between labels differing by more than one even in the one-sided force-cone test, by evaluating the force on that polynomial at the initial label.

## A rational point in the unrestricted scalar sample closure with no finite scalar realization

The all-degree equilibrium tests for arbitrary wiring in [round 01, Appendix AY](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-ay-a-finite-rejection-certificate-outside-the-scalar-sample-closure-with-no-size-budget) cannot recognize every failure of finite scalar realization. Here is an explicit rational counterexample to finite attainment in that relaxation. Its approximants are finite networks with unrestricted wiring. The disk sample closure is a different set.

**A nine-dimensional rational input.** Use types $a=0,1,2$ and a unit vector $x=(\cos t,\sin t)^\mathsf T$ with uniform angle. Give each type mass $1/3$. Let $V$ be the space of functions affine in $x$ separately on each type. For $f_a(x)=p_a+u_a^\mathsf T x$ and $g_a(x)=q_a+v_a^\mathsf T x$, use
$$
 \langle f,g\rangle=\tfrac13\sum_a(p_aq_a+u_a^\mathsf T v_a/2).
$$
Traversing the directed edges $0\to1$ and $1\to2$ preserves $x$. Traversing $2\to0$ applies the rotation $R=\frac15\left(\begin{smallmatrix}3&-4\\4&3\end{smallmatrix}\right)$. Write $T_{ab}$ for the indicated map and $T_{ba}=T_{ab}^\mathsf T$. Define on $V$
$$
   (Lf)_a(x)=2 f_a(x)-\sum_{b\ne a} f_b(T_{ab}x),\qquad K_0=I+L .
$$
These formulas are rational in the displayed affine coordinates. Rotation invariance of the circle measure and the reverse-edge identity make $L$ self-adjoint and nonnegative: its quadratic form is half the integral of the sum of squared edge differences. Hence $K_0\succeq I$ and $K_0 1=1$.

Give each type four terminal functions
$$
 g_{a,j,\pm}(b,x)=\mathbf1_{a=b}(1\pm x_j/2)/4,\qquad j=1,2 .
$$
They are nonnegative, sum within a type to its indicator, and together span $V$. Index the twelve terminals by $s,t$. Define the complete input by
$$
 W_{st}(z)=\delta_{st}\langle 1,g_t\rangle
                  -\langle g_s,(zI+K_0)^{-1}g_t\rangle .
$$
Its entries belong to $\mathbb Q(z)$, it has zero slope, and its constant part is $I_{12}/12$. It is regular for positive $z$. Its static kernel consists exactly of the constant terminal vectors. Indeed $K_0^{-1}\preceq I$, so null energy requires equality in the pointwise variance bound for $\sum_t g_t x_t$, with $x_t$ now denoting terminal values. All four terminal values on each type must agree since all four local weights are positive. Equality in the inverse bound then puts this typewise constant function in $\ker L$, forcing agreement across types. The constant drive attains equality.

**Why finite realization is impossible, even allowing crossings.** In a candidate, eliminate its massless interior sites and use the normalized stiffness $K$, coupling $B$, and remaining site masses $m_i$. As in the preceding isometry argument there is an isometry $J:V\to\mathbb R^{\#\mathrm{sites}}$ with $KJ=JK_0$ and $Jg_t=B_{:t}$. In particular $J1=B\mathbf1=\sqrt m$, using $K_0 1=1$ and the physical row sums $K\sqrt m=B\mathbf1$.

Each $J\mathbf1_a$ is nonnegative because it sums four coupling columns. Distinct such vectors are orthogonal, and their sum is strictly positive. Consequently each site belongs to exactly one type, where its type-indicator coordinate equals $\sqrt{m_i}$. Both coordinates of $J[x\mathbf1_a]$ vanish off type $a$ by writing them as differences of the private coupling columns. On that type write the two coordinates as $\sqrt{m_i}\,X_i$. Isometry gives
$$
 \sum_{i\in a}m_i=1/3,\qquad
 \sum_{i\in a}m_i X_i X_i^\mathsf T=I_2/6 .
$$
These equalities do not require the candidate's $X_i$ to be on a circle.

Write $q_{ij}=c_{ij}/m_i$ for reduced interior spring stiffness divided by site mass. These rates satisfy $m_i q_{ij}=m_j q_{ji}$. Total terminal coupling divided by site mass equals one, so subtracting the identity from the Dirichlet operator leaves the interior jump Laplacian in displacement coordinates. For $i\in a$ and $b\ne a$, intertwining on $\mathbf1_b$ and on $x\mathbf1_b$ gives respectively
$$
   \sum_{j\in b}q_{ij}=1,\qquad
   \sum_{j\in b}q_{ij}X_j=T_{ab}X_i .
$$
Expand the squared difference across the two types. Detailed balance and the unit total rate in the reverse direction give
$$
 \sum_{i\in a,j\in b}m_i q_{ij}\|X_j-T_{ab}X_i\|^2
  =\sum_{j\in b}m_j\|X_j\|^2-\sum_{i\in a}m_i\|T_{ab}X_i\|^2=0 .
$$
Thus every positive edge from type $a$ to type $b$ transports the two coordinates by exactly $T_{ab}$. There is at least one such edge at each site for each other type. Starting at a type-0 site with $X_i\ne0$, which exists by the covariance, and following the three directed type steps repeatedly, the network must contain every $R^k X_i$. These are distinct. If a nonzero vector were periodic under this planar rotation, its complex eigenvalue would be a root of unity, and the rational trace $6/5$, the sum of that root and its inverse, would be an algebraic integer. This is impossible. The graph cannot be finite.

**Finite approximants.** Replace the circle on each type by the regular $N$-gon of unit vectors, $N\ge3$, and replace $R$ by rotation through the nearest multiple of $2\pi/N$ to its angle. Keep the other two directed maps equal to the identity. Give each site mass $1/(3N)$, each undirected transport edge stiffness $1/(3N)$, and its terminal spring to $t$ stiffness $g_t/(3N)$ when positive. These are connected scalar graphs: each type's private terminals connect its sites, and the three types are coupled. The normalized Dirichlet operator is $I$ plus the corresponding graph Laplacian with unit jump rates. The regular polygon has zero first moment and second moment $I_2/2$, so its typewise affine functions have exactly the same Gram matrix as $V$. They form an invariant subspace. Hence the response of the finite graph is exactly the displayed nine-dimensional formula with the polygon rotation substituted. Inversion is continuous at every positive argument, and the rotations converge to $R$. The same sequence approximates the full target at every positive argument, including all the prescribed samples.

**Why this particular approximation does not establish disk nonattainment.** In fact every choice of cyclic order fails a circular-minor test at large positive frequency. Write $F_{st}=\langle g_s,(zI+K_0)^{-1}g_t\rangle$. Off the diagonal $W=-F$. If two types interleave as $a,b,a',b'$, the signed circular minor with rows $(a,b)$ and columns $(b',a')$ is negative at large $z$. Its first product is $O(z^{-4})$ for cross-type entries, while the subtracted within-type product has a strictly positive coefficient of $z^{-2}$ from the port Gram. Here letters denote distinct terminals of the indicated types.

Otherwise each pair of types occurs in two blocks on its induced circular subsequence. Select any fixed three of the four probe directions $\pm e_1,\pm e_2$ at each type. In their forward cyclic order let $\sigma_a\in\{1,-1\}$ be the determinant sign of their affine evaluation rows $(1,u^\mathsf T)$. The three directions are affinely independent, and cyclically shifting three rows preserves the sign. For types $a\ne b$ the kernel on these probes has entries of the form $c_{ab}+u^\mathsf T H_{ab}v$, with positive scaling constants absorbed into the two blocks. The constant and linear subspaces are orthogonal and invariant. The constant resolvent block has $c_{ab}>0$ because the type triangle is connected. On the linear subspaces each real $2\times2$ block of the resolvent commutes with planar rotations, since all the transports do. It acts as multiplication by a complex scalar, with strictly positive determinant whenever nonzero. The leading off-diagonal term of order $z^{-2}$ is a positive multiple of an invertible edge rotation or its transpose. Thus $\det H_{ab}>0$ for all sufficiently large $z$. In forward order the selected kernel determinant has sign $\sigma_a\sigma_b$, by factoring the two evaluation matrices and the middle block $\operatorname{diag}(c_{ab},H_{ab})$. The circular-minor convention reverses the three columns, changing the sign. The signed circular minor of $W$ therefore requires $\sigma_a\sigma_b=-1$. Three types cannot satisfy that condition for all three pairs.

In either case the target fails at a fixed positive frequency. The finite-sample limit theorem in [round 01, Appendix Q](../incorporated/bundle-ccef628/Q18-analysis.md#appendix-q-finite-sample-stability-and-exact-realization-at-bounded-size) makes convergence at the request's samples imply convergence at that frequency; circular-minor nonnegativity survives limits. Thus this example separates unrestricted scalar approximation from finite realization, but does not produce a point in the disk sample closure. The rotation argument is a finite rejection certificate for this input, not an undecidability reduction.

## A fixed terminal count and measured degree still permit unbounded hidden spectra with crossings

There are rational twelve-terminal inputs of McMillan degree nine which have finite scalar witnesses with all physical rates in $[1,5]$, yet the **minimum number of distinct physical rates over all their finite scalar witnesses** tends to infinity. Witnesses in this statement may use crossings. This strengthens the five-mode family by fixing the terminal count as well. The obstruction uses the full response, including every diagonal entry.

For rational $0<r<1$, form $W_r$ by changing just the linear part of the type transition $2\to0$ from $R$ to $rR$ and the reverse transition to $rR^{\mathsf T}$ in the preceding construction. The transition on constant functions stays unchanged. All nine coordinates remain visible because the port functions span $V$. The new operator is self-adjoint and the full response is rational.

Write $e^{i\theta}=(3+4i)/5$. Choose $N\ge3$ with $\cos(\pi/N)>r$. The convex hull of the $N$th roots of unity contains the disk of this radius, so there are nonnegative weights $\alpha_h$ of sum one with $\sum_h\alpha_h e^{2\pi ih/N}=r e^{i\theta}$. On the three regular polygons keep the identity edges between types 0 and 1 and between types 1 and 2. From site $j$ of type 2 to site $j+h$ of type 0 put a spring of stiffness $\alpha_h/(3N)$ for each positive weight. Keep the masses and terminal springs of the polygon construction. The jump operator on affine functions is exactly the prescribed one in both directions. The polygon Gram identity now gives $W_r$ exactly. Each site has total internal jump rate two and terminal killing rate one. The Dirichlet spectrum lies in $[1,5]$ by the Laplacian energy bound. In particular $W_r$ converges to the nonattained $W_1$ even through rational inputs having exact witnesses with a common spectral ceiling.

To count the rates of an *arbitrary* finite witness of $W_r$, use its isometry, masses and coordinates as in the proof for $W_1$, and identify $X_i$ with a complex number $Z_i$. The private port inequalities give $|\Re Z_i|,|\Im Z_i|\le2$. On each type, $\sum m_i=\sum m_i|Z_i|^2=1/3$. Each site sends total rate one to each other type. The conditional means along the two identity edges are unchanged, so their endpoints have equal coordinates by the squared-difference argument. Along the $2\to0$ edge the identity becomes
$$
 \sum_{i\in2,j\in0}m_i q_{ij}|Z_j-e^{i\theta}Z_i|^2=2(1-r)/3 .
$$
The reverse edge has the same error. Within any type, intertwining on the two coordinate functions supported there gives $\sum_{j\text{ in same type}}q_{ij}(Z_i-Z_j)=0$. Indeed, the contribution from the other types to the diagonal term is already $2Z_i$. Multiply by $m_i\overline{Z_i}$ and sum within the type. Reversibility forces equal coordinates on each of its positive internal edges. These edges may have arbitrarily large rates.

Fix $k\ge1$. Let $K_k$ be the Hermitian triangle matrix with diagonal 3 and off-diagonals $-1$ on the two identity edges, $-e^{ik\theta}$ from type 2 to 0 and its conjugate in reverse. Its eigenvalues include $\nu_k=3-2\cos(k\theta/3)$, as seen from the vector $u_a=e^{iak\theta/3}/\sqrt3$ for $a=0,1,2$. Lift this vector to the physical graph by $\phi_i=u_a Z_i^k$ on type $a$, using displacement coordinates with inner product weighted by mass. By Jensen's inequality, $\sum_{i\in a}m_i|Z_i|^{2k}\ge1/3$, so $\|\phi\|^2\ge1/3$. Contributions to $(K-\nu_k)\phi$ cancel exactly except on the two orientations of the modified edge. On the disk $|Z|\le 2\sqrt2$ the map $Z\mapsto Z^k$ has Lipschitz constant $L_k=k(2\sqrt2)^{k-1}$. Conditional Jensen at each site, followed by the two squared-error identities, gives
$$
 \|(K-\nu_k)\phi\|^2\le \tfrac23 L_k^2(1-r)(|u_0|^2+|u_2|^2)
 \le \tfrac23 L_k^2(1-r).
$$
Here $K$ is the physical Dirichlet operator in displacement coordinates after eliminating massless vertices. By its spectral theorem, its spectrum comes within $\sqrt2 L_k\sqrt{1-r}$ of $\nu_k$. The numbers $\nu_k$, $k\ge1$, are pairwise distinct: equality of the cosines for two distinct positive indices would make $\theta/(2\pi)$ rational. Given $P$, choose rational $r$ sufficiently close to one that the first $P$ such intervals are pairwise disjoint. Every finite witness of $W_r$ then has at least $P$ distinct physical rates, even without a ceiling on competing witnesses. These bounds are effective for fixed $P$ by algebraic root isolation. The large-frequency circular-minor argument for $W_1$ still applies for $r>0$, since the modified leading block is a positive scalar times a rotation. The family therefore supplies no lower bound on witness size for realizable disks.

The measured-gap theorem gives a further conclusion for this family. Add any fixed rational static disk response to the terminal feedthrough, leaving the proper part unchanged. All $W_r$ with $r<1$ still have exact finite scalar witnesses allowing crossings. For $r$ sufficiently close to one, the perturbed inputs still have **no disk**. In fact their first rate is 1 with fixed simple residue $p p^{\mathsf T}$, $p=\mathbf1/12$. All remaining measured rates stay a positive distance above 1 by continuity at $K_0(1)$, whose first eigenspace is one-dimensional. The numbers $B_*$ in the measured-gap proof have a common finite upper bound for $r$ near one: in the partial fraction formula their numerators involve only finitely many bounded factors, and normalizing at 1 divides only by differences from 1. The number of factors is at most nine. $D$ stays bounded as well. Consequently a single interval $(1,1+\eta)$ excludes every physical rate of any such disk throughout that neighborhood (inputs with $D=0$ are already excluded). The irrationality of $\theta/(2\pi)$ gives a positive $k$ with $1<\nu_k<1+\eta$, by approximating $k\theta/(6\pi)$ by an integer. For this fixed $k$ the shrinking interval forced by the lifted test function lies entirely inside the forbidden gap as $r\uparrow1$. This argument uses the hidden spectrum even when an added static response changes all the circular minors.

## The two controls

For the five-terminal input let $G=I+3C/5+J/10$ in the notation of the request. Differentiating the Schur complement at zero gives $W'(0)=H_0^\mathsf T M H_0$, where $H_0$ is the static harmonic extension including the terminal identity rows. The maximum principle makes $H_0$ entrywise nonnegative. For $x\ge0$ define the quadratic form
$$
  x^\mathsf T (J-2C)x=(\textstyle\sum_i x_i)^2-4\sum_{ij\,\mathrm{cycle\ edge}}x_ix_j.
$$
It is nonnegative. Normalize the sum to one and maximize the edge sum. If two nonadjacent vertices have positive weight, move their combined weight to whichever has the larger neighbor sum. This preserves or increases the objective and decreases the support. A support clique has at most two members, so the maximum is at most $1/4$. Consequently $\langle J-2C,W'(0)\rangle\ge0$ for every physical disk. For this target $W'(0)=G$, and the inner product is $5-6+1/2=-1/2$. This is a finite rejection certificate.

For the two-terminal positive control I recomputed the rational Schur complement from the five masses and eight springs in [round 01, AH.1](../incorporated/bundle-ccef628/Q18-analysis.md#ah1-a-planar-pair-that-forces-an-invisible-faster-rate). The result has constant part $(257/4)I$, zero slope and precisely the three specified residues. Its physical rate 11 has zero residue. The frequency-origin equivalence uses positivity only at the *lowest* physical rate, and the capped-rate construction changes the input. Neither imposes an upper physical rate on this original disk.

**Exact cross-checks.** Symbolic Schur complements of that five-mass control also give the claimed transformed responses at origins $a=-1/2$ and $a=3$. In the capped-rate counterexample the inverse-substituted mutual conductance simplifies to $-(z-4)^3/[4(z+4)(z^2+24z+16)]$. On the polynomial path family at orders 5, 7 and 13, exact Gram–Schmidt and the physical stiffness matrix give the five displayed residues for $\delta=1/256$, and the centered quartic has zero generator value at each tested site.

For the facet family at $N=5,8,12$ I enumerated the rational facet hyperplanes, built the full physical terminal matrix, and checked the residues using orthogonal polynomials through degree $N-1$. The three cases have respectively 8, 23 and 57 ports. Exactly five spectral projections see the ports in each case. Direct rational Schur complements agreed with the sum of these projections at $z=1/3,3/2$, and evaluating the quartic at each integer site verified the nonedge test.

For the rotation input, the characteristic polynomial of the rational nine-dimensional stiffness is $(z-1)(z-4)^2(5z^3-45z^2+120z-84)^2/25$. Exact elimination gives static rank 11. On the 4-, 6- and 8-gons, the full site equations agree with the projected generator and the affine Gram is unchanged. On the 4-gon I also checked the full twelve-terminal Schur complement at $z=1$. At $z=100$ the rational target has strictly negative circular minors for both the canonical type-block order and a type-interleaving order. On the rational damped instance $r=1/2$, shifts by $0,1,3$ quarter turns with weights $3/10,11/20,3/20$ give exactly the specified transition. The four-gon Schur complement agrees at $z=1$. For the five-port wheel check I evaluated all order-two circular pairs at $z=1/100,1,100$ in rational arithmetic, as well as the strict violation $104/200<1$. The all-orders and all-polygon-size conclusions follow from the proofs.

## Remaining obligation

The two transformations are valid for every input passing the stated checks. Neither bounds the number of positive leaves or their massless interconnections. The two-port profile example admits another smaller disk. The facet family forces its profiles even in the larger arbitrary-wiring class, but the input proof also excludes a disk for every member. Neither supplies an upper or lower computability result for the minimum size of general disk witnesses. The rotation input proves that an unrestricted scalar closure test can pass an impossible target at every degree. This example is outside the disk sample closure. Even at fixed terminal count and measured degree, finite arbitrary-wiring witnesses of nearby rational inputs need unboundedly many distinct rates. For disks the measured gap controls the lower end of the hidden spectrum under its stated hypotheses. An input-only certificate covering every failure of exact disk realization, or an undecidability reduction for disk witnesses, is still needed.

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
