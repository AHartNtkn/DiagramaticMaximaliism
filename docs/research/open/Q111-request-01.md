# Q111-request-01 · Continuous Task-Conditioned Chart, Projection & Medium Selection

- **Question ID:** `Q111`
- **Dispatch ID:** `Q111-request-01`
- **Pinned repository state:** [`d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/docs/framework.md)), task-conditioned carrier synthesis and reader-driven medium selection are now solved for **finite** opaque specifications ([`task_carrier_synthesis`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/task_carrier_synthesis)), proving how changing only the reader's task or modality flips the Pareto-optimal geometric medium. Meanwhile, continuous conditioning and nonlinear repair ([`chart_conditioning`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/chart_conditioning), [`nonlinear_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/nonlinear_repair)) optimize margins on a *fixed* continuous chart family without choosing which continuous chart, projection, duality, or multi-chart atlas best serves a declared reader task.

**The missing general-theory bridge:** Lift **task-conditioned medium selection** from finite tables to **continuous real-algebraic / semialgebraic subjects**. Given a continuous subject $M \subset \mathbb{R}^n$, a continuous reader task $T$ (e.g., region membership, linear/quadratic level comparison, extremum/boundary recognition, symmetry-orbit equivalence, or derivative/slope inspection), and a declared continuous reader primitive/resolution profile $(\mathcal{P}, h)$, how does changing *only* $T$ or $(\mathcal{P}, h)$ force provably distinct, Pareto-incomparable continuous charts or linked multi-chart atlases?

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **continuous task-conditioned chart, projection, and medium selection** for semialgebraic subjects $(M, \mathcal{S})$, continuous reader tasks $T: M \to Y$ (semialgebraic predicates, real-valued order/comparison observables, or equivalence partitions), declared continuous chart/medium families $\mathfrak{C}$ (e.g., affine projections, rational/projective charts, quadratic/polar-algebraic invariants, Legendre/dual-space charts, linked multi-chart atlases), and declared reader primitive & finite-resolution profiles $(\mathcal{P}, h)$.

### Part A — Exact Continuous Task-Conditioned Theorems & Obstructions

1. **Continuous Sufficient-Statistic Quotient & Lossless Compression Theorem:**
   - Given a semialgebraic domain $M \subseteq \mathbb{R}^n$ and task $T$, characterize when a polynomial/rational projection $\pi: M \to \mathbb{R}^k$ ($k < n$) is **task-sufficient** ($\ker \pi \subseteq \ker T$, i.e., $T$ factors through $\pi$ with exact witness) and strictly reduces dimension while converting $T$ into a lower-degree or linear/axis-aligned primitive in $\mathcal{P}$—versus sharp **fibre-collision obstructions** proving that no projection in a declared degree/dimension class is task-sufficient.

2. **Single Continuous Subject, Multi-Task Medium Divergence (Strict Non-Collapse):**
   - Construct an explicit continuous semialgebraic subject $M$ (e.g., a conic/quadratic region, parametric family, or matrix/polynomial slice) and **three distinct continuous tasks** $T_1, T_2, T_3$ on the *exact same* $M$ (for instance: a convex/membership boundary query, a symmetry/invariant-level query, and a dual/slope or projective-collinearity query).
   - Under an exact, domain-agnostic continuous quality vector `(task_soundness, cue_warrant, primitive_complexity / degree_in_chart, ambient_dimension, conditioning / quantization_margin)`, prove that each $T_i$ selects a **provably distinct Pareto-optimal continuous chart/medium** $\Phi_i^* \in \mathfrak{C}$—and prove an exact lower bound showing **no single global chart** in $\mathfrak{C}$ simultaneously attains optimality (e.g., degree-1 linear visual test + bounded distortion) across all three tasks.

3. **Continuous Modality & Finite-Resolution Flip Theorem:**
   - Fix **both** the continuous subject $M$ and task $T$. Vary *only* the reader's declared primitive/resolution profile (for example: parallel 2D linear/half-space visual primitives vs. 1D coordinate-axis projections vs. coarse quantization grid step $h$).
   - Prove an exact **continuous modality/resolution flip**: exhibit $(M, T)$ where Chart A strictly Pareto-dominates Chart B under Profile 1, while Chart B strictly Pareto-dominates Chart A under Profile 2 (with exact rational margin, degree, or collision-freedom certificates).

4. **Single-Chart Obstruction vs. Linked Multi-Chart Atlas Dominance:**
   - Prove a sharp **atlas dominance theorem**: construct a continuous subject $(M, \{T_1, T_2\})$ (or topologically/algebraically folded manifold $M$) where every single global chart $\Phi \in \mathfrak{C}$ suffers either a topological/fold collision, unbounded conditioning blowup, or non-linear task degree, whereas a **certified linked two-chart atlas** $(\Phi_1, \Phi_2)$ with exact rational overlap transition maps strictly Pareto-dominates every single chart (even after charging an explicit chart-switching cost).

### Part B — Executable Continuous Medium-Selection Engine & Independent Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational / polynomial / Sturm / linear-algebra arithmetic (zero floats, zero domain-name branching):

1. **Input:** A continuous semialgebraic subject $M$, one or more continuous tasks $\{T_i\}$, declared chart/transform families $\mathfrak{C}$, and reader primitive/resolution profiles $\{(\mathcal{P}_j, h_j)\}$. Renaming coordinates must preserve all verdicts and Pareto frontiers.
2. **Output:**
   - Synthesized single-chart and linked two-chart candidates across $\mathfrak{C}$, with exact task-sufficiency proofs ($\ker \Phi \subseteq \ker T$), transformed task predicate degree/primitive complexity in each chart, exact rational conditioning/quantization margins, and cue-warrant checks;
   - Exact **non-scalarized Pareto frontier** per `(task, profile)`, explicit task-divergence and modality-flip comparison certificates, and exact impossibility/fibre-collision witnesses (plus honest `INCONCLUSIVE` reporting beyond decided classes).
3. **Independent checker:** Re-verifies every algebraic factorization, fibre-collision witness, transformed-task degree and warrant, exact rational margin/conditioning bound, atlas overlap transition map, Pareto dominance, and modality-flip certificate from scratch.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Task-sufficient continuous compression vs. refinement break:** A 2D/3D semialgebraic subject compressing losslessly to 1D under task $T_1$ (e.g., radial/invariant level task) while refining to $T_2$ breaks the projection with an exact fibre-collision witness.
2. **One continuous subject, three tasks, three charts:** A single semialgebraic subject evaluated under 3 distinct tasks selecting 3 provably distinct Pareto-optimal continuous charts/media with a certified no-single-winner proof.
3. **Continuous modality/resolution flip:** Fixed $(M, T)$ whose Pareto winner strictly flips when changing only the reader's primitive family or quantization grid step $h$.
4. **Linked two-chart atlas dominance over every single global chart:** A curved/folded or dual-task continuous subject where every single global chart pays a provable degree, fold, or conditioning penalty while a certified linked two-chart atlas strictly dominates all single charts.
5. **Infeasible chart/resolution impossibility & invariance control:** A task/resolution specification where no chart in $\mathfrak{C}$ eliminates task-distinct collisions (certified obstruction), plus coordinate-renaming invariance and an honest `INCONCLUSIVE` high-degree control.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact rational/symbolic proofs, clean code, and thorough unit/property tests.
- **No domain branching:** All chart selection and cost/margin evaluation must derive strictly from symbolic polynomial/semialgebraic inputs—never from domain labels.
- **Honest scope boundaries:** State explicitly which continuous chart families and task degrees are decided completely vs. where arbitrary nonlinear diffeomorphism optimization or high-degree real elimination hits complexity/undecidability limits.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact arithmetic and zero floats.
