# Measure what a reader can infer from a scene

Give a family of scenes, a task answer for each instance, the sites and geometric predicates the reader may inspect, and their costs. The finite analyzer compares individual site reads with access to predicates involving several sites at once. Its decision trees give the exact worst-case cost of a correct answer. Supplied edits can also expose changes in apparent cues while the task answer stays fixed.

The crossed and uncrossed scenes encode the same value. The report identifies the crossing as incidental by exhibiting the other layout with the same underlying instance. The same test applies to any declared salient observation, including contact or parallelism. A cue matters to the score through the task and reader that were specified.

From the repository root, run

```sh
engine=tools/engines/spatial_quality
python3 "$engine/analyze.py" "$engine/examples/layout_artifact_control.json" /tmp/layout-cost.json
python3 "$engine/check.py" "$engine/examples/layout_artifact_control.json" /tmp/layout-cost.json
```

Use the [dependencies](requirements.txt) for the symbolic extensions. The finite bounds quantify over the supplied scenes, observations and costs. Empirical viewing time and extraction of salient sites from arbitrary pictures require additional information.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q58.md)
