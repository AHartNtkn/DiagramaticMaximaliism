# Q112-request-01 · Unified Cross-Stage Compositional Semantics (Carrier Discovery, Visual Proof & Interactive Repair)

- **Question ID:** `Q112`
- **Dispatch ID:** `Q112-request-01`
- **Pinned repository state:** [`d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/docs/framework.md)), three major pillars now exist as strong, independently verified theories—yet they still operate in **three separate formalisms**:

1. **Carrier discovery & task-conditioned medium selection** ([`compositional_carriers`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/compositional_carriers), [`task_carrier_synthesis`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/task_carrier_synthesis)): maps an opaque subject + task to a law-absorbing geometric carrier with exact read cost $C_{\mathcal{P}}$.
2. **Premise-driven visual proof synthesis** ([`multistep_visual_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/multistep_visual_proofs), [`guarded_3d_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/guarded_3d_proofs)): derives ambient visual proofs and minimal ambient-axiom supports from premises alone.
3. **Interactive auditing & automated defect repair** ([`candidate_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/candidate_auditor), [`interactive_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/interactive_repair), [`nonlinear_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/nonlinear_repair)): diagnoses and repairs defective gestures, cues, linked views, and chart margins.

**The missing general-theory bridge:** Today, there is **no unified mathematical theory of cross-stage composition** governing what survives and what breaks when these three stages are chained together! Does repairing a defective interactive chart preserve the discovered carrier's Tier-$\mathsf{A}$ law absorption and minimal reader cost $C_{\mathcal{P}}$? Does enriching a linked view or inserting a jump cut invalidate an ambient visual proof's minimal support? Can a carrier that is Pareto-optimal in Stage 1 be *unrepairable* in Stage 3 while a sub-optimal Stage-1 carrier repairs cleanly?

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic **unified cross-stage compositional semantics** connecting **(I) Carrier Realization**, **(II) Ambient Visual Proof**, and **(III) Interactive Manipulation & Repair** inside one shared mathematical IR—characterizing exact **preservation laws**, sharp **cross-stage interference / non-separability theorems**, and **joint end-to-end synthesis**.

### Part A — Exact Preservation, Non-Separability & Composition Theorems

1. **Unified Cross-Stage Diagrammatic IR & Semantic Morphisms:**
   - Define a single minimal, mathematically rigorous object—a **Certified Diagrammatic System** $\mathcal{D} = (\mathcal{S}, \Phi, \Pi, \mathcal{I}, \mathcal{T})$ unifying:
     - Subject & task $(\mathcal{S}, T, \mathcal{P})$,
     - Carrier embedding $\Phi$ (ambient medium, absorbed laws $\mathsf{A}/\mathsf{L}/\mathsf{E}/\mathsf{U}$, dimension, read cost $C_{\mathcal{P}}$),
     - Proof layer $\Pi$ (premise-driven derivations / ambient free theorems and their minimal ambient-axiom supports),
     - Interactive layer $\mathcal{I}$ (ambient/legal states, gestures $\mathcal{G}$, retraction/repair $R$, linked views $\pi_i$, cues, quantizer/viewport, epistemic levels $\mathcal{E}_0..\mathcal{E}_3$).
   - Define exact **stage-preserving transformations** (chart rescalings, view enrichments, cue strengthenings, retraction changes, quotient compressions, and proof-lifting transforms) as typed morphisms on $\mathcal{D}$.

2. **Exact Cross-Stage Preservation Theorems:**
   - Prove sharp necessary and sufficient conditions under which:
     - **(a) Repair preserves carrier laws & read cost:** Characterize when an interactive repair morphism (chart affine preconditioner, view enrichment, cue repair, or retraction modification) preserves Tier-$\mathsf{A}$ law absorption, table-freeness, and exact adaptive read cost $C_{\mathcal{P}}$ (and identify the exact invariant group of repairs that act trivially on carrier absorption vs. repairs that alter it);
     - **(b) Carrier refinement/quotient preserves visual-proof warrant:** Characterize when compressing a carrier via a task/structural quotient $\theta$ or embedding lift $\Phi \mapsto \Phi'$ preserves a premise-driven visual proof's soundness and minimal axiom support antichains;
     - **(c) Proof-to-Interaction compilation soundness:** Characterize when a premise-driven visual proof DAG compiles into a sound interactive proof-by-dragging system whose gestures expose no accidental cues and preserve every proof invariant at Tier-$\mathsf{A}$ or Tier-$\mathsf{L}$.

3. **Strict Cross-Stage Non-Separability (Interference) Theorems:**
   - Prove **three sharp impossibility / non-separability witnesses** demonstrating that greedy sequential staging (`best Carrier -> best Proof -> best Repair`) provably fails in general:
     - **(a) Carrier-vs.-Repair conflict:** Construct a minimal specification whose unique minimum-dimension / lowest-cost Stage-1 carrier $\Phi^*$ admits *no* commuting linked-view repair or collision-free viewport repair in Stage 3, whereas a strictly higher-dimension (Stage-1 dominated!) carrier $\Phi'$ repairs cleanly with zero defects;
     - **(b) Repair-vs.-Proof / Law-Tier conflict:** Construct a witness where an otherwise valid Stage-3 interactive repair (e.g., modifying retraction $R$, collapsing a viewport scale, or introducing a jump cut) destroys a Stage-2 ambient free theorem or downgrades a Tier-$\mathsf{A}$ absorbed law to Tier-$\mathsf{E}$;
     - **(c) Proof-vs.-Read-Cost conflict:** Construct a witness where upgrading a carrier to make a target claim an ambient free theorem strictly increases reader primitive read cost $C_{\mathcal{P}}$ or breaks a secondary modality kernel $\ker O \subseteq \ker T$, proving an irreducible 3-stage Pareto trade-off.

### Part B — Executable Unified Cross-Stage Composer, Optimizer & Independent Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational/integer arithmetic (zero floats, zero domain-name branching):

1. **Input:** A unified cross-stage specification declaring a subject, task/modality profile, target claim(s)/proof policy, and interactive contract (gestures, views, cues, viewport/grid) — with zero pre-selected stage winners.
2. **Output:**
   - Side-by-side comparison of **greedy sequential staging** (`Stage 1 -> Stage 2 -> Stage 3`) vs. **joint cross-stage synthesis**;
   - Exact **cross-stage preservation ledger** recording for every candidate transform which carrier laws, proof supports, read costs $C_{\mathcal{P}}$, and interactive invariants are preserved vs. broken;
   - Exact **joint non-scalarized Pareto frontier** across all three stages (`dimension`, `absorbed_laws`, `proof_status / support_size`, `C_P`, `interactive_defects`, `epistemic_classes`, `grid_margin`), plus exact non-separability / impossibility witnesses whenever no defect-free joint system exists.
3. **Independent checker:** Verifies every cross-stage preservation claim, every broken-invariant witness, every greedy-vs.-joint separation, every joint Pareto dominance verdict, and every obstruction certificate from the raw unified input without importing synthesis logic.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Clean preservation pipeline:** A subject where a discovered carrier, its ambient proof, and an automated interactive repair compose cleanly with certified preservation of every law tier, proof support, and read cost $C_{\mathcal{P}}$.
2. **Carrier-vs.-Repair non-separability:** Greedy Stage-1 carrier selection picks a carrier that is provably obstructed in Stage 3, while joint synthesis selects a Stage-1-dominated carrier that achieves zero interactive defects.
3. **Repair-vs.-Proof/Law interference:** A naive interactive repair resolves a view/cue defect while breaking a Stage-2 ambient theorem or downgrading a Tier-$\mathsf{A}$ law—caught by the preservation checker and resolved by joint Pareto selection.
4. **Proof-vs.-Read-Cost trade-off:** Two Pareto-incomparable joint systems trading off ambient free-theorem depth/support against minimum reader primitive cost $C_{\mathcal{P}}$.
5. **Joint infeasibility & renaming-invariance control:** A unified specification where every individual stage is locally feasible yet the joint 3-stage contract is provably impossible (exact cross-stage conflict core), plus randomized identifier renaming invariance checks.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact proofs, clean code, and thorough unit/property tests.
- **No domain branching:** The engine and checker must operate solely on the unified structural/logical/interactive IR—never on domain names.
- **Honest scope boundaries:** State explicitly which cross-stage preservation and joint synthesis classes are decided completely vs. where unbounded multi-stage optimization hits NP-hardness or undecidability.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting the unified cross-stage IR and certificate formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact arithmetic and zero floats.
