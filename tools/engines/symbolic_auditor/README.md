# Q102 exact continuous auditing and native proof synthesis

Start with [Q102-resolution.md](Q102-resolution.md). [PROOFS.md](PROOFS.md) gives the theory and counterexamples; [SCHEMA.md](SCHEMA.md) specifies the executable fragment and trust boundary.

## Replay

Python 3.10 or later is required for the test suite's standard-library inventory check. No third-party packages are used.

```sh
python3 -B -I test_suite.py
python3 -B -I -O test_suite.py
python3 -B -I forgery_suite.py
```

These commands read existing inputs and certificates, generate fresh certificates in memory, compare them, verify them in isolated subprocesses, verify the freeze when present, and check that package bytes are unchanged. They do not generate or rewrite fixtures, reports, manifests, or holdout receipts.

To synthesize a new report:

```sh
python3 -I engine.py probes/02-repairs-and-pareto.json -o new-certificate.json
python3 -I checker.py new-certificate.json
python3 -I -O checker.py new-certificate.json
```

`checker.py` can be copied alone to an otherwise empty directory. Supply a certificate on standard input or copy a certificate beside it. It never reads the producer, documentation, tests, or any sibling module.

## Package contents

- `engine.py`, `checker.py`: each a complete standard-library executable.
- `PROOFS.md`: general theory, corrected claims, full algebra-kernel proof notes, and source attribution.
- `SCHEMA.md`: strict exact input/certificate schemas.
- `probes/`, `certificates/`: contrasting development probes and their complete exact reports.
- `tests/`: arithmetic, synthesis, candidate, and independent-review regressions.
- `test_suite.py`, `forgery_suite.py`: non-mutating replay and adversarial commands.
- `FREEZE.json`: pre-holdout hashes of the core, documentation, tests, and probes.
- `holdout/`: post-freeze independent inputs, committed expectations, first-run records, and certificates.
- `evidence/`: validation and clean-room receipts.
- `prior-freeze/`: the earlier immutable version and its passing first blind holdout, preserved before the final requirements extensions.
- `PACKAGE-SHA256.json`: final content inventory, excluding itself.

## Scope

Public candidate and proof declarations admit arbitrary positive finite geometric/joint dimension. Complete auxiliary CAD is used where a finite obligation introduces more variables. Declared rational gesture families receive exact universal validity and commanded-event audits; the separate segment/repair-segment witness search has its stated rational endpoint bound. Native proof synthesis is complete for the declared finite construction grammar. No result claims complete rational-path generation, unrestricted geometric synthesis, or decidable unbounded gesture reachability.

General quantified CAD can require substantial time and memory. Proved reductions handle relative boundaries, polynomial time events, attained minima, verified positive bounds, and interval separation before the complete quantified fallback. Resource exhaustion is inconclusive, never evidence that a theorem is false.

The checker uses the same audited algorithms as the producer, embedded independently in a standalone file. This is process isolation and exact recomputation, not algorithmic diversity between two separate implementations. The holdout is blind under the documented separate-agent protocol; hashes alone do not establish external provenance.
