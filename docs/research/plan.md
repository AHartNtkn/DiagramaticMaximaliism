# Research plan

## Current State & Active Tracks

The core general-theory engines (`48` registered in [`tools/dm.py`](../../tools/dm.py)) and unified exact auditor ([`tools/audit.py`](../../tools/audit.py)) are live. Two parallel tracks now advance the frontier:

1. **In-repo engineering (live):** End-to-end **interactive diagram compiler ([`tools/build_widget.py`](../../tools/build_widget.py), `dm.py build`)** compiling audited/repaired specs (`dm.candidate/1`, `dm.continuous/1`, interactive repair specs, multi-step visual proofs, and algebraic carrier discovery) directly into self-contained offline interactive HTML/SVG workbenches with certified dragging, linked views, witness overlays, DAG scrubbers, and before/after repair comparison.
2. **External general-theory research (`4` active open briefs in [`open/`](open/)):**

| Active external line | Next concrete action / checkpoint | Stopping condition |
| --- | --- | --- |
| [**Compositional & multi-family coupled carrier discovery**](open/Q106-request-01.md) | Await submission; independently verify heterogeneous factorization, cross-family coupling primitives, relational-lifting failure controls, and factor-vs.-joint Pareto separation up to $|A|\ge 32$. | Exact proofs + pure-stdlib engine/checker passing all 5+ probes, integrated into `dm.py`. |
| [**Guarded multi-DAG & dimension-lifting visual proofs**](open/Q107-request-01.md) | Await submission; verify guard non-leakage, single-DAG vs. guarded separation, branch minimal-support antichains, and 3D Desargues/paraboloid lifting collapse vs. persistent obstructions. | Exact proofs + pure-stdlib engine/checker passing all 6+ probes, integrated into `dm.py`. |
| [**Task-conditioned carrier synthesis & medium selection**](open/Q108-request-01.md) | Await submission; verify syntactic-congruence compression, single-subject 3-task divergence, modality flips, and linked two-view dominance over single views. | Exact proofs + pure-stdlib engine/checker passing all 5+ probes, integrated into `dm.py`. |
| [**Nonlinear continuous interactive repair & topological obstructions**](open/Q109-request-01.md) | Await submission; verify topological retraction obstructions ($D^2 \not\to S^1$), minimal jump-locus synthesis, algebraic sheet enrichment, degree-bounded curved cue repair, and 2D/3D preconditioning. | Exact proofs + pure-stdlib engine/checker passing all 5+ probes, integrated into `dm.py`. |

**Anti-myopia & hygiene discipline.** Reject both *vertical edge-case drilling* and *horizontal subject-matter sprawl* (domains appear strictly as compact contrasting probes). Keep verification strictly mathematical—no tamper detection, cryptographic hashing, forgery suites, or freeze-manifest theater.

## Reopening conditions for parked lines

Parked edge-case computability residuals and withdrawn domain monographs remain in the [archive](../../archive/docs/research/deferred/) while keeping all constructive procedures live in [methods](../methods.md). A parked line reopens only if a general-theory theorem or an actual cross-domain design genuinely blocks on it:

| Parked line | Constructive capability already available | Reopening condition |
| --- | --- | --- |
| Mixed-rank continuous comparison panels | Exact continuous panels in 1D and on all rational semilinear/polyhedral models, sharp $m+1$ radial-ball panels, constant-rank panels, and direct convex separation ([comparison geometry](../comparison-geometry.md)). | A general continuous-panel requirement blocking on discontinuous lower-rank traces where direct convex separation fails. |
| Unrestricted planar local consistency | Exact Boolean and Mal'tsev classifications and bounded pin-conflict checks ([`boolean_pin_conflicts.py`](../../tools/boolean_pin_conflicts.py)). | A diagrammatic constraint editor outside Boolean/Mal'tsev libraries whose live pinning guarantee blocks on unrestricted planar $k$-consistency recognition. |
| Unbounded synchronous word-pair kits & homogeneous overlap bases | Minimal generating kits on finitely generated synchronous inputs and exact fixed-arity overlap computation. | A cross-language calculus genuinely requiring global infinite-generation or unbounded-arity finite-basis recognition. |
| Unbounded graph-width & binary-table dualizability decisions | Grammar/parser extraction on bounded-width classes and finite measurement/counterexample solvers ([`finite_measurements.py`](../../tools/finite_measurements.py)). | A general structural-discovery theorem whose feasibility blocks on unrestricted negative recognition. |

[Conceptual framework](../framework.md) · [Open research](README.md) · [Capabilities and gaps](coverage.md) · [Research archive](../../archive/README.md)
