# Compare spectral and geometric views of small operators

Supply rational matrices of dimension two or three and the readings to evaluate, such as a starting vector and horizon, complex test points and perturbation radius, or a plotting grid. Supported parameter families also accept paths. Records relate spectral data to transient trajectories, singular-value geometry and pseudospectral membership.

The example checks nine matrices and three families. Operators can share eigenvalues while differing in transient gain or sensitivity to perturbation. A perturbation witness is checked against a matrix norm bound, so membership at a queried point can be justified even when a plotted boundary is hard to read.

From the repository root, run

```sh
engine=tools/engines/spectral_operators
python3 "$engine/synth.py" "$engine/data/base-input.json" /tmp/operator-views.json
python3 "$engine/checker.py" /tmp/operator-views.json --input "$engine/data/base-input.json"
```

Each certificate covers the queries encoded in its record. An image ellipsoid determines the output quadratic form and can lose source singular directions and determinant sign. A finite collection of pseudospectral cells or path samples needs a separate bound to justify a conclusion outside it.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q80.md)
