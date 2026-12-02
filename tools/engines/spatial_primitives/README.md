# Realize finite operations with geometric primitives

Give a finite operation table, a lattice, or a point-incidence structure, and specify a target primitive and field. The question is whether one injective coordinate assignment and one set of global geometric parameters reproduce the requested operations or incidences throughout the structure. Targets include affine combinations, reflections, coordinatewise minimum and maximum, and projective incidence.

The example extracts the three-element midpoint algebra from a collection of requests. Its result gives a scalar-affine realization over the field of three elements. The checker verifies all nine entries of the operation table.

From the repository root, run

```sh
engine=tools/engines/spatial_primitives
python3 -c 'import json, sys; print(json.dumps(json.load(open(sys.argv[1]))["cases"][0]["request"]))' "$engine/data/world1.json" > /tmp/primitive-input.json
python3 "$engine/engine.py" /tmp/primitive-input.json > /tmp/primitive-result.json
python3 "$engine/checker.py" /tmp/primitive-result.json
```

A negative certificate cites a law or exact feasibility obstruction for the specified target and field. Changing the field can change the answer even with the same operation table. A search that produces neither coordinates nor an obstruction returns undetermined.

[Input format](SCHEMA.md) · [Mathematical results and scope](../../../archive/docs/research/addressed/Q92.md)
