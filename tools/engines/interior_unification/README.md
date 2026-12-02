# Test which laws hold inside a proposed medium

Supply finite sorted structures, operations and relations, normalizers, native equations and the tasks to test. Depending on the task, the interpreter checks homomorphisms, sections, polarity relations, Chu transports and observation quotients. It returns a receipt for each input. In the order example the receipt tests how the supplied ordered structures and maps implement the declared tasks.

Read law enforcement and faithful realization separately. An equation may hold after a normalizer collapses states, while no section embeds their distinctions in the result. The finite interpreter decides the declared language and bounds using exact arithmetic. Infinite cone, boundary and ambient-theory results depend on their respective mathematical hypotheses. [Executable format](SCHEMA.md) · [Proofs](PROOFS.md)

Run from the repository root.

```sh
d=tools/engines/interior_unification
python3 "$d/engine.py" --input "$d/development/order.json" --output /tmp/dm-order-laws.json
python3 "$d/checker.py" --input "$d/development/order.json" --receipt /tmp/dm-order-laws.json
```

[Full mathematical report](../../../archive/docs/research/responses/incorporated/bundle-eb4a082/Q98-resolution.md)
