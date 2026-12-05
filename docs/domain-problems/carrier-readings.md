# From a polynomial law to task-specific readings

A setting $x$ and a measured loss $y$ obey $y=(x-1)^2+2$. The designer wants a reader to determine the loss and recover the setting. A loss gauge measures the first directly. At settings on opposite sides of 1 the same gauge can report the same number. The specification supplies the equation, the source window $0\le x\le 2$, both tasks, a quantization step of 1/16 and an error tolerance of 1/8. It supplies no parameterization. [Executable design brief](../../tools/examples/briefs/calibration.json)

Run from the repository root, giving the program a new output directory.

```sh
python3 tools/dm.py design tools/examples/briefs/calibration.json --out /tmp/calibration-readings
```

Open `diagram.html` in that directory. Select the setting task and inspect its collision witness to see the two source settings, their chart parameters and their common loss. The report and certificates in the same directory give the exact values used by the viewer.

1. The first engine discovers a global polynomial chart. Its parameter is $t=-2x$. It reconstructs $x=-t/2$ and $y=t^2/4+t+3$. A standalone checker validates the chart against the source equation.
2. The bridge substitutes that decoder into both task expressions. The source window becomes $-4\le t\le0$. Reusing the bounds 0 and 2 as parameter values would inspect a different piece of the curve and would miss the fold at $x=1$.
3. The chart selector compares the full parameter with each individual source coordinate under the supplied reader. The loss is directly readable from $y$. For the setting task, $t=-5/2$ and $t=-3/2$ give two distinguishable settings, $5/4$ and $3/4$, with the same loss $33/16$. No decoder from the loss alone can recover the setting on the full window. The full parameter does distinguish them. A second checker validates the task decoders and collision on the translated box. The bridge binds those task expressions and bounds to the original input.

Change the task’s `window` to `{"setting": [0, "1/2"]}` and rerun with a new output directory. Now $-1\le t\le0$, the loss is strictly decreasing in the setting, and the two-branch counterexample disappears. The overall report becomes `PARTIAL` because the bounded chart selector returns `INCONCLUSIVE` for recovering the setting from the loss. The mathematical inverse on this interval uses a square root. The selector searches a bounded polynomial decoder grammar. This distinguishes a genuine obstruction from failure to find a decoder.

The output directory contains both engines’ inputs and certificates plus a summary of their frontiers. For example, recheck the second stage independently with `python3 -I tools/engines/continuous_task_charts/checker.py /tmp/calibration-readings/readings-0-input.json /tmp/calibration-readings/readings-0-result.json`. Exact polynomial substitution and inversion of the source interval connect the two local certificates. The comparison considers the full parameter and each individual source coordinate. A frontier is relative to those candidates and that reader.

The [design command](brief.md) uses this [bridge](../../tools/carrier_readings.py) for other polynomial task quantities on certified polynomial graphs and affine spaces of positive dimension, with a finite window specified on source axes that bound distinct native coordinates by invertible affine maps. An atlas requiring several charts, an orbit quotient, or a window with coupled inequalities needs a different handoff. The program reports when it has no supported handoff. See the [interactive workbench](../../tools/README.md) for the supported display backends.

## Keeping a single lawful specimen behind several readings

When the figure supplies approximate measurements, derive the set of native objects that explain them jointly. A sample from that set can be reused for subsequent constructions; a mark that claims something about the actual original must be valid for every surviving object. For height differences around a measured loop, an inconsistent cycle rules out any single assignment at the stated tolerances. The difference-graph solver returns a common assignment or that cycle, the minimum uniform correction, and sharp bounds for selected differences. [Worked diagram, proof and commands](../../archive/docs/research/responses/incorporated/bundle-5b36095/Q177/Q177-resolved.md) · [Independent check](../../archive/docs/research/addressed/Q177.md)
