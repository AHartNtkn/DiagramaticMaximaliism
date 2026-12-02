# Choose continuous coordinates for a task

Give a bounded domain in real coordinates, polynomial quantities a learner must recover, allowed chart maps or generators, and a reader profile specifying observed combinations, precision and switching cost. The engine constructs polynomial decoders when possible, exhibits points that collide despite differing task values, and compares qualifying single charts and linked pairs. All coefficients and bounds use exact rational arithmetic.

From the repository root, generate and check the example with Python 3.10 or later.

```sh
engine=tools/engines/continuous_task_charts
python3 "$engine"/engine.py "$engine"/probes/04_linked_atlas.json --output /tmp/linked-charts.json
python3 -I "$engine"/checker.py "$engine"/probes/04_linked_atlas.json /tmp/linked-charts.json
```

In the linked example the learner needs both the height and the height above a parabola. The two endpoint charts each expose one reading directly. The result includes the transitions in both directions, and a symbolic bound over a whole interval of quadratic shears. At the declared precision, using both views with switching cost one half strictly improves on every single shear in that family. A general pair of unrelated panes does not inherit this guarantee.

A chart can suffice for one task while concealing distinctions between states. Exact decoding and decoding within a tolerance at the chosen resolution have separate verdicts. The frontier describes the generated candidates and recorded costs. Search for polynomial decoders is degree bounded and uses ambient coefficient identities. It can be inconclusive on a lower-dimensional legal set where a decoder exists only because of that set's equations. Linked-view search uses invertible charts with full overlap. The policy supplies the chart grammar, observations and cost units.

[Input and output](SCHEMA.md) · [Proofs and mathematical limits](PROOFS.md) · [Example specifications](probes/)
