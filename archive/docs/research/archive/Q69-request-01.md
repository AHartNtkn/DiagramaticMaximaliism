# Q69-request-01 · Speculative-Rendering (`D2` / Dragology) Well-Posedness, Render-for-Draggability Synthesis, and Rewrite-Path Coherence

**Question ID:** `Q69`  
**Dispatch ID:** `Q69-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Historical Dragology / Permutation Lab motivation (`FirstConvo.md`)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/InitialDump/FirstConvo.md) · [Permutation Lab & multi-view synchronization (`instance-views.md`)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/instance-views.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial & manipulative review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Continuous dragging & covering obstructions (`dragging.md`)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/dragging.md)

---

## 1. Problem and Motivation

**Declarative Dragging (`D2` / Dragology)** (Horowitz, Blinn, & Heer, UIST 2026) inverts interactive diagram authoring: given a render map $r: X \to V$ and, for each grabbable handle $h$, a declared set or parameterized manifold of reachable future model states $\operatorname{Next}_h(x) \subseteq X$, the engine **speculatively renders** candidate future states $x' \in \operatorname{Next}_h(x)$, extracts the screen anchor position $p_h(x') \in \mathbb{R}^2$ of handle $h$ in each rendering, and synthesizes drag-and-drop or continuous direct manipulation by **inverting pointer position** $u \in \mathbb{R}^2$ back into a state transition (via nearest-target Voronoi cells `closest(fixed(...))` for discrete states, or nearest-point projection onto the rendered curve/manifold for continuous parameters).

Dragology assumes a human already invented a good render map $r$ and a good transition set $\operatorname{Next}_h$. From the viewpoint of **diagrammatic maximalism**, speculative rendering exposes a crisp, unstudied mathematical interface between geometry and manipulability:

1. **When does a render map $r$ induce a well-posed `D2` drag interaction?** Speculative rendering fails silently or degrades severely whenever:
   - **Target aliasing / collision:** distinct reachable states $x'_1 \ne x'_2 \in \operatorname{Next}_h(x)$ place handle $h$ at identical screen positions $p_h(x'_1) = p_h(x'_2)$, making at least one valid mathematical move completely unreachable by dragging;
   - **Medial-axis / cut-locus jump instability (continuous `D2`):** nearest-point projection onto a non-convex or self-approaching rendered curve $t \mapsto p_h(x(t))$ jumps discontinuously across its medial axis / cut locus—even when the underlying mathematical parameter path $x(t)$ is smooth!
   - **Irreversibility / hysteresis:** dragging handle $h$ from $x$ to $x'$ and reversing pointer motion fails to return to $x$ because the reverse target set or handle identity shifts asymmetrically;
   - **Projection-lift ambiguity in coupled multi-views:** when two synchronized panes represent non-isomorphic projections, abstractions, or coupled constraints $S = \{(x_1,\dots,x_n) \mid C(x_1,\dots,x_n)\}$, dragging in a coarse pane may have zero or multiple consistent lifts to $S$;
   - **Rewrite-path incoherence:** two independent commuting mathematical rewrites fail to correspond to geometrically disjoint local drags, or equivalent rewrite derivations fail to lift to homotopic drag paths.

**Core question:** Formalize the exact mathematical theory of **`D2` speculative-rendering well-posedness and render-for-draggability synthesis**, prove sharp characterization and obstruction theorems linking `D2` pointer inversion to law absorption (`Q56`), parallel spatial quality (`Q58`), and rewrite-path coherence, and build an executable `D2`-certified synthesizer, isolated checker, and offline interactive demonstrator across contrasting discrete, rewriting, and continuous worlds.

---

## 2. Formal Requirements

1. **Exact `D2` Speculative-Rendering Model & Well-Posedness Criteria:**
   - Given a mathematical state space $X$, legal transition relation / continuous leaves $\mathcal{N} = \{\operatorname{Next}_h(x)\}$, render map $r: X \to V$, and handle anchor extractor $p_h: X \to \mathbb{R}^2$:
     - Define **discrete `D2` separability & Voronoi margin** $\delta_h(x) = \min_{x'_1 \ne x'_2 \in \operatorname{Next}_h(x)} \|p_h(x'_1) - p_h(x'_2)\|$, certifying exact reachability of every legal target state via Voronoi drop zones (and proving exact obstructions when a declared layout family forces aliasing $\delta_h(x) = 0$).
     - Define **continuous `D2` projection well-posedness & medial-axis reach**: for a parameterized drag curve/manifold $\gamma: I \to \mathbb{R}^2$, compute its exact **reach / cut locus** (where nearest-point projection becomes multivalued and pointer dragging snaps discontinuously), proving sharp bounds on the tubular neighborhood where continuous `D2` dragging is single-valued, continuous, and monotone.
     - Define **local reversibility**, **coupled multi-view lift coherence** (covering isomorphism, projection, abstraction, and constraint synchronization $S = \{(x_1,\dots,x_n) \mid C\}$), and **rewrite-path / locality coherence** (independent commuting rewrites move disjoint screen regions and preserve complement coordinates).

2. **Render-for-Draggability Synthesis & Multi-Objective Comparison:**
   - Move beyond diagnosing a supplied render map: given $(X, \mathcal{N})$ and a disclosed family of candidate geometric realizations (or layout parameters), **synthesize** a rendering $r$ that maximizes `D2` well-posedness (zero aliasing, maximized minimum Voronoi/reach margin, minimal repaint footprint) alongside `Q56` law absorption and `Q58` parallel spatial quality—retaining incomparable Pareto trade-offs rather than collapsing to one scalar score.

---

## 3. Mandatory Contrasting Worlds (Anti-Fixation Controls)

One unforked mathematical and executable framework must cover **three contrasting worlds** plus a **blind post-freeze 4th system**:

1. **World 1 — Finite swap / permutation multi-views (Direct Dragology Permutation-Lab benchmark):**
   - $S_3$ and $S_4$ under adjacent transpositions vs. star transpositions, comparing two-line, matrix, cycle, wiring, and permutohedron / planar-projection renders on exact `D2` Voronoi separability, target aliasing, mid-drag multi-view synchronization (including storing swap history vs. evaluated permutation), and local repaint footprint.
   - Explicitly exhibit a natural layout where speculative rendering causes **target aliasing or non-convex / zero-margin drop zones** vs. a synthesized `D2`-well-posed realization.

2. **World 2 — Algebraic expression-tree & local rewrite calculi:**
   - Commutativity, associativity, and distributivity rewrites on small expression trees (e.g., $(a+b)+c \leftrightarrow a+(b+c)$, $a(b+c) \leftrightarrow ab+ac$) plus a local braid/string rewrite system with both commuting independent redexes and an overlapping critical pair.
   - Certify when naive tree layouts collide distinct future targets for the same grabbed subterm vs. synthesized disambiguated layouts, verify exact **locality** (uninvolved subtrees stay fixed during local rewrites), and verify **commuting independence** (independent rewrites yield geometrically disjoint `D2` drags).

3. **World 3 — Continuous constrained manifolds & medial-axis / covering-space obstructions:**
   - (a) Constrained ordered control points / convex-hull boundary drags (e.g., Dragology's `param` + `inOrder` constraints on a 2D curve or convex polytope) vs. (b) a folded/looped continuous drag curve (e.g., cubic/limaçon or double-cover circle/line caption) where naive nearest-point `D2` projection hits an exact certified **medial-axis jump locus** or **covering-space monodromy obstruction** (proving why memoryless pointer inversion jumps discontinuously and certifying the minimal memory/branch-sheet repair).

4. **World 4 — Blind post-freeze `D2` transfer:**
   - Freeze all analysis, synthesis, Voronoi/reach computation, HTML compiler, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen draggable mathematical system (e.g., finite poset/topology beat-point collapse dragging, a small finite-category path-composition drag, or a constrained barycentric simplex drag). Run unchanged and record all certified `D2` margins, cut-locus diagnostics, and honest boundaries.

---

## 4. Deliverables and Completion Conditions

1. `Q69-resolution.md`, `PROOFS.md` (exact proofs of discrete Voronoi separability, continuous reach / cut-locus discontinuity, local reversibility, multi-view lift coherence, and rewrite-locality/commutation theorems), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable synthesizer + exact `D2` speculative-rendering analyzer + isolated standalone checker (`python3 -I checker.py`, zero sibling imports, exact rational/algebraic arithmetic for all Voronoi boundaries, margins, aliasing witnesses, and cut-locus proofs).
3. Full unit test suite, aliasing/medial-axis/forgery rejection tests, and a **self-contained offline interactive HTML/SVG demonstrator** implementing actual speculative-rendering `D2` pointer dragging with toggleable Voronoi drop-zone / medial-axis overlays (verified via Node.js automated pointer-trajectory state-agreement tests against the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node pointer-trajectory agreement tests, aliasing/cut-locus negative controls, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze `D2` holdout are independently reproduced.
