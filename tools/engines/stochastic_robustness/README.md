# Check stochastic views and cues under perturbation

Given a finite system of stochastic or nondeterministic actions, determine whether a projected view can update itself from its current displayed value. For a Markov action, every two states with the same displayed value must send the same probability mass to each displayed class. A failure identifies states and a class with unequal probabilities. The engine can compute the coarsest stable refinement and the least total entrywise change to a kernel subject to the supplied linear constraints. Distinct repair choices may preserve different information.

The geometry input describes true and false regions and the proposed visible cue as finite unions of rational axis-aligned boxes. It can expose a cue that works at zero error yet becomes misleading under arbitrarily small perturbations. Reports give the threshold and say whether its endpoint is safe. Complete binary discrimination, one-sided certification and a three-valued answer with an uncertain band are separate promises.

Run the following from the repository root.

```sh
engine=tools/engines/stochastic_robustness
python3 "$engine/engine.py" "$engine/probes/01_lumpability_repair.json" -o /tmp/repair.json
python3 -I "$engine/checker.py" "$engine/probes/01_lumpability_repair.json" /tmp/repair.json
python3 "$engine/engine.py" "$engine/probes/03_knife_edge.json" -o /tmp/cue.json
python3 -I "$engine/checker.py" "$engine/probes/03_knife_edge.json" /tmp/cue.json
python3 "$engine/test_suite.py"
```

The auditor uses rational transition probabilities, deterministic observation labels, and exact rational geometric inputs. Squared-Euclidean tolerance is entered in squared units. Explicit box-union erosion is available in the infinity norm. Repair frontiers use the declared candidates and objectives. A combined specification audits its dynamics, geometry and supplied laws separately. The user supplies any semantic relationship between those sections. [Input and output formats](SCHEMA.md) · [Proofs](PROOFS.md) · [Independent verifier](CHECKER_NOTES.md) · [Geometric algorithms](GEOMETRY_NOTES.md)

For a growing display, combine the midpoint check on a given arrangement with the [all-size viewport threshold](../parametric_families/README.md#apply-the-viewport-bound-to-an-uncertain-reading).
