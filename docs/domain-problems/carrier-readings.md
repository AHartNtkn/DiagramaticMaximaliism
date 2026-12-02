# From a polynomial law to task-specific readings

A setting $x$ and a measured loss $y$ obey $y=(x-1)^2+2$. The designer wants two skills: read the loss, and recover the setting. A loss gauge measures the first directly. At settings on opposite sides of 1 the same gauge can report the same number. The specification supplies the equation, the source window $0\le x\le 2$, both tasks, a quantization step of 1/16 and an error tolerance of 1/8. It supplies no parameterization. [Input](../../tools/examples/calibration_readings.json)

Run from the repository root, giving the program a new output directory.

```sh
python3 tools/carrier_readings.py tools/examples/calibration_readings.json /tmp/calibration-readings
```

1. The first engine discovers a global polynomial chart. Its parameter is $t=-2x$. It reconstructs $x=-t/2$ and $y=t^2/4+t+3$. A standalone checker validates the chart against the source equation.
2. The bridge substitutes that decoder into both task expressions. The source window becomes $-4\le t\le0$. Reusing the bounds 0 and 2 as parameter values would inspect a different piece of the curve and would miss the fold at $x=1$.
3. The chart selector compares the full parameter with each individual source coordinate under the supplied reader. The loss is directly readable from $y$. For the setting task, $t=-5/2$ and $t=-3/2$ give two distinguishable settings, $5/4$ and $3/4$, with the same loss $33/16$. No decoder from the loss alone can recover the setting on the full window. The full parameter does distinguish them. A second checker validates the task decoders and collision on the translated box. The bridge binds those task expressions and bounds to the original input.

Change the window to `{"setting": [0, "1/2"]}` and rerun with a new output directory. Now $-1\le t\le0$, the loss is strictly decreasing in the setting, and the two-branch counterexample disappears. On this input the bounded chart selector returns `INCONCLUSIVE` for recovering the setting from the loss. The mathematical inverse on this interval uses a square root; the selector searches a bounded polynomial decoder grammar. This distinguishes a genuine obstruction from failure to find a decoder.

The output directory contains both engines’ inputs and certificates plus a summary of their frontiers. For example, recheck the second stage independently with `python3 -I tools/engines/continuous_task_charts/checker.py /tmp/calibration-readings/readings-0-input.json /tmp/calibration-readings/readings-0-result.json`. Exact polynomial substitution and inversion of the source interval connect the two local certificates. The charts compared here come from a declared rule: the full parameter and the individual source coordinates. A frontier is relative to those candidates and that reader.

The same [bridge](../../tools/carrier_readings.py) accepts other polynomial task quantities on certified polynomial graphs and affine spaces of positive dimension, with a finite window specified on source axes that bound distinct native coordinates by invertible affine maps. An atlas requiring several charts, an orbit quotient, or a window with coupled inequalities needs a different handoff. The program reports when it has no supported handoff. It produces mathematical reports; the [interactive workbench](../../tools/README.md) documents which inputs have a display backend.
