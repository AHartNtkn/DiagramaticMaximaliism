# Research plan

## Current State & Next Priorities

All foundational general-theory pillars—together with the multi-point/mixed-grammar discovery lift, symbolic/continuous fixed-candidate auditing & premise-driven visual-proof synthesis lift, exact rational/law-set `pipeline.py` upgrade, and unified developer auditor (`dm.py audit`)—are now proved, audited, and integrated into [`tools/dm.py`](../../tools/dm.py) (`45` registered engines). There are currently **`0` open external briefs** in `open/`.

**Anti-myopia discipline.** Reject both *vertical edge-case drilling* (chasing hard decidability corners of one narrow theorem) and *horizontal subject-matter sprawl* (commissioning standalone analyses of particular mathematical subjects). Specific mathematical domains serve strictly as compact, contrasting probes ([cross-domain probes](../domain-problems/cross-domain-probes.md)) to test or falsify general principles.

### Candidate Next General-Theory Directions (Unopened)

| Remaining general-theory ceiling | Why it matters in full generality | Dispatch gate |
| --- | --- | --- |
| **Algorithmically independent continuous CAD / visual-proof witness checking** | `symbolic_auditor/checker.py` currently verifies certificates by isolated shared-kernel recomputation rather than consuming compact algebraic witness certificates (sign-invariant sample cells, Positivstellensatz/Sturm proofs) in an independent small checker. | Open when a compact, solver-neutral exact certificate format is specified that achieves genuine producer-vs.-verifier separation and verification speed asymmetry. |
| **Multi-step & nonlinear premise-driven visual-proof synthesis** | Current policy-only synthesis is exhaustive over 2D affine coordinates, `coord`/`orient`/`quadrance`, and bounded `square`/`neg` wrappers; real geometric proofs also construct intersections, projections, duals, and conic loci from premises without leaking the conclusion. | Open when a non-cheating multi-step constructor policy and its sharp completeness/obstruction boundary are formulated across contrasting domains. |
| **Practical auditing of real interactive mathematical widgets** | `dm.py audit` now audits fixed finite candidates (`dm.candidate/1`, `dm.bundle/1`), multi-point models, and symbolic/continuous bundles from one CLI, validated on the [Mixtures of Symmetries](../domain-problems/mixing/README.md) orbitope hull benchmark. | Continue strengthening ergonomic lowering (e.g., ergonomic continuous specs lowering to `symbolic_auditor`) and applying `dm.py audit` to real interactive diagrams to expose genuine theoretical gaps before opening new research dispatches. |

## Reopening conditions for parked lines

Parked edge-case computability residuals and withdrawn domain monographs remain in the [archive](../../archive/docs/research/deferred/) while keeping all constructive procedures live in [methods](../methods.md). A parked line reopens only if a general-theory theorem or an actual cross-domain design genuinely blocks on it:

| Parked line | Constructive capability already available | Reopening condition |
| --- | --- | --- |
| Mixed-rank continuous comparison panels | Exact continuous panels in 1D and on all rational semilinear/polyhedral models, sharp $m+1$ radial-ball panels, constant-rank panels, and direct convex separation ([comparison geometry](../comparison-geometry.md)). | A general continuous-panel requirement blocking on discontinuous lower-rank traces where direct convex separation fails. |
| Unrestricted planar local consistency | Exact Boolean and Mal'tsev classifications and bounded pin-conflict checks ([`boolean_pin_conflicts.py`](../../tools/boolean_pin_conflicts.py)). | A diagrammatic constraint editor outside Boolean/Mal'tsev libraries whose live pinning guarantee blocks on unrestricted planar $k$-consistency recognition. |
| Unbounded synchronous word-pair kits & homogeneous overlap bases | Minimal generating kits on finitely generated synchronous inputs and exact fixed-arity overlap computation. | A cross-language calculus genuinely requiring global infinite-generation or unbounded-arity finite-basis recognition. |
| Unbounded graph-width & binary-table dualizability decisions | Grammar/parser extraction on bounded-width classes and finite measurement/counterexample solvers ([`finite_measurements.py`](../../tools/finite_measurements.py)). | A general structural-discovery theorem whose feasibility blocks on unrestricted negative recognition. |

[Conceptual framework](../framework.md) · [Open research](README.md) · [Capabilities and gaps](coverage.md) · [Research archive](../../archive/README.md)
