# Q185 complete resolution

Start with **Q185-resolution.md**. Its figures are in `generated/`; keeping the
directory structure makes the report's relative image and evidence links work.

The package provides one bounded design procedure, three native target packets,
a matched donor-law intervention, actual SVG/PNG diagrams, native proofs, a full
rejection ledger, and separate checks of the native mathematics, source-account
equivalence, and exported graphical readings.

## Reproduce

Use Python 3.10 or later. Core computation, SVG output, and all certificate
checks need only the standard library. If Matplotlib is installed, the same run
also produces PNG previews; otherwise the SVG deliverables remain available.

Run these commands in this directory:

```bash
python3 design.py
python3 illustrations.py
python3 independent_checks.py > independent_checks.json
python3 source_equivalence.py
python3 check_export.py
```

The input and engine hashes in `generated/evidence.json` are checked before the
SVG export tests. Regenerate the evidence after changing the engine or inputs.
`MANIFEST.sha256` records the distributed revision; regeneration intentionally
creates a new revision if the programs or data have changed.

## Files

| File | Purpose |
|---|---|
| `Q185-resolution.md` | Full answer, diagrams, definitions, proofs, boundaries, and request-coverage table |
| `inputs.json` | Native source and target data; no successful target drawing or mark dictionary |
| `design.py` | Generated donor-account search, target chart/relation search, SVG rendering and graphical decoder |
| `illustrations.py` | Source artifact and failed literal-incidence illustration, derived from the input packet |
| `independent_checks.py` | Native mathematical checks without importing the design engine |
| `source_equivalence.py` | Independent regular-language certificates for all surviving donor expressions |
| `check_export.py` | Export decoding and four targeted corruption tests; no synthesis or rendering calls |
| `independent_checks.json` | Native verification output |
| `generated/evidence.json` | Full probe, candidate, rejection, witness, ambiguity-recovery and figure record |
| `generated/summary.json` | Compact run results |
| `generated/source_equivalence.json` | Universal equivalence certificates for the 49 and 19 source-expression survivors |
| `generated/export_checks.json` | Actual SVG reader transcripts and corruption-test outcomes |
| `generated/*.svg` | Exact vector figures |
| `generated/*.png` | Inspected previews of the same vector figures |

The target SVGs print the question and native rule data, not a precomputed
yes/no conclusion. In a slot header, `x?` means the truth value of `x > 0`; `x`
without a question mark means the exact count. A point denotes the native
states with its displayed tuple. An action word from the known initial state
recovers a particular native witness.
