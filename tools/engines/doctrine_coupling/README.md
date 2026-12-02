# Q91 — compositional multi-doctrine receipts

This is the self-contained response package for `Q91-request-01.md`.
Start with `Q91-resolution.md`; the full arguments are in `PROOFS.md`.

## Run the complete replay

Requires Python 3.12 or later and Node.js with BigInt support. The release was
executed with Python 3.12.16 and Node 24.22.3. No Python or Node packages need to
be installed. All native reference sources needed for replay are included.

```sh
python3 -B run_all.py --require-holdout
```

The replay validates frozen source bytes; regenerates and checks every
mathematical receipt; launches copied checkers with `-I` from unrelated
working directories; runs the unit, forgery and independent JavaScript suites;
reruns the actual pinned Q83/Q86/Q87/Q88 producers and native checkers; checks
native-to-Q91 agreement; and verifies the unchanged first-attempt holdout.

Individual commands:

```sh
python3 engine.py fixtures/world1.json /tmp/q91-receipt.json
python3 -I checker.py fixtures/world1.json /tmp/q91-receipt.json
python3 -I forgery_suite.py
node test_workbench.js agreement-vectors.json
python3 -B interop.py --out /tmp/q91-native
```

`engine.py` writes only the requested output. `checker.py` prints one JSON
verification result and returns status zero on acceptance. Give
`--expect-root` a previously trusted bundle digest when authentication against
replacement is required. Copying the digest from the untrusted bundle itself
does not authenticate it.

## Interactive workbench

Open `workbench.html` directly in a browser. It is one offline HTML/SVG file
with no remote dependencies. It offers exact point inputs and drag probes,
product-versus-coupled repair squares, isometric-versus-weighted symmetry,
finite pullback conflicts, exact-versus-greedy Pareto pruning, typed wiring,
and inspection of all embedded development receipts. Imported receipts are
shown with their declared provenance; the browser does not claim to rerun the
Python receipt kernel.

The exact JavaScript algorithms and embedded data were executed and compared
with Python. A browser-rendering attempt in the preparation environment was
blocked by the cloud browser connection and URL policy. Consequently the
release records browser rendering as unverified; no screenshot is presented
as evidence of a successful browser run.

## File map

| File or directory | Purpose |
|---|---|
| `REQUEST.md` | Verbatim request |
| `Q91-resolution.md`, `PROOFS.md` | Resolution, corrected statements and complete arguments |
| `SCHEMA.md`, `q91.receipt.schema.json` | Exact data contracts and JSON structural schema |
| `engine.py` | Generic exact certificate producer and pipeline compiler |
| `checker.py` | Standalone verifier; standard-library imports only |
| `fixtures/` | Three development inputs and their canonical receipt bundles |
| `holdout/` | Post-freeze unseen input, receipt and first-attempt record |
| `FREEZE.json` | SHA-256 source/proof/schema freeze manifest |
| `HOLDOUT-PROTOCOL.md`, `HOLDOUT-REPORT.md` | Precommitted procedure and post-freeze observations |
| `REPLAY-RESULT.json` | Full release replay evidence |
| `RELEASE-MANIFEST.json` | Every delivered file's digest, except the manifest itself |
| `forgery_suite.py`, `test_suite.py` | Isolated adversarial and semantic checks |
| `workbench.html`, `test_workbench.js`, `agreement-vectors.json` | Offline UI and independent exact arithmetic checks |
| `INTEGRATION.md`, `interop.py`, `UPSTREAM-SOURCES.json` | Real upstream contracts, source pinning and adapters |
| `upstream/`, `upstream-runs/` | Unmodified source references and actual native evidence |

The compiler/checker have no floating-point literals, Python `assert`
statements, sibling imports, or world-name dispatch. Vendored native source
files retain their original bytes and are audited under their own contracts.
The standalone Q91 checker never imports or executes them.
