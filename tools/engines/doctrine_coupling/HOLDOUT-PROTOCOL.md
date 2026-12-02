# Q91 pre-freeze holdout protocol

This document is fixed before a fourth world is selected, generated, or
inspected. The development worlds are the three inputs in `fixtures/` and the
separately identified native interoperability suite.

## Freeze and selection

1. Finish all code, proof, schema, UI and development validation changes.
2. Write `FREEZE.json` with SHA-256 of every delivered pre-freeze file whose
   suffix is `.py`, `.js`, `.html` or `.md`, plus the JSON schema, agreement
   corpus, upstream source manifest, development inputs/receipts and native
   input/receipt evidence. Omit `PLAN.md` and generated audits. Never rewrite
   the manifest after selection.
3. Dispatch an independent agent after the manifest is written. The agent may
   read `SCHEMA.md`, `PROOFS.md`, and the generic compiler/checker. It must not
   modify any frozen file. No fourth-world candidate has been supplied to it.
4. The agent selects a new subject and fresh rational/finite parameters and
   writes only data to `holdout/input.json`. It must use at least three
   distinct doctrine types, an actual nontrivial pullback binding, a checked
   commutation claim or exact defect, and an exhaustively computed joint
   Pareto front. The meaning of its parameters must be documented.

## Attempt 1

The agent hashes every frozen path immediately before running the compiler.
It runs `engine.py input.json receipt.json` exactly once, then runs a copied
`checker.py` with `python3 -I` in a directory without sibling implementation
files. It records the first compiler/checker results even if they fail.
Failure is not relabeled as a successful first attempt, and it does not permit
editing a frozen file.

On success, `holdout/attempt-1.json` records at least:

- `attempt: 1`, `compiled: true`, `verified: true`;
- the SHA-256 of `FREEZE.json` and canonical input and receipt root digests;
- the complete `frozen_before` and `frozen_after` path-to-digest maps;
- compiler/checker commands, exit status and output;
- explicit expected mathematical checks and their observed results.

`HOLDOUT-REPORT.md` is a post-freeze observation report, not new proof or
implementation code. The post-freeze artifact may add this report and holdout
JSON, but no `.py`, `.js` or `.html` source and no altered proof/schema file.

## Replay and interpretation

`python3 -B run_all.py --require-holdout` regenerates the holdout receipt,
requires byte equality with its preserved first-attempt receipt, checks the
first-attempt root, and rechecks every frozen byte before and after replay.
Later replay executions verify the same recorded experiment; they do not
replace the recorded first attempt or select another holdout.

This procedure establishes an auditable within-session order and unchanged
source bytes. A self-issued hash manifest is not an independent timestamp,
a signature from an external experimenter, or proof of novelty relative to
unseen prior work. The experiment tests transfer of the declared algorithms;
it does not prove unrestricted mathematical synthesis.
