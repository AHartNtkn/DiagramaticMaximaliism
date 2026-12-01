# Q71-request-01 · Direct-Manipulation Proof-by-Dragging: Sound `D2` Move Compilers for Interactive Deduction

**Question ID:** `Q71`  
**Dispatch ID:** `Q71-request-01`  
**Status:** Open (Tier 1 · Top Priority)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Historical Declarative Dragging & reasoning-by-dragging motivation (`FirstConvo.md`)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/InitialDump/FirstConvo.md) · [Visual proofs guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/visual-proofs.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial & manipulative review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md)

---

## 1. Problem and Motivation

Our closed visual-proof tools (`Q54`, `Q57`, `Q62`) synthesize *static* visual proofs, while `Q61` synthesizes *exploratory* draggable multi-view interfaces. Neither addresses the defining interactive promise of diagrammatic maximalism—and of **Declarative Dragging (`D2` / Dragology)** applied to mathematics (such as Dragology's algebra-tree and Hazel-refactoring demos):

> **Can a formal deductive/equational/geometric calculus $\mathcal{D}$ be compiled systematically into a sound, complete, dead-end-transparent direct-manipulation proof interface—where every reachable `D2` drag target of a grabbed mathematical sub-object corresponds to a legally warranted inference step, illegal inferences are syntactically unreachable as drop zones, and completing a sequence of drags automatically emits a machine-checkable proof object?**

Three concrete mathematical obstacles separate a toy draggable demo from genuine proof-by-dragging:

1. **Move-explosion vs. handle locality:** In an algebraic, logical, or geometric expression, arbitrarily many rules could fire. Which inference rules can be compiled into *handle-initiated `D2` drags* (grabbing one subterm, vertex, edge, or factor and dragging it onto a target site or modifier zone) with a **bounded** number of well-separated speculative drop targets per drag, without burying the user in text menus?
2. **Soundness, completeness, and context-invariance:** Every completed `D2` drag step must be a sound deduction step in $\mathcal{D}$ (never allowing an illegal algebraic cancellation, division by zero, or capture-inducing substitution to appear as a valid drop zone!), AND every provable theorem in the supported fragment of $\mathcal{D}$ must be reachable by a finite sequence of handle-initiated drags—or any missing rule must be certified explicitly as an **incompleteness witness**.
3. **Proof-object extraction & history equivalence:** Dragging a subterm back and forth or applying two independent steps in opposite order yields different pointer histories for the same theorem. The compiler must emit a canonical, independently checkable proof certificate, distinguish **goal-state equivalence** from **derivation equivalence**, and expose **dead-end / irreversible steps** (e.g., applying a weakening or non-invertible inequality step where undo/backtracking is required vs. reversible equivalences).

---

## 2. Formal Requirements

1. **Deduction-to-`D2` Move Compiler:** Define a formal specification language for deductive calculi $\mathcal{D} = (\text{Syntax}, \text{Guards}, \text{Rules}, \text{Goal})$ and a compiler mapping $(\mathcal{D}, \text{state } s, \text{grabbed handle } h)$ to a finite `D2` speculative-target specification $\operatorname{Targets}_h(s) = \{(s_i, \rho_i, p_h(s_i))\}$ together with exact mathematical proofs of:
   - **Step soundness:** Every $(s_i, \rho_i) \in \operatorname{Targets}_h(s)$ satisfies all side conditions / domain guards of rule $\rho_i$ (e.g., nonzero divisor guards, sign-preservation guards on inequalities, bound-variable capture avoidance), so illegal deductions never generate drop zones (Tier-$\mathsf{A}$ illegal-move exclusion in `Q56`).
   - **Fragment completeness (or explicit obstruction):** For each benchmark calculus fragment, prove that every valid derivation in the fragment compiles into a finite sequence of handle-initiated drags (with explicit upper bounds on branching factor per handle), OR prove an exact obstruction showing which rules cannot be realized as single-handle local drags without introducing an auxiliary handle or modifier.
   - **Proof-certificate emission & reversibility classification:** Every drag trajectory emits a step-by-step formal proof certificate verifiable by an isolated standalone checker, explicitly tagging each rule as **reversible** (bidirectional drag) vs. **irreversible** (weakening / one-way implication, with explicit dead-end warning).

2. **Target-Separation & Anti-Ambiguity Guarantee:** Every generated `D2` drop-target set $\operatorname{Targets}_h(s)$ must satisfy exact rational geometric separation ($\min_{i \ne j} \|p_h(s_i) - p_h(s_j)\| > 0$, or explicit disambiguating preview slots when two distinct rules move handle $h$ to the same screen locus, e.g., commuting vs. factoring).

---

## 3. Mandatory Contrasting Deductive Worlds (Anti-Fixation Controls)

One unforked compiler + isolated proof checker must operate across **three genuinely different proof calculi** plus a **blind post-freeze 4th calculus**:

1. **World 1 — Guarded algebraic & inequality equation-solving:**
   - Rational/linear-fractional equation and inequality manipulation (commutativity, associativity, distributivity/factoring, additive transport across `= / <=`, and **guarded** multiplicative transport requiring certified positive/negative sign—so dragging a factor across `<=` automatically flips the inequality when negative and **refuses** to create a drop zone when sign is unknown or zero!).
   - Must demonstrate both a complete drag-proof of a target equivalence/inequality AND explicit illegal-move exclusion (zero-division and unguarded sign-flip blocked from drop targets).

2. **World 2 — Natural deduction / Gentzen sequent & lattice-order reasoning:**
   - Propositional/order-theoretic proof trees (e.g., Heyting/Boolean or poset-transitivity / modus-ponens / implication-introduction drags) where dragging a hypothesis onto a matching premise discharges or combines it, contrasting **reversible** invertible rules against **irreversible** weakening/disjunction-choice steps that can create proof dead ends.

3. **World 3 — Geometric / combinatorial cut-and-rearrange visual proof construction:**
   - Interactive area-dissection or finite-graph/diagram rewrite proofs (e.g., dragging algebraic rectangle tiles or local braid/string subwords to normalize a target identity), where valid `D2` drops preserve total area / boundary type ambiently and every completed rearrangement emits an exact bijective / equational proof certificate.

4. **World 4 — Blind post-freeze deductive calculus:**
   - Freeze the compiler, target-separation analyzer, HTML/SVG `D2` generator, and isolated proof checker under a SHA-256 manifest *before* selecting and encoding a fresh unseen deductive calculus (e.g., finite group word-cancellation / commutator calculus, relational-algebra / functional-dependency Armstrong axioms, or fraction/matrix-row-operation Gaussian elimination with nonzero-pivot guards). Run unchanged and record completeness, soundness, branching bounds, and honest boundaries.

---

## 4. Deliverables and Completion Conditions

1. `Q71-resolution.md`, `PROOFS.md` (soundness of guarded drop-target compilation, completeness/obstruction proofs per fragment, reversibility vs. dead-end theorems, and target-separation guarantees), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable compiler + isolated standalone proof checker (`python3 -I checker.py`, zero sibling imports) independently verifying both (a) that every compiled `D2` target set contains only sound, well-separated legal rules and omits forbidden unguarded moves, and (b) every emitted drag-history proof certificate from initial state to goal.
3. Full unit test suite, forged-proof & illegal-drop-zone injection rejection tests, and a **self-contained offline interactive HTML/SVG proof-by-dragging workbench** supporting actual speculative-target dragging across all controls and the blind holdout (verified via Node.js automated drag-proof replay tests matching the isolated Python checker).
4. **Completion condition:** Closed once all mathematical proofs, soundness/completeness/guard tests, Node drag-proof replay tests, mutation rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze calculus are independently verified.
