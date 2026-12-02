# Q101 — Reproducible resolution bundle

Start with `Q101-resolution.md`. Mathematical proofs are in `PROOFS.md`; the exact executable policy and certificate format are in `SCHEMA.md`. `Q101-request-01.md` preserves the supplied request.

## Full read-only replay

From the extracted bundle directory:

```sh
python3 -I verify_freeze.py --require-holdout
python3 -I test_suite.py --require-holdout
python3 -I forgery_suite.py
python3 -I theory_checks.py
python3 -I -O theory_checks.py
```

The test and forgery commands copy the verifier into temporary empty directories, run normal and optimized isolated interpreters, and check that no bundle file changes. The full test command verifies every saved initial/holdout certificate against deterministic recompilation, also tests independently renamed/reindexed specifications, and checks exact profile costs/frontiers. The seven-point incidence probe takes longer than the smaller algebra probes; no timeout is classified as mathematical impossibility.

## Verify a saved certificate directly

```sh
python3 -I checker.py probes/p003.json certificates/p003.certificate.json
python3 -I -O checker.py probes/p003.json certificates/p003.certificate.json
```

`checker.py` is fully standalone. Only its two JSON inputs are needed for a complete certificate replay; it does not import `engine.py` or any sibling module. With no arguments it runs an embedded exact affine/Euclidean control, even from an empty working directory.

## Compile another opaque specification

```sh
python3 -I engine.py probes/p008.json
```

The compiler emits one complete certificate on standard output. The supplied source must follow `SCHEMA.md`; it cannot carry domain hints or coordinates. The compiler is complete for the frozen 31-profile policy. General unbounded forcing theorems and the scope of each exclusion are stated separately.

`make_probes.py` is the explicit initial-probe generator. It writes probe files and is deliberately excluded from the read-only test commands. It never constructs the blind holdouts.

## Evidence

- `certificates/`: deterministic certificates for the eleven initial probes.
- `holdout/`: post-freeze specifications, their pre-execution hashes, attempt-one certificates, and replay evidence.
- `FREEZE.json`: pre-holdout SHA-256 manifest.
- `VALIDATION.json`: final measured replay results.
