# Check laws, descent, and tradeoffs across finite representations

Use the substrate schema to declare finite algebras or relations, named laws, interpretations and maps. Where a representation question has a linear or finite feasibility formulation, supply the system as data. The kernel checks the laws, whether local data descend to a global interpretation, feasibility witnesses or obstructions, and Pareto comparisons for the requested candidates.

The algebra example checks two systems. It illustrates how the same input contract can be used to compare the laws realized by different operations. For a proposed quotient, a reading descends exactly when it is constant on every fiber. Different local readings may fit each piece while failing a global compatibility condition.

From the repository root, run

```sh
engine=tools/engines/universal_realizability
python3 "$engine/kernel.py" "$engine/fixtures/algebra.json" /tmp/realizability-report.json
python3 "$engine/checker.py" "$engine/fixtures/algebra.json" /tmp/realizability-report.json
```

The executable supports specified linear, polyhedral, unrestricted-integer and finite cases. Law checking covers native absorption and failure in the declared models. Local or externally enforced laws require their own calculus. The Pareto frontier compares the submitted candidates and a negative certificate applies to its specific feasibility formulation.

[Input format](SCHEMA.md) · [Mathematical results and scope](../../../archive/docs/research/addressed/Q83.md)
