# Compare carrier, proof and interaction choices together

A compact representation can make a task cheap to read yet destroy the distinction a gesture needs. Given a finite subject, a task, proposed media and permitted design changes, this engine constructs every combination in that catalogue. It compares what can be read, which laws the representation enforces, which stated conclusions follow by its Horn rules, and which invariants survive each visible step of an edit.

## Run a comparison

From the repository root, generate a certificate for the viewport example and check it against the input. The checker uses only the Python standard library and can run in isolation.

```sh
python3 tools/engines/cross_stage_composition/engine.py tools/engines/cross_stage_composition/probes/02_carrier_repair.json -o /tmp/composition.json
python3 -I tools/engines/cross_stage_composition/checker.py tools/engines/cross_stage_composition/probes/02_carrier_repair.json /tmp/composition.json
```

The example offers two representations for three task values. The one-dimensional representation needs one paid query. Its three positions fall into only two visible bins, so two answers look identical. The two-dimensional representation needs two queries but places all three values in distinct cells. The report identifies candidate 0 as the greedy choice and candidate 1 as the only feasible joint choice. Changing only `interaction.viewport.bins` from 2 to 3 makes both representations feasible. The extra dimension was necessary for the offered charts at the original resolution.

## Interpret the result

- `candidates` gives the law classifications, proof supports, optimal adaptive read cost, interaction checks and per-requirement verdict for each design. Read costs include declared query, switching and coupling charges. They measure a specified reader model.
- `ledger` checks maps between candidates. Preserving a task under a quotient requires that equivalent states have the same answer. Preserving the entire family of minimal proof supports also requires that no smaller derivation appear under the quotient.
- `joint.frontier` gives the nondominated valid realizations. `joint.feasible_frontier` restricts the comparison to those satisfying the hard requirements. If no realization satisfies them together, `joint.cores` identifies minimal incompatible groups of requirements and shows which candidate witnesses each deletion.

The caller supplies finite rational coordinate grids, candidate expressions, prices, Horn proof rules, and admissible view and repair variants. The search is exhaustive within those declarations. A finite Horn derivation establishes a claim under its declared semantics. A separate geometric proof or continuous repair engine needs a semantics-preserving translation before its result can enter this computation. The subset search for optimal readers, the possible proof supports and the product of design alternatives can all grow exponentially. [Input and certificate format](SCHEMA.md) · [Preservation laws and scope](PROOFS.md)

To replay all worked designs or run the property tests, use the following commands.

```sh
python3 tools/engines/cross_stage_composition/run_probes.py --output /tmp/composition-examples
python3 tools/engines/cross_stage_composition/test_suite.py
```
