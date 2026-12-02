# Find geometric carriers for finite tables

Supply distinct element labels, operation and relation tables, and universally quantified equations. No initial coordinates are required. The compiler tries 31 explicit profiles, including affine, Euclidean, order, permutation and projective carriers. It reports embeddings, native operation and relation programs, checks of identities on their raw domains, profile exclusions and a nondominated resource frontier. A relation must agree on negative tuples as well as positive ones.

An exclusion ordinarily refers to the profile's coordinate, dimension and program bounds. A universal rational affine collapse witness, when present, gives a stronger exclusion under the hypotheses in the proofs. Resource comparisons include the data in the native programs as well as the image points. [Table and certificate formats](SCHEMA.md) · [Forcing and exclusion theorems](PROOFS.md)

Run from the repository root.

```sh
d=tools/engines/multipoint_carrier_discovery
python3 "$d/engine.py" "$d/probes/p003.json" > /tmp/dm-carriers.json
python3 "$d/checker.py" "$d/probes/p003.json" /tmp/dm-carriers.json
```

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-689f8fe/Q101-resolution.md)
