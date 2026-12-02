# Derive lawful updates between views

Specify legal states of related panes, their observations, permitted edits, a distance for repairs and any symmetry action. For the supported linear-programming backend, supply the rational constraints and objectives. Generate the example declarations, then compile a certificate and an interactive HTML workbench.

Run from the repository root.

```sh
engine=tools/engines/bidirectional_lenses
python3 "$engine"/build_inputs.py /tmp/lens-input.json
python3 "$engine"/compiler.py /tmp/lens-input.json /tmp/lens-result.json --html /tmp/lens-workbench.html
python3 "$engine"/checker.py /tmp/lens-input.json /tmp/lens-result.json
```

Read the lift choices, counterfactual dependencies and failed update laws before implementing an edit. Equal-cost repairs can differ on equivariance or repeated updates. The finite result depends on the specified relation, metric and action. The rational LP backend has its own model and hypotheses.

[Mathematical results and limits](../../../archive/docs/research/addressed/Q73.md)
