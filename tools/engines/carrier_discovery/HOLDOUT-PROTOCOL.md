# Precommitted holdout protocol

## Frozen before construction

Freeze `engine.py`, `checker.py`, `SCHEMA.md`, `PROOFS.md`, `theory_checks.py`, `build_probes.py`, `test_suite.py`, `forgery_suite.py`, this protocol and all training specifications/certificates. `FREEZE.json` records their exact SHA-256 digests. No post-freeze fix may be described as an attempt-one pass with the original frozen program.

## Independent construction

After the manifest exists, give a new agent the schema, protocol and mathematical task, without a previously designed holdout source. The agent constructs at least two new finite opaque hybrid sources, with different operation signatures or semantics from all training inputs:

1. A positive hybrid combines at least two independently stated structural signatures and has faithful realizations in at least two profiles.
2. A negative hybrid combines structural signatures and has an exactly checkable eliminated profile; include a combined impossibility case if it can be obtained without weakening the schema.

The source JSON may include only fields allowed by `SCHEMA.md`: no coordinates, basis hints, domain labels or operation-role tags. Symbol names and state indices must be scrambled. Descriptive mathematical explanations belong in a separate construction note.

The agent may reason about the construction before executing it, but may not run the engine or checker on candidate holdout inputs before the recorded first attempt. Write the finished source files and record their SHA-256 digests before the first engine invocation. Do not repair a source after seeing a first-attempt result.

## Attempt-one receipt

Use `holdout/NAME.spec.json` and `holdout/NAME.certificate.json`. The certificate file is the exact compiler stdout, including its final newline. Capture stdout, stderr and exit status for the first compiler invocation and the first independently bound checker invocation. A failure remains in the receipt.

The machine-readable `holdout/attempt-1.receipt.json` has:

```
{
  "schema": "q97.holdout-receipt/1",
  "attempt": 1,
  "freeze_sha256": "SHA-256 of the complete FREEZE.json bytes",
  "frozen_sha256": {"engine.py":"digest", "checker.py":"digest"},
  "cases": [
    {
      "name":"file stem",
      "spec_file_sha256":"digest recorded before synthesis",
      "certificate_file_sha256":"digest of exact compiler stdout bytes",
      "engine":{"argv":["actual arguments"],"returncode":0,"stdout":"exact output","stderr":"exact output"},
      "checker":{"argv":["actual arguments"],"returncode":0,"stdout":"exact output","stderr":"exact output"}
    }
  ]
}
```

Record a separate construction note with the mathematical expectation, why the cases are new, the two structural signatures, the source-writing and execution order, and the limit of the blindness claim. Digests prove byte identity, not an externally authenticated timestamp. Separate-agent construction and the transcript establish the recorded workflow; do not claim a cryptographic proof of ignorance.

## Replay gate

After the first attempt, without modifying frozen files, run:

```bash
python3 -I checker.py
python3 -I test_suite.py --require-holdout
```

The first command checks every bundled certificate against its separate source and verifies every digest in the freeze manifest. The second also checks that the recorded attempt used those executable bytes and that the certificate files equal the recorded unmodified stdout. Neither command needs network access or third-party packages.
