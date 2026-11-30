# Q63-request-01 · Semantic vs. Incidental Crossings, Curvature, and Ambient Topological Realizability

**Question ID:** `Q63`  
**Dispatch ID:** `Q63-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial quality review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Diagram quality guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/diagram-quality.md) · [Twelve test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md)

---

## 1. Problem and Motivation

Our closed diagram-quality and synthesis engines (`Q55-02`, `Q58`) treat planar crossings and non-straight curves almost exclusively as **incidental visual defects to minimize** (`crossings = 0` is better). Yet across real mathematics, crossings, curvature, and ambient surface genus play two fundamentally opposite roles:

1. **Semantic crossings & isotopy absorption (Braids, Knots, and Symmetric/Braided Monoidal Calculi):** In an Artin braid group $B_n$ or knot projection, an over/under crossing *is* a mathematical generator ($\sigma_i$ vs. $\sigma_i^{-1}$), planar ambient isotopy automatically absorbs the far-commutativity relation $\sigma_i \sigma_j = \sigma_j \sigma_i$ ($|i-j| \ge 2$), while Reidemeister II ($\sigma_i \sigma_i^{-1} = 1$) and Reidemeister III ($\sigma_i \sigma_{i+1} \sigma_i = \sigma_{i+1} \sigma_i \sigma_{i+1}$) are local topological rewrites ($\mathsf{L}$ in Q56's hierarchy). Counting crossings as "defects" here is mathematically backwards.
2. **Unavoidable geometric curvature & realizability trade-offs (Finite Projective Planes & Non-Planar Graphs):** By the Sylvester–Gallai theorem, the 7-point, 7-line **Fano plane** $\mathrm{PG}(2,2)$ admits *no* straight-line Euclidean realization in $\mathbb{R}^2$. Its canonical drawing uses 6 straight segments and **1 circle** (breaking full $\mathrm{GL}_3(\mathbb{F}_2)$ symmetry by singling out one curved line), whereas its bipartite Levi graph (the 14-vertex Heawood graph) embeds with **zero crossings on the torus** (genus 1) and preserves bipartite incidence cleanly while losing visual collinearity.

**Core question:** Extend the law-absorption (`Q56`) and parallel-spatial-quality (`Q58`) frameworks—both theoretically and with an executable analyzer/synthesizer—to rigorously distinguish **semantic crossings/curvature** from **incidental crossings/curvature**, certify geometric realizability obstructions (like Sylvester–Gallai and Kuratowski/genus bounds), and compare competing ambient media ($\mathbb{R}^2$ straight-line, $\mathbb{R}^2$ pseudoline/circle, $\mathbb{R}^2$ over/under strand projections, higher-genus surfaces $S_g$, and $\mathbb{R}^3$) on an exact Pareto basis.

---

## 2. Formal Requirements

1. **Semantic vs. incidental feature classification:** Given a presentation/structure $M$, a rendering medium $\mathcal{M}$ (with declared ambient isotopy/symmetry group $G_{\mathcal{M}}$), and a decoding map $d$, give a presentation-invariant formal definition separating:
   - **Semantic crossings / curvature / genus** (features whose removal or sign-flip alters the decoded mathematical object $d(x)$ or breaks an absorbed law),
   - **Forced incidental artifacts** (non-semantic crossings or curved lines forced by an exact topological/geometric obstruction in $\mathcal{M}$, such as non-planarity or Sylvester–Gallai, removable only by changing medium $\mathcal{M} \to \mathcal{M}'$), and
   - **Eliminable incidental artifacts** (crossings or bends removable by a legal layout move within $\mathcal{M}$).
   Prove exact invariance and sharp separation theorems relating this partition to Q56's $\mathsf{A}/\mathsf{L}/\mathsf{E}/\mathsf{U}$ tiers and Q58's Universal/Discriminative/Incidental warrant classes.

2. **Exact realizability & obstruction certifiers:** Derive and implement exact (zero floating-point heuristics) certifiers for:
   - **Straight-line realizability obstruction** on finite incidence geometries (certifying via oriented-matroid / Sylvester–Gallai / rank-sign proofs why $\mathrm{PG}(2,2)$ cannot be drawn with 7 straight lines in $\mathbb{R}^2$, while Pappus / Desargues configurations admit explicit rational straight-line coordinates),
   - **Braid/isotopy law-absorption ledgers** distinguishing planar isotopy ($\mathsf{A}$: far commutativity), local Reidemeister rewrites ($\mathsf{L}$: R2/R3 and Artin braid relations), and external invariants ($\mathsf{E}$: writhe, linking number, Burau/Alexander or Garside normal form),
   - **Surface-genus / crossing-number trade-offs** comparing planar crossing-minimized drawings vs. crossing-free torus embeddings ($K_5, K_{3,3}$, Heawood/Fano Levi graph, Möbius–Kantor).

3. **Pareto medium comparison:** Compare competing realizations of the same subject across media without collapsing to a scalar score—explicitly measuring absorbed laws, semantic vs. forced-incidental vs. eliminable crossings/curves, preserved automorphism subgroup $\operatorname{Aut}_{\mathrm{vis}}(V) \le \operatorname{Aut}(M)$, and parallel spatial query costs (`Q58`).

---

## 3. Mandatory Controls

1. **World 1 — Braid & knot diagrams:** $B_3$ and $B_4$ braid words (contrasting far-commutativity absorbed by planar isotopy against R2/R3 local moves and non-braid symmetric permutations $S_3, S_4$ where over/under crossing distinction collapses to an incidental swap).
2. **World 2 — Finite projective & affine incidence geometries:** Fano plane $\mathrm{PG}(2,2)$ (6-lines+circle vs. Levi/Heawood planar vs. torus embedding), affine plane $\mathrm{AG}(2,3)$ (9 points, 12 lines — also non-realizable with straight lines in $\mathbb{R}^2$), and a realizable control (Pappus configuration $9_3$ or Desargues $10_3$ with exact rational coordinates!).
3. **World 3 — Non-planar graphs & proof-surface topology:** $K_{3,3}$ and $K_5$ (forced planar crossing = 1 vs. crossing-free torus realization) contrasted with planar $K_4$ (eliminable crossing = 1 vs. planar crossing-free realization).
4. **World 4 — Blind post-freeze transfer:** Freeze the analyzer/synthesizer/checker under a SHA-256 manifest *before* testing an unseen incidence or topological structure (e.g., the Petersen graph, the Möbius–Kantor $8_3$ configuration, or a 4-strand torus link / virtual braid). Record all certified classifications, obstructions, and honest boundaries.

---

## 4. Deliverables and Completion Conditions

1. `Q63-resolution.md`, `PROOFS.md`, `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable analyzer/synthesizer + isolated standalone checker (`python3 -I checker.py`, zero sibling imports) verifying crossing/curvature classifications, straight-line realizability certificates and Sylvester–Gallai obstructions, isotopy/Reidemeister law-absorption ledgers, symmetry preservation, and medium Pareto comparisons.
3. Full unit test suite, forged-certificate rejection tests, and an offline interactive HTML/SVG comparison gallery showing side-by-side competing media (e.g., Fano 6+1 vs. Heawood torus, braid vs. permutation crossings).
4. **Completion condition:** Closed once all mathematical theorems, obstruction proofs, unit tests, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze transfer are independently reproduced.
