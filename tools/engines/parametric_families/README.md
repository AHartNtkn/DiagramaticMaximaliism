# Check diagrams at every size

Give a symbolic family of states or markings indexed by positive integers and a proposed construction. The engine checks whether a claim holds for all sizes, locates its first failure when one exists, and can prove asymptotic comparisons within its supported families. For example, a flat one-hot encoding for pairs with n choices in the first component and n+1 in the second uses n(n+1) positions. Two independent one-hot strips use 2n+1. When two addressed positions can be read in parallel, both answer a pair-equality query in one round. The flat encoding uses fewer positions at n=1 and the split encoding wins at every n≥2.

From the repository root, generate the crossover certificate and verify it using a separate program.

```sh
d=tools/engines/parametric_families
python3 "$d/engine.py" "$d/probes/03_crossover.json" -o /tmp/dm-crossover.json
python3 "$d/checker.py" "$d/probes/03_crossover.json" /tmp/dm-crossover.json
```

Claim types include signs of rational functions of the index, proposed polynomial left inverses, candidate recurrences, coordinatewise finite-algebra laws, structural bounds on dimensions, prescribed wire crossings and viewport packing. Each proof names the task, metric or resource that makes its bound necessary. The checker reconstructs polynomial signs on the infinite tail rather than extrapolating from samples. A verified report can establish a counterexample. An unsupported construction has no mathematical verdict.

The executable compares supplied flat and split one-hot schemes. Other claims also require specific construction types or candidate identities. It cannot design an optimal arbitrary medium or decide every computable family. Some finite certificates can grow large even for simple statements. [Input and output formats](SCHEMA.md) · [Proof rules and bounds](PROOFS.md)

## Apply the viewport bound to an uncertain reading

Take n+1 equally spaced sites j/n in the unit interval, alternating between two meanings. Suppose a reader may misplace a point by up to 1/10 and must distinguish the two meanings. The following grid claim can replace the claims in a version-1 specification.

```json
{"version":1,"start":1,"claims":[{"id":"sites","kind":"grid","side":"n+1","axes":1,"width":"1","error":"1/10","parallel":1}]}
```

Read the grid's `clearance` field. It proves clearance at every n from 1 through 4 and refutes it from n=5 onward. The result concerns distinct sites. It also transfers to the two meanings because consecutive sites always have opposite meanings. At n=5 the midpoint 1/10 can be seen from either 0 or 1/5, so no complete truthful binary reading can distinguish the pair. An uncertainty label can expose the ambiguity.

To check a concrete size with the [perturbation auditor](../stochastic_robustness/README.md), give it singleton boxes `{"lo":["j/n"],"hi":["j/n"]}` with j and n replaced by their integer values. Assign even j to `positive` and odd j to `negative`, and set `metric` to `linf` and `epsilon` to `"1/10"`. Its `binary_decoder` section checks the chosen finite arrangement. The parity assignment is essential to transferring the precise threshold. If every site means the same thing, site identity can fail while the meaning remains unambiguous.
