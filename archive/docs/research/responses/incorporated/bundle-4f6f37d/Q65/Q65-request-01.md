# Q65-request-01 · Manipulable Proof-Net Correctness, Cut-Elimination Dynamics, and Sharing Geometry

**Question ID:** `Q65`  
**Dispatch ID:** `Q65-request-01`  
**Status:** Resolved; see [Q65-resolution.md](Q65-resolution.md), including the necessary general port-graph scope correction  
**Context (commit-pinned):** [Conceptual framework](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/framework.md) · [Structures and proof geometry guide](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/structure.md) · [Q56 law-absorption review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q56.md) · [Q58 parallel spatial & manipulative review](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/archive/docs/research/addressed/Q58.md) · [Twelve test domains](https://github.com/AHartNtkn/DiagramaticMaximaliism/blob/b228ca4/docs/domain-problems/TestDomains.md)

---

## 1. Problem and Motivation

Earlier results in this repository established sharp static theorems on proof geometry—marked strips and disk-switching genus for Multiplicative Linear Logic (MLL), PSPACE-completeness of bounded-edit proof-net reachability (`Q15`), collapse of classical Hughes cut reductions (`Q05`), and native binder-graph normalization for dependent $\Pi$-types (`Q06`).

Yet in practice, proof objects remain notoriously hard to *manipulate and verify visually*:
- In **MLL proof structures**, a small local rewiring can destroy **Danos–Regnier correctness** (creating a switching cycle or disconnect) in a way that is invisible in a raw graph layout until a concrete bad switching witness is overlaid or interactively toggled.
- In **sharing-sensitive term / $\lambda$-graphs**, two derivations can unfold to the exact same normal form while differing in sharing topology (duplication/fan-in), so static normal-form equality erases genuine proof distinctions.
- In **local string/term rewriting systems**, confluence (Newman's lemma / Church–Rosser) depends on joining **critical pairs**—a dynamic 2-cell (diamond) property rather than a static 1-cell property.

**Core question:** Construct a unified mathematical framework, law-absorption & manipulative-exposure analysis (`Q56` + `Q58`), and executable synthesizer/checker for **manipulable proof and rewriting structures**, making correctness criteria, bad-proof obstructions, sharing distinctions, and normalization/confluence steps directly geometric and interactive.

---

## 2. Formal Objectives Across Three Contrasting Proof/Rewriting Worlds

1. **World 1 — MLL Proof Structures, Danos–Regnier Correctness & Cut Elimination:**
   - **Inputs:** Finite MLL proof structures (axiom, tensor $\otimes$, par $\parr$, cut links) with both valid proof nets and subtly invalid proof structures (minimal switching-cycle defect vs. minimal disconnected-switching defect).
   - **Required synthesis & certification:**
     - Exact law-absorption ledger (`Q56`) separating laws absorbed by link connectivity (axiom/wire pairing, commutativity of independent cuts) from laws requiring global topological checking (Danos–Regnier acyclicity + connectedness across all $2^{|\parr|}$ switchings).
     - Exact geometric/interactive witness derivation: for every invalid structure, synthesize a **minimal highlighted switching witness** (exact cycle or separated component cut) that proves invalidity in $O(1)$ parallel spatial inspection (`Q58`); for every valid proof net, synthesize a certified **cut-elimination trace** (step-by-step local rewrites preserving correctness at every step) and contrast planar vs. non-planar/strip layouts.

2. **World 2 — Sharing-Sensitive $\lambda$ / Intuitionistic Term Graphs:**
   - **Inputs:** Finite first-order / simply-typed $\lambda$-term graphs with explicit sharing (fan-out/duplication nodes), including pairs of distinct sharing graphs with identical tree unfoldings and identical $\beta$-normal forms.
   - **Required synthesis & certification:**
     - Certify exactly which graphical laws absorb $\alpha$-equivalence (binder-wire connectivity, zero variable-capture renaming!) vs. which local rewrites implement $\beta$-reduction and sharing-duplication.
     - Derive a comparative visual/manipulative representation that preserves sharing distinctions while synchronizing live local $\beta$/unsharing moves with the unfolded tree view, explicitly proving when two proofs coincide up to unfolding yet remain distinct as shared proofs.

3. **World 3 — Local Rewriting Systems, Critical Pairs & Confluence Diamonds:**
   - **Inputs:** Finite terminating string/term/port-graph rewrite systems: one **confluent** system (all critical pairs joinable) and one **non-confluent** minimal mutation (one unjoinable critical pair yielding distinct normal forms).
   - **Required synthesis & certification:**
     - Automatically extract all overlaps / critical pairs, construct explicit 2-cell **confluence diamond diagrams** (for confluent systems) or minimal **fork-to-distinct-normal-form obstruction diagrams** (for non-confluent systems), and verify via an isolated checker that every drawn rewrite step is a valid rule application and every diamond closes identically.

4. **World 4 — Blind post-freeze proof/rewriting holdout:**
   - Freeze all algorithms, certifiers, and renderers under a SHA-256 manifest *before* testing a fresh unseen proof or rewriting system (e.g., an unseen 6-link MLL cut-net, a non-trivial combinatory/SKI sharing graph, or a small confluent group/monoid Knuth–Bendix presentation). Record all synthesized diagrams, witnesses, and honest boundaries.

---

## 3. Deliverables and Completion Conditions

1. `Q65-resolution.md`, `PROOFS.md` (soundness of Danos–Regnier witness extraction, cut-elimination invariant preservation, $\alpha$-absorption / sharing separation, and critical-pair diamond soundness), `VOCABULARY.md`, `SCHEMA.md`, and `freeze-manifest.json`.
2. Executable pure-Python (stdlib-only) engine + isolated standalone checker (`python3 -I checker.py`, zero sibling imports) independently verifying Danos–Regnier valid/invalid certificates, step-by-step cut-elimination traces, sharing-graph reductions, and critical-pair joinability/non-joinability witnesses.
3. Full unit test suite, forged-proof / corrupted-switching / fake-diamond rejection tests, and a **self-contained offline interactive HTML/SVG inspector** allowing users to toggle $\parr$-switchings, step through cut elimination / $\beta$-reductions, and inspect confluence diamonds (with Node.js state-agreement tests against the Python checker).
4. **Completion condition:** Closed once all mathematical proofs, unit + interactive-agreement tests, mutation rejections, isolated `-I` checker replays, freeze-manifest verification, and the blind post-freeze holdout are independently verified.


---

## Resolution record

Every requested item is addressed in [Q65-resolution.md, completion ledger](Q65-resolution.md). The source was frozen before six fresh holdout cases were authored. The unchanged pipeline passed 72 tests, checked 23 records and three sharing comparisons in isolation, and matched 378 JavaScript/Python views. Complete proofs are in [PROOFS.md](PROOFS.md); exact interfaces in [SCHEMA.md](SCHEMA.md); terms in [VOCABULARY.md](VOCABULARY.md); executable results in [reports/final/verification.json](reports/final/verification.json). Open [inspector.html](inspector.html) offline.

The unqualified arbitrary port-graph confluence decider is impossible in the general DPO setting. The resolution proves the relevant obstruction, implements precise path/tree fragments, and separates those results from general strong-joinability conditions. The spatial constant-call bound is conditional on Q58's exact primitives and verified source/display binding. Actual browser rasterization is unverified; all required Node semantic, event and SVG-incidence tests passed. These boundaries are stated, justified, and not deferred work.
