# Q108-request-01 · Task-Conditioned Carrier Synthesis & Reader-Driven Medium Selection

- **Question ID:** `Q108`
- **Dispatch ID:** `Q108-request-01`
- **Pinned repository state:** [`b70a763`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b70a763/docs/framework.md)), the design problem always begins with **both** a mathematical subject $\mathcal{S}$ **and** what a reader needs to see, compare, prove, or manipulate (a task $T$ under declared visual/perceptual/interactive primitives $\mathcal{P}$ and reader observation channel $O$). Yet today, the theory splits into two disconnected halves:

1. **Task-blind carrier discovery** ([`algebraic_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/algebraic_carrier_discovery), [`multipoint_carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/multipoint_carrier_discovery), [`carrier_discovery`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/carrier_discovery)): derives faithful carriers from an opaque subject $\mathcal{S}$, optimizing structural law absorption and dimension without knowing what task $T$ or reader primitives $\mathcal{P}$ will be used.
2. **Fixed-candidate perceptual & modality auditing** ([`spatial_quality`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/spatial_quality), [`multimodal_access`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/multimodal_access), [`candidate_auditor`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/b70a763/tools/engines/candidate_auditor)): evaluates parallel vs. sequential access cost ($C_{\mathcal{P}}$ vs. $C_{\mathrm{seq}}$), observation-kernel adequacy ($\ker O \subseteq \ker T$), and visual cue warrant, but only on a *pre-chosen* candidate diagram.

**The missing general-theory bridge:** Close the feedback loop from **task and reader modality back into carrier synthesis itself**. Given $(\mathcal{S}, T, \mathcal{P}, O)$, how does the task determine the optimal structural quotient and geometric medium, when does changing *only* the task or reader modality on the *exact same* subject force provably incompatible optimal media, and when does a linked multi-view pair strictly dominate every single-view carrier?

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **task-conditioned carrier synthesis and reader-driven medium selection** for opaque finite subjects $\mathcal{S} = (A, \mathcal{F}, \mathcal{R})$, explicit reader tasks $T$ (unary, binary, or $r$-ary queries/classifications/comparisons over $A$), declared carrier families $\mathfrak{M}$ (e.g., Boolean/hypercube, Birkhoff/distributive lattice, affine/coordinate geometry, group/orbit permutation actions, projective/incidence, relational graphs), and declared reader primitive/modality profiles $(\mathcal{P}, O)$.

### Part A — Exact Task-Conditioned Synthesis & Separation Theorems

1. **Syntactic Congruence & Task-Enabled Carrier Compression:**
   - Given a subject $\mathcal{S} = (A, \mathcal{F}, \mathcal{R})$ and a task $T: A^r \to Y$ (alongside an optional set of operations/relations $\Sigma_{\mathrm{req}} \subseteq \mathcal{F} \cup \mathcal{R}$ that must remain operational for the task), define the **coarsest task-sufficient structural congruence** $\theta^*(\mathcal{S}, T, \Sigma_{\mathrm{req}})$ (the maximal congruence of $(A, \Sigma_{\mathrm{req}})$ refining $\ker T$).
   - Prove the **Task-Quotient Optimality Theorem**: every task-sound, $\Sigma_{\mathrm{req}}$-preserving carrier factors through $\mathcal{S}/\theta^*$ up to task-irrelevant distinctions; exhibit an explicit subject $\mathcal{S}$ that has *no* low-dimensional faithful carrier in a target family (or requires full lookup encoding), yet under task $T$ its quotient $\mathcal{S}/\theta^*$ admits a compressed table-free geometric carrier—and prove the exact converse where refining $T$ breaks $\theta^*$ and forces a higher-dimensional or different-family carrier.

2. **Single-Subject, Multi-Task Medium Divergence (Strict Non-Collapse):**
   - Construct an explicit finite subject $\mathcal{S}$ and **three distinct reader tasks** $T_1, T_2, T_3$ on the *exact same* $\mathcal{S}$ (for instance: an order/dominance query, a symmetry/orbit or action query, and a linear/affine/parity or incidence query).
   - Prove that under a clean, fixed, domain-agnostic cost and warrant calculus—tracking exact `(task_soundness, cue_warrant, primitive_read_cost C_P, dimension, absorbed_law_tier)`—the three tasks select **three provably distinct Pareto-optimal carriers from distinct carrier families**, and prove an exact lower bound showing that **no single carrier** in the declared universe simultaneously attains optimality across all three tasks.

3. **Modality-Flip & Primitive-Shift Separation:**
   - Fix **both** the subject $\mathcal{S}$ and the task $T$. Vary *only* the reader's declared primitive/modality profile $(\mathcal{P}, O)$ (e.g., parallel spatial geometric primitives such as convex containment / alignment / coordinate dominance vs. sequential linear scan / coarse quantized observation $O_{\mathrm{coarse}}$).
   - Prove an exact **modality-flip theorem** exhibiting a witness $(\mathcal{S}, T)$ where Carrier A strictly Pareto-dominates Carrier B under $\mathcal{P}_{\mathrm{vis}}$, while Carrier B strictly Pareto-dominates Carrier A under $\mathcal{P}_{\mathrm{seq}}$ or $O_{\mathrm{coarse}}$ (giving an exact cost-inversion and kernel-soundness certificate).

4. **Single-View Obstruction vs. Linked Multi-View Dominance:**
   - Given a multi-task brief $\{T_1, T_2\}$ on the same subject $\mathcal{S}$, formalize when a **linked two-view carrier pair** $(\Phi_1, \Phi_2)$ connected by a certified bidirectional/commuting correspondence strictly Pareto-dominates *every* single-view carrier $\Phi$ on `(worst-case task read cost, cue warrant, observation soundness)` despite carrying an explicit view-switching / coupling cost.
   - Prove an exact **infeasibility obstruction** characterizing when a reader observation channel $O$ or primitive budget $\mathcal{P}$ cannot support task $T$ on any carrier in $\mathfrak{M}$ ($\ker(O \circ \Phi) \not\subseteq \ker T$ or provable primitive-cost lower bound).

### Part B — Executable Task-Conditioned Synthesis Engine & Independent Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational/integer arithmetic (no floats, no domain hardcoding):

1. **Input:** An opaque finite subject $\mathcal{S}$, one or more reader tasks $\{T_i\}$ (with required operational signature $\Sigma_{\mathrm{req}}$), a declared carrier-family menu $\mathfrak{M}$, and one or more reader primitive/modality profiles $\{(\mathcal{P}_j, O_j)\}$. Renaming elements or symbols must preserve all verdicts and Pareto frontiers.
2. **Output:**
   - Exact coarsest task-sufficient syntactic congruence $\theta^*$ and quotient $\mathcal{S}/\theta^*$;
   - Synthesized candidate carriers across $\mathfrak{M}$ (plus certified linked multi-view pairs for multi-task briefs), each evaluated with exact `(task_soundness, cue_warrant, C_P, C_seq, dimension, absorbed_laws, kernel_adequacy)`;
   - Exact **non-scalarized Pareto frontier** per `(task, modality)` profile, explicit task-shift / modality-flip comparison certificates, and exact impossibility/lower-bound witnesses whenever a task cannot be realized within budget.
3. **Independent checker:** Independently verifies the syntactic congruence maximality, every carrier's faithfulness/quotient soundness, exact primitive read costs $C_{\mathcal{P}}$, observation-kernel soundness $\ker(O \circ \Phi) \subseteq \ker T$, cue warrant (zero incidental/unwarranted cues), linked-view correspondence, Pareto dominance/incomparability, and every obstruction witness.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Task-enabled compression vs. refinement break:** A finite subject whose unquotiented carrier is high-dimensional or non-realizable in a target family, which compresses cleanly under task $T_1$ via $\theta^*$ and provably breaks compression when refined to task $T_2$.
2. **One subject, three tasks, three media:** A single opaque finite structure evaluated under 3 distinct tasks producing 3 provably distinct Pareto-optimal carrier families and a certified no-single-winner lower bound.
3. **Modality-flip probe:** Fixed $(\mathcal{S}, T)$ under parallel visual primitives vs. sequential/coarse reader modality exhibiting a certified Pareto flip between two carriers.
4. **Linked two-view dominance over all single views:** A two-task specification where every single-view carrier in $\mathfrak{M}$ pays a provable cost or cue-warrant penalty, while a certified linked two-view pair strictly dominates every single-view candidate.
5. **Observation/primitive impossibility control:** A specification where $\ker(O \circ \Phi) \not\subseteq \ker T$ or the declared primitive budget is provably unattainable across all carriers in $\mathfrak{M}$, emitting an exact mathematical obstruction plus randomized renaming-invariance checks.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact rational/symbolic proofs, clean code, and thorough unit/property tests verifying mathematical correctness and edge cases.
- **No domain branching:** All synthesis, cost evaluation, and medium selection must follow purely from structural invariants of $(\mathcal{S}, T, \mathcal{P}, O)$, never from domain tags.
- **Honest scope boundaries:** State explicitly which task-conditioned synthesis and cost-minimization subproblems are decided exactly vs. where unbounded multi-view or general primitive optimization hits NP-hardness.

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact arithmetic and zero floats.
