# Certify a metric, semidefinite pencil or rigid framework

Supply a squared distance matrix, a rational symmetric matrix pencil, or a bar-and-joint framework. The schema defines optional witnesses including feasible points, limiting curves, stress weights and alternate realizations.

Run from the repository root.

```sh
engine=tools/engines/conic_rigidity
python3 "$engine"/synth.py "$engine"/data/interactive-input.json /tmp/rigidity-bundle.json
python3 "$engine"/checker.py /tmp/rigidity-bundle.json
```

The bundle embeds the inputs that the checker verifies. Compare them to the intended data if the bundle was supplied separately. The report can prove minimal Euclidean embedding dimension, produce a negative witness, certify a reduction to an infeasible face or decompose infinitesimal motions. A rigidity-matrix rank concerns infinitesimal motions. Stronger global conclusions need the corresponding stress or alternate-realization hypotheses.

[Schemas and witnesses](SCHEMA.md) [Construction vocabulary](VOCABULARY.md) [Mathematical results and limits](../../../archive/docs/research/addressed/Q86.md)
