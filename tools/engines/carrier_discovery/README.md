# Q97 deliverables

Read `Q97-resolution.md` for the outcome and scope. `PROOFS.md` gives the complete corrected theory and refutations. The unrestricted synthesis request is false; the executable solver is complete for the explicitly declared finite coordinate profiles in `SCHEMA.md`.

## Replay

Requires Python 3.10 or later; all imports are from the standard library. Run from the extracted `Q97` directory:

```bash
python3 -I checker.py
python3 -I test_suite.py --require-holdout
python3 -I forgery_suite.py
python3 -I theory_checks.py
python3 -I review/review_checks.py
```

The checker does not import or execute `engine.py` or any sibling module. Its default command checks the frozen files and every training/holdout certificate, bound to the corresponding source. Its standalone mode works with only the checker and two JSON files in an otherwise empty directory:

```bash
python3 -I checker.py probes/10_split.certificate.json --spec probes/10_split.spec.json
```

## Derive a new certificate

```bash
python3 -I engine.py probes/10_split.spec.json > derived.json
python3 -I checker.py derived.json --spec probes/10_split.spec.json
```

Use `--spec` when checking a claim about a particular source. A certificate's embedded source and self-reported hash do not authenticate which source was intended.

For the separate general rational matrix-affine construction:

```bash
python3 -I theory_checks.py --linear probes/02_matrix_nonmedial.spec.json
```

That command derives a universal operator-stable quotient and exact rational matrices from the operation tables. It does not certify relations or implement unrestricted geometric synthesis.

## Contents

- `PROOFS.md`, `Q97-resolution.md`, `SCHEMA.md`: mathematical resolution, request audit and exact formats.
- `engine.py`, `checker.py`: separately implemented finite synthesis and standalone verification.
- `build_probes.py`, `probes/`: deterministic opaque training specifications and certificates.
- `test_suite.py`, `forgery_suite.py`, `theory_checks.py`: independent expectations, adversarial checks and exact mathematical examples.
- `FREEZE.json`, `HOLDOUT-PROTOCOL.md`, `holdout/`: precommitted file hashes, construction protocol, new hybrid sources and exact first-attempt receipt.
- `receipts/`: observed test/replay results.

The resource vectors count continuous axes, discrete endpoint axes and wire ports. They do not measure human readability. The engine's `impossible` means impossible in the named profile or its direct-product suite, not in every geometric language. The reports include explicit examples where a rejected profile has a realization in a broader geometric family.
