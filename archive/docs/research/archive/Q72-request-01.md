# Q72-request-01 · Hybrid Continuous–Discrete `D2` Dragging, Automatic Behavior-Combinator Synthesis, and Certified Wall-Crossing Homotopies

**Question ID:** `Q72`  
**Dispatch ID:** `Q72-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/framework.md) · [Interaction & dragging guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/domain-problems/interaction.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial & manipulative review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q58.md) · [Q61 live draggable interfaces review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q61.md)

---

## 1. Problem and Motivation

Our closed `Q69` and `Q71` studies established exact foundations for *discrete nearest-target* `D2` dragging (`fixed` + `closest` Voronoi drop zones, paginated slots) and *purely continuous* nearest-point projection (`reach`, cut loci, covering-space branch memory). Both explicitly noted a fundamental remaining gap: **pointer positions between discrete states were not intermediate mathematical states, and the choice of Dragology behavior combinators (`closest`, `between`, `vary`, `floating`, `whenFar`, `withBranch`, `reactively`) remained hand-authored.**

Real mathematical structures are rarely purely discrete or purely smooth—they are **stratified hybrid spaces** where continuous coordinates move smoothly inside open **chambers** until crossing a codimension-1 **wall**, which triggers a **discrete combinatorial transition** while the ambient diagram continues moving fluidly:

- Dragging a 2D point continuously inside a **Delaunay triangulation** until four points become cocircular ($\det_{\mathrm{incircle}} = 0$), flipping an edge cleanly without self-overlap or chatter on the wall.
- Dragging a token continuously in 2D so two coordinates pass each other, inducing an **adjacent transposition** $s_i$ in a braid/permutation view, while certifying that dragging around a codimension-2 triple collision obeys the **Yang–Baxter / braid coherence** ($s_1 s_2 s_1 = s_2 s_1 s_2$) rather than scrambling branch state.
- Dragging a continuous **LP objective vector or polynomial coefficient** across a normal-fan wall or discriminant curve, triggering a discrete optimal-vertex jump or real-root-count bifurcation with certified wall equations and non-chattering hysteresis (`whenFar`).

**Core question:** Given a stratified mathematical specification $(X_{\mathrm{cont}}, \mathcal{W}, \mathcal{C})$ (continuous parameter/configuration space, algebraic wall equations, and chamber-indexed discrete combinatorial states with wall-crossing transition rules), **automatically synthesize a certified hybrid `D2` behavior specification** combining continuous chamber leaves, exact wall-crossing transitions, non-degenerate in-flight `between` homotopies, anti-chatter hysteresis dead zones, and codimension-2 branch coherence—and prove sharp realizability and obstruction theorems separating what hybrid `D2` combinators can and cannot guarantee.

---

## 2. Formal Requirements

1. **Exact Stratified Hybrid `D2` Model & Combinator Compiler:**
   - Formalize a finite-vocabulary hybrid `D2` behavior algebra (`chamber_leaf`, `wall_transition`, `between_homotopy`, `hysteresis_band`, `branch_switch`, `floating_anchor`) compiled directly from raw stratified mathematical inputs (no domain-name branching).
   - Prove exact theorems for:
     - **Chamber well-posedness & exact wall detection:** Given algebraic wall predicates $w_e(u) = 0$ (rational polynomial/determinant signs), certify exact chamber classification, minimum interior clearance, and non-chattering **hysteresis band** width $\eta > 0$ (proving that bounded pointer jitter $< \eta$ across a wall cannot trigger infinite back-and-forth combinatorial flips, while explicitly formalizing the trade-off between hysteresis delay and exact wall fidelity).
     - **In-flight `between` homotopy legality:** Certify when the linear/piecewise-linear `between` interpolation along a wall crossing preserves ambient geometric invariants (e.g., non-crossing / positive-area simplices / no colliding markers / monotone parameter progression) versus proving an explicit obstruction when straight-line `between` interpolation forces a degenerate collision or illegal intermediate state.
     - **Codimension-2 corner & monodromy coherence:** Formalize when encircling a codimension-2 wall intersection (two commuting walls vs. a braid/Yang–Baxter triple wall vs. a monodromy branch point) produces an **identical** discrete state (`trivial holonomy`), a **consistent braid relation** (`Yang–Baxter coherence`), or **nontrivial branch monodromy** requiring an explicit `withBranch` state bit (proving exact obstructions when memoryless chamber lookup fails at a codimension-2 corner!).

2. **Multi-Objective Comparison (`Q56` + `Q58`):**
   - Distinguish laws ambiently absorbed by continuous motion (e.g., vertex incidence, continuous coordinate order inside a chamber) from externally guarded wall transitions (exact determinant sign flips, hysteresis state), and retain incomparable Pareto designs trading off hysteresis margin, repaint footprint, and wall-location lag.

---

## 3. Mandatory Contrasting Stratified Worlds (Anti-Fixation Controls)

One unforked compiler + isolated exact checker must handle **three contrasting hybrid worlds** plus a **blind post-freeze 4th stratified system**:

1. **World 1 — Dynamic 2D Delaunay / convex-hull point-set wall crossing:**
   - 4-point and 5-point 2D configurations with a draggable point: exact algebraic $4\times 4$ in-circle determinant walls (flips) and $3\times 3$ orientation collinearity walls (hull membership), certifying positive-area non-overlapping triangles inside every chamber, exact flip trigger with hysteresis band, and an explicit codimension-2 cocircular/collinear corner diagnostic.
2. **World 2 — Continuous-to-discrete strand-crossing permutations & Yang–Baxter coherence:**
   - Dragging 3 or 4 labelled tokens continuously in 2D where horizontal order walls $x_i = x_j$ induce adjacent transpositions $s_k$, plus vertical ordering / crossing-sign encoding (`over`/`under`). Must certify both commuting disjoint crossings ($s_1 s_3 = s_3 s_1$ on $S_4$) and codimension-2 triple-collision Yang–Baxter coherence ($s_1 s_2 s_1 = s_2 s_1 s_2$ on $S_3$) vs. an explicit naive straight-line `between` collision counterexample.
3. **World 3 — Parametric optimization / polynomial root-chamber wall crossing:**
   - Either (a) a 2D convex polygon LP where dragging the objective vector $c = (c_1, c_2)$ smoothly rotates the supporting hyperplane across normal-fan rays to switch optimal vertices (exact dual normal-fan chambers + zero-width optimality walls + hysteresis band), OR (b) dragging coefficients $(p, q)$ of the depressed cubic $t^3 + pt + q = 0$ across the exact discriminant cusp $4p^3 + 27q^2 = 0$ (3 real roots $\leftrightarrow$ 1 real root, plus exact codimension-2 triple-root singularity at $(0,0)$). (Including both as controls is encouraged.)
4. **World 4 — Blind post-freeze stratified hybrid system:**
   - Freeze all compiler, wall-evaluator, homotopy/hysteresis verifier, HTML/SVG generator, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen stratified system (e.g., 2D Voronoi-diagram edge-flip chambers for 4 sites, hyperplane-arrangement sign chambers, or kinematic 2-bar linkage branch-switch across the collinear fold wall). Run unchanged and record all certified chambers, walls, hysteresis/corner results, and honest boundaries.

---

## 4. Deliverables and Completion Conditions

1. `Q72-resolution.md`, `PROOFS.md` (exact proofs of chamber/wall soundness, anti-chatter hysteresis bounds, `between`-homotopy legality vs. collision obstruction, and codimension-2 holonomy/branch-memory theorems), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable hybrid `D2` synthesizer + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports) independently verifying chamber signs, wall equations, hysteresis state machines, homotopy invariants, codimension-2 corner circuits, and mutation rejections.
3. Full unit test suite, forged-wall / chattering / illegal-homotopy / bad-corner rejection tests, and a **self-contained offline interactive HTML/SVG hybrid `D2` demonstrator** implementing live continuous dragging with visible chamber walls, hysteresis bands, smooth `between` transitions, and codimension-2 loop diagnostics (verified via Node.js automated pointer-path replay matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node pointer-path replay tests, negative controls, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze stratified holdout are independently reproduced.
