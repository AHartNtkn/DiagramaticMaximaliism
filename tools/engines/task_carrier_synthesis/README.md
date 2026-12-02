# Choose representations for specified tasks and readers

Give a finite algebra or relational structure, task-answer tables, rational coordinate grids with native operations or relations, and the observations and costs available to each reader. The engine computes the greatest task-sufficient congruence and searches admissible maps into the supplied geometric families, including maps retaining distinctions beyond the coarsest quotient. It checks absorbed laws and computes optimal worst-case read costs by Bellman recursion.

The linked-view example evaluates three candidates and six directed links. The report includes optimal decision policies, lower bounds, and Pareto comparisons. Two views of the same quotient can expose complementary cheap observations even when neither alone minimizes the reading cost.

From the repository root, run

```sh
engine=tools/engines/task_carrier_synthesis
python3 "$engine/engine.py" "$engine/probes/04-linked.json" --output /tmp/linked-comparison.json
python3 "$engine/checker.py" "$engine/probes/04-linked.json" /tmp/linked-comparison.json
```

A link here requires equal kernels and induces a bijection between displayed images. A many-to-one projection between distinct object types needs a separate model. Optimality and impossibility certificates cover the declared grids, reader primitives, costs, and allowed links.

[Input format](SCHEMA.md) · [Proofs](PROOFS.md)
