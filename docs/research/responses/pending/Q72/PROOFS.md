# Q72 — Exact model, proofs, and obstruction theorems

This document proves the guarantees that a hybrid dragging implementation can support. It also records guarantees that are mutually incompatible. A successful finite replay is evidence about that replay; the quantified statements below rest on the stated proofs and hypotheses.

The executable schema is `SCHEMA.md`. Its implemented scope is rational polynomial predicates, exact rational samples, entire affine path segments, a finite catalogue of proposed piecewise-affine motions, sampled atomic hysteresis, and explicitly supplied corner actions. It does not compute a global cylindrical algebraic decomposition or solve unrestricted motion planning. The general existence results below do not imply that these algorithms have been implemented.

## 1. Model and meanings of the six operations

Let

\[
B=\prod_{j=1}^d[a_j,b_j],\qquad a_j,b_j\in\mathbb Q,\quad a_j<b_j,
\]

and let \(X\subseteq B\) be the admissible parameter set. In the executable schema, the bounds give the parameter domain; additional restrictions must be stated as checked invariants or guards. Let \(w_1,\ldots,w_m\in\mathbb Q[u_1,\ldots,u_d]\) be the supplied predicates. Define the exact sign vector

\[
\sigma(u)=(\operatorname{sgn}w_1(u),\ldots,\operatorname{sgn}w_m(u))
\in\{-1,0,1\}^m.
\]

A discrete fact state \(q(u)\) is a declared finite Boolean function of \(\sigma(u)\). The schema specifies that function by named guards. This is a definition of the supplied mathematical state, rather than an inference of domain semantics from a title such as “Delaunay.”

For nonzero, nonconstant predicates, put \(W_i=X\cap\{w_i=0\}\). A **chamber** is a connected component of \(\operatorname{int}(X)\setminus\bigcup_i W_i\). A **sign region** is a set on which \(\sigma\) has one specified value. These notions are different. A polynomial may also vanish on a set of codimension greater than one; the word “wall” in an input field does not prove the codimension. An identically zero predicate denotes the entire parameter domain and cannot be treated as an isolated crossing wall.

These ambient chamber and ball claims concern the full-dimensional regular part. On a specified lower-dimensional smooth stratum, chambers use that stratum's relative topology and clearance uses its declared coordinates or metric. The executable kernel does not derive such stratum charts or a complete stratification.

There are four separate state variables:

1. The current parameter \(u\) and exact fact state \(q(u)\).
2. The hysteresis memory \(h\), which can differ from \(\sigma(u)\).
3. A branch register \(b\), when path transport distinguishes several states above the same \(u\).
4. An animation parameter \(\tau\) and displayed geometry \(y\).

Equality of any two of these variables requires an explicit relation. In particular, the retained fact state \(q(h)\) need not be the exact state \(q(u)\).

The finite vocabulary has the following proof obligations.

| Operation | Exact meaning | Required evidence |
|---|---|---|
| `chamber_leaf` | Evaluate a continuous geometry map on a certified parameter region and interpret its fact state. | Predicate signs on that region; all declared geometry invariants. |
| `wall_transition` | Change the exact fact state at an active predicate event. | The polynomial identity, the event parameter, its adjacent signs, and the active-state guard. |
| `between_homotopy` | Follow a stated continuous path from one specified endpoint to another. | Endpoint agreement and invariants for every path parameter. The name does not prove a homotopy between two entire paths. |
| `hysteresis_band` | Retain a previous mode until declared scalar thresholds permit an update. | A state-machine definition, units, and a noise or temporal hypothesis for each anti-chatter claim. |
| `branch_switch` | Apply specified path transport to the branch register. | Invertibility when groupoid transport is claimed, and the relevant path relations. |
| `floating_anchor` | Relate pointer coordinates and mathematical coordinates through an explicit anchor or offset. | The relation itself and any bounds asserted about it. An anchor cannot manufacture an invariant-preserving path that does not exist. |

An animation is a legal mathematical intermediate state only if its displayed geometry belongs to the declared invariant set and satisfies its interpretation relation. A visually smooth crossfade, an extra marker, or a temporary edge has no such status merely because it is rendered.

## 2. Chamber soundness, clearance, and exact events

### Theorem 2.1 — Signs are constant on each chamber

Every nonzero polynomial \(w_i\) has constant nonzero sign on a chamber. An identically zero predicate has the constant label zero. Consequently every sign-defined fact is constant there.

**Proof.** The continuous image of a connected set is connected. A connected subset of \(\mathbb R\setminus\{0\}\) lies entirely in either \((-∞,0)\) or \((0,∞)\). Apply this to each \(w_i\), then evaluate the finite Boolean guards. \(\square\)

The converse is false. For \(w(x)=x^2-1\), the positive sign region is
\((-∞,-1)\cup(1,∞)\), with two connected components. Thus a sign vector, a rational witness, and a fact label do not certify one global chamber.

A finite rational semialgebraic specification admits a finite sign-invariant decomposition, and its connected components can be computed by real algebraic algorithms. This is a general existence/algorithmic result, not a property of point sampling; see [R1]–[R3]. The local certificates used here avoid any claim that all such components were enumerated.

### Theorem 2.2 — An exact local clearance certificate

Write \(w(u)=\sum_\alpha c_\alpha u^\alpha\), and set

\[
R_j=\max(|a_j|,|b_j|),\qquad
M_j=\sum_{\alpha_j>0}|c_\alpha|\alpha_j
R_j^{\alpha_j-1}\prod_{k\ne j}R_k^{\alpha_k},\qquad
L=\sum_j M_j.
\]

Then, for \(u,v\in B\),

\[
|w(u)-w(v)|\le L\|u-v\|_\infty.
\]

Suppose \(u_0\in X\cap\operatorname{int}B\), every nonconstant wall predicate is nonzero at \(u_0\), and any additional admissibility predicates have also been included among those whose signs are being preserved. Define

\[
\rho=\min\left(
\min_j\{u_{0j}-a_j,b_j-u_{0j}\},
\min_{i:L_i>0}\frac{|w_i(u_0)|}{L_i}
\right).
\]

Nonzero constant predicates impose no restriction. The open \(L^\infty\) ball of radius \(\rho>0\) around \(u_0\) lies in the same chamber. Its closed ball of radius \(\rho/2\) has strict wall separation, with \(|w_i|\ge |w_i(u_0)|/2\).

**Proof.** The coefficient formula bounds \(|\partial_jw|\) on \(B\). Integrate the gradient along the segment from \(u\) to \(v\), which lies in the convex set \(B\), and use
\(|\nabla w\cdot(v-u)|\le\sum_j|\partial_jw|\|v-u\|_\infty\).
For distance less than \(|w_i(u_0)|/L_i\), the value cannot reach zero. The bounds keep the ball in \(\operatorname{int}B\). The ball is connected, so it lies in one connected component of the wall complement. The half-radius estimate follows from the same inequality. \(\square\)

The output is a certified lower bound on clearance. It is not an exact minimum distance and need not be the largest possible ball. A point on a bound or a wall has no positive certificate of this particular full-dimensional form.

### Theorem 2.3 — Pointwise and uniform clearance have different hypotheses

Every point of an open chamber has positive local clearance. A compact set \(K\) disjoint from the closed forbidden set \(F\) has a uniform positive clearance:

\[
\operatorname{dist}(K,F)>0.
\]

A whole open chamber need not have a positive infimum clearance.

**Proof.** The first statement is the definition of openness, or follows from Theorem 2.2 on a bounded neighborhood. The distance function \(x\mapsto\operatorname{dist}(x,F)\) is continuous and positive on \(K\); its minimum is attained and is positive. For the last claim take \(C=(0,1)\) and \(F=\{0,1\}\). The distance at \(x\) is \(\min(x,1-x)>0\), whereas its infimum over \(C\) is zero. \(\square\)

No amount of finite sampling turns the last infimum into a positive number.

### Theorem 2.4 — Whole-segment wall detection is a univariate problem

For a rational affine segment \(u(t)=a+t(b-a)\), \(0\le t\le1\), each restriction
\(p_i(t)=w_i(u(t))\) is a rational univariate polynomial. Its complete zero set on the segment is exactly one of:

1. Every \(t\in[0,1]\), when \(p_i\equiv0\).
2. A finite set of real algebraic numbers, when \(p_i\not\equiv0\).

In the second case, rational isolating intervals and exact endpoint tests permit complete event detection, including irrational roots, multiple roots, and endpoint roots. A sign crossing occurs at a root of odd multiplicity; a root of even multiplicity is a contact without a sign reversal. When several predicates vanish at the same parameter, the event is simultaneous rather than an arbitrary ordering of nearby floating approximations.

**Proof.** Polynomial substitution preserves rational coefficients. A nonzero univariate polynomial has finitely many roots. Divide it by the greatest common divisor with its derivative to obtain a square-free polynomial \(q\). Its Sturm sequence starts with \(q,q'\) and continues with negative Euclidean remainders.

At a root of an intermediate sequence polynomial, the neighboring sequence values have opposite signs, so the number of sign variations does not change when crossing that root. At a root of \(q\), square-freeness gives \(q'\ne0\); as the parameter increases, the first pair changes from opposite signs to equal signs. The variation count decreases by one. Thus the difference of endpoint variation counts equals the number of distinct roots between endpoints that are not roots themselves. Endpoint roots are tested and counted separately.

Repeated rational subdivision eventually separates distinct roots because their finite set has positive pairwise separation. A root that is a subdivision endpoint is handled exactly rather than ignored. Square-free factorization or the derivative orders determines multiplicity. Locally, \(p(t)=(t-r)^k g(t)\) with \(g(r)\ne0\), so a sign reversal occurs exactly when \(k\) is odd. Common roots of several rational polynomials are detected by their greatest common divisors; refinement separates distinct roots. The identically zero case must be recognized before attempting isolation. \(\square\)

This proof concerns the stated affine segment. Two sampled endpoints do not determine the actual intervening human pointer path unless the input contract chooses that segment. For example, \(p(t)=(t-1/3)(t-2/3)\) is positive at both endpoints and crosses zero twice.

### Theorem 2.5 — Candidate zeros and active transitions differ

A zero predicate is an active transition only when the specified interpretation changes across that event and the accompanying mode guard is true.

**Proof.** A fact is a Boolean function of signs. Changing a sign that is irrelevant under its current guard leaves every fact unchanged. This directly yields a zero event without a state transition. For an LP, equality of the objective values of two suboptimal vertices is such an event. For a triangulation, cocircularity of a quadruple that is not the two triangles adjacent to a current edge need not prescribe a flip of that edge. \(\square\)

A declarative input may use auxiliary predicates in guards. Calling every auxiliary equality an obligatory flip is unsound.

## 3. Scale-aware hysteresis and the fidelity trade-off

### 3.1 Scalar scores and their units

Each wall has a positive rational scale \(S_i\), and its normalized scalar is

\[
s_i(u)=w_i(u)/S_i,\qquad K_i=L_i/S_i.
\]

The scalar \(s_i\) is \(K_i\)-Lipschitz on \(B\) in the \(L^\infty\) norm. It is not necessarily signed distance. Replacing \(w_i\) by \(a w_i\), \(a>0\), preserves every assertion about \(s_i\) only if \(S_i\) is replaced by \(aS_i\). A negative multiplier also reverses the sign convention and its guards. A threshold on an unnormalized determinant has determinant units, not pixel or coordinate units.

A pointer error \(\|\widetilde u-u\|_\infty\le\varepsilon\), with both points in \(B\), causes scalar error at most \(K_i\varepsilon\). Therefore a sufficient physical jitter condition is
\(K_i\varepsilon<\eta\), not merely \(\varepsilon<\eta\), unless \(K_i\le1\) has been certified.

### Theorem 3.1 — Schmitt thresholds suppress fixed-amplitude jitter

Fix \(\eta>0\). A two-state latch changes \(-\to+\) only at \(s\ge\eta\), changes \(+\to-\) only at \(s\le-\eta\), and otherwise retains its value.

If all observed scalar values have diameter less than \(2\eta\), the latch changes at most once. In particular, if \(|s(t)-s_*|\le\delta<\eta\) for a fixed \(s_*\), it cannot alternate indefinitely. If \(s_*=0\), it never changes after initialization.

**Proof.** Two successive changes in opposite directions require an observed value at least \(\eta\) and another at most \(-\eta\), whose difference is at least \(2\eta\). A set of smaller diameter cannot supply both. The fixed-center hypothesis gives diameter at most \(2\delta<2\eta\). If the center is zero, neither threshold is reached. \(\square\)

“Every successive sample moves by less than \(\eta\)” is a different hypothesis and does not imply this theorem: many small steps can traverse the full band repeatedly. A moving nominal pointer also requires a temporal hypothesis.

### Theorem 3.2 — Variation and dwell bounds

Let \(N\) be the number of scalar latch changes over an interval, excluding no-op updates. If the observed score has total variation \(V\), then

\[
N\le1+\left\lfloor\frac{V}{2\eta}\right\rfloor.
\]

If the observation is \(s=z+e\), with \(|e|\le\delta<\eta\) and the nominal scalar \(z\) has total variation \(V_z\), then

\[
N\le1+\left\lfloor\frac{V_z}{2(\eta-\delta)}\right\rfloor.
\]

If additionally \(z\) is \(M\)-Lipschitz in time, successive opposite threshold changes are separated by at least \(2(\eta-\delta)/M\) when \(M>0\). Without observation error, a pointer speed bound \(\|\dot u\|_\infty\le v\) gives \(M\le K_i v\).

**Proof.** List the change times \(t_1<\cdots<t_N\). Consecutive changes alternate sign. Their observed scores differ by at least \(2\eta\), and their nominal scores differ by at least \(2\eta-2\delta\). The definition of total variation bounds the sum of these \(N-1\) changes. The Lipschitz inequality then gives the time separation. \(\square\)

These are sufficient quantitative assumptions. They are not logically necessary for finite switching. A score continuous on a closed finite interval is uniformly continuous, so the fixed separation \(2\eta\) itself yields some positive dwell and finitely many changes there. Continuity only on \([0,T)\) does not suffice: \(2\eta\sin(1/(T-t))\) reaches both thresholds infinitely many times before \(T\), without a continuous extension to \(T\).

The pointer itself can supply the variation hypothesis: the Lipschitz bound of Section 3.1 implies
\(\operatorname{TV}(s_i\circ u)\le K_i\operatorname{TV}_\infty(u)\), by applying it to each increment in every partition and taking the supremum.

### 3.2 The implemented atomic vector latch

Independent sign latches can yield a sign vector that no parameter realizes. Take \((w_1,w_2,w_3)=(x,y,x+y)\), threshold \(\eta=1\), and independently retain signs. Starting at \((-2,-2)\), move successively to \((2,-3)\), \((-1/2,-3)\), and \((-1/2,1)\). The retained signs are then \((+,+,-)\), although \(x>0\) and \(y>0\) imply \(x+y>0\).

The executable contract therefore initializes \(h_0=\sigma(u_0)\) and uses the following update for each later sample:

1. If any actual sign is zero, retain \(h\).
2. Otherwise form \(D=\{i:\sigma_i(u)\ne h_i\}\).
3. Replace the entire vector by \(\sigma(u)\) only if \(|s_i(u)|\ge\eta\) for every \(i\in D\).

When \(D\) is empty, there is no state change. An initial zero sign remains an explicitly reported stratum value until an eligible atomic update.

### Theorem 3.3 — Atomic-latch consistency and anti-chatter

Every retained vector equals the actual vector at a previous sample. If \(N_i\) counts changes of coordinate \(i\), and \(N_{\mathrm{atom}}\) counts changed atomic updates, then

\[
N_{\mathrm{atom}}\le\sum_i N_i
\le m+\sum_i\left\lfloor\frac{\operatorname{TV}(s_i)}{2\eta}\right\rfloor.
\]

Under scalar error bounds \(\delta_i<\eta\), replace each denominator by \(2(\eta-\delta_i)\) and use the variation of the corresponding nominal scalar. If the observations of each scalar have diameter less than \(2\eta\), there are at most \(m\) changed atomic updates in total.

**Proof.** Initially the assertion about the retained vector holds by definition. An update either preserves it or copies an actual vector, so induction proves consistency. Every changed atomic update changes at least one coordinate. After its first change, every later change of a coordinate alternates between nonzero signs, and the threshold at each such change has the sign of the new coordinate. The scalar proof of Theorem 3.2 therefore applies, including an initial change from zero. Sum the coordinate bounds. Under the diameter hypothesis, each coordinate changes at most once. \(\square\)

Atomic consistency does not imply bounded lag for each wall. For \((w_1,w_2)=(x,y)\), start with retained signs \((-,-)\), move \(y\) to \(0<\varepsilon<\eta\) while \(x<0\), and then send \(x\) arbitrarily far positive while holding \(y=\varepsilon\). Both signs differ from memory, but the second threshold prevents every update. Thus the atomic latch can stall indefinitely. This is a precise boundary of the implemented contract.

For the error-free atomic latch, if all scores are \(M_i\)-Lipschitz in time, distinct accepted updates are separated by at least \(\eta/\max_iM_i\): at some changed coordinate, the score at the preceding accepted sample has the opposite sign or is zero, and its new magnitude is at least \(\eta\). The larger \(2\eta/M_i\) bound concerns successive flips of the same coordinate. A sampled trace without timestamps proves no numerical real-time dwell bound.

### Theorem 3.4 — Exact sign fidelity and positive hysteresis are incompatible

Suppose two exact states on the two sides of \(s=0\) are distinct. A latch initialized to the negative state and required to retain that state while \(-\eta<s<\eta\), with \(\eta>0\), cannot equal the exact state for every parameter off the wall.

**Proof.** Move continuously from a negative score to any \(s\in(0,\eta)\). Exact fidelity requires the positive state, while the hysteresis rule retains the negative state. \(\square\)

Moreover, exact zero-width sign tracking cannot promise finitely many changes for all bounded-speed finite-variation inputs on a finite interval. For \(0\le t<1\), set

\[
u(t)=(1-t)^2\sin\frac1{1-t},\qquad u(1)=0.
\]

Its derivative on \([0,1)\) has magnitude at most \(3\), so it is Lipschitz and has finite variation. Its sign changes infinitely many times as \(t\uparrow1\). An exact nonzero-sign label must change at each of those sign changes.

The permissible choices are explicit: retain exact state and allow its genuine event rate; retain delayed memory and label it as delayed; or restrict admissible pointer paths. Displaying exact facts and delayed memory separately is consistent with all three theorems.

### Theorem 3.5 — A lag estimate requires transversality

Consider an isolated scalar wall, with no other condition blocking its latch. Suppose the exact crossing is at \(t_0\), \(s(t_0)=0\), and \(ds/dt\ge\mu>0\) until the positive threshold is reached. The threshold is reached no later than \(t_0+\eta/\mu\). If pointer speed is at most \(v\), the traveled distance during this delay is at most \(v\eta/\mu\).

**Proof.** Integrate the lower derivative bound to obtain \(s(t)\ge\mu(t-t_0)\). Integrate the pointer speed for the distance estimate. \(\square\)

The scalar width alone gives no such upper estimate. For \(s=x^3\), the positive threshold lies at \(x=\eta^{1/3}\), not \(x=\eta\). A path can also approach a threshold asymptotically without reaching it. At singular walls or for the atomic latch, additional hypotheses are indispensable.

## 4. Entire-path legality and its exact limits

Let the admissible displayed configurations be

\[
F=\{y\in\mathbb R^N:\Phi(y)\},
\]

where \(\Phi\) is a specified Boolean combination of rational polynomial signs. If parameter-dependent invariants are required, replace \(y\) by the joint variable \((u,y)\).

### Theorem 4.1 — A proposed PL path is exactly checkable

For rational vertices \(v_0,\ldots,v_k\), legality of every affine edge
\((1-t)v_j+tv_{j+1}\), \(0\le t\le1\), is decidable by univariate polynomial signs. For the implemented conjunction of polynomial relations, checking every root, every endpoint, and one rational point in each intervening open interval is necessary and sufficient.

**Proof.** Substitute each affine edge into every polynomial. By Theorem 2.4 the interval is partitioned into finitely many roots and root-free intervals. Each polynomial has constant sign on each root-free interval, and its zeros are handled separately. Thus all required relations hold throughout an edge exactly when they hold on this finite sign partition. Shared endpoint agreement makes the concatenated path continuous. \(\square\)

An equality invariant on the entire edge holds exactly when the substituted polynomial is identically zero. Strict positivity fails at even one endpoint or tangency zero; weak positivity can allow such a zero. The distinction must survive serialization and checking.

This result proves a path is legal. A path can equivalently be called a homotopy between two maps from a one-point space; this is the restricted meaning of `between_homotopy`. A homotopy between two parameterized paths is a two-parameter map with fixed boundary conditions. Its universal invariant obligation is bivariate (or multivariate), and is not proved by checking only a finite list of one-parameter paths.

### Theorem 4.2 — Convexity is a sufficient condition for straight `between`

If \(F\) is convex and \(a,b\in F\), then \((1-t)a+tb\in F\) for all \(t\in[0,1]\).

**Proof.** This is the defining property of convexity. \(\square\)

Collision-free point configurations are not convex. Positive endpoint areas also do not imply positive area at all intermediate times. For a triangle with initial vertices \((-1,-1),(1,-1),(0,1)\), and final vertices equal to their negatives, both endpoint orientations are positive. Straight interpolation multiplies each initial coordinate by \(1-2t\), so its orientation determinant is \(4(1-2t)^2\), zero at \(t=1/2\).

### Theorem 4.3 — Open connected feasibility admits a finite PL path

Let \(F\subseteq\mathbb R^N\) be open and connected. Every two points of \(F\) are joined by a finite polygonal path in \(F\). If the endpoints are rational, its internal vertices can be chosen rational. Such a path has positive clearance from the closed complement.

**Proof.** Fix \(a\in F\), and let \(R\) be the points reachable from \(a\) by finitely many segments in \(F\). A sufficiently small ball around any \(x\in F\) lies in \(F\). If \(x\in R\), append a segment in that ball, showing that \(R\) is open in \(F\). If \(x\notin R\), no point of that ball is in \(R\), since a final segment to \(x\) would then show \(x\in R\). Thus \(F\setminus R\) is also open. Connectedness gives \(R=F\).

The image of a finite polygonal path is compact and disjoint from the closed complement, so it has positive clearance by Theorem 2.3. Approximate its internal vertices by rational points closely enough that every resulting segment stays within half that clearance of the original one; affine interpolation bounds the perturbation by the maximum endpoint perturbation. The endpoints remain fixed. \(\square\)

The openness hypothesis matters. On the unit circle, every nonconstant straight segment joining two circle points leaves the circle except at its endpoints: for unit vectors \(a\ne b\),
\(\|(1-t)a+tb\|^2=1-t(1-t)\|a-b\|^2<1\) when \(0<t<1\). Two distinct circle points are connected by an invariant-preserving curved path, but by no finite nonconstant PL path whose segments all lie on the circle.

Membership in the same path component is necessary for any continuous invariant-preserving path. Extra requirements such as a fixed homotopy class, fixed marker trajectories, monotone coordinates, or rigid distances can impose additional obstructions even when \(F\) is connected.

### Theorem 4.4 — The implemented candidate decision is complete only relative to its catalogue

Let \(P_1,\ldots,P_r\) be a specified finite list of rational PL candidates with the same prescribed start and end points, either supplied as data or generated deterministically from endpoints and a finite rational waypoint grid. Checking them in order and selecting the first legal one either returns a legal path between those endpoints, or proves that none of these \(r\) candidates is legal. The implementation rejects authored lists whose endpoint pairs differ.

**Proof.** Theorem 4.1 decides each candidate exactly. Exhausting the finite list proves the finite conjunction of rejection statements. It says nothing about candidates outside the list. \(\square\)

For the implemented automatic search with subdivision count \(r\), the grid is

\[
G=\prod_{j=1}^d
\left\{a_j+\frac{k}{r}(b_j-a_j):1\le k<r\right\}.
\]

The generated catalogue is the direct segment followed by every two-segment path through one \(g\in G\) different from its endpoints. Its size is
\(1+(r-1)^d-|G\cap\{\text{start},\text{end}\}|\).
Exact completeness concerns exactly these paths. It does not concern all real-valued waypoints, arbitrary grid refinements, or paths with two or more internal waypoints.

Even an arbitrarily fine single-waypoint search can fail in an open connected feasible set. Consider

\[
F=\{(x,y):-5/2<x<5/2,\;-2<y<1/2,\;
x<-1\ \lor\ x>1\ \lor\ y<-1\}.
\]

There is a three-segment path from \((-2,0)\) through \((-3/2,-3/2)\) and \((3/2,-3/2)\) to \((2,0)\), entirely in \(F\). The set is open and path-connected: every point can move vertically to height \(-3/2\), and that horizontal interval lies in \(F\). There is no legal one-waypoint path. If its waypoint has \(-1<x<1\), avoiding the forbidden rectangle along the left and right segments requires respectively \(y<-x-2\) and \(y<x-2\), hence \(y<-2-|x|\), outside the bounds. If the waypoint has \(x\le-1\), its segment from \((2,0)\) crosses \(x=1\) at height \(y/(2-x)>-1\), violating feasibility; the case \(x\ge1\) is symmetric. This explicit limitation applies independently of whether waypoints are authored or generated.

For a fixed bound \(k\) on the number of affine pieces, existence of a path with real control vertices is a first-order real algebraic sentence:

\[
\exists v_1\cdots v_{k-1}\;
\bigwedge_{j=0}^{k-1}\forall t\,
\left(0\le t\le1\Rightarrow
\Phi((1-t)v_j+tv_{j+1})\right),
\]

with prescribed \(v_0,v_k\). Quantifier elimination decides this sentence [R1, R2]. Computing semialgebraic connected components and paths is also possible in the general semialgebraic setting [R3]. Neither statement supplies the missing implementation. Enumerating rational candidates is only a semidecision method until one proves a stopping rule for rejection; equality-constrained feasible sets can also require algebraic coordinates.

## 5. Delaunay geometry and unavoidable degeneracies

For planar points \(A,B,C\), define

\[
\operatorname{orient}(A,B,C)=
\det\begin{pmatrix}a_x&a_y&1\\b_x&b_y&1\\c_x&c_y&1\end{pmatrix}.
\]

For four points define

\[
\Delta(A,B,C,D)=
\det\begin{pmatrix}
a_x&a_y&a_x^2+a_y^2&1\\
b_x&b_y&b_x^2+b_y^2&1\\
c_x&c_y&c_x^2+c_y^2&1\\
d_x&d_y&d_x^2+d_y^2&1
\end{pmatrix}.
\]

### Theorem 5.1 — Exact in-circle sign, with orientation hypothesis

If \(\operatorname{orient}(A,B,C)>0\), then \(\Delta>0\), \(=0\), or \(<0\) according as \(D\) lies strictly inside, on, or strictly outside the circle through \(A,B,C\). Reversing the orientation of \(A,B,C\) reverses this sign test.

**Proof.** The circle has an equation
\(F(x,y)=x^2+y^2+\alpha x+\beta y+\gamma=0\).
Adding the linear combination \(\alpha\) times column one, \(\beta\) times column two, and \(\gamma\) times column four to column three changes no determinant. The first three entries of column three become zero. Expansion at the remaining entry gives
\(\Delta=-\operatorname{orient}(A,B,C)F(D)\).
Completing squares shows \(F(D)\) is negative inside the circle and positive outside. \(\square\)

No division by an orientation of zero is permitted. Coincidence and collinearity are separate strata.

For a candidate triangle in a point set, an empty-circle guard must apply this orientation-adjusted test to every other site. A selected set of triangles is a triangulation only after its incidence, coverage, and nonintersection conditions have been established. Checking triangle areas alone does not establish those conditions.

### Theorem 5.2 — A delayed flip can preserve planarity while violating Delaunayhood

Let
\(A=(0,0),B=(1,0),C=(1,1),D=(0,h)\), with \(h>0\).
The quadrilateral is strictly convex in this cyclic order. Both diagonal triangulations have positive-area triangles, but

\[
\Delta(A,B,C,D)=h(1-h).
\]

The diagonal \(AC\) is Delaunay for \(h>1\), and \(BD\) is Delaunay for \(0<h<1\). Retaining \(AC\) after crossing from \(h>1\) into \(h<1\) violates the empty-circle predicate for triangle \(ABC\).

**Proof.** The consecutive orientations are \(1,1,h,h\), all positive. Expanding the determinant gives \(h-h^2\). For \(h<1\), \(D\) is inside the circumcircle of \(ABC\), so a triangulation containing \(ABC\) is not Delaunay. The even permutation from \((A,B,C,D)\) to \((A,C,D,B)\) gives the same determinant for the other triangle of the \(AC\) triangulation; both are negative when \(h>1\). For the \(BD\) triangulation, the ordered tests \((A,B,D,C)\) and \((B,C,D,A)\) each negate the original determinant, so both are negative when \(h<1\). Their tested triangle orientations are positive. Both diagonals divide the convex quadrilateral into two nonoverlapping positive-area triangles. \(\square\)

Thus a hysteretic drawing may be a valid planar triangulation but not the exact Delaunay triangulation of the current sites. The two assertions cannot be substituted for one another.

### Theorem 5.3 — A strict triangulation flip has no everywhere-legal geometric `between` with fixed sites

Fix a strictly convex quadrilateral and require every displayed graph to be a straight triangulation using exactly those four fixed vertices. No continuous path of displayed edge sets changes its diagonal while maintaining that requirement throughout.

**Proof.** There are exactly two such triangulations, with diagonals \(AC\) and \(BD\). As compact edge sets with the Hausdorff metric they are distinct and have positive distance: choose an interior point of \(AC\) away from the intersection with \(BD\); it is absent from the other compact edge set. A continuous map from a connected interval into a finite discrete set is constant. Therefore a diagonal change cannot be continuous under the stated requirement. \(\square\)

Drawing both diagonals during a crossfade violates the noncrossing-edge requirement because the diagonals intersect in their relative interiors. Moving their endpoints off the sites violates incidence. Contracting an edge and then growing the other leaves the space of strict triangulations. Filling the quadrilateral as one region can remain continuous, but that interpretation omits the triangulation's diagonal and is a different invariant set.

Even keeping both triangle areas positive does not repair arbitrary interpolation. At the unit square, interpolate triangle \(ABC\) to \(ABD\) by moving \(C\) to \(D\), and triangle \(ACD\) to \(BCD\) by moving \(A\) to \(B\). At the halfway point the triangles are

\[
\{(0,0),(1,0),(1/2,1)\},\qquad
\{(1/2,0),(1,1),(0,1)\}.
\]

Both have positive area, but \((1/2,1/2)\) is strictly interior to both: its barycentric coefficients are \((1/4,1/4,1/2)\) in the first and \((1/2,1/4,1/4)\) in the second. Their interiors overlap.

### Theorem 5.4 — Hull transitions force zero area for the affected triple

If a continuous point motion changes the sign of \(\operatorname{orient}(A,B,C)\), it has a parameter at which that determinant is zero. Any triangle with these three vertices has zero signed area at that parameter.

**Proof.** Apply the intermediate value theorem to the determinant. Signed area is one half of that determinant. \(\square\)

Consequently strict positive area for that same triangle cannot hold through a hull-membership event. A stratified model can allow a collinear state, delete or replace the triangle, or stop before the event; it cannot certify strict area across the sign reversal.

### Theorem 5.5 — Four-site cocircular/collinear corner diagnostic

If four sites are distinct, \(\Delta(A,B,C,D)=0\), and three of them are collinear, then all four are collinear. In particular, with fixed noncollinear \(A,B,C\) and only \(D\) moving, the incircle wall and the wall \(\operatorname{orient}(A,B,D)=0\) intersect only at \(D=A\) or \(D=B\).

**Proof.** Send the line through three distinct collinear points to \(y=0\) by a Euclidean similarity. Their distinct abscissae are \(r_1,r_2,r_3\). Expanding the four-point determinant in the \(y\) column gives, up to a nonzero constant and a sign,

\[
d_y\det\begin{pmatrix}r_1&r_1^2&1\\r_2&r_2^2&1\\r_3&r_3^2&1\end{pmatrix}.
\]

The last determinant is a nonzero Vandermonde product. Thus \(\Delta=0\) forces \(d_y=0\). For the second assertion, the line \(AB\) meets the genuine circle through \(A,B,C\) at exactly \(A\) and \(B\): restricting its circle equation to that line gives a quadratic with these two distinct roots. \(\square\)

A generic collision-free four-site “cocircular plus collinear” corner is therefore unavailable in this one-site-drag slice. It must be diagnosed as excluded, repeated-site, or all-collinear geometry. With five sites, predicates involving different subsets can meet without this contradiction; each such intersection requires its own active-wall and degeneracy checks.

For a convex pentagon with vertices \(1,2,3,4,5\) in cyclic order, the five triangulations have diagonal sets

\[
\{13,14\},\ \{13,35\},\ \{25,35\},\ \{24,25\},\ \{14,24\}.
\]

Successive sets, including the last and first, differ by one legal flip. These are all the triangulations: the triangle incident to boundary edge \(12\) has third vertex \(3\), \(4\), or \(5\), leaving respectively two, one, or two choices for the remaining quadrilateral. Therefore a general corner vocabulary cannot assume that every circuit is a commuting square or a three-generator braid relation. A proposed geometric pentagon relation also needs a parameter-path realization; the combinatorial five-cycle alone does not supply it.

### Theorem 5.6 — Maximal empty-circle faces give coverage and nonoverlap

Let \(P\) be a finite set of distinct planar sites, not all collinear. For each circle with no site strictly inside it and with at least three sites on it, take the convex polygon whose vertices are **all** sites on that circle. The distinct maximal polygons so obtained form a straight planar subdivision of \(\operatorname{conv}P\). Their relative interiors are pairwise disjoint, and two polygons intersect only in a common face. If no four sites are cocircular, every polygon is a triangle with nonzero area. Orienting its vertices counterclockwise makes that area positive.

**Proof.** Lift each site \(p=(x,y)\) to
\(\widehat p=(x,y,x^2+y^2)\), and let \(Q\) be the convex hull of these finitely many lifted sites. For each \(x\in\operatorname{conv}P\), define

\[
f(x)=\min\{z:(x,z)\in Q\}.
\]

The minimum exists because the vertical slice is nonempty and compact. The lower boundary is the graph of this single-valued function. Its maximal two-dimensional faces are graphs of affine functions \(z=\alpha x_1+\beta x_2+\gamma\) with every lifted site on or above the supporting plane. The site inequality is

\[
x_1^2+x_2^2-\alpha x_1-\beta x_2-\gamma\ge0,
\]

which is precisely the outside-or-on inequality for a circle after completing squares. Its equality sites are exactly the lifted vertices on that supporting face. At least three noncollinear equality sites determine the circle, and all equality sites lie on its strictly convex circumference; consequently each is a vertex of the projected polygon. Conversely any stated empty circle gives such a lower supporting plane and its maximal face.

To see that these projected faces cover the polygon, use a finite half-space description of the convex polytope \(Q\). Nonvertical lower supporting inequalities give affine lower bounds on \(z\); their maximum is the least admissible \(z\) for every point in the relative interior of \(\operatorname{conv}P\). Thus every such point belongs to a lower face. Taking closures covers its boundary as well. If all sites lie on one circle, \(Q\) is itself one planar graph polygon, and the same conclusion holds directly.

Projection is injective on the lower graph: a planar point has just the height \(f(x)\). If projected relative interiors of two distinct maximal faces overlapped, their supporting affine functions would agree on a planar open set and hence be the same plane, contradicting maximal distinctness. More generally, an intersection of projections lifts to the intersection of the two faces of \(Q\); that intersection is a common face, because equality in both supporting linear inequalities cuts out a face of each. This proves the incidence and nonoverlap assertions. Every site participates as a lower vertex: the plane tangent to the paraboloid at \(p\), namely \(z=2p\cdot x-\|p\|^2\), has gap \(\|q-p\|^2>0\) at every other site \(q\), so it exposes precisely \(\widehat p\). Without four cocircular sites, each two-dimensional lower face has exactly three projected vertices. They are noncollinear, and their counterclockwise orientation has strictly positive determinant. \(\square\)

The raw guard construction used for the Delaunay controls implements these hypotheses explicitly: a cyclic order is strictly convex; its first three sites define a circle; every remaining member of that polygon is on the circle; and every site outside the polygon is strictly outside it. At a cocircular tie, this selects the maximal cyclic polygon instead of drawing every triangular subset on top of every other. Outside the tie, the maximal faces are triangles. The theorem supplies a global geometry argument for every admissible configuration satisfying these guards; sample counts are not substituted for that argument.

### Theorem 5.7 — A genuine five-site cocircular/hull corner

Take fixed sites
\(A=(-2,0),B=(0,-2),C=(2,0),E=(1,3)\), and a moving site \(D=(u,v)\). At \(D=(0,2)\), all five sites are distinct, \(A,B,C,D\) are cocircular, and \(A,D,E\) are collinear with \(D\) strictly between \(A\) and \(E\). The two defining curves meet transversely.

**Proof.** The exact equations are

\[
\Delta(A,B,C,D)=8(4-u^2-v^2),\qquad
\operatorname{orient}(A,D,E)=3(u-v+2).
\]

At \((0,2)\) both vanish, and their gradients are \((0,-32)\) and \((3,-3)\), with determinant \(96\ne0\). The circle is \(x^2+y^2=4\); \(E\) lies strictly outside it since \(1^2+3^2=10>4\). Also \(D=A+\tfrac23(E-A)\), proving strict betweenness. Finally
\(\operatorname{orient}(A,E,B)=\operatorname{orient}(A,E,C)=-12\), so \(AE\) is a supporting hull edge and \(D\) lies on it. Its signed displacement \(\operatorname{orient}(A,E,D)=3(v-u-2)\) changes which side of that supporting line the moving site occupies. The empty-circle face \(ABCD\) and the hull boundary are therefore both active at this corner. \(\square\)

For the transverse segment \(D(t)=(-1/2+t,1+2t)\), both events occur at \(t=1/2\). Its in-circle restriction is \(22-24t-40t^2=-2(2t-1)(10t+11)\), and its \(ADE\) orientation is \(3/2-3t\). The other incircle zero is \(-11/10\), outside the segment. The segment reaches none of the four fixed sites. A simultaneous event can therefore be reported exactly without inventing an order between its transitions. The different segment from \((-1,1)\) to \((1,3)\) follows the \(ADE\) line throughout and ends at the collision \(D=E\); it is a wall-following/illegal-endpoint control, not the transverse example.

## 6. Strand order, collisions, and signed braid coherence

Let labelled token positions be \(p_i=(x_i,y_i)\), and require \(p_i\ne p_j\) for \(i\ne j\). Horizontal-order predicates are \(x_i-x_j\).

### Theorem 6.1 — A generic horizontal crossing is adjacent

At an isolated equality \(x_i=x_j\), if no third token has that horizontal coordinate, the two tokens are adjacent in horizontal order immediately before and after the equality. Their crossing changes the order by one adjacent transposition.

**Proof.** Every other horizontal coordinate has positive distance from the common value at the event. Continuity preserves that separation in a sufficiently small time interval. No third coordinate can lie strictly between the crossing pair there. Reversing the sign of \(x_i-x_j\) swaps their order and changes no other pair order. \(\square\)

The equality \(x_1=x_2=x_3\) has codimension two in horizontal-coordinate space. It need not be a collision in the plane: distinct heights keep the three positions distinct. An actual triple planar collision requires \(p_1=p_2=p_3\), four independent scalar equations, hence codimension four in the six-dimensional unconstrained labelled configuration space.

### Theorem 6.2 — Straight swaps collide; a two-piece planar swap need not

The straight interpolation exchanging the labelled tokens at \((-1,0)\) and \((1,0)\) collides at its midpoint. Every continuous exchange confined to their horizontal line has a collision. A planar two-piece exchange can avoid collision with a certified positive separation.

**Proof.** Straight interpolation gives
\(p_1(t)=(-1+2t,0)\) and \(p_2(t)=(1-2t,0)\), which are equal at \(t=1/2\). For any line-confined exchange, \(x_1-x_2\) changes sign and therefore reaches zero.

For a legal planar path, move simultaneously through

\[
p_1:(-1,0)\to(0,1)\to(1,0),\qquad
p_2:(1,0)\to(0,-1)\to(-1,0).
\]

On either affine piece, using its local parameter \(t\), squared separation is
\(4((1-t)^2+t^2)\ge2\). The labels remain distinct, and each token's horizontal coordinate progresses monotonically toward its final value. \(\square\)

### Theorem 6.3 — Permutation coherence is weaker than braid coherence

Adjacent swaps of disjoint pairs commute. On three positions,
\(s_1s_2s_1=s_2s_1s_2\) as permutations. Neither statement identifies a signed braid merely from its endpoint permutation.

**Proof.** The first swaps act on disjoint positions. For the second, apply the swaps to an arbitrary ordered triple \((a,b,c)\): both words produce \((c,b,a)\). However, in two-strand braids the empty word and \(\sigma_1^2\) have the same endpoint permutation. The homomorphism sending each braid generator to \(1\in\mathbb Z\) is well-defined because both defining braid relations preserve total exponent. It sends these words to \(0\) and \(2\), so they are distinct braids. \(\square\)

To distinguish signed crossings, the executable controls use the standard Artin action on a free group. Let \(F_n\) have basis \(x_1,\ldots,x_n\), and set

\[
A_i(x_i)=x_ix_{i+1}x_i^{-1},\quad
A_i(x_{i+1})=x_i,\quad A_i(x_j)=x_j\;(j\ne i,i+1).
\]

Its inverse is

\[
A_i^{-1}(x_i)=x_{i+1},\quad
A_i^{-1}(x_{i+1})=x_{i+1}^{-1}x_ix_{i+1},
\]

with every other basis element fixed. Substitution followed by adjacent inverse cancellation computes these actions exactly.

### Theorem 6.4 — Artin commuting and braid identities

The maps above are automorphisms. They satisfy
\(A_iA_j=A_jA_i\) for \(|i-j|>1\), and
\(A_iA_{i+1}A_i=A_{i+1}A_iA_{i+1}\).

**Proof.** Substitute the stated inverse images to verify both inverse compositions on \(x_i,x_{i+1}\); all other basis elements are fixed. Disjoint maps substitute disjoint sets of basis letters, so they commute. For the adjacent case write the three relevant basis elements as \(a,b,c\). Both length-three composites send them to

\[
a\mapsto abc b^{-1}a^{-1},\qquad
b\mapsto aba^{-1},\qquad
c\mapsto a,
\]

and fix every other basis element. Homomorphisms of a free group are determined by their images on a free basis, which proves equality. \(\square\)

For these standard generators, the Artin action is faithful [R4, Theorem A, family (1), \(k=1\)]. Thus equality of reduced images of **all** basis elements certifies equality of the corresponding braid words. Without that identification, a generic supplied free-group action certifies only equality of that action. Agreement on a single register value is insufficient in either setting.

### Theorem 6.5 — Over/under assignments require compatibility

If three token heights remain distinct and keep one strict order in a neighborhood of a triple horizontal equality, the two local resolutions of that projected triple crossing are compatible with a planar collision-free deformation. Arbitrary independently selected crossing signs need not satisfy a braid relation.

**Proof.** Distinct ordered heights persist in a sufficiently small neighborhood. Interpolate the horizontal-coordinate paths while retaining those heights. Tokens of different heights cannot coincide, so this gives a collision-free deformation between the two local resolutions, with fixed endpoint paths where required. Equivalently, the permitted crossing signs come from a transitive height order.

For an explicit incompatible sign choice, put \(a=\sigma_1\), \(b=\sigma_2\) and compare \(ab^{-1}a\) with \(ba^{-1}b\). They have the same endpoint permutation, but are different braids. Indeed the matrices

\[
A=\begin{pmatrix}1&1\\0&1\end{pmatrix},\qquad
B=\begin{pmatrix}1&0\\-1&1\end{pmatrix}
\]

satisfy \(ABA=BAB\), and hence define a representation of the three-strand braid presentation. Yet

\[
AB^{-1}A=\begin{pmatrix}2&3\\1&2\end{pmatrix},\qquad
BA^{-1}B=\begin{pmatrix}2&-1\\-3&2\end{pmatrix}.
\]

Their distinct matrix images prove inequality. The corresponding desired comparisons would require a cyclic, impossible strict height ordering. \(\square\)

A checker of algebraic words does not by itself verify that a supplied pointer path realizes those words. That requires extracting adjacent crossing events, determining signs from the actual height convention, and relating the event word to the declared corner action.

## 7. LP and cubic controls

### Theorem 7.1 — Normal-fan guards are exact polynomial inequalities

Let \(P=\operatorname{conv}\{v_1,\ldots,v_r\}\) be a rational polygon. Vertex \(v_i\) is an optimizer for objective \(c\) exactly when

\[
c\cdot(v_i-v_j)\ge0\quad\text{for all }j.
\]

It is the unique optimizer exactly when all these inequalities for distinct vertices are strict. A tie between \(v_i\) and \(v_j\) is an active optimality wall only when both also satisfy the comparisons with every other vertex.

**Proof.** Every point of \(P\) is a convex combination of its vertices, and its objective value is the same combination of vertex objective values. Therefore no point exceeds the maximum vertex value. Strictly exceeding all other vertices makes equality possible only at \(v_i\). Conversely a vertex comparison that fails defeats optimality, and equality with another distinct vertex defeats uniqueness. \(\square\)

The pairwise equality \(c\cdot(v_i-v_j)=0\) is a full line through the origin in objective space. The active normal-fan boundary is the part satisfying the other inequalities; it can be a ray. At \(c=0\), every feasible point is optimal. This is a higher tie stratum, not a unique-vertex chamber.

### Theorem 7.2 — Exact optimality obstructs a continuous selector at a transverse jump

For the square \([0,1]^2\) and \(c(t)=(t,1)\), there is no continuous single-valued optimizer on an interval \([-\varepsilon,\varepsilon]\), \(\varepsilon>0\).

**Proof.** For \(t<0\), the unique optimizer is \((0,1)\). For \(t>0\), it is \((1,1)\). Continuity at zero would require these different one-sided limits to be equal. At \(t=0\), the whole top edge is optimal, but choosing one point at that single time cannot join the distinct limits continuously. \(\square\)

Straight interpolation along the edge remains feasible. For \(t>0\), the point \((\lambda,1)\), \(0\le\lambda<1\), has regret \((1-\lambda)t>0\); it is not optimal. Exact optimal interpolation is possible if the objective is held on the tie wall for a nonzero time interval while the optimizer traverses the edge. That changes the pointer-to-objective schedule and must be declared.

For one isolated active edge, with advantage
\(d(c)=c\cdot(v_+-v_-)\) and scalar \(s=d/S\), a retained old vertex before the threshold has regret \(0<d<S\eta\). This bound assumes that this threshold is the only blocker. It does not extend to the atomic multiwall latch, whose stalling counterexample is in Section 3.2.

### Theorem 7.3 — The depressed-cubic discriminant classification

For \(f(t)=t^3+pt+q\), put \(D=4p^3+27q^2\). Then:

| Parameter condition | Distinct real roots |
|---|---:|
| \(D<0\) | 3 |
| \(D>0\) | 1 |
| \(D=0\), \((p,q)\ne(0,0)\) | 2, one double and one simple |
| \((p,q)=(0,0)\) | 1, of multiplicity 3 |

The curve \(D=0\) is smooth away from the origin and singular at the origin.

**Proof.** If \(p\ge0\), the cubic is strictly increasing, including the case \(p=0\), and has exactly one real root. If \(p<0\), put \(a=\sqrt{-p/3}>0\). Its critical points are \(-a,a\), with values \(q+2a^3,q-2a^3\). There are three distinct real roots exactly when the local maximum is positive and the local minimum negative, namely \(|q|<2a^3\). Squaring gives \(27q^2<-4p^3\), equivalent to \(D<0\). Reversing the strict inequality leaves one real root. On equality, a double root \(r\ne0\) satisfies \(p=-3r^2,q=2r^3\), and
\(f(t)=(t-r)^2(t+2r)\). At the origin the polynomial is \(t^3\). Finally \(\nabla D=(12p^2,54q)\), which vanishes on the curve exactly at the origin. \(\square\)

Three exact distinct-real-root markers cannot retain a positive separation while approaching the double-root wall. For an explicit family take \(p=-3,q=2-\varepsilon\), so
\(f(t)=(t-1)^2(t+2)-\varepsilon\).
For any \(0<\delta<1\) and \(0<\varepsilon<\delta^2(3-\delta)\), the value at \(1\) is negative and the values at \(1-\delta,1+\delta\) are positive. There is a root in each adjacent interval, and their separation is less than \(2\delta\). Since \(\delta\) can be arbitrarily small, no uniform positive marker separation survives the approach to the double root. After crossing, three distinct real-root markers cannot remain exact because there is only one real root. A three-to-one transition is not a bijection of individual real roots and does not define groupoid transport on that set.

Within a real simple-root region, sorting real roots gives a global ordering: two root labels cannot exchange without equality. Thus this real cubic control does not exhibit root-permutation monodromy merely because its discriminant has a cusp. Complex coefficient spaces or a different covering may have monodromy, but that is an additional model.

## 8. Wall paths, corners, and branch memory

### 8.1 The path groupoid being certified

Let \(G\) be a directed chamber-adjacency graph with a formal inverse edge \(e^{-1}\) for each reversible crossing. Associate a state set \(E_c\) to each vertex and a bijection
\(T_e:E_c\to E_d\) to each edge \(e:c\to d\). An edge word denotes the composite in its stated order. Relations consist of inverse cancellations and specified pairs of edge words with the same endpoints. The **presented wall-path groupoid** is the quotient by these relations.

This algebraic groupoid is not automatically the fundamental groupoid of a geometric parameter domain. To make that identification, one must supply a correct topological presentation or prove that all relevant geometric path deformations are generated by the stated local moves. Singularities, excluded strata, boundaries, and holes can introduce additional relations or surviving loops.

### Theorem 8.1 — Corner coherence is exactly a transport relation

The edge maps define well-defined transport on the presented wall-path groupoid if and only if inverse pairs compose to identity and the two composites in every defining relation agree on every state of the source set.

**Proof.** Necessity follows because identified paths must act identically. For sufficiency, every elementary replacement of one side of a relation by the other leaves the composite unchanged. A finite sequence of replacements therefore leaves it unchanged. These replacements generate the quotient equivalence. \(\square\)

For a finite register, comparison on every register value is a complete equality check. For free-group endomorphisms, equality on every free basis element is complete. Checking one trajectory from one initial value proves only that trajectory.

At a transverse intersection of two independent walls, the two routes around the small square require \(T_1T_2=T_2T_1\). Disjoint swaps satisfy this identity. At the horizontal-order triple equality, the two three-crossing routes require the braid identity of Section 6. The actual relation depends on the geometry and interpretation; codimension two alone does not specify a square, braid, or identity.

### Theorem 8.2 — The exact obstruction to memoryless lookup

Fix a base chamber \(c_0\) and selected branch \(b_0\in E_{c_0}\). A branch value \(b(c)\) depending only on the current chamber and satisfying every transport equation exists on a connected groupoid exactly when every loop at \(c_0\) fixes \(b_0\).

An identification of **all** fibers independent of chosen paths exists exactly when every loop acts as the identity on the whole fiber.

**Proof.** If a lookup exists, transport around a loop must return its assigned value, so the loop fixes \(b_0\). Conversely choose any path \(p:c_0\to c\) and set \(b(c)=T_p(b_0)\). For a second path \(q\), the loop that follows \(p\) and then \(q^{-1}\) fixes \(b_0\), so \(T_p(b_0)=T_q(b_0)\). Thus the definition is path-independent and satisfies edge transport. Apply the same argument to every initial branch for the full-fiber statement. \(\square\)

Nonidentity monodromy on one part of a fiber does not prohibit a globally fixed branch elsewhere. The obstruction for a selected branch is its own nontrivial orbit, not merely the existence of any nonidentity permutation.

### Theorem 8.3 — The sharp number of branch-memory states

Let \(r\) be the size of the orbit of a selected branch under loops based at one parameter state, and suppose these branches denote distinct required mathematical states. Any deterministic implementation supporting all such loops needs at least \(r\) distinguishable memory states above that parameter. For finite \(r\), an explicit branch index with \(r\) values suffices when the transition maps on the orbit are known; binary storage needs at least \(\lceil\log_2r\rceil\) bits. An infinite orbit cannot be handled by a finite branch register with exact distinctions.

**Proof.** There are \(r\) loop histories ending at the same parameter with distinct required branch outputs. If fewer than \(r\) memory states were available, two histories would give the same parameter and memory but require different outputs. Determinism makes that impossible. Conversely store the current orbit element and apply its specified permutation at each transition. The bit bound is the cardinality inequality \(2^k\ge r\). \(\square\)

For \(z\ne0\) and \(y^n=z\), continuously following a root around \(z=re^{i\theta}\) changes its phase by \(2\pi/n\) after one turn. Repeating the loop visits all \(n\) roots. This follows directly from \(y=r^{1/n}e^{i(\theta+2\pi k)/n}\). One bit is sufficient for \(n=2\); it is insufficient for \(n=3\). The real and imaginary parts of \(y^n=z\) are polynomial equations, so this is an algebraic example. Tracking the full winding number on the universal angular cover requires an integer and has an infinite orbit.

These examples were not selected as the blind holdout. They are explicit mathematical obstruction examples known before the freeze.

### Theorem 8.4 — Local relations do not force trivial global holonomy

Even when every declared corner relation is satisfied, noncontractible parameter loops can have nontrivial transport.

**Proof.** The punctured complex plane in the preceding root example has no local wall-corner defect. Its loop around the excluded origin still cycles the roots. Local correctness therefore does not imply that this global loop acts trivially. Algebraically, Theorem 8.1 imposes precisely the declared relations; it does not collapse every loop of the presented groupoid to identity. \(\square\)

Hysteresis memory is a different kind of history dependence. A scalar pointer can start at \(s=0\) with negative memory, travel beyond \(+\eta\), and return to \(s=0\) with positive memory. This loop is contractible in \(\mathbb R\), yet it changes the latch. Therefore this hysteresis automaton is not homotopy-invariant transport on the ordinary fundamental groupoid of \(\mathbb R\). Branch holonomy proofs cannot be inferred from latch replay, or conversely.

## 9. Exact synthesis boundary

### Theorem 9.1 — Polynomial walls alone underdetermine a behavior

The parameter set and its polynomial zero predicates do not determine a unique legal interpolation, hysteresis policy, rendering interpretation, or branch action.

**Proof.** Use the same parameter line and wall \(w(u)=u\). One interpretation permits a continuous marker in an interval; another permits only two isolated endpoint markers. Both have the same two chamber labels and the same abstract label transition. The first permits an invariant-preserving interpolation and the second does not. Independently, the same wall admits every positive Schmitt threshold and zero-width exact tracking, with different fidelity properties. Finally one may associate either identity transport or a nontrivial permutation of an additional branch fiber. None of these choices is determined by the zero set. \(\square\)

Therefore raw inputs must specify the invariant set, geometry/interpretation, metric and units, allowed relaxations, branch semantics, and the candidate family or synthesis language. A compiler can derive behavior from those data; it cannot infer missing semantics as a theorem.

### Theorem 9.2 — Compositional soundness of the supported certificate language

Assume an independent checker verifies:

1. Rational AST expansion, determinant expansion, and exact signs.
2. The derivative bounds and local-clearance inequalities of Theorem 2.2.
3. Whole-segment event and invariant claims by Theorems 2.4 and 4.1.
4. Every atomic latch step from the specified threshold rule.
5. Every claimed action identity or inequality on the entire finite register or all free basis elements.
6. Endpoint, variable, identifier, and raw-spec binding consistency.

Then every accepted certificate is sound for those supplied obligations. Choosing a first legal candidate is complete relative to its specified finite catalogue, including a catalogue deterministically generated from endpoints and a finite waypoint grid. No domain-name dispatch is needed.

**Proof.** AST and determinant expansion preserve polynomial denotation by the ring identities defining each operator. Rational evaluation is exact. The cited theorems establish each numerical or path claim. Induction on the trace proves the latch replay; induction on action words proves transport evaluation. Endpoint equality permits concatenation. Independent reconstruction and raw-input comparison ensure that the checked claims concern the supplied raw specification. The compiler's selection argument is Theorem 4.4. None of these proofs depends on world names. \(\square\)

The theorem is conditional on the checker satisfying these obligations; source review and adversarial tests audit that condition. It does not claim proof-assistant verification of the Python interpreter, the checker implementation, the operating system, or cryptographic collision resistance.

### Theorem 9.3 — Unrestricted path-homotopy completeness is impossible

There is no terminating algorithm that, for every finite rational semialgebraic set and every rational PL based loop in it, decides whether that loop is homotopic to the constant loop while fixing the basepoint.

**Proof.** The Boone–Novikov theorem supplies finitely presented groups with undecidable word problem [R6, R7]. A finite presentation gives a finite presentation complex: generator loops form a graph, and one disk is attached along each relator word. Subdividing generator loops and relator attachments, or using their simplicial mapping cylinders before attaching the disks, gives a finite simplicial complex with the same fundamental group. The generator word is an edge loop; it is null-homotopic exactly when it denotes the identity of the presented group. This is also the standard loop-homotopy reduction recorded explicitly in [R7, Introduction].

A finite abstract simplicial complex \(K\) on \(n\) vertices has a rational semialgebraic realization without any approximation. Map its vertices to the standard basis vectors \(e_1,\ldots,e_n\) of \(\mathbb R^n\), and take the union of the simplices indexed by \(K\). In coordinates, membership is

\[
\left(\bigwedge_i x_i\ge0\right)\wedge\sum_i x_i=1
\wedge\bigvee_{\sigma\in K}\left(\bigwedge_{i\notin\sigma}x_i=0\right).
\]

This is a finite Boolean formula in rational linear predicates, and the edge loop has rational vertices. The supposed semialgebraic loop algorithm would therefore solve the undecidable group word problem, a contradiction. \(\square\)

This boundary concerns arbitrary geometric path classes in unrestricted dimension. It does not make equality of supplied finite actions undecidable; that equality is a finite computation. It also does not contradict real-algebraic path connectivity or fixed-size PL feasibility, because those ask different questions. The Delaunay, horizontal-order, LP, and explicit cover controls can use their proved special presentations. A compiler for the unrestricted question must retain hypotheses, certificates, or unsupported outcomes instead of claiming a universal path-homotopy decision procedure.

### Theorem 9.4 — Fixed nearest-target choice cannot produce a circular wall

Fix finitely many distinct target points in Euclidean space, assign a discrete label to each target, and resolve distance ties by a fixed priority order. A memoryless policy that returns the label of a nearest fixed target has every label-change boundary in a finite union of affine hyperplanes. In particular it cannot realize a nonempty circular wall arc in the plane exactly.

**Proof.** Equality of squared distances to distinct targets \(a,b\) expands to

\[
\|u-a\|^2=\|u-b\|^2
\iff 2(b-a)\cdot u=\|b\|^2-\|a\|^2.
\]

A nearest-target choice can change only on such a pairwise equality; merging target labels removes boundaries and cannot create new ones. Each affine line meets a circle in at most two points, so finitely many lines cannot contain a nonempty circle arc. Fixed additive squared-distance weights change only the hyperplane constant and leave the argument unchanged. \(\square\)

This is an obstruction to `closest` over finitely many fixed targets, not to `vary` over a continuous family, an explicit polynomial guard, or the hybrid compiler. The circular controls therefore require mathematical wall predicates or a suitably proved continuous family; speculative rendering of a finite fixed target list alone is insufficient.

The resulting boundaries are sharp in the following stated senses:

| Requested guarantee | Sufficient regime | Exact obstruction or limitation |
|---|---|---|
| Exact current facts | Rational evaluation, or certified algebraic evaluation, of declared predicates and guards. | Floating pictures alone do not certify signs; hidden semantics cannot be inferred. |
| One global chamber per sign label | Connectedness separately proved or a connected-cell decomposition supplied. | \(x^2-1>0\) has two connected components. |
| Positive uniform clearance | A specified compact subset disjoint from every forbidden stratum. | Whole open chambers can have zero infimum clearance. |
| No chatter under jitter | Scalar observation diameter below \(2\eta\), or the variation/dwell hypotheses above. | Per-step small motion and unspecified moving jitter give no such bound. |
| Exact wall fidelity and retained modes | Distinguish actual facts from retained memory, or set \(\eta=0\) and restrict paths. | A positive dead band disagrees with exact state on one side. |
| Nondegenerate straight `between` | The segment is certified legal, or feasibility is convex. | Token swaps, triangle collapse, and strict triangulation flips. |
| Some finite PL motion | Open connected feasible set; or a concrete legal catalogue member. | Equality-constrained circle; different path components; an exhausted finite catalogue proves only catalogue failure. |
| Exact continuous LP optimizer | No unique-optimizer jump, or pause the objective on a tie face. | Transverse square-edge optimizer jump. |
| Exact noncolliding real-root markers through bifurcation | Relax cardinality/separation at the wall explicitly. | Double-root convergence and three-to-one real-root count. |
| Corner transport | All relevant relation maps agree and their geometric presentation is justified. | Permutation-only tests miss signed braid differences; local relations do not remove holes. |
| Arbitrary geometric path-class equality | A class with a proved decidable presentation, such as the standard braid controls. | The unrestricted rational semialgebraic problem is undecidable by Theorem 9.3. |
| Memoryless branch state | Every relevant loop fixes the selected branch. | A nontrivial orbit above the same parameter. |
| A universal one-bit branch | Orbit size at most two. | \(y^3=z\) requires at least three states; winding requires infinitely many. |

## 10. Law absorption and Pareto comparison

For this comparison, a law is **ambiently enforced** by a leaf map \(E:U\to Y\) when \(E(U)\) is a subset of its valid geometry set. Incidence can be enforced structurally by constructing each edge endpoint from the same named vertex coordinate. A continuous path in a chamber preserves its nonzero order and orientation signs by Theorem 2.1. These assertions do not require an extra event at every interior frame.

A transition guard is a separate checked condition when a path changes the discrete interpretation: an active incircle sign, a hull orientation event, an optimality tie, a root discriminant, or a branch action. Hysteresis is a declared rule for retained memory, not an additional geometric identity. A rendering that retains old incidence can preserve that incidence while violating the current Delaunay or LP interpretation.

For a finite family of certified designs, specify three numerical measurements before comparing them: robustness margin \(r\) to maximize, repaint cost \(f\) to minimize, and wall lag \(\ell\) to minimize. Repaint cost must have an operational definition, for example the number of changed scene primitives or a stated screen-area measure; mathematical legality alone gives no repaint measurement. Define domination by

\[
(r_1,f_1,\ell_1)\succeq(r_2,f_2,\ell_2)
\iff r_1\ge r_2,\;f_1\le f_2,\;\ell_1\le\ell_2,
\]

with at least one strict inequality for strict domination. Removing only dominated designs retains every incomparable design. This finite computation is exact when its supplied measurements are exact.

For a single normalized linear wall traversed at constant positive scalar speed \(\mu\), two thresholds \(0<\eta_1<\eta_2\) have robustness margins \(\eta_1<\eta_2\) and delay values \(\eta_1/\mu<\eta_2/\mu\), with equal rendering design. Neither dominates the other under this ordering. No unspecified weighted sum can resolve that trade-off as a mathematical consequence of the wall equations.

A finite-menu replay may instead measure repaint counts and maximum sampled score lag on a declared finite trace. Those are trace statistics with stated units. A sampled maximum is not a supremum over all pointer paths, a scalar-score lag is not a time delay, and neither is a geometric wall distance without the extra hypotheses in Section 3.

## 11. What the experiments can establish

The exact checker can establish a quantified statement over every parameter of each submitted affine segment, every step of a finite trace, and every state tested by a complete finite-action or free-basis comparison. These are stronger than endpoint-only tests and narrower than an all-input implementation proof.

Negative controls establish that particular forged certificates are rejected. They do not prove that every possible forgery is rejected. A source freeze and a post-freeze holdout establish that the recorded executable bytes were unchanged between their hash manifest and those replays, provided the hashes are independently recomputed; they do not establish a universal synthesis theorem. Choosing the holdout before the freeze, silently editing a frozen dependency, or describing supplied paths as unrestricted motion synthesis would invalidate the corresponding claim.

No theorem in this document relies on the identity of the blind holdout. Its selection, encoding, and recorded results belong strictly after source freeze.

## References

These references support the general real-algebraic and braid-faithfulness results invoked above. All clearance, hysteresis, explicit geometry, obstruction, and transport arguments needed for the supported scope are proved in this document.

- **[R1]** George E. Collins. “Quantifier elimination for real closed fields by cylindrical algebraic decomposition.” *Automata Theory and Formal Languages*, LNCS 33, 1975, pp. 134–183. [Publisher record and DOI](https://link.springer.com/chapter/10.1007/3-540-07407-4_17).
- **[R2]** Dennis S. Arnon, George E. Collins, and Scott McCallum. “Cylindrical Algebraic Decomposition I: The Basic Algorithm.” Purdue Computer Science Technical Report 82-427, revised 1983. [Author/institutional publication record](https://docs.lib.purdue.edu/cstech/351/).
- **[R3]** Saugata Basu, Richard Pollack, and Marie-Françoise Roy. “Computing the First Betti Number and Describing the Connected Components of Semi-algebraic Sets.” 2006. [Primary research manuscript](https://arxiv.org/abs/math/0603248). For explicit roadmap/path construction: Basu, Pollack, and Roy, “Computing roadmaps of semi-algebraic sets,” STOC 1996, [DOI](https://doi.org/10.1145/237814.237857).
- **[R4]** Vladimir Shpilrain. “Representing braids by automorphisms.” *International Journal of Algebra and Computation* 11 (2001), pp. 773–778; arXiv version 2002. [Full primary research manuscript](https://arxiv.org/pdf/math/0203167). Theorem A, family (1) with \(k=1\), proves faithfulness of the standard Artin action used here.
- **[R5]** Emil Artin. “Theory of Braids.” *Annals of Mathematics* 48 (1947), pp. 101–126. [Primary paper scan](https://webhomes.maths.ed.ac.uk/~v1ranick/papers/artinbraids.pdf).
- **[R6]** William W. Boone. “The Word Problem.” *Proceedings of the National Academy of Sciences* 44(10) (1958), pp. 1061–1065. [Primary publication](https://pmc.ncbi.nlm.nih.gov/articles/PMC528693/), [DOI](https://doi.org/10.1073/pnas.44.10.1061).
- **[R7]** Martin Čadek, Marek Krčál, Jiří Matoušek, Lukáš Vokřínek, and Uli Wagner. “Extendability of continuous maps is undecidable.” 2013. [Primary research manuscript](https://arxiv.org/pdf/1302.2370), Introduction, p. 2, explicitly relates based-loop null-homotopy to the Boone–Novikov obstruction.
