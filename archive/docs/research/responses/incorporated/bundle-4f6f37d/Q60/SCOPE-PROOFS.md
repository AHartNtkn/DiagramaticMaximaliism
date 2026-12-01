# Q60 scope proofs and trusted inference rules

The complete derivations are in the three proof chapters:

1. [Planar flows](proofs/flow.md): ideal/SOS completeness; quadratic and logarithmic searches; complete linear-symmetry strata; exact bifurcations; trapping, periodicity, uniqueness, attraction; logistic dissipation.
2. [Convex duality and plane curves](proofs/geometry.md): full conjugates, all contacts and support rays; normal-envelope elimination; complete critical sets; ordinary cusp jets; ellipse vertices and circle degeneracy.
3. [Probability fibers](proofs/distribution.md): complete marginal kernel and feasibility; three Markov ideals; fiber monotonicity; whole-box entropy and interaction bounds; zero-mass faces.

These chapters are part of the frozen proof contract. This overview identifies exactly what the code checks and which analytic implications are trusted theorem schemas.

## 1. Meaning of certification

For a raw input `S` and witness `W`, acceptance establishes the conclusion of the corresponding finite theorem rule for every parameter/state satisfying the checked domain. The conclusion is not a claim that the rule solves every input of the same syntactic kind. Rejection establishes only that this finite engine did not produce or accept the requested certificate; it is not a mathematical nonexistence result.

The checker independently verifies raw definedness, exact identities, ideal computations, parameter inequalities, complete enumerations in its stated scope, and witness coverage. It does not import candidate-discovery or plotting code. A certificate's `rule` tag selects an explicit theorem whose premises are reconstructed from the equations. It cannot add a new theorem merely by naming one.

## 2. Nonlinear equilibrium completeness

For the rotational cubic flow,

\[
x\dot y-y\dot x=x^2+y^2.
\]

Both derivatives zero imply a sum of two real squares is zero, hence `x=y=0`; direct substitution proves the converse. This is an explicit polynomial-ideal/SOS witness and crosses the linear-elimination boundary of Q57.

For the allowed anisotropic perturbation,

\[
\dot x=(\mu-R)x-(1+\varepsilon)y,\qquad
\dot y=(1-\varepsilon)x+(\mu-R)y,\qquad
|\varepsilon|\le\tfrac12,
\]

the independently derived witness is

\[
Q=(1-\varepsilon)x^2+(1+\varepsilon)y^2
=x\dot y-y\dot x,\qquad
\tfrac12R\le Q\le\tfrac32R.
\]

Thus the origin remains the only real equilibrium for every real `mu`. Ideal membership is recomputed with `mu` and `eps` retained as polynomial variables, so exceptional parameter values are not discarded by a rational-function-field elimination.

For the positive-quadrant flow, saturation by both state coordinates models the domain `u,v>0`; guarded positive prefactors and explicit ideal relations force `cu-d=0` and `bv-a=0`. Direct substitution proves the unique positive equilibrium `(d/c,a/b)`.

## 3. Radial and trapping implications

The exact isotropic identity is

\[
\dot R=2R(\mu-R),\qquad \dot\theta=1\quad(R>0).
\]

For `mu<0`, the origin is globally asymptotically stable. For `mu=0`, it is still globally asymptotically stable despite the nonhyperbolic linearization, since `R'=-2R²`. For `mu>0`, the unique periodic orbit is `R=mu`, with period `2*pi`, and every nonzero solution approaches it.

The anisotropic witness satisfies `Q'=2Q(mu-R)`. When `mu>0`, the compact annulus

\[
\frac\mu4\le Q\le3\mu
\]

has no equilibrium and strict inward signs:

\[
\dot Q\ge\frac{\mu^2}{4}>0\quad\text{on }Q=\mu/4,
\qquad
\dot Q\le-6\mu^2<0\quad\text{on }Q=3\mu.
\]

Local existence/uniqueness, compact forward invariance, and Poincaré–Bendixson give a periodic orbit. The exact Dulac divergence `div(F/Q)=-2R/Q<0` on the punctured plane forbids two cycles by applying the planar divergence theorem to the annular region between them. The logarithmic Floquet exponent is `-2*integral R dt<0`, proving attraction. No uniqueness conclusion is inferred from trapping alone.

For nonzero anisotropy, `R'=2R(mu-R)-4*eps*x*y`; its angular variation excludes any invariant positive circle. The complete homogeneous linear symmetry search has a one-dimensional rotational space on `eps=0` and zero dimension on `eps!=0`, verified by stratum rank minors and regular bases.

## 4. Conserved logarithmic levels versus logistic damping

For `a,b,c,d>0`, the derived potential is

\[
H(u,v)=cu-d\log u+bv-a\log v,
\quad D^2H=\operatorname{diag}(d/u^2,a/v^2)>0.
\]

It has a unique minimum at `(d/c,a/b)` and tends to infinity as either positive coordinate tends to zero or infinity. Therefore each nonminimum level is a compact smooth strictly convex closed curve. Under the conservative field, `H'=0`; the field has no zero on a regular level, so that entire level is one periodic orbit.

The logistic control is

\[
\dot u=u\left(a+\frac{kd}{c}-bv-ku\right),\quad
\dot v=v(cu-d),\quad k\ge0.
\]

The same potential gives

\[
H'=-ck(u-d/c)^2.
\]

For `k>0`, compact potential sublevels remain in the positive quadrant. The only invariant subset of `H'=0` is the coexistence equilibrium, because the first derivative there vanishes only at `v=a/b`. The LaSalle implication gives global convergence. Independently, `div(F/(uv))=-k/v<0` excludes nonconstant periodic orbits. At `k=0`, the conservative periodic-level conclusion returns. The exact linear focus/node transition is also derived from the Jacobian discriminant.

## 5. Full duality and contact, including boundaries

For `p>1`, the requested power is interpreted on `x>=0`. With `q=p/(p-1)`, its full conjugate is zero for `y<=0` and `y^q/q` for `y>0`. The objective derivative has one sign change at `x=y^(1/(p-1))` when `y>0`; it is strictly negative on `x>0` when `y<=0`. This proves the supremum, attainment, and exhaustive contact relation. It does not require differentiability of second order at the zero boundary.

Young's inequality follows from supporting-line containment. Equality on `x,y>=0` is exactly `y=x^(p-1)`. On the full dual line, `x=0,y<=0` is an additional boundary contact set.

For `f=|x|`, the conjugate is zero on `[-1,1]` and infinity outside. Equality is the two affine rays with slopes `-1` and `1`, together with every slope in `[-1,1]` at the vertex. The flat-bottom control `max(0,x-1,-x-1)` adds an interval of zero-slope contacts; its conjugate is `|y|` on `[-1,1]`. Every contact interval and unbounded ray is independently checked. These are the nonsmooth counterparts of the smooth envelope equation.

## 6. Envelopes and four ordinary ellipse cusps

For a regular curve `r`, write `v=r'`, `a=r''`, `w=v·v`, `d=det(v,a)`, with `d!=0`. The normal family is

\[
\Phi(Z,t)=(Z-r(t))\cdot v(t)=0.
\]

The linear equations `Phi=Phi_t=0` have determinant `d`. Cramer's rule gives

\[
E=r+(w/d)Jv,\qquad \kappa=|d|/w^{3/2}.
\]

The checker verifies the normal incidence, all derivatives, and the nonzero determinant premise. `Phi_tt=0` identifies a possible singular envelope parameter; ordinary cusps additionally require the verified second/third-jet determinant.

For `a>b>0`, `delta=a²-b²`,

\[
E(t)=\left(\frac{\delta}{a}\cos^3t,-\frac{\delta}{b}\sin^3t\right).
\]

The critical ideal on `c²+s²=1` has exactly `(c,s)=(±1,0),(0,±1)`. At each point,

\[
\det(E'',E''')=\frac{18\delta^2}{ab}>0.
\]

The four cusp images are distinct. Curvature has two strict maxima `a/b²` and two strict minima `b/a²`. For the circle, the envelope is identically the center. Every parameter is stationary, but there are no ordinary cusps. The finite code establishes this ellipse/circle four-vertex result; it does not assert a new automated proof of the four-vertex theorem for all closed convex curves.

## 7. Complete fibers and continuum information bounds

The combined pairwise marginal map has rank seven and kernel

\[
\operatorname{span}(1,-1,-1,1,-1,1,1,-1).
\]

Intersecting its affine fiber with the eight half-spaces `p_i>=0` gives its complete feasible interval. No pairwise projection can distinguish two parameter values in this fiber, because their difference is in that exact kernel.

The uniform control is `p_xyz=(1+t*(-1)^(x+y+z))/8`, `-1<=t<=1`. Let `s=(1+t)/2`. Then

\[
H(X,Y,Z)=2+h_2(s),\qquad I(X;Y;Z)=h_2(s)-1.
\]

Consequently the exact ranges are `[2,3]` and `[-1,0]`. The path from one parity law through independence to the other parity law has interaction information `-1,0,-1`; it is not monotone from XOR to XNOR. The sign assigned to each endpoint depends only on the explicitly stated binary parity convention.

The biased family is `p=q+t*v`, with the product Bernoulli law `q` and the same parity direction `v`. All pairwise marginals remain independent and fixed as `t` varies. The three division-free Markov ideals are exactly `(t)`; their root's membership in the requested parameter interval is separately checked. A four-parameter box varies three singleton marginals and the hidden fiber coordinate independently.

With the checked positive product reference, `I=-D_KL,2(p||q)`. If `s` is any separately affine parameter, the checked derivative numerators give

\[
H_{ss}=-\frac1{\log2}\sum_i\frac{p_{i,s}^2}{p_i},\qquad
I_{ss}=-\frac1{\log2}\sum_i\frac{(p_{i,s}q_i-p_iq_{i,s})^2}{p_iq_i^2}.
\]

Both functions are separately concave. Applying one-dimensional concavity successively proves a box minimum occurs at a vertex. The complete vertex list and every rational logarithmic bound are checked. Continuity of `-p log p` at zero extends the inequalities to feasible boundary faces. An exact stationarity factorization proves strict fiber monotonicity toward independence, including subintervals whose maximum occurs at an endpoint.

The four-parameter control proves the outward bounds

\[
2.651153361331\le H\le2.889246428510,\qquad
-0.049371191637\le I\le0.
\]

Every displayed decimal here is a terminating rational bound, not a rounded estimate. The certificates store the exact rational endpoints and their proof data.

## 8. Law absorption and plotting boundaries

The exact support interface absorbs Fenchel nonnegativity and contact after its source binding has been certified. Linear marginal projection absorbs invisibility of the parity direction; it does not by itself prove an entropy inequality. A level-set interface absorbs constancy of its chosen function; it does not establish that an arbitrary timed ODE follows the level. The full A/L/E/U ledger is in `VOCABULARY.md` §4 and the geometry chapter.

Every SVG polyline, numerical trajectory, and displayed decimal evaluation is a diagnostic sampling. Exact sets, formulas, parameter scopes, and certificate results are inspectable alongside it. SHA-256 binds the scene data and the HTML; it is an integrity check, not a substitute for the mathematical checker.

## 9. References for analytic theorem schemas

The supplied chapters give the applicable proofs and hypotheses; these primary teaching references supply the standard ambient results:

- Yanghong Huang, *Applied Dynamical Systems*, §4, Poincaré–Bendixson and trapping regions: <https://personalpages.manchester.ac.uk/staff/yanghong.huang/ads/html/period-exist.html>.
- Stephen Boyd and Lieven Vandenberghe, *Convex Optimization*, §3.3, conjugate functions and Fenchel inequality: <https://www.stanford.edu/~boyd/cvxbook/bv_cvxbook.pdf>.
- James R. Lee, *Joint convexity and relative entropy*, CSE 599I lecture 6: <https://homes.cs.washington.edu/~jrl/teaching/cse599Isp21/notes/lecture6.pdf>.
- The project's pinned Q56 law-absorption review and Q57 synthesis review are copied in `context/`, with their original commit-pinned URLs in `request.md`.

The implementation does not rely on a theorem merely because it has a familiar name. The checker verifies each control's compactness/coercivity, regularity, nonvanishing, sign, and equality premises as detailed in the proof chapters.
