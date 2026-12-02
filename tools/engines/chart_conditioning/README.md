# Compare the robustness of coordinate charts

Supply rational planar points and lines, named predicates, laws the chart must preserve, candidate transformations and the grid resolutions a reader can distinguish. Regions and linear programs can also be supplied to obtain optimality certificates.

Run from the repository root.

```sh
engine=tools/engines/chart_conditioning
python3 "$engine"/analyzer.py "$engine"/instances/boolean_square.json /tmp/chart-conditioning.json
python3 "$engine"/checker.py "$engine"/instances/boolean_square.json /tmp/chart-conditioning.json
```

For each chart, read the admission verdict, scale-normalized distance to failure and failures after snapping to the specified grid. The best admitted chart maximizes the recorded margin among the candidates. Optimization of a supplied linear program carries its own primal and dual witnesses. These are exact guarantees for the declared perturbations and predicates.

[Example inputs](instances/) [Mathematical results and limits](../../../archive/docs/research/addressed/Q75.md)
