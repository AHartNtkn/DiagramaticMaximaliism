# Q107-request-01 · Guarded Multi-DAG & Ambient Dimension-Lifting Visual Proof Synthesis

- **Question ID:** `Q107`
- **Dispatch ID:** `Q107-request-01`
- **Pinned repository state:** [`b70a763`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b70a763/docs/framework.md)), premise-driven visual proof synthesis has advanced through three stages:

1. **Policy-relative free-theorem auditing** ([`free_visual_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/free_visual_proofs)): separated genuine premise-driven proofs from post-hoc answer-leaking plots and introduced exact $2^m$ minimal ambient-axiom support antichains.
2. **Curved-stratum symbolic closure** ([`symbolic_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/symbolic_auditor)): lifted universal visual-proof checking to curved walls and irrational-root semialgebraic strata.
3. **Multi-step & nonlinear planar DAG synthesis** ([`multistep_visual_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/multistep_visual_proofs)): synthesized globally total multi-step planar proof DAGs across 16 affine, projective, metric, and conic/circle constructors, proving strict depth ($k=2,3$ vs. $1$) and constructor-family ($\mathcal{A} \subsetneq \mathcal{I} \subsetneq \mathcal{E} \subsetneq \mathcal{Q}$) separations plus cubic Galois obstructions.

**The missing general-theory bridge:** Two of the most powerful mechanisms in genuine visual proof remain completely outside globally total planar DAG synthesis:

1. **Guarded multi-DAG (piecewise / case-split) visual proofs:** Many universal geometric and algebraic claims have **no globally total single-DAG construction** because intermediate steps branch across degenerate or qualitative strata (e.g., parallel vs. intersecting lines, coincident vs. distinct points, interior vs. exterior tangency, acute vs. obtuse configurations, zero vs. nonzero discriminants). Real visual proofs partition the legal premise space by premise-computable guards and supply a total visual DAG on each stratum.
2. **Ambient dimension-lifting proofs ($d \to d+1$):** Classic diagrammatic breakthroughs—such as proving planar Desargues's theorem effortlessly by lifting one triangle into $\mathbb{R}^3$ so 3D incidence alone absorbs the theorem, or proving planar conic/power-diagram/Voronoi identities via 3D cones/Dandelin spheres/paraboloids—work by lifting a $d$-dimensional claim into an ambient $(d+1)$-dimensional space where external axioms or deep planar steps collapse into ambient free theorems.

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **(I) guarded multi-DAG visual-proof covers** and **(II) premise-driven ambient dimension-lifting visual proofs**, with exact non-leakage semantics, minimal ambient-axiom support antichains, and strict separation/obstruction theorems.

### Part A — Exact Proof-Geometry Theorems & Obstructions

1. **Guarded Multi-DAG Proof Algebra & Guard Non-Leakage:**
   - Define a **premise-driven guarded visual-proof cover** $\Pi = \{(G_i, D_i, \tau_i)\}_{i=1}^k$ relative to a declared constructor policy $\mathcal{C}$ and a declared premise-only **guard vocabulary** $\mathcal{G}$ (predicates computable strictly from the premise configuration, independent of the conclusion predicate).
   - Prove the **Guard-Leakage Trivialization Theorem**: if guards are allowed to reference the conclusion predicate (or an oracle encoding the conclusion truth value), the premise-driven proof criterion collapses into trivial post-hoc case splitting; formulate an exact syntactic/semantic **guard non-leakage condition** enforced independently by the checker.
   - Define exact **cover soundness**: (i) exhaustive coverage of every legal premise instance (including degenerate boundary strata) by $\bigcup_{i=1}^k G_i$, (ii) totality/well-definedness of each branch DAG $D_i$ on every instance satisfying $G_i$, (iii) exact conclusion warrant on every $(G_i, D_i)$, and (iv) exact handling of overlap strata $G_i \cap G_j$ (either disjoint guards or overlap compatibility).
   - Prove a **strict single-DAG vs. guarded multi-DAG separation theorem**: exhibit an explicit universal claim that is provably *impossible* as any globally total single DAG inside $\mathcal{C}$ (due to an unavoidable degenerate stratum), yet admits a certified $k$-branch ($k \ge 2$) guarded cover over $(\mathcal{C}, \mathcal{G})$—AND prove a **guarded impossibility obstruction** showing a claim with no finite guarded cover inside $(\mathcal{C}, \mathcal{G})$ (e.g., when $\mathcal{G}$ cannot separate the required strata or $\mathcal{C}$ lacks algebraic degree).

2. **Minimal Ambient-Axiom Support Antichains Under Guarded Covers:**
   - Define both **global cover support** and **branch-local minimal ambient-axiom supports** for guarded covers.
   - Prove a sharp **branch-wise axiom reduction theorem** (where every branch $D_i$ requires strictly fewer ambient axioms than any single unbranched proof, or where degenerate branches collapse axioms entirely), and construct a clean family realizing an exact $2^m$ minimal-support antichain under guarded covers.

3. **Ambient Dimension-Lifting Calculus ($2\mathrm{D} \to 3\mathrm{D}$ / $d \to d+1$) & Collapse Theorems:**
   - Formulate a clean, exact **premise-driven dimension-lifting constructor algebra** $\mathcal{C}^{\uparrow}$ over $\mathbb{Q}$ (and explicit quadratic algebraic extensions where needed), including explicit premise-driven lifting maps (e.g., lifting planar points/lines into $\mathbb{R}^3$ via non-coplanar apex/auxiliary planes, paraboloid lifting $(x,y) \mapsto (x,y,x^2+y^2)$, or cone/sphere lifting), 3D incidence/metric constructors (`join_plane`, `meet_plane_plane`, `meet_line_plane`, `3d_midpoint`, `3d_perpendicular`, etc.), and exact projection/restriction back to the base plane.
   - Prove two sharp separation theorems:
     - **Axiom-Collapse (Free-Theorem) Separation:** Prove that an explicit planar claim (such as planar Desargues's theorem or a planar radical-axis / power-diagram / conic identity) that is *not* an ambient free theorem in the base 2D incidence/affine constructor algebra becomes an ambient free theorem via a premise-driven 3D lift-and-project DAG in $\mathcal{C}^{\uparrow}$.
     - **Depth / Degree Collapse & Persistent Obstruction:** Prove that 3D lifting strictly reduces proof depth or algebraic step complexity on an explicit family compared to base 2D constructors, AND prove an explicit **persistent obstruction** showing a claim that remains impossible even under $\mathcal{C}^{\uparrow}$ (e.g., a cubic Galois obstruction or non-liftable combinatorial/metric obstruction), proving that dimension-lifting is genuinely powerful without being omnipotent.

### Part B — Executable Guarded & Dimension-Lifting Synthesizer + Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational / exact algebraic arithmetic (zero floats, zero domain hardcoding):

1. **Input:** A premise-only claim specification declaring base dimension ($2$ or $3$), premise variables/constraints, legal domain (including degenerate strata), conclusion predicate, allowed constructor family ($\mathcal{C}$ or $\mathcal{C}^{\uparrow}$), allowed guard vocabulary $\mathcal{G}$, and depth/branch budgets.
2. **Output:**
   - Either a certified single-DAG proof, a certified $k$-branch **guarded multi-DAG cover** $\{(G_i, D_i)\}$, or a certified **3D-lifted proof DAG** (with explicit lift, 3D auxiliary steps, and base-plane projection), together with exact minimal ambient-axiom support antichains;
   - Or an exact **obstruction certificate** (degenerate-stratum singularity proving single-DAG impossibility, guard-vocabulary non-separation, guard-leakage rejection, or Galois/degree/constructor-family impossibility).
3. **Independent checker:** Verifies every branch guard (including non-leakage), exhaustive stratum coverage, totality on every guard stratum, exact algebraic/symbolic conclusion identity on every branch (and every lifted 3D step), minimal support antichains, and every obstruction witness from scratch.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **six compact, contrasting probes** (none hard-coded by name):

1. **Single-DAG impossibility vs. 2-branch guarded cover:** A universal planar claim with a degenerate stratum (e.g., general intersecting vs. parallel line case, or non-collinear vs. degenerate boundary case) where single-DAG synthesis returns a certified degenerate-stratum obstruction and guarded synthesis emits a verified 2-branch cover.
2. **Guard-leakage rejection control:** An adversarial candidate cover whose guard encodes or leaks the conclusion predicate—caught and rejected by the independent checker.
3. **3D Desargues incidence-lift separation:** Planar Desargues configuration proved as a premise-driven 3D incidence lift-and-project DAG, contrasted against a certified base-2D pure-incidence obstruction.
4. **3D paraboloid / conic lifting separation:** A planar metric/power/radical-axis or conic identity proved by premise-driven lifting onto a 3D paraboloid or cone (strictly collapsing depth/axioms relative to the restricted 2D linear/affine family).
5. **Guarded minimal-support antichain probe:** Demonstrates branch-local axiom collapse and an exact $2^m$ minimal-support antichain across guarded covers.
6. **Persistent obstruction & invariance control:** A claim that remains obstructed even with guarded covers and 3D linear/quadratic lifting (e.g., cubic Galois obstruction or unseparable guard vocabulary), plus randomized variable renaming and affine chart invariance checks.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact rational/symbolic proofs, clean code, and thorough unit/property tests verifying mathematical correctness and edge cases.
- **No domain branching:** The synthesizer and checker must operate strictly on symbolic/algebraic premise-conclusion specs, constructor policies, and guard vocabularies—never on theorem names.
- **Honest scope boundaries:** State explicitly which guarded-cover and dimension-lifting classes are decided completely within bounded depth/branch budgets vs. where unbounded synthesis or higher-degree real elimination hits complexity/decidability limits.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 6+ contrasting probes passing with exact arithmetic and zero floats.
