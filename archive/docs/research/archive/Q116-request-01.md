# Q116-request-01 · Lemmatized 3D Algebraic-Surface Proof Synthesis & Higher-Degree Nonlinear Repair

- **Question ID:** `Q116`
- **Dispatch ID:** `Q116-request-01`
- **Pinned repository state:** [`d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

Two recent foundational engines established exact baselines while explicitly exposing two sharp structural ceilings:

1. **Guarded & 3D dimension-lifting visual proofs** ([`guarded_3d_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/guarded_3d_proofs)): synthesizes shallow 3D lifts (`paraboloid_graph`, `power_axis`, 3D radical center) from claims alone, **but** deeper 3D lifts (such as depth-5 `spatial_desargues`) currently require a human-supplied DAG (`--audit`) because flat brute-force term enumeration explodes past depth 3–4, and quadratic-surface tangency/intersection constructors (spheres, cones, Dandelin spheres, simultaneous quadric meets) are outside the catalog.
2. **Nonlinear continuous interactive repair** ([`nonlinear_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/nonlinear_repair)): completely decides single positive-definite quadratic bodies/bands/levels ($d \ge 2$) and quadratic-in-$y$ curves, **but** reports `INCONCLUSIVE` on higher-degree algebraic curves/surfaces (cubics, quartics), multi-constraint intersections, non-simply-connected multi-hole regions (annuli/tori), and rotated/non-diagonal affine/projective curved-wall charts.

**The missing general-theory bridge:** Break both structural ceilings cleanly without losing exact arithmetic or honest undecidability boundaries: **(I) compositional / subgoal-lemmatized 3D algebraic-surface proof synthesis** (automatically synthesizing depth-5+ 3D lifts and sphere/cone tangency proofs from claims alone!) and **(II) higher-degree, multi-constraint, and higher-topology nonlinear continuous repair** (with exact Betti-number / cup-product / singular-stratification obstructions and ordered-$\mathbb{Q}(\alpha)$ / multi-constraint repair!).

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory addressing both structural ceilings with exact symbolic/rational/real-algebraic arithmetic.

### Part A — Exact Compositional Lifting & Higher-Degree Nonlinear Repair Theorems

1. **Compositional / Subgoal-Lemmatized 3D Proof Synthesis & Quadratic-Surface Lifting:**
   - Formalize **premise-driven intermediate lemma / subgoal decomposition** for multi-step 3D proof DAGs (e.g., equivalence-class / symmetry-quotiented DAG search + premise-only structural subgoal witnesses such as collinearity/coplanarity/tangency/perspectivity invariants), proving exact **soundness, non-leakage, and exponential search-space reduction** compared to flat raw-term enumeration so depth-5+ 3D lifts (including **claim-only synthesis of 3D Desargues's theorem** without a hand-supplied `--audit` DAG!) become tractable.
   - Extend the 3D lifting constructor algebra with exact **quadratic-surface & tangency primitives** (`sphere`, `cone`, `plane_sphere_circle`, `tangent_plane`, `sphere_sphere_circle`, `line_quadric`), and prove a clean **Dandelin / quadric-tangency ambient free-theorem separation** (synthesizing a classical 3D sphere-cone / focus-directrix or focal-distance visual proof from premises alone where planar-only linear/circle constructors fail or force higher algebraic depth).

2. **Higher-Topology & Multi-Constraint Nonlinear Continuous Repair:**
   - Extend topological retraction obstructions and minimal jump-locus synthesis beyond a single quadratic sphere/disk $S^{d-1} \subset D^d$ to:
     - **(a) Multi-hole / higher-genus / product-topology manifolds** (e.g., planar annulus / two-hole domain / rational torus $S^1 \times S^1 \subset \mathbb{R}^3$ or $\mathbb{R}^4$, certifying multi-component or higher-codimension minimal singular jump loci $\Sigma$ via exact Betti-number / cohomology / cup-product split-inclusion obstructions);
     - **(b) Multi-constraint semialgebraic intersections** (e.g., intersection of two quadratics or a quadratic body clipped by linear/curved half-spaces—a *lune*, *lens*, or *curved polytope*—synthesizing exact piecewise-algebraic retractions with certified corner/seam continuity and rational reach margins);
     - **(c) Higher-degree (degree 3–4) rational-parameterizable & singular algebraic curves** (e.g., nodal cubic, cuspidal cubic, rational quartic) separating smooth fold singularities from algebraic cusp/node singularities in view-commutation and sheet-enrichment repair!

3. **General Rotated / Non-Diagonal 2D Curved-Wall Chart Preconditioning:**
   - Extend exact 2D curved-wall chart preconditioning beyond centered positive diagonal scales ($z_i = a_i(x_i - c_i)$) to **exact rational rotated / shear-aligned affine preconditioners** $z = A(x - c)$ (e.g., exact rational congruence / Cholesky-like alignment of an oblique rotated ellipse $a x^2 + 2 b x y + c y^2 \le 1$ with $b \neq 0$), proving a strict separation witness where *every* axis-aligned diagonal chart collides with the display grid while an exact rational non-diagonal affine preconditioner eliminates all collisions inside the same viewport!

### Part B — Executable Compositional 3D Proof & Higher-Degree Repair Engine + Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational / polynomial / resultant / ordered-$\mathbb{Q}(\alpha)$ arithmetic (zero floats, zero domain-name branching):

1. **Input:** Either (a) a claim-only 3D algebraic-surface / deep-lifting proof synthesis request (no supplied DAG!), or (b) a multi-constraint / oblique-rotated / higher-degree / multi-topology nonlinear continuous repair specification.
2. **Output:**
   - For proof synthesis: a **claim-only synthesized** 3D proof DAG (including subgoal/lemma trace, depth $\ge 5$ Desargues and sphere/cone tangency proofs), exact minimal ambient-axiom supports, or exact obstruction / honest `INCONCLUSIVE`;
   - For nonlinear repair: exact topological/singularity obstructions, certified multi-constraint / multi-hole / higher-degree repairs with exact rational margins, exact non-diagonal rational affine chart preconditioners beating all axis-aligned diagonal charts, and exact non-scalarized Pareto frontiers (with honest `INCONCLUSIVE` beyond decided classes).
3. **Independent checker:** Independently verifies every synthesized 3D DAG step, non-leakage, algebraic identity, topological/cohomology obstruction, multi-constraint seam continuity, non-diagonal chart collision-freedom & margin, and Pareto dominance from scratch without importing solver logic.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **six compact, contrasting probes** (none hard-coded by name):

1. **Claim-only deep 3D Desargues synthesis:** Synthesizes the depth-5+ 3D Desargues lift purely from the claim specification (no `--audit` DAG supplied!) and independently verifies it.
2. **3D sphere-cone / Dandelin tangency lift:** Synthesizes and verifies a premise-driven 3D sphere/cone tangency visual proof (proving a planar conic focal/directrix relation as a 3D ambient free theorem).
3. **Multi-constraint curved intersection repair (lune / clipped ellipse):** Synthesizes a certified continuous/piecewise-algebraic retraction onto a curved-plus-linear or two-quadratic intersection with exact seam agreement and rational reach bounds.
4. **Higher-degree curve fold vs. cusp/node view enrichment:** Contrasts a smooth fold against a singular cubic (nodal or cuspidal) under coordinate projection, certifying exact branch/sheet enrichment and singular-point obstruction.
5. **Oblique rotated ellipse non-diagonal chart separation:** An oblique ellipse ($b \neq 0$) where *every* axis-aligned diagonal chart fails grid separation (certified diagonal obstruction), while an exact rational non-diagonal affine preconditioner succeeds with positive exact margin.
6. **Multi-hole / torus topological obstruction & honest `INCONCLUSIVE` control:** A higher-topology manifold (e.g., torus or multi-hole region) emitting an exact homology/Betti obstruction and minimal cut stratification, plus an honest `INCONCLUSIVE` control on an intractable high-degree system and coordinate-renaming invariance checks.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact symbolic/rational proofs, clean code, and thorough unit/property tests.
- **No domain branching:** The engine must operate strictly on symbolic algebraic/geometric specs—never on named theorems or shapes.
- **Honest scope boundaries:** State explicitly which subgoal-lemmatized 3D synthesis classes, higher-degree curve/surface classes, and non-diagonal chart families are decided completely vs. where undecidability or symbolic complexity forces honest `INCONCLUSIVE`.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 6+ contrasting probes passing with exact arithmetic and zero floats.
