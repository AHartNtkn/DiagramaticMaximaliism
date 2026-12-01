# Q64-request-01 · Coupled Multi-Object Dualities, Galois Correspondences, and Cross-Kind Synchronization

**Question ID:** `Q64`  
**Dispatch ID:** `Q64-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Q55 Round 02 review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q55.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 spatial-quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Twelve test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md)

---

## 1. Problem and Motivation

Most deep mathematical subjects are not single-sorted algebras; they consist of **two or more coupled object kinds linked by an order-reversing duality or adjoint correspondence**, where understanding requires moving back and forth across kinds simultaneously:
- **Galois theory** ($\mathbb{Q}(\sqrt{2},\sqrt{3})/\mathbb{Q}$ with group $V_4$ and $\mathbb{Q}(\sqrt[3]{2},\omega)/\mathbb{Q}$ with group $S_3$): roots, intermediate subfields, automorphism subgroups, normal vs. non-normal subgroups/extensions, and polynomial factorizations—all governed by the fixed-point incidence between elements and automorphisms.
- **Finite group representation theory** ($S_3$, $D_4$): conjugacy classes $\leftrightarrow$ irreducible characters, row/column Schur orthogonality, Maschke decomposition into isotypic components, and induction/restriction Frobenius reciprocity between $G$ and subgroups $H \le G$.
- **Finite topology / Alexandrov duality & Formal Concept Analysis**: points $\leftrightarrow$ open sets $\leftrightarrow$ closed sets $\leftrightarrow$ specialization poset, plus continuous-map preimages.

Textbooks routinely draw disconnected static Hasse skeletons or opaque character grids and retreat to symbolic computation for normality, conjugation, orthogonality, and induction/restriction.

**Core question:** Develop a uniform mathematical framework and executable multi-kind synthesizer/checker that starts from **raw opaque multi-sorted incidence/action/pairing tables** (no domain tags) and automatically:
1. **Derives the exact Galois connection / adjoint duality** between object kinds (closure operators, antitone lattice isomorphism, dual orthogonality/pairing structure),
2. **Certifies intrinsic vs. symmetry-breaking features** (e.g., automatically separating normal/characteristic subobjects—invariant under conjugation/automorphism—from non-normal ones like $\mathbb{Q}(\sqrt[3]{2})$, or basis-invariant character projections from arbitrary matrix coordinates),
3. **Synthesizes synchronized dual-pane views** with machine-checkable law-absorption ledgers (`Q56`) and parallel spatial comparisons (`Q58`), proving which cross-kind laws (order reversal, normality = symmetry-invariance of the dual pane, orthogonality, adjointness $\langle \operatorname{Ind}_H^G \chi, \psi \rangle_G = \langle \chi, \operatorname{Res}_H^G \psi \rangle_H$) become visually immediate, and
4. **Certifies cross-pane synchronization under edits/quotients** (selecting a subgroup/subfield or restricting to $H \le G$ updates the dual pane deterministically with exact witness verification).

---

## 2. Mandatory Multi-World Controls

One unforked tag-free multi-kind engine (zero domain-name branching, full identifier-relabelling invariance) must run across all three contrasting duality worlds plus a blind post-freeze 4th duality:

1. **World 1 — Small Galois extensions (Abelian vs. Non-Abelian):**
   - **Controls:** (a) Biquadratic $V_4$ extension ($\mathbb{Q}(\sqrt{2},\sqrt{3})/\mathbb{Q}$: every intermediate subfield normal); (b) Splitting field of $x^3 - 2$ with Galois group $S_3$ ($\mathbb{Q}(\sqrt[3]{2},\omega)/\mathbb{Q}$: 3 conjugate non-normal cubic subfields vs. 1 unique normal quadratic subfield $\mathbb{Q}(\omega)$), encoded strictly via finite fixed-point / root-action / basis-closure tables with opaque IDs.
   - **Required derivations:** recover the exact antitone correspondence between closed subobject lattices, automatically separate normal (conjugation-fixed) from non-normal conjugate orbits, and render synchronized root-permutation $\leftrightarrow$ subgroup $\leftrightarrow$ subfield views where normality is visually absorbed as symmetry invariance.

2. **World 2 — Finite group character duality & Frobenius reciprocity:**
   - **Controls:** $S_3$ (3 classes, 3 irreps) and $D_4$ (5 classes, 5 irreps), plus subgroup restriction/induction maps from $C_2, C_3 \le S_3$ and $C_4 \le D_4$, supplied as exact rational/cyclotomic pairing tables and class-size weights (no representation-theory labels).
   - **Required derivations:** automatically certify weighted row/column orthogonality (dual Gram geometry), derive a geometric orthogonal-projection view (decomposing regular/permutation characters into irreps as exact Euclidean projections rather than opaque arithmetic tables), and synthesize synchronized induction/restriction bipartite adjoint views certifying Frobenius reciprocity.

3. **World 3 — Finite topological / order duality:**
   - **Controls:** 4-point finite circle $S^1$ vs. 4-point contractible path topology, supplied as raw `(point, subset)` incidence tables plus a map $f: X \to Y$ (one continuous, one discontinuous).
   - **Required derivations:** automatically derive the open/closed duality, specialization poset, and synchronized preimage check certifying continuity iff order-preservation.

4. **World 4 — Blind post-freeze duality transfer:**
   - Freeze the entire engine, duality detectors, carrier builders, and isolated checker under a SHA-256 manifest *before* selecting and encoding a fresh unseen duality (e.g., the Galois group $Q_8$ or $D_4$ acting on a finite set, a finite projective plane point–line duality / polarity, or a formal concept / rough-set approximation duality). Record all synthesized dual views, certificates, and honest boundaries.

---

## 3. Deliverables and Completion Conditions

1. `Q64-resolution.md`, `PROOFS.md` (universal soundness proofs for derived Galois connections, normality/symmetry-invariance absorption, and dual orthogonality projections), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable pure-Python (stdlib-only preferred; exact rational/algebraic arithmetic) multi-kind synthesizer + isolated standalone checker (`python3 -I checker.py`, zero sibling imports) verifying raw inputs, derived dual lattices/pairings, synchronization maps, law-absorption ledgers, and parallel spatial Pareto comparisons.
3. Full unit test suite, relabelling-invariance tests, single-edit sensitivity tests (breaking normality, orthogonality, or continuity), forged-certificate rejection tests, and an offline interactive HTML/SVG dual-pane gallery.
4. **Completion condition:** Closed once all mathematical proofs, unit/sensitivity/forgery tests, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze duality transfer are independently verified.
