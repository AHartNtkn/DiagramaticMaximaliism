# Q99 — Theory and replay package

Read [Q99-resolution.md](Q99-resolution.md) for the consolidated answer, [PROOFS.md](PROOFS.md) for the formal results and their proofs, and [SCHEMA.md](SCHEMA.md) for the exact executable language.

The unrestricted specification is refuted by explicit impossibility theorems. The implementation certifies a stated policy-relative fragment. The positive verdict does not assert that historical provenance or indispensable geometric contribution can be recovered from final coordinates.

## Run everything

Use Python 3. No third-party packages are required. From this directory:

```sh
python3 -I replay.py
```

This checks the four frozen hashes, runs the semantic and kernel tests, runs the independently authored forgery suite, replays the public certificates, and reruns the blind holdout without changing its preserved first-attempt record. The complete current replay log is written to `evidence/latest-replay.json`.

## Check certificates without the engine

```sh
python3 -I checker.py --freeze FREEZE.json certificates/midpoint.cert.json
python3 -I checker.py certificates/square_induction.cert.json
python3 -I checker.py < certificates/collapsed_crossing.cert.json
```

`checker.py` is standalone. It uses only the Python standard library and has no sibling imports. It can be copied to an otherwise empty directory and supplied a certificate over standard input. The `--freeze` option additionally needs the manifest and its four named files.

For a valid certificate, exit status 0 means **the supplied diagnosis was verified**. A verified rejection diagnosis is therefore also a successful checker execution. The JSON `verdict` distinguishes a proved native theorem from a sound post-hoc display, an omitted-case refutation, or a substrate countermodel. Exit status 1 and `INVALID_CERTIFICATE` mean the evidence failed its contract.

## Audit a candidate

```sh
python3 -I engine.py probes/pythagorean_strong.json -o pythagorean-result.json
python3 -I checker.py pythagorean-result.json
```

The untrusted search engine writes an envelope only after kernel verification. Search failure prints `INCONCLUSIVE` and exits with status 2. It does not prove that a theorem is false, that no proof exists, or that an ambient axiom is necessary. For an unsuccessful command, no new certificate is written; an older file at the requested output path is not a result of that failed attempt.

## Files

| File or directory | Purpose |
|---|---|
| `Q99-resolution.md` | Consolidated answer and requirement-by-requirement disposition |
| `PROOFS.md` | General theory, obstruction proofs, executable soundness, and scope |
| `SCHEMA.md` | Exact JSON syntax, evidence obligations, and semantics |
| `engine.py` | Bounded proof and rational-countermodel search |
| `checker.py` | Standalone exact verifier |
| `test_suite.py` | Semantic, boundary, minimum-support, and parsing tests |
| `forgery_suite.py` | Independent accepted baselines, adversarial mutations, and standalone replay |
| `make_probes.py` | Regenerates the eight public candidate specifications |
| `probes/` | The eight public specifications across four contrasting families |
| `certificates/` | Accepted certificates for those eight specifications |
| `FREEZE.json` | SHA-256 commitments made before blind-author dispatch |
| `holdout/inputs/` | Independently authored post-freeze specifications |
| `holdout/EXPECTED.json` | Expected diagnoses committed before execution |
| `holdout/INPUT_MANIFEST.json` | Input hashes bound to the core freeze |
| `holdout/AUTHOR.md` | Independent mathematical rationale and authorship protocol |
| `holdout/FIRST_ATTEMPT.json` | Preserved first execution, including stdout, exits, input and core hashes |
| `holdout/certificates/` | Certificates emitted during that first execution |
| `run_holdout.py` | Exclusive first-attempt recording and separate replay mode |
| `replay.py` | Complete verification entry point |
| `evidence/` | Reproducible public results, forgery results, and replay records |

## Blindness and hash limits

The holdout author was dispatched with no parent conversation history after the four-file freeze. The author was instructed to read only `SCHEMA.md` and `FREEZE.json`, and to submit inputs and expectations without running the engine or checker. The first execution preserves successes and failures. Later replays use temporary output files and do not replace that record.

SHA-256 commitments detect changes to committed bytes. They do not by themselves prove author ignorance, first-attempt chronology, or an externally attested creation time. The package records the session protocol without making those stronger claims.
