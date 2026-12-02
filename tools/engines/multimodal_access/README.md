# Compare visual, sequential and coarse readings

Declare legal finite states, tasks, entities, witnesses, actions and candidate layouts. The compiler derives what each reader can distinguish and how many observations it takes to answer the tasks. Inspect the counterexamples when two states look the same to a modality but have different answers. A bridge between views can also be checked for preservation of witnesses and actions.

The [Boolean lattice example](worlds/world1_boolean_lattice.json) asks which subsets satisfy given lower bounds. Costs and distinguishability depend on the specified observation primitives and layouts. An empirical claim about reading time requires observations of people using the interface. [Input format](SCHEMA.md) · [Modality vocabulary](VOCABULARY.md) · [Guarantees](PROOFS.md)

Run from the repository root.

```sh
d=tools/engines/multimodal_access
python3 "$d/compiler.py" "$d/worlds/world1_boolean_lattice.json" --out /tmp/dm-access.json
python3 "$d/checker.py" "$d/worlds/world1_boolean_lattice.json" /tmp/dm-access.json
```
