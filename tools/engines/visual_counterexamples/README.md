# Find counterexamples that expose a misleading view

Supply a claim in a supported family, a domain and search bounds. Polynomial jobs can include a starting point where the inequality appears to hold. Other supported jobs concern finite graphs and polygon intersections. The search produces concrete refutations and compares their size, strength of violation and other family-specific criteria.

The example tests 1 − (x − y)² ≥ 0 on a square. It holds on the entire diagonal. Off the diagonal the search finds 46 violations among 121 candidate points and retains two nondominated examples. The certificate checks their exact values and the boundary reached along the displayed path.

From the repository root, run

```sh
engine=tools/engines/visual_counterexamples
python3 "$engine/synth.py" "$engine/claims/world1.json" /tmp/visual-refutation.json
python3 "$engine/checker.py" /tmp/visual-refutation.json --claim "$engine/claims/world1.json"
```

A verified witness refutes the universal claim. Exhausting a finite search generally settles only that search, and a Pareto frontier is relative to its enumerated candidates unless a separate global proof is supplied. A path from a true to a false configuration can require additional connectivity hypotheses.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q74.md)
