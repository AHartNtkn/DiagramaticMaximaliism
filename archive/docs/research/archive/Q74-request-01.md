# Q74-request-01 · Automated Visual Counterexample Synthesis, Structural Obstruction Witnesses, and Interactive Refutation-by-Dragging

**Question ID:** `Q74`  
**Dispatch ID:** `Q74-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/framework.md) · [Visual proofs guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/domain-problems/visual-proofs.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q58.md) · [Q62 auxiliary proof discovery review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q62.md)

---

## 1. Problem and Motivation

Our closed visual-proof systems (`Q54`, `Q57`, `Q60`, `Q62`, and `Q70`) construct rich geometric witnesses when a conjecture is **true**—yet when a conjecture is **false**, they merely emit a bare numeric tuple such as `(1, 1)` or `f(x) = -1/10`. In real mathematical discovery and pedagogy, a **visual counterexample** does far more than fail an evaluation check: it makes the *structural cause* of failure immediately visible and lets the reader **feel the exact transition** from a plausible "deceptive true special case" across the truth boundary $\partial\{P\}$ into the refuting region!

Consider the difference between:
- Dumping an ugly high-denominator floating-point point $(x, y) = (0.987123, -1.00419)$ that barely violates a polynomial inequality vs. synthesizing a **minimal-complexity, maximal-margin visual refutation** showing a clean rational witness inside an explicit certified negative basin, connected by an interactive slider/drag from the tight true case (e.g., Motzkin $c = 3$) across the critical threshold into the punched-out negative crater ($c = 31/10$);
- Reporting "not associative" on an order-5 loop via a raw triple `(1, 2, 3)` vs. highlighting the exact **non-commuting translation rectangle** in the Cayley/action carrier alongside a legal permutation/entry drag showing how every associative special fiber collapses the defect while the general triple opens a visible loop gap;
- Reporting "not planar" or "not straight-line realizable" via a SAT solver UNSAT bit vs. highlighting an exact **minimal structural obstruction subgraph / incidence witness** (e.g., $K_5 / K_{3,3}$ subdivision, violated Sylvester–Gallai ordinary-line count, or failed Helly/Radon/Farkas separating hyperplane) that a single `Q58` spatial observation reads immediately.

**Core question:** Formalize and prove the exact mathematical theory of **visual counterexample synthesis and interactive refutation-by-dragging**—defining Pareto-optimal counterexamples (balancing algebraic/combinatorial simplicity, violation margin, and `Q58` parallel spatial readability of the failure witness), certifying **structural failure witnesses** and **deceptive-to-refuting boundary-crossing drag paths**, and building an unforked executable synthesizer + isolated `-I` checker + offline interactive refutation explorer across contrasting worlds.

---

## 2. Formal Requirements

1. **Pareto-Optimal Visual Counterexample & Structural Witness Theory:**
   - Given a raw universal mathematical claim $\forall x \in \mathcal{D},\, P(x)$ (discrete, combinatorial/incidence, or continuous polynomial/geometric) that fails on $\mathcal{D}$:
     - Define three exact, independently checkable counterexample quality axes (retained as an unweighted Pareto front rather than collapsed to one scalar):
       1. **Witness simplicity** (rational height / bit-length or minimal substructure size $|W|$),
       2. **Certified refutation margin** (strict violation depth or open-ball stability radius $r > 0$ proving the counterexample is not a fragile numerical artifact on the boundary), and
       3. **Spatial witness readability (`Q58`)** (minimum parallel observation depth to perceive *why* the claim fails from the drawn witness vs. raw table/tuple lookup).
     - Prove exact **structural minimality** theorems (e.g., when a minimal obstruction sub-witness exists vs. when every strict sub-instance satisfies the claim — *critical minimal counterexamples*) and prove an exact **undecidability / uncomputability boundary** for arbitrary claims (e.g., shortest/simplest Diophantine counterexample or arbitrary semialgebraic minimum-height counterexample over $\mathbb{Z}$).
2. **Deceptive-True $\to$ Boundary $\to$ Refuting Drag Path Synthesis:**
   - Whenever a false claim holds on a salient **deceptive specialization** $x_{\mathrm{dec}} \in \mathcal{D}$ (e.g., symmetric/equal variables, collinear/regular configurations, small $n$, or tight boundary parameter), synthesize an exact certified **perturbation drag path** $\gamma: [0,1] \to \mathcal{D}$ from $x_{\mathrm{dec}}$ to the counterexample $x_{\mathrm{ref}}$, recording the exact **first failure threshold** $t^* \in [0, 1)$ where $P(\gamma(t))$ flips from true to false—letting a reader drag continuously or step-by-step across the exact breakdown of the conjecture!

---

## 3. Mandatory Contrasting Worlds (Anti-Fixation Controls)

One unforked counterexample synthesizer + isolated checker must operate across **three contrasting worlds** plus a **blind post-freeze 4th false conjecture**:

1. **World 1 — Continuous polynomial & geometric inequalities (perturbation craters & deceptive symmetries):**
   - False polynomial/geometric claims that *hold* on the symmetric diagonal $x = y$ (deceptive true locus!) yet fail off-diagonal (e.g., perturbed Motzkin/Schur/AM–GM-style claims, false triangle/circle inequalities, or non-convexity claims).
   - Must synthesize exact low-height rational counterexamples with certified positive open-basin radius, exact Pareto front (simplest vs. deepest violation), and an exact drag path from the deceptive symmetric point across the zero-crossing boundary into the negative basin.
2. **World 2 — Finite algebra & incidence/order conjectures (minimal critical obstructions):**
   - False algebraic/order/combinatorial universal claims (e.g., "every commutative loop is associative", "every 2-dimensional poset admits a 1D linear order preserving incomparability", "every regular graph of degree $k$ is $k$-colorable / bipartite", or false implication claims on finite Boolean tables).
   - Must synthesize **minimal critical counterexamples** (certifying that every proper substructure/subtable satisfies the claim where applicable) plus exact structural witnesses (non-associative translation loop, odd cycle, $K_{3,3}/K_5$ minor, or explicit incidence violation) and a 1-step legal perturbation path from a deceptive true structure to the counterexample.
3. **World 3 — Geometric incidence & convexity conjectures (failed separation / Helly / Radon / collinearity):**
   - False geometric claims (e.g., "3 pairwise-intersecting convex polygons in $\mathbb{R}^2$ always have a common point", "every 4-point convex configuration has a unique Delaunay triangulation", or false collinearity/concurrency claims).
   - Must synthesize an exact rational geometric counterexample with certified separation/non-intersection witness (e.g., exact Farkas/Helly separating lines proving empty triple intersection while all 3 pairwise intersections contain certified interior witnesses!), plus a continuous drag path from a deceptive common-point configuration across the exact triple-separation threshold!
4. **World 4 — Blind post-freeze false conjecture:**
   - Freeze all counterexample search, Pareto-ranking, witness-minimality, drag-path synthesis, HTML/SVG generation, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen false claim (plus one genuine *true* control that the frozen synthesizer must honestly refuse to fabricate a counterexample for!). Run unchanged and verify both.

---

## 4. Deliverables and Completion Conditions

1. `Q74-resolution.md`, `PROOFS.md` (Pareto counterexample soundness, open-basin stability proofs, minimal-critical witness soundness, boundary-crossing drag-path theorems, and exact uncomputability obstructions), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable counterexample & refutation-path synthesizer + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports) independently verifying counterexample membership in $\mathcal{D}$, strict failure of $P(x_{\mathrm{ref}})$, open-basin/margin bounds, structural witness validity, deceptive-to-refuting path threshold $t^*$, and honest rejection of forged counterexamples on true claims.
3. Full unit test suite, forged-counterexample / false-basin / fake-threshold / true-claim-refusal tests, and a **self-contained offline interactive HTML/SVG refutation explorer** letting users drag along the synthesized deceptive-to-refuting path across the exact failure boundary while inspecting the structural obstruction witness (verified via Node.js automated drag-state agreement tests matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node drag-path tests, forged-witness rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze false + true controls are independently reproduced.
