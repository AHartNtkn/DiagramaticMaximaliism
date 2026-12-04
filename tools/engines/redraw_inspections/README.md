# Derive an inspection that survives redrawing

A specimen emits lengths of distinguishable pigments. The artist can reorder the pieces, split them at arbitrary rational positions and fuse pieces of the same pigment. Given the emission law, available interventions and a linear question about the specimen, the tool determines what a reader can recover from calibrated drawings. It produces a sequence of native interventions and a rule for measuring the resulting pictures, or two specimens with different answers that admit identical drawings after every permitted experiment.

## Run a design

From this directory, choose a new output directory and run the following commands.

```sh
python3 workbench.py build examples/reservoir.json examples/mixture.json /tmp/mixture-readings
python3 workbench.py check examples/reservoir.json examples/mixture.json /tmp/mixture-readings
python3 -m unittest discover
```

Open the resulting `diagram.html` to inspect the drawings. Three ingredients each emit one teal unit per unit of mass. The available interventions double the apricot or exchange the apricot and lime. For the supplied mixture the initial strip measures 10. Exchange first, then double, and the strip measures 15. Their difference gives the original lime mass, 5. Each experiment starts with the original mixture. Removing the exchange from the source file produces two mixtures that agree on every future measurement, including arbitrarily many doublings.

## Supply another source

Use the reservoir JSON as a template. Name the native `kinds` and visible `pigments`. List the pieces emitted by one unit of each kind under `emissions`. Each named control specifies the resulting kinds and quantities for *every* input kind. An empty list discards that kind. The `task` gives the coefficient of each kind in the desired answer, with omitted coefficients zero. The specimen gives the amount of every kind. Use integers or exact rational strings such as `"3/7"`. Amounts, emitted lengths and controls are nonnegative. Task coefficients may have either sign.

The source describes repeatable preparations. It supplies physically recognizable pigments, a unit length and the permitted redraws. The illustrated reader measures exact coordinates of adjacent, flat SVG rectangles against the unit bar. Its palette supports up to eight pigments. The algebraic decision is independent of palette size. Display legibility at a particular scale, occlusion and error in physical measurements need their own reader contracts.

## Read the result

- `plan.json` contains a basis of attainable scalar measurements. Each row records its pigment and chronological intervention sequence. For an accessible task the coefficients combine the measurements into an answer. For an inaccessible task the certificate supplies two nonnegative specimens. The basis describes all measurable linear data. Some coefficients can be zero for the particular task.
- `readings.json` records both redraws at each basis step, the measured lengths, the numbers of intervals inspected and the independently computed task value. On ambiguous inputs it records both witness specimens.
- The checker reconstructs the emission and control matrices, verifies attainable rows and closure under every control, and reads the actual strip geometry against the native recipes. The drawings contain neither native ingredient labels nor task values.

The proof works because arbitrary same-pigment fusion gives a common redraw whenever the pigment totals agree. An initial observation is a row of the emission matrix. Performing a control before a known experiment right-multiplies that row by the control matrix. Closing the row span under these operations terminates after at most as many independent measurements as native kinds. Membership gives a decoder. Outside the span a rational kernel vector separates two nonnegative specimens that all experiments confuse. The construction certifies existence, without minimizing manipulation count or inspection time.

Other media can have different physical invariants. In a connected routed graph, an artist may bend a wire or insert a degree-two disk. If the native question is the dimension of the binary cycle space, counting all disks and incident ports suffices. A leaf adds one disk and two ports without changing the answer. An extra edge adds two ports and one cycle. Together with the one-disk starting graph, these changes fix the reading to one plus half the port count minus the disk count. A disconnected graph requires the number of components as well. See the [interpreted graph and strip drawings and report](../../../archive/docs/research/responses/incorporated/bundle-f969017/Q156/Q156-resolved.md) for the graph and lamp readers.

Read the [subdivided example](examples/subdivided-diamond.svg) with `python3 wire_census.py --connected examples/subdivided-diamond.svg`. Its five disks and twelve incident ports give two independent cycles. The reader accepts flat drawings using the example's disk and wire strokes with one line per drawn edge segment and distinct, visible ports. Crossings without a disk carry no incidence. The caller must establish connectedness and physical visibility. The method counts local endpoints and discards their pairing.
