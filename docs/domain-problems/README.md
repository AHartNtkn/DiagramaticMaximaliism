# Design diagrams for a mathematical subject

What should someone be able to tell, establish or change by using the diagram? Write down the mathematical objects involved and what would count as a correct answer. A model, a collection of models or a presentation can supply the subject. If the question concerns an individual object, keep track of which individual the reader has selected. [Fill out a design brief](brief.md)

From a subject with finite operations, [construct marks that implement a calculation](../toolkit/subject-to-conventions.md). From proof evidence, reference information, or quantities on an order, [build a figure with a checkable native reading](../toolkit/constructing-proof-and-reference-figures.md).

For a subject that will need several connected diagrams, keep a working account of what those diagrams cover in combination and where a new construction or a choice by the designer is needed. [Develop a subject from its current state](develop-a-subject.md)

## Identify what each view is a view of

Consider a history of actions and the counts of those actions. A history determines its counts. The reverse direction gives a *fibre*, the set of histories with those counts. AB and BA occupy the same fibre, yet undoing their last action gives different counts. A pane showing a chosen history, a pane showing the fibre and a pane showing counts can therefore answer three different questions. The same distinction arises for a proof and its conclusion or a run of an algorithm and its output.

For a proposed gesture, apply it to every compatible source object and project the results. A single result can be displayed directly whenever the gesture is defined on all those objects. Several results call for a visible choice, retained witness or set of possibilities. If the gesture is undefined on part of the fibre, its availability also carries information. Which response suits the user depends on whether they selected a particular source object. [Run the history brief](../../tools/examples/briefs/history-undo.json) · [Individual objects and their views](instance-views.md) · [Constructing views](views.md)

## Choose a construction

| What the designer knows | What can be derived | Start here |
| --- | --- | --- |
| A polynomial given by coefficients, with no proposed edits | Derive distinct motions and then construct a drawing showing what each does to an initially selected root | [From edits to spatial evidence](polynomial-edit-readings.md) |
| Finite state names and command tables | Derive distinct effects, partial observations and shared witness objects; compare what different displays reveal about the same action | [Choosing the objects](instance-views.md#derive-the-objects-a-selection-can-refer-to) · [Inspection costs on a fresh subject](action-raster-readings.md) |
| Which tuples are related, or which named steps can occur, without any supplied parts | Test whether introducing overlapping marks or reusable resource coordinates helps. Display the evidence, retain equally good alternatives, and compare answering directly | [Discover auxiliary objects](discovering-auxiliary-objects.md) · [Read the original relation in competing layouts](witness-layouts.md) |
| Which predicates hold of each object in a finite model | A figure in which face containment establishes implications, with an object witnessing any requested failure | [Implication geometry](implication-geometry.md) |
| A rational symmetric matrix defining a quadratic expression | An exact residual construction for nonnegativity or a direction in which the expression is negative | [Quadratic brief](../../tools/examples/briefs/quadratic.json) · [Visual proofs](visual-proofs.md) |
| Equations of a model and quantities the user must read | In a supported graph chart, a parameterization, the transported viewing window and comparisons between readings for each task | [Carrier and readings](carrier-readings.md) |
| A polynomial model, conditional claim and edit on a bounded window | A root-coordinate atlas that displays a sign proof and separates theorem validity from current applicability after a change of branch | [Proof across a change of coordinates](root-coordinate-proofs.md) |
| Legal edits, operations, relations or rules in another class | Candidate coordinates, quotients, calculi or representations justified by a structural property of the subject | [Discover structure from a task](discovering-structure.md) · [Structures and calculi](structure.md) · [Methods by input](../methods.md) |
| Equivalent descriptions of a subject and named queries or edits | Derive a common display and determine which costs depend on the source representation | [Discovery across presentations](presentation-costs.md) |
| Two independently given objects to compare | Separate depictions and an account of which relations can be read from them together | [Separate inputs](separate-inputs.md) · [Continuous comparisons](../comparison-geometry.md) |

## Decide what the figure licenses

- **For a reading or proof**, specify the visible relation, the inference it warrants and the hypotheses under which it holds. Try a nearby case where the same inference fails. [Visual proofs](visual-proofs.md)
- **For interaction**, specify whose state changes, what an edit preserves, and which other views can update without guessing. [Interaction and dynamics](interaction.md) · [Worked tasks](examples.md)
- **For diagram quality**, compare displays on the same task under a stated reader model. An incidental wire crossing can invite a false inference of contact. In a figure with no wires, accidental alignment can suggest an equally unwarranted equality. A visible feature that records a real swap or a required equality can instead be evidence. [Compare diagram quality](diagram-quality.md)
- **For competing designs**, identify what comes from the mathematics, what comes from the task, and what the designer supplied about the display or the reader. Keep alternatives when the trade-off depends on those choices. [Conceptual framework](../framework.md) · [Contrasting probes](cross-domain-probes.md) · [Test domains](TestDomains.md)

[Run the toolkit](../../tools/README.md) · [Explore an interactive design](mixing/README.md) · [Research frontier](../research/README.md)
