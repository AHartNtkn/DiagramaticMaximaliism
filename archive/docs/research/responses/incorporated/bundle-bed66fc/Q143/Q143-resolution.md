# Q143 resolved: laws, separated alternatives, and legal motion

## 1. Result and scope

There is a uniform construction for an unbounded-dimensional class in which affine readings, squared affine readings, and squared ranges constrain the **same native coordinates**. Its reusable instruction is:

> Resolve the signs of the locked squares, derive the common affine slice, and inspect the projected challenge on that slice and its residual metric sphere.

The instruction supplies an exact constancy proof, a separated alternate specimen, or an exact curve in native coordinates. It also supplies the verdict after each pin release and all inclusion-minimal sets of releases that change the verdict or permit a drag. It is derived from equations and measurement formulas; the input supplies no handle directions, component labels, geometric decomposition, or source-type tags.

The construction is a geometric implementation of exact algebra. It does **not** improve the worst-case decision complexity of an equally equipped symbolic algorithm. In fact, a restricted mixed family below makes deciding universal constancy coNP-complete. A shared local geometric instruction can therefore coexist with a long global proof. This distinction resolves the design and resource questions without attributing unlimited computation to a visual gesture.

The effective class, instruction vocabulary, recognition criterion, unsupported cases, exact witnesses, executable producer/checker, and finite-resolution assumptions are specified below. All mathematical claims about the new construction are proved here. Literature claims have references in §15. Executable examples and validation are described in the accompanying `README.md` and `validation.json`.

## 2. The three judgments

Let the legal native settings form $X\subseteq\mathbb R^N$, with named readings $f_i:X\to\mathbb R$. For an exact legal point $x$, a set of pinned reading identifiers $S$, and a challenge $q\notin S$, define

\[
F_S(x)=\{y\in X:\ f_i(y)=f_i(x)\text{ for every }i\in S\}.
\]

Let $C_S(x)$ be the points joined to $x$ by a continuous path in $F_S(x)$. The three exclusive judgments are:

| Code | Judgment | Exact condition |
|---|---|---|
| F | Globally forced | $q(y)=q(x)$ for all $y\in F_S(x)$. |
| C | Constant on the reachable component only | $q=q(x)$ on $C_S(x)$, and some $y\in F_S(x)$ has $q(y)\ne q(x)$. |
| M | Movable | Some $y\in C_S(x)$ has $q(y)\ne q(x)$. |

For the class constructed below, every connected component is path connected, with an explicit path formula. Thus “component” in C has no ambiguity. An unsuccessful search for a drag is never a certificate of F.

## 3. What the designer supplies, and what the loader discovers

### 3.1 Source class

The source supplies a finite list of coordinates, rational affine legal equations $D z=e$, and named exact rational formulas. After the loader derives a rational parametrization

\[
z=z_0+P y,\qquad y\in\mathbb R^n,
\]

each reading must be one of the following, as an identity on that legal affine space:

1. $a^T y+b$;
2. $(a^T y+b)^2$, also allowing an exactly recognizable positive scalar multiple;
3. $\alpha y^T G y+v^T y+w$, where all readings of this third kind have the same $G\succ0$, $\alpha>0$, and a nonnegative minimum.

Squared distances to labelled landmarks in a common Euclidean space satisfy (3). A restriction to a legal affine space gives

\[
\alpha\|y-c\|_G^2+\delta,
\]

where $\delta\ge0$. The offset is displayed explicitly; it can account for a landmark’s distance from the legal affine subspace. If there are no readings of kind (3), no metric is needed. Dimension, number of readings, number of legal equations, and coefficient sizes are unbounded.

This is a declared effective class, not a claim that every rational coordinate model has one such diagram. Nonlinear legal equations, nonconstant denominators, higher-degree readings, and incompatible positive quadratic forms receive an explicit unsupported response from this compiler. A more general exact real-algebraic solver is a separate available method (§12).

### 3.2 Recognition from formulas

The loader expands each restricted formula and compares coefficients. Zero quadratic part identifies an affine reading. A rank-one positive quadratic part, with the required linear and constant coefficients, identifies an affine square; an exact factor identity is retained. The remaining positive quadratic parts are tested for proportionality and positive definiteness. These operations derive the metric, square factors, and affine measurement rows.

Named readings and coordinates remain source identifiers. The loader does not infer intended pictures from their names. Reordering readings only permutes enumeration. Under a rational invertible affine coordinate change $y=T u+c$, the metric becomes $T^TGT$, rows become their pullbacks, and all specimens and curves map back by $T u+c$. The native judgments are unchanged. Intermediate basis choices and sign conventions need not be identical.

An arbitrary nonlinear reparametrization need not preserve this syntactic class. The same mathematical problem can then be unsupported by this compiler. A verified nonlinear chart and its inverse, or a richer curve/decomposition primitive, would have to be added explicitly. Semantic invariance does not imply that every restricted syntax recognizer accepts every equivalent presentation.

### 3.3 Fixed reader vocabulary

The designer supplies these operations and conventions before the query:

- exact rational/algebraic labels, with defining polynomials and isolating intervals when needed;
- inspection of original formulas, derived identities, row operations, and native coordinate values;
- a sign selector for a nonzero locked square, with zero treated as one branch;
- an affine-slice chart with its inverse native-coordinate map;
- a metric sphere chart, a dimension label, and exact radius information;
- a projected reading axis, including an explicitly marked optional square operation;
- a calibrated continuous straight segment or normalized circular arc;
- a discrete **switch specimen** command, which is never labelled a drag;
- pin/unpin and challenge-selection commands, which rebuild the affected certificates;
- exact coefficient arithmetic, algebraic comparison, and checked enumeration of sign choices.

The designer does not supply which rows span which other rows, which sign choices survive, the needed arcs, or the alternative specimen. The loader derives those marks. No human perception of coincident pixels is used as an equality test.

## 4. Construction and completeness

### 4.1 Sign choices become affine equations

For a locked square $\ell_i(y)^2=\ell_i(x)^2$, set $r_i=|\ell_i(x)|$. If $r_i=0$, use the single equation $\ell_i(y)=0$. Otherwise enumerate $\ell_i(y)=\sigma_i r_i$, with $\sigma_i\in\{-1,1\}$.

Every continuous pin-preserving path has a constant sign for each $r_i>0$: a continuous real function cannot move from $r_i$ to $-r_i$ while its square remains $r_i^2$. This supplies a separation certificate, not merely two disconnected marks on a page.

Retain every signed affine lock. Normalize a locked range by its positive quadratic coefficient. Subtract one normalized locked range from every other one. Their quadratic terms cancel, producing affine equations. For one sign vector the resulting system is

\[
A y=d_\sigma.
\]

All sign vectors use the **same matrix $A$**. Only the right-hand side changes. Thus a single row factorization and a single nullspace basis serve all sign choices for this pin set. Inconsistency is certified by an exact row combination $0=c\ne0$.

### 4.2 One affine space, optionally cut by one sphere

Write a consistent solution set as $E_\sigma=p_\sigma+N\mathbb R^k$, with $N$ of full column rank. With no range pin this is the whole sign branch and is path connected.

With a range pin, normalize its equation to

\[
Q(y)=y^TGy+v^Ty+w=r.
\]

Set $K=N^TGN\succ0$. Complete the square on $E_\sigma$:

\[
c_\sigma=p_\sigma-NK^{-1}N^T(Gp_\sigma+v/2),\qquad
\rho_\sigma^2=r-Q(c_\sigma).
\]

Then, exactly,

\[
F_\sigma=\{c_\sigma+Nu:\ u^TKu=\rho_\sigma^2\}.
\]

Handle $k=0$ before attempting to invert $K$: the affine solution is one point, retained exactly when it satisfies the range equation. For $k>0$:

| Residual | Feasible set | Path components |
|---|---|---|
| $\rho^2<0$ | Empty | None |
| $\rho^2=0$ | $\{c\}$ | One singleton |
| $\rho^2>0, k=1$ | Two points | Two singletons |
| $\rho^2>0, k\ge2$ | Metric sphere | One path-connected set |

Different nonzero sign vectors cannot be joined under the pins. The last table therefore gives a complete component decomposition, including singular and zero-radius cases. No regular-value assumption is used.

The same $N$ and $K$ serve all branches. The centers are affine functions of the sign variables where consistency holds, and squared radii are quadratic functions of them. This is the precise reusable structure behind the diagram.

### 4.3 The projected reading test

An affine challenge restricted to a centered sphere is

\[
\ell(c+Nu)=\alpha+\beta u,\qquad\beta=a^TN.
\]

For $k\ge2$ and $\rho>0$, its exact image is

\[
I=[\alpha-\Delta,\alpha+\Delta],\qquad
\Delta=\rho\sqrt{\beta K^{-1}\beta^T}.
\]

The endpoints follow from the Cauchy–Schwarz inequality in the $K$-inner product, with equality at

\[
u_\pm=\pm\rho\frac{K^{-1}\beta^T}{\sqrt{\beta K^{-1}\beta^T}}
\]

when $\beta\ne0$. Every intermediate value occurs because the sphere is connected and the image of a connected set under a continuous scalar function is an interval. Consequently an affine reading is constant exactly when $\beta=0$. A squared affine reading is constant exactly when its underlying affine reading is constant: a nondegenerate real interval cannot have constant square.

A range challenge reduces to an affine challenge after subtracting the appropriate multiple of the pinned range. Thus the same projected-row test applies. A certificate records that subtraction, so a reader can check it against the original readings.

For $k=1$, evaluate both isolated points separately; never apply the interval rule across them. At $\rho=0$ or a zero-dimensional affine solution, evaluate the single point. Without a range pin, an affine challenge is constant iff its row annihilates $N$; the same holds for its square. A positive-definite range varies on every positive-dimensional affine space.

Equivalently, for an arbitrary quadratic challenge restricted to the sphere,

\[
q(c+Nu)=u^THu+g^Tu+d,
\]

constancy on a positive-radius sphere with $k\ge2$ is equivalent to $g=0$ and $H=\lambda K$. To prove necessity, subtract values at $u$ and $-u$ to obtain $g=0$, transform $K$ to the identity, evaluate on each coordinate axis to make all diagonal entries equal, then on normalized sums of two axes to make all off-diagonal entries zero. Sufficiency is substitution. This gives a coefficient-checkable identity, not a numerical sample test.

### 4.4 Verdict and witnesses

First test constancy on the initial component. If it fails, return M and a changing endpoint in that component. Otherwise, on every nonempty component verify that $q$ is constant at $q(x)$, or construct a point where it differs. If all components have that constant value, return F. If any component supplies a different value, return C and that specimen.

For F, the certificate accounts for **every sign assignment**, including empty ones, and supplies the restricted constancy identities. For C, it also supplies either a retained nonzero square sign that changes, or the sign of the one-dimensional residual sphere coordinate. The latter separator distinguishes the two points of an $S^0$ branch even when the original locked-square signs agree.

A component on which $q$ varies has an algebraic point with $q\ne q(x)$. The projected interval gives one constructively: inspect its two endpoints and its center value. After an optional square, these three values cannot all equal $q(x)$ when the interval is nondegenerate. A point realizing the middle value is obtained by a metric-orthogonal direction. An affine-space challenge can be tested on finitely many directions sufficient for a quadratic polynomial, or changed along a direction on which its restricted polynomial is nonconstant. No exhaustive numerical search is required.

### 4.5 Exact continuous motion

In an affine branch use the straight segment. On a positive-radius metric sphere, write endpoints as $c+Nu$ and $c+Nv$, with $u^TKu=v^TKv=\rho^2$. If $v\ne-u$, use

\[
\gamma(s)=c+N\frac{\rho((1-s)u+sv)}
{\sqrt{((1-s)u+sv)^TK((1-s)u+sv)}},\quad0\le s\le1.
\]

The denominator is positive: a zero convex combination of two equal-norm nonzero vectors would make them antipodal. The formula stays on the sphere by direct substitution. If the endpoints are antipodal and $k\ge2$, construct a $K$-orthogonal radius vector and concatenate two such arcs. For $k=1$ no such connecting path exists. Finally substitute $z=z_0+P\gamma(s)$ to make the entire path inspectable in native coordinates.

This proves termination and correctness of the mathematical producer for every algebraic query in the stated class. Exact real-algebraic arithmetic supplies the needed equality, order, square-root, and linear-system operations.

## 5. Structural criterion and the exact meaning of “one instruction”

For a declared instruction consisting of affine row operations, a single definite quadratic lift, affine slices, and sign splitting of affine squares, the source-wide recognition criterion is exact:

> There is a lift $h=y^TGy$, $G\succ0$, in which every remaining range reading is affine in $(y,h)$, if and only if all its homogeneous quadratic matrices are positive scalar multiples of one positive-definite matrix.

Proof: an expression $\alpha h+v^Ty+w$ has quadratic matrix $\alpha G$; conversely proportional quadratic matrices leave only affine differences. The paraboloid and its hyperplane sections are **derived**, not supplied. Squares use their two signed affine levels before this lift. One lifted chart and a discrete sign selector therefore suffice for the whole mixed class, in any supported affine presentation.

A query-specific version can accept more sources. After imposing derived affine equations, restrict all residual quadratic equations to the remaining direction space. Generate every affine equation obtainable by a linear combination cancelling the quadratic parts, impose those equations, and repeat while the affine dimension decreases. This stops in at most $n$ decreases. The residual instruction applies when the span of residual quadratic matrices has dimension zero, or dimension one with a definite generator. Dimension zero gives an affine problem; dimension one gives one metric sphere after completing the square. Redundant zero equations are discarded only after their coefficients and constants are checked.

This is a criterion for reduction by the **specified algebraic and geometric operations**. It is not an if-and-only-if characterization of every set that happens to be homeomorphic to a sphere, nor of all possible diagram languages. Additional identities, factoring newly formed quadratics, nonnegativity arguments, or a nonlinear coordinate change can make a source solvable by a stronger compiler. Those are additional operations with additional certificates.

For example, locks on $y_1^2+y_2^2+y_3^2$ and $y_1^2+2y_2^2+3y_3^2$ have nonproportional positive quadratic matrices. This source fails the source-wide single-lift criterion. A reader must add a second quadratic relation and a certified intersection-curve primitive, a verified special reduction, or a general real-algebraic roadmap. Silently showing only one sphere would drop a pin. The delivered implementation reports this source as unsupported.

The stronger query-specific closure test is a proved extension, not a claim that the delivered source-wide recognizer implements that additional acceptance policy.

## 6. Pin changes, reuse, and singular points

If $T\subseteq S$, then $F_S(x)\subseteq F_T(x)$ and $C_S(x)\subseteq C_T(x)$. Therefore every old native counterexample and every old certified path survive release. An F proof or a C separation need not survive: its assumptions may have been removed. The verdict order under release is

\[
F<C<M.
\]

The display labels each row, sign separator, and radius equation with the pin identifiers that justify it. Releasing a pin erases its assumption, changes the affine row system, and recomputes its nullspace and radius. A released sign label stops asserting separation. Old native specimens remain the same points, and old valid paths remain the same curves, even if new chart coordinates or component identifiers differ.

For an added pin, a prior F proof restricts to the smaller fibre. A prior alternate specimen or path is retained only after the new equation is checked. Refinement can split a prior path component. This is why marks carry formulas and assumptions rather than permanent component numbers.

For each singleton release the producer reruns the judgment. To distinguish necessary combinations, enumerate all subsets $R\subseteq S$, judge $S\setminus R$, and report inclusion-minimal $R$ for each requested target: a changed verdict, a counterexample, or a drag. These targets are different; the report does not conflate them. Monotonicity permits pruning. The number of minimal sets can be exponential: for degree-below-$d$ polynomials, lock $m$ distinct signed evaluations of $p=1$ and challenge a distinct site. At least $d$ retained evaluations force the polynomial; fewer than $d$ permit a changing vanishing-polynomial direction. There are exactly $\binom{m}{d-1}$ minimal releases that permit a drag, each releasing $m-d+1$ pins.

Zero squares are handled by $\ell^2=0\iff\ell=0$, even though the gradient of the square vanishes. A zero residual radius is a singleton, even though the sphere equation has zero gradient there. Thus a tangent-space null vector is not automatically a legal motion. Rank, consistency, radius sign, and component dimension are recomputed exactly at each pin change.

## 7. The mixed control, with all witnesses

Use native coordinates $(a,b,t)$, initial point $x=(1,0,1)$, readings

\[
A=a^2,\quad B=(a+b)^2,\quad R=a^2+b^2+t^2,\quad q=(a+b/2)^2.
\]

| Pins | Exact feasible sets | Judgment for $q(x)=1$ |
|---|---|---|
| $A=1,B=1$ | $(a,b)=(1,0),(1,-2),(-1,2),(-1,0)$, with arbitrary $t$ | C |
| $A=1,B=1,R=2$ | $(a,b,t)=(\pm1,0,\pm1)$ | F |
| $A=1,R=2$ | $a=\pm1,\ b^2+t^2=1$ | M |

**Component-change trace.** With only A and B pinned, the alternate $y=(1,-2,1)$ satisfies both locks and has $q(y)=0$. On the initial branch $a=1,a+b=1$, one has $b=0$ and $q=1$. The continuous quantity $a+b$ would have to change from $1$ to $-1$ to reach the alternate, contrary to $B=1$. The alternate is a valid refutation of a global claim despite the absence of a drag.

**Proof trace.** Add $R=2$. The square pins imply $b=0$ or $b=-2a$. In the second case $a^2+b^2=5$, contradicting $a^2+b^2+t^2=2$. Hence $b=0$, $a^2=1$, and $q=a^2=1$. In the diagram the rejected sign choices have residual squared radius $-3$. The surviving choices have $t^2=1$. This proof uses all three readings on the same coordinates.

**Drag trace.** Release B, retaining A and R. For $0\le s\le1$,

\[
\gamma(s)=\left(1,\frac{2s}{1+s^2},\frac{1-s^2}{1+s^2}\right).
\]

It starts at $x$, ends at $(1,1,0)$, and preserves $a^2=1$ and $a^2+b^2+t^2=2$. The challenge changes from $1$ to $9/4$. The identity $(2s)^2+(1-s^2)^2=(1+s^2)^2$ checks every point of the drag.

Starting with A, B, and R pinned, releasing A gives M, releasing B gives M, and releasing R gives C. One explicit A-release path is

\[
(a,b,t)=(1-s,s,\sqrt{1+2s-2s^2}),\quad 0\le s\le1.
\]

It preserves B and R and ends with $q=1/4$. All other subsets of these three pins give M except the full set (F) and ${A,B}$ (C).

## 8. An unfamiliar mixed presentation and a growing family

Take five native coordinates $y_0,\ldots,y_4$, initial point zero, and expose only expanded formulas under neutral identifiers. For legibility, the equivalent exact factor identities are displayed here as **derived marks**:

\[
\begin{aligned}
R_{041}&=(1+y_0+y_1)^2,\\
R_{006}&=(1+y_0+2y_1+y_2)^2,\\
R_{023}&=(1+y_0+y_1)^2+(y_1+y_2)^2+(1+y_2+y_3)^2
 +(y_3+y_4)^2+y_4^2,\\
R_{059}&=y_3+2y_4,\\
R_{018}&=(1+y_0+3y_1/2+y_2/2)^2.
\end{aligned}
\]

The legal space is all of $\mathbb R^5$. These formulas are obtained from

\[
(a,b,t,u,v)=(1+y_0+y_1, y_1+y_2, 1+y_2+y_3, y_3+y_4, y_4),
\]

an invertible affine map. The loader does not receive that map. It recognizes the square factors and the common positive-definite quadratic form from coefficients. The extra affine pin $R_{059}=0$ is $u+v=0$, so an affine reading, both square readings, and a range all act on the same coordinate tuple.

Challenge $R_{018}$. Pins $R_{041}=R_{006}=1,R_{059}=0$ give C, with native alternate $(2,-2,0,0,0)$, whose challenge is zero. Add $R_{023}=2$ and the challenge becomes F, with value one. Release $R_{006}$ while retaining the other three pins and the challenge becomes M. A changing native endpoint is $(-2,2,-1,0,0)$, with challenge $9/4$.

The native drag is the inverse affine image of §7's rational circle path, with $u=v=0$:

\[
y_2=t-1,\quad y_1=b-t+1,\quad y_0=-b+t-1,\quad y_3=y_4=0.
\]

Substitution checks all original formulas. The construction and tests also permute the measurement order; no source label controls the mathematical branch chosen.

For an unbounded family, use $n\ge5$ coordinates, $w_i=y_i+y_{i+1}+c_i$ for $i<n-1$, $w_{n-1}=y_{n-1}+c_{n-1}$, with $c_0=c_2=1$ and other $c_i=0$. Set $a=w_0,b=w_1,t=w_2$, add the remaining $w_i^2$ to the range, and permit affine locks on those same coordinates. The transformation has determinant one. The same C/F/M proof and drag survive with the extra coordinates zero, while deleting extra affine locks changes residual sphere dimension. This is one coefficient-driven construction over growing dimension, not a catalogue of two source-specific diagrams.

## 9. Polynomial controls and actual handle costs

### 9.1 Signed evaluation pins

Let $\deg p<d$, with distinct rational sites. If signed evaluations at a set $T$ are locked, a legal difference $h=p'-p$ vanishes at every site in $T$. Thus

\[
h(z)=V_T(z)g(z),\quad V_T(z)=\prod_{s\in T}(z-s),\quad\deg g<d-|T|.
\]

For $|T|=d-1$, this is one line of coefficient vectors, spanned by the monic polynomial $V_T$. Different $T$ have different root sets and hence different direction lines. With $m\ge d$ sites, a fixed direction catalog admitting a nonconstant direct straight move for every such $T$ therefore needs at least

\[
N=\binom m{d-1}
\]

directions. This counts directions, not adaptive programs that construct a direction after the query.

| Device | Preprocessing/storage | Per-query cost, with stated conventions |
|---|---|---|
| Explicit fixed catalog | $\Theta(dN)$ rational coefficients; $O(d^2N)$ naive product construction | Read/rank a sorted pin subset in $O(d)$ unit-cost steps using precomputed binomials; fetch its pointer; output/update $d$ coefficients in $\Omega(d)$ work. |
| Construct $V_T$ after selection | No exponential direction table | $O(d^2)$ naive coefficient operations; an exchange of one retained factor costs $O(d)$ by exact division and multiplication. |
| Dense elimination | Evaluation matrix $O(md)$ entries | $O(d^3)$ for $d-1$ rows, or suitable $O(d^2)$ retained-factorization updates. |

The reading of the pin list and materialization of the coefficient vector are not constant-time lookup. These are field-operation counts; coefficient bit lengths and subset-index bit lengths are additional. A symbolic competitor is allowed the same products, indexing, factorizations, and updates.

### 9.2 The degree-two square example

At $p(z)=a+bz=1$, pin $p(0)^2=p(1)^2=1$. The four specimens are

\[
(a,b)=(1,0),(1,-2),(-1,2),(-1,0).
\]

Their midpoint-square values are $1,0,0,1$. All four specimens are isolated. The judgment is C. In particular $p=1-2z$ is an exact alternate; a reader can evaluate both locks directly.

Release the second pin: $(a,b)=(1,s)$, $0\le s\le1$, changes the midpoint square to $9/4$. Release the first: $(a,b)=(1-s,s)$ preserves $p(1)=1$ and changes it to $1/4$. Both are M.

Also pin $p(1/2)^2=1$. Only $p=1$ and $p=-1$ remain. Every other **squared** evaluation is forced to one; a **signed** evaluation has judgment C. If the original endpoint locks are signed, $p(0)=p(1)=1$ uniquely forces $p=1$, so every reading is F.

To see several releases are necessary, take the three distinct signed locks at $0,1/2,1$, and challenge the evaluation at $2$. Releasing any one leaves two distinct signed evaluations and remains F. Releasing any two leaves one signed evaluation and gives M. With three square locks, each single release changes F to C, but two releases are required to obtain M. These are different release questions.

### 9.3 Growing square-evaluation families

If $p$ and $r$ have degree below $d$ and their squares agree at $2d-1$ distinct sites, $p^2-r^2$ has more roots than its degree, so

\[
(p-r)(p+r)=0\quad\Rightarrow\quad r=p\text{ or }r=-p.
\]

Hence every squared evaluation is forced. This is the full-spark Vandermonde instance of real phase retrieval and its complement-property characterization [1]. It is a universal recovery threshold, not a necessary number of locks for each individual polynomial. Below the threshold a partition of the sites into two sets of size at most $d-1$, with vanishing polynomials $u,v$, gives $p=(u+v)/2,r=(v-u)/2$, so $p^2-r^2=uv$ vanishes on all locked sites while $p\ne\pm r$.

The permitted baselines therefore include sign enumeration, Vandermonde elimination, and factorization of $p^2-r^2$. The diagram receives no advantage by denying those operations to the symbolic comparator.

## 10. Range controls: dimension and coalescence

In the plane, let the moving point be $(u,v)$, initially $(0,1)$. Pins to $(-1,0)$ and $(1,0)$ give

\[
(u+1)^2+v^2=(u-1)^2+v^2=2.
\]

Subtraction gives $u=0$, then $v^2=1$. The squared distance to $(0,2)$ is $5-4v$, with values one and nine. The judgment is C, and $(0,-1)$ is the alternate. The sign of $v$, derived from the two range equations, is the separator.

In three dimensions the same labelled positions lie in the $w=0$ plane, but the source permits the moving point to leave it. The two equations now give

\[
u=0,\quad v^2+w^2=1.
\]

The judgment is M. An exact drag is

\[
\left(0,\frac{1-s^2}{1+s^2},\frac{2s}{1+s^2}\right),\quad0\le s\le1,
\]

ending at $(0,0,1)$, with challenge five. Two rational quarter-arcs can reach the reflected point $(0,-1,0)$.

At initial height $h$, the residual equations are $u=0,v^2+w^2=h^2$, and the challenge is $4+h^2-4v$. At $h=0$ both alternatives coalesce at a single point and the verdict is F, in either ambient dimension. The diagram shows the source's allowed dimension, not just four points drawn in a plane. Ordinary trilateration already explains these controls; the contribution here is their inclusion in the same mixed-coordinate compiler and certificate vocabulary.

## 11. Resource bounds and limitations of competing displays

### 11.1 Attainable bounds

Let $N$ be native coordinate dimension and $n$ legal affine dimension, $m$ the number of named readings, $s$ the number of nonzero locked squares, and $p$ the number of locks. Charge parsing and formula expansion separately, or supply expanded coefficient lists for the restricted degree-two polynomials. From those coefficient lists, recognition and the shared row/metric factorizations use a polynomial number of exact field operations in $N,n,m,p$. Charge elimination of the original source equations separately as preprocessing. A direct implementation gives the conservative bound

\[
O\!\left(2^s(N+n+m+p+1)^4\right)
\]

field operations for one challenge, plus polynomially many algebraic square-root, equality, and order calls per enumerated branch and the bit costs of all arithmetic. This loose bound covers dense elimination per branch, certificate construction, and polynomially many quadratic witness probes. Factoring the shared row matrix once improves the polynomial factor but not the $2^s$ enumeration bound. The implementation favors explicit checkable records over claiming that optimized factorization bound.

For $p$ possible retained locks with $s$ nonzero square locks, separate evaluation of all release sets has total branch count

\[
\sum_{T\subseteq S}2^{|T\cap S_{\rm square}|}
=3^s2^{p-s}.
\]

Multiply by a polynomial per-branch factor and by the number of challenges if all are requested. This is a finite attainable bound, not a polynomial promise. Streaming the sign choices uses polynomial working space plus the retained output. An explicit full proof or component atlas can itself have exponential length.

### 11.2 Straight source-coordinate drags cannot realize the mixed motion

Declare the competing display to permit only straight source-coordinate drags that preserve every pin at every intermediate point. On a locked range with positive-definite quadratic part $G$, a line $y(s)=u+sv$ has a quadratic coefficient $v^TGv$. Constancy on a nondegenerate parameter interval forces that coefficient to zero, hence $v=0$.

Therefore **no nonconstant straight segment**, adaptive or prelisted, preserves the range. A finite concatenation does not help. This display cannot realize the mixed circle drag at all. It must add a calibrated curved gesture, change coordinates with a certified nonlinear map, or release a pin. This limitation concerns the mixed reader problem directly and is independent of the polynomial direction-count lower bound.

### 11.3 An explicit component atlas can require exponentially many entries

In coordinates $(s_1,\ldots,s_k,u,v)$, lock

\[
s_i^2=1,\qquad\sum_i s_i^2+u^2+v^2=k+1.
\]

There are exactly $2^k$ components, each a circle $u^2+v^2=1$. The affine reading $q=\sum_{i=1}^k3^i s_i$ is constant on each circle and has distinct values on distinct sign vectors: the largest differing term exceeds the sum of all smaller possible differences.

A display specification requiring one distinct stored/selectable record or simultaneous glyph per component consequently requires at least $2^k$ records/glyphs. This is a lower bound for that output format. A $k$-bit sign selector and one circle instruction compress the family; the symbolic baseline may use the same compression.

### 11.4 Global mixed constancy is already coNP-hard

This subsection uses binary encoding of integers and polynomial **bit** time, separately from the algebraic-operation counts above.

Take positive integers $a_1,\ldots,a_k$, target $B>0$, and $A=\sum_i a_i$. Use coordinates $(y_1,\ldots,y_k,h,u,v)$ and initial point

\[
x=(1,\ldots,1,1,1,0).
\]

Pin all $y_i^2=1$, $h^2=1$, the affine reading

\[
L=\sum_i a_i y_i-Bh=A-B,
\]

and the range

\[
R=\sum_i y_i^2+h^2+u^2+v^2=k+2.
\]

Challenge the signed reading $h$. At $h=1$, positivity forces every $y_i=1$. At $h=-1$, the affine equation is equivalent to

\[
\sum_{i:y_i=-1}a_i=B.
\]

Every feasible sign vector leaves the circle $u^2+v^2=1$; $h$ is constant on that circle. Thus the verdict is F exactly when the SUBSET SUM instance has no solution, and C exactly when it has a solution. All inputs and witness coordinates are rational, and the initial point is always legal. SUBSET SUM is NP-complete [4]. A Boolean subset is a polynomial-size counterexample certificate here, so these restricted F and C decision problems are coNP-complete and NP-complete respectively.

Consequences: a polynomial-time producer for every mixed query would imply $P=NP$. A uniformly polynomial-size proof for every F verdict with a polynomial-time checker would imply $NP=coNP$. Neither statement is an unconditional exponential lower bound. They explain why a shared local diagram instruction cannot be promised to give a short global proof on every mixed input.

For example, $a=(2,3,7),B=5$ has alternate $(-1,-1,1,-1,1,0)$, with $L=7$, $R=5$, and challenge $-1$ instead of $1$.

## 12. Comparisons with the required symbolic baselines

The sign-splitting symbolic baseline in the question and this compiler have the same algebraic content: recognize square factors; split signs; keep affine equations; difference normalized ranges; reduce to an affine space or a sphere. Both may retain factorizations, arrangements, row updates, metric factorizations, and compressed sign families. The diagram's additional specification is how the derived rows, radius, projected reading, alternate specimen, and arc become reader inspections and gestures, with native-coordinate certificates. No asymptotic advantage over that baseline is claimed.

A general exact real decomposition with a component roadmap is more expressive. It can test whether $F_S(x)\cap\{q\ne q(x)\}$ is empty, locate the component of $x$, find whether that component meets the changing set, and construct a semialgebraic path if it does. One must include the challenge inequality in the decomposition or equivalent query computation; an arbitrary sample per component is insufficient to prove that a varying reading is constant. Singular sections and path certificates are part of the general method [2,3].

For orientation, Basu's survey gives the general semialgebraic roadmap upper bound $s^{k'+1}d^{O(k^2)}$ in its stated setting [2, Theorem 3.6]. Basu–Roy's divide-and-conquer result gives a different, sharper bound for algebraic zero sets with supplied algebraic points [3]. These are arithmetic-operation statements with specified input models, not universal bit bounds or a claim about the current best algorithm for every semialgebraic input. The present degree-two subclass admits the elementary component description proved in §4, so a full general decomposition is unnecessary here.

The four linked predecessor engines concern concrete refutations, directions from supplied linear invariants, specific two-limit route grammars, and finite observation/action distinctions [5–8]. They supply useful checking patterns. None of those stated interfaces supplies the mixed coefficient recognition and shared affine/sphere instruction required here. This construction explicitly supplies that missing derivation and its reader operations.

## 13. Figures and finite observation

![Mixed source: three judgments](figures/mixed_statuses.svg)

![Native polynomial and range controls](figures/native_controls.svg)

![The shared instruction](figures/shared_instruction.svg)

The supplied figures show native coefficient points, native range positions, the three mixed pin choices, and the shared projected-reading test. Their axes and dimension labels identify which exact chart is drawn. A two-dimensional slice used to illustrate a higher-dimensional sphere is labelled as a slice; omitted coordinates remain part of the certificate and coordinate inspector.

An ideal exact-geometry reader may inspect algebraic labels and perform the stated operations exactly. A finite-pixel reader instead needs exact text access, a certificate checker, or unbounded refinement. For the landmark control at height $h>0$, the two reflected challenge values differ by $8h$, which has no positive uniform lower bound over algebraic inputs. Thus fixed pixel precision alone cannot distinguish every coalescing pair or certify every equality. The same issue appears when a positive residual radius approaches zero.

The interactive figure uses a numerical drawing as a preview and exact stored certificates as the judgment. Its slider previews a certified path; the path formula and endpoint, rather than the sampled animation, establish legality. Switching to another sign choice is explicitly a specimen switch. Reading a verdict label without inspecting its derived proof/path is not the promised proof move.

## 14. Producer, checker, and unsupported output

`engine.py` takes coordinate names, affine legal equations, and exact formulas. It discovers the reading kinds from coefficients and emits branch evidence, the judgment, a native specimen, and a native path when appropriate. `check` independently replays the source-derived branch obligations and checks the emitted claim and witnesses; it does not trust a displayed verdict. The checker shares exact arithmetic and normalization code with the producer, so this is an executable certificate checker, not a separately verified proof-assistant kernel.

The tests check the required controls, zero squares and zero radii, both sphere dimensions, alternative specimens, exact path endpoints, release combinations, changes of measurement order, and affine reparametrization. Mutation tests check that missing branches, changed radii, changed endpoints, changed verdicts, and altered source data are rejected. The final validation receipt states the actual executed tests and results; no test count is assumed here.

An unsupported source produces a reason and no F/C/M judgment. For example, two incompatible positive quadratic matrices cannot be silently reduced to one range. A nonlinear formula is not silently replaced by its tangent. Missing or rejected pins do not disappear from a successful certificate.

The complete source, commands, figures, demonstration inputs and certificates, and test output are in the accompanying bundle. The interactive demonstration is a finite selection of exact generated queries; the executable producer is the implementation for arbitrary accepted sources and query points.

## 15. References

1. R. Balan, P. Casazza, D. Edidin, **On signal reconstruction without phase**, *Applied and Computational Harmonic Analysis* 20(3), 345–356, 2006. Theorem 2.8 and Corollary 2.6. [Author PDF](https://math.umd.edu/~rvbalan/PAPERS/MyPapers/AbsValFrame_ACHAarticle.pdf), [DOI](https://doi.org/10.1016/j.acha.2005.07.001).
2. S. Basu, **Algorithms in Real Algebraic Geometry: A Survey**, 2014 version, especially §3.1 and Theorem 3.6. [Author PDF](https://www.math.purdue.edu/~sbasu/raag_survey2011_final-sep4-2014.pdf).
3. S. Basu, M.-F. Roy, **Divide and Conquer Roadmap for Algebraic Sets**, *Discrete & Computational Geometry* 52(2), 278–343, 2014; corrected version 2016. [arXiv:1305.3211v6](https://arxiv.org/abs/1305.3211v6).
4. R. M. Karp, **Reducibility Among Combinatorial Problems**, in *Complexity of Computer Computations*, 85–103, 1972. The listed KNAPSACK problem is the 0–1 exact-sum decision problem used here. [Original paper](https://www2.seas.gwu.edu/~simhaweb/champalg/tsp/papers/KarpOriginal.pdf), [DOI](https://doi.org/10.1007/978-1-4684-2001-2_9).
5. [visual_counterexamples README at fd0e991](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/fd0e991/tools/engines/visual_counterexamples/README.md).
6. [affine_handles README at fd0e991](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/fd0e991/tools/engines/affine_handles/README.md).
7. [budgeted_motion README at fd0e991](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/fd0e991/tools/engines/budgeted_motion/README.md).
8. [portfolio_requirements README at fd0e991](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/fd0e991/tools/engines/portfolio_requirements/README.md).

## 16. Requirement closure

| Requirement in Q143 | Resolution |
|---|---|
| Three distinct answers; global alternate need not be reachable | Definitions in §2; completeness and separation in §4. |
| Design before instance, pins, or challenge | Coefficient compiler and fixed reader vocabulary in §3. |
| Source-backed forced proof, alternate, or continuous changing path | §§4.3–4.5, exact traces in §7, executable certificates. |
| Individual pin release and necessary combinations | §6; polynomial three-lock examples in §9.2. |
| Fixed signed-evaluation handles versus adaptive construction | §9.1 with storage, lookup, and construction costs. |
| Squared polynomial and phase-retrieval controls | §§9.2–9.3. |
| Plane versus space; reflected alternatives coalesce | §10. |
| Mixed coordinates, no supplied lifting or type catalogue | §§3–5 and §7. |
| Unlabelled growing family and changed presentation/order | §8 and executable tests. |
| Reusable visible proof/motion instruction | Projected-row/radius test in §4.3; explicit reader actions in §3.3. |
| Witness meaning survives pin changes, including singular settings | §6. |
| Structural criterion and required extension when it fails | §5; unsupported output in §14. |
| Fair comparison with symbolic and general exact solvers | §12. |
| Mixed-class resource limitation beyond fixed handles | Straight-drag obstruction, explicit-atlas lower bound, and coNP-complete mixed family in §11. |
| Producer, checker, figures, and native witnesses | Delivered code, certificates, figures, interactive demonstration, and validation receipt. |
| Exact geometry versus pixels | §13. |

No requested control is deferred to an unspecified future diagram. Inputs outside the declared instruction class are rejected explicitly, as requested.
