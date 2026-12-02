# Q100 exact theory and fixed-candidate auditor

Read `Q100-resolution.md` for the result and requirement-by-requirement disposition. `PROOFS.md` gives complete proofs. `SCHEMA.md` defines the input language, exact report layout, and limitations.

## Run

Python 3.12 was used for verification. No third-party package is required.

```bash
python3 -I run_all.py
```

To audit one of the supplied comparisons and verify its report:

```bash
python3 -I engine.py probes/04_coupling_conditioning.json audit.json
python3 -I -O checker.py probes/04_coupling_conditioning.json audit.json
```

`engine.py` also accepts a single `q100.candidate/1` declaration. The checker is a standalone program: copying it, the input JSON, and the report JSON into an otherwise empty directory is sufficient. The producer and verifier do not import one another.

## Exact scope

The auditor enumerates every state of a declared finite rational model. It checks native-expression dependencies, declared enforcement postconditions, reachability, trace equivalence, invariants, visual-warrant predicates, cue observability, repair squares, lens laws, symmetry/lift selection, rational noise and quantization margins, modality kernels, and the declared Pareto order. It has no mathematical-domain branch.

The hierarchy uses a fixed observation function and explicitly defined experiment access. Its E1 signature forgets command/result correlations. Recoverability of all response-class facts requires reproducible experiments or access to the declaration; no reset-free learning policy is implied. Strict examples establish separation of interface classes, not strictness on every candidate or superiority to every possible static diagram.

The A/L/E/U result is a priority classification of declared finite postcondition pipelines. Syntactic lookup freedom is checked exactly. It is not the unrestricted Q56 package-synthesis problem, a certificate of uniform spatial locality, or a test of whether arithmetic constants historically came from a table. Finite edge cuts and finite clearance are labeled separately from continuous strata and ambient legal-ball freedom.

The verifier recomputes every field. Its graph, invariant, and cue-certificate algorithms are separately implemented; expression evaluation and several other semantic calculations are adapted from the producer. `CHECKER_REVIEW.md` states this shared-code limitation explicitly. Matching producer/checker bugs are not excluded merely by two programs agreeing.

## Package map

| Path | Purpose |
| --- | --- |
| `Q100-resolution.md` | Consolidated mathematical and executable resolution |
| `PROOFS.md` | Theorems, proofs, counterexamples and exact scope |
| `SCHEMA.md` | `q100.candidate/1`, `q100.bundle/1`, and `q100.audit/1` |
| `engine.py` / `checker.py` | Producer and standalone verifier |
| `test_suite.py` | Behavior, typing, isolation and integration tests |
| `checker_algorithms_test.py` | Exhaustive independent graph and cue algorithm checks |
| `forgery_suite.py` | Adversarial reports, malformed inputs and positive controls |
| `probe_builder.py` / `test_probes.py` | Reproducible public declarations and literal expected-fact checks |
| `PROBES.md` / `probes/` | Four comparison pairs and a symmetry obstruction |
| `FREEZE.json` / `verify_freeze.py` | Pre-holdout byte commitments and replay verification |
| `HOLDOUT_PROTOCOL.md` / `run_holdout.py` | Blind generation, first-attempt record, unchanged replay |
| `holdout/` | Unseen input pair, precommitted expectations, derivations and run records |
| `reports/` | Public reports and exact test receipts |
| `run_all.py` | Complete reproducible replay |

The supplied reports record mathematical failures as data. An auditor process exits successfully when it has correctly diagnosed a defective candidate; success is not a claim that every candidate is sound. The checker exits nonzero if a report does not match the declaration.

## Public probes

The public pair verdicts are: intrinsic diagonal dominates table-dependent diagonal; dragging dominates the stationary alternative in declared information/capability coordinates; the cycle dominates the reset in trace discrimination; compact law absorption and spread display conditioning are incomparable. `PROBES.md` derives every expected quantity. Catalogue cue certificates and raw-reader certificates are deliberately kept separate: some predicates in the public coincidence catalogue require a richer reader than its raw observation, and the new cue-access diagnostics report that mismatch.

The only global non-improvability claims are those proved over explicit admissible classes in `PROOFS.md`; a two-candidate Pareto result does not rule out a third design.
