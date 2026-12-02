# Q115-request-01 · Dynamic Proof Geometry & Counterexample-Guided Interactive Proof Repair

- **Question ID:** `Q115`
- **Dispatch ID:** `Q115-request-01`
- **Pinned repository state:** [`d358901`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901)
- **Self-contained assignment:** Researchers receive only this file and have internet access. All essential context and commit-pinned public links are included below.

---

## 1. Mathematical Context & Core Gap

In the general theory of diagrammatic maximalism ([Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/d358901/docs/framework.md)), three capabilities currently operate in isolation:

1. **Static premise-driven visual proof synthesis** ([`multistep_visual_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/multistep_visual_proofs), [`guarded_3d_proofs`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/guarded_3d_proofs)): synthesizes or checks a proof DAG/cover on a *fixed* claim specification.
2. **Static visual counterexample synthesis** ([`visual_counterexamples`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/visual_counterexamples)): finds counterexamples to *false* conjectures.
3. **Interactive state-diagram repair** ([`interactive_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/interactive_repair), [`nonlinear_repair`](https://github.com/AHartNtkn/DiagramaticMaximaliism/tree/d358901/tools/engines/nonlinear_repair)): repairs defective state displays, cues, and views, but does not reason about proof steps, missing hypotheses, or theorem discovery.

**The missing general-theory bridge:** In real geometric reasoning, a learner or mathematician *drags* a figure to **discover** invariants, **stress-test** a candidate visual proof across degenerate boundaries, **refute** a false conjecture by dragging into a counterexample basin, and **repair** a broken proof—either by strengthening the premise domain (excising a degenerate stratum), splitting the proof DAG with a premise-only guard, or upgrading the constructor family! We lack a general mathematical theory of **dynamic proof geometry and counterexample-guided interactive proof repair**.

---

## 2. Exact Mathematical Problem Statement

Formulate and prove a domain-agnostic theory of **dynamic proof geometry, proof-preserving vs. proof-breaking deformations, and counterexample-guided proof repair** over exact real-algebraic planar/spatial premise-driven proof systems $(X, D, \mathcal{P}, \mathcal{C}, \mathcal{G}, \phi)$ (parameters $X$, premise domain $D$, premises $\mathcal{P}$, constructor policy $\mathcal{C}$, guard vocabulary $\mathcal{G}$, target claim $\phi$).

### Part A — Exact Dynamic Proof Geometry & Repair Theorems

1. **Stratum Decomposition of Legal Proof Deformations:**
   - Given a candidate proof DAG (or guarded cover) $\Pi$ on premise space $D$, partition $D$ algebraically into:
     - **(a) Proof-preserving chambers** (open connected strata where every constructor in $\Pi$ stays defined and $\phi$ holds—dragging inside a chamber preserves the visual proof identically),
     - **(b) Construction-singularity walls** $\Sigma_{\mathrm{deg}}(\Pi)$ (degenerate strata where an intermediate constructor fails totality—e.g. coincident points or parallel lines—even though $\phi$ may still hold!), and
     - **(c) Semantic refutation basins** $\mathcal{B}_{\neg\phi} \subseteq D$ (where the conjectured claim $\phi$ itself is false!).
   - Prove the exact **Drag-Witness Trichotomy**: every continuous rational drag path $\gamma: [0,1] \to D$ starting at a valid generic instance either stays proof-preserving, hits a construction-singularity wall $\Sigma_{\mathrm{deg}}$ (certifying a *repairable degeneracy* vs. true failure), or enters $\mathcal{B}_{\neg\phi}$ (certifying a *semantic refutation-by-dragging*).

2. **Three-Way Counterexample-Guided Proof Repair Lattice:**
   - When a candidate visual proof $\Pi$ fails on $D$ (either due to a singularity wall $\Sigma_{\mathrm{deg}}$ or a semantic refutation basin $\mathcal{B}_{\neg\phi}$), characterize and compare the **three canonical repair operators** on an exact non-scalarized Pareto frontier:
     - **(R1) Minimal hypothesis strengthening** ($D \mapsto D' = D \wedge H$ for an inclusion-weakest guard $H$ from a declared premise-only hypothesis vocabulary $\mathcal{H}$ that excises the failure stratum without making $D'$ empty or trivial);
     - **(R2) Guarded branch insertion** (keeping the *full* original domain $D$ intact and inserting a premise-driven guard branch over $\mathcal{G}$ to cover $\Sigma_{\mathrm{deg}}$);
     - **(R3) Constructor-policy upgrade / DAG replacement** (replacing $\Pi$ with a globally total DAG $\Pi'$ inside an upgraded constructor family $\mathcal{C}' \supseteq \mathcal{C}$ that avoids the singularity without shrinking $D$ or branching).
   - Prove a **strict three-way Pareto separation theorem**: exhibit an explicit broken-proof specification where (R1), (R2), and (R3) all yield verified repairs that are **pairwise Pareto-incomparable** across `(domain_coverage_loss, branch_count, constructor_policy_power, minimal_axiom_support)`.

3. **Unrepairable Conjecture Obstruction & Anti-Vacuity Barrier:**
   - Formalize an exact **anti-vacuity / non-triviality barrier** preventing degenerate hypothesis repairs (e.g., shrinking $D$ to $\emptyset$ or to a zero-dimensional single point, or leaking the conclusion $\phi$ into $H \in \mathcal{H}$!).
   - Prove an exact **unrepairable-conjecture obstruction**: characterize when *no* non-vacuous hypothesis strengthening $H \in \mathcal{H}$ (nor any guarded cover / constructor upgrade on $D$) can repair a false conjecture—emitting a certified refutation drag path and an exact impossibility proof over $(\mathcal{H}, \mathcal{C}, \mathcal{G})$.

### Part B — Executable Dynamic Proof Repair Engine & Independent Checker

Deliver a clean, self-contained, **pure Python standard-library** engine (`engine.py`) and independent mathematical checker (`checker.py`) using exact rational / polynomial / Sturm-CAD arithmetic (zero floats, zero theorem-name branching):

1. **Input:** A premise-only conjecture + optional broken/partial candidate proof DAG $\Pi$, declared premise-only hypothesis vocabulary $\mathcal{H}$, guard vocabulary $\mathcal{G}$, and constructor policy hierarchy $\mathcal{C}_1 \subsetneq \mathcal{C}_2$.
2. **Output:**
   - Exact failure diagnosis distinguishing **construction-singularity failure** ($\Sigma_{\mathrm{deg}}$) from **semantic counterexample failure** ($\mathcal{B}_{\neg\phi}$), paired with a certified exact rational **refutation / wall-crossing drag segment** $\gamma(s)$ from a valid instance to the failing point;
   - Exact **non-scalarized Pareto frontier** across all certified (R1) minimal hypothesis strengthenings, (R2) guarded branch repairs, and (R3) constructor-upgrade repairs (rejecting vacuous or conclusion-leaking hypotheses!);
   - Exact **obstruction certificate** whenever no non-vacuous repair exists inside $(\mathcal{H}, \mathcal{C}, \mathcal{G})$.
3. **Independent checker:** Independently verifies every drag-path witness (start valid, end hits exact singularity or falsifies $\phi$), non-vacuity and non-leakage of every hypothesis strengthening $H \in \mathcal{H}$, soundness and minimality of every (R1)/(R2)/(R3) repair, Pareto non-dominance, and every impossibility obstruction from scratch.

---

## 3. Contrasting Probes & Controls (No Domain Monographs)

Stress-test the single domain-agnostic engine on at least **five compact, contrasting probes** (none hard-coded by name):

1. **Construction singularity vs. semantic counterexample separation:** Two superficially similar broken proofs where Probe 1A hits a construction-singularity wall $\Sigma_{\mathrm{deg}}$ while the claim remains true (repaired cleanly by R2 guarded branch without losing domain coverage), whereas Probe 1B enters a genuine semantic refutation basin $\mathcal{B}_{\neg\phi}$ (certified drag refutation!).
2. **Three-way Pareto separation (R1 vs. R2 vs. R3):** A broken proof specification admitting verified, pairwise Pareto-incomparable repairs via hypothesis strengthening (R1), guarded branch insertion (R2), and constructor/DAG replacement (R3).
3. **Minimal hypothesis discovery:** A conjecture missing a non-degeneracy or sign hypothesis (e.g., positive definiteness or non-collinearity) where the engine automatically discovers the inclusion-weakest non-vacuous hypothesis $H^* \in \mathcal{H}$ from the failure drag witness.
4. **Anti-vacuity & hypothesis-leakage rejection control:** Adversarial repair candidates that either collapse $D'$ to empty/zero-dimensional triviality or smuggle the conclusion predicate into $H$—caught and rejected by the independent checker.
5. **Unrepairable false conjecture & invariance control:** A robustly false conjecture where no non-vacuous hypothesis in $\mathcal{H}$ restores validity (certified impossibility + refutation drag path), plus variable-renaming and affine-chart invariance checks.

---

## 4. Scope Hygiene & Completion Condition

- **Strictly mathematical verification (no security theater):** Do **not** include SHA-256 hashing, freeze manifests, tamper detection, forgery suites, or byte-for-byte reproduction infrastructure. Focus 100% on mathematical rigor, exact symbolic/rational proofs, clean code, and thorough unit/property tests.
- **No domain branching:** The engine and checker must operate strictly on symbolic/algebraic conjecture specs, policies, and vocabularies—never on theorem names.
- **Honest scope boundaries:** State explicitly which algebraic dimensions, degrees, and hypothesis/guard vocabularies are decided completely vs. where general real elimination or unbounded repair search hits complexity limits (reporting honest `INCONCLUSIVE` on resource exhaustion).

**Completion condition:**
1. `PROOFS.md` proving all Part A theorems, counterexamples, and scope boundaries cleanly and self-containedly;
2. `SCHEMA.md` documenting exact input/output formats;
3. Pure-stdlib `engine.py`, independent mathematical `checker.py`, clean unit/property `test_suite.py`, and the 5+ contrasting probes passing with exact arithmetic and zero floats.
