# Q69 — Proofs for the disclosed speculative-rendering model

This document proves the claims used by the finite rational certificates and analytic continuous descriptors in `SCHEMA.md`. It distinguishes a mathematical state, a rendered record, an anchor, a nearest point, and a parameter lift. Equality of any one does not imply equality of the others.

The D2 source describes speculative rendering of legal future states and inversion of the dragged handle's future positions [D2]. The theorems concern the explicitly stated unweighted Euclidean nearest-target rule, rather than every Dragology combinator. Mathematical claims about the examples have proofs below; external references establish terminology and the explicitly cited general decidability theorem.

## 1. States, rendering, and fixed gestures

Let \(X\) be a set of mathematical states, \(h\) a persistent handle label, \(r:X\to V\) a rendering, and \(a_h:V\to\mathbb R^d\) a fixed anchor extractor. Write \(p_h=a_h\circ r\). A gesture fixes

\[
G=(x_0,h,T,p,\tau),\qquad T=\operatorname{Next}_h(x_0).
\]

The target set and speculative anchors remain fixed from pointerdown to pointerup. The pointer coordinate \(u\) is the desired handle anchor; any grab offset is already subtracted and remains fixed. Define

\[
N_G(u)=\operatorname*{argmin}_{t\in T}\|u-p(t)\|^2.
\]

A tie rule \(\tau\) chooses a member of a nonempty minimizer set. The finite executable rule chooses the lexicographically least minimizing state ID in Unicode codepoint order. Separability certification is independent of that tie rule. Multiple actions with the same target are coalesced by state identity; distinct states with equal anchors are not coalesced.

Target \(t\) is **uniquely reachable** when \(N_G(u)=\{t\}\) for some \(u\). This is exactly reachability at that pointer independently of every admissible tie rule.

## 2. Finite nearest-target geometry

Assume \(T\) is finite and nonempty, and let \(a_i\) be its anchors, retaining distinct state IDs even when coordinates agree.

### Theorem 2.1 — Exact separation

Every target is uniquely reachable if and only if the anchor map on \(T\) is injective.

**Proof.** With distinct anchors, pointer \(a_i\) has distance zero to target \(i\) and strictly positive distance to every other target. Conversely, if \(a_i=a_j\) for distinct targets, their distances agree at every pointer. Whenever either minimizes, both minimize. Neither is a unique minimizer. ∎

A pointer-dependent tie policy could subdivide a coincident-anchor cell and select several aliased states; that adds information beyond unique nearest-target inversion. A fixed priority policy makes all but one state in each coincident-anchor class unreachable.

### Theorem 2.2 — Sharp robust radius

Define

\[
d_i=\min_{j\ne i}\|a_i-a_j\|,
\qquad \delta=\min_{i\ne j}\|a_i-a_j\|.
\]

For a singleton, the empty minima are \(+\infty\). With distinct anchors, the largest radius of an **open ball centered at \(a_i\)** whose every pointer uniquely selects \(i\) is \(d_i/2\). The uniform radius is \(\delta/2\), and its exact square is

\[
\boxed{m^2=\delta^2/4.}
\]

**Proof.** If \(\|u-a_i\|<d_i/2\), then for every competitor,

\[
\|u-a_j\|\geq\|a_j-a_i\|-\|u-a_i\|
\geq d_i-\|u-a_i\|>\|u-a_i\|.
\]

Thus the stated open ball is safe. Choose a closest competing anchor \(a_j\). Its midpoint with \(a_i\) is at distance \(d_i/2\) from \(a_i\). There \(i,j\) have equal distance; either both minimize or another state is closer. In neither case is \(i\) uniquely selected. Every larger open ball includes that midpoint. Taking the minimum over targets proves the uniform claim. With aliases the margin is zero; with a singleton every pointer selects the sole state. ∎

A closed ball of the boundary radius need not be safe. Rational anchors give rational \(\delta^2\) and \(m^2\), even when their square roots are irrational.

### Theorem 2.3 — Closed minimizer cells are convex

The cell in which \(i\) is among the nearest targets is

\[
C_i=\bigcap_{j\ne i}
\{u:2(a_j-a_i)\cdot u\leq\|a_j\|^2-\|a_i\|^2\}.
\]

It is a closed convex polyhedron. Replacing every inequality by a strict one gives the convex open region of unique selection; duplicate anchors make that region empty.

**Proof.** Expand \(\|u-a_i\|^2\leq\|u-a_j\|^2\), cancel \(\|u\|^2\), and rearrange. Intersections of affine closed halfspaces are closed and convex. Finite intersections of strict halfspaces are open and convex. A duplicate anchor gives the impossible strict inequality \(0<0\). ∎

A non-convex closed minimizer cell is impossible under these premises. Zero-margin aliasing supplies the requested failure. Non-convex assigned zones require another premise, such as a non-convex permitted pointer domain, a changed distance function, a composite behavior, or an added tie subdivision.

**Restricted domains.** For permitted pointers \(U\), target \(i\) is uniquely reachable exactly when \(U\cap C_i^{\rm strict}\ne\varnothing\). Injectivity is insufficient when all selecting pointers are excluded. Convex \(U\) preserves convexity of cell intersections; non-convex \(U\) need not.

**Infinite families.** Injectivity still makes each target uniquely minimal at its own anchor. Finiteness is needed to infer a positive uniform margin from distinct anchors and to guarantee existence of a minimizer at every pointer. The anchors \(1/n\) have no nearest target at pointer zero. The closed image \(\{0\}\cup\{1/n:n\geq1\}\) has distinct anchors, but no positive-radius neighborhood of the target at zero uniquely selects it. For infinite sets replace the minimum separation by an infimum; a zero infimum need not mean equal anchors.

## 3. Closed-set projection and reach

For a nonempty closed \(A\subseteq\mathbb R^d\), define

\[
d_A(u)=\inf_{a\in A}\|u-a\|,
\quad P_A(u)=\{a\in A:\|u-a\|=d_A(u)\},
\quad M_A=\{u:\#P_A(u)\geq2\}.
\]

The report's **cut-locus closure** means \(K_A=\overline{M_A}\). This convention is explicit because different cut-locus definitions are used. Membership in \(K_A\) does not imply nonunique projection at that pointer.

### Theorem 3.1 — Existence, continuity, and the sharp tube

Every pointer has a nearest point. The distance function is 1-Lipschitz. The unique projection is continuous on its domain with the relative topology. Moreover,

\[
\begin{aligned}
\rho=\operatorname{reach}(A)
&=\sup\{r\geq0:d_A(u)<r\Rightarrow\#P_A(u)=1\}\\
&=\inf_{u\in M_A}d_A(u),
\end{aligned}
\]

with empty infimum \(+\infty\). Projection is single-valued and continuous on \(d_A(u)<\rho\). Every larger radius admits a multivalued pointer of smaller distance. Uniqueness at distance exactly \(\rho\) is not implied.

**Proof.** A minimizing sequence has a bounded tail; a convergent subsequence has a limit in \(A\) by closedness, and that limit attains the minimum. The triangle inequality followed by taking infima gives \(d_A(u)\leq\|u-v\|+d_A(v)\); exchange \(u,v\) for the Lipschitz bound.

Suppose \(u_n\to u\), all having unique projections \(a_n,a\). The \(a_n\) are bounded because their distances from bounded \(u_n\) converge. Any convergent subsequence tends to \(b\in A\) with \(\|u-b\|=d_A(u)\), so uniqueness gives \(b=a\). A subsequence failing to approach \(a\) would itself have a convergent subsequence, contradicting this conclusion. This proves continuity.

A radius satisfies the uniqueness condition exactly when no member of \(M_A\) has a smaller distance. Supremum and infimum therefore give the same value. The open-tube claim and sharpness follow immediately. ∎

This global definition agrees with Federer's definition [F59, §4.1]: the infimum over \(a\in A\) of the radius of an all-unique ball centered at \(a\) equals the distance infimum between \(A\) and \(M_A\). Closedness matters: the open segment \(\{(t,0):0<t<1\}\) has no nearest point to the origin. Descriptor geometry means the full declared set, not its viewport clipping.

**Image versus parameter.** A unique point of \(A=\gamma(I)\) gives a unique parameter only if its \(\gamma\)-fibre is a singleton. If \(\gamma\) is a homeomorphism onto \(A\), composing its inverse with projection gives continuous parameter inversion. Injectivity alone does not ensure continuity of that inverse: \(\theta\mapsto(\cos\theta,\sin\theta)\) from \([0,2\pi)\) is a continuous bijection to the circle with discontinuous inverse at \((1,0)\). Also \(t\mapsto(t^2,0)\) has a convex ray as image, with infinite reach, but two parameters at every positive horizontal coordinate.

## 4. Exact analytic examples

### Theorem 4.1 — Convex sets, segments, and filled polygons

Every nonempty closed convex Euclidean set has infinite reach. For a segment from \(a\) to \(b\), \(a\ne b\),

\[
P(u)=a+\operatorname{clamp}_{[0,1]}
\left(\frac{(u-a)\cdot(b-a)}{\|b-a\|^2}\right)(b-a).
\]

The `polygon` descriptor denotes a **filled closed convex polygon**, also of infinite reach.

**Proof.** If distinct \(a,b\) both minimize squared distance \(d^2\), their midpoint is feasible and

\[
\left\|u-\frac{a+b}{2}\right\|^2
=\frac{\|u-a\|^2+\|u-b\|^2}{2}-\frac{\|a-b\|^2}{4}<d^2,
\]

a contradiction. Existence follows from Theorem 3.1. Minimizing the segment's quadratic over its parameter interval gives the formula. For a rational query and rational endpoints it gives rational coordinates. A pointer in a filled polygon projects to itself. An outside pointer projects to the boundary: an interior minimum other than the pointer could move slightly toward it. Minimization over all edge segments therefore computes the projection exactly. Ties at a common vertex denote one geometric point, not two. ∎

**Polygon boundary distinction.** The boundary of a nondegenerate convex polygon has reach zero. At a vertex of angle \(\alpha\in(0,\pi)\), choose an interior bisector pointer at distance \(t>0\) from the vertex. Its two perpendicular feet lie on the incident sides for small enough \(t\), are distinct, and each has distance \(t\sin(\alpha/2)\). Nonincident edges have positive distance from the vertex and cannot win for sufficiently small \(t\). Multivalued pointers thus approach the boundary arbitrarily closely. This does not describe the filled polygon.

Ordered parameters \(a\leq t_1\leq\cdots\leq t_m\leq b\) form a closed convex feasible set because all its inequalities are affine. Its Euclidean parameter-space projection is globally unique. Nonlinear mapping to screen anchors need not preserve convexity or reach, so a statement about ordered parameters must identify which metric space is projected onto.

### Theorem 4.2 — Circle

For \(A=\{c+Rv:\|v\|=1\}\), \(R>0\),

\[
P_A(u)=c+R\frac{u-c}{\|u-c\|}\quad(u\ne c),
\qquad P_A(c)=A.
\]

Thus \(M_A=K_A=\{c\}\) and \(\operatorname{reach}(A)=R\).

**Proof.** Put \(w=u-c\). Minimizing \(\|w-Rv\|^2=\|w\|^2+R^2-2R\,w\cdot v\) over unit \(v\) maximizes \(w\cdot v\). Cauchy--Schwarz gives the unique maximizer \(w/\|w\|\) when \(w\ne0\); at zero every unit vector minimizes. The center is at distance \(R\). Approaching it along distinct rays gives distinct projection limits, so no continuous extension exists there. ∎

Circle cover degree changes semantic fibres, not image reach.

### Theorem 4.3 — Full parabola

For \(A=\{(t,t^2):t\in\mathbb R\}\),

\[
M_A=\{(0,y):y>1/2\},\quad
K_A=\{(0,y):y\geq1/2\},\quad
\operatorname{reach}(A)=1/2.
\]

At \((0,y)\), the nearest parameter is zero for \(y\leq1/2\), and the two nearest parameters are \(\pm\sqrt{y-1/2}\) for \(y>1/2\). At \((x,y)\) with \(x\ne0\), it is the unique root having the sign of \(x\) of

\[
2t^3+(1-2y)t-x=0.
\]

**Proof.** Squared distance is the coercive polynomial

\[
F_{x,y}(t)=(t-x)^2+(t^2-y)^2
=t^4+(1-2y)t^2-2xt+x^2+y^2.
\]

At \(x=0\), minimizing its variable part \(z^2+(1-2y)z\) over \(z=t^2\geq0\) gives zero when \(y\leq1/2\), otherwise \(z=y-1/2\).

For \(x>0\), the identity \(F(t)-F(-t)=-4xt\) excludes negative minimizers, and \(F'(0)=-2x\) excludes zero. Every minimum is a positive root of \(H(t)=2t^3+(1-2y)t-x\). If \(y\leq1/2\), this function is strictly increasing on the positive half-line, from a negative initial value to infinity. If \(y>1/2\), its derivative is negative before \(\sqrt{(2y-1)/6}\) and positive afterward. It first decreases from its negative initial value and then increases to infinity, again crossing zero exactly once. This positive root must be the global minimum. Reflection proves the negative case. Thus there are no unlisted multivalued pointers.

At a medial pointer \((0,y)\), \(y>1/2\), the minimum squared distance is

\[
t^2+(t^2-y)^2=y-1/4.
\]

Its infimum is \(1/4\), giving reach \(1/2\) by Theorem 3.1. This is a global proof, not merely a curvature calculation at the vertex. ∎

**Jump versus focal endpoint.** For fixed \(y>1/2\), the minimizers as \(x\to0^+\) and \(x\to0^-\) tend to \(+\sqrt{y-1/2}\) and \(-\sqrt{y-1/2}\). Coercivity bounds the minimizers; any subsequential limit minimizes at \(x=0\), and the sign rule selects the stated limit. The two different limits prove a jump at every medial pointer.

At \((0,1/2)\), the projection is unique and continuous. On the horizontal line \(y=1/2\), the equation is \(2t^3=x\), so \(t=(x/2)^{1/3}\). The ratio \(|t|/|x|\) diverges at zero; projection is not locally Lipschitz. The point \((0,1/2)\) is the focal endpoint or vertex curvature center; it belongs to \(K_A\setminus M_A\) and projection is continuous there. The conic focus is instead \((0,1/4)\): for \((t,t^2)\), squared distance to that point equals \((t^2+1/4)^2\), the squared distance to the directrix \(y=-1/4\). The conic focus is outside \(K_A\).

The signed-root condition plus a rational isolating interval gives an exact algebraic projection answer. A stationary polynomial alone would not identify the global minimum when other real stationary roots exist.

### Theorem 4.4 — Orthogonal V

For the two nonnegative coordinate rays,

\[
M_A=\{(a,a):a>0\},\quad K_A=\{(a,a):a\geq0\},
\quad\operatorname{reach}(A)=0.
\]

**Proof.** Ray projections are \((\max(x,0),0)\) and \((0,\max(y,0))\). When \(x,y>0\), their squared distances are \(y^2,x^2\), equal exactly on the positive bisector with distinct projected points. If both coordinates are nonpositive, both projections equal the origin. If only one coordinate is positive, its ray wins uniquely. The axis cases are unique. Thus the medial set is exactly as stated; its distance to the rays is \(a\), tending to zero. ∎

The origin has unique projection despite belonging to the cut-locus closure. Across a positive bisector point the projection limits are distinct.

### Theorem 4.5 — Parallel lines

For \(A=\{(x,g/2):x\in\mathbb R\}\cup\{(x,-g/2):x\in\mathbb R\}\), \(g>0\),

\[
M_A=K_A=\{(x,0):x\in\mathbb R\},\qquad
\operatorname{reach}(A)=g/2.
\]

**Proof.** The projections are \((x,g/2)\), \((x,-g/2)\), with squared-distance difference \((y-g/2)^2-(y+g/2)^2=-2gy\). The upper line wins above zero, the lower below, and both on zero. This medial line has distance \(g/2\), and its two projection limits differ by \((0,g)\). ∎

## 5. Reach does not imply monotonicity

Even the line has infinite reach, while pointer \(u(s)=(\sin s,0)\) projects to a nonmonotone horizontal coordinate on \([0,\pi]\). A positive reach cannot imply monotonicity for arbitrary pointer paths.

### Theorem 5.1 — Exact derivative and sufficient direction

Let \(\gamma\) be a \(C^2\) regular curve. Suppose a differentiable pointer path has a unique nearest parameter \(t(s)\), interior to its interval and continuous locally. A homeomorphism from the parameter interval onto the closed image ensures this continuity by Theorem 3.1. At a point where

\[
D=\|\gamma'(t)\|^2-(u-\gamma(t))\cdot\gamma''(t)>0,
\]

this parameter is locally differentiable and

\[
\boxed{t'(s)=\frac{u'(s)\cdot\gamma'(t)}
{\|\gamma'(t)\|^2-(u-\gamma(t))\cdot\gamma''(t)}.}
\]

A nonnegative numerator therefore suffices for a nondecreasing parameter on an interval satisfying the hypotheses.

**Proof.** The interior first-order condition is \((\gamma(t)-u)\cdot\gamma'(t)=0\). Its partial derivative with respect to \(t\) is \(D\), so the implicit function theorem applies. Differentiating along the path gives \(Dt'-u'\cdot\gamma'=0\). ∎

For arclength parameterization with \(\|\gamma''\|\leq K\), distance at most \(r\), and \(rK<1\), the bound \(D\geq1-rK>0\) follows by Cauchy--Schwarz. Together with \(r<\operatorname{reach}(A)\) and a continuous parameter inverse, this supplies sufficient geometric hypotheses for the derivative criterion. It does not assume all unique minima are nondegenerate.

For the parabola,

\[
t'=\frac{x'+2ty'}{1+6t^2-2y}.
\]

The denominator is positive at each unique minimum except the focal endpoint: for \(x\ne0\), the stationary equation gives \(2t^2+1-2y=x/t>0\), and the denominator adds \(4t^2\); at \(x=0,y<1/2\) it is \(1-2y\). Thus \(x'+2ty'\geq0\) suffices. For a circle the derivative of a continuously lifted angle is

\[
\theta'=\frac{(u-c)_x u'_y-(u-c)_y u'_x}{\|u-c\|^2}.
\]

Its sign is an extra directional condition. A segment parameter is a clamp of the pointer's scalar coordinate along the segment and is nondecreasing when that coordinate is nondecreasing.

## 6. Reversibility depends on the gesture context

### Theorem 6.1 — Fixed-context reversal

For a deterministic selector \(D_G\) depending only on fixed \(G\) and current pointer, let \(v(s)=D_G(u(s))\). The reverse pointer path selects \(v(1-s)\) exactly.

**Proof.** Substitute \(u(1-s)\) into the same function: \(D_G(u(1-s))=v(1-s)\). This also covers ties when the same rule is retained. ∎

If the initial state is a target and is uniquely selected initially, returning to that pointer restores it during the fixed gesture. This does not assert continuity of a finite selector across cell boundaries.

After a commit, returning to old pointer \(u_0\) restores state \(x\) independently of ties exactly when \(x\) is a target of the new context and is its unique nearest minimizer at \(u_0\). With stable injective anchors, a legal reverse transition and return to \(p_h(x)\) suffice. Reversing the entire preview path also requires the two context selectors to agree on every pointer of the trace, with compatible handle identity and offsets.

Separation does not establish these conditions. Take anchors \(A=0,B=1,C=2\), targets \(\{A,B\}\) at \(A\), and targets \(\{B,C\}\) at \(B\). Dragging from zero to one commits \(B\); recomputing its targets and returning to zero selects \(B\), since \(A\) is no longer legal. Both nontrivial target sets are separated.

Hysteresis changes the premise. For example, retain \(A\) until \(u>1\) and retain \(B\) until \(u<-1\). Starting in \(A\) at zero, moving to two and back to zero ends in \(B\). The rule depends on history, so Theorem 6.1 does not apply.

## 7. Covering obstruction and exact memory requirement

On the complex unit circle, let \(p_k:S^1\to S^1\), \(p_k(z)=z^k\), with integer \(k\geq2\).

### Lemma 7.1 — Argument lifting along an interval

Every continuous \(w:[0,1]\to S^1\) has a unique continuous real argument after one initial argument is specified.

**Proof.** Each circle point has an open arc with a continuous argument. Compactness and uniform continuity permit a finite subdivision of the path interval such that each subinterval's image lies in such an arc. Choose the first branch to match the initial argument; add a multiple of \(2\pi\) on each subsequent arc to match the preceding endpoint. Two resulting arguments differ by a continuous function valued in \(2\pi\mathbb Z\), hence by a constant, which is zero initially. ∎

### Theorem 7.2 — No continuous memoryless section

There is no continuous \(s:S^1\to S^1\) with \(p_k\circ s=\operatorname{id}\).

**Proof.** Lift an argument \(\phi(\theta)\) of \(s(e^{i\theta})\) over \(0\leq\theta\leq2\pi\). The section equation makes \(k\phi(\theta)-\theta\) a continuous function valued in \(2\pi\mathbb Z\), hence constant. Therefore \(\phi(2\pi)-\phi(0)=2\pi/k\). Equal endpoint inputs give equal outputs, whose arguments must differ by an integer multiple of \(2\pi\). This contradicts \(k\geq2\). ∎

### Theorem 7.3 — An initial lift and path memory suffice

For any continuous base path \(w\) and chosen \(z_0\) with \(z_0^k=w(0)\), there is exactly one continuous lift with initial value \(z_0\).

**Proof.** If \(\theta\) is an argument of \(w\), set

\[
z(s)=z_0\exp\!\left(i\frac{\theta(s)-\theta(0)}{k}\right).
\]

This has the required power and initial value. The ratio of any two lifts is a continuous function valued in the finite set of \(k\)th roots of unity. Its initial value one forces it to remain one. ∎

One positive base loop multiplies the lift by \(e^{2\pi i/k}\); \(k\) loops restore it. At a fixed base point, there are \(k\) semantic lift states. A deterministic decoder recovering every one from the present base point and auxiliary memory needs at least \(k\) distinguishable memory values at that base point, by the pigeonhole principle. A principal-angle chart plus a sheet index in \(\mathbb Z/k\mathbb Z\), updated at chart-boundary crossings, suffices. Thus \(k\) sheet values are necessary and sufficient in this precise sense; a fixed-width binary encoding needs \(\lceil\log_2 k\rceil\) bits.

The label is chart dependent: it jumps at a branch seam while the lifted point stays continuous. This does not give a global continuous identification with \(S^1\times\{0,\ldots,k-1\}\), which would contradict Theorem 7.2. Storing the current lifted point directly retains the same \(k\)-way distinction at a fixed base observation.

For the universal cover \(\mathbb R\to S^1\), \(\theta\mapsto e^{i\theta}\), each fibre has the distinct states \(\theta+2\pi n\). Arbitrarily many loops require an unbounded integer winding index when the semantic state is a real angle. Reduction modulo \(k\) suffices only for the finite cover.

**Sampling condition.** No finite set of base samples determines a lift for arbitrary intersample motion: insert any number of complete turns between identical samples. The samples remain unchanged while the lifted endpoint changes by the winding number, modulo \(k\) for a finite cover. If it is known that every actual unwrapped angle increment is strictly between \(-\pi\) and \(\pi\), the principal argument of each sample ratio is that unique increment. Their sum reconstructs the sampled lift states. A known angular-speed bound \(L\) and intervals shorter than \(\pi/L\) suffice. Equality at \(\pi\) is ambiguous. This condition determines sampled lift states, not all intermediate movements; a sample count alone does not supply it.

## 8. Synchronized views and lifts

Let

\[
S=\{(x_1,\ldots,x_n)\in\prod_iX_i:C(x_1,\ldots,x_n)\}
\]

and let \(\pi_i:S\to X_i\) be coordinate projection. Fix permitted synchronized states \(E\subseteq S\) for a gesture and requested values \(B\subseteq X_i\), with \(\pi_i(E)\subseteq B\).

### Theorem 8.1 — Statewise synchronization

Every \(b\in B\) determines exactly one permitted synchronized state if and only if \(\pi_i|_E:E\to B\) is a bijection. Other panes then have determined values

\[
b\longmapsto\pi_j((\pi_i|_E)^{-1}(b)).
\]

**Proof.** Existence at every \(b\) is surjectivity; uniqueness is injectivity. Composition gives the other values. ∎

Exact finite fibre enumeration proves this statement for the supplied table. Size zero means impossible; size greater than one means ambiguous without additional retained state or policy. A topological bijection alone does not ensure continuous synchronization: the inverse must be continuous. A homeomorphism supplies that premise. A continuous bijection from a compact space to a Hausdorff space also suffices: images of closed subsets are compact and hence closed, so the inverse is continuous.

Coverings instead give unique **path** lifts after an initial synchronized state is chosen. To prove this, cover the path image by evenly covered neighborhoods and subdivide the compact path interval so each subpath lies in one. The initial state chooses one inverse branch on the first subpath; each endpoint chooses the branch on the next. These branches agree at endpoints and give a continuous lift. The same argument forces any competing lift with the same initial state to agree on each successive subpath. A covering of degree greater than one fails the statewise criterion. Arbitrary constraints need not give covering path lifting. Projection of \(S=\mathbb R^2\) onto the first coordinate admits many lifts of \(x(s)=s\) from \((0,0)\): any continuous second coordinate starting at zero works. For \(S=\{(x,y):y^2=x\}\), negative requested \(x\) has no lift, while \(x(s)=s\geq0\) from \((0,0)\) has the two continuous lifts \(y(s)=\pm\sqrt{s}\).

**History versus evaluated permutation.** Let \(W\) be words in swap generators and \(\operatorname{eval}:W\to S_n\) their evaluation. The empty word and the square of a transposition are distinct histories with equal evaluation. A view of the evaluated permutation cannot uniquely recover the history. Multiple permutation views can synchronize bijectively when the permutation itself is the semantic state. Exact-history synchronization additionally retains the history fibre. Mid-drag interpolation does not prove equality or unique recoverability of these state spaces; both the interpolation and retained semantic state must be specified.

## 9. Law absorption and target separation

Let \(\sim\) be a declared equivalence and \(q:X\to X/{\sim}\) its quotient map.

### Theorem 9.1 — Quotient-factorization obstruction

If an anchor factors as \(p_h=\bar p_h\circ q\), any distinct equivalent states in one legal target set have equal anchors and cannot both be uniquely reachable.

**Proof.** \(x\sim y\) implies \(q(x)=q(y)\), hence \(p_h(x)=p_h(y)\). Apply Theorem 2.1. ∎

Literal rendering factorization \(r=\bar r\circ q\), with a fixed extractor, suffices. If views are instead compared modulo native operations or geometric isomorphisms, the extractor must also be invariant under that equivalence; native equality does not automatically identify different screen coordinates.

If quotient classes are the intended states, equivalent representatives are not distinct targets and this obstruction disappears. A refinement such as a visible branch handle can distinguish representatives, but the refined observation no longer factors through that quotient.

### Theorem 9.2 — Transition descent

A function \(f:X\to X\) has a unique quotient function satisfying \(\bar f\circ q=q\circ f\) exactly when

\[
x\sim y\Longrightarrow f(x)\sim f(y).
\]

For nondeterministic successors with the same handle label defined invariantly on equivalent states, quotient successor sets are well defined exactly when

\[
x\sim y\Longrightarrow q[\operatorname{Next}_h(x)]
=q[\operatorname{Next}_h(y)].
\]

**Proof.** Necessity follows by evaluating a proposed quotient function or assignment at equal classes. For sufficiency, define its value at \([x]\) using a representative \(x\); the condition makes this independent of the representative. Surjectivity of \(q\) proves uniqueness. ∎

### Theorem 9.3 — Native boundary matchings

Fix two ordered boundary sets \(L=\{\ell_1,\ldots,\ell_n\}\) and \(R=\{r_1,\ldots,r_n\}\), with distinct vertices within each set and separately tagged left and right vertices. A selected wire substrate has exactly one oriented edge from every \(\ell_i\), exactly one incident edge at every \(r_j\), and no other wire endpoints. Crossings in its screen drawing are not graph junctions. These premises determine a unique permutation \(\sigma\) by \(\ell_i\mapsto r_{\sigma(i)}\).

Declare native composition to identify a first diagram's right vertex of index \(j\) with a second diagram's left vertex of index \(j\), then trace each resulting path and suppress its intermediate degree-two vertices. Intermediate stages have separate vertex tags before this identification. Declare the identity to pair equal boundary indices, and inverse to reverse the edge orientation while exchanging left and right boundary tags. These native operations satisfy associativity, left unit, right unit, and inverse laws on the selected abstract wire-path graphs modulo subdivisions.

**Proof.** A path in the composite of \(\sigma\) followed by \(\tau\) starts at index \(i\), passes through middle index \(\sigma(i)\), and ends at \(\tau(\sigma(i))\). Each stage is bijective, so exactly one path leaves and exactly one path arrives at each external boundary index. There are no closed paths because each edge advances one stage. Thus tracing gives precisely the matching for \(\tau\circ\sigma\). For three stages both bracketings send \(i\) to \(\upsilon(\tau(\sigma(i)))\); the untraced graphs differ only in which intermediate degree-two vertices have already been suppressed. This proves associativity under the declared equivalence. Identity adds an intermediate edge without changing either external endpoint, proving both units. The reversed matching sends \(\sigma(i)\) to \(i\), so either inverse composite traces to the equal-index matching. ∎

The checker establishes membership in this substrate by exact boundary incidence and bijectivity checks for the selected lines in every rendered state. The theorem then applies to all native composites of those certified matchings; it is not merely testing finitely many associativity equations. Its four law names do not imply four coordinate equalities of the whole UI. Auxiliary anchors, labels, and layout coordinates are outside this selected native substrate, and tracing equivalence is an equivalence of the abstract graph, not a claim that every intermediate bend remains at identical screen coordinates.

The finite `law_pairs` metric proves literal equality of precisely the declared render pairs. It does not prove Q56 ambient absorption, which additionally depends on native operations and a universal law. The native-operation claim remains separate from this finite equation score; boundary-matching membership is an independently checked premise for Theorem 9.3. A permutation disambiguation rail can preserve mathematical data without making wire composition, inverse, associativity, or unit laws into native graphical equalities.

## 10. Local coordinates, repaint bounds, and rewrites

Index persistent rendered records by \(J\), so \(R(x)=(R_j(x))_{j\in J}\). Record absence, if allowed, is an explicit distinguished value at that ID. The endpoint support of an edge \(e:x\to y\) is

\[
\operatorname{supp}(e)=\{j:R_j(x)\ne R_j(y)\}.
\]

A declared support \(A_e\) is correct when \(\operatorname{supp}(e)\subseteq A_e\), equivalently every coordinate indexed outside \(A_e\) is unchanged. Animation locality also keeps those coordinates fixed throughout the path. Spatial locality additionally constrains changed drawings and the grabbed handle to the declared screen region. Disjoint record IDs alone do not establish disjoint screen regions.

The executable repaint area is the exact area of the union of **old and new endpoint extents** of changed records. It is an endpoint redraw bound, not the union of all intermediate animation paint. A moving record can pass through points absent from both endpoint rectangles. Region certificates use convex regions enclosing the endpoint extents; those do bound the interpolated extents under the stated linear interpolation.

### Theorem 10.1 — Product square from disjoint supports

Suppose there is a legal semantic square

\[
x_{00}\xrightarrow{e}x_{10}\xrightarrow{f}x_{11},
\qquad x_{00}\xrightarrow{f}x_{01}\xrightarrow{e}x_{11}.
\]

Both \(e\) edges change only IDs in \(A\), both \(f\) edges only IDs in \(B\), and \(A\cap B=\varnothing\). Grouping coordinates by \(A,B,J\setminus(A\cup B)\), the renders then satisfy

\[
R_{00}=(a_0,b_0,c),\quad R_{10}=(a_1,b_0,c),
\quad R_{01}=(a_0,b_1,c),\quad R_{11}=(a_1,b_1,c).
\]

**Proof.** An \(f\) edge cannot change an \(A\) coordinate, and an \(e\) edge cannot change a \(B\) coordinate. Every edge preserves all remaining coordinates. These equalities give the displayed factorization. ∎

Semantic commutation is not inferred merely from equal rendered endpoints: the same mathematical join state and all four legal transitions are separate hypotheses.

### Theorem 10.2 — Independent interpolation and homotopy

Choose continuous fixed regional interpolants \(\alpha\) from \(a_0\) to \(a_1\) and \(\beta\) from \(b_0\) to \(b_1\), used identically on opposite edges. Suppose

\[
H(s,t)=(\alpha(s),\beta(t),c)
\]

is an admissible display for every \((s,t)\in[0,1]^2\). The two regional coordinate updates commute, preserve the complement exactly, and their two ordered edge paths are homotopic relative to endpoints. If the changed drawings and corresponding grabbed handles remain in disjoint regions \(U_A,U_B\), the drags are geometrically disjoint as well.

**Proof.** Replacing \(A\) coordinates by \(\alpha(s)\) and \(B\) coordinates by \(\beta(t)\) changes different tuple coordinates. Either order gives \(H(s,t)\); \(c\) remains fixed. Put

\[
p(v)=(\min(2v,1),\max(2v-1,0)),\quad
q(v)=(\max(2v-1,0),\min(2v,1)).
\]

These parameter paths traverse the two orders of the square's edges. The explicit homotopy

\[
K(\lambda,v)=H((1-\lambda)p(v)+\lambda q(v))
\]

stays in the square and fixes the endpoints. Region disjointness gives the final claim. ∎

Linear numeric interpolation gives fixed interpolants. If each endpoint extent lies in a convex region, interpolated extents stay there. For rectangular records, each interpolated corner is the same convex combination of corresponding endpoint corners. For line records, each interpolated endpoint is linear in time; coordinatewise, the minimum of the interpolated endpoints is at least the interpolation of their endpoint minima, and the maximum is at most the interpolation of their endpoint maxima. With linearly interpolated padding, the intermediate bounding rectangle is therefore a subset of the rectangle obtained by interpolating the old and new bounding rectangles. That larger rectangle lies in the convex region by its corner combinations. The checker also includes the action's handle extents in the region checks even when that handle is stationary. These are statements about declared extents, not measured font pixels. Changing a text label or drawing kind needs continuous treatment, such as crossfading, for a full visual-path homotopy; otherwise the theorem applies to interpolated geometric coordinates only.

**Overlapping critical pairs require a 2-cell.** A semantic join does not establish path homotopy in a constrained display space. Consider the terminating confluent diamond \(a\to b\to d\), \(a\to c\to d\). In \(Y=\mathbb R^2\setminus\{0\}\), put \(a=(1,0),b=(0,1),c=(0,-1),d=(-1,0)\), with the first derivation tracing the upper semicircle and the second the lower. The loop obtained by reversing the second after the first winds once around zero, so the paths are not homotopic with endpoints fixed.

To prove the obstruction, radially project a hypothetical homotopy to \(S^1\). Lemma 7.1 assigns each loop an integer winding, its argument change divided by \(2\pi\). Winding is homotopy invariant: sufficiently close loops have pointwise argument differences in \((-\pi,\pi)\), agreeing at endpoints, so their windings agree. Uniform continuity subdivides any homotopy into finitely many such close steps. The once-around loop has winding one; a path followed by its reverse has winding zero, a contradiction. Thus a critical-pair coherence certificate needs a filling 2-cell or hypotheses implying one. Unrestricted Euclidean display space permits linear interpolation between any two paths with the same endpoints; obstacles can invalidate that interpolation.

## 11. Exact finite spatial readers

Fix finite states \(E\), answers \(a:E\to A\), and a finite family \(T\) of total observations of unit cost. The executable observations are scalar rendered-record probes or fixed geometric predicates; they do not inspect answer bits or domain-model fields. On nonempty \(B\subseteq E\), let \(D(B)=0\) if the answer is constant, and otherwise

\[
D(B)=1+\min_{t\in T:\,t\text{ splits }B}
\max_{v\in t[B]}D(B\cap t^{-1}(v)).
\]

An empty minimum is infinity. Splitting means at least two nonempty fibres, so recursive subsets are proper.

### Theorem 11.1 — Exact Bellman depth

This recurrence equals minimum worst-case decision-tree depth for the task on \(B\). Adding spatial tests cannot increase it.

**Proof.** Induct on \(|B|\). Constant answers need no test. Otherwise a correct tree's root can be taken to split \(B\), since a non-splitting root can be removed. Its subtrees solve the task on its nonempty fibres; by induction their depths bound the tree below by the expression for that root. Minimizing yields a lower bound. Conversely, a minimizing root with optimal inductive subtrees attains any finite value of the recurrence. An alleged finite tree at an infinite value contradicts the lower-bound argument. Enlarging \(T\) enlarges the choices in a minimum. ∎

This certifies the explicit finite table. A universal semantic warrant for a spatial predicate additionally requires a proof that the predicate entails the task answer throughout the claimed semantic domain. Finite table agreement is not that universal implication.

### Theorem 11.2 — Universal permutation-reader warrants

Fix any \(n\geq2\). Write a permutation as the array \(p=(p_1,\ldots,p_n)\), where \(p_i\) is the token at position \(i\). For token \(j\), let \(\operatorname{pos}(j)=p^{-1}(j)-1\), its zero-based position. The task is the Boolean question \(p=\operatorname{id}\). These conventions distinguish a position-to-token permutation from its token-to-position inverse.

**Scalar lower and upper bounds.** Suppose the available observations are the individual horizontal coordinates of records `m_j`, of the form

\[
x_j=b+a\operatorname{pos}(j),\qquad a>0,
\]

with known constants \(a,b\). The exact worst-case identity-decision depth is \(n-1\).

**Proof.** A coordinate query reveals exactly the queried token's position. Query any \(n-1\) distinct tokens. If one has a nonidentity position, answer false; if all have their identity positions, the remaining token must have the remaining position by bijectivity, so answer true. This proves the upper bound.

For the lower bound, follow any deterministic adaptive decision tree on the identity permutation. After at most \(n-2\) distinct token queries, at least two tokens remain unqueried. Swapping just their positions produces a nonidentity permutation with exactly the same answers to every query made so far. Because the tree is adaptive only through those answers, it follows the same query path and cannot yet distinguish these two task answers. Thus its identity branch has depth at least \(n-1\); repeated queries cannot improve this bound. ∎

In the disclosed two-line and wiring layouts, \((b,a)=(100,100)\); in the matrix layout, \((b,a)=(100,80)\). The `summary` text record is absent from these three layouts and therefore supplies no applicable additional test. Thus this lower bound applies to their actual scalar-reader libraries. Rail variants move only handle records `h_j`, leaving `m_j` observations unchanged.

**Matrix warrant.** The matrix has marks

\[
m_j=(100+80\operatorname{pos}(j),\ 70+60(j-1)),
\]

and fixed reference points

\[
d_0=(100,70),\qquad
 d_1=(100+80(n-1),\ 70+60(n-1)).
\]

All marks and both references are collinear if and only if \(p=\operatorname{id}\).

**Proof.** Since \(n\geq2\), the two references are distinct and determine exactly the line

\[
\frac{y-70}{60}=\frac{x-100}{80}.
\]

Substitution of \(m_j\) gives \(j-1=\operatorname{pos}(j)\). All marks lie on that line exactly when every token has its identity position, equivalently \(p\) is the identity. ∎

**Wiring warrant.** Wire \(j\) is the straight segment from

\[
(100+100(j-1),65)\quad\text{to}\quad
(100+100\operatorname{pos}(j),235).
\]

Two wires have a proper interior crossing exactly when their endpoint orders are opposite. Consequently, there is no proper crossing among all wires if and only if \(p=\operatorname{id}\).

**Proof.** For \(j<k\), parameterize each segment by the common row parameter \(s\in[0,1]\), with vertical coordinate \(65+170s\). Their horizontal-coordinate difference is

\[
100\big((1-s)(j-k)+s(\operatorname{pos}(j)-\operatorname{pos}(k))\big).
\]

It is negative at \(s=0\) and nonzero at \(s=1\), because both endpoint orders are bijective. Its affine expression has a zero strictly between zero and one exactly when its terminal value is positive, namely when \(\operatorname{pos}(j)>\operatorname{pos}(k)\). That zero gives a proper interior crossing; an intersection requires equal vertical coordinates and hence this same parameter on both segments, so there are no other cases. Thus absence of crossings means \(\operatorname{pos}(1)<\cdots<\operatorname{pos}(n)\). A strictly increasing bijection from these tokens to \(\{0,\ldots,n-1\}\) is exactly \(\operatorname{pos}(j)=j-1\), proving the claim. ∎

Under the ordered-boundary convention of Theorem 9.3, the selected wire matching is \(\sigma=p^{-1}\), not \(p\). Tracing a diagram for \(p\) followed by one for \(q\) gives \(q^{-1}\circ p^{-1}=(p\circ q)^{-1}\), where \((p\circ q)(i)=p(q(i))\). This equation specifies the composition convention; the geometric laws concern these selected matchings.

The declared `collinear` call on the matrix records answers identity directly. The declared `any_crossing` call on the wire records answers its negation. In each case one spatial observation decides the task, and depth zero is impossible because both the identity and a transposition exist for every \(n\geq2\). The exact spatial-reader depth is therefore one, while the scalar depth is \(n-1\). The two-line library has neither applicable spatial call, so its depth remains \(n-1\).

These are universal semantic warrants for the stated layouts for every \(n\geq2\), in addition to the finite Bellman certificates for \(S_3\) and \(S_4\). The cost model charges each declared observation one unit. Evaluating a crossing predicate by checking all wire pairs can require quadratically many arithmetic comparisons; that implementation cost is not the observation-depth metric. Neither metric is asserted to measure human perception time or cognitive effort.

## 12. Pareto synthesis and scale

Let \(F\) be a finite disclosed candidate family and \(F_{\rm legal}\) its feasible subset. Give each objective its stated partial order, oriented so larger is better, and order objective tuples by the product order. Numeric coordinates use the usual order or its reverse; law sets use inclusion. Infinity uses the extended numeric order. An unavailable metric is not zero; comparability must follow the explicitly declared policy. Candidate \(s\) dominates \(r\) when it is at least as good in every coordinate and strictly better in one.

### Theorem 12.1 — Complete finite-family synthesis

Exact evaluation and all pairwise dominance comparisons return exactly the Pareto set. A nonempty feasible family has a nonempty Pareto set, and each candidate either belongs to it or is dominated by a Pareto candidate. Equal vectors do not strictly dominate one another.

**Proof.** The returned predicate is exactly absence of a dominator. From a dominated candidate move to a strict dominator. Strict dominance is transitive and irreflexive, so no candidate repeats. Finiteness forces termination at a nondominated candidate, which dominates the original by transitivity. Equality lacks a strict coordinate. ∎

The finite numeric objectives are separated-context count, minimum squared separation, endpoint repaint area, changed-record count, and finite reader depth. Two further objectives are the sets `observed_laws` and `ambient_law_ids`, independently ordered by inclusion. Their cardinalities are reported only as summaries. For example, a candidate observing only associativity and one observing only commutativity remain incomparable in that coordinate even if one has a better separation margin; replacing the two sets by their equal cardinality would lose that distinction. Continuous descriptor objectives are image reach and cover degree. Pareto optimality is relative to this disclosed family and these meanings, not all possible render maps or an unstated notion of visual quality.

For \(\lambda>0\), scaling anchors scales \(\delta\) by \(\lambda\), and

\[
P_{\lambda A}(\lambda u)=\lambda P_A(u),\qquad
\operatorname{reach}(\lambda A)=\lambda\operatorname{reach}(A).
\]

Indeed all competing distances scale by the same factor, preserving minimizers, and the reach definition then gives the equality. A family allowing every positive scale has no finite maximizer of a positive finite separation or reach alone. A viewport, normalization, scale penalty, or bounded enumerated family supplies a scale constraint. Boundedness by itself need not give attainment: the scales \(0<\lambda<1\) have no greatest positive separation. A finite candidate family needs no additional compactness hypothesis.

## 13. General semialgebraic characterization

The six analytic descriptors are not the boundary of the mathematical theory. A broader exact formulation is available for nonempty closed semialgebraic rendered sets; the executable checker does not implement a general quantifier-elimination backend.

Let \(\theta\) range over a semialgebraic parameter family. Let \(\Gamma_\theta(t,z)\) be a graph or incidence formula specified by polynomial equations and inequalities with rational or real algebraic coefficients. Its rendered image has membership formula

\[
A_\theta(z)\;\Longleftrightarrow\;\exists t\,\Gamma_\theta(t,z).
\]

Assume every permitted image is nonempty and closed. Both hypotheses can themselves be expressed in first-order real arithmetic: nonemptiness is \(\exists z\,A_\theta(z)\), and closedness is

\[
\forall z\left[
\big(\forall\varepsilon>0\;\exists a\,[A_\theta(a)\land\|a-z\|^2<\varepsilon^2]\big)
\Rightarrow A_\theta(z)\right].
\]

Define exact global-nearest and medial formulas by

\[
\begin{aligned}
\operatorname{Near}_\theta(u,p)
&\Longleftrightarrow A_\theta(p)\land
\forall z\,[A_\theta(z)\Rightarrow\|u-p\|^2\leq\|u-z\|^2],\\
\operatorname{Med}_\theta(u)
&\Longleftrightarrow\exists p,q\,[
\operatorname{Near}_\theta(u,p)\land\operatorname{Near}_\theta(u,q)
\land\|p-q\|^2>0].
\end{aligned}
\]

For real \(r\), set

\[
\begin{split}
\operatorname{LB}(\theta,r)\Longleftrightarrow r\geq0\ \land\
\forall u,p,q\;[&\operatorname{Near}_\theta(u,p)\land
\operatorname{Near}_\theta(u,q)\land\|p-q\|^2>0\\
&\Rightarrow\|u-p\|^2\geq r^2].
\end{split}
\]

### Theorem 13.1 — Exact reach and medial formulas

Under the closed, nonempty premise, \(\operatorname{LB}(\theta,r)\) holds exactly when \(0\leq r\leq\operatorname{reach}(A_\theta)\). The finite reach graph is

\[
\operatorname{FiniteReach}(\theta,r)
\Longleftrightarrow\operatorname{LB}(\theta,r)\land
\forall s>r\,\neg\operatorname{LB}(\theta,s),
\]

and infinite reach is expressed by \(\forall r\geq0\,\operatorname{LB}(\theta,r)\). The cut-locus closure has formula

\[
\operatorname{Cut}_\theta(u)\Longleftrightarrow
\forall\varepsilon>0\;\exists v\,[\operatorname{Med}_\theta(v)
\land\|u-v\|^2<\varepsilon^2].
\]

**Proof.** The nearest formula compares against every feasible point, so it describes global rather than merely stationary minima. Closedness and nonemptiness provide at least one such minimum for every pointer by Theorem 3.1. The medial formula states exactly that two distinct minima exist. The lower-bound formula states that no medial pointer has distance less than \(r\), which is equivalent to \(r\leq\operatorname{reach}\) by Theorem 3.1. The finite and infinite formulas specify its maximum allowed radius or its unboundedness. The closure formula is precisely the metric definition of closure. ∎

Notice the non-strict inequality \(\|u-p\|^2\geq r^2\): the certified tube uses strict distance below \(r\). Requiring unique projection at distance exactly \(r\) would wrongly exclude the circle's exact reach.

Quantifier elimination for real closed fields transforms each displayed first-order formula into an equivalent finite Boolean combination of polynomial sign conditions [T51; C75]. Thus it gives an exact general procedure for these semialgebraic medial sets, cut-locus closures, reach bounds, and parameter conditions. With specified algebraic parameters, a finite reach is algebraic: a one-variable quantifier-free formula with algebraic coefficients changes truth only at roots of its finitely many polynomials, so a finite endpoint of its allowed-radius interval is algebraic. Unboundedness is decidable by the corresponding quantified formula.

For synthesis over a semialgebraic family, let \(\operatorname{Legal}(\theta)\) state the parameter constraints. The achievable lower-bound radii satisfy

\[
\operatorname{Ach}(r)\Longleftrightarrow
\exists\theta\,[\operatorname{Legal}(\theta)\land\operatorname{LB}(\theta,r)].
\]

Quantifier elimination computes this subset of the real line. It distinguishes an attained finite maximum, a finite unattained supremum, and unboundedness. A proposed maximum \(r_*\) is checked by \(\operatorname{Ach}(r_*)\) and \(\forall s>r_*\,\neg\operatorname{Ach}(s)\); an unattained supremum instead satisfies

\[
\neg\operatorname{Ach}(r_*)\land
\forall s<r_*\;\exists t>s\,\operatorname{Ach}(t)
\land\forall t\,[\operatorname{Ach}(t)\Rightarrow t\leq r_*].
\]

Other semialgebraically specified objectives and the Pareto dominance predicate can be quantified in the same way. This is a decision-procedure statement, not a claim of practical running time or of an implemented general CAD solver in this artifact.

Compact parameter domains alone do not justify an optimality claim for an arbitrary supplied parameter-to-set rule. Sufficient conditions are a compact feasible parameter set and an upper-semicontinuous real objective; alternatively, a nonempty closed bounded achievable parameter-and-objective relation suffices. For the first condition, take a maximizing sequence, pass to a convergent parameter subsequence, and use upper semicontinuity to show that its limiting objective is at least the supremum. For the second, compactness yields a convergent subsequence of pairs whose objective coordinates approach the supremum; closedness retains the limiting pair. These closure conditions must be established, not inferred from the word “reach.” Reach need not vary continuously: circles of radius \(t>0\) converge to a singleton as \(t\to0\), with reaches \(t\) tending to zero, while the singleton has infinite reach. Empty families and unbounded objectives are reported separately.

## 14. Limits for arbitrary computable renderers

The exact rational and algebraic cases above do not imply a decision procedure for all supplied rendering programs.

### Theorem 14.1 — Total computable-function equality is undecidable

No total algorithm decides whether an arbitrary total computable \(f:\mathbb N\to\{0,1\}\) is identically zero.

**Proof.** Given a program \(e\) and input, define \(f_e(n)=1\) if the computation halts within \(n\) steps, and zero otherwise. This is total because each query simulates finitely many steps. It is identically zero exactly when \(e\) never halts. An equality decider would decide halting by negating its answer, contradicting the halting theorem [T36]. ∎

The needed undecidability premise has the diagonal proof: if total \(H(p,x)\) decided whether program \(p\) halts on input \(x\), construct \(D(p)\) that loops when \(H(p,p)\) says halt and halts otherwise. Applying \(H\) to \(D\) on its own description contradicts either answer.

### Corollary 14.2 — Two computable-real anchors suffice for undecidability

A computable real can be supplied by a total program that returns, on input \(n\), a rational approximation with error at most \(2^{-n}\). No total algorithm decides equality of all such reals, hence none decides every anchor collision for arbitrary computable-real renderers.

**Proof.** For a program \(e\), let

\[
a_e=\begin{cases}
2^{-T},&e\text{ first halts at step }T\geq1,\\
0,&e\text{ never halts}.
\end{cases}
\]

To approximate it at precision \(n\), simulate \(n\) steps and return \(2^{-T}\) if it halted by then, otherwise zero. Any later halt has \(T\geq n+1\), so the error is at most \(2^{-(n+1)}\). This is a uniform total approximation program. Distinct target states with anchors \((0,0)\) and \((a_e,0)\) collide exactly when \(e\) never halts. A universal exact collision decision would decide halting. ∎

This bounds the admissible input language; it does not justify omitting any supported case. The executable contract commits to finite rational data and the stated analytic descriptors. Unsupported descriptors or uncertified assertions must be rejected rather than silently treated as exact floating-point approximations.

## References and boundaries

* **[D2]** Joshua Horowitz, Andrew Blinn, and Jeffrey Heer, *Declarative Dragging*, UIST 2026. [DOI 10.1145/3830398.3830556](https://doi.org/10.1145/3830398.3830556); [authors' final PDF](https://declarative-dragging.github.io/D2.pdf), especially §§3 and 5. Used for the interaction model's provenance.
* **[F59]** Herbert Federer, *Curvature Measures*, Transactions of the American Mathematical Society 93 (1959), 418–491, §4.1. [DOI 10.2307/1993504](https://doi.org/10.2307/1993504); [original paper scan](https://static1.squarespace.com/static/5cb91b1c70468025fd21e98b/t/5d37d6d2e6603300016d83dc/1563940577696/federer-curvature-measures-transAMS-1959.pdf). Used for reach terminology; the required projection and example claims are proved above.
* **[T51]** Alfred Tarski, *A Decision Method for Elementary Algebra and Geometry*, revised edition, University of California Press (1951). [Publisher](https://www.ucpress.edu/books/a-decision-method-for-elementary-algebra-and-geometry/epub-pdf). Used for effective quantifier elimination and decidability of real closed fields.
* **[C75]** George E. Collins, *Quantifier elimination for real closed fields by cylindrical algebraic decomposition*, Automata Theory and Formal Languages, LNCS 33 (1975), 134–183. [Primary publisher and DOI](https://link.springer.com/chapter/10.1007/3-540-07407-4_17). An algorithmic quantifier-elimination reference; this artifact does not implement general CAD.
* **[T36]** A. M. Turing, *On Computable Numbers, with an Application to the Entscheidungsproblem*, received 1936, Proceedings of the London Mathematical Society s2-42 (1937), 230–265. [DOI 10.1112/plms/s2-42.1.230](https://doi.org/10.1112/plms/s2-42.1.230); [paper scan](https://cs.stanford.edu/people/trevisan/cs172-07/turing36.pdf). The required reduction and diagonal argument are also provided here.
* **Q56/Q58.** The supplied question pins the [Q56 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) and [Q58 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md). Finite observed equations, native-operation laws, finite reader-table correctness, and universal semantic warrants are distinguished above.

No argument above chooses the post-freeze transfer system. The theorems apply to every input satisfying their explicit premises.
