# Compose certified stages and check their couplings

Describe a finite pipeline of named stages, typed ports and the equations that must hold between them. Supported stage types cover finite algebra, geometry, reader observations, finite repair and rational polyhedral repair. A stage with an externally attested result has the trust boundary specified in the schema.

From the repository root, compile the pipeline and verify its receipt against the original declaration.

```sh
engine=tools/engines/doctrine_coupling
python3 "$engine"/engine.py "$engine"/fixtures/world1.json /tmp/pipeline-receipt.json
python3 -I "$engine"/checker.py "$engine"/fixtures/world1.json /tmp/pipeline-receipt.json
```

Inspect each receipt for its inputs, proof terms and checked equations, then trace its references to the final result. Finite pullback and commutation checks can reveal incompatible choices between stages. For rational projection and symmetry squares, inspect the stated metric and the exact optimality or infeasibility evidence. The catalog comparison evaluates combined choices using the declared costs. These results apply to the specified stages and couplings. The producer uses the checker’s structural interpreter when assembling receipts.

The [offline workbench](workbench.html) illustrates repairs, coupling failures, symmetry and Pareto pruning. [Input and proof terms](SCHEMA.md) · [Mathematical arguments](PROOFS.md) · [Workbench guide](WORKBENCH.md)
