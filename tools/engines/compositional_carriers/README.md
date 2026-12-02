# Combine different carriers for related finite sorts

Supply sorts and their sizes, typed operations and relations, and the policy for admissible carriers and couplings. The engine looks for operation-compatible quotients and separates factors. It checks whether relations lift through these projections and whether maps between sorts descend. This matters when a decomposition that works for each algebra in isolation loses a relation between them.

From the repository root, generate a joint representation for a symmetry acting on a Boolean algebra and check the certificate.

```sh
engine=tools/engines/compositional_carriers
python3 "$engine"/engine.py "$engine"/probes/symmetry_on_boolean.json > /tmp/coupled-carriers.json
python3 "$engine"/checker.py "$engine"/probes/symmetry_on_boolean.json /tmp/coupled-carriers.json
```

The report contains congruences and decomposition witnesses, local carrier alternatives, joint relations and cross-sort action or morphism plans. Local choices include Boolean, distributive lattice, matrix-affine, permutation, orthogonal and prime projective carriers. Coupling tries the supported coordinate permutations, matrix actions, affine, lattice, projective-linear and constant maps. The checker verifies constraints using exact integer, rational or finite-field arithmetic.

Compare the Pareto frontier across joint choices. A locally cheaper carrier can force a more expensive cross-sort map or lose the ability to express it. The quantification bounds and construction families in the policy determine what an obstruction or nondominance claim covers. [Input and output](SCHEMA.md) · [Proofs and limits](PROOFS.md) · [Examples](probes/)
