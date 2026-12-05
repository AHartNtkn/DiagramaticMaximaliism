# Q193 reproducibility bundle

`Q193-resolution.md` is the complete resolution. Open `generated/Q193-gallery.html` for the standalone figure and native evidence interface. The gallery initially withholds the conclusion and any selected comparison.

## Reproduce

Use Python 3.10 or newer and Pillow. The renderer uses DejaVu Sans from `/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf`.

```bash
python q193.py --output generated
```

No network requests are made. The command rebuilds the native data, PNG and SVG figures, standalone HTML, and verification JSON. It checks the exported PNG pixel data against an independent exact native calculation. Its all-input mathematical guarantees are proved in the report; finite checks are reported with their precise scope.

## Files

- `q193.py`: complete source generator, graph solver, uniform raster/SVG renderer, independent pixel observer, controls, prime-coordinate calculation, exact numeral repair, and checks.
- `generated/Q193-native.json` and `generated/Q193-native.csv`: all 66 supplied reports. The JSON also supplies the independently defined source model and scores.
- `generated/Q193-registered.png` / `.svg`: source-derived order, native vectors placed by the reference equations.
- `generated/Q193-id-order.png` / `.svg`: ratio-only arrangement in ordinary ID order.
- `generated/Q193-translated.png` / `.svg`: the same native vectors and labels with independent translations.
- `generated/Q193-tolerance.png` / `.svg`: changed rounded-measurement interpretation and a feasible candidate.
- `generated/Q193-precision.png` / `.svg`: finite-resolution failure and exact aligned numeral repair.
- `generated/Q193-gallery.html`: self-contained interactive gallery; no external scripts or libraries.
- `generated/Q193-verification.json`: exact results and native-data SHA-256.

The pixel observer models the original ideal RGB raster. It is not a claim about a rescaled preview, an optical camera, or human perception. The full cost comparison and its exact ordinary-reading alternative are in the report.
