# Source provenance and scope decisions

The request is `Q102-request-01.md`. The referenced repository is
`AHartNtkn/DiagramaticMaximaliism`, pinned by the request to commit `69e09cd`.

The following context documents were retrieved at that revision:

- `docs/framework.md`
- `archive/docs/research/addressed/Q99.md`
- `archive/docs/research/addressed/Q100.md`
- `archive/docs/research/addressed/Q89.md`
- `archive/docs/research/addressed/Q93.md`
- `tools/engines/free_visual_proofs/SCHEMA.md`
- `tools/engines/candidate_auditor/SCHEMA.md`

The exact arithmetic/CAD section reuses
`tools/engines/semialgebraic_tropical/algebra_part.py` from that commit.
Its Git blob SHA is `912d72f3799e8d7dd3b391e709d16f3b2e400c55`; the retrieved
local source SHA-256 is
`1fdc5881c3a151005e26ac8ba4f4ab9f63954dd1ef7f1b260eb1b04485173446`.
The mathematical and selected-root arithmetic audit is included in PROOFS.md.

The symbolic formula/map layer, continuous audits, exact relative-boundary
reductions, finite construction catalogue, support table, cone verifier,
standalone entry points, fixtures, and replay scripts were written for Q102.
The kernel is embedded directly in both standalone executables; no GitHub
access or repository checkout is required to run the package.

Independent review found and led to corrections for inactive rational-branch
poles, repaired segments outside their certified ambient domain, search-budget
dependence in an inappropriate Pareto coordinate, an axiom-truth reporting
label, resource-exhaustion status, and Frobenius-versus-operator-norm wording.
The final package includes direct regression tests for the mathematical issues.

All generality limits are stated in SCHEMA.md and PROOFS.md. A finite-policy
construction rejection is not treated as a substrate countermodel, and bounded
drag-search exhaustion is not treated as a nonreachability proof. The exact
relative topological boundary is distinguished from accessibility under a
particular directed or iterated gesture protocol.
