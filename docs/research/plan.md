# Research plan

## Current Status & Strategic Checkpoint

All four core general-theory foundations are now proved, independently audited, and integrated into [`tools/dm.py`](../../tools/dm.py): **grammar-relative canonical carrier discovery** (`carrier_discovery`), **interior unification vs. non-collapse** (`interior_unification`), **policy-relative free theorems & universal visual proofs** (`free_visual_proofs`), and **manipulative epistemology & unified fixed-candidate auditing** (`candidate_auditor`). No standalone dispatches are currently queued in [`open/`](open/) while we evaluate whether the highest-leverage next step is **practical consolidation** (combining the core auditors and synthesis into one smooth workflow tested on real fixed candidates) or **lifting the shared finite/Boolean executable ceiling** of the general theory.

**Anti-myopia discipline.** Reject both *vertical edge-case drilling* (chasing hard decidability corners of one narrow theorem) and *horizontal subject-matter sprawl* (commissioning standalone analyses of particular mathematical subjects). Specific mathematical domains serve strictly as compact, contrasting probes ([cross-domain probes](../domain-problems/cross-domain-probes.md)) to test or falsify general principles.

| Candidate next general-theory direction | Concrete gap it closes | Stopping condition if opened |
| --- | --- | --- |
| **Non-Boolean & multi-point table-free carrier discovery** | `carrier_discovery`'s executable compiler searches two-point Boolean direct-product profiles ($A \to \{0,1\}$), whereas non-Boolean/multi-point geometries (3-state reflections, non-medial matrix-affine, Householder reflections, higher-order groups, projective incidence) remain outside the unified compiler. | Grammar-relative multi-point discovery + anti-one-hot-cheat verifier across affine, reflection, order, and incidence geometries with isolated `-I` replay and blind holdout. |
| **Symbolic/continuous fixed-candidate auditing & automatic free-proof synthesis** | `candidate_auditor` requires finite/pre-abstracted state tables and `free_visual_proofs` audits supplied axis-aligned rational proofs rather than synthesizing curved/algebraic-boundary visual proofs automatically. | Domain-agnostic continuous/curved-boundary fixed-candidate auditor & premise-driven free-proof synthesizer with isolated `-I` replay and blind holdout. |
| **Practical consolidation on real fixed candidates** | Unifying the existing core auditors and synthesis pipeline into a lightweight, usable developer workflow tested on real fixed-candidate diagrams before opening additional theory waves. | End-to-end `dm.py audit` workflow verified on contrasting real fixed-candidate specifications with actionable defect vs. Pareto reports. |

## Reopening conditions for parked lines

Parked edge-case computability residuals and withdrawn domain monographs remain in the [archive](../../archive/docs/research/deferred/) while keeping all constructive procedures live in [methods](../methods.md). A parked line reopens only if a general-theory theorem or an actual cross-domain design genuinely blocks on it:

| Parked line | Constructive capability already available | Reopening condition |
| --- | --- | --- |
| Mixed-rank continuous comparison panels | Exact continuous panels in 1D and on all rational semilinear/polyhedral models, sharp $m+1$ radial-ball panels, constant-rank panels, and direct convex separation ([comparison geometry](../comparison-geometry.md)). | A general continuous-panel requirement blocking on discontinuous lower-rank traces where direct convex separation fails. |
| Unrestricted planar local consistency | Exact Boolean and Mal'tsev classifications and bounded pin-conflict checks ([`boolean_pin_conflicts.py`](../../tools/boolean_pin_conflicts.py)). | A diagrammatic constraint editor outside Boolean/Mal'tsev libraries whose live pinning guarantee blocks on unrestricted planar $k$-consistency recognition. |
| Unbounded synchronous word-pair kits & homogeneous overlap bases | Minimal generating kits on finitely generated synchronous inputs and exact fixed-arity overlap computation. | A cross-language calculus genuinely requiring global infinite-generation or unbounded-arity finite-basis recognition. |
| Unbounded graph-width & binary-table dualizability decisions | Grammar/parser extraction on bounded-width classes and finite measurement/counterexample solvers ([`finite_measurements.py`](../../tools/finite_measurements.py)). | A general structural-discovery theorem whose feasibility blocks on unrestricted negative recognition. |

[Conceptual framework](../framework.md) · [Open research](README.md) · [Capabilities and gaps](coverage.md) · [Research archive](../../archive/README.md)
