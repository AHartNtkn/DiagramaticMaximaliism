# Q196 request 02 — complete resolution

Read `Q196-resolution.md` for the complete argument and requirement-by-requirement resolution. Open `Q196-reader.html` in a browser for the self-contained interactive figure: choose a request, record both predictions, and reveal the native evidence. It makes no network requests and requires no server.

## Main artifacts

| File | Purpose |
|---|---|
| `Q196-resolution.md` | Complete solution, proofs, control, cost comparison, and scope. |
| `Q196-reader.html` | Interactive request, premise, grounding, and use changes with prediction gating. |
| `figures/transfer.png` and `.svg` | Reviewed comparison figure before the selected-query verdict. |
| `figures/control.png` and `.svg` | Supplied portions/amplitudes diagnostic, with both mark meanings. |
| `figures/native-staffing-grid.png` and `.svg` | All 25 worker-choice cells, with 21 admissible assignments. |
| `figures/native-telemetry-atlas.png` and `.svg` | All 81 ternary configurations, grouped by native active set and output. |
| `results/` | All five complete native derivations and exact observation plans. |
| `verification/summary.json` | Latest completed verification summary and runtime versions. |

## Reproduce the checks

From this directory:

```sh
python3 verify_all.py
```

This runs the exact producer comparison, independent checker, twenty checker tests, fresh designer-output reproduction, fixture audit, exact control arithmetic, SVG geometry decoder, native-figure verifier, and 84 reader interactions. The full check requires Python, Node, Matplotlib, and Pillow. The mathematical subset needs only Python's standard library:

```sh
python3 verify_all.py --math-only
```

The scripts resolve input paths relative to themselves, so invoking `verify_all.py` by an absolute path from another directory also works. Verification preserves the historical designer output, frozen inputs, original reviewer prediction, reviewed PNG, and visual-inspection record. It writes replaceable reproduction copies and logs under `verification/`.

## Regenerate artifacts

The following commands generate deterministic mathematical results and the comparative reader:

```sh
python3 derive.py --all
python3 render_comparison.py --png
python3 build_reader.py
node ui_check.js
```

These additionally regenerate the supplied diagnostic and native baseline images:

```sh
python3 control_figure.py
python3 render_native_baselines.py
```

Image generation uses Matplotlib, Pillow, and PyMuPDF. The precise versions used for the delivered artifacts are recorded in `verification/summary.json` and `requirements-render.txt`. The finished HTML, SVGs, and PNGs can be inspected without installing those packages.

A native-baseline regeneration resets its separate visual-inspection status to pending. A different renderer or installed font can change raster bytes. Do not rewrite historical hashes or reviewer records to pretend a new image was the one originally reviewed; retain a new inspection record when changing the rendering.

## Provenance and independent work

`PROTOCOL.md` and `inputs/transfer-native.*` were frozen before the independent application. `designer-derivation.md` records the native diagram choices before the comparative derivation. `fixture-audit.md` discloses the fixture author's anticipated answer only after that application. `reviewer-prediction.md` records figure-only answers; `reviewer-readback.md` records the later native check without changing the original prediction.

The historical designer derivation ends with parent implementation steps still pending at that original stage. Those steps are completed by the delivered figures, reader, prediction/readback records, and verification summary. `final-review.md` audits the complete result. The historical derivation is preserved rather than rewritten to claim those later events had already happened.

The fixture is a stipulated mathematical case. The independent designer and reviewer were separate agent contexts. No physical calibration, human experiment, probability over installations, or measured superiority of diagrams is claimed.

## Meaning limits

The comparison concerns native service-admission guarantees for corresponding request roles. Staffing requires an admissible assignment; telemetry requires exact channel-bit recovery for every active message with the active-channel list known. A decided admission question need not supply a client-labelled decoder independently of the missing installation. The report states exactly when surviving interpretations agree and what the permitted observations can separate.

The finite relation functions do not automatically interpret arbitrary mathematical prose. Projection and implication checks operate on justified finite relations. The minimum display-clause search is restricted to capacity and minimal forbidden-subset clauses on downward-closed Boolean request families. Observation optimality is for the declared deterministic, unit-cost test family.
