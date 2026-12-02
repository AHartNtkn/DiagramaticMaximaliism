# Find exact coordinate representations for a finite model

Give the elements, operation tables, relations and equations of a finite model with at least two elements. The engine searches for observations into two-point coordinates and combines them to separate source elements and account for every relation. Each coordinate must preserve the supplied equations throughout its native domain. The four profiles permit specific affine, Euclidean endpoint, order and wiring primitives.

From the repository root, derive a certificate and check it against the original input.

```sh
engine=tools/engines/carrier_discovery
python3 -I "$engine"/engine.py "$engine"/probes/10_split.spec.json > /tmp/finite-carrier.json
python3 -I "$engine"/checker.py /tmp/finite-carrier.json --spec "$engine"/probes/10_split.spec.json
```

Read the native operations, covered obligations and resource vectors. An uncovered obligation proves impossibility even for arbitrary finite products **in the named profile**, or in the combined suite when so labeled. Broader geometric languages may still represent that model. The resource vector counts continuous axes, discrete endpoint axes and wire ports. It has no perceptual interpretation without a reader model.

A separate construction derives rational matrices and a universal operator-stable quotient from a finite operation table. Its guarantee concerns the operations.

```sh
engine=tools/engines/carrier_discovery
python3 -I "$engine"/theory_checks.py --linear "$engine"/probes/02_matrix_nonmedial.spec.json
```

[Input, output and profile definitions](SCHEMA.md) · [Theorems and limitations](PROOFS.md) · [Example inputs and certificates](probes/)

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-2355793/Q97-resolution.md)
