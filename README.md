# Diagrammatic maximalism

Given a precise mathematical subject and something a person wants to see, prove or do, what should the diagram be? The subject might be specified by axioms, by a model, or by a family of models. The aim is to derive the representation where possible and give a mathematical reason to prefer one representation to another where a choice remains.

## Design a diagram

Suppose a log records actions A and B. You want to show how often each action occurred and let someone undo the last action. Histories AB and BA have the same counts. Undoing AB leaves A, while undoing BA leaves B. A counts display alone cannot determine which result to show. A diagram can show the selected history alongside its counts, or show the set of possible outcomes when only counts are known.

Run this example from the repository root, choosing a fresh output directory. The input gives the histories, counts, projection, and legal edits. The toolkit computes the fibres and edit outcomes and writes a report with the diagram artifacts.

```sh
python3 tools/dm.py design tools/examples/briefs/history-undo.json --out /tmp/dm-history
```

To use your own subject, choose a supported task and replace the example data. The design brief also covers subjects that require a different mathematical method. [Write a brief](docs/domain-problems/brief.md) · [Design guide](docs/domain-problems/README.md)

| What should the reader be able to do? | Executable brief |
| --- | --- |
| Follow an edit across a map between different kinds of objects | [Histories and counts](tools/examples/briefs/history-undo.json) · [Whole sequences and retained selections](tools/engines/linked_witness_views/README.md) |
| Read a valid implication from a figure or identify an object that refutes it | [Finite predicate table](tools/examples/briefs/finite-implication.json) |
| Establish nonnegativity of a rational quadratic form or find a negative direction | [Quadratic form](tools/examples/briefs/quadratic.json) |
| Choose readings that distinguish the states needed for a task on a polynomial model | [Calibration readings](tools/examples/briefs/calibration.json) · [Worked calculation](docs/domain-problems/carrier-readings.md) |

## Use the results

- **Design for a different subject or task.** Find what can be constructed from the information you have, which diagrammatic choices the method makes, and where its guarantees end. [Mathematical methods](docs/methods.md) · [Runnable toolkit](tools/README.md)
- **Try a working interface.** Mix transformed states to reach a target point. A solution gives exact mixture weights. An unreachable target admits a separating line you can inspect. [Mixtures of symmetries](docs/domain-problems/mixing/README.md)
- **Read the theory.** Study how diagrams acquire meaning, support inference, respond to edits and direct attention. [Framework](docs/framework.md) · [Illustrated guide (PDF)](guide/Diagrammatic_Maximalism_Guide.pdf)
- **Find the frontier.** Find open problems about deriving a diagram from different descriptions of the same mathematics, discovering which objects to draw, and preserving the reason for a proof through interaction. [Open research and priorities](docs/research/README.md) · [Capabilities and gaps](docs/research/coverage.md) · [Research archive](archive/README.md)
