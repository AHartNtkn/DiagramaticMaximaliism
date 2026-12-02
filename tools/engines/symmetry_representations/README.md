# Derive chambers, weights, and invariant coordinates

For a crystallographic root system, give a finite-type Cartan matrix and dominant highest weights, with tensor products to inspect. For the supported group actions, give matrix generators and the invariant data required by the fixture format. The engine computes reflection chambers, Weyl orbits and weight multiplicities, decomposes tensor products, and checks polynomial invariant relations and orbit readings.

The example validates three root-system records and three invariant-system records. The eight-dimensional adjoint representation in type A₂ has a repeated zero weight. Drawing every occupied coordinate once would discard that multiplicity.

From the repository root, run

```sh
engine=tools/engines/symmetry_representations
python3 "$engine/synthesizer.py" "$engine/fixtures/baseline.json" /tmp/symmetry-result.json
python3 "$engine/checker.py" "$engine/fixtures/baseline.json" /tmp/symmetry-result.json
```

A coordinate system that separates real orbits need not generate the full polynomial invariant ring. Even freely generating polynomial coordinates can have a constrained real image. Chamber, weight and invariant certificates each justify their own readings for the encoded system.

[Mathematical results and scope](../../../archive/docs/research/addressed/Q85.md)
