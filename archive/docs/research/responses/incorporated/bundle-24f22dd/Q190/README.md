# Q190 — complete resolution and replay

Open `Q190-resolution.md` for the full argument, exact constructions, proofs, controls, and scope. Open `Q190-gallery.html` for the finished figures and an offline interactive replay. The HTML is self-contained and makes no network requests.

## Rebuild

Use Python 3.10 or later. Only its standard library is required.

```sh
python3 build_gallery.py
```

This runs the native checks, compares the constructive optimum with exhaustive searches, and regenerates the JSON, five SVG figures, and HTML gallery. The included PNG previews are raster exports of the four main SVGs; they are not required by the checks or gallery. They can be recreated with Inkscape if desired.

To check the gallery's own JavaScript using Node's standard library:

```sh
node verify_gallery.cjs
```

This verifies physical returns, native checks, route choices, and edit-selection state. It uses a minimal DOM adapter and does not claim to test browser layout.

## Apply to a fresh native source

The constructive solver needs no authored drawing, color interpretation, gap, name placement, or feature list:

```sh
python3 token_synthesis.py --constructive \
  --partition '[["u","w"],["v"],["x","y"]]' \
  --widths 5,7 --pigments 3 --actions pigment,flood --p 1/3 \
  --output new-designs.json
```

For a small instance, omit `--constructive` to enumerate every assignment and verify the same optimum. Enumeration grows as `choose(W,n) * n! * pigments**n`; the constructive mode uses the proved formulas.

The implemented scope requires one separately addressable cell per native name and one designated primary command for every seed. Labels are outside the selectable field. Costs count commands after seed location. The parameter `p` is a conditional probability of executing the alternate command; it is not a measured human error rate.

To produce a finished SVG for the fresh source directly:

```sh
python3 build_gallery.py \
  --partition '[["u","w"],["v"],["x","y"]]' \
  --widths 5,7 --pigments 3 --p 1/3 --output-dir fresh
```

The resulting `fresh/new-diagrams.svg` includes the generated labels, pigment assignments, convention, costs, and exact conditional loss. The accompanying JSON records native checks for every seed and operation.

## Files

| File | Purpose |
|---|---|
| `Q190-resolution.md` | Complete report and proofs |
| `Q190-gallery.html` | Self-contained finished drawings and interactive native replay |
| `token_synthesis.py` | Exhaustive and constructive synthesis from a native partition |
| `geometric_controls.py` | Exact trajectory and interface operations, native laws, and figures |
| `build_gallery.py` | Reproducible build and mathematical checks |
| `verify_gallery.cjs` | Checks the gallery's JavaScript outputs and interaction state |
| `token-results.json` | Complete finite-search results and per-query native effects |
| `fresh-five.json` | Exhaustive verification on a different five-name source |
| `constructive-fresh-five.json` | Direct construction for that fresh source |
| `fresh-five.svg` | Finished diagrams for that fresh source |
| `geometric_controls.json` | Exact coordinates, branch histories, native state/edit checks |
| `gallery-verification.json` | JavaScript verification result |
| `token_synthesis.svg` | Synthesized class-selection designs |
| `trace_controls.svg` | Matched intended traces with different conditional terminal loss |
| `history_controls.svg` | Endpoint/history distinction and alternate temporal convention |
| `seam_controls.svg` | Wire-free independent and locked cut controls |

The finite models and conditional controller guarantees are fully specified. No human-observation claim is made.
