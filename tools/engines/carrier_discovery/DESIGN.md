# Residual coordinates for finite structures

1. The theory defines native typed terms, relational atoms, resource/provenance contracts, raw-state law absorption, faithful image semantics, and the distinction between products and mixed operation closures.
2. It proves the residual evaluation theorem, its universal quotient for algebras, the extra condition for reflecting relations, a finite dimension bound, complete obstruction witnesses, naturality, and an exact set-cover/Pareto formulation.
3. It gives sharp affine, Euclidean, lattice, metric, incidence, and wiring results and counterexamples. It refutes basis-free canonical choice, clone-membership anti-table claims, unrestricted terminating synthesis, and the claim that separate-family failures imply failure of products.
4. The executable fragment covers finite one-sorted structures with total finite operations, finite relations, and equations; all nonconstant Boolean observations; no coordinate mixing. This is complete for its declared profiles at every finite product dimension. It is not the full class of all real affine matrices, reflection arrangements, projective configurations, or permutation groups.

## Files and responsibilities

- `SCHEMA.md`: source format, native programs and atoms, certificates, exact comparison rules.
- `engine.py`: independent synthesis, full observation enumeration, exact structural invariant witnesses, realization certificates, obstruction coverage, absorption and Pareto frontier.
- `checker.py`: no sibling imports; parse and independently reconstruct all semantic claims; support original-source binding and default bundled replay.
- `test_suite.py`: exact expectations across contrasting structures, renaming/reindexing, clean-directory replay, source audits.
- `forgery_suite.py`: malicious native programs, forged exclusions, removed laws, collisions, false relations, altered frontiers, JSON ambiguity.
- `PROOFS.md`: complete proofs and citations.
- [Mathematical report](../../../archive/docs/research/responses/incorporated/bundle-2355793/Q97-resolution.md) with the results, limitations and replay instructions.
