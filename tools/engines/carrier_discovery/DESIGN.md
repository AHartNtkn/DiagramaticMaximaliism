# Q97 design and implementation plan

The unrestricted specification is to be resolved by exact counterexamples and corrected theorems, not by claiming that a finite experiment is a universal discovery algorithm. The executable component implements the residual-coordinate theorem for four explicitly declared primitive profiles. Every algorithm depends on finite semantics and arity, never on symbol names or a domain tag.

## Mathematical scope

1. Define native typed terms, relational atoms, resource/provenance contracts, raw-state law absorption, faithful image semantics, and the distinction between products and mixed operation closures.
2. Prove the residual evaluation theorem, its universal quotient for algebras, the extra condition for reflecting relations, a finite dimension bound, complete obstruction witnesses, naturality, and an exact set-cover/Pareto formulation.
3. Prove sharp affine, Euclidean, lattice, metric, incidence, and wiring results and counterexamples. Refute basis-free canonical choice, clone-membership anti-table claims, unrestricted terminating synthesis, and the claim that separate-family failures imply failure of products.
4. State separately the exact executable fragment: finite one-sorted structures with total finite operations, finite relations, and equations; all nonconstant Boolean observations; no coordinate mixing. This is complete for its declared profiles at every finite product dimension. It is not the full class of all real affine matrices, reflection arrangements, projective configurations, or permutation groups.

## Files and responsibilities

- `SCHEMA.md`: source format, native programs and atoms, certificates, exact comparison rules.
- `engine.py`: independent synthesis, full observation enumeration, exact structural invariant witnesses, realization certificates, obstruction coverage, absorption and Pareto frontier.
- `checker.py`: no sibling imports; parse and independently reconstruct all semantic claims; support original-source binding and default bundled replay.
- `test_suite.py`: exact expectations across contrasting structures, renaming/reindexing, clean-directory replay, source audits.
- `forgery_suite.py`: malicious native programs, forged exclusions, removed laws, collisions, false relations, altered frontiers, JSON ambiguity.
- `PROOFS.md`: complete proofs and citations; frozen before holdout construction.
- `Q97-resolution.md`: request-by-request verdict, results, limitations and replay.
- `FREEZE.json`: SHA-256 of engine, checker, schemas, proofs, and training material before an independent agent constructs a new hybrid holdout.
- `holdout/`: post-freeze opaque source, exact unmodified attempt-one outputs, source and program hashes, verification receipt.

## Execution and verification

- [x] Establish schema and semantic reference expectations before implementation.
- [x] Implement engine and checker independently against the schema; do not import one from the other.
- [x] Verify positive and negative probes, all malformed-input and forgery checks, and mathematical counterexamples.
- [x] Independently review proofs and the trust boundary between a certificate and the requested source.
- [x] Freeze complete executable semantics and proofs, then construct and run the previously unseen hybrid holdout exactly once.
- [x] Recheck freeze and clean-directory standalone replay, package all files, save the deliverables.

No repository modification, remote publication or communication to third parties is required. The user's instruction already authorizes this work. There is no design-approval pause.
