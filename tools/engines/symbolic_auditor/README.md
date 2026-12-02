# Audit semialgebraic candidates and synthesize geometric proofs

Use rational polynomial formulas to specify parameters, domains, visible features, tasks and, where needed, a rational gesture family for a proposed display. The auditor can establish properties throughout the declared continuous domain by exact real-algebraic decomposition. For proof discovery, supply a claim and a finite construction policy specifying available coordinates, primitives, and axioms. The engine searches that policy and records successful constructions or evidence of failure within it.

The example tests proof claims with exceptional parameter values at irrational roots. The checker recomputes three proof records against the specification embedded in the certificate. Isolating the roots lets it evaluate boundary strata separately from neighboring open intervals.

From the repository root, run

```sh
engine=tools/engines/symbolic_auditor
python3 "$engine/engine.py" "$engine/probes/03-irrational-strata.json" -o /tmp/strata-certificate.json
python3 "$engine/checker.py" /tmp/strata-certificate.json
```

Universal validity of a declared gesture family and generation of a path are separate questions. The segment search uses its stated rational endpoint bounds. Native proof search is complete within the finite construction policy. General quantified decompositions can exhaust resources. The standalone checker recomputes with the same underlying algorithms as the producer.

[Input format](SCHEMA.md) · [Proofs](PROOFS.md)

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-689f8fe/Q102-resolution.md)
