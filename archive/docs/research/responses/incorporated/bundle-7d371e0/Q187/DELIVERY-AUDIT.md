# Delivery and portability audit

**PASS.** All recorded seals match the current scientific artifacts. Independent measurements of serialized SVG primitives and PDF content satisfy the declared page, text-size and semantic-port requirements. Relocated rebuilds reproduce the reader and baseline graphics.

## Reproduce

```bash
python3 Q187-03/audit_delivery.py
```

The script writes only this report, `evidence/delivery-audit.json`, and `evidence/portable-rebuild.json` in the original project. Every build runs in a temporary copy. After the fresh reader's seal, its inputs and outputs receive hash checks, and the separate `verify_reader.py` is replayed in the copy. The reader's arithmetic script is not rerun. Original sealed files are rehashed after all builds.

## Frozen commitments

Verified 74 entries across the guide, source, designer handoff, preconstruction, designer output, native-baseline, and fresh-reader seals. The baseline manifest, its seal, the designer preconstruction link, and the private-reveal link also match. The reader seal itself matches the separately reported SHA-256 commitment. The audit monitored 69 distinct original files and seal records; all remain unchanged.

The recorded order is guide freeze, first-source seal, designer handoff, purpose/clause preconstruction seal, designer-output seal, private reveal, then fresh-reader seal. The baseline was sealed before the designer output. Hash equality establishes agreement with recorded byte commitments; timestamps and procedural declarations do not constitute cryptographic evidence of historical access isolation. All seals also verify after relocating the project: historical absolute reader paths are resolved by their project-relative suffix without editing the seal.

## Measurements from delivered files

The SVG audit parses XML without printing embedded font data. It measures the physical viewport, numeric font sizes, circles, small square ports, stroke widths, and polygon vertices directly. It does not use producer geometry metadata to establish these measurements. Axis strokes, tick positions and printed numeric labels fix the native coordinate maps.

Native polygon coordinates are checked against a separate exact calculation from the seven equipment-rate inequalities: enumerate feasible three-boundary intersections, apply the two native delivery equations, and take the rational convex hull. The audit checks polygon adjacency as well as the vertex set. It separately checks the designer's promise rectangle and fixed query position. Actual six-edge filled paths extracted from the PDFs are also checked against those native vertices.

| PDF | Pages | Minimum visible font | Text outside page |
|---|---:|---:|---:|
| `trial/designer/reader-packet.pdf` | 5 | 10.000000 pt | 0 |
| `trial/native-baseline/native_baseline_diagrams.pdf` | 5 | 10.204716 pt | 0 |
| `controls/Q187-03-controls.pdf` | 4 | 10.499997 pt | 0 |
| `trial/given-inspections/given-inspections.pdf` | 2 | 10.499997 pt | 0 |

All 16 PDF pages are A4 landscape within 0.001 mm. The designer and native baseline each use three main pages and two dictionary/proof pages. All five saved designer PNGs equal the current PDF render pixel-for-pixel at the original 1.7 scale.

The minimum conservative distance between painted boundaries of distinct designer point ports is **12.779330 mm**. The corresponding native-baseline minimum is **4.950000 mm**. The designer additionally has at least **4.554311 mm** between a point port and a nonincident admissibility/promise boundary. Equal-coordinate marks are recorded as intentional incidence; small squares use circumscribed painted-radius bounds. Controls' actual circle gaps also exceed 4 mm. The minimal given-inspection maps draw no query ports.

No distinct extracted text spans overlap by more than one point on both axes. Control page 1 paints 33 axis-label pairs twice at identical positions. This is redundant painting of the same labels, not a collision between distinct meanings; literal painted-text counts include both copies.

## Isolated reconstruction

The temporary relocated copy successfully ran engine derivation and explicit verification for both native inputs, `verify_trial.py`, `verify_reader.py`, the private source arithmetic audit, `verify_designer.py`, `build_reader.py`, the native baseline's seal check and native check, the complete baseline build, authored controls with PDF rendering, and both given-inspection renderers and PDF exports.

The re-derived engine certificates equal the sealed JSON certificates. All five designer SVGs, five native-baseline SVGs, four control SVGs, and two given-inspection SVGs reproduce byte-for-byte. Each rebuilt combined PDF has identical extracted text, page boxes, and every RGB pixel at 72 dpi. PDF bytes may differ because document creation metadata is regenerated; the comparison does not mistake metadata changes for changed reader content.

## Matched-output given-vocabulary baseline

A second temporary directory received only the sealed `build_reader.py` and sealed `figure-geometry-data.json`. It received no native model, engine, projection certificate, source-author file, or mathematical verifier. An isolated interpreter confirmed that the inspection engine was unavailable. Running this prepared renderer reproduced all five reader SVGs byte-for-byte and the full PDF's text and pixels.

Those two prepared files total **31,751 bytes**. They supply the exact polygon vertices, six winning inspections, native names, questions, witness rule, proof text, coordinate scales, styles, typography, and layout. Their preparation is charged in full; the rendering run performs **zero inspection discovery**. This is a matched-output given-vocabulary baseline, separate from the independently constructed native baseline.

This audit measured **0.383969 seconds** for the supplied full-reader build, including its PDF/SVG output, geometry measurement, and PNG rendering. That is build duration only. It is not total discovery, proof development, preparation, comprehension, or human time, and it is not evidence of a speed advantage in independent invention.

## Portability boundary and evidence

The test establishes successful relocation on this runtime. It uses installed Python packages, Inkscape, and the recorded DejaVu regular/bold font files; it does not establish dependency-free operation or test a fresh operating system. The machine report records package versions, executable paths, font hashes, per-command exit status and elapsed build time, output comparisons, and every original-integrity check.

Detailed measurements: `evidence/delivery-audit.json`. Complete reconstruction evidence, fresh-reader verification replay, and matched-output comparison: `evidence/portable-rebuild.json`. The parent project's interpretation of the fresh-reader trial remains separate from this delivery audit.
