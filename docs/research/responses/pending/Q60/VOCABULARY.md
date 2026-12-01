# Q60 symbolic, geometric, and proof vocabulary

This document discloses the complete mechanism. The implementation is a finite equation-driven certifier. It does not claim to decide every nonlinear ODE, convex conjugate, singularity problem, or entropy extremum. A failed premise or exhausted finite search yields an explicit uncertified diagnostic. The supplied development controls lie in the acceptance scopes below.

## 1. Shared algebra and exact intervals

`kernel.py` is used by every mathematical rule module. The four ablatable primitives are:

| Primitive | Mathematical contract | Required uses |
|---|---|---|
| `differentiate` | Exact derivative of the declared arithmetic/analytic expression | Lie derivatives, symmetry equations, curvature and envelope jets, convex stationarity, marginal invariance and separate-affinity witnesses |
| `eliminate` | Lexicographic Gröbner basis over QQ, retaining every free parameter as a polynomial variable | Real-equilibrium ideal membership or saturation, symmetry equality strata, complete curve stationary ideals, all conditional-independence ideals |
| `nullspace` | Exact basis over QQ for numeric matrices; over QQ(parameters) for symbolic matrices | Quadratic/integral/symmetry candidate discovery; rank-seven binary marginal projection |
| `interval` | Outward rational arithmetic, 48-term reduced logarithm series, exact or 80-bit root brackets, final outward 80-bit dyadic rounding | Positive quadratic and frequency bounds, logarithmic potential barriers, Fenchel gaps, curvature values, entropy and interaction-information enclosures |

Symbolic nullspace records explicitly declare `generic_only`. They do **not** assert constant rank after parameter specialization. Complete symmetry claims additionally require a nonzero rank minor on every stated stratum and a canonical basis with nonvanishing denominators there. Quadratic and logarithmic searches verify the selected function and its differential identity independently of generic search completeness. The probability projection matrix has rational numeric entries.

`identity` is an additional replayed exact-equality witness. Normalization, polynomial coefficient extraction, arithmetic substitution, sorting, and JSON serialization are basic operations, not independently ablated inference rules. Algebraic discovery uses SymPy 1.14.0; the checker independently reconstructs each equation and mathematical premise. Its external algebra library remains in the trusted computing base.

The exact logarithm evaluator writes a positive rational as `2^k m`, `1 <= m < 2`, and uses

\[
\log m=2\sum_{j=0}^{N-1}\frac{z^{2j+1}}{2j+1}+E_N,
\quad z=\frac{m-1}{m+1},
\quad 0\le E_N\le\frac{2z^{2N+1}}{(2N+1)(1-z^2)}.
\]

All quantities in these bounds are rational. The independent `audit_intervals.py` uses 72 terms and 104-bit root brackets, recognizing exact rational roots before refinement. No mpmath values, IEEE floating-point results, or sampled signs enter certificates.

## 2. Raw-expression domains

The arithmetic parser is an AST interpreter, not `eval` or unrestricted `sympify`. Its complete grammar is stated in `SCHEMA.md`. The generator and public checker inspect raw divisions, powers, logarithms, and square roots **before** cancellation. A denominator must be proved nonzero on the stated domain. A real noninteger power requires a positive base, or a nonnegative base with a positive exponent. A logarithm requires a positive argument; a square root requires a nonnegative argument.

For example, the raw formula `x/x` on the whole real line is rejected. Multiplying and dividing a planar vector-field coordinate by `x-1` does not preserve its full-plane domain and is rejected even when the simplified polynomial is unchanged. Domain proofs use exact declared assumptions, explicit domain inequalities, and rational interval bounds. Unsupported definedness is a reason for noncertification.

## 3. Finite mathematical inference rules

### 3.1 Planar polynomial dynamics

The first structural rule derives a Jacobian with equal diagonal growth, positive opposite-signed angular coefficients, and common positive cubic radial damping:

\[
F(x,y)=(\alpha x-Ay,\,Bx+\alpha y)-\gamma(x^2+y^2)(x,y),\quad A,B,\gamma>0.
\]

The raw input does not supply this factorization, a radial coordinate, or a Lyapunov function. The rule searches `span{x²,xy,y²}` by a coefficient nullspace. It accepts a positive diagonal quadratic `Q` only after interval positivity, the Lie identity, an explicit ideal identity, and Gröbner membership are verified. Equilibrium completeness is over the real domain: a positive sum of squares vanishes only at the origin.

Every homogeneous linear field `S(z)=Mz` is searched through its four unknown coefficients. The equation is `DF S - DS F = 0`. Parameter strata are checked separately. This is complete for homogeneous linear commuting generators, including rotations and linear scalings; it is not a search of every nonlinear Lie generator or a time-rescaling equivalence.

The analytic theorem rules establish global attraction for nonpositive growth, strict trapping annuli for positive growth, existence by Poincaré–Bendixson, uniqueness by annular flux of `F/Q`, and attraction by a negative Floquet integral. An invariant circle is claimed only on the checked isotropy stratum and only at positive growth.

### 3.2 Positive-quadrant affine per-capita dynamics

The second structural rule derives opposite-signed predator–prey cross effects and a possible nonnegative self-damping term. It searches `span{u,v,log u,log v}`. The selected coefficients are checked against the raw equations, the positive equilibrium, and a strict convexity/properness proof.

Positive-equilibrium completeness uses a saturated ideal with equations `u*inv_u-1=0` and `v*inv_v-1=0`, explicit ideal relations, and guarded denominators. Conservation gives periodic positive regular levels. Negative-square dissipation and the largest invariant subset of its zero set give global convergence under positive damping. The level enclosure search tries dyadic endpoints `2^j` and `2^-j`, `1 <= j <= 32`, and returns unsupported if it finds no certified logarithmic barriers.

The equations printed in the request are predator–prey Lotka–Volterra equations. Their two interspecies partial derivatives have opposite signs. The contrasting control supplied here is the requested logistic perturbation, with a parameterization that preserves a positive coexistence equilibrium.

### 3.3 Convex conjugacy

The monomial rule recognizes `c*x^p` on `x >= 0`, proves `c>0` and `p>1`, and applies the complete positive-real-power maximization argument. It derives both dual branches, the optimizer, the support family, the envelope stationarity equation, and the full contact relation. This is an analytic calculus rule, not a claim that arbitrary real powers are polynomial equations.

The polyhedral rule accepts a finite maximum of rational affine functions on the whole line, including absolute values of affine functions. It derives the active intervals by exact crossings. The checker uses a different certificate test: domination of every raw affine function on each finite interval and unbounded ray, adjacency, continuity, and increasing slopes. The conjugate follows from the vertices and limiting slopes. Endpoint support rays and subdifferentials are included; smooth stationarity alone is insufficient.

### 3.4 Regular plane curves and normal envelopes

Velocity, acceleration, the normal-line equation, three partial parameter derivatives, the envelope, curvature, and jets are derived from the coordinate functions. The generator uses the normal-offset formula; the checker solves the two linear envelope equations by Cramer's rule. Nonzero signed curvature and all required denominators are certified on the entire declared parameter domain.

For trigonometric coordinates, integer-harmonic expansion followed by `c=cos t`, `s=sin t`, `c²+s²=1` gives a complete parameter-circle algebraization. For rational coordinates, the ordinary parameter is retained. Critical numerators are reduced only after their parameter factors are proved nonzero. Gröbner elimination and **complete** radical enumeration with `strict=True` determine the stationary parameters. Unresolved parameter strata, nonisolated stationary loci outside the constant-envelope rule, incomplete radical enumeration, undecided root reality, or undecided interval membership are rejected.

Ordinary cusps require `E'=0` and `det(E'',E''') != 0`, not merely a stationary equation. Distinct stationary parameters and distinct cusp images are counted separately. The constant-envelope rule establishes a single image point and zero ordinary cusps. Curvature-extremum signs are checked independently.

### 3.5 Binary marginal fibers and entropy

The input supplies eight rational, separately affine atom probabilities on a rational parameter box. The rule constructs the three pairwise projection maps from binary-state incidence. Their combined rank is seven; the one-dimensional nullspace determines the parity direction. A candidate fiber parameter must have a nonzero constant velocity in that nullspace. The exact feasibility interval follows from all eight nonnegativity inequalities.

All three conditional-independence ideals are derived from the division-free equations `p_xyz*p_z-p_xz*p_yz=0`. The accepted finite scope requires a common rational linear root and a strictly positive independent reference distribution over the parameter box. Algebraic-root feasibility is checked separately.

The stationarity product identity proves the unique entropy maximum along each fiber. Separate affinity, positivity, and the checked second-derivative numerators prove separate concavity of both entropy and negative relative entropy. Consequently the minimum over a parameter box is attained at a vertex; every vertex is evaluated with rational logarithmic enclosures. Singleton binary-entropy maxima provide a global entropy upper bound with an attainment witness when available. This proves bounds over a continuum rather than a sample grid.

## 4. Geometric interfaces and law absorption

The taxonomy follows the pinned Q56 presentation-relative interface: **A** ambiently absorbed, **L** locally enforced, **E** externally verified, **U** unsupported. No local rewrite tier is needed by these controls.

| Native geometric interface | A: laws following from every legal configuration | E: source-binding obligations | U: claims not supplied |
|---|---|---|---|
| Convex epigraph as the intersection of all certified supporting half-planes; point-on-support contact | Fenchel gap nonnegativity, support containment, contact/equality, recovery by the support supremum | The supplied function has the proved conjugate; full slope domain and boundary contacts; raw-domain validity | Inequalities for nonconvex raw functions without another proof rule |
| Nonnegative atom masses and linear marginal projections | Mass nonnegativity, normalization and linear marginalization; all masses move in the proved affine fiber | That the coordinate formulas satisfy the exact fixed marginals and positivity domain; entropy/KL evaluation | Reading signed interaction information as nonnegative Venn area |
| Exact level-set interface | A point constrained to a selected level has that level value | The Lie derivative vanishes for the specified vector field; global periodicity; time parameterization | Conservation for a damped flow |
| Normal-line incidence and its exact envelope | Incidence with the selected normal, provided the checked equations are used as the native relation | Curvature formula, envelope elimination, critical-set completeness and ordinary-cusp jets | Unchecked caustics or singular curvature strata |
| Trapping-annulus interface | Membership between the two level boundaries | Inward vector-field signs, no equilibria, Poincaré–Bendixson premises, uniqueness and attraction | Uniqueness from trapping alone |

The gallery is a sampled display of these exact interfaces. A finite family of drawn support lines does not itself prove universal convexity; an RK4 trace does not certify a periodic orbit; a rounded plot coordinate does not verify an exact identity. The `absorptions` witness of each convex certificate is accepted only after the checker verifies the conjugate, support, supremum, and contact premises. The offline HTML never invents a certificate badge from a plot.

## 5. Ablations, mutations, and prospective transfer

`experiments.py` runs the actual generator with each primitive disabled. An operation raises `Unsupported` at its genuine use site, so no trace-only or label-only dependency creates the result. Differentiation, elimination, and interval evaluation each affect all three worlds; nullspace affects planar dynamics and probability. Exact counts and outcomes are in `reports/experiments.json` after reproduction.

The same script deletes each required top-level witness field, changes one selected mathematical scalar in each eligible top-level witness field, corrupts one record of each primitive type per control, and changes labels and coordinates. Every listed mutation is reconstructed as a complete certificate and passed to the public verifier by a standard-library-only harness under `python3 -I` in a clean directory with no generator files. Separate CLI replays copy only the checker plus JSON files and verify baseline acceptance and a changed rule tag. The checker is standalone; its fragments are build inputs, not runtime imports. This is a finite mutation suite, not exhaustive testing of arbitrary corruptions.

`freeze.py` hashes every executable source, test, mathematical rule, development specification, and proof/schema contract before any holdout input exists. The post-freeze selector receives the input grammar and the frozen digest, then writes one excluded-family input. No source may be changed after that selection. The original manifest and selection record are retained, whether the unchanged engine succeeds or reports a boundary.
