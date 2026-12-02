# Q102: exact theory, necessary corrections, and completeness boundaries

This text establishes mathematical contracts. A finite implementation is complete only for the syntax and algorithms it actually admits; the general decision theorems below do not establish that a particular implementation implements arbitrary cylindrical algebraic decomposition, roadmaps, or unrestricted program synthesis.

## 1. Exact symbolic declarations

Let `SA_Q(n)` denote Boolean combinations of polynomial equations and strict or weak inequalities in `n` real variables, with rational coefficients. A rational coefficient is exact input data. A quantified variable ranges over the reals unless another domain is explicitly declared. In particular, a polynomial with rational coefficients does **not** restrict its solutions to rational numbers.

A continuous candidate declaration supplies:

- Formulas `M(x)` and `C(x)`, with `C(x) => M(x)`.
- A task map `T`, an abstract-semantic map `tau`, displayed coordinates `G`, and an actual reader observation `O`.
- A finite list of cue predicates `p_j` and their proposed meanings `q_j`.
- Gesture graphs `Gamma_g(a,x,t,y)`, control domains `A_g`, guards, and a declared stopping/composition protocol. Each permitted trajectory has time domain `[0,1]`.
- A repair graph `R`, projections `pi_k`, and, when provided, repairs `r_k` on projected domains.
- A typed native-construction language and an explicit observation language. Audit predicates are not silently made available to native constructors or to the reader.

Every graph is semialgebraic over the rationals. A piecewise-rational map is one sufficient syntax: branches have semialgebraic guards, each output coordinate is a quotient of rational polynomials, and each selected denominator must be nonzero. Branch precedence, overlap, totality, and agreement must be explicit. An algebraic graph can describe maps such as the nonnegative square root without floating-point evaluation.

Required obligations include functionality, totality on the declared domain, `Gamma_g(a,x,0)=x`, legal trajectories, and any declared task preservation. Repair means a **retraction**, not merely a map into the legal set:

\[
R(M)\subseteq C,\qquad R(c)=c\quad(c\in C).
\]

If continuity is required, it is an additional obligation. For a graph-defined map `f:D->R^n`, continuity is the real-field formula

\[
\forall x\in D\;\forall\epsilon>0\;\exists\delta>0\;\forall y\in D,
\quad \|x-y\|^2<\delta^2\Rightarrow
\|f(x)-f(y)\|^2<\epsilon^2.
\]

Functionality permits elimination of the function notation by its graph. Nonemptiness is checked separately; an empty legal set does not establish a useful candidate.

**Theorem 1 — finite first-order obligations.** Each obligation expressible by a finite first-order formula over these graphs is decidable. If an existential obligation over rational input data has a real witness, it has a real-algebraic witness. This follows from effective quantifier elimination for real closed fields and the fact that the field of real algebraic numbers is real closed. No fixed global degree bound is required. [R1, R2]

**Proof of the application.** Replace every graph application by finitely many quantified variables and graph constraints. Replace a rational comparison by polynomial comparisons together with the nonzero-denominator condition. For example, `N/D>0` is equivalent to `ND>0` when `D!=0`; multiplying by an unsigned denominator alone is unsound. The resulting sentence is in the language of ordered fields. Quantifier elimination decides it. The same sentence has the same truth value in the real-algebraic field and in the reals, yielding algebraic witnesses for existential failures. A witness can be serialized by an integer polynomial and rational isolating interval, or by a finite algebraic tower with exact sign certificates.

## 2. Cue truth, semantic warrant, observation, and refutation

The following statements are different:

\[
\begin{array}{ll}
\text{Universal truth:}&\forall x\in C,\ p(x).\\
\text{Semantic factorization:}&\forall x,y\in C,\ \tau(x)=\tau(y)\Rightarrow p(x)=p(y).\\
\text{Observation factorization:}&\forall x,y\in C,\ O(x)=O(y)\Rightarrow p(x)=p(y).\\
\text{Warrant:}&\forall x\in C,\ p(x)\Rightarrow q(x).\\
\text{Gesture invariance:}&p\text{ is constant along every permitted gesture.}
\end{array}
\]

The first four are finite real-field obligations. One-step gesture invariance is also such an obligation when the gesture family is given by a fixed semialgebraic graph. Constancy on each one-step gesture implies constancy along finite concatenations. It does not imply the cue is true at states where it was initially false.

**Theorem 2 — sound drag refutation.** A certificate consisting of `x_0`, a continuous path `gamma:[0,1]->C`, and exact proofs of

\[
\gamma(0)=x_0,\qquad p(x_0),\qquad \neg p(\gamma(1)),\qquad
\forall t\in[0,1],\ \tau(\gamma(t))=\tau(x_0)
\]

refutes semantic invariance of `p` on that legal semantic fiber. If the certificate also establishes that `gamma` follows the declared gesture protocol, it refutes invariance under that protocol.

**Proof.** The two endpoints have equal semantics and unequal cue values. They directly falsify the semantic-factorization implication. Membership and continuity establish an actual legal deformation between them. Membership alone does not establish that the gesture interface permits the path.

This certificate does not by itself falsify `p=>q`: `q` can remain true at both endpoints. Nor does it establish that the cue is absent from every minimal cue certificate in a declared finite catalogue. Those are separate universal tests.

The alternatives “a refuting drag from the selected start” and “the cue is true everywhere on `C`” are not exhaustive. Take

\[
C=\{-1,1\}\times[0,1],\qquad p(x,y)\equiv x>0.
\]

A continuous path from `(1,0)` cannot reach the negative sheet, yet the cue is false there. The same phenomenon occurs on a connected legal set if the declared gestures preserve an extra coordinate. A sound result must distinguish global truth, invariance on a semantic fiber, non-refutability under the declared protocol, and incomplete search.

### 2.1 Exact path checking

For a finite piecewise-rational path, verify its complete time partition, nonzero denominators, endpoint equations, agreement at every join, legal membership for **all** times, and task preservation for **all** times. Substitution reduces these obligations to univariate sign questions. Sturm decomposition must retain every root singleton and both time endpoints.

Endpoint tests are insufficient. On `C={(x,y):y=x^2}`, the segment `gamma(t)=(t,t)` has legal endpoints `(0,0)` and `(1,1)`, but `y-x^2=t(1-t)>0` for `0<t<1`.

### 2.2 Rational paths are a proper restriction

An exact rational expression can describe a path with irrational values at irrational times. That is distinct from requiring rational endpoint coordinates, and distinct again from allowing algebraic functions of time.

The legal set `{x:x^2=2}` has no rational state, so universal rational counterexample completeness is false. More strongly, rational endpoints do not guarantee a rational connecting path. Define

\[
C_E=\{(x,y):-1\le x\le0,\ y\ge0,\ y^2=x^3-x\}.
\]

The endpoints `(-1,0)` and `(0,0)` are connected by the exact algebraic path

\[
\gamma(t)=\bigl(t-1,\sqrt{(t-1)^3-(t-1)}\bigr),\quad0\le t\le1.
\]

The nonnegative root specifies the second coordinate uniquely. Nevertheless, no nonconstant rational arc lies on this curve.

**Proof.** The projective completion of `y^2=x^3-x` is a smooth cubic of genus one. Rational coordinate functions satisfying its equation on a real interval satisfy it as a rational-function identity. They extend to a morphism from the projective line to the smooth projective cubic. A nonconstant morphism would contradict Riemann–Hurwitz:

\[
-2=\deg(f)(2\cdot1-2)+\sum_P(e_P-1)\ge0.
\]

Thus every rational arc is constant. Every finite piecewise-rational continuous path is consequently constant as well. [R3]

A complete general path language must therefore permit semialgebraic algebraic arcs. A rational-path implementation can be sound and complete for a narrower, explicitly declared path grammar.

“Minimal rational counterexample” also requires an order. The witnesses in `(0,1)` have no least element in the usual real order. A canonical minimum can instead mean the first witness in a specified enumeration by numerator/denominator height and deterministic tie breaking. Such an enumeration need not terminate when real witnesses exist but rational witnesses do not.

## 3. Connectedness versus commanded reachability

**Theorem 3 — all-path reachability.** Fix a real-algebraic start `x_0` and define the legal semantic fiber

\[
F_{x_0}=\{x\in C:\tau(x)=\tau(x_0)\}.
\]

If the interface permits every continuous semialgebraic path in this fiber, a cue-true start can reach a cue-false state exactly when its connected component in `F_{x_0}` intersects `{x: not p(x)}`. This question is decidable, and a positive answer admits a finite exact semialgebraic path certificate. [R1, R2, R4]

**Proof.** The image of any continuous interval is connected, so a path cannot leave the start's connected component. Conversely, connected semialgebraic sets are semialgebraically path connected. Effective roadmap or triangulation algorithms compute connectedness and connecting paths. The endpoint constraints can be included in the same semialgebraic computation.

This theorem does not identify arbitrary declared gestures with all legal paths.

**Theorem 4 — bounded histories.** For a fixed maximum history length `L`, a fixed finite gesture grammar with real control parameters, and fixed semialgebraic trajectory graphs, existence of a legal history of length at most `L` satisfying a semialgebraic endpoint condition is decidable.

**Proof.** Enumerate the finitely many gesture-name words of length at most `L`. For each word, existentially quantify its start/end states and controls, impose the graph constraints and all-time legality of its finitely many trajectories, and impose the endpoint condition. Each branch is a finite real-field formula. Rational-only unknown controls require an additional restriction; they cannot be treated as real unknowns and then silently rounded.

### 3.1 Unbounded history can be undecidable even with compact legal geometry

**Theorem 5 — no general unbounded commanded-reachability algorithm.** The question whether a fixed rational start reaches a specified target using an unbounded finite sequence of rational continuous gestures is undecidable, even when the legal locus is a compact rational polytope and the trajectories are polynomial of degree at most two in state and time.

**Proof by explicit simulation.** Take a deterministic two-counter machine. Use a control vertex `e_i` of a finite simplex for instruction `i`, and encode a nonnegative counter value `n_j` by `z_j=2^{-n_j}`. The initial counter coordinates are both `1`. Let

\[
C=\Delta\times[0,1]^2.
\]

An increment has endpoint update `z_j->z_j/2`; a decrement has update `z_j->2z_j` with guard `z_j<=1/2`; a zero branch has guard `z_j=1`. Each instruction has the additional guard that control equals its source vertex. Its endpoint sends that vertex to the target instruction vertex. Interpolate linearly between the start and the endpoint. The entire gesture remains in `C`, and its formula has rational coefficients and degree at most two jointly in state and time.

Split self-loop instructions by adding intermediate control vertices. An unfinished gesture then has control in the relative interior of an edge and cannot start another instruction. Consequently, every reachable control vertex corresponds exactly to a machine configuration. The reachable counter coordinates remain powers of two by induction. The halting vertex is reachable if and only if the machine halts. A general reachability decision procedure would decide two-counter-machine halting, which is impossible. [R5, R6]

The declared formulas use no integer predicate: unbounded iteration supplies the computation. Setting task semantics to a constant makes every gesture task preserving. Observing only the halting-control coordinate turns this into an undecidable initial-state cue-refutation question. Duplicating the dynamics with an immutable hidden flag and observing `flag * halt_coordinate` makes equivalence of all finite observation traces undecidable as well.

Thus CAD decides the finite formulas, while unbounded iteration is an additional logical operation. Absence of a found history is not a proof of invariance unless a complete algorithm for the actual reachability fragment has been used.

## 4. Continuous epistemic hierarchy and memory

Use the observation protocols from Q100 explicitly. State identifiers and proof-certificate coordinates are verifier evidence, not extra reader observations. For `x in C`, let `Reach_G(x)` denote states reachable under the declared ordinary-gesture protocol, and let `Trace_w(x)` include visible statuses and observations for the labelled finite word `w`. If within-gesture observations are exposed, include those time-indexed observations in the trace.

Define equivalences by

\[
\begin{aligned}
x\sim_0y&\iff O(x)=O(y),\\
x\sim_1y&\iff O(x)=O(y)\ \land\ O(\operatorname{Reach}_{G}(x))=O(\operatorname{Reach}_{G}(y)),\\
x\sim_2y&\iff\forall w\in G^*,\ \operatorname{Trace}_w(x)=\operatorname{Trace}_w(y),\\
x\sim_3y&\iff\forall w\in(G\cup E)^*,\ \operatorname{Trace}_w(x)=\operatorname{Trace}_w(y),
\end{aligned}
\]

where `E` is the declared coupled-view command alphabet. E1 deliberately forgets which word reached an output, its order, timing, and multiplicity.

**Theorem 6 — refinement.** `~3 subseteq ~2 subseteq ~1 subseteq ~0` for arbitrary state cardinality.

**Proof.** The first inclusion restricts the word alphabet. Equal traces for every ordinary word imply equal initial observations and equal reachable-output sets: a successful word producing an output from one state produces the same visible output and status sequence from the other. The last inclusion is part of the definition of `~1`.

The refinement is strict in continuous semialgebraic examples:

1. **E0/E1.** On `[0,1]^2`, observe `O(x,h)=x`. The ordinary drag `(x,h)->((1-t)x+th,h)` sends `(0,0)` only to observation `0` and permits `(0,1)` to reach observation `1`. Initial observations agree.
2. **E1/E2.** On the unit circle, observe `O(u,v)=u` and permit positive quarter rotation. Its exact rational trajectory multiplies `(u,v)` as complex coordinates by `((1-t^2)/(1+t^2),2t/(1+t^2))`, `0<=t<=1`. Starting at `(0,1)` or `(0,-1)` gives the same unlabelled reachable-observation set, but the labelled quarter-rotation command ends at observations `-1` and `1` respectively. If partial drags are admitted, both reachable-observation sets are `[-1,1]`; if only full drags are admitted, both are `{-1,0,1}`.
3. **E2/E3.** On `[0,1]^2`, observe `O(x,h)=xh`, and let ordinary commands be identities. States `(0,0)` and `(0,1)` have identical ordinary traces. A product-view edit with `get(x,h)=x` and `put((x,h),t)=(t,h)` satisfies GetPut, PutGet, and PutPut. The request `t=1` reveals observations `0` and `1` respectively.

Their disjoint union with a visible constant tag gives one semialgebraic candidate witnessing all three strict inclusions. None requires a table enumerating continuous states.

If E1 instead records the endpoint response indexed by **every** finite command word, its answers for all prefixes reconstruct the complete trace; that proposed E1 collapses to E2. The strict hierarchy is therefore relative to the stated protocols. Pairwise distinguishability also does not establish that one reset-free destructive experiment can learn every state class.

### 4.1 Exact branch-memory and holonomy witnesses

Let the legal state circle have base map

\[
b(u,v)=(u^2-v^2,2uv).
\]

This is the degree-two covering of the circle. Concatenate two positive rational quarter-rotation arcs from `(1,0)` to `(-1,0)`. Its projected path traverses the base circle once and returns to its starting base value, while its lifted endpoint is the other point of the fiber. Unique path lifting proves that the loop acts by transposing the two branches. [R7]

This is a loop-holonomy witness because both the covering map and the lift protocol are specified. A path whose endpoints merely have the same base coordinates is only a base-return witness until such structure is established. Holonomy is not automatically visible: if `O` factors through `b`, the two sheets and all their lifted base traces have identical observations. The additional observation `u` in the preceding example makes the ordered branch response visible.

A history-dependent output can be certified by two legal histories reaching equal external control values but unequal outputs. A noninjective endpoint map certifies loss of one-step invertibility. These are distinct properties. Neither one alone establishes a physical hysteresis law, and reversible covering monodromy is not dissipative hysteresis. Fixed finite witnesses reduce to finite algebraic checks; universal absence of such histories does not escape Theorem 5.

## 5. Qualitative boundaries, codimension, and degeneracy

For a Boolean cue `p` on `C`, put `A={x in C:p(x)}`. Its exact relative change boundary is

\[
\partial_C A=\overline A^{,C}\cap\overline{C\setminus A}^{\,C}.
\]

Closure has a first-order definition using `forall epsilon>0 exists y` and polynomial distance constraints. This boundary is therefore effectively semialgebraic. To discuss codimension, use a semialgebraic stratification adapted to `C` and `A`, and measure dimensions relative to the relevant smooth legal stratum. A singular or non-pure-dimensional `C` has no single local ambient dimension.

For a continuous polynomial observation, a sign change crosses its zero set by the intermediate value theorem. The zero set is a candidate event set, not a guarantee of a qualitative change. For example, `x^2>=0` never changes truth; `x^2>0` does change truth at zero without changing between negative and positive polynomial signs. For piecewise-rational observations, branch boundaries and denominator exclusions also participate.

Codimension-one changes are only one part of the boundary. On `R^2`, the cue `x^2+y^2>0` changes at the origin, a codimension-two stratum. Therefore an auditor reporting only hypersurfaces cannot establish complete degeneracy coverage.

For a polynomial family `P(a,t)` describing a drag observation, discriminants, leading coefficients, endpoint evaluations, and pairwise resultants provide projection events where roots collide, enter or leave the time interval, change degree, or exchange order. They are candidates requiring exact specialization and sign analysis. A discriminant alone is insufficient. For `az^2+bz+c`, the loci `a=0`, then `b=0`, and complete coefficient nullification require separate treatment; `b^2-4ac>0` does not give two roots when `a=0`.

### 5.1 An exact global boundary formula

For `x in R^d`, the full relative cue boundary has the formula

\[
B_p(x)\iff C(x)\ \land\
\forall\epsilon>0\ \exists y\in\mathbb R^d,
\quad C(y)\land(p(y)\mathbin{\mathrm{xor}}p(x))
\land\sum_i(y_i-x_i)^2<\epsilon^2.
\]

**Proof.** The point `x` belongs to its own cue-truth class, so it is already in that class's relative closure. Membership in the other class's relative closure is exactly existence of an opposite-truth point in every positive neighborhood. This is equivalent to membership in both closures.

Quantifier elimination with `x` free computes this entire boundary. The formula has `2d+1` variables; a two-coordinate candidate therefore gives a five-variable query. This is not the same as scanning neighboring root sections on coordinate fibers. For `C={y=x^2}` and cue `x>0`, the origin is a relative boundary point although neither a horizontal nor a vertical legal fiber offers an opposite-truth neighbor approaching it. Coordinate-fiber scans can therefore certify a subset of walls while missing real walls.

Boundary membership also need not be constant on the original sign-invariant CAD cells. For `C=R^2` and `p=(x>0 and x(y^2-1)=0)`, a sign-invariant CAD may have the entire vertical line `x=0` as one cell, since the second polynomial nullifies there. Its intersection with the cue boundary is only the two points `(0,-1)` and `(0,1)`. A complete boundary computation therefore requires the boundary formula, an appropriate frontier refinement, or a separately proved adjacency procedure. Testing one original sample per cell does not suffice.

For a fixed semialgebraic continuous gesture template `Gamma_g(a,u,t)`, define a time event by

\[
\forall\epsilon>0\ \exists s\in[0,1],\quad
(s-t)^2<\epsilon^2\ \land\
p(\Gamma_g(a,u,s))\mathbin{\mathrm{xor}}p(\Gamma_g(a,u,t)).
\]

Conjoin the template's admissibility and all-time legality obligations, add `z=Gamma_g(a,u,t)`, and existentially project the controls, start, and time. The finite union over gesture names is the exact one-gesture accessible event locus. This is again a finite real-field construction, potentially using more auxiliary dimensions. It is a subset of `B_p` by continuity. Restriction to histories reachable from a chosen initial state introduces the separate unbounded-reachability issue of Theorem 5.

## 6. Repair–projection commutation and the actual product theorem

Let `pi:M->V` be surjective and `R:M->C` a retraction. Set `D=pi(C)`.

**Theorem 7 — exact descent criterion.** A function `r:V->D` with `pi R = r pi` exists if and only if

\[
\forall x,y\in M,\quad\pi(x)=\pi(y)\Rightarrow\pi(R(x))=\pi(R(y)).
\]

When it exists, it is unique and is a retraction onto `D`.

**Proof.** Necessity follows by applying `r` to the common projected value. For sufficiency, define `r(v)=pi(R(x))` for any `x` with `pi(x)=v`. The displayed implication makes this independent of the chosen preimage. Its value lies in `D`. If `v=pi(c)` with `c in C`, then `r(v)=pi(R(c))=pi(c)=v`. Surjectivity proves uniqueness.

If the data are semialgebraic, the descended graph is semialgebraic by existential projection. If `pi` is a quotient map and `pi R` is continuous, the descended function is continuous. Without the quotient hypothesis, continuity does not follow merely from existence. A supplied `r` is checked by the direct universal equality on `M`; a failure has an exact algebraic counterexample by Theorem 1.

Single-view commutation does **not** imply product geometry. The curved parabola

\[
C=\{(x,x^2):x\in\mathbb R\},\qquad R(x,y)=(x,x^2)
\]

commutes with the first-coordinate projection and its identity repair. Conversely, a product legal set does not force every repair to commute: `C=R x {0}` has the retraction `R(x,y)=(x+y,0)`, which does not descend along the first projection.

**Theorem 8 — product characterization with sufficient hypotheses.** Suppose `M=U x V` is a nonempty Cartesian product, `R` is a retraction onto `C`, and `R` commutes with **both** coordinate projections via repairs `r_U` and `r_V`. Then

\[
R(u,v)=(r_U(u),r_V(v)),\qquad C=r_U(U)\times r_V(V).
\]

**Proof.** The two commutation equalities determine the two coordinates of `R`. A retraction has image exactly `C`. The image of the displayed coordinatewise map on the full Cartesian domain is exactly the Cartesian product of its two images. Conversely, any two retractions yield such a product retraction. If `M` itself is constrained rather than a Cartesian product, the image conclusion need not follow.

There is also a topological obstruction to demanding continuous repairs indiscriminately. A continuous retraction `R^2->S^1` would restrict to a retraction of the closed disk onto its boundary. On fundamental groups, its composition with boundary inclusion would be both the identity on `Z` and a map factoring through the trivial group, a contradiction. [R7] A circle repair must therefore change the ambient domain or relax global continuity/retraction requirements. A nearest-point rule does not avoid this obstruction.

## 7. Clearance, conditioning, and quantization

Let `A` be a declared usable state locus and `B` a declared forbidden locus. The distance

\[
\mu=\inf\{\|a-b\|:a\in A,\ b\in B\}
\]

must be distinguished from its attainment. If one set is empty, record the chosen convention explicitly, such as `+infinity`; do not manufacture a finite minimizer. For nonempty rational semialgebraic sets, a finite infimum is real algebraic: the set of attainable squared distances is semialgebraic over the rationals, and its finite endpoint is definable over the rationals.

**Theorem 9 — exact positive clearance.** There is positive uniform clearance if and only if

\[
\exists r>0\;\forall a\in A\;\forall b\in B,\quad\|a-b\|^2\ge r^2.
\]

This is decidable. If it holds, a strictly positive rational lower bound exists by choosing a rational smaller than a positive real bound. If it fails, the exact zero-clearance obligation is

\[
\forall\epsilon>0\;\exists a\in A,b\in B,\quad\|a-b\|^2<\epsilon^2.
\]

**Proof.** These are the definitions of a positive lower bound and of zero infimum for a nonnegative distance. Rational density supplies the rational positive lower bound. Both formulas belong to real closed fields.

Zero clearance does not imply an attained collision: `(0,1)` has zero distance from `{0}` while remaining disjoint. Pointwise positivity does not imply uniform positivity: `h(t)=t` on `(0,1)` is positive everywhere and has infimum zero. On a nonempty compact set, a continuous strictly positive `h` does have a positive minimum, by attainment of the minimum. A margin certificate must state whether it proves pointwise positivity, a uniform bound, or attainment.

If the usable set is the entire equality-constrained legal locus and the forbidden set is its ambient complement, ambient free-drag clearance is zero at every legal boundary point. For example, every point of a parabola is arbitrarily close to points not on the parabola. Positive constrained-motion clearance instead needs an intrinsic metric or a separate forbidden set; it cannot be inferred from equality constraints.

### 7.1 Task separation and noise

Define

\[
\Delta=\inf\{\|G(x)-G(y)\|:x,y\in C,\ T(x)\ne T(y)\}.
\]

Independent observation errors of norm at most `epsilon` cannot create a cross-task collision when `2 epsilon<Delta`, by the triangle inequality. For any `epsilon>Delta/2`, the defining infimum gives a pair at distance less than `2 epsilon`, whose midpoint is consistent with both tasks. At equality, safety depends on whether the infimum is attained. An exact test for a specified closed error radius is the absence of a task-distinct pair with distance at most `2 epsilon`.

A Lipschitz/conditioning bound is likewise a precise pairwise formula, for example

\[
\forall x,y\in C,\quad\|F(x)-F(y)\|^2\le L^2\|x-y\|^2.
\]

It is decidable for a supplied rational `L`. A derivative bound along a nonconvex legal locus does not by itself imply this Euclidean pairwise bound, because the straight segment between two legal points may leave the locus.

### 7.2 Quantization

A fixed rational grid on a bounded rational viewport has finitely many threshold hyperplanes. Its cells, tie convention, and task-adequacy condition

\[
Q(G(x))=Q(G(y))\Rightarrow T(x)=T(y)
\]

are finite semialgebraic data. The distance to the finite threshold set gives a stability margin; zero threshold margin does not itself prove a cross-task collision. The kernel condition must still be checked.

An unrestricted floor function on the entire real line is not semialgebraic: its integer-valued image is infinite and discrete, whereas a semialgebraic subset of the line is a finite union of intervals and points. A global unbounded-grid primitive therefore cannot be silently included in an RCF completeness claim.

## 8. Exact curved and irrational stratum closure

### 8.1 One variable

Let `P` be the finite list of rational univariate polynomials appearing in the domain, branch guards, denominators, claims, and required observations. Remove identically zero polynomials while preserving their zero signs. Use the square-free part of the product of the remaining nonconstant polynomials to locate every distinct real root.

For a square-free polynomial `f`, form its Sturm sequence

\[
s_0=f,\quad s_1=f',\quad s_{i+1}=-\operatorname{rem}(s_{i-1},s_i).
\]

At endpoints that are not roots, the difference of sign-variation counts gives the number of distinct roots between them. Rational root bounds and interval bisection produce pairwise disjoint rational isolating intervals. Exact root sections are encoded by the polynomial and interval, not by rounding.

The decomposition consists of every root singleton and every intervening open interval, including unbounded intervals when required. Evaluate each original polynomial, with its original multiplicities, on these cells. Square-free reduction is used to locate roots; replacing the original polynomial's sign by the sign of its square-free part is invalid.

**Theorem 10 — univariate completeness.** Each input polynomial has constant sign on every cell, and the cells partition the entire real line. Restricting to those cells satisfying the domain formula gives a complete all-codimension partition of the domain.

**Proof.** Every real zero is listed by the verified root count. A nonzero continuous polynomial cannot change sign on a root-free interval. Singleton signs are decided exactly at the isolated algebraic root. Every real number is either one of the ordered roots or belongs to exactly one complementary interval. Boolean combinations of the polynomial signs are therefore constant on each cell.

For `p(t)=(t^2-2)^2`, the five signs are `positive, zero, positive, zero, positive`, with algebraic zero sections at `-sqrt(2)` and `sqrt(2)`. Consequently:

- `forall t in R, p(t)>=0` is true.
- `forall t in R, p(t)>0` is false, with exact algebraic counterexamples.
- `forall t with t^2!=2, p(t)>0` is true on its explicitly restricted domain.

The original strict inequality cannot be certified on all reals by improving the partition.

### 8.2 Two variables

For input polynomials in `(x,y)`, a full two-dimensional CAD procedure first computes an appropriate projection set in `x`. A sound full projection accounts for coefficient vanishing, contents, square-free factors over `Q(x)`, discriminants, and pairwise resultants. Isolate the real roots of the projection set. Over each open base interval, the nonzero factors have fixed degree and nonintersecting continuous root functions; these define root sections and the sectors between them. Over every algebraic base point, specialize **all** input polynomials exactly, including degree drops and identically zero specializations, and isolate the specialized `y` roots. [R1, R2]

The union of all lifted sections and sectors over all base cells covers the plane. It includes dimension-two regions, dimension-one curves and vertical fibers, and dimension-zero intersections or endpoints. A sample sign determines an entire lifted cell only after the required projection/delineability obligations have been established. Unverified numerical samples are not universal certificates.

For `D(b,c)=b^2-4c`, the three root-relative cells are `c<b^2/4`, `c=b^2/4`, and `c>b^2/4`; the middle cell must be retained. This particular family can be handled by an exact rational polynomial coordinate transformation. That special method is not a full general CAD algorithm for every bivariate polynomial family.

A one- or two-dimensional parameter domain does not imply a one- or two-dimensional total algebra problem if independent layout variables remain. For `p(theta,lambda)=lambda` with unrestricted positive and negative layouts, no partition of `theta` alone makes the observation sign constant. One must stratify the joint parameter/layout domain, prove layout-uniform signs, or quantify layouts out when only the truth of the final claim is needed.

### 8.3 Full coefficient/subresultant projection in arbitrary dimension

The full projection operator used by the algebraic baseline has a stronger mathematical justification than a dimension-two-only argument. For each polynomial in its last variable, include every coefficient, every principal subresultant coefficient of every nonconstant reductum with its derivative, and the principal subresultant coefficients for every pair of nonconstant reducta. A reductum is the polynomial obtained by deleting terms above a chosen last-variable degree. Zero and nonzero constant projection polynomials require no further splitting. This is a full Collins-style projection operator, with possibly redundant polynomials. [R11]

**Theorem 10a — full-projection lifting induction.** Over a connected base cell on which this projection set is sign invariant, every input polynomial is either identically zero on the entire cylinder or has delineable real roots with constant multiplicities. Roots of different input polynomials are either identical sections or disjoint sections. Consequently, lifting by every ordered real root section and complementary sector yields sign-invariant connected cells. Induction establishes this result in every finite dimension.

**Proof.** Coefficient sign invariance fixes which coefficients vanish everywhere on the base cell. If all vanish, the original polynomial is zero for every last coordinate over every base point. Otherwise choose its highest nonvanishing coefficient; its reductum has constant degree on the cell and equals the original specialization there.

The principal-subresultant zero pattern fixes the degree of the specialized gcd of that reductum with its derivative. Constant degree and constant gcd degree fix the number of distinct complex roots. Around a base point, choose disjoint small disks around its distinct complex roots. Continuity of roots as a multiset preserves the total multiplicity in each disk. Each disk has at least one root at nearby base points. Constancy of the total distinct-root count forces exactly one distinct root in each disk, with the original multiplicity; splitting or merging would change that count. Hence roots continue locally and multiplicities are locally constant. A real root remains real, since otherwise its distinct conjugate would also lie in the same small disk. The ordered real roots therefore define global continuous functions on the connected base cell.

The same subresultant criterion fixes each pairwise gcd degree. The multiplicities of roots of each separate polynomial have already been fixed. A root pair that coincides at a base point but not arbitrarily nearby would add a common root at that point. Existing common-root pairs cannot disappear at that point by continuity. The gcd degree would consequently increase, contradicting constancy. Thus pairwise root coincidences are locally constant and, on a connected cell, globally fixed.

Sections are graphs of continuous semialgebraic root functions over a connected cell. Sectors between consecutive ordered functions are also connected. A polynomial is zero on its own sections and nonzero with constant sign on every other connected section or sector. This proves the lifting step. The initial univariate step is Theorem 10, so induction proves the statement.

The highest omitted principal subresultant index need not be separately inserted: after fixing the degrees, its nonzero status is determined by nonzero leading coefficients (or by the standard convention assigning the last index value one). This argument uses all coefficients and reducta. It does not justify replacing them by a reduced discriminant/resultant projection without the corresponding well-orientedness or delineating conditions.

A public two-variable limit is therefore an implementation validation or resource limit, not a mathematical undecidability boundary. Generalizing an implementation still requires checking its algebraic-tower arithmetic, specialization, quantifier aggregation, and resource behavior; the theorem does not make those code checks unnecessary.

### 8.4 Hermite certificates

For a monic square-free `f` of degree `n`, use the rational algebra `A=Q[t]/(f)`. The Hermite trace form for a polynomial `q` is

\[
H_q(u,v)=\operatorname{Tr}(m_{quv}).
\]

Its signature equals the sum of `sign(q(alpha))` over the real roots of `f`. Exact rational congruence elimination determines the signature. This gives an alternative exact root/sign certificate; it does not remove the need to isolate and cover all relevant strata. [R2, R8]

### 8.5 Connected sign-profile fibers

A sign profile is a fixed finite tuple of observation signs. The minimum number of arbitrary sign-constant subsets partitioning a domain is the number of realized profiles. The minimum number of **connected** sign-constant subsets is the sum of the numbers of connected components of the profile fibers.

For a finite partition into connected semialgebraic cells, these connected components can be recovered by a graph: join two retained cells when one intersects the closure of the other. Checking this incidence is itself a semialgebraic decision problem. Intersecting their closures only at an omitted point does not create an edge.

**Proof.** The union of a connected set with a connected set meeting its closure is connected. Hence every graph-connected union is connected. For two different graph classes, neither union meets the closure of the other in the retained domain. Since the cell list is finite, their unions are relatively closed, and their complements are relatively closed. They therefore form disjoint relatively open-and-closed subsets. They are exactly the connected components. No assumption that every raw CAD cell closure is a union of raw CAD cells is needed for this criterion.

These minima are relative to the declared observations. They do not minimize over all possible visual explanations, and connected unions need not be smooth strata or single CAD cells.

## 9. Polynomial identities, cone proofs, and SOS limits

For assumptions `e_i=0`, `g_j>=0`, a certificate identity

\[
f=\sum_i a_i e_i+\sum_\nu c_\nu s_\nu^2\prod_{j\in J_\nu}g_j,
\qquad c_\nu>0,
\]

proves `f>=0`. The verifier expands both sides with exact coefficients and compares them coefficientwise. If an inequality factor is declared strict, products with all strict factors and a provably nonzero square may provide strict positivity; a nonzero polynomial is not necessarily nonzero at every state. An equality proof must not treat nonnegative terms as zero without justification.

An infeasibility identity, for example `-1` equal to an ideal term plus a preordering term, proves emptiness. Full Positivstellensatz systems and the smaller direct cone identity above are different proof languages. Completeness theorems for the former do not establish completeness of an arbitrary bounded cone grammar. [R9]

**Theorem 11 — bounded real certificate search.** Fix the number of SOS terms, their monomial degree bounds, and the multiplier templates. Existence of coefficients **over the reals** making the identities and sign constraints hold is a finite real-field problem, hence decidable. A successful search admits algebraic coefficients.

**Proof.** Assign an unknown real variable to each template coefficient. Coefficient comparison gives finitely many polynomial equations; positive weights and other restrictions add polynomial inequalities. Apply Theorem 1.

This does not establish completeness of rational-coefficient SOS search. There exist rational polynomials that are sums of squares over the reals but are not sums of squares over the rationals. [R10] Nor is every nonnegative polynomial a polynomial SOS. A rational arithmetic verifier can soundly check every rational identity it receives while a separate CAD algorithm supplies complete semantic decisions for its admitted real-field fragment.

If rational coefficients are restricted to a finite height bound, enumeration is finite and complete for that bounded grammar. If coefficients are real algebraic, exact algebraic arithmetic can verify a larger complete real-template search. If rational coefficients have no height bound, real feasibility alone does not settle their existence.

## 10. Premise-driven synthesis and non-leakage

A substrate policy must specify more than a list of function names. It supplies native constructors, typed inputs available from the premises, permitted observations, interpretations of those constructors and observations, allowed deduction rules, and the permitted relation between a spatial observation and the formal claim. The bridge is checked under those definitions; an arbitrary user assertion `p(rho(theta))=>phi(theta)` is not a proof rule.

**Theorem 12 — extensional provenance obstruction.** No classifier depending only on the denoted function `rho` can distinguish all oracle-free constructors from constructors that call an answer oracle and return the same result.

**Proof.** Given a native program returning `rho(theta)`, form a second program that calls the oracle, discards its answer, and returns the identical value. Their denotations are equal. An extensional classifier assigns them equal results, although their execution provenance differs.

Consequently, a policy checker examines typed source syntax and dependency edges. A forbidden dependency remains forbidden after multiplication by zero or algebraic cancellation. Finite loop-free syntax makes this audit decidable. It establishes compliance of the supplied source, not the historical origin of an opaque rational constant or the conceptual necessity of geometry.

If arbitrary total constructors are admitted, universal runtime oracle non-use is undecidable. Given a machine `P`, construct the total program on input `n` that simulates `P` for `n` steps, calls the oracle exactly if that bounded simulation halts, and returns zero. It is oracle-free for every input exactly if `P` never halts. [R5]

Using the claim's syntax to select a proof search is not itself answer-oracle access. A premise-driven construction may legitimately use declared input coefficients through permitted arithmetic constructors. Whether a direct polynomial-to-coordinate plot is acceptable must be decided by the policy. A universal claim's truth value alone does not determine that policy.

### 10.1 A complete finite synthesis theorem

**Theorem 13 — finite policy synthesis.** Assume:

1. A finite typed constructor signature and a finite dictionary of constants and premise inputs.
2. A fixed maximum construction size, so the set `T_K` of admitted construction terms is finite.
3. Semialgebraic graph interpretations for every constructor and observation.
4. A fixed sound, effectively checked interpretation/bridge discipline.
5. Complete decision and certificate production for the resulting finite real-field obligations.

Then synthesis of an accepted construction is decidable and complete **relative to `T_K`**.

**Proof.** Enumerate every well-typed admitted term. For each, check syntax, totality, uniqueness where required, all-domain legality, bridge obligations, and the universal observation claim. These are finitely many finite real-field decisions. A successful term has a complete sign decomposition produced from its actual polynomials, not a user-supplied partition. If all terms fail, their checked failures certify absence from this finite grammar. No input proof certificate is required.

If constants are unrestricted real unknowns but the term templates remain finite, quantify their coefficients and obtain a related decidable template-synthesis theorem; successful constants can be algebraic. This is a different output language from rational-only constructors.

Unbounded enumeration of a recursively enumerable construction grammar is at most a semidecision method unless a separate complete decision theorem applies. Permitting natural-number witness constructors, arbitrary programs, or unrestricted arithmetic theories can encode integer Diophantine existence or halting. Theorem 13 does not generalize by removing its bounds without further hypotheses.

### 10.2 Failure of construction search versus failure of entailment

The following facts must not be conflated:

- The formal claim is false at an intended input.
- The optional substrate axioms do not entail the claim in the declared model class.
- No admitted construction realizes a proof in the chosen grammar.
- The search did not find a certificate within its resources.

A true real-field claim can have no admissible geometric term when, for example, the policy supplies no term of the required output type. There is then no countermodel to the true claim. Exhaustion of a finite construction grammar supports `NO_ADMISSIBLE_CONSTRUCTION` for that grammar, or `INCONCLUSIVE` in a schema without such a status; it does not support `REJECTED_INSUFFICIENT_SUBSTRATE`.

Similarly, a rejected oracle-dependent trial term does not prove that the claim has no policy-compliant construction. A post-hoc-plot verdict diagnoses the displayed source term. It cannot be a general theorem about the claim merely because one trial term leaked an answer.

A missing-stratum verdict needs a precise scope. For a supplied purported cover, exhibit an omitted point and verify the asserted generic cells. When synthesis starts from claim plus policy alone, a generated lower-dimensional counterexample is a counterexample to the universal claim. It may additionally diagnose a generic-true/boundary-false pattern, but there was no supplied proof partition whose omission could be presumed.

## 11. Exact minimal ambient support and countermodels

Let `B` be the fixed background interpretation and let `A_1,...,A_m` be the nominated optional axioms. For `S subseteq {1,...,m}`, define `A_S` as their conjunction. For a fixed claim interpretation, support means

\[
B\models\forall\theta\in\Theta\;\forall\lambda,
\quad A_S(\theta,\lambda)\Rightarrow\varphi(\theta,\lambda).
\]

**Theorem 14 — finite semantic support classification.** If `B`, `A_i`, `Theta`, and the interpreted claim belong to the declared real-field fragment, complete classification of all `2^m` subsets is decidable. A failing subset has an exact real-algebraic assignment satisfying its retained axioms and falsifying the claim.

**Proof.** For each subset decide

\[
\exists\theta,\lambda,\quad
\theta\in\Theta\land B(\theta,\lambda)\land A_S(\theta,\lambda)
\land\neg\varphi(\theta,\lambda).
\]

Unsatisfiability establishes support; satisfiability gives an algebraic countermodel assignment. The complete finite classification identifies every inclusion-minimal support, the minimum support cardinality, and every support attaining that cardinality. These are distinct outputs.

The background arithmetic, constructor meanings, coordinate frame, and observation interpretation are never removed unless explicitly nominated. Combining two axioms into one conjunction changes cardinality. A minimum therefore concerns the fixed nominated list, not an absolute number of mathematical principles.

The full substrate must be satisfiable. If layout axioms depend on the parameter, nonvacuous construction for every parameter additionally requires

\[
\forall\theta\in\Theta\;\exists\lambda,\quad B(\theta,\lambda)\land A_{\rm full}(\theta,\lambda).
\]

One satisfying layout suffices only in the parameter-independent case. Construction totality and interpretation obligations must also be rechecked under each weakened subset when they depend on the removed axioms.

Support minimality for a **fixed construction** differs from minimality over **all admissible constructions**. A countermodel to one construction's observation statement does not rule out another construction. Joint optimization in a finite grammar requires classifying `exists rho in T_K: valid(rho,S)` for each subset. Failure means every admitted term fails, with the appropriate evidence for each; the countermodels need not be the same assignment.

As a concrete substrate example, construct `O=(0,0)` and `P=(t,0)` from the premise `t`, and define quadrance by the declared one-axis Gram coefficient `g`. The observation is `g t^2`. The axiom `g>=0` proves its universal nonnegativity by a one-term cone identity. Dropping the axiom permits `g=-1,t=1`, a substrate-preserving countermodel. This construction does not read the target's answer bit. The exact support is `{g>=0}` relative to the stated bilinear interpretation.

For arbitrary theories, non-entailment need not admit a finite rational or algebraic assignment in the chosen schema. The concrete countermodel theorem above depends on the finite semialgebraic model class; it is not a general countermodel-generation theorem for all mathematics.

## 12. Pareto comparisons

Candidates are compared only under an explicit common semantic contract, resource convention, observation regime, and measurement units. A repeated contract identifier is a declaration, not a proof that two different task interpretations coincide.

For each comparable coordinate specify its order: set inclusion for supported capabilities, Boolean implication for compliance properties, numerical order for safety margins, and reverse order for a cost. Candidate `A` dominates `B` exactly when it is no worse in every coordinate and strictly better in at least one. Unknown values remain unknown; they do not become zero. This preserves genuine incomparability and introduces no weighting.

When all coordinates are finite real-field obligations, semialgebraic set inclusions, or exact algebraic numbers, dominance is decidable. Coordinates referring to unrestricted E2 trace equivalence or generated reachability do not inherit that conclusion. They need a bounded protocol, an exact finite quotient whose preservation has been proved, or a separately justified decidable dynamics fragment.

## 13. Sharp logical boundary

| Problem | Exact conclusion |
| --- | --- |
| Finite first-order formulas over real closed fields, rational input coefficients, arbitrary finite degrees | Decidable. |
| Real-algebraic counterexamples to false rational semialgebraic formulas | Complete exact witness language. |
| All-path connectedness in a semialgebraic legal semantic fiber | Decidable by effective real algebraic topology. |
| Fixed-length histories with finitely described semialgebraic gestures | Decidable over real controls. |
| Unbounded generated-gesture reachability | Undecidable in general, even in the compact polynomial construction of Theorem 5. |
| Finite term grammar plus complete real-field validity backend | Complete synthesis relative to that grammar. |
| Bounded real SOS templates | Decidable; witnesses may require algebraic coefficients. |
| Rational-only direct SOS certificates | Sound when checked; not complete for real SOS, even with rational target coefficients. |
| Rational points or rational path existence | Different arithmetic/geometric questions; real feasibility does not establish them. |
| Integer Diophantine existence | Undecidable. |
| Arbitrary program provenance/runtime oracle non-use | Undecidable. |

Hilbert's tenth problem supplies no undecidability result for ordinary real polynomial geometry merely because degrees are not fixed in advance. Conversely, an integer-domain undecidability result need not require unbounded degree: flatten a polynomial computation into addition and multiplication gate equations, then sum their squares. The resulting single polynomial has degree at most four, and has an integer zero exactly when the original computation constraints have an integer solution. The domain and unbounded computational quantification are decisive.

No assertion about the current status of Hilbert's tenth problem over the rational numbers is needed for these results. The real/rational distinction is already forced by the explicit algebraic-state, elliptic-path, and rational-SOS counterexamples above.

An implementation must report `INCONCLUSIVE` when an input exceeds its admitted fragment, a necessary algebraic witness cannot be serialized, a proof search exhausts its resource budget, or its dynamics question has no invoked complete method. The status is not evidence that the mathematical claim is false, independent, or unprovable.

## 14. Evidence and freeze semantics

A standalone checker can validate exact finite evidence without trusting the producer. Its trusted basis comprises its parser, exact arithmetic, proof-rule implementation, and any recomputed decomposition or algebraic sign procedure. Recomputing the same report does not constitute independent implementation if producer and checker import the same unverified routines.

Adversarial tests must target each claimed obligation: all-time path legality; rational denominator signs; square-free root counts and isolation; sign at algebraic sections; exact coefficient identities; complete all-codimension coverage; every retained/removed axiom; source-level forbidden dependencies; direct repair equations; and every Pareto coordinate. A test rejects a forged certificate only when rejection is attributable to the violated contract, not to an unrelated malformed field.

A SHA-256 manifest proves equality with recorded bytes when hashes are checked. It does not prove when a holdout was authored, whether its author saw the code, or whether an earlier attempt ran. A blind attempt-one claim therefore additionally requires an independent holdout-author protocol, an immutable chronological freeze record, and a first-run record. Tests can be non-mutating with respect to the frozen source while writing separately located result artifacts.

## 15. Concrete finite synthesis and audit fragment

The following implementation contracts are narrower than several general theorems above.

### 15.1 Native finite construction search

The concrete construction catalogue is generated from the policy before target matching. Each coordinate is an affine polynomial in declared premise parameters, with constants and coefficients drawn from finite policy alphabets and a bound on the number of nonzero parameter coefficients. Constructor coordinates exclude layout variables. Points use pairs of these coordinates. Native observations are coordinate selection, determinant orientation of two vectors from the native origin, and quadrance from the declared symmetric Gram matrix. Gram entries and optional ambient axioms depend only on layout variables. A bounded number of square or negation wrappers completes the finite observation language.

**Theorem 15 — catalogue completeness.** Exhaustive enumeration of the permitted affine coordinates, the permitted native observations, and every admitted wrapper word produces every polynomial observation value denoted by this finite grammar. Deduplication by exact polynomial identity preserves this claim.

**Proof.** Every permitted coordinate appears by enumeration of its finite coefficient tuple. Coordinate observations select an enumerated coordinate; quadrance enumerates both coordinates of its vector. Every determinant is `ad-bc`, with all four coordinates enumerated. Deduplicating coordinate products loses no polynomial product value because multiplication is commutative, and each retained product has a valid coordinate witness. Enumerating all ordered pairs of retained products therefore produces every determinant value. For wrappers, induction on depth applies: future permitted operations depend only on the current polynomial value. If the same value first appeared at a smaller depth, applying the same continuation there yields the same final value using no greater depth. Retaining its first construction witness is sufficient.

The target is matched by exact polynomial identity against this completed catalogue; it is not supplied to the catalogue generator as a point-coordinate oracle. The exact identity supplies the interpretation relation between the synthesized observation and the target residual. A policy declaring forbidden answer/oracle operations is rejected under the stated syntax rule, even if native alternatives also appear in its operation list. This is a policy-declaration rejection; it does not recover historical answer dependence from arbitrary equal-denotation formulas.

One complete joint CAD for domain, target, and every optional-axiom atom suffices to classify every axiom subset. Each cell fixes every atom's truth. For each subset, select exactly the cells satisfying its retained axioms and domain, and test the target on every selected cell. This proves the subset classification in Theorem 14 without `2^m` separate CAD runs. The dimension of this query is the total parameter-plus-layout count; the final executable accepts every positive finite such count.

### 15.2 Audit scope and margins

A finite piecewise-rational map has a sufficient exact continuity certificate when its selected branch domains form a closed cover relative to `M`, every branch denominator is nonzero on its domain, and branch values agree on every overlap. Each rational branch is continuous on its domain. For any closed target set, the global preimage is the finite union of its closed preimages in the closed branch domains, hence is closed in `M`. This is the finite pasting argument. Range in `C` and identity on `C` are additional retraction obligations; continuity alone proves neither.

The bounded drag grammar searches rational endpoint candidates and specified segment or repair-of-segment constructions. Every emitted path is checked on its entire parameter interval. Exhausting that finite search proves no more than failure to find a witness in that grammar; it does not prove absence of another legal path or history.

Coordinate and continuous piecewise-rational projection commutation and universal cue tests are direct semialgebraic obligations. The complete relative-boundary report is computed separately from coordinate-fiber witnesses and commanded events. Public candidate and synthesis declarations admit every positive finite state or joint parameter/layout dimension. Quantified auxiliary obligations use the same full-projection CAD justified by Theorem 10a. This does not change the unbounded-history boundary of Theorem 5.

The complete boundary computation uses the following exact reductions before general quantifier elimination:

1. **Constant cue.** If the cue is universally true or universally false on the legal locus, its relative boundary is empty. The corresponding universal statement is checked.
2. **One-dimensional adjacency.** A complete univariate sign decomposition gives every point and intervening interval. A retained point is a cue boundary exactly when a retained immediately adjacent interval has opposite cue truth. No boundary lies in an open interval where both legal membership and cue truth are constant.
3. **Separable product.** If the legal formula is a verified Cartesian product `D_1 x D_2` and the cue depends only on coordinate `i`, its boundary is `boundary_{D_i}(A_i)` times the other factor. For necessity, projection of arbitrarily close opposite-truth points gives arbitrarily close opposite-truth coordinates. For sufficiency, hold the other coordinate fixed while approaching in coordinate `i`. Taking the Cartesian products of the exact one-dimensional cells therefore produces the complete boundary, including retained endpoints.
4. **Verified graph parametrization.** If a valid one-branch rational retraction has the form `R(x,y)=(x,f(x))`, or its coordinate transpose, it supplies a homeomorphism `g:D->C`, where `D` is defined by nonzero denominators and `g(u) in C`. Every legal state lies on this graph because the retraction fixes it. The retained coordinate of `g(u)` equals `u`, so `g` is injective; the coordinate projection is its continuous inverse. The rational graph map is continuous on `D`. Homeomorphisms preserve relative closure and complement, so the complete one-dimensional boundary of the pulled-back cue maps exactly to the boundary in `C`.
5. **Polynomial zero set on a regular product.** Suppose every one-dimensional product factor has nonempty interval part and every retained point is adjacent to a retained interval. Exact univariate CAD checks these hypotheses. The Euclidean interior of the product is then dense in the product. A nonzero polynomial cannot vanish on a nonempty Euclidean open set. Its zero set consequently has empty relative interior in this product and is relatively closed; its relative boundary is exactly its zero set. This settles equality and disequality cues. It also settles a strict or weak comparison when a separately verified fixed weak sign makes its truth set equal to the zero set or its complement. Identically zero polynomials and universally constant comparisons were already handled by the first reduction.
6. **General relative-boundary quantifier elimination.** In every remaining case, evaluate the formula from Section 5.1 with the candidate coordinates free. The implementation uses `|y_i-x_i|<epsilon` for every coordinate instead of the squared Euclidean norm. These define the same relative closure: in dimension `d`, `||v||_infinity<=||v||_2<=sqrt(d)||v||_infinity`. The query has `2d+1` variables and quantifier suffix `forall epsilon, exists y_1,...,y_d`. All free-coordinate cells on which this sentence is true constitute the exact boundary, with their dimensions and exact samples.

Each reduction computes the same relative topological boundary `B_p`. It is therefore an upper bound, by set inclusion, on the event locus attainable by permitted continuous gestures. It is not asserted to equal `Sigma_G` for an arbitrary directed gesture interface. Exact event times along each emitted legal path and the separately labelled coordinate-fiber witnesses retain their narrower meanings. The report does not infer access to every boundary point, an initial-state reachable component, or full history equivalence from the boundary calculation.

The general auxiliary CAD can be substantially more expensive than a special reduction because it projects additional variables and quantifier blocks. A timeout or imposed resource limit yields no decision for that run. It does not establish an undecidability boundary or a missing mathematical case in the full projection theorem.

For a polynomial slack `h`, suppose the certificate proves `h(x)>=m` on a usable locus and `||grad h(z)||^2<=B` on the ambient region. Let `x` be usable and let the straight segment from `x` to `y` remain in that region. If `m>0` and

\[
B\,\epsilon^2<m^2,\qquad\|y-x\|\le\epsilon,
\]

then `h(y)>0`.

**Proof.** Along the segment, the fundamental theorem of calculus and Cauchy–Schwarz give `|h(y)-h(x)|<=sqrt(B)||y-x||<=sqrt(B) epsilon<m`. Subtract from `h(x)>=m`. Thus `h(y)>0`. The condition is only asserted when `B>=0` and the gradient bound has been verified. A zero-margin certificate proving `h>=0` and exhibiting a legal state with `h=0` establishes an attained zero minimum. It does not cover an unattained zero infimum; that requires the separate formula in Section 7.

The optional repair-conditioning certificate also checks the actual rational repair derivatives. For branch `R_i`, differentiate each coordinate quotient `N/D` as `(D partial_j N - N partial_j D)/D^2`, then verify

\[
\|D R_i(z)\|_F^2
=\sum_{a,j}(\partial_j(R_i)_a(z))^2\le B
\]

on that branch's guarded ambient domain. Denominator nonvanishing has already been established by map validity. The result gives a Lipschitz constant `sqrt(B)` along every ambient straight segment.

**Proof.** Pull back the finite semialgebraic branch domains along the segment `z(t)=x+t(y-x)`. Each inverse image is a finite union of intervals and points. The endpoints of those intervals give a finite subdivision on whose open intervals one rational branch applies throughout. For that interval,

\[
\left\|\frac{d}{dt}R_i(z(t))\right\|_2
\le\|D R_i(z(t))\|_F\,\|y-x\|_2
\le\sqrt B\,\|y-x\|_2.
\]

Integrate on each interval, use the already proved continuity and branch agreement at subdivision endpoints, and sum the interval lengths, which total one. This gives `||R(y)-R(x)||_2<=sqrt(B)||y-x||_2`. The conclusion is a global pairwise Lipschitz bound on `M` when `M` is convex; otherwise its stated scope remains pairs whose segment lies in `M`. A failed derivative-bound query produces a counterexample to the proposed bound, not a proof that the repair has no finite Lipschitz constant.

Pareto comparison of such reports compares the **verified bound vectors and certified property sets**. A larger supplied lower bound need not mean a larger optimal clearance. An absent drag witness is not a certified invariant. Unknown coordinates prevent a dominance conclusion and do not, by themselves, establish a genuine mathematical tradeoff. Full optimal continuous Pareto comparison is a different contract.

## References

[R1] Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey*, especially Theorems 2.1 and 2.4 and the roadmap discussion. Author-hosted manuscript: https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf .

[R2] Saugata Basu, Richard Pollack, Marie-Francoise Roy, *Algorithms in Real Algebraic Geometry*, second edition. Author-hosted download page: https://www.math.purdue.edu/~sbasu/bpr-posted1.html . Chapters on real roots, cylindrical decomposition, quantifier elimination, and roadmaps.

[R3] Kiran Kedlaya, MIT 18.726 lecture notes, *Divisors on curves and Riemann–Roch*, including Riemann–Hurwitz: https://ocw.mit.edu/courses/18-726-algebraic-geometry-spring-2009/resources/mit18_726s09_lec15_divisors2/ . Genus-one cubic background: Andrew Sutherland, MIT 18.782, Lecture 26, https://math.mit.edu/classes/18.782/2013fa/LectureNotes26.pdf .

[R4] Saugata Basu and Marie-Francoise Roy, *Divide and Conquer Roadmap for Algebraic Sets*, https://arxiv.org/abs/1305.3211 . The paper gives exact roadmap algorithms and bounds on semialgebraic connecting paths.

[R5] Bjorn Poonen, *Undecidable Problems: A Sampler*, 2014, https://math.mit.edu/~poonen/papers/sampler.pdf . Used for halting and integer Diophantine undecidability, not for a current claim about rational Diophantine decidability.

[R6] Oleksiy Kurganskyy, Igor Potapov, Fernando Sancho Caparrini, *Reachability Problems in Low-Dimensional Iterative Maps*, International Journal of Foundations of Computer Science 19 (2008), 935–951, https://doi.org/10.1142/S0129054108006054 . A related published undecidability result for piecewise-rational iteration. The compact continuous-gesture reduction in Section 3.1 is given explicitly above.

[R7] Allen Hatcher, *Algebraic Topology*, Chapter 1, https://pi.math.cornell.edu/~hatcher/AT/ATch1.pdf . Fundamental groups, covering path lifting, and the disk-boundary retraction obstruction.

[R8] Daniel Perrucci and Marie-Francoise Roy, *Elementary recursive quantifier elimination based on Thom encoding and sign determination*, Annals of Pure and Applied Logic 168 (2017), 1588–1604, https://doi.org/10.1016/j.apal.2017.03.001 ; author manuscript https://mate.dm.uba.ar/~perrucci/Variant_QE.pdf . Hermite trace forms and Tarski queries; see also [R2].

[R9] Gilbert Stengle, *A Nullstellensatz and a Positivstellensatz in Semialgebraic Geometry*, Mathematische Annalen 207 (1974), 87–97, https://doi.org/10.1007/BF01362149 .

[R10] Claus Scheiderer, *Sums of squares of polynomials with rational coefficients*, Journal of the European Mathematical Society 18 (2016), 1495–1513, https://doi.org/10.4171/JEMS/620 ; author preprint https://arxiv.org/abs/1209.2976 .

[R11] Matthew England, *An implementation of CAD in Maple utilising McCallum projection*, https://arxiv.org/abs/1302.6401 , Section 2 contrasts full Collins projection through reducta and principal subresultants with reduced projection. Related primary exposition: Bud Mishra, *Computational Real Algebraic Geometry*, https://cs.nyu.edu/~mishra/PUBLICATIONS/03.realalg.pdf .


# Appendix A. Exact algebra kernel implementation and provenance

# Q102 exact algebra kernel: reuse, API, and audit

## Source and modifications

`kernel.py` reuses the Q89 algebra core from
`tools/engines/semialgebraic_tropical/algebra_part.py` in
`AHartNtkn/DiagramaticMaximaliism`, commit `69e09cd`, supplied locally at
`baselines/semialgebraic_tropical/algebra_part.py`.

Original file SHA-256:

```text
1fdc5881c3a151005e26ac8ba4f4ab9f63954dd1ef7f1b260eb1b04485173446
```

The core is reused, not independently reimplemented. Q102 adds an attribution
header and the finite-dimensional `decide` entry point. The source otherwise
preserves the baseline arithmetic, root isolation, Hermite forms, full recursive
projection, lifting, formula evaluation, and quantifier elimination. `ra_cad`
retains the baseline's arbitrary finite variable arity for all quantified
queries. Public candidate and synthesis inputs also admit arbitrary positive
finite dimensions; auxiliary quantification can introduce additional variables.

The file has no CLI and no sibling import. It imports only `Fraction` from
`fractions`, `combinations` from `itertools`, and `re`. An AST audit found no
`assert` statement or floating-point literal. Input coefficients must be
canonical rational strings; arithmetic uses integers, `Fraction`, or ordered
real-algebraic values. The internal arithmetic helpers require exact arguments;
they are not an alternative unvalidated input protocol.

## Public decision API

```python
result = decide(
    [[['4', 0], ['-4', 2], ['1', 4]]],
    {'op': '>', 'poly': 0},
    1,
)
```

This decides `(x*x - 2)**2 > 0` on all of the real line. The result has
`universal == False` and `existential == True`. Two zero-dimensional cells give
the exact algebraic counterexamples.

`decide(polynomials, formula, n)` accepts `n` equal to the integer `1` or `2`.
Each polynomial is a list of terms
`[canonical_rational_string, exponent_1, ..., exponent_n]`. An empty list denotes
zero. Duplicate exponent tuples are summed exactly. No fixed degree bound is
imposed.

The formula language is:

- `{'op': 'true'}` or `{'op': 'false'}`;
- `{'op': relation, 'poly': i}`, where relation is `=`, `!=`, `<`, `<=`, `>`, or
  `>=`, and the comparison is against zero;
- `{'op': connective, 'args': [...]}`, where connective is `and`, `or`, `not`,
  `implies`, or `iff`, with the specified unary/binary arity where applicable.

`decide` returns the complete `ra_cad` result, with these additional fields:

| Field | Meaning |
|---|---|
| `final_cells` | IDs of all terminal cells, including every lower-dimensional section |
| `universal` | Every terminal cell satisfies the formula |
| `existential` | At least one terminal cell satisfies the formula |
| `satisfying_sample` | Exact sample of the first true terminal cell, or `None` |
| `counterexample_sample` | Exact sample of the first false terminal cell, or `None` |

Cell IDs are indices into `result['cells']`. For terminal cells, `signs[i]` is
the sign of original polynomial `i`. For lower levels, signs refer instead to
that level's projection polynomials. A terminal cell can have dimension zero,
one, or two; testing only cells whose dimension equals the input dimension is
unsound.

`ra_cad` also remains available directly:

```python
result = ra_cad({
    'kind': 'cad',
    'variables': ['x', 'y'],
    'polynomials': [[['1', 0, 2], ['-1', 1, 0]]],
    'formula': {'op': '=', 'poly': 0},
    'quantifiers': [
        {'var': 'x', 'kind': 'forall'},
        {'var': 'y', 'kind': 'exists'},
    ],
})
truth = result['cells'][0]['truth']  # False: a negative x has no real square root.
```

Quantifiers name a variable suffix in outer-to-inner order. When both variables
are quantified, read the truth at cell zero. `truth_cells` and `false_cells`
refer to the free-variable level; without quantifiers this is the terminal
level.

Preserved lower-level functions include `ra_mp_read`, `ra_mp_json`,
`ra_mp_add`, `ra_mp_scale`, `ra_mp_mul`, `ra_mp_exact`, `ra_mp_evaluate`,
`ra_p_*`, `ra_sturm`, `ra_isolate`, `ra_hermite`, `ra_univariate`,
`ra_formula_validate`, and `ra_formula_eval`.

## Exact samples

A rational coordinate serializes as a canonical string. An algebraic coordinate
serializes as the evaluation of an explicit polynomial expression at the unique
root of a squarefree defining polynomial in a rational open isolating interval.
Its coefficients can themselves be ordered algebraic descriptors. The defining
polynomial is not claimed irreducible or minimal.

The CAD evaluates every original polynomial before discarding its internal
ordered-field samples. The returned terminal signs are therefore already exact
sample evaluations. A verifier can recompute the complete CAD and compare its
canonical certificate. There is no deserializer in this kernel; do not use
generic decimal conversion to re-evaluate algebraic samples.

Descriptor type does not prove irrationality. `ra_make_root` recognizes linear
roots and selected rational candidates, but does not perform complete rational
root recognition. A rational root can retain an algebraic descriptor. The CAD
sample order does not define a minimal rational counterexample and is not a
complete rational-witness search.

## Full projection in arbitrary finite dimension

For `f(x,y) = sum_i a_i(x) y^i`, projection inserts every coefficient `a_i`, all
reducta, the principal subresultant coefficients of every reductum and its
derivative, and the pairwise principal subresultant coefficients of all reducta.
The last subresultant coefficient, determined by leading coefficients, need not
be inserted separately.

The one-variable Sturm decomposition gives every root point and every intervening
open interval. On an open base interval all coefficient signs are fixed. A
nonzero rational polynomial in `x` cannot vanish on that entire interval.
Consequently, each nonzero original polynomial has fixed degree in `y` there.
The subresultant zero pattern fixes the degree of the gcd with its derivative,
and hence fixes the number of distinct complex roots. A collision or a change
between real and nonreal roots would change that count at the transition. Thus
the real roots continue as ordered noncolliding sections with fixed
multiplicities.

Pairwise gcd degrees are fixed as well. Two root sections cannot start or stop
coinciding within an open base interval: at such a transition, their common-root
multiplicity would exceed its value on at least one side. These conditions give
sign invariance on every lifted section and sector. Each sector is sampled
between ordered roots, including both unbounded sectors.

At a base point `x=a`, lifting uses the exact specialized polynomials `f(a,y)`.
It trims degree drops and explicitly records nullified polynomials. A nullified
polynomial is zero on the entire vertical fiber, so excluding it from the
isolating polynomial loses no sign information. Lifting is performed over every
base point as well as every open interval. Isolated points, vertical fibers,
tangencies, and boundary intersections are retained.

The same argument applies recursively over a connected sign-invariant base CAD
cell `B` in any finite number of variables. Every coefficient has a constant
sign on `B`, so it is either identically zero there or nowhere zero there.
If all coefficients vanish, the lifted polynomial is identically zero on
`B x R`, even if `B` has positive dimension. Otherwise its degree is fixed.
The full reductum/derivative and pairwise principal-subresultant data fix the
same gcd degrees as above. Ordered real roots therefore form continuous
sections over `B`; their incidences and multiplicities are fixed. The sections
and intervening sectors are connected, so signs are invariant. Induction starts
with the one-variable Sturm decomposition.

This justification uses the full all-coefficient/all-reductum projection
operator present in the code. It does not transfer to a reduced projection
operator that omits data needed at nullification. The core `ra_cad` therefore
retains finite-dimensional recursive QE, and `decide` accepts every positive
finite dimension. Regression queries through five variables were tested. Any external time or memory limit must be reported explicitly.

## Equal roots and reducible algebraic defining polynomials

The lifting polynomial is the squarefree least common multiple of the
nonconstant specialized polynomials. The exact gcd removes repeated factors
before isolation. A root satisfying several equations therefore gives one
section whose sign vector records zero for each equation separately. Adjacent
isolators can meet at a rational endpoint; that endpoint is not a root, so the
intervening sector still has a valid rational sample.

An ordered-field value denotes evaluation at one isolated real root, rather than
formal equality modulo a purported irreducible polynomial. For a value `q(alpha)`
with defining polynomial `P`, zero is decided by the gcd of `q` and `P` and a
Sturm count in alpha's isolating interval. Nonzero sign is decided by interval
refinement until `q` has no root on the isolator. Refinement terminates because
`q(alpha)` is nonzero.

For inversion of a nonzero value, let `d = gcd(q,P)`. If `d` is nonconstant,
the selected root is not a root of `d`. Because `P` is squarefree, `q` is coprime
to `P/d`, and the selected root remains a root of `P/d`. Extended Euclid modulo
`P/d` therefore produces a polynomial evaluating to `1/q(alpha)`. Reduction
modulo `P` preserves that evaluation. This justifies the baseline's selected-root
inverse even when `P` is reducible. The argument applies recursively to
coefficients in earlier ordered algebraic fields.

## Verification and limits

Executed checks:

```bash
python3 -B -I tests/kernel_tests.py
python3 -B -I -O tests/kernel_tests.py
python3 -I baselines/semialgebraic_tropical/algebra_unit_tests.py
```

The first two commands each passed 20 tests. The unchanged baseline passed its
13 tests. The new tests cover strict and nonstrict irrational-root boundaries,
Sturm/Hermite agreement, complex-root rank versus real-root count, a parabolic
wall, an isolated point, a nullified fiber, rational coefficients, equal roots,
degree loss, inversion for a reducible defining polynomial, a two-coordinate
algebraic tower, alternating quantifiers, complete universal evaluation,
constant formulas, malformed coefficients, and invalid dimension declarations.
Additional tests cover a three-coordinate algebraic tower, nullification over a
positive-dimensional base cell in four variables, and ordered suffix QE in five
variables.

The tests were first executed with the kernel absent and failed, then executed
against the completed implementation and passed. A read-only projection audit
also examined shared-factor families `y^2-x, y^3-xy` and
`y^2-x^2, y^2-xy`, tangency, nullification, and degree drop.

This kernel decides finite rational-polynomial formulas through full recursive
CAD; its `decide` convenience API accepts every positive finite dimension. It does
not itself search geometric constructions,
infer topological adjacency between different lifting stacks, decide arbitrary
program behavior, minimize rational witnesses, or provide a resource bound.
Finite inputs have no precision tolerance or imposed polynomial-degree cutoff;
large inputs can require excessive computation. A timeout or resource limit is
an INCONCLUSIVE outcome, not a theorem or counterexample.


# Appendix B. Executable continuous base-return probe

The sixth probe uses the unit circle C and the polynomial base map
`b(x,y)=(x²-y²,2xy)`. Its time-parametrized lift is

`gamma(t)=((1-2t)/(1-2t+2t²), (2t-2t²)/(1-2t+2t²))`, for `0<=t<=1`.

Let `a=1-t`, `b=t`. The denominator is `a²+b²>0` on the whole interval, and
`(a²-b²)²+(2ab)²=(a²+b²)²`; thus gamma stays on C. Its endpoints are
`(1,0)` and `(-1,0)`, while both base endpoints are `(1,0)`. The checker
proves these polynomial/rational facts and reports an observable base return.
Independently, identifying C with complex numbers of modulus one makes the base
map `z -> z²`, a two-sheeted covering: on any open arc of angular length less
than a full circle, the two inverse half-angle arcs are disjoint and mapped
homeomorphically onto it. Unique path lifting makes the endpoint change the
nontrivial monodromy of this base loop. The covering argument is a mathematical
proof here, not an automatically inferred checker field. A base-return record
for an arbitrary polynomial base is not automatically a holonomy certificate.

# Appendix C. Verification trust and reproducibility

The standalone engine and checker embed the same audited source. The checker
recomputes every polynomial expansion, all-time formula, complete CAD,
construction catalogue, axiom subset, and comparison from the input. It does
not trust a producer-supplied favorable subset or root sign. This is independent
execution in an isolated interpreter, not independently authored implementations.
Sturm counts and Hermite signatures provide distinct root-count checks in the
algebra tests. Source-level inspection, independent adversarial tests, and a
post-freeze holdout supplement the shared algorithmic core.

The input attachment and seven context documents were retrieved at the supplied
GitHub commit `69e09cd`. The code reuse is attributed above. No existing
repository, external service, or input attachment was modified by this package.
Final executable test counts and first-attempt holdout outcomes belong to
Q102-resolution.md and evidence receipts, which are written after the core
freeze. The frozen mathematical statements do not depend on a future test pass.


## Supplement: regular zero levels in Euclidean space

The implementation's `regular_zero_level` shortcut is restricted to legal locus
all of R^n. It first proves `p=0 => ||grad p||²>0`. At any zero x, put v=grad p(x).
The derivative of t -> p(x+t v) at zero is ||v||²>0, so sufficiently small
positive and negative t have opposite polynomial signs. Every zero is therefore
a relative cue boundary for each nonconstant atomic comparison of p with zero;
nonzero points have a constant sign in a neighborhood. Consequently the exact
boundary is the zero set. This proof does not apply without modification on a
clipped ambient region, and the code does not use it there.

In this appendix `kernel.py` denotes the development source embedded in both
standalone programs. It is not a runtime dependency. The archived tests read
`checker.py` directly; the development-only baseline test command records an
executed validation rather than an additional package requirement.


# Appendix D. Exact infima, observation factors, and quantizers


All sets and functions below are defined by the finite rational-polynomial
declarations of the schema. The exact CAD kernel decides their real-field
formulas; no finite table of candidate states is supplied.

## 1. Zero infimum and positive uniform separation

Let `D` be a nonempty semialgebraic set and let `h:D -> R` be the restriction of
a polynomial. Suppose `h(x)>=0` for every `x` in `D`. Then

\[
\inf_D h=0
\quad\Longleftrightarrow\quad
\forall\epsilon>0\;\exists x\in D:\ h(x)<\epsilon.
\]

For the forward implication, a positive epsilon with no smaller value would
itself be a positive lower bound, contradicting the infimum being zero. For
the reverse implication, zero is a lower bound and every positive number
fails to be a lower bound. These conditions characterize zero as the greatest
lower bound.

The exact logical negation of the right-hand side is

\[
\exists\epsilon>0\;\forall x\in D:\ h(x)\geq\epsilon.
\]

Nonemptiness and nonnegativity ensure a finite infimum: a value `h(x0)` is a
finite upper bound on the set of lower bounds and zero is one lower bound.
Thus the negated formula is equivalent to strictly positive infimum. This is
an existence claim about a uniform bound, not merely pointwise positivity.

The implementation places epsilon first and the state coordinates after it.
It evaluates the closed formula

\[
\forall\epsilon\;\exists x:
\epsilon\leq0\ \lor\ (D(x)\land h(x)<\epsilon).
\]

Its negation has the `exists epsilon, forall x` prefix and matrix
`epsilon>0 AND (D(x) -> h(x)>=epsilon)`. The real state space is nonempty, so
the epsilon condition may be moved through the universal state quantifier.
A false outer universal result identifies an exact epsilon cell witnessing a
positive lower bound.

An attained zero supplies one witness for every positive epsilon. A verified
positive lower bound supplies a direct refutation of the approximation
formula. Both reductions have explicit proof dependencies in the report.
An empty domain is treated separately; its vacuous universal bounds are not
reported as finite positive separation. If a negative value exists, the
infimum cannot be zero or positive; the report retains that counterexample.

## 2. Exact infimum value and nonattainment

For a nonempty domain define

\[
L=\{b\in\mathbb R:\forall x\;(D(x)\Rightarrow h(x)\geq b)\}.
\]

If `h` is unbounded below, `L` is empty. Otherwise, with finite
`mu=inf_D h`, the definition of greatest lower bound gives
`L=(-infinity,mu]`. The endpoint belongs to `L` even if no state attains `mu`.
Since `D` is nonempty and `h` is finite at each state, `L` cannot equal the
whole real line.

A fresh quantified CAD leaves `b` free and quantifies all state coordinates
universally. Its true cells are exactly `L`. In the bounded case, the final
true cell is the zero-dimensional section at `mu`. Its exact algebraic sample
is therefore the infimum value. No numerical approximation is needed.

To decide attainment, retain the full lifting stack above that one section
and evaluate `D(x) AND h(x)=b` on every terminal cell there. The polynomial
set is unchanged: it already includes the domain atoms and `h(x)-b`.
Sign invariance on the whole stack makes this existential decision exact.
This does not transfer membership between unrelated CAD decompositions.

A faster exact certificate is a proven lower bound `b` and an attaining state.
When a rational CAD sample suggests such a value, the code separately proves
`forall x in D, h(x)>=b` before accepting it. Merely evaluating a sample never
establishes a minimum.

## 3. Observation sufficiency is a factorization condition

Let `O:C -> R^r` be the declared polynomial observation tuple and
`T:C -> R^s` the task tuple. There exists a function
`F:O(C) -> T(C)` with `T=F composed with O` precisely when

\[
\forall x,y\in C:\ O(x)=O(y)\Rightarrow T(x)=T(y).
\]

Necessity follows by applying `F` to the equal observations. For sufficiency,
assign `F(u)=T(x)` for any legal `x` with `O(x)=u`; the implication makes this
definition independent of the selected state. The factor is unique on the
attained observation image. Its graph is

\[
\{(u,v):\exists x\;(C(x)\land O(x)=u\land T(x)=v)\},
\]

which is semialgebraic by real quantifier elimination. The argument does not
establish a polynomial or continuous factor.

Interchanging `O` and `T` gives the converse factorization criterion. Both
directions hold exactly when the two equal-value relations on `C` coincide.
The implementation checks the implications on one complete CAD of legal
pairs, with separate exact countermodel pairs for the two possible failures.
The empty observation or task tuple is the corresponding constant function.

## 4. Finite quantizer validity and task preservation

For each finite label `ell`, let `G_ell` be the disjunction of all guards
carrying that label. These guards may be strict or nonstrict. They define a
single-valued total function `Q:C -> labels` exactly when

\[
\forall x\in C:\bigvee_\ell G_\ell(x),
\qquad
\forall x\in C:\bigwedge_{\ell\ne k}\neg(G_\ell(x)\land G_k(x)).
\]

Overlapping pieces with the same label do not violate single-valuedness.
Overlapping different labels or an uncovered threshold point do. No
continuity assertion is imposed on this finite-label function.

For a valid quantizer, task preservation is exactly

\[
\forall x,y\in C:\Q(x)=Q(y)\Rightarrow T(x)=T(y).
\]

By the preceding factorization argument, this is equivalent to a unique
task-value function on the attained labels. A failure is a legal pair with
equal labels and different task values, which the pair CAD returns exactly.
Consequently, a task with infinitely many attained values cannot be recovered
from a finite quantizer: its factor would have finite domain and hence finite
image. This limitation is mathematical, rather than a failed search heuristic.

The declared guards refer to candidate coordinates. The audit does not assume
that `Q` factors through an independently restricted raw observation tuple.
That additional assertion has its own equality-implication obligation.

## 5. Task separation

Define the semialgebraic pair domain

\[
D_T=\{(x,y)\in C\times C:T(x)\ne T(y)\}.
\]

For a declared polynomial squared quantity `q`, the rational lower-bound
obligation is `forall (x,y) in D_T, q(x,y)>=b`. The infimum procedure applies
to this exact domain, including boundary and lower-dimensional pairs. If the
domain is empty, there is no task-distinct pair and no finite separation
number is assigned.

For squared Euclidean distance,

\[
q(x,y)=\sum_i(x_i-y_i)^2,
\]

the displayed identity is independently checked as a rational sum-of-squares
certificate. A positive squared lower bound proves distance at least its
positive square root. Since task-distinct states are distinct states,
Euclidean squared distance cannot attain zero on `D_T`; nevertheless its
infimum can be zero. A user-supplied polynomial may instead vanish on a
task-distinct pair. Its nonnegativity is checked, but metric axioms are not
inferred merely from the field name `squared_distance`.

### Exact interval reduction for squared Euclidean distance

Suppose the candidate is one-dimensional, its legal set has an open interval
cell, and at least one task polynomial `t` is nonconstant. Choose an interior
point `a` of that cell. The polynomial `t(x)-t(a)` is nonzero; otherwise `t`
would be constant as a polynomial. Its roots are finite. Therefore there are
points `x` arbitrarily close to `a` in the same legal interval for which
`t(x)!=t(a)`. Their squared distances `(x-a)^2` approach zero. The pair domain
thus has zero infimum, and distinct task values prevent zero attainment.

The code verifies the interval's legality by its complete univariate CAD cell,
checks that the task polynomial has a nonzero positive-degree term, and checks
the exact Euclidean squared-distance identity. This is a sufficient exact
reduction. Cases without these hypotheses retain the quantified fallback.

## 6. Completeness and computational limits

Every declared formula, polynomial tuple, guard list, label set, and candidate
dimension is finite. Observation implications and quantizer validity are
first-order real-polynomial properties. Infimum classification uses one
alternation of real quantifiers. Optional finite infimum values are obtained
from a real-algebraic boundary of a definable lower-bound set.

Consequently, the complete real-field CAD procedure decides these finite
declarations without a fixed degree cutoff. The proved reductions change
runtime, not the accepted mathematical condition. They do not replace a failed
proof with a sampled verdict. Higher-dimensional projection can require
substantial time or memory; resource exhaustion is an inconclusive computation,
not a theorem, counterexample, or undecidability result.

The standalone verifier recomputes all assertions and the complete referenced
CAD or algebraic identity evidence. These results do not decide arbitrary
program behavior, infinite-state trace equivalence, or an unbounded protocol's
reachable-state relation.


# Appendix E. Exact commanded events and family witnesses


Let `u` be a finite real control tuple, let `D(u)` be its declared semialgebraic
domain, and let `I=[0,1]`. A family is a finite piecewise-rational map
`gamma: D x I -> R^n`. Its finite branch guards are syntactically closed
semialgebraic sets. Every coordinate numerator and denominator has rational
coefficients. All original denominators are retained as domain obligations,
including factors removed by arithmetic cancellation.

## 1. Geometric validity and continuity

For each branch `j`, write its guard as `G_j` and coordinate functions as
`P_jr/Q_jr`. The implementation proves universally on `D x I`:

\[
\bigvee_j G_j,
\qquad
G_j\Rightarrow\bigwedge_{q\in O_j}q\ne0,
\]

where `O_j` is the original denominator list, and proves agreement of every
pair of active branches by cross multiplication. Cross multiplication is used
only under their denominator-nonvanishing obligations.

Each rational branch is continuous on its domain of definition. Its guard
intersected with `D x I` is closed relative to `D x I`. There are finitely many
such relative closed sets, they cover `D x I`, and branch values agree on their
intersections. The finite closed-set pasting theorem therefore gives a unique
continuous map on `D x I`. This proves joint continuity in controls and time,
and hence continuity of each fixed-control path.

Universal range obligations prove `gamma(u,t)` belongs to the ambient and
legal sets for every enabled control and time. A denominator pole or overlap
disagreement invalidates the declared family even if some other branch happens
to provide a value there. Legal endpoints alone do not establish all-time
legality.

These are finite rational polynomial formulas and are decided by the exact CAD
kernel. The result applies to the declared control domain as a whole. An invalid
domain declaration is not silently narrowed to an admissible subdomain.

## 2. Endpoint substitution and task preservation

Substituting `t=0` into an inactive branch can make its denominator identically
zero. The implementation does not attempt a field division at that substituted
branch. It retains a raw numerator/denominator pair and the substituted original
denominator guards. A zero denominator makes the branch's safety formula false.
Thus endpoint formulas exclude the branch without claiming a removable
extension or rejecting a different valid active branch.

For task polynomials `S_1,...,S_m`, define

\[
P(u,t)=\bigwedge_i S_i(\gamma(u,t))=S_i(\gamma(u,0)).
\]

The implementation compares each active time branch with each active initial
branch. Geometric validity guarantees at least one defined branch at both
times, and overlap agreement makes all active choices denote the same state.
The guarded cross-product equalities are therefore equivalent to `P(u,t)`.

The family-wide preservation report decides

\[
\forall u,t\;[D(u)\land t\in I\Rightarrow P(u,t)].
\]

Task preservation is not part of geometric validity. A geometrically valid
family can change a task coordinate and still have meaningful qualitative
events.

## 3. Exact whole-command accidental-cue refutation

For a Boolean cue `p`, let `q(u,t)=p(gamma(u,t))`. The preserving endpoint
refutation condition is

\[
R(u)=D(u)\land q(u,0)\land\neg q(u,1)
       \land\forall t\,[t\in I\Rightarrow P(u,t)].
\]

The auditor decides whether the control set `R` is empty. When family-wide
preservation is already proved, the last conjunct is redundant. Otherwise a
universal time suffix is retained in the exact control-space QE query. This
avoids rejecting every path merely because a different control changes task
semantics.

A true control cell provides an exact algebraic control tuple. Substituting that
tuple into the declared family denotes an exact legal continuous trajectory
with the required endpoints and all-time preservation. Separately, bounded
rational search enumerates the specified finite rational-control grid and
checks the same endpoint and all-time conditions. It returns the first valid
rational instance in that declared order. Failure of that bounded search does
not imply emptiness of `R`: a domain such as `u^2=2` has real controls but no
rational controls.

Completeness here concerns entire declared commands from time zero to time one.
It does not add undeclared stopping times or arbitrary command sequences.

## 4. Commanded events use fixed controls

The exact parameter/time event locus is

\[
\begin{aligned}
E(u,t)\iff{}&D(u)\land t\in I\;\land\\
&\forall\varepsilon\left[\varepsilon>0\Rightarrow
  \exists s\left(s\in I\land|s-t|<\varepsilon
     \land(q(u,s)\mathbin{\mathrm{xor}}q(u,t))\right)\right].
\end{aligned}
\]

The same control `u` appears at both times. Allowing the control to vary as the
neighborhood shrinks would decide a different state-space boundary property.
In particular, `gamma(u,t)=u` has no commanded events for the cue `x>0`, although
the state-cue boundary is `{0}`.

The allowed time neighborhood is relative to `I`. At zero only the right side
is available; at one only the left side is available. An equality-only event or
tangential contact is included whenever its Boolean cue value differs from a
nearby allowed time. This is not restricted to sign changes across two open
sectors.

## 5. Exact finite-jet elimination of the neighborhood quantifiers

After substituting the rational branches and their original denominator guards,
`q` is a finite Boolean formula of rational polynomial sign atoms. Consider one
such polynomial `f(u,t)`. Fix a control `a` and a time `b`. Its Taylor identity is
finite and exact:

\[
f(a,b+h)=\sum_{j=0}^{d}
  \frac{\partial_t^j f(a,b)}{j!}h^j,
\]

where `d` is the formal time degree of `f`. Degree drops under specialization
cause no problem: the corresponding derivative coefficients simply vanish.

If `j` is the least derivative order with nonzero value, the sign for sufficiently
small positive `h` is the sign of that derivative. For sufficiently small
negative `h`, multiply that sign by `(-1)^j`. The factorial is positive and does
not affect either sign. If all derivatives through degree `d` vanish, the
displayed identity proves that `f(a,b+h)` is identically zero for every `h`.

The implementation writes these alternatives as a finite Boolean formula:
all earlier derivatives equal zero, followed by a positive or negative first
nonzero derivative; the all-zero case is included exactly when the requested
relation holds at sign zero. Constant-in-time atoms retain their original
truth. This construction covers strict, weak, equality, and disequality atoms.

There are finitely many atoms. For each fixed `(a,b)`, choose a positive radius
small enough for every nonconstant atom's one-sided sign conclusion. The minimum
of finitely many positive radii is positive. Boolean composition therefore gives
well-defined, constant nearby cue truths `q_left(a,b)` and `q_right(a,b)`.
Original branch guards and denominator guards participate as ordinary polynomial
atoms. Geometric validity ensures that the pulled formula denotes the actual
cue throughout the allowed time interval.

Consequently the quantified event definition is equivalent to the finite
formula

\[
\begin{aligned}
E(u,t)\iff D(u)\land t\in I\land\big[&
 (t>0\land(q_{\mathrm{left}}(u,t)\mathbin{\mathrm{xor}}q(u,t)))\\
 \lor&
 (t<1\land(q_{\mathrm{right}}(u,t)\mathbin{\mathrm{xor}}q(u,t)))\big].
\end{aligned}
\]

The strict endpoint tests are necessary: they exclude the unavailable side at
each endpoint. This equivalence removes the universal-neighborhood and
existential-neighbor variables without approximation. Complete event CAD needs
only the `k+1` control/time variables. Nullification, repeated roots, even-order
touches, and Boolean branch changes are retained.

The direct quantified definition remains executable as
`gesture_event_time_locus_rcf`. A small-arity regression test compares it with
the finite-jet result. The slower four-variable direct test was interrupted and
is not used as passing evidence.

## 6. Exact state-space commanded locus

The rational branch graph is

\[
\Gamma(u,t,x)=\bigvee_j\left[
 G_j(u,t)\land\bigwedge_{q\in O_j}q(u,t)\ne0
 \land\bigwedge_r(x_rQ_{jr}(u,t)-P_{jr}(u,t)=0)\right].
\]

Additional nonvanishing guards for normalized coordinate denominators are
retained as well. Geometric validity makes this graph single-valued on `D x I`.
The commanded state locus is exactly

\[
\Sigma_{\gamma,p}(x)\iff\exists u,t\,[E(u,t)\land\Gamma(u,t,x)].
\]

Substituting the finite-jet formula for `E` gives a rational first-order formula
with `n` free state variables and an existential suffix of `k+1` variables.
Full exact CAD decides its truth on every free-state cell. This is complete for
the declared family, with no ambient-dimension truncation. All dimensions of
true cells are returned; a codimension-one-only filter is not used.

## 7. Exact reductions used before state-image QE

If the pulled cue is independent of time, it is constant along each fixed-control
command and `E` is empty.

If the pulled cue depends only on time, one univariate CAD gives every time
section and sector. An allowed time section is an event precisely when an
allowed adjacent sector has the opposite cue truth. Including the interval
polynomials retains both endpoints. The full event locus is the Cartesian
product of each active control cell with each event time. This product
decomposition is exact.

If the path itself is control independent, each event time maps to one exact
state. A finite union of those singleton states is the complete state locus.
Repeated states may have multiple event times; the output explicitly calls this
a finite singleton cover rather than claiming distinctness of all entries.

For a single affine path `gamma(z)=Az+b`, where `z=(u,t)`, the implementation
searches for a square nonsingular row minor of `A`. It constructs a rational
affine left inverse `L` and verifies `L(gamma(z))=z` by exact polynomial
coefficient equality. Such a map is an embedding with continuous affine inverse
on its image. It preserves the dimensions and disjointness of the control/time
event strata. Mapping those strata therefore computes the full state locus
without another quantified CAD. The matrix and verified identity are recorded.

If neither reduction applies, the existential state-image formula is evaluated
directly. A noninjective family is not treated as injective merely because its
sample values differ.

## 8. Dimension and codimension

The dimension of a semialgebraic CAD union is the maximum dimension of its
included cells. Affine embeddings preserve that dimension. A nonempty finite
singleton union has dimension zero; the empty set is reported with dimension
`-1`.

Every state stratum is legal, and the report gives
`dim(legal)-dim(stratum)`. This is a global semialgebraic dimension difference.
For a legal set with unequal local dimensions, it is not asserted to be the
stratum's intrinsic local codimension. All strata are retained before the
codimension-one subset is labelled.

## 9. Automatic observable base returns

For declared polynomial base map `b` and observation map `o`, the auditor decides

\[
\exists u\left[D(u)\land
 b(\gamma(u,0))=b(\gamma(u,1))\land
 o(\gamma(u,0))\ne o(\gamma(u,1))\right].
\]

Equality of vectors means equality of every listed coordinate; inequality means
at least one listed coordinate differs. The all-time geometric validity proof
has already established a continuous legal path. The query constructs a control
witness automatically. Its task-preserving variant additionally requires
`forall t in I, P(u,t)` and is reported separately.

Suppose a function `h` of base values alone reproduced the observation at both
endpoints. Equal base values would force equal `h` values, contradicting the
observed endpoint difference. Thus the witness obstructs that single-valued
factorization. A projected base path can be nonconstant and return to its initial
value, as in the probe `gamma(t)=(4t(1-t),t)`, `b(x,y)=x`, `o(x,y)=y`.

This argument does not establish a covering property or a general loop-holonomy
classification. It is an exact finite-family base-return witness. No claim about
arbitrarily long command iteration is made.

## 10. Executable evidence and limits

The extension tests exercise curved legal paths, original canceled poles,
closed-branch disagreement, illegal interiors, inactive endpoint poles,
algebraic-only controls, stationary state-boundary paths, parameterized event
segments, task-preserving control subsets, automatic nonconstant base returns,
empty domains, time-polynomial nullification, moving even-order touches,
noninjective state images, and direct-neighborhood agreement. Both `-I` and
`-I -O` passed all 17 tests after the finite-jet reduction.

Full CAD and finite rational-grid enumeration have finite exact semantics but
can require excessive computation. Resource exhaustion is INCONCLUSIVE, not
absence of an event or a witness. The finite-family results do not decide
unbounded iteration of arbitrary commands.


For finitely many declared families, set union of their exact state event loci is exactly the catalogue event locus. The report retains per-family definitions, so overlapping family images cause no loss or incorrect disjointness claim.
