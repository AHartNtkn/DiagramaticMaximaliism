# Discover a carrier for continuous states or symmetry orbits

Give exact rational polynomial equations and weak inequalities, the operations and laws to preserve, and a policy describing the allowed representation families. Choose whether the user must distinguish individual states or symmetry orbits. The engine constructs candidate parameterizations, invariant coordinates, affine or convex representations, and quadratic level sets. A separate checker tests coverage of each claimed domain, its operations and laws, the scope of each obstruction and the comparison among the returned candidates.

From the repository root, generate and check the example with Python 3.10 or later.

```sh
engine=tools/engines/continuous_carrier_discovery
python3 "$engine"/engine.py "$engine"/probes/01_circle.json --output /tmp/circle-carriers.json
python3 -I "$engine"/checker.py "$engine"/probes/01_circle.json /tmp/circle-carriers.json
```

For the unit circle, two rational coordinate charts give complete coverage. A single quadratic shell retains the defining equation in its native geometry. The atlas has lower native algebraic degree and uses more charts. Both survive the specified Pareto comparison. For a convex body the engine can also construct an exact hull from affine inequalities or a linear matrix inequality for an ellipsoid. These constructions use ten production rules. Rational-point search has a specified height bound.

Read the family and law records as well as the top-level status. A state carrier with an inverse and a representation by orbit invariants promise different kinds of recovery. The field `fully_verified` requires support for all specified operations, symmetries and laws. An obstruction concerns the named family. A failed rational-point search can coexist with an exact quadratic-shell witness. The checker certifies the Pareto comparison of the submitted candidates. Completeness beyond them requires a separate theorem.

[Input and output](SCHEMA.md) · [Proofs and mathematical limits](PROOFS.md) · [Example specifications](probes/)
