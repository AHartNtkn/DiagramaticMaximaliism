# Q196: derive a comparison and its residual experiment

Read `Q196-resolution.md` for the mathematical construction, proofs, native examples, scope, grounding limits, cost comparison, and requirement-by-requirement resolution.

Open `figures/comparisons.html` for the complete standalone reader. It selects among every retained maximum alignment and every shortest test and native lift. Read the ring/disk relation, predict the result, then reveal the source checks. No network connection is required.

Open `render-edge-check/comparisons.html` for the inconsistent-grounding case and the changed account in which the information discrepancy dissolves.

## Reproduce

The mathematical engine, certificate checker, figure generator, and tests use Python 3.10+ and its standard library. The optional interaction harness uses Node.

```sh
python3 reproduce.py
python3 checker_selftest.py
python3 check_figures_selftest.py
node check_reader.js figures/comparisons.html
```

`reproduce.py` derives and independently checks all twelve inputs, rebuilds the SVGs and standalone reader, checks their mathematical geometry, and writes `verification.json`. It preserves the independently supplied original memory fixture. The eleven certificate tests and six figure tests include deliberate false-certificate and false-drawing mutations.

The delivered PNGs are rasterized copies of the SVGs. To regenerate PNGs when PyMuPDF is installed, run:

```sh
python3 export_figures.py
```

## Run the original independent transfer fixture

```sh
python3 engine.py inputs/heldout.json --out results/heldout.json
python3 checker.py results/heldout.json
python3 render.py results/heldout.json --out heldout-figure
```

The default limits are eight generated effects per account and word length four. They can be changed with `--max-effects` and `--bound`. A budget error is not a proof of absence. All-length agreement is asserted only under the independently checked isomorphism condition.

## Input access

Each input has `title`, `goal`, `left`, and `right`. Each side supplies either:

- `kind: actions`, a nonempty `states` array, and a nonempty `primitives` dictionary of complete successor-index arrays; or
- `kind: measurements`, a nonempty `worlds` array, and a nonempty `readouts` dictionary of complete exact-value arrays.

Local names do not supply a cross-account dictionary. Measurements must be exact and nondisturbing. All labels must be normalized so that canonical JSON equality agrees with the intended native equality. Arithmetic expressions need normalization in the native adapter. The supplied inputs are complete examples, including descriptions of how their tables were derived.

Optional `grounding` clauses are exact primitive alignments or required primitive distinctions; see `inputs/knowledge_anchored.json` and `inputs/inconsistent.json`. They filter candidates before the maximum common quotient is selected. `goal` records a human purpose; no natural-language grounding inference is claimed.

## Evidence

| File | Purpose |
| --- | --- |
| `PROTOCOL.md` | Discovery contract fixed before the independent memory fixture was chosen |
| `make_inputs.py` | Exact native constructions for the supplied mathematical examples and controlled changes |
| `engine.py` | Effect closure, complete maximum bridge search, and shortest bounded residual tests |
| `checker.py` | Independent native semantics, bridge completeness, probe completeness, and certificate checking |
| `checker_selftest.py` | Certificate corruption checks and exhaustive three-element monoid oracle |
| `render.py` | Quotient-fibre drawings and standalone prediction/check reader |
| `check_figures.py` | Complete frame coverage and actual geometry/label decoding |
| `check_figures_selftest.py` | Deliberately corrupted figure checks |
| `check_reader.js` | Reader interaction logic exercised in a minimal DOM harness |
| `heldout-audit.md` | Independent mathematical proof of the memory comparison |
| `heldout-independent-check.py` | Independent memory-specific verification and full transport checks |
| `heldout-provenance.json` | Fixed protocol and input hashes and the within-session transfer sequence |
| `verification.json` | Last complete native/bridge/probe/geometry verification and local timing record |
| `validation-log.json` | Final test-suite and reader interaction receipts |
| `manifest.json` | Exact delivered file sizes and SHA-256 digests |

The report's unconditional claims quantify over every retained bridge. A displayed bridge is an explicit conditional choice. Equality of action effects means equality of functions on all native states. Equality of measurement effects means equal distinguishability of world pairs, not equal calibrated readout values. The figures make no claim about faster human reading.
