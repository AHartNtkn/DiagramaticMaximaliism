# Derive a carrier from the algebra of a finite subject

Give finite operation tables, relations and equations. The engine looks for congruences and separating subdirectly irreducible quotients, tests when relations lift through those factors, and constructs compressed carriers with native operations. The example derives a four-port permutation action from the tables for the symmetric group on four letters.

```sh
engine=tools/engines/algebraic_carrier_discovery
python3 "$engine"/engine.py "$engine"/probes/s4.spec.json > /tmp/s4-carrier.json
python3 "$engine"/checker.py "$engine"/probes/s4.spec.json /tmp/s4-carrier.json
```

Run these commands from the repository root. Inspect the compression dimension, native law certificates and obstruction scope for each family.

- **Matrix-affine coordinates** use universal or compressed quotients over the rationals or the fields with 2, 3, 5 or 7 elements.
- **Lattice coordinates** use join-irreducibles and chain decompositions. An $M_3$ or $N_5$ witness explains failure of distributivity.
- **Group actions** use compressed permutation and rational orthogonal or reflection carriers. Special cyclic groups admit exact degree obstructions.
- **Projective planes** use planar ternary rings to recover prime-order coordinates. Characteristic obstructions require the stated incidence hypotheses.

The frontier compares the constructions actually emitted. An `unsupported` result leaves open constructions outside these rules. [Input and certificate formats](SCHEMA.md) · [Derivations and complexity](PROOFS.md)
