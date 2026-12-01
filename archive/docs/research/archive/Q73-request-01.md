# Q73-request-01 · Certified Bidirectional Multi-View Lenses, Coupled Law Absorption, and Causal Cross-View Highlighting

**Question ID:** `Q73`  
**Dispatch ID:** `Q73-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/framework.md) · [Instance views & Permutation Lab](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/docs/domain-problems/instance-views.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q56.md) · [Q64 coupled dualities review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q64.md) · [Q66 linked game views review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d70fd36/archive/docs/research/addressed/Q66.md)

---

## 1. Problem and Motivation

Our closed synthesis tools can generate multiple law-absorbing carriers for a single object (`Q55`, `Q59`), synchronize views driven from one master state (`Q61`, `Q66`), and display coupled dualities (`Q64`). Yet the defining promise of a true multi-view mathematical workbench—like the original five-view Permutation Lab (`FirstConvo.md`) or synchronized primal/dual optimization, graph/cut, and subgroup/fixed-field editors—is **bidirectional editing**: the user should be able to edit *whichever* pane makes their current step effortless and watch every coupled pane update coherently *without* silently violating invariants or guessing arbitrarily.

Three mathematical problems remain unsolved for bidirectional multi-view diagrams:

1. **Lens-law classification & canonical vs. multi-lift synchronization:** Given a coupled state space $S \subseteq V_1 \times V_2$ (or a functor/projection $\pi_i: S \to V_i$), when a user performs a legal edit $v_1 \mapsto v'_1$ in Pane 1:
   - Does it satisfy **PutGet** ($\pi_1(\operatorname{put}(s, v'_1)) = v'_1$), **GetPut** ($\operatorname{put}(s, \pi_1(s)) = s$), and **PutPut** (history independence)?
   - When the fiber $\pi_1^{-1}(v'_1)$ has size $0$ (**coupled infeasibility** — the edit is legal in Pane 1 alone, yet violates an invariant absorbed by Pane 2!), size $1$ (**unique deterministic sync**), or size $> 1$ (**underdetermined lift** — e.g., editing a cycle structure or an evaluated permutation cannot uniquely recover a swap history, or editing a quotient class leaves a fiber of lifts), can we **synthesize a certified canonical minimal-change / equivariant lift** when one exists, and prove an exact **equivariant-lift obstruction** when symmetry forbids any canonical deterministic choice?
2. **Coupled law-absorption interference (`Q56` across panes):** Putting two individually law-absorbing views side by side changes the effective legal state space to the **fiber product** $S = V_1 \times_C V_2$. Which laws remain ambiently absorbed under independent edits in Pane 1 vs. Pane 2, and which laws *degrade* from Tier $\mathsf{A}$ to externally policed (Tier $\mathsf{E}$) because an ambiently legal edit in Pane 1 can break Pane 2's substrate constraint?
3. **Exact causal cross-view provenance (minimal witness highlighting):** When a user hovers, selects, or drags a single visual element $m \in V_1$ (a matrix cell, a permutation wire, a primal LP constraint, a graph edge, a subgroup generator), what is the **exact minimal dependent witness set** $\operatorname{Dep}(m) \subseteq V_2$ in Pane 2—defined mathematically by counterfactual sensitivity (elements of $V_2$ that change or lose witness status under legal perturbations of $m$ within $S$), rather than ad-hoc hardcoded UI tags?

**Core question:** Formalize and prove the exact mathematical theory of **bidirectional diagrammatic lenses, coupled law-absorption interference, equivariant canonical lifts vs. obstructions, and counterfactual cross-view provenance**, and build a tag-free executable bidirectional multi-view compiler, isolated `-I` checker, and offline interactive multi-pane editor across contrasting mathematical worlds.

---

## 2. Formal Requirements

1. **Bidirectional Lens & Lift-Obstruction Theorems:**
   - Given a coupled multi-view specification $(S, \pi_1: S \to V_1, \pi_2: S \to V_2, \mathcal{E}_1, \mathcal{E}_2, G)$ (coupled state space, pane views, legal pane edits, and symmetry group $G$ acting on $S$):
     - Classify every pane edit $(s, v'_i)$ exactly into `unique_sync` ($|\text{fiber}| = 1$), `canonical_equivariant_lift` (unique $G_s$-invariant minimal-distance lift in the fiber), `ambiguous_multi_lift` (symmetry or distance tie forbids a canonical lift; explicit fiber picker required), or `coupled_infeasible` (empty fiber; exact infeasibility witness naming the broken coupling law).
     - Prove exact **PutGet / GetPut / PutPut** theorems for the synthesized bidirectional updates, explicitly proving when **PutPut fails** (and must fail!) on nontrivial fiber bundles or non-bijective quotients!
2. **Coupled Law-Absorption Ledger (`Q56` Upgrade):**
   - Derive an exact coupled absorption table recording each law's tier under Pane-1-only edits, Pane-2-only edits, and coupled bidirectional edits—identifying exact **absorption degradation** events where a law is Tier $\mathsf{A}$ in Pane 2 alone yet requires coupling-guard enforcement during Pane 1 edits.
3. **Counterfactual Cross-View Dependency Highlighting:**
   - Compute exact minimal cross-view dependency maps $\operatorname{Dep}_{1 \to 2}(m)$ and $\operatorname{Dep}_{2 \to 1}(m')$ from the mathematical coupling relation (sensitivity under legal perturbations / witness-set participation), proving soundness (every non-highlighted mark in Pane 2 is invariant under perturbations restricted to $m$ when fixed-complement perturbations exist) and minimality.

---

## 3. Mandatory Contrasting Multi-View Worlds (Anti-Fixation Controls)

One unforked bidirectional compiler + isolated checker must operate across **three genuinely different coupled worlds** plus a **blind post-freeze 4th coupled system**:

1. **World 1 — Finite algebra / permutation multi-view & history-vs.-endpoint coupling:**
   - Coupled panes for $S_3$ / $S_4$: (a) **bijective coupling** between permutation matrix $\leftrightarrow$ endpoint wiring $\leftrightarrow$ cycle decomposition (all three lens laws hold; exact counterfactual cell$\leftrightarrow$wire$\leftrightarrow$cycle-arc highlighting), contrasted against (b) **non-bijective quotient coupling** between reduced swap-word history $\leftrightarrow$ evaluated permutation (proving exact multi-lift ambiguity + PutPut failure / equivariant obstruction when editing the evaluated pane!).
2. **World 2 — Planar graph $\leftrightarrow$ dual graph / cycle–cut matroid coupling:**
   - Coupled primal planar graph $G$ and geometric dual $G^*$ (or spanning-tree / fundamental-cut / fundamental-cycle panes): deleting/contracting an edge in $G$ synchronously contracts/deletes its dual edge in $G^*$ (bijective duality), while editing a non-planarity-breaking edge or trying to add a $K_5/K_{3,3}$-creating chord triggers a certified `coupled_infeasible` witness (absorption degradation from unconstrained graph pane to planar dual pane!), and hovering any primal edge highlights its exact dual edge and fundamental cut/cycle witnesses.
3. **World 3 — Continuous primal–dual linear programming / polyhedral cone coupling:**
   - Coupled 2D primal feasible polygon $\{Ax \le b\}$ + objective $c$ and dual feasible polygon $\{A^T y = c, y \ge 0\}$ (exact rational arithmetic): dragging a primal constraint line $a_i \cdot x = b_i$ synchronously updates the dual objective / complementary-slackness active-constraint witness, detects exact primal-infeasible / dual-unbounded coupling boundaries, and highlights exact complementary-slackness pairs (active primal edge $\leftrightarrow$ positive dual coordinate $y_i > 0$).
4. **World 4 — Blind post-freeze bidirectional coupled system:**
   - Freeze all lens synthesis, equivariant-lift analysis, counterfactual provenance, HTML/SVG compilation, and isolated checker sources under a SHA-256 manifest *before* selecting and encoding a fresh unseen coupled mathematical pair (e.g., finite poset $\leftrightarrow$ distributive lattice of downsets via Birkhoff duality, finite automaton $\leftrightarrow$ syntactic monoid / quotient states, or 2-player payoff matrix $\leftrightarrow$ best-response envelope). Run unchanged and record lens laws, lift classifications, coupling degradations, and cross-view provenance.

---

## 4. Deliverables and Completion Conditions

1. `Q73-resolution.md`, `PROOFS.md` (PutGet/GetPut/PutPut characterization and PutPut impossibility on nontrivial quotients, equivariant canonical lift vs. obstruction theorem, coupled `Q56` absorption degradation, and counterfactual dependency soundness/minimality), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable bidirectional multi-view compiler + isolated standalone checker (`python3 -I checker.py`, pure Python stdlib, zero sibling imports) verifying lens laws, fiber cardinalities, canonical/equivariant lifts, infeasibility witnesses, and exact dependency maps.
3. Full unit test suite, forged-sync / broken-lens-law / fake-dependency rejection tests, and a **self-contained offline interactive HTML/SVG bidirectional multi-pane workbench** allowing live edits in *either* pane with explicit multi-lift fiber pickers, coupled-infeasibility diagnostics, and hover-triggered counterfactual cross-view highlighting (verified via Node.js automated bidirectional round-trip tests matching the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, bidirectional unit + Node round-trip tests, negative controls, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze coupled holdout are independently reproduced.
