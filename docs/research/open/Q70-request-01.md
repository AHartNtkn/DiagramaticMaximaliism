# Q70-request-01 · Beyond Sum-of-Squares: Newton-Polytope, Circuit-Polynomial (SONC), and Tropical Visual Proof Discovery

**Question ID:** `Q70`  
**Dispatch ID:** `Q70-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Visual proofs guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 spatial-quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md)

---

## 1. Problem and Motivation

Our closed `Q62` auxiliary-construction discovery engine proved 34 algebraic, combinatorial, and incidence claims automatically, and then hit an exact, mathematically famous wall on its blind post-freeze holdout—the **Motzkin sextic**:
$$M(x,y) = x^4 y^2 + x^2 y^4 + 1 - 3 x^2 y^2 \ge 0 \qquad \forall x, y \in \mathbb{R}.$$
Because $M(x,y)$ is globally nonnegative yet **not a sum of squares** of real polynomials (Hilbert's 17th problem), every polynomial-SOS / Pythagorean-completion search rule fails on it.

Yet $M(x,y) \ge 0$ has an *immediate, breathtaking geometric proof* in exponent space: plot the **Newton polytope** $\operatorname{Newt}(M) = \operatorname{conv}\{(4,2), (2,4), (0,0)\} \subset \mathbb{R}^2$. The sole negative exponent $(2,2)$ lies strictly in the interior as the **exact barycenter** $\frac{1}{3}(4,2) + \frac{1}{3}(2,4) + \frac{1}{3}(0,0)$, whose weighted AM–GM circuit number $\Theta = \prod (c_\alpha / \lambda_\alpha)^{\lambda_\alpha} = 3$ matches the negative coefficient $3$ exactly! That single 2D convex containment figure **absorbs weighted AM–GM into barycentric geometry**, makes the equality locus $x^4 y^2 = x^2 y^4 = 1$ visually transparent, and extends directly to **Sums of Nonnegative Circuit polynomials (SONC)**, **AGE / geometric programming**, and **tropical / log-convex duality**—completely independent of sum-of-squares!

**Core question:** Formalize, prove soundness and law-absorption (`Q56`) + parallel-spatial (`Q58`) properties for, and build an executable discovery engine + isolated checker for **Newton-polytope / circuit-polynomial (SONC) and rational-SOS visual proofs** that automatically discover non-SOS geometric certificates directly from raw polynomial inequalities, separate SOS-provable vs. SONC-provable vs. genuinely negative claims, and pass a fresh blind post-freeze non-SOS holdout.

---

## 2. Formal Requirements & Contrasting Benchmark Controls

1. **Exact Newton-Polytope / Circuit-Decomposition Discovery Engine:**
   - Given a raw multivariate rational polynomial inequality $f(x_1,\dots,x_n) \ge 0$ (on $\mathbb{R}^n$ or $\mathbb{R}_{\ge 0}^n$, with zero theorem-name tags):
     - Construct $\operatorname{Newt}(f) \subset \mathbb{R}^n$, classify even lattice vertices vs. interior/non-even negative terms, compute exact rational **simplicial circuit triangulations** (expressing each negative exponent $\beta$ as a strict convex combination $\beta = \sum_{j} \lambda_j \alpha_j$ of even vertices with positive rational weights $\sum \lambda_j = 1$), and derive exact **circuit-number certificates** $\Theta_f \ge |c_\beta|$ (using exact rational power-inequality verification $c_\beta^D \le \prod (c_{\alpha_j}/\lambda_j)^{D \lambda_j}$ with zero floating-point rounding!).
     - Where pure single-circuit or multi-circuit SONC fails, support an explicit disclosed **rational-SOS / Artin denominator** or **nonnegative counterexample** branch—clearly distinguishing `proved_sonc`, `proved_sos`, `proved_rational_sos`, `counterexample`, and honest `unknown`.

2. **Law-Absorption (`Q56`) & Parallel Spatial Quality (`Q58`) Analysis:**
   - Certify exactly which mathematical laws are ambiently absorbed by the Newton-polytope simplex & barycentric weights (convex containment of negative exponents, nonnegativity of barycentric weights, even-parity vertex requirement) vs. externally checked (exact circuit-number product bound, sign-pattern equality locus).
   - Compare Newton-polytope circuit views vs. polynomial-coefficient tables under `Q58` parallel containment/convexity primitives.

3. **Mandatory Controls:**
   - **Control 1 (Non-SOS classics — proved by SONC):** Motzkin sextic $x^4 y^2 + x^2 y^4 + 1 - 3x^2 y^2$, Choi–Lam quaternary quartic $x^2 y^2 + y^2 z^2 + z^2 x^2 + 1 - 4xyz$, and a multi-circuit non-SOS polynomial requiring a nontrivial triangulation into $\ge 2$ circuits with shared vertex-coefficient splitting.
   - **Control 2 (Sharp perturbations & false controls):** Perturbing Motzkin's coefficient from $3 \to 3 + \varepsilon$ (e.g., $31/10$) must immediately yield an exact rational counterexample point $(x,y)$ with $f(x,y) < 0$; perturbing $3 \to 2$ must yield a strict-positivity SONC certificate with empty real zero locus.
   - **Control 3 (SOS vs. SONC separation):** Exhibit both (a) a polynomial proved by SONC that is *provably not* a polynomial SOS (with an explicit Gram-matrix / PSD infeasibility certificate for Motzkin!), and (b) a polynomial proved by SOS that is *not* SONC (e.g., $(x^2 - y^2)^2$ or a negative-coefficient square whose negative monomial violates the circuit sign/vertex condition), demonstrating exact incomparability of the two geometric proof cones.
   - **Control 4 (Blind post-freeze holdout):** Freeze all source code, triangulators, circuit/SOS provers, and isolated checker under a SHA-256 manifest *before* selecting and encoding a fresh unseen multivariate polynomial inequality (e.g., an unseen non-SOS circuit polynomial, a 3-variable Schur-type / Robinson-type form, or a perturbed geometric-programming inequality). Run unchanged and record the result honestly.

---

## 3. Deliverables and Completion Conditions

1. `Q70-resolution.md`, `PROOFS.md` (exact proofs of integer-exponent circuit-number soundness, multi-circuit coefficient-splitting soundness, exact equality-locus characterization, and Motzkin non-SOS PSD obstruction), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable exact-rational synthesizer + isolated standalone checker (`python3 -I checker.py`, zero sibling imports, pure Python stdlib for checking exact rational circuit & counterexample certificates).
3. Full unit test suite, forged-circuit / bad-barycenter / wrong-exponent rejection tests, rule ablations, and a **self-contained offline interactive HTML/SVG Newton-polytope explorer** visualizing the exponent simplex, barycentric weights, coefficient-splitting sliders, and equality/counterexample loci (with Node.js state-agreement checks).
4. **Completion condition:** Closed once all mathematical proofs, SONC-vs-SOS separation certificates, unit + Node tests, forgery rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze holdout are independently reproduced.
