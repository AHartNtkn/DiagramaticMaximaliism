# Q103-request-01 · Certified Interactive Diagram Synthesis & Automated Defect Repair

- **Question ID:** `Q103`
- **Dispatch ID:** `Q103-request-01`
- **Pinned repository state:** [`7b30325`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/docs/framework.md)), two major capabilities now exist independently:

1. **Static carrier discovery** ([`carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/carrier_discovery), [`multipoint_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/multipoint_carrier_discovery)): derives law-absorbing geometric/combinatorial embeddings from opaque finite structures, but produces *static* embeddings with no gestures, linked views, or repairs.
2. **Fixed-candidate interactive auditing** ([`candidate_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/candidate_auditor), [`symbolic_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/7b30325/tools/engines/symbolic_auditor), [`tools/audit.py`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/audit.py)): audits a *hand-supplied* finite or semialgebraic interactive diagram and diagnoses concrete defects—unwarranted visual cues with refutation drag paths, non-commuting linked-view repairs ($\pi \circ R \neq r \circ \pi$), inadequate coarse/grid quantizers, and unsupported laws—but cannot synthesize or repair them.

**The missing general-theory bridge:** Given a defective interactive diagram (or a declarative specification of legal states $C \subseteq M$, task $T$, and linked views $\pi_i$), when can the theory **automatically synthesize a Pareto-dominating lawful repair**—and when does an exact mathematical obstruction prove that **no cost-free repair exists** without sacrificing another axis (absorbed laws, epistemic distinguishability $\mathcal{E}_0 \subsetneq \mathcal{E}_1 \subsetneq \mathcal{E}_2 \subsetneq \mathcal{E}_3$, or geometric dimension)?

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **certified interactive diagram synthesis and automated defect repair**, covering both **exact finite** interactive candidates (ambient $M$, legal $C \subseteq M$, task $T$, observation $O$, cues $p$, gestures $\mathcal{G}$, global repair $R: M \to C$, linked views $\pi_i$, view repairs $r_i$, and display quantizer $q$) and **exact rational piecewise-linear / semialgebraic continuous** candidates where decidable.

### Part A — Sharp Characterization & Obstruction Theorems

Prove exact existence, minimality, and impossibility/trade-off theorems for each of the four fundamental interactive repair operators (and their joint coupling):

1. **Multi-view repair commutation & minimal view enrichment:**
   - Given a global retraction $R: M \to C$ and view projection $\pi: M \to V$, characterize *exactly* when a commuting view retraction $r: \pi(M) \to \pi(C)$ satisfying $\pi \circ R = r \circ \pi$ exists (fiber-constancy of $\pi \circ R$ on $\pi$-fibers).
   - When $\pi \circ R$ fails to factor through $\pi$, characterize the **coarsest auxiliary coordinate / state enrichment** $\tilde{\pi} = (\pi, h)$ restoring exact commutation (showing how the minimal enrichment is determined by the coequalizer / kernel refinement $\ker(\pi) \cap \ker(\pi \circ R)$), AND characterize when modifying $R$ (within the space of valid retractions preserving a target law set $\mathcal{L}$) restores commutation without enlarging $\pi$—versus sharp obstructions where *no* legal retraction $R'$ commutes with $\pi$ (e.g., topological/combinatorial retraction obstructions or conflicting coupled views $\pi_1, \pi_2$).
2. **Semantic cue repair without loss of discriminativity:**
   - Given an unwarranted visual cue $p$ (so $C \cap p \not\subseteq \text{meaning}$), characterize the lattice of **exact semantic repairs** (strengthening $p \mapsto p' \subseteq p$ vs. replacing $p$ inside an observable vocabulary $\mathcal{O}$): when does an observable, semantically warranted, task-discriminative replacement $p^*$ exist, when is it unique up to equivalence on $C$, and when does an observation-kernel collision ($\ker O \not\subseteq \ker \text{meaning}$) force an unavoidable trade-off between cue warrant and observation simplicity?
3. **Chart rescaling & quantizer-collision repair:**
   - Given displayed geometry $g: C \to \mathbb{Q}^d$ and a grid/quantizer step $h > 0$ with task-distinct snapping collisions, characterize exact lawful affine chart preconditioners $A \cdot g + b$ (or minimal viewport/dimension lifts) that eliminate all task-distinct quantizer collisions while maximizing exact rational `grid_margin` and `task_radius` within a declared viewport $[L, U]^d$—and prove exact packing/Pigeonhole obstructions when the viewport and grid cannot accommodate all task classes at dimension $d$.
4. **Joint synthesis & non-collapse of multi-defect repair:**
   - Prove that local single-defect repairs do **not** always commute or compose without conflict: construct a minimal explicit witness where repairing defect $A$ (e.g., modifying global repair $R$ to commute with view $\pi_1$) breaks defect $B$ (violates a law tier, breaks commutation with view $\pi_2$, or collapses Voronoi/drag margin), proving that joint repair synthesis must operate on the **exact non-scalarized Pareto frontier** rather than greedy sequential patching.
   - Prove at least one clean **joint synthesis theorem** from specification alone: given $(M, C, T, \{\pi_i\})$ in an exact finite or rational polyhedral/semilinear class, derive a lawful $(R, \{r_i\}, \mathcal{G}, g)$ jointly (or emit an exact obstruction).

### Part B — Executable Domain-Agnostic Repair & Synthesis Engine

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational arithmetic (no floats in exact proofs/comparisons, no domain-name branching):

1. **Input:** Either (a) a defective interactive candidate specification (compatible with or cleanly lowering to [`tools/engines/candidate_auditor/SCHEMA.md`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/engines/candidate_auditor/SCHEMA.md) and/or a rational piecewise-linear continuous candidate), or (b) a blank-page synthesis specification $(M, C, T, \{\pi_i\}, \text{laws}, \text{grid}, \text{viewport})$.
2. **Output:**
   - Exact diagnosis of every violated interactive property (unwarranted cues, non-commuting views, inadequate quantizers, broken retractions/laws);
   - A **Pareto frontier of repaired/synthesized candidates**, each paired with its exact before-vs.-after coordinate improvement vector (proving strict Pareto dominance when a cost-free repair exists, or Pareto incomparability when every repair trades off against another axis);
   - When no cost-free repair exists inside the declared contract, an **exact mathematical obstruction witness** (e.g., fiber-collision witness pair proving no $r$ exists for fixed $(R,\pi)$, viewport-packing bound proving no collision-free rescaling fits in $[L,U]^d$, or non-existence of any valid commuting retraction $R'$).
3. **Mathematical checker:** Independently checks every emitted repaired candidate's mathematical correctness (retraction, law tiers, cue warrant, view commutation, quantizer adequacy, Pareto dominance/incomparability) and every emitted obstruction witness.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Convex orbitope hull widget** (cf. [`tools/examples/mixing_hull_audit.json`](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/7b30325/tools/examples/mixing_hull_audit.json)): simultaneously repairs all three realistic defects (unwarranted half-space cue, non-commuting summary-pane repair, half-scale grid collision) into a strictly Pareto-dominating sound widget.
2. **Fiber-obstructed view repair**: a finite/polyhedral system where $\pi \circ R$ fails to factor through $\pi$, demonstrating BOTH minimal view enrichment $\tilde{\pi} = (\pi, h)$ and an alternative retraction $R'$ (incomparable on the Pareto frontier).
3. **Coupled two-view conflict**: a witness where repairing view $\pi_1$ via $R$ conflicts with view $\pi_2$, proving that greedy repair fails and emitting the exact obstruction / Pareto trade-off.
4. **Continuous rational piecewise-linear linked-view widget**: exact continuous repair commutation & affine rescaling over a rational polytope (no finite-grid discretization).
5. **Viewport-packing / observation-kernel impossibility control**: a provably unrepairable candidate under fixed viewport/observation constraints where the engine must emit an exact mathematical obstruction rather than fabricating a false repair.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact rational/symbolic proofs, clean code, and thorough unit/property tests verifying mathematical correctness and edge cases.
- **No domain branching:** The engine must operate solely on structural/algebraic/logical inputs; renaming IDs or permuting coordinates must not alter mathematical verdicts.
- **Honest scope boundaries:** State explicitly which repair problems are decided exactly vs. where general nonlinear/unbounded synthesis hits decidability or complexity limits.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact rational arithmetic and zero floats.
