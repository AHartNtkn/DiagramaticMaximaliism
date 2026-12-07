# Diagrammatic maximalism

Given a precise mathematical subject, what could a diagram help someone see, prove or do? If the person already has a question, which diagram would help them answer it? The subject might be specified by axioms, by a model, or by a family of models. The aim is to derive the representation where possible and give a mathematical reason to prefer one representation to another where a choice remains.

The current research objective is to **develop a robust theory for creating novel diagrams from a precisely specified mathematical subject**. A single figure can reveal a relationship in one object or explain a particular proof. When the resulting conventions support further figures, they form a visual language. [What would establish completion](docs/research/completion.md) · [Research plan](docs/research/plan.md)

A constructive native proof can supply a procedure that a fixed graphical worksheet implements, including the evidence that must persist between a reader’s questions. When the worksheet fits the reader and the available resources, this gives a complete route to a diagram. Discovering an effective visual interpretation when that route falls short remains open. [General construction and runnable examples](docs/toolkit/from-a-native-brief.md)

For a concrete design, try [arranging the evidence that explains one instance](docs/toolkit/instance-explanations.md), [deriving a graphical convention from operation tables](docs/toolkit/subject-to-conventions.md), or [making a proof visible](docs/domain-problems/visual-proofs.md). Each method identifies which visual meanings it can derive and which it assumes.

If you are developing diagrams for a whole subject, start by identifying what the starting description licenses, what the existing figures let someone do together, and which missing distinction would change the next design decision. [Develop a family of diagrams for one subject](docs/domain-problems/develop-a-subject.md)

Use the [diagram-design library](tools/library.md) to find which tool accepts your starting material, what it produces and where another tool can use the result.

To keep several diagrams with one subject and see how a revised premise affects them, open a [subject workspace](tools/subject-workspace.md).

## Design a diagram

Suppose a log records actions A and B. You want to show how often each action occurred and let someone undo the last action. Histories AB and BA have the same counts. Undoing AB leaves A, while undoing BA leaves B. A counts display alone cannot determine which result to show. A diagram can show the selected history alongside its counts, or show the set of possible outcomes when only counts are known.

Run this example from the repository root, choosing a fresh output directory. The input gives the histories, counts, projection, and legal edits. The toolkit computes the fibres and edit outcomes and writes a report with the diagram artifacts.

```sh
python3 tools/dm.py design tools/examples/briefs/history-undo.json --out /tmp/dm-history
```

If you know the source operations and what the reader needs to observe, the toolkit can also derive the projection. Run the state-distinction brief to see which states stay distinguishable after future edits. To use your own subject, choose a supported task and replace the example data. The design brief also covers subjects that require a different mathematical method. [Write a brief](docs/domain-problems/brief.md) · [Design guide](docs/domain-problems/README.md)

| What should the reader be able to do? | Executable brief |
| --- | --- |
| Derive which tests can share a ruler and check what one ruler can tell you later | [Design an instance language](tools/engines/instance_languages/README.md) · [Use a ruler as a bookmark](tools/engines/selection_identities/README.md#can-one-ruler-stand-for-the-selected-element) |
| Derive which combination of visible marks actually recovers a reading | [Inspect calibrated depictions](tools/engines/visual_relationships/README.md) |
| Follow the partner of a selected object when categories merge | [Derive a correspondence or exhibit the lost choice](tools/engines/natural_correspondences/README.md) |
| Decide what to observe before a moving selection becomes ambiguous | [Plan and replay observations](tools/engines/selection_tracking/README.md) |
| Disable two parts of a network and explain the combined effect | [Change the source and inspect the evidence](tools/engines/source_interventions/README.md) |
| Build a proof before choosing an inventory to test | [Derive construction proofs from raw rules](tools/engines/construction_proofs/README.md) |
| Discover how two models can be compared while their states have different names | [Inspect and constrain the possible alignments](tools/engines/shared_command_views/README.md) |
| See why two choices conflict across many local rules | [Derive and inspect a cut diagram](tools/engines/mixed_constraint_views/README.md) |
| Prepare each object before its partner is known and locate a compatible pair | [Read independent layers](tools/engines/independent_layers/README.md) |
| Choose commitments that keep an integer flow completable | [Construct a flow and inspect a refusal](tools/engines/conservation_workspace/README.md) |
| Compare what two drawings of a binary affine model make cheap to read or change | [Generate activity views](tools/engines/affine_activity_views/README.md) |
| Derive what a command history does and compare what its drawings reveal | [How much of an action can the reader see?](docs/domain-problems/action-raster-readings.md) |
| Discover edits of a polynomial before choosing what to keep fixed | [From coefficients to handles](tools/engines/formula_edits/README.md) · [Draw what happens to a root along two edits](docs/domain-problems/polynomial-edit-readings.md) |
| Turn a quadratic law into an inspectable geometric test | [From a scalar to a spatial construction](tools/engines/quadratic_spatial_warrants/README.md) |
| See which steps distinguish two proofs and attach a continuation | [Proofs as labelled orders](tools/engines/proof_orders/README.md) |
| Explore which questions a finite operation table could make easy before choosing one | [Discover quotients and action readings](tools/engines/discovered_readings/README.md) |
| Build and transform matrix expressions using local graphical rules | [Derive a calculus from scalar laws](tools/engines/diagram_calculus/README.md) |
| Derive the distinctions needed under future edits and play a sequence that separates two states | [State-distinction brief](tools/examples/briefs/transition-view.json) |
| Follow an edit across a map between different kinds of objects | [Histories and counts](tools/examples/briefs/history-undo.json) · [Whole sequences and retained selections](tools/engines/linked_witness_views/README.md) |
| Read a valid implication from a figure or identify an object that refutes it | [Finite predicate table](tools/examples/briefs/finite-implication.json) |
| Decide whether shared marks, tuple records or a direct lookup best explain a finite relation | [Derive and inspect auxiliary objects](tools/engines/auxiliary_objects/README.md) |
| Discover a display for the same mathematical task under different source encodings | [Two presentations and their costs](docs/domain-problems/presentation-costs.md) |
| Establish nonnegativity of a rational quadratic form or find a negative direction | [Quadratic form](tools/examples/briefs/quadratic.json) |
| Choose readings that distinguish the states needed for a task on a polynomial model | [Calibration readings](tools/examples/briefs/calibration.json) · [Worked calculation](docs/domain-problems/carrier-readings.md) |
| Generate charts that explain a polynomial claim and track its hypotheses when a source edit changes branches | [Two-branch curve](tools/engines/root_coordinate_proofs/examples/branches.json) · [Proof and edit walkthrough](docs/domain-problems/root-coordinate-proofs.md) |
| Inspect a moving geometric proof, change its parameter, and see which step or claim survives | [Line and segment](tools/examples/briefs/moving-intersection.json) |

## Compare the rendered figures

Run `python3 tools/dm.py compare tools/rendered_quality/examples/relation.json --out /tmp/dm-relations` and open `index.html` in that directory. Select a judgment to see which marks support it and which intersections merely reflect the layout. A second example tests whether the evidence for a wire-free area proof survives in the final SVG. [Figures, evidence and replay commands](tools/roadmap.md) · [Derive the witnesses, then audit their actual layouts](docs/domain-problems/witness-layouts.md)

## Use the results

- **Design for a different subject or task.** Find what can be constructed from the information you have, which diagrammatic choices the method makes, and where its guarantees end. [Mathematical methods](docs/methods.md) · [Runnable toolkit](tools/README.md)
- **Try a working interface.** Mix transformed states to reach a target point. A solution gives exact mixture weights. An unreachable target admits a separating line you can inspect. [Mixtures of symmetries](docs/domain-problems/mixing/README.md)
- **Read the theory.** Study how diagrams acquire meaning, support inference, respond to edits and direct attention. [Framework](docs/framework.md) · [Illustrated guide (PDF)](guide/Diagrammatic_Maximalism_Guide.pdf)
- **Find the frontier.** Find the highest priorities, every request available to researchers and the decisions still being formulated. [Open research and priorities](docs/research/README.md) · [Capabilities and gaps](docs/research/coverage.md) · [Research archive](archive/README.md)
