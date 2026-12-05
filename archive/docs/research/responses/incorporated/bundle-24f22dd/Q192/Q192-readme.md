# Q192 deliverables

## Read or teach

- `Q192-resolved.md`: the complete design derivation, proofs, reconstruction procedure, answer key, scope, costs, graphic-design test, and evidence boundaries.
- `Q192-figure.png` / `Q192-figure.svg`: the single teaching figure, including its legend and prompts.
- `Q192-transfer-tasks.md`: the later native problems only. Give this file and blank paper to the reader after removing all lesson materials. Do not supply this README, the report, or the answer-containing materials during the test.
- `Q192-baselines.md`: complete instructor materials for four matched teaching conditions, practice, feedback, and a proposed study protocol.
- `Q192-ablation.png` / `Q192-ablation.svg`: the endpoint-identification comparison.
- `Q192-immediate-baseline.png` / `Q192-immediate-baseline.svg`: the drawing designed to make the shown answer directly readable.

## Reproduce the checks

Use Python 3.10 or newer. The verifier uses only the standard library. Keep `Q192-figure-data.json` beside it.

```bash
python Q192-verify.py --output Q192-verification.json
```

The command validates the solver, exact witnesses and refusals, finite scope recognizer, native transfer cases, the actual exported figure incidences, the endpoint-splitting comparison and repair, and local state relabellings. It compares 118,858 finite graph/pin cases against exhaustive assignment enumeration. `Q192-verification.json` is the completed result.

## Rebuild the figures

The drawing script requires Matplotlib and writes all six PNG/SVG files plus the figure-data JSON:

```bash
python Q192-draw.py
```

Run the verifier after rebuilding to check the exported semantic connections. Rendering uses the Agg backend and does not require a display server. The renderer draws exact mathematical connections; it does not generate an approximate image from a natural-language prompt.

## Evidential status

The mathematical claims have proofs in the report. The executable checks validate finite cases and the specified tracing operations. No human learning experiment was conducted, and no comparative human-learning advantage is claimed.
