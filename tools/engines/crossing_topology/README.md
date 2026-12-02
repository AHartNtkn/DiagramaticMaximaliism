# Separate avoidable crossings from constraints of the drawing model

For a fresh graph, supply its vertex count and undirected edges, with optional colors, and choose a crossing search budget. The following example asks for a realization of the complete graph on four vertices.

Run from the repository root.

```sh
engine=tools/engines/crossing_topology
printf '%s\n' '{"n":4,"edges":[[0,1],[0,2],[0,3],[1,2],[1,3],[2,3]]}' > /tmp/crossing-graph.json
python3 "$engine"/analyzer.py --graph /tmp/crossing-graph.json --output /tmp/graph-drawing.json
python3 "$engine"/checker.py /tmp/graph-drawing.json
```

The graph record contains its own edges and the drawing and lower-bound evidence. Compare those edges with the intended graph. Distinguish a crossing in a particular drawing from a proved minimum in the chosen ambient medium. The generator accepts simple connected graphs. Its search can return `UNKNOWN` when the graph exceeds 16 vertices or maximum degree four, when the lower-bound method is inconclusive, or when the crossing budget is exhausted. The package also includes worked incidence, braid and reader analyses, each with distinct semantics.

[Proofs](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q63/PROOFS%282%29.md) · [Input and certificate formats](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q63/SCHEMA%282%29.md)
