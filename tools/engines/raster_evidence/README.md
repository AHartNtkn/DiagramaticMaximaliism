# Discover evidence in a sampled drawing

Start with the legal objects, the answer a reader needs from each, and the colored rasters that each object can produce. This engine locates candidate visual relations, gives the source answers each permits, and calculates the least number of pixel inspections required for a guaranteed answer. It also identifies objects that give different answers despite producing the same complete raster. Candidate locations and their source meanings are derived from the data. The geometric vocabulary, sampling grid, palette, possible layouts and task are inputs or declared conventions.

## Which part of a two-switch display matters?

Two independent switches can each be in state 0 or 1. The question is whether they agree. On a width-two strip the left switch controls the color on $[0,3/5)$ and the right switch controls the color on $[8/5,2)$. Orange represents 0, blue represents 1. A registration band on $[1,8/5)$ can be purple or white in either switch state. The remaining band is white. All bands extend over the full unit height.

The example supplies the complete eight source/layout cases at two pitches. At pitch 1 the two available centers miss the right-hand switch window. A reader may acquire the entire image and still be unable to tell whether the switches agree. At pitch $1/2$ a reader can inspect both switches in two samples, and one sample never suffices. After paying for the **two** coarse samples the reader needs **one** additional fine sample because the left state is already known. These are different acquisition protocols.

![Coarse and fine sample arrays for two blue switches and a purple registration band](examples/registration.svg)

Run from the repository root with Python 3.10 or later. Example paths passed to the toolkit are relative to the engine directory. Supply absolute paths for other files.

```sh
python3 tools/dm.py run raster_evidence examples/registration.json /tmp/registration-evidence.json --svg /tmp/registration.svg
python3 tools/dm.py check raster_evidence examples/registration.json /tmp/registration-evidence.json
```

In the selected fine image, the pigment intersection at sample $(2,0)$ has `relation_answers` equal to `[0,1]`. The same source can omit that purple sample by changing the registration band. The optimal reader can ignore the band. Its unnecessary appearance carries no measured inspection penalty here. Open the SVG to see the sampled arrays. Each square in this illustration represents one color observation. Its labels and illustrative size are outside the measured experiment.

## Supply a finite experiment

Use `family: "explicit"` as in the [switch display input](examples/registration.json). Declare each mode's positive rational sample pitch in `pitches`. Each case needs a distinct pair of string identifiers (`source`, `layout`), an integer or fixed-length integer-vector `answer`, and one raster per mode in `renders`. Each raster is an array of equal-length rows of digits. At a fixed mode, all cases must share a grid. Supply **every** source and legal layout the reader must consider. A vector answer can expose a single event coordinate while leaving other coordinates open.

The four symbols 0, 1, 2 and 3 represent white, orange, blue and both pigments. A pixel at zero-based position $(x,y)$ and pitch $p$ is a sample at physical center $((x+1/2)p,(y+1/2)p)$. A named mode declares the complete observation convention. Modes can differ in layout, device, or both; the mathematical explanation of why a physical renderer realizes declared arrays belongs to the person supplying that source. The program assumes their correctness for an explicit table.

Select the case to examine using its zero-based `actual` index (default 0). The reader receives no such index. `support_bound` (default 6) limits the size of locally tested relations. `baseline` optionally names a mode whose entire observed array has been paid for before using another mode. The conditional policy applies to every case consistent with that particular baseline observation. Case indices inside this conditional policy's collision refer to its own `possible_cases` sublist.

Each mode reports a full scan's cost and its cheapest deterministic exact decision tree or a collision. The scan generates every sample equality, mixed pixel, unequal nonwhite neighbor pair, aligned pair of such boundaries and bracketed white run allowed by the specified support bound. For each located feature, compare:

- `relation_answers` with `support_answers`. A relation such as adjacency may hold for either order of two colors. Sampling both colors can reveal the order, which supports a stronger reading.
- `same_source_optional_alternative` points to a layout of the selected source that omits the located relation. `relation_case_indices` identifies actual cases satisfying it and can refute proposed inferences.
- `minimum_answer_certificate_in_support` gives a smallest subset of those known sample locations determining the answer, if any. The decision tree separately charges the work of finding enough evidence without knowing the source or receiving free advice about where to look.

## Recover the wire and area controls

For the [wire source](examples/matching.json), change `question` from `matching` to `history` and repeat the same run/check pair. The selected image has two purple crossings in either case. A crossing certifies an individual exchange in the history convention. Either endpoint matching remains possible after observing that crossing alone. For $n$ independent panels, one probe per panel reads the matching and two per panel suffice and are necessary in the worst case for the complete history.

For the [tile source](examples/tiles.json), the task is coverage by a width-three tile and a tile of width 5 or $19/4$ in each width-eight row. Either order is legal. The registered pitch-one samples miss every possible quarter-width gap. With pitch $1/4$, an exact coverage answer costs $2n$ samples in the worst case, or $n$ additional samples after acquiring all $8n$ coarse samples. Add `"orders": "AB"` to make the left-to-right layout known independently of the widths. The fine cost then falls to $n$. Changing the grid phase or admitting smaller gaps changes these guarantees. The [research report and inspected examples](../../../archive/docs/research/addressed/Q129.md) give the lower bounds and the costs of permitted repairs.

The finite analysis can be exponential in the number of source/layout possibilities. A complete enumeration and a fixed perception model make the result exact. A finite grid can miss a smaller gap, and the given feature vocabulary can miss a curve, a global connection, or a long-range pattern. The reader cost measures point samples with free computation. Effects on human attention require independent evidence.
