# Compare rendered diagrams

Which visible marks justify a reading? How does changing the arrangement affect it? Compare depictions of a finite relation or a four-piece area proof. Run either example from the repository root, giving a new output directory.

```sh
python3 tools/dm.py compare tools/rendered_quality/examples/relation.json --out /tmp/relation-quality
python3 tools/dm.py compare tools/rendered_quality/examples/area-tiling.json --out /tmp/tiling-quality
```

Open the resulting `index.html` and select a judgment. The workbench highlights the named marks on a copy of the audited SVG. A point identifies an interior intersection. A bounding box can locate a missing patch of paint when clipping hides the original mark. The report retains the coordinates and the reason for each accepted or refused reading.

## What changes between designs?

- **Finite relation.** The brief supplies the left and right elements, their pairs and a resolution in native SVG units. The generator draws two straight-wire arrangements and a dot matrix. In the example, exchanging the right-hand order removes a crossing while preserving both incidences. In the matrix a pair is read at the intersection of its labelled row and column. Empty cells are meaningful when the axes and the relevant position can be distinguished. [Relation brief](examples/relation.json)
- **Area proof.** The brief supplies a positive width and height. Each row cuts the same rectangle into two pieces at an independently chosen position. Coverage with disjoint interiors establishes additivity of area. Compare the aligned cuts with the staggered cuts to see which alignment can disappear while the proof survives. In the clipped design inspect the bottom-right tile: the theorem remains true, yet its painted evidence disappears. Width and height can use different axis scales, which preserves the area-sum argument. [Area brief](examples/area-tiling.json)

## Compare existing files

```sh
python3 tools/dm.py compare tools/rendered_quality/examples/imported-relation.json --out /tmp/imported-quality
python3 tools/dm.py compare /tmp/imported-quality/replay.json --out /tmp/imported-quality-again
```

Set `designs` to an object mapping two or more design names to SVG files. Paths are relative to the brief. Use `nodes` and `labels` to bind element names to circle and text IDs and `edges` to bind each source pair to its line ID. For a matrix use `matrix.rows`, `matrix.columns` and `matrix.dots`. Each edge or dot binding has `from`, `to` and `id`. Area proofs bind `frame` to the outline rectangle and map the four keys `TL`, `TR`, `BL`, `BR` through `tiles` and `labels`. The same bindings apply to all drawings of each kind. Generated bundles include resolved bindings and replayable figure files. [External brief](examples/imported-relation.json) · [Wires](examples/imported-wires.svg) · [Matrix](examples/imported-dots.svg)

Use the supported SVG drawing language: a white native-pixel viewport, explicitly positioned rectangles, circles, straight lines and text, SVG presentation attributes, translated or uniformly scaled groups, and rectangular clipping. State the source correspondences independently of position. A referenced line must actually reach the two named nodes and a claimed tile must actually occupy its part of the area proof. Marks use simple opaque fills and strokes. The implementation specifies the contrast, label and resolution tests. CSS stylesheets, filters, general paths, raster images and arbitrary SVG artwork fall outside this reader. [SVG geometry](svg_geometry.py) · [Mathematical reader](audit.py)

`CHECKED` means the comparison could assess every submitted figure. A checked figure may fail to expose its requested evidence. `PARTIAL` means some figures were outside the supported language and `UNSUPPORTED` means none could be assessed. Open `report.json` for individual verdicts and supported comparisons. An adequate design dominates an inadequate one. Among adequate designs, the comparison minimizes incidental events, worst-case charged inspections, and inspection sites. For wires one inspection traces a candidate edge from the named left node, for a matrix it reads an addressed cell, and for the area proof the reader inspects four labelled pieces. A sparse matrix still charges its blank cells as sites. A tie or incomparability leaves alternatives available. Incidental-event counts do not measure human attention. The replay bundle retains unsupported SVG sources as text and omits their images from the workbench.
