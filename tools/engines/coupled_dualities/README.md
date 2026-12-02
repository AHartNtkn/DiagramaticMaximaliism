# Find relationships between finite representations

Provide the actual finite relations, operations, actions, pairings and maps of the subject. The engine tests structural conditions for formal-concept, character, finite topological and cut-space constructions, and derives maps between applicable views.

Run from the repository root.

```sh
engine=tools/engines/coupled_dualities
python3 "$engine"/engine.py "$engine"/fixtures/blind.json /tmp/duality-certificate.json
python3 "$engine"/checker.py "$engine"/fixtures/blind.json /tmp/duality-certificate.json
```

Read the object sets, correspondence maps and the hypotheses verified for each construction. Opposite order, shared information and invertibility are distinct properties. The recognizers cover the registered families. They do not enumerate every duality a subject admits.

[Source declarations](fixtures/) [Proofs](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q64/PROOFS.md) · [Input and certificate formats](../../../archive/docs/research/responses/incorporated/bundle-4f6f37d/Q64/SCHEMA.md)
