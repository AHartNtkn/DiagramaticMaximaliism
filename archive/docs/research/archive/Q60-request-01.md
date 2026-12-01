# Q60-request-01 · Nonlinear Continuous Equation-to-Geometry Certification, Symmetries, and Bifurcations

**Question ID:** `Q60`  
**Dispatch ID:** `Q60-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Q57 continuous synthesis review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q57.md) · [Q57 companion bundle](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/responses/incorporated/bundle-edf88b6/README.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Visual proofs guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md) · [Twelve test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md)

---

## 1. Problem and Motivation

Our closed `Q57` prototype derived certified continuous geometric views and visual proofs directly from equations across quadratic/weighted inequalities, 3-variable binary probability simplices, and conservative/damped 1-DOF quartic mechanics—and then **honestly failed** on its blind post-freeze 4th system, the supercritical Hopf normal form:
$$\dot{x} = \mu x - y - x(x^2+y^2), \qquad \dot{y} = x + \mu y - y(x^2+y^2).$$
The exact wall was twofold: (1) its equilibrium-completeness certifier required a globally nondegenerate linear elimination equation, whereas uniqueness of $(0,0)$ requires a nonlinear polynomial-ideal / sum-of-squares witness $x\dot{y} - y\dot{x} = x^2 + y^2$, and (2) it had no mechanism to discover continuous rotational symmetries / radial coordinates ($R = x^2+y^2$), non-Hamiltonian periodic orbits, or tangent-envelope singularities.

**Core question:** Build a unified symbolic + exact-interval derivation engine and isolated checker that crosses this nonlinear continuous wall across **three contrasting nonlinear continuous worlds** plus a **fresh blind post-freeze 4th nonlinear continuous system**.

---

## 2. Shared Mechanism and Three Contrasting Worlds

A single shared symbolic/geometric kernel (disclosed completely in `VOCABULARY.md` with ablation tests proving shared operations are actually used across all worlds, and zero world-name branching) must take pure symbolic specifications (variables, domain inequalities, algebraic/differential/convex equations, and visual-proof or bifurcation queries) and derive certified views + machine-checkable scope certificates across:

1. **World 1 — Nonlinear planar ODEs, continuous symmetries, and limit-cycle bifurcations:**
   - **Controls:** (a) Supercritical Hopf normal form ($\dot{x} = \mu x - y - x(x^2+y^2)$, $\dot{y} = x + \mu y - y(x^2+y^2)$) across $\mu < 0, \mu = 0, \mu > 0$; (b) a symmetry-broken perturbation (e.g., adding $\varepsilon x^3$ or elliptical anisotropy) testing exact breakdown of circularity while certifying a trapping annulus (Poincaré–Bendixson); and (c) conservative vs. competitive Lotka–Volterra ($\dot{u} = u(a - bv)$, $\dot{v} = v(cu - d)$ on $u,v > 0$) deriving its exact first integral $H(u,v) = cu - d\ln u + bv - a\ln v$ and closed periodic orbits vs. a damped/logistic perturbation.
   - **Required certified derivations:** nonlinear equilibrium completeness (via Gröbner / polynomial-ideal / sum-of-squares Nullstellensatz or exact CAD witnesses—no linear-elimination crutch), automated discovery of rotational/scaling symmetries or Lyapunov/radial functions ($\dot{R} = 2R(\mu - R)$), exact bifurcation-value classification, and certified invariant annuli / limit-cycle enclosures.

2. **World 2 — Convex duality, supporting-line envelopes, and plane-curve caustics/evolutes:**
   - **Controls:** (a) Strict convex functions $f(x) = x^p / p$ ($p > 1$) vs. non-strict/piecewise convex functions—automatically deriving the Legendre–Fenchel dual $f^*(y) = \sup_x (xy - f(x))$, the supporting-line envelope view, and a certified visual proof of Young's inequality $xy \le f(x) + f^*(y)$ with exact equality locus $y = f'(x)$; and (b) parameterized smooth plane curves (ellipse $(a\cos t, b\sin t)$ with $a > b > 0$ vs. circle $a = b$)—automatically deriving curvature $\kappa(t)$, the evolute (caustic envelope of normal lines), and certifying the exact four cusps of the astroid evolute corresponding to the four curvature extrema (four-vertex phenomenon), vs. degeneracy to a single point when $a = b$.
   - **Required certified derivations:** exact symbolic envelope elimination ($\Phi(x,y,t) = 0, \partial_t \Phi = 0$), cusp/singularity detection ($\partial_{tt}\Phi = 0$ or $\kappa'(t) = 0$), and law-absorption accounting showing which inequalities/dualities are absorbed by convexity and tangent containment.

3. **World 3 — Parameterized continuous 3-variable probability / information-geometry fibers:**
   - **Controls:** Multi-parameter families inside $\Delta_7$ beyond a single 2D slice, including the exact **fixed-pairwise-marginal fiber** (varying $I(X;Y;Z)$ continuously from XOR through Independence to XNOR while holding all three pairwise marginals uniform and independent) and a non-symmetric biased-marginal deformation.
   - **Required certified derivations:** exact symbolic verification that all pairwise marginals remain constant along the fiber while total entropy $H(X,Y,Z)$ and interaction information $I(X;Y;Z)$ achieve certified rational-interval bounds, exact Markov-surface intersections ($p_{xyz}p_z = p_{xz}p_{yz}$), and nonnegative linked views certifying why no pairwise projection distinguishes the fiber.

4. **World 4 — Blind post-freeze nonlinear continuous holdout:**
   - Freeze all source code, symbolic rules, renderer, and checker under a SHA-256 manifest *before* selecting and encoding a **4th nonlinear continuous system** from an excluded family (e.g., Van der Pol oscillator, saddle-node / pitchfork / transcritical bifurcation with hysteresis, catenary/parabola caustic envelope, or a continuous 2-simplex KL/f-divergence inequality). Run unchanged and record all derived views, certificates, and any honest failures.

---

## 3. Verification, Ablation, and Anti-Hardcoding Standards

- **Isolated standalone checker (`python3 -I checker.py`):** Zero sibling imports from the generator/renderer; verifies raw symbolic input + unlabelled mathematical certificate (polynomial-ideal/SOS identities, exact interval brackets, envelope equations, bifurcation strata, and law-absorption claims) independently.
- **Cross-world shared-operation ablations:** Identify the shared symbolic primitives (e.g., nonlinear ideal/SOS completeness, critical/envelope elimination, symmetry/Lyapunov invariant search, rational interval bracketing) and demonstrate via automated ablation runs that disabling each shared primitive breaks certification across multiple worlds—and that corrupting any certificate witness (e.g., `+1` perturbation or sign flip) is rejected by the isolated checker.
- **Inspectable offline views:** Produce a single self-contained offline HTML/SVG gallery (zero external URLs) rendering all controls and the holdout, with explicit `Certified` vs. `Uncertified diagnostic` badges tied directly to the isolated checker's output.

---

## 4. Deliverables and Completion Conditions

1. `Q60-resolution.md`, `SCOPE-PROOFS.md`, `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Complete reproducible source package (`synthesize.py`, `checker.py`, test suite, ablation/mutation experiments, rational-interval audit verifier) with explicit `requirements.txt` (e.g., SymPy/mpmath if needed).
3. Offline interactive HTML gallery `Q60-views.html` with SHA-256 view-digest verification.
4. **Completion condition:** Closed once all mathematical proofs, unit/renderer tests, cross-world ablations, mutation rejections, isolated `-I` checker replays, freeze-manifest verification, and the prospective blind 4th nonlinear system (including honest accounting of any boundary) are independently reproduced.
