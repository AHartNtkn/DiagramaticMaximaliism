# Task-sufficient continuous charts and linked atlases

## 1. What is proved, and what the executable decides

The executable decides the bounded cases specified in [the schema](SCHEMA.md). Theorems concerning whole continuous chart families are stated separately from enumeration of finitely many instances.

Three distinctions are essential.

1. **A task statistic is not necessarily an injective coordinate chart.** A map
   may identify distinct source points while preserving every requested task.
   Injectivity is required only when explicitly stated.
2. **Exact sufficiency precedes observation error.** Quantized coordinates
   generally support approximate real-valued answers. A nonconstant real-valued
   task on a connected subject cannot be recovered exactly from finitely many
   observation values; Theorem 4 proves this obstruction.
3. **Every optimum is relative to a declared family and metric.** Arbitrary
   rescaling changes finite-resolution performance. Charging storage or chart
   switches as additional independent Pareto coordinates also changes the
   comparison. Neither convention is left implicit.

All calculations in the supplied programs use integers and exact rational
numbers. A rational bound is not asserted to equal an unknown optimum merely
because it is represented exactly.

## 2. Definitions

Let $M\subseteq\mathbb R^n$ be semialgebraic. Let

\[
T=(t_1,\ldots,t_q):M\longrightarrow\mathbb R^q
\]

be the requested observable tuple. The executable accepts polynomial
observables with rational coefficients. The abstract quotient theorem also
applies to semialgebraic maps.

A declared display map is a polynomial or rational map

\[
\Phi:M\longrightarrow\mathbb R^k.
\]

Every rational denominator must be nonzero on its declared domain. A reader
profile supplies a rational linear observation map $R$, a coordinate grid
step $h\geq0$, and a nonnegative switch cost $s$. Write

\[
\Psi=R\Phi,\qquad \delta=h/2.
\]

A polynomial decoder tuple $p=(p_1,\ldots,p_q)$ is **exact** when

\[
t_i(x)=p_i(\Psi(x))\quad(x\in M,\ 1\leq i\leq q).                 \tag{1}
\]

Equality in (1), rather than similarity of a drawing, warrants its readouts.
More generally, every asserted predicate or relation must be derived from
its declared decoder. No claim about an unrequested geometric cue follows
from (1).

The observation error contract is

\[
\widehat z=\Psi(x)+e,\qquad \lVert e\rVert_\infty\leq\delta.       \tag{2}
\]

Nearest-grid rounding with grid step $h>0$ satisfies (2). The error model
also permits other errors within the same coordinate bounds. It therefore
gives a sufficient guarantee for nearest-grid rounding, without identifying
all errors in (2) with actual rounding errors.

For each decoder choose a rational rectangular enclosure $B$ that includes
the observation image and all points within coordinate distance $\delta$
of that image. The supplied rule is natural interval evaluation on each source
rectangle, coordinate hull across those rectangles, and enlargement by
$\delta$. Constraints can reduce the true image; ignoring them in an
enclosure remains sound.

For each coordinate derivative, interval evaluation gives

\[
\left|\frac{\partial p_i}{\partial z_j}(z)\right|\leq b_{ij}
\quad(z\in B).
\]

Set

\[
L_i=\sum_j b_{ij},\qquad E_i=\delta L_i,\qquad
\mu=\varepsilon-\max_i E_i,                                      \tag{3}
\]

where $\varepsilon\geq0$ is the task's declared absolute tolerance.
$L_i$ is a certified decoder sensitivity, and $\mu$ is the certified
resolution margin. They are quantities in the declared observation units.

For a polynomial $p(z)=\sum_\alpha c_\alpha z^\alpha$, define

\[
d(p)=\max\{|\alpha|:c_\alpha\ne0\},\qquad
w(p)=\sum_{\substack{\alpha\ne0\\c_\alpha\ne0}}|\alpha|.
\]

The zero and constant polynomials have degree and work zero. Thus $z_1$
costs one unit, $z_1+z_2$ costs two, and $z_2+c z_1^2$, for $c\ne0$,
costs three. These are stipulated primitive-work units, not a claim about
human perceptual time or optimal arithmetic-circuit size.

For a suite, use maximum degree, summed work, maximum active display
dimension, maximum $L_i$, and minimum margin. A linked pair of charts routes
each observable to one chart, groups reads by chart, and adds one switch cost
when both charts are used. The dimension is the maximum dimension of an
active chart; simultaneous display storage is not a separate objective.

All coordinates of the quality vector are minimized:

\[
Q=(\text{soundness loss},\text{warrant loss},\max_i d(p_i),
\text{total work},\text{active dimension},\max_i L_i,-\mu).        \tag{4}
\]

Certified rows have soundness and warrant loss zero. Unsupported rows are not
treated as if they had proved decoders. Eligible rows additionally have a
certified nonnegative resolution margin. Pareto domination means componentwise
weak inequality and strict inequality in at least one coordinate. No weighted
sum is used.

Theorems 5–7 compare exact values of (4) for the stated candidates. For general
inputs, interval bounds define the certificate policy's values; an interval
overestimate is not silently substituted for an exact optimal sensitivity.

## 3. Sufficiency, compression, and exact obstructions

### Theorem 1 — Task quotient and semialgebraic factorization

For arbitrary maps $\pi:M\to Z$ and $T:M\to Y$, the following conditions
are equivalent:

1. $\pi(x)=\pi(x')$ implies $T(x)=T(x')$ for all $x,x'\in M$.
2. A unique map $g:\pi(M)\to Y$ satisfies $T=g\pi$.

If $M,\pi,T$ are semialgebraic, then $g$ is semialgebraic. If $T$ is
continuous and $\pi:M\to\pi(M)$ is a quotient map, $g$ is continuous.
In particular this continuity conclusion holds when $M$ is compact and
$\pi$ is continuous into a Euclidean space.

**Proof.** Under condition 1, define $g(z)=T(x)$ for any $x$ with
$\pi(x)=z$. Condition 1 makes this independent of the choice of $x$.
Surjectivity onto $\pi(M)$ gives uniqueness. Conversely, $T=g\pi$
immediately gives condition 1.

The graph of $g$ is described by

\[
(z,y)\in\operatorname{graph}(g)
\iff \exists x\;(x\in M\land\pi(x)=z\land T(x)=y).
\]

The Tarski–Seidenberg projection theorem makes this graph semialgebraic
[R1, R2]. If $\pi$ is quotient, the defining property of the quotient
topology says that $g$ is continuous precisely when $g\pi$ is continuous.
For compact $M$, a continuous surjection to the Hausdorff space $\pi(M)$
is closed: the image of a closed subset is compact and therefore closed. A
closed surjection is quotient. ∎

**Why continuity needs a hypothesis.** Let

\[
M=\{(x,y):x>0,xy=1\}\cup\{(0,0)\},\quad
\pi(x,y)=x,\quad T(x,y)=y.
\]

Both maps are continuous polynomial restrictions and $\pi$ is injective.
The unique decoder is $g(0)=0$ and $g(x)=1/x$ for $x>0$, which is
not continuous at zero. The source is closed but not compact.

**Why semialgebraic sufficiency need not have a polynomial witness.** On
$[-1,1]$, let $\pi(x)=x^3$ and $T(x)=x$. The decoder is the real cube
root. No polynomial decoder exists: if $p(x^3)=x$, comparison of nonzero
degrees gives $3\deg p=1$. Failure of bounded polynomial decoder synthesis
therefore does not prove insufficiency.

**Partitions and predicates.** If the task is a semialgebraic equivalence
relation $E$, use the direct condition
$\pi(x)=\pi(x')\Rightarrow E(x,x')$. There is no need to assume a
Euclidean quotient or silently identify a class with a real coordinate.
A Boolean predicate is a task into a discrete set. On a connected subject a
continuous such task is constant. Nonconstant membership tests are accordingly
treated as predicates, or as comparisons of continuous scores, rather than
incorrectly declared continuous Boolean maps.

A comparison of two source points is a task on the product domain. For
example, $t(x)\leq t(x')$ uses the product observation
$(\pi(x),\pi(x'))$ and the score $g(\pi(x))-g(\pi(x'))$.
No single-point sufficiency condition is substituted for this product-domain
condition. The executable accepts polynomial vector scores; its equality
partitions and the comparison or predicate consequences proved from them do
not constitute a general algorithm for arbitrary semialgebraic quotients.

### Theorem 2 — Sharp dimension and degree bounds

For semialgebraic $T=g\pi$ with $\pi:M\to\mathbb R^k$,

\[
\dim T(M)\leq\dim\pi(M)\leq\min(k,\dim M).                       \tag{5}
\]

Consequently $\dim T(M)>k$ obstructs every semialgebraic task-sufficient
map into $\mathbb R^k$, regardless of polynomial degree. A sufficient map
strictly compresses the subject's intrinsic dimension exactly when
$\dim\pi(M)<\dim M$; the inequality $k<n$ alone only reduces the chosen
ambient coordinate count.

**Proof.** A semialgebraic image has dimension no greater than the dimension
of its domain [R1]. Apply this first to $g$ on $\pi(M)$, then to $\pi$
on $M$. Also $\pi(M)\subseteq\mathbb R^k$. The distinction between
intrinsic and ambient dimension is exactly the distinction between the two
inequalities just used. ∎

A verifiable local lower bound for $\dim T(M)$ is the rank of $DT(a)$
at a rational point $a$ with an open source neighborhood in $M$. A
nonzero $r$-by-$r$ derivative minor allows one to fix the other source
coordinates and apply the inverse function theorem to the selected output
coordinates. Their image includes an open subset of $\mathbb R^r$, so
$\dim T(M)\geq r$. The open-neighborhood condition is necessary: a large
ambient Jacobian on a constrained lower-dimensional subject does not provide
this conclusion.

There is a separate, elementary affine-decoder bound. Suppose tasks
$t_1,\ldots,t_q$ all become affine functions of a map
$\Phi:M\to\mathbb R^k$, with no regularity assumption on $\Phi$. Then

\[
\dim\operatorname{span}\{1,t_1,\ldots,t_q\}\leq k+1.              \tag{6}
\]

Every task lies in $\operatorname{span}\{1,\Phi_1,\ldots,\Phi_k\}$,
which proves (6). Evaluation at finitely many rational source points gives
an exact matrix-rank certificate for the left-hand side's lower bound.

For affine maps on a subject with nonempty interior there is a complete
linear-algebra characterization. Let $\pi(x)=Ax+b$ and $T(x)=Cx+d$.
Then $\pi$ is task-sufficient exactly when

\[
\ker A\subseteq\ker C,
\quad\text{equivalently}\quad \operatorname{row}(C)\subseteq
\operatorname{row}(A).
\]

The forward implication follows by choosing a sufficiently short segment
in any kernel direction through an interior point. The reverse implication
follows from $C=DA$ for a matrix $D$: the affine decoder is
$z\mapsto Dz+d-Db$. Rational Gaussian elimination gives $D$, or a
rational kernel vector witnessing failure when the data and an interior
point are rational. Thus the minimum affine target dimension is
$\operatorname{rank}C$.

### Theorem 3 — Bounded polynomial decoder synthesis

Fix rational polynomial or rational observation coordinates
$\Psi_1,\ldots,\Psi_m$, a polynomial task $t$, and a degree bound $D$.
An identity of the form

\[
t(x)=\sum_{|\alpha|\leq D}c_\alpha\Psi(x)^\alpha                  \tag{7}
\]

is decided by a finite linear system over $\mathbb Q$. With nonvanishing
denominators, every solution certifies sufficiency on $M$. If $M$ has
nonempty interior, (7) on $M$ is equivalent to the cleared polynomial
identity, so this decision is complete for polynomial decoders of degree at
most $D$. Testing degrees $0,1,\ldots,D$ certifies the least decoder
degree when a solution is found.

**Proof.** Expand all monomials $\Psi^\alpha$, clear a common nonzero
denominator, and equate coefficients. The unknown coefficients
$c_\alpha$ occur linearly. Gaussian elimination over $\mathbb Q$
decides consistency and constructs a rational solution. A real solution
exists exactly when this rational linear system is consistent, and a
consistent rational linear system has a rational solution. The resulting
identity implies (7) wherever its denominators are nonzero.

Conversely, a polynomial vanishing on an open subset of $\mathbb R^n$
is the zero polynomial. This follows by induction on $n$, applying the
fact that a nonzero univariate polynomial has only finitely many roots on
successive open intervals. Thus equality on a subject with interior forces
the coefficient equations. ∎

On lower-dimensional constrained subjects, a global identity remains sound
but need not be necessary. For example, $x^2+y^2=1$ holds on the unit circle
without being a polynomial identity on $\mathbb R^2$. The implementation
does not label its global-identity search complete in that situation.

**Compression and refinement example.** On $M=[-1,1]^2$, let

\[
r(x,y)=x^2+y^2,\quad T_1=r,\quad T_2=(r,x).
\]

The scalar map $\pi=r$ has one-dimensional image $[0,2]$, so it strictly
compresses the two-dimensional subject. Its $T_1$ decoder is $p(z)=z$,
reducing task degree from two to one. The two points $(1,0)$ and $(-1,0)$
have the same $\pi$-value but different $T_2$-values, proving failure
after refinement.

No affine scalar projection can be sufficient even for $T_1$. For a
nonzero affine linear part $(a,b)$, the kernel direction $(-b,a)$ gives
two source points $0$ and $u(-b,a)$ with equal projection and unequal
squared radius, for any sufficiently small nonzero $u$. A constant
projection also fails. Hence degree two is a sharp map-degree threshold for
scalar sufficiency in this example. At $(1/2,0)$, the task $T_2$ has
Jacobian rank one, so that point cannot certify a two-dimensional lower
bound; at $(0,1/2)$ it has rank two, and Theorem 2 excludes every
semialgebraic scalar sufficient map for $T_2$.

## 4. Finite-resolution guarantees and impossibilities

### Theorem 4 — Sound margins and collision lower bounds

Under (1)–(3), every allowed observation error satisfies

\[
|p_i(\widehat z)-t_i(x)|\leq E_i.
\]

Thus $\mu\geq0$ certifies the declared absolute tolerance. Conversely,
if two source points produce the same quantized observation and some task
values differ by more than $2\varepsilon$, no decoder of that observation
can satisfy tolerance $\varepsilon$ at both points.

**Proof.** The segment from $z=\Psi(x)$ to $z+e$ lies in the enlarged
rectangle $B$. The fundamental theorem of calculus gives

\[
p_i(z+e)-p_i(z)
=\int_0^1\sum_j \partial_jp_i(z+te)e_j\,dt.
\]

Take absolute values and use $ |e_j|\leq\delta$ and the derivative bounds
to obtain $\delta\sum_jb_{ij}=E_i$. Equation (1) replaces $p_i(z)$ by
$t_i(x)$. For the converse, a common observation requires a common decoded
value $a$. If both errors were at most $\varepsilon$, the triangle
inequality would give $ |t_i(x)-t_i(x')|\leq2\varepsilon$, a contradiction.
∎

The executable uses the exact nearest-grid convention

\[
q_h(z)_j=\left\lfloor z_j/h+1/2\right\rfloor \quad(h>0).
\]

It verifies both quantized equality and strict task separation for every
claimed quantization collision. A negative certified margin by itself is
not an impossibility proof: a conservative bound can fail even when the
requested tolerance is attainable.

For a threshold query $t(x)\geq c$, an error bound $E$ certifies its sign
whenever $|t(x)-c|>E$. For the comparison of two separately read values with
error bounds $E_1,E_2$, the comparison is certified whenever
$|t(x)-t(x')|>E_1+E_2$. These follow by subtracting the two error intervals.
At an exact threshold or equality, a positive error bound alone does not
certify the Boolean answer. This is the precise role of a declared gap or
tolerance in continuous predicate tasks.

**Exact-real obstruction.** If $M$ is connected and a continuous real-valued
task is nonconstant, no finite-valued observation supports an exact decoder.
Indeed the task image is connected and has at least two values, so it includes
a nondegenerate interval, whereas a map through a finite set has finite image.
For compact $M$, every continuous finite-dimensional display has bounded
image, so a fixed positive grid step gives finitely many grid observations.
For a vector task, apply a linear functional distinguishing two of its values.

**Concrete resolution impossibility.** Take $M=[0,1]$, $T(x)=x$, the sole
chart $\Phi(x)=x$, step $h=1/2$, and tolerance $\varepsilon=1/16$.
The points $0$ and $3/16$ both round to grid index zero, while their task
difference $3/16$ exceeds $2\varepsilon=1/8$. This proves impossibility
for the declared family, rather than merely reporting a failed margin test.

## 5. One subject, three tasks, and three distinct selected media

### Theorem 5 — Strict task non-collapse

Let $M=[-1,1]^2$, and declare the tasks

\[
T_x(x,y)=x,\qquad T_y(x,y)=y,\qquad T_r(x,y)=x^2+y^2.
\]

Declare the display family

\[
\Phi_x=x,\quad\Phi_y=y,\quad\Phi_r=x^2+y^2,
\quad\Phi_{xy}=(x,y).
\]

Use identity observation and the quality model (4). Whenever the rows are
resolution-eligible, each task has its own distinct scalar chart as its unique
Pareto winner in this family. The conclusion also holds when the baseline
identity row is ineligible because the scalar row has the better margin.

**Proof.** For each task, its corresponding scalar chart has decoder $z$,
degree one, work one, active dimension one, and sensitivity one. The other
scalar charts fail sufficiency with the following rational pairs:

| Task | Failing chart | Equal-chart pair with unequal task values |
|---|---|---|
| $x$ | $y$ | $(0,0),(1,0)$ |
| $x$ | $x^2+y^2$ | $(-1,0),(1,0)$ |
| $y$ | $x$ | $(0,0),(0,1)$ |
| $y$ | $x^2+y^2$ | $(0,-1),(0,1)$ |
| $x^2+y^2$ | $x$ | $(0,0),(0,1)$ |
| $x^2+y^2$ | $y$ | $(0,0),(1,0)$ |

For $T_x$ and $T_y$, the identity chart has the same decoder degree,
work, and sensitivity but larger active dimension. For $T_r$, its decoder
is $z_1^2+z_2^2$, with degree two, work four, dimension two, and sensitivity
$4(1+\delta)$ on the enlarged square. Therefore the corresponding scalar
chart strictly dominates the identity row in each task. All readout
polynomials are unique on their observation images, which have nonempty
interior in their respective dimensions. ∎

There is a stronger lower bound than inspection of four candidates. No map
to $\mathbb R^k$ for $k\leq2$ can make all three tasks affine. Evaluate
$1,x,y,x^2+y^2$ at

\[
(0,0),\quad(1,0),\quad(-1,0),\quad(0,1).
\]

The resulting matrix is

\[
\begin{pmatrix}
1&0&0&0\\
1&1&0&1\\
1&-1&0&1\\
1&0&1&1
\end{pmatrix},
\]

with determinant $-2$. Its rank four contradicts the upper bound
$k+1\leq3$ from (6). The bound is sharp: the three-dimensional map
$(x,y,x^2+y^2)$ makes all tasks coordinate readouts. Its larger dimension
prevents it from tying the three task-specific one-dimensional optima.

## 6. A strict modality flip with fixed subject and task

### Theorem 6 — Profile-dependent reversed Pareto domination

Fix $M=[-1,1]^2$, task $T(x,y)=x+y$, tolerance $\varepsilon=1/4$, and
the two charts

\[
A(x,y)=(x+y,y),\qquad B(x,y)=(x,y).
\]

Fix $h=1/8$, hence $\delta=1/16$. Only the observation profile changes:

\[
R_1=I_2,\qquad R_2=\begin{pmatrix}1&1\\0&1\end{pmatrix}.
\]

Then $A$ strictly Pareto-dominates $B$ under profile 1, and $B$
strictly Pareto-dominates $A$ under profile 2.

**Proof.** The identities and exact metrics are:

| Profile | Chart | Observed coordinates | Decoder | Work | $L$ | Margin |
|---|---|---|---|---:|---:|---:|
| $R_1$ | $A$ | $(x+y,y)$ | $z_1$ | 1 | 1 | $3/16$ |
| $R_1$ | $B$ | $(x,y)$ | $z_1+z_2$ | 2 | 2 | $1/8$ |
| $R_2$ | $A$ | $(x+2y,y)$ | $z_1-z_2$ | 2 | 2 | $1/8$ |
| $R_2$ | $B$ | $(x+y,y)$ | $z_1$ | 1 | 1 | $3/16$ |

Every decoder is exact, every degree is one, and every active dimension is
two. The sensitivity of an affine decoder $a^Tz+b$ for the infinity norm
is exactly $\sum_j|a_j|$: the upper bound is the triangle inequality and
equality follows by choosing coordinate errors with the signs of $a_j$.
Substitution in (3) gives the displayed margins. Work, sensitivity, and
negative margin all improve strictly in the stated direction, while every
other coordinate of (4) is equal. ∎

This example changes the reader's available observed coordinates, not the
subject, task, tolerance, chart maps, or scoring rule. Both observation
matrices are invertible. The change in cost is therefore not an artifact of
discarded information. The model charges coordinate readout and polynomial
combination after the declared observation transform. If all linear
combinations instead had equal primitive cost and equal noise, this particular
flip would no longer follow; that would be a different profile.

## 7. A linked atlas strictly dominates a continuous family

### Theorem 7 — Two-chart dominance, sharp switching threshold, and fold obstruction

Let $M=[-1,1]^2$, with the joint task

\[
f(x,y)=y,\qquad g(x,y)=y-x^2.
\]

Declare the continuous family of global injective polynomial charts

\[
\Phi_a(x,y)=(x,y-a x^2),\qquad 0\leq a\leq1.                    \tag{8}
\]

Use identity observation. A linked pair $\Phi_0,\Phi_1$, routing $f$ to
the first chart and $g$ to the second, strictly Pareto-dominates every
single chart in (8), provided $0\leq s\leq2$ and all compared rows are
resolution-eligible. Ineligible single rows cannot displace an eligible
atlas. The switching threshold $s=2$ is sharp for domination of every
singleton under the declared work rule.

**Proof of chart validity and links.** Every chart has polynomial inverse

\[
\Phi_a^{-1}(u,v)=(u,v+a u^2).
\]

Hence these are injective global charts on the same subject. The overlap is
all of $M$. The coordinate transition from chart $a$ to chart $b$ is

\[
\Phi_b\Phi_a^{-1}(u,v)=(u,v+(a-b)u^2),                          \tag{9}
\]

and its inverse is obtained by interchanging $a,b$. In particular the
two atlas transitions are $(u,v)\mapsto(u,v-u^2)$ and
$(u,v)\mapsto(u,v+u^2)$. Their two compositions are the identity by direct
polynomial cancellation. Polynomial transitions are, in particular, rational
transitions with denominator one.

**Proof of singleton lower bounds.** In chart $a$, the unique decoders are

\[
p_f(u,v)=v+a u^2,\qquad p_g(u,v)=v+(a-1)u^2.                    \tag{10}
\]

Uniqueness follows because $\Phi_a(M)$ has nonempty interior. At least one
quadratic coefficient is nonzero, so the suite's minimum decoder degree is
two. The total work is four at $a=0,1$ and six at $0<a<1$. On the
noise-enlarged enclosure, $ |u|\leq1+\delta$, so the exact derivative-norm
bounds are

\[
L_f(a)=1+2a(1+\delta),\qquad
L_g(a)=1+2(1-a)(1+\delta).
\]

Therefore

\[
L_{\rm single}(a)=1+2\max(a,1-a)(1+\delta)\geq2+\delta,         \tag{11}
\]

with equality exactly at $a=1/2$. The certified suite margin is
$\varepsilon-\delta L_{\rm single}(a)$.

**Proof of atlas bounds and domination.** The routed atlas decoders are both
the second coordinate $v$. Thus its degree is one, total work is $2+s$,
active dimension is two, sensitivity is one, and margin is
$\varepsilon-\delta$. Exactness and warrant hold by (9)–(10). For
$s\leq2$, atlas work is at most four and therefore no greater than that of
any singleton. Degree and sensitivity are strictly smaller; the other
coordinates of (4) are no worse. If $h>0$, margin is also strictly larger.
For $s>2$, atlas work exceeds four, so it cannot dominate either endpoint
singleton. This proves the exact threshold. ∎

For the executable probe, choose

\[
h=1/8,\quad\delta=1/16,\quad\varepsilon=1/2,\quad s=1/2.
\]

Then:

| Candidate | Degree | Total work | Active dimension | $L$ | Margin |
|---|---:|---:|---:|---:|---:|
| $\Phi_0$ | 2 | 4 | 2 | $25/8$ | $39/128$ |
| $\Phi_{1/2}$ | 2 | 6 | 2 | $33/16$ | $95/256$ |
| $\Phi_1$ | 2 | 4 | 2 | $25/8$ | $39/128$ |
| Routed $\Phi_0,\Phi_1$ atlas | 1 | $5/2$ | 2 | 1 | $7/16$ |

Equation (11) proves the result for every real $a\in[0,1]$; checking three
parameter values alone would not prove that statement. The executable's
universal shear-family certificate records the interval bound separately from
the concrete instances used for ordinary frontier enumeration.

**General interval and radius certificate.** The executable also recognizes
the following rescaling without consulting any task or subject name. Let
$x_i\in[-R,R]$, $R>0$, let $x_j$ vary over a nondegenerate rational interval,
and replace the endpoints $0,1$ by rational $b_0<b_1$. The tasks are
$x_j-b_0x_i^2$ and $x_j-b_1x_i^2$, and the chart is
$(x_i,x_j-a x_i^2)$ for $a\in[b_0,b_1]$. Its decoders are
$v+(a-b_0)u^2$ and $v+(a-b_1)u^2$. Therefore every singleton has degree
two, work at least four, and exact derivative-norm bound

\[
L_{\rm single}(a)
=1+2\max(a-b_0,b_1-a)(R+\delta)
\geq1+(b_1-b_0)(R+\delta).
\]

Equality holds at the parameter midpoint. Routing the endpoint tasks to the
endpoint charts gives degree one, work $2+s$, and sensitivity one. The
transition is still (9), so the preceding dominance proof applies for
$s\leq2$. The singleton margin is at most
$\varepsilon-\delta[1+(b_1-b_0)(R+\delta)]$. These are exactly the
quantities in a `shear_atlas_bound` certificate.

**An obstruction beyond the shear family.** No injective map
$\Phi:M\to\mathbb R^2$ can make both $f$ and $g$ affine. Suppose
$F=(f,g)=A\Phi+b$. The three values of $F$ at $(0,0),(0,1),(1,0)$
are $(0,0),(1,1),(0,-1)$, which are not collinear. Hence $A$ has rank
two and is invertible. Thus $\Phi=A^{-1}(F-b)$. But $F(x,y)=F(-x,y)$,
so $\Phi$ identifies these distinct points whenever $x\ne0$, a
contradiction. No smoothness assumption is needed for this obstruction.

This stronger obstruction does not assert atlas domination of every possible
injective two-dimensional chart under every conditioning metric. The strict
domination theorem is for the declared family (8). If noninjective task
statistics are admitted as single candidates, $(f,g)$ itself gives two
linear readouts and defeats the claimed global obstruction to injective
charts. Likewise, if switching cost is a separate minimized Pareto coordinate,
an atlas with positive switch cost cannot dominate a zero-switch singleton.
These are exact boundaries of the theorem, not omitted exceptional cases.

## 8. Certificate checking, invariance, and completeness

### 8.1 Positive and negative certificates

A positive certificate supplies normalized polynomial decoders, denominator
bounds, image enclosures, derivative bounds, errors, and scores. The checker
reconstructs the relevant rational maps and re-expands every identity from
the input. It does not accept the producer's status as a proof.

A fibre-collision certificate supplies two rational source points, proves
their domain membership, checks all denominators, compares their observation
coordinates exactly, and exhibits an unequal task coordinate. This is a
complete proof of insufficiency for that candidate. Rational grid search is
a way to find certificates, not a complete search for every real collision.
Failure to find a pair is consequently not a sufficiency proof.

An atlas certificate supplies two-sided inverses and both coordinate
transitions. Every routed task identity is checked in the chart it uses, and
the switch cost is charged when both charts are used. Mere pairing of two
unrelated images would not establish an atlas.

For finite certified candidate sets, the checker recomputes all pairwise
dominance relations and therefore the exact non-scalarized frontier of the
reported quality vectors. It also recomputes reversed dominance for profile
flips and intersections of task-specific frontiers for divergence claims.

### 8.2 What the word “complete” means

There are several distinct completeness statements.

* Fixed rational polynomial identities, interval certificates, rational
  collision witnesses, and finite-vector Pareto comparisons are decided
  exactly by the checker.
* Bounded polynomial decoder existence is completely decided by coefficient
  matching on subjects with interior, subject to the declared search caps.
  On constrained lower-dimensional subjects this identity search is only a
  sufficient method.
* A finite frontier is complete relative to the declared, generated,
  successfully decided candidates and the declared decoder/certificate
  policy. An unresolved candidate prevents a claim of a complete frontier.
* A continuous-family lower bound requires a separate universal certificate;
  finite parameter sampling never supplies one.

Minimal degree does not by itself minimize work or sensitivity over all
decoders. For example, for the redundant chart $(x,2x)$, the task $x$
has decoders $z_1$ and $z_2/2$. Both have degree and work one, but their
sensitivities are one and $1/2$. A deterministic Gaussian-elimination
choice is therefore a declared readout policy, not a proof of the best
readout among all solutions. The theorem probes avoid this ambiguity: their
observation images have interior, so polynomial decoders are unique. The
general output must be read with its stated policy and completeness scope.

### 8.3 Coordinate and label invariance

Renaming variable labels while leaving their indexed polynomial meanings
unchanged changes no equation or inequality. A simultaneous permutation of
source coordinate indices, source interval coordinates, polynomial exponent
coordinates, rational witness coordinates, and chart declarations preserves
domain membership, identities, derivatives, and collision equality. Polynomial
expansion and interval arithmetic commute with that consistent permutation;
linear-system row order changes no solution existence or minimum degree.

Names of probes, tasks, charts, and variables have no mathematical role in
candidate scoring. Renaming identifiers can change display identifiers but
cannot change the comparison graph after the corresponding identifier
renaming. If a solver uses a deterministic choice among several decoders, its
policy must also be transported consistently; arbitrary changes to a
nonunique decoder are not a coordinate-renaming theorem.

### 8.4 Real-algebraic decidability and honest unknowns

For a fixed semialgebraic subject and fixed rational semialgebraic maps,
sufficiency is the first-order real sentence

\[
\forall x,x'\;[x,x'\in M\land\pi(x)=\pi(x')\Rightarrow
T(x)=T(x')].
\]

Quantifier elimination over real closed fields decides such sentences [R2].
Denominator conditions and fixed-degree polynomial factorization conditions
are also first-order real statements. Bounded-degree synthesis with **real**
coefficient variables is decidable in this sense, and can require real
algebraic coefficients rather than rational ones. Quantification over rational
coefficients is a different problem; it must not be silently replaced by
quantification over real coefficients.

The supplied program does not implement general multivariate real quantifier
elimination. Its bounded polynomial search, natural interval bounds, exact
linear algebra, and rational collision search are deliberately stated
decided classes. A high-degree input beyond a configured cap receives
`INCONCLUSIVE`; high polynomial degree is not asserted to make the underlying
real-algebraic problem undecidable.

The finite decoder system has $\binom{m+D}{D}$ unknown coefficients for
$m$ observed coordinates and degree bound $D$. Expanding its rational
substitutions can generate many source monomials. Thus an exact linear-algebra
decision at a fixed bound does not imply inexpensive search as dimension or
degree increases. General real elimination has separate complexity costs
[R2, R3]; no complexity lower bound is inferred merely from a configured cap.

Arbitrary smooth diffeomorphisms without a finite effective description are
not inputs to this engine. Even a simple unbounded parameter family need not
have an optimal member: for $T(x)=x$ and $\Phi_c(x)=cx$, $c\geq1$,
the decoder $z/c$ has sensitivity $1/c$. With fixed positive observation
step and no scale penalty, increasing $c$ strictly improves sensitivity and
margin forever. No finite $c$ is Pareto-optimal. A claim that every task
must possess an optimal chart without normalization or compactness
conditions would therefore be false.

## 9. Requirement-to-result map

| Requested result | Result here |
|---|---|
| Continuous sufficient statistic and lossless compression | Theorems 1–3; dimension bound (5); radial compression and refinement collision |
| Sharp degree/dimension obstructions | Affine kernel criterion; affine-scalar radial obstruction; Jacobian/image-dimension and function-span rank certificates |
| One continuous subject, three task-selected media | Theorem 5 and its exact six collision pairs |
| No global low-dimensional simultaneous affine readout | Rank-four evaluation certificate following Theorem 5 |
| Fixed subject/task, reversed modality dominance | Theorem 6; exact margins $3/16$ and $1/8$ |
| Linked atlas dominates every singleton in a continuous family | Theorem 7 for all $a\in[0,1]$, with explicit switch threshold and inverse transitions |
| Finite-resolution impossibility | Theorem 4 and exact nearest-grid collision example |
| Exact engine and independent mathematical checker | Companion Python files and schema; certificates described in §8 |
| Invariance and honest high-degree control | §8.3–8.4 and the executable property tests |

## References

**[R1]** Michel Coste, *An Introduction to Semialgebraic Geometry* (2002),
author's lecture notes. Background for semialgebraic images, dimension, and
real algebraic algorithms:
<https://perso.univ-rennes1.fr/michel.coste/polyens/SAG.pdf>.

**[R2]** James Renegar, “On the computational complexity and geometry of the
first-order theory of the reals. Part III: Quantifier elimination,”
*Journal of Symbolic Computation* **13** (1992), 329–352.
DOI: <https://doi.org/10.1016/S0747-7171(10)80005-7>.
This reference supports the general real-quantifier-elimination scope claim;
the executable does not claim to implement Renegar's algorithm.

**[R3]** Saugata Basu, *Algorithms in Real Algebraic Geometry: A Survey* (2014),
author's survey of effective quantifier elimination and its complexity:
<https://arxiv.org/abs/1409.1534>.

All exact numerical constants, factorization identities, fibre pairs,
matrix-rank certificates, and Pareto comparisons used for the concrete
constructions are derived above and checked by the companion programs.
