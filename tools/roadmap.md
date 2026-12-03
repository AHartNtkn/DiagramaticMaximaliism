# Derive a view and inspect its evidence

Run the examples from the repository root. Choose a fresh output directory for each run. Design briefs produce `diagram.html` and `report.json`. The rendered comparison produces `index.html`, the figures and a replayable comparison brief.

## Derive an editable view

```sh
python3 tools/dm.py design tools/examples/briefs/transition-view.json --out /tmp/dm-cycle
python3 tools/finite_task_view.py check tools/examples/briefs/transition-view.json /tmp/dm-cycle
```

Four states form a cycle under `advance`. With `at_origin` as the task reading, the figure needs four classes. Compare east and south. Advance both twice. South reaches the origin while east reaches west. Change the task to `"readings": ["alternating"]` in a copy of the same brief and rerun. The output has two classes and advancing toggles between them. The subject, operations and available observations are identical in both runs.

Give your own names to the states, provide an observation value for each state, and list each edit as a partial map. An omitted transition is disabled. A missing transition can separate two states even if their current readings agree. The output binds a projection back to the original states and includes a distinguishing sequence for each separated pair. The quotient is minimal for the chosen readings and enabledness under finite command sequences. The linked interface also lets the user choose an individual source state. [Input](examples/briefs/transition-view.json) · [Linked witness views](engines/linked_witness_views/README.md)

## Compare what the final figures show

```sh
python3 tools/dm.py compare tools/rendered_quality/examples/relation.json --out /tmp/dm-relation
python3 tools/dm.py compare tools/rendered_quality/examples/area-tiling.json --out /tmp/dm-tiling
python3 tools/dm.py compare /tmp/dm-tiling/replay.json --out /tmp/dm-tiling-replay
```

In `index.html`, select a judgment and inspect the marks it depends on in each figure. For a finite relation, compare the incidence evidence with the crossings introduced by the layout. For a wire-free area proof, compare the partition of the rectangle with the apparent alignment of its seams. A layout can lose that alignment and still establish the same partition. Hiding an essential mark can remove evidence from the drawing while the mathematical statement stays true.

To inspect your own renderings, supply SVG files and a correspondence between mark IDs and the mathematical roles in the chosen brief. The evaluator reads their final geometry within the supported SVG language and uses the stated resolution. Its conclusions concern the declared readings. They do not estimate how long a human will take to notice a cue. [Comparison format and limits](rendered_quality/README.md) · [Example with supplied SVGs](rendered_quality/examples/imported-relation.json)

## Inspect source values and proof steps

```sh
python3 tools/dm.py design tools/examples/briefs/calibration.json --out /tmp/dm-calibration
python3 tools/dm.py design tools/examples/briefs/moving-intersection.json --out /tmp/dm-intersection
python3 tools/proof_viewer.py tools/examples/briefs/moving-intersection.json --check /tmp/dm-intersection
```

**Continuous readings.** Pick the collision for the setting task. Two distinct settings, 3/4 and 5/4, give the same loss, 33/16. Inspect each witness in the discovered parameterization and the original coordinates. Change the setting window to `[0, "1/2"]` in the brief and regenerate. The old pair disappears. The bounded decoder search for the setting from the loss is inconclusive on that smaller interval. [Worked calculation](../docs/domain-problems/carrier-readings.md)

**Moving intersection.** The example asks whether the line $y=t x+t^2-t$ meets the segment $0\leq x\leq1$ on the horizontal axis for every $0\leq t\leq2$. Inspect the construction of the intercept and its membership in the segment. At $t=1/2$ the intercept lies inside. At $t=0$ division by the slope is undefined, but the whole segment lies on the line. At $t=2$ the intercept is outside and refutes the claim. With an insufficient cell budget the checker can report an inconclusive analysis. These outcomes have different mathematical meanings. [Editable brief](examples/briefs/moving-intersection.json) · [Dynamic proof repair](engines/dynamic_proof_repair/README.md)
