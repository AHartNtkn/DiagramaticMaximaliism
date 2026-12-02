# Q102-request-01 · Symbolic and Continuous Fixed-Candidate Auditing & Automatic Premise-Driven Free Visual-Proof Synthesis

**Question ID:** `Q102`  
**Dispatch ID:** `Q102-request-01`  
**Status:** Open (Tier 1 · General Theory Core)  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/docs/framework.md) · [Policy-relative free visual proofs (auditor baseline)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q99.md) · [Manipulative epistemology & fixed-candidate auditing (finite baseline)](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q100.md) · [Free visual-proof schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/tools/engines/free_visual_proofs/SCHEMA.md) · [Fixed-candidate schema](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/tools/engines/candidate_auditor/SCHEMA.md) · [Exact semialgebraic CAD baseline](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q89.md) · [Ordered algebraic fields baseline](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/69e09cd/archive/docs/research/addressed/Q93.md)

---

## 1. Problem and Motivation

Two foundational general-theory capabilities are now established on **finite / axis-aligned rational fragments**, and both hit the exact same continuous/symbolic ceiling:

1. **Fixed-candidate auditing (`candidate_auditor`)** proves the strict four-level interactive epistemic hierarchy ($\mathcal{E}_0 \subsetneq \mathcal{E}_1 \subsetneq \mathcal{E}_2 \subsetneq \mathcal{E}_3$), cross-viewpoint trade-off laws, and 21-coordinate Pareto verdicts—but its executable engine requires **explicit finite state tables** (exhaustive Cartesian axes and $O(|C|^2)$/$O(|C|^3)$ graph passes). A developer building a real continuous geometric diagram (convex hulls, phase portraits, linkages, moving loci, parametric sliders) must currently hand-discretize it into a tiny finite table before the auditor can inspect it.
2. **Free visual proofs (`free_visual_proofs`)** proves policy-relative non-leakage separation from post-hoc answer plots, all-codimension stratum/degeneracy closure, and exact $2^m$ minimal ambient axiom supports—but its executable engine (a) only **audits** a human-supplied proof certificate rather than **synthesizing** a premise-driven free visual proof automatically from a claim + substrate policy, and (b) only partitions **axis-aligned rational product boxes** (honestly returning `INCONCLUSIVE` on curved or irrational-root strata such as $(t^2 - 2)^2 > 0$ or circular/parabolic walls).

**Core question:** Lift both capabilities off finite tables and axis-aligned boxes into **exact symbolic / semialgebraic continuous geometry**:
1. Establish the general theory and exact domain-agnostic **symbolic / continuous fixed-candidate auditor** operating directly on continuous semialgebraic / piecewise-rational candidate diagrams (without manual finite discretization); AND
2. Establish **curved-boundary universal visual-proof certification** (closing irrational-root and nonlinear wall strata via exact rational Sturm/Hermite/discriminant decomposition) together with **automatic premise-driven free visual-proof synthesis** from a claim and declared substrate policy alone.

**Scope discipline (critical):** This is a **general-theory problem** about continuous auditing and automatic free visual-proof synthesis, **not** a monograph on any single branch of mathematics. Specific continuous systems or claims appear strictly as compact, contrasting probes (zero domain-name branching in `engine.py` or `checker.py`). If any conjectured general synthesis or continuous-auditing completeness claim is undecidable or false, **prove the sharp impossibility boundary and certify the exact decidable/complete fragment**.

---

## 2. Formal Requirements

1. **General Theory & Symbolic Auditing of Continuous Fixed Candidates:**
   - Formulate a clean, domain-independent **continuous fixed-candidate specification** (`symbolic_candidate/1`) where ambient space $M \subseteq \mathbb{R}^d$, legal locus $C \subseteq M$, native geometric operations, continuous gesture families $\mathcal{G}$ (e.g., parameterized polynomial/piecewise-rational moves or constrained slides along legal fibers), active repair operators $R : M \to C$, linked view projections $\{\pi_k\}$, and visual cues/observations $\{p_j\}$ are specified **symbolically by exact rational polynomials / piecewise-rational maps** (zero floats, zero hand-discretized state tables).
   - **Continuous Epistemic & Wall-Crossing Theorems:**
     - Prove exact symbolic conditions for **continuous accidental-cue refutation** (certifying an explicit exact rational witness trajectory $\gamma : [0,1] \to C$ starting at a cue-true point and reaching a cue-false point while preserving task semantics, vs. certifying **universal cue invariance** across all of $C$ via exact algebraic/cone/Sturm proofs);
     - Prove exact symbolic detection of **codimension-1 qualitative jump strata** $\Sigma_{\mathcal{G}}$ (discriminant / boundary walls where a visual predicate changes sign along a continuous drag) and **continuous branch-memory / hysteresis / loop-holonomy obstructions** separating $\mathcal{E}_1$ from $\mathcal{E}_2$ in the continuum;
     - Prove exact symbolic verification (or minimal rational counterexample witness!) for **continuous multi-view repair–projection commutation** ($\pi_k \circ R = R_k \circ \pi_k$ on $M$, connecting exact curved constraint geometry to product decomposability $C = D \times F$ vs. curved non-commutation defect witnesses);
     - Certify exact symbolic **conditioning / separation / quantization safety** (exact rational bounds or sign-certified margins on continuous loci, separating strictly positive clearance from boundary-touching collapse $\mu = 0$).

2. **Curved-Boundary Universal Visual Proofs & Automatic Premise-Driven Synthesis:**
   - **Curved & Irrational-Root Stratum Closure:** Lift policy-relative universal visual-proof certification beyond axis-aligned rational boxes to **1D and 2D curved semialgebraic parameter/layout strata** using exact rational Sturm/Hermite sign-invariant decomposition and isolating intervals (zero floats!), closing irrational-root boundaries (such as $(t^2 - 2)^2 > 0$ and curved discriminant walls $b^2 - 4ac = 0$) while preserving full all-codimension boundary/degeneracy coverage and complete policy-relative non-leakage separation from post-hoc answer plots.
   - **Automatic Premise-Driven Free Visual-Proof Synthesizer:** Given ONLY a formal claim $\forall \theta \in \Theta,\; \varphi(\theta)$ and a declared geometric substrate policy $K$ (native geometric constructors, ambient axioms $\mathrm{Th}(\mathcal{S})$, and permitted spatial observations $\mathcal{P}$—**no pre-supplied proof certificate or hand-built stratum partition!**):
     - Automatically search/derive a **premise-driven geometric construction** $\rho(\theta)$, the induced **complete all-codimension curved/rational stratum decomposition** of $\Theta$, the **ambient geometric proof** on every stratum, and the **exact minimal ambient axiom support** (`CERTIFIED_FREE_THEOREM`);
     - Or, when the claim fails on a boundary/interior point or exceeds the substrate's ambient strength, automatically synthesize an **exact missing-degeneracy / refutation counter-instance** (`REJECTED_INCOMPLETE_STRATA` / `COUNTEREXAMPLE`) or an **exact substrate-preserving countermodel** (`REJECTED_INSUFFICIENT_SUBSTRATE`);
     - Explicitly prove **sharp completeness vs. undecidability / `INCONCLUSIVE` boundaries** (e.g., bounded-degree rational Positivstellensatz / Sturm-CAD decidable fragment vs. general Hilbert-10 / unbounded-degree limits) so the synthesizer never fabricates proofs or hides incompleteness.

3. **Unified Domain-Agnostic Symbolic Engine & Isolated Verifier (`python3 -I checker.py`):**
   - Build a pure-stdlib Python engine (`engine.py`) and completely standalone verifier (`checker.py`, zero sibling imports, zero floating-point arithmetic, zero `assert` statements, zero domain/probe-name dispatch) supporting both modes under one clean exact algebraic kernel (exact `Fraction` polynomial arithmetic, Sturm/Hermite real-root isolation, rational cone/SOS/Positivstellensatz verification, and exact witness evaluation):
     - **Continuous fixed-candidate audit mode:** Outputs exact verified verdicts on table-freeness/policy compliance, continuous cue invariance vs. concrete witness drag path, codimension-1 wall strata, continuous multi-view repair commutation vs. counterexample state, conditioning/clearance bounds, and non-scalarized Pareto comparison between competing continuous candidates;
     - **Automatic free-proof synthesis & verification mode:** Takes claim + substrate policy alone, derives the full universal proof certificate (or countermodel/counterexample), and verifies it independently via `python3 -I checker.py` (identical under `-I -O`).

---

## 3. Contrasting Continuous Probes, Blind Holdout & Adversarial Forgeries

- Exercise the *same* non-branching engine across at least **five compact, contrasting continuous probes**:
  1. **Continuous fixed-candidate with a subtle accidental cue** (true on an open line/slice, broken by a certified exact rational continuous drag curve inside $C$) vs. a **genuinely invariant cue** proved across all of $C$;
  2. **Curved multi-view repair commutation vs. non-commutation probe** (separating a product-decomposable continuous locus $C = D \times F$ where repair commutes from a curved locus—e.g. circle/parabola/oblique constraint—with an exact rational non-commutation witness state, plus conditioning/clearance Pareto comparison);
  3. **Irrational-root & curved-wall universal visual proof** (including $(t^2 - 2)^2 > 0$ or a curved discriminant boundary where axis-aligned rational boxes fail, certified completely via exact isolating intervals / Sturm-Hermite decomposition);
  4. **Automatic premise-driven synthesis from claim + policy alone** (deriving a certified free visual proof with minimal ambient axiom support on a true claim, rejecting a disguised post-hoc answer plot, and automatically emitting a substrate-preserving countermodel when a required ambient axiom is dropped);
  5. **Continuous codimension-1 bifurcation / wall-crossing & hidden-degeneracy probe** (automatically catching an omitted boundary curve where generic interior instances hold).
- **Pre-commit freeze & blind post-freeze holdout:** Freeze `engine.py`, `checker.py`, `PROOFS.md`, and `SCHEMA.md` via SHA-256 manifest *before* testing on an unseen **blind continuous fixed-candidate pair** (containing planted continuous defects: an accidental cue refutable by a legal continuous drag, a curved repair non-commutation witness, and a boundary clearance collapse) AND an unseen **blind claim + policy** for automatic free visual-proof synthesis (including at least one true curved-stratum claim and one insufficient-substrate or omitted-degeneracy case). Replay unchanged on attempt 1.
- **Adversarial forgery suite:** Verify under isolated `python3 -I` and `python3 -I -O` that `checker.py` rejects illegal continuous drag paths leaving $C$, invalid Sturm/isolating-interval sign claims, bogus SOS/cone identities, fake minimal axiom supports, oracle-leaking post-hoc plots, bogus continuous commutation claims, and tampered Pareto verdicts.

---

## 4. Deliverables & Completion Condition

1. `PROOFS.md` & `Q102-resolution.md` — Complete theory of symbolic/continuous fixed-candidate auditing, curved-boundary universal visual proofs, automatic premise-driven free-proof synthesis, sharp decidability/completeness boundaries, and any prompt refutations/corrections.
2. `SCHEMA.md` — Exact `symbolic_candidate/1` and curved-stratum free-proof synthesis/certificate schemas (zero floats).
3. `engine.py`, `checker.py`, `test_suite.py`, `forgery_suite.py`, `FREEZE.json`, and `holdout/` — Strictly non-mutating test command, independently replayable from an empty directory via `python3 -I checker.py`.
4. **Completion condition:** Cleanly lifts both fixed-candidate auditing and policy-relative free visual proofs from finite tables / axis-aligned boxes into exact continuous/curved semialgebraic geometry—verified across contrasting probes, adversarial forgeries, and attempt-1 blind holdouts.
