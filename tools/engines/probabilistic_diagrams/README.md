# Visualize conditioning, transport, and martingales

Supply a rational joint table for three variables, two finite marginals with a cost matrix, or a finite probability tree with a value at each node. Each input selects a corresponding view. A stratified mosaic makes conditional independence visible as rank-one mass tables within positive-mass strata. A coupling display represents a transport plan with weighted edges. A martingale tree locates a parent at the probability-weighted barycenter of its children.

The example checks ten systems. Its Simpson reversal has positive association in both strata, although aggregating the two reverses the sign. For transport, feasible flows and dual potentials certify optimal cost. For a finite tree, the local barycenter equations certify expectation conservation at every stopping cut.

From the repository root, run

```sh
engine=tools/engines/probabilistic_diagrams
python3 "$engine/synth.py" "$engine/demo-input.json" /tmp/probability-result.json
python3 "$engine/checker.py" /tmp/probability-result.json --input "$engine/demo-input.json"
```

A crossing in a projected transport plan alone gives no obstruction to optimality. The uncrossing conclusion requires strictly Monge costs in the chosen orders. Finite-cut conservation likewise needs an additional limit hypothesis, such as uniform integrability, to pass to unbounded stopping times.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q78.md)
