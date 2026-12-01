# Q66-request-01 · Linked Tree–Polytope Synthesis and Bifurcation Geometry for Strategic Games

**Question ID:** `Q66`  
**Dispatch ID:** `Q66-request-01`  
**Status:** Open (Tier 2 · Valuable Expansion)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial & manipulative review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Twelve test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md)

---

## 1. Problem and Motivation

Strategic and extensive-form games sit at an unaddressed mathematical crossroads of **discrete combinatorial trees** (sequential moves and imperfect-information sets), **exact convex polyhedral geometry** (mixed-strategy simplices, best-response upper envelopes, and correlated-equilibrium polytopes), and **continuous qualitative bifurcations** (perturbing a payoff entry and watching Nash equilibria appear, merge, split, or jump across strategies).

Standard presentations fragment these worlds completely: game trees hide mixed equilibria and best-response geometry; payoff matrices hide sequential time, subgame perfection, and convex envelopes; and static equilibria hide how sensitive a strategic regime is to payoff perturbations.

**Core question:** Build a rigorous mathematical framework, exact rational synthesis engine, and isolated checker that takes a raw finite game specification (extensive-form tree with information sets, or normal-form rational payoff tensors—with opaque labels) and automatically derives:
1. **Synchronized multi-kind views** linking (a) the extensive-form tree (absorbing time order and information-set indistinguishability), (b) the reduced strategic normal form, (c) **best-response upper-envelope / subdivision polytopes** (making dominated strategies and mixed Nash fixed points visually immediate), and (d) the **correlated-equilibrium polytope** (a single convex polytope containing the convex hull of Nash equilibria—and strictly larger on games like Chicken/Hawk–Dove!),
2. **Exact law-absorption ledgers (`Q56`)** certifying which game-theoretic laws are geometrically absorbed by each view (e.g., strictly dominated strategies lie strictly below the best-response upper envelope; correlated equilibrium incentive-compatibility inequalities define linear halfspaces whose intersection is convex; Nash equilibria are intersections of complementary best-response facets and need *not* form a convex set),
3. **Exact payoff-perturbation bifurcation strata $\Sigma_{\mathcal{G}}$ (`Q58`)**: given a parameterized payoff handle $t \in [a, b]$ (dragging a payoff entry), compute exact rational threshold values in $\Sigma_{\mathcal{G}}$ where the support set, count, or existence of pure/mixed/subgame-perfect equilibria jumps, and prove whether the gesture exposes unwarranted degeneracy artifacts (e.g., non-generic continuum of equilibria vs. isolated odd-number generic Nash equilibria).

---

## 2. Mandatory Multi-Regime Controls

All calculations must use **exact rational arithmetic** (no floating-point equilibrium solvers) and run through one unforked pipeline:

1. **Control 1 — $2 \times 2$ qualitative regime atlas & payoff drag:** A single parameterized 1-parameter payoff family interpolating continuously across **Prisoner's Dilemma** (unique dominant-strategy pure Nash), **Coordination / Stag Hunt** (2 pure + 1 mixed Nash), **Chicken / Hawk–Dove** (2 asymmetric pure + 1 mixed Nash, plus strict correlated-equilibrium surplus strictly outside $\operatorname{conv}(\text{Nash})$!), and **Matching Pennies** (unique strictly mixed Nash, zero pure Nash). Certify every exact bifurcation point in $\Sigma_{\mathcal{G}}$ along the payoff drag.
2. **Control 2 — $2 \times 3$ / $3 \times 3$ upper-envelope domination & degeneracy control:** A game with a strategy strictly dominated *only* by a mixed strategy (invisible to pairwise pure comparisons, yet visibly buried strictly beneath the upper envelope of opponent best responses!) plus a degenerate knife-edge payoff perturbation where a whole segment of equilibria collapses to a single isolated point under an $\varepsilon$ drag.
3. **Control 3 — Extensive-form imperfect-information synchronization:** Two extensive-form trees with identical underlying decision tree and payoffs that differ **only by one information-set merge** (perfect information with unique subgame-perfect equilibrium via backward induction vs. imperfect information where backward induction breaks and a genuinely mixed equilibrium emerges), automatically deriving the synchronized tree $\leftrightarrow$ reduced normal form $\leftrightarrow$ best-response envelope views and certifying the exact behavioral change.
4. **Control 4 — Blind post-freeze game holdout:** Freeze all code, solvers, polytope/envelope builders, and isolated checker under a SHA-256 manifest *before* encoding a fresh unseen finite game (e.g., a 3-strategy Rock–Paper–Scissors asymmetric perturbation, a small signaling/entry-deterrence extensive-form game, or a $2 \times 2 \times 2$ 3-player game). Run unchanged and record all derived views, certificates, and honest boundaries.

---

## 3. Deliverables and Completion Conditions

1. `Q66-resolution.md`, `PROOFS.md` (exact proofs of upper-envelope domination absorption, correlated-polytope convexity vs. Nash non-convexity, exact rational support-enumeration / vertex-enumeration soundness, and bifurcation-stratum completeness on 1-parameter rational payoff families), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable exact-rational synthesizer + isolated standalone checker (`python3 -I checker.py`, zero sibling imports) independently verifying extensive-to-strategic reductions, pure/mixed/subgame-perfect Nash witnesses, correlated-equilibrium polytope vertices and strict welfare separation witnesses, upper-envelope domination certificates, and exact rational bifurcation points in $\Sigma_{\mathcal{G}}$.
3. Full unit test suite, forged-equilibrium / fake-domination / wrong-bifurcation rejection tests, parallel spatial vs. matrix-table Pareto comparisons (`Q58`), and a **self-contained offline interactive HTML/SVG explorer** supporting live payoff-slider dragging across $\Sigma_{\mathcal{G}}$ with synchronized tree, best-response envelope, and correlated-polytope panes (tested in Node.js for exact agreement with the rational certificates).
4. **Completion condition:** Closed once all mathematical proofs, unit + Node interactive-agreement tests, mutation rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze game holdout are independently verified.
