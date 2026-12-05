# Q194 reproduction

Read `Q194-resolution.md` for the complete conditional construction, proofs, diagrams, comparisons, and handoff.

## Check the mathematical results

From this directory, using Python 3.10 or newer:

```bash
python q194.py --check-only
python q194_independent_check.py
```

Both checks use only the Python standard library. The main check writes `Q194-verification.json` and the constructed, non-empirical `Q194-transcripts.json`. The independent check prints its full JSON report; the bundled copy is `Q194-independent-verification.json`.

## Rebuild the figures

With Matplotlib installed:

```bash
python q194.py
```

This produces five SVG figures and five PNG copies under `figures/`. No network access is used. All marks, labels, profile equalities, arrow incidences, and coordinates are generated from the native calculations. Arrow routing is checked against every unrelated plate.

## Files

| File | Purpose |
|---|---|
| `Q194-request-01.md` | Original request, unchanged. |
| `Q194-resolution.md` | Complete response, including every figure's semantics and exact incidence data. |
| `q194_model.json` | Production process only: token types, setup outcomes, and execution laws. |
| `q194_fresh_case.json` | Independently specified archive graph, expected results, changed law, and provenance. |
| `q194.py` | Native calculation, separating-probe search, constructed transcript generation, graph construction, exact checks, and plotting. |
| `q194_independent_check.py` | Independent token-consumption checker; does not import the main implementation or fixtures. |
| `Q194-transcripts.json` | Two complete constructed singleton-review transcripts, with native witnesses. |
| `Q194-verification.json` | Main finite calculation and readback results. |
| `Q194-independent-verification.json` | Independent verifier's output. |
| `figures/` | Probe, two singleton constructions, two demand constructions, fresh graph constructions, and changed-law constructions. |

The response policies are simulated. There were no human participant observations. The code verifies mathematical consequences and prescribed diagram readings, not human recognition or preference.
